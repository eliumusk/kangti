"""Read-only, bounded scientific feedback. No new inference, gates or family labels."""
from collections import Counter
from functools import cached_property, lru_cache
from pathlib import Path

from .domain import Candidate, CandidateSet, Evaluation, Job
from .provenance import Provenance
from kernel.utils import read_json


def enabled(lab):
    path = lab.workspace.root / 'inputs/feedback.json'
    return path.is_file() and read_json(path).get('mode') == 'discovery'


@lru_cache(maxsize=16384)
def edit_distance(left, right):
    """Levenshtein distance, including indels; no seed-relative position slicing."""
    previous = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        current = [i]
        for j, b in enumerate(right, 1):
            current.append(min(previous[j] + 1, current[-1] + 1, previous[j - 1] + (a != b)))
        previous = current
    return previous[-1]


def cdr_profile(sequence, annotation):
    from biology.numbering import mapping
    raw = annotation['raw']
    mapping(sequence, raw)  # Require complete, canonical IMGT heavy-chain numbering.
    regions = ((27, 38), (56, 65), (105, 117))
    profile = tuple(''.join(aa for (position, _), aa in raw['numbering']
                            if aa != '-' and start <= position <= end) for start, end in regions)
    if any(not cdr for cdr in profile):
        raise ValueError('Numbering has an empty CDR')
    return profile


@lru_cache(maxsize=4096)
def _read_profile(path, sequence, signature):
    return cdr_profile(sequence, read_json(Path(path)))


class Catalogue:
    """One campaign at an explicit state; references never cross its frozen boundary."""
    def __init__(self, lab, state):
        self.lab, self.state = lab, state
        self.candidates = {o.id: o for o in state.values() if isinstance(o, Candidate)}
        self.evaluations = sorted((o for o in state.values() if isinstance(o, Evaluation)),
                                  key=lambda e: (e.created_at, e.id))
        self.provenance = Provenance(lab, state)
        self.profiles = {}
        self.by_candidate = {}
        for evaluation in self.evaluations:
            self.by_candidate.setdefault(evaluation.candidate_id, []).append(evaluation)

    def valid(self, evaluation):
        return not self.provenance.issue(self.state[evaluation.structure_id])

    def profile(self, candidate_id):
        if candidate_id in self.profiles:
            return self.profiles[candidate_id]
        sequence = self.candidates[candidate_id].sequence
        for evaluation in self.by_candidate.get(candidate_id, []):
            output = evaluation.source.get('outputs', {}).get('output')
            if evaluation.candidate_id != candidate_id or not output:
                continue
            path = self.lab.workspace.path(output) / 'candidates' / candidate_id / 'numbering.json'
            if not path.is_file():
                continue
            try:
                stat = path.stat()
                value = _read_profile(str(path), sequence, (stat.st_ino, stat.st_size, stat.st_mtime_ns))
                self.profiles[candidate_id] = value
                return value
            except (ValueError, KeyError, TypeError):
                continue
        # inspect --number is also a trusted numbering result, without a V4 verdict.
        for obj in self.state.values():
            if isinstance(obj, Job) and obj.request.get('operation') == 'inspect.input':
                for item in obj.result.get('items', []):
                    if item.get('candidate_id') == candidate_id and item.get('numbering'):
                        try:
                            value = cdr_profile(sequence, item['numbering'])
                            self.profiles[candidate_id] = value
                            return value
                        except (ValueError, KeyError, TypeError):
                            pass
        self.profiles[candidate_id] = None
        return None

    def passed(self, before=None):
        return {e.candidate_id for e in self.evaluations if e.verdict == 'pass'
                and (before is None or e.created_at < before) and self.valid(e)}


class Discovery:
    def __init__(self, lab, state=None):
        self.lab = lab
        self.state = lab.store.read() if state is None else state
        self.local = Catalogue(lab, self.state)
        self.history_errors = []

    @cached_property
    def history(self):
        from .history import History, scientific_identity
        history = History(self.lab)
        identity = scientific_identity(self.lab)
        catalogues = []
        for entry in history.config['sources']:
            if entry['scientific_identity'] != identity or entry['site'] != self.lab.campaign.site:
                continue
            try:
                other, state = history.source(entry)
                catalogues.append(Catalogue(other, state))
            except (OSError, ValueError, KeyError) as exc:
                self.history_errors.append({'campaign_id': entry['campaign_id'], 'error': str(exc)})
        return catalogues

    def known(self, before):
        candidates = {o.sequence for o in self.local.candidates.values() if o.created_at < before}
        passed = {self.local.candidates[c].sequence for c in self.local.passed(before)}
        assessed = {self.local.candidates[e.candidate_id].sequence for e in self.local.evaluations
                    if e.created_at < before and e.verdict in {'pass', 'fail'}}
        seed = self.lab.seed()
        if seed:
            assessed.add(self.local.candidates[seed['candidate_id']].sequence)
        for obj in self.state.values():
            if isinstance(obj, CandidateSet) and obj.method == 'imported' and obj.created_at < before:
                for item in obj.items:
                    if (item.get('source') or obj.source).get('category') != 'modified':
                        assessed.add(self.local.candidates[item['candidate_id']].sequence)
        for catalogue in self.history:
            candidates.update(o.sequence for o in catalogue.candidates.values())
            assessed.update(o.sequence for o in catalogue.candidates.values())
            passed.update(catalogue.candidates[c].sequence for c in catalogue.passed())
        return candidates, passed, assessed

    def references(self, before):
        refs = {}
        for catalogue, cutoff in [(self.local, before), *((c, None) for c in self.history)]:
            for cid in sorted(catalogue.passed(cutoff)):
                candidate = catalogue.candidates[cid]
                profile = catalogue.profile(cid)
                if candidate.sequence not in refs or refs[candidate.sequence]['cdrs'] is None:
                    refs[candidate.sequence] = {'candidate_id': cid, 'campaign_id': catalogue.lab.campaign.id,
                                                'sequence': candidate.sequence, 'cdrs': profile}
        return list(refs.values())

    def profile(self, candidate_id):
        profile = self.local.profile(candidate_id)
        if profile is None:
            sequence = self.local.candidates[candidate_id].sequence
            for catalogue in self.history:
                cid = next((c.id for c in catalogue.candidates.values() if c.sequence == sequence), None)
                if cid and (profile := catalogue.profile(cid)) is not None:
                    break
        return profile

    def compare(self, candidate_id, references):
        candidate = self.local.candidates[candidate_id]
        profile = self.profile(candidate_id)
        if profile is None:
            return {'candidate_id': candidate_id, 'status': 'numbering_unavailable'}
        comparisons = []
        for ref in references:
            if ref['cdrs'] is None:
                continue
            distances = [edit_distance(a, b) for a, b in zip(profile, ref['cdrs'])]
            comparisons.append((sum(distances), distances[2], ref['candidate_id'], ref, distances))
        result = {'candidate_id': candidate_id, 'cdrs': dict(zip(('cdr1', 'cdr2', 'cdr3'), profile)),
                  'reference_count': len(references), 'numbered_reference_count': len(comparisons)}
        if not comparisons:
            return result | {'status': 'no_numbered_pass_reference', 'nearest': None}
        _, _, _, nearest, distances = min(comparisons, key=lambda x: x[:3])
        return result | {'status': 'compared', 'nearest': {
            'candidate_id': nearest['candidate_id'], 'campaign_id': nearest['campaign_id'],
            'cdr_edit_distances': dict(zip(('cdr1', 'cdr2', 'cdr3'), distances)),
            'total_cdr_edits': sum(distances),
            'same_sequence': candidate.sequence == nearest['sequence']}}

    def batch(self, candidate_ids, before, evaluations=(), limit=5):
        ids = sorted(set(candidate_ids))
        known, previous_pass, assessed = self.known(before)
        references = self.references(before)
        passed = {e.candidate_id for e in evaluations if e.verdict == 'pass' and self.local.valid(e)}
        complete = {e.candidate_id for e in evaluations if e.verdict in {'pass', 'fail'} and self.local.valid(e)}
        comparisons = [self.compare(cid, references) for cid in ids]
        newly_passed = {cid for cid in passed if self.local.candidates[cid].sequence not in previous_pass}
        novel_pass = {cid for cid in newly_passed if self.local.candidates[cid].sequence not in assessed}
        missing = sum(c['status'] == 'numbering_unavailable' for c in comparisons)
        same_cdrs = sum(c.get('nearest', {}).get('total_cdr_edits') == 0 for c in comparisons if c.get('nearest'))
        examples = sorted(comparisons, key=lambda c: (c['candidate_id'] not in newly_passed, c['candidate_id']))[:limit]
        parents = sorted({p for o in self.state.values() if isinstance(o, CandidateSet)
                          for i in o.items if i['candidate_id'] in ids for p in i.get('parent_ids', [])})
        lines = [f'本批 {len(ids)} 条唯一序列；相对请求提交前和已授权历史，'
                 f'{sum(self.local.candidates[c].sequence not in known for c in ids)} 条此前未登记。']
        if evaluations:
            lines.append(f'已返回 {len(evaluations)} 份评价，覆盖 {len(complete)} 条完整评价序列；'
                         f'{len(passed)} 条通过，其中 {len(newly_passed)} 条此前未通过、{len(novel_pass)} 条为首次完整评价且非已知起点/历史序列。')
        lines.append(f'可比较的历史/本任务通过参考 {sum(r["cdrs"] is not None for r in references)}/{len(references)} 条；'
                     f'本批 {same_cdrs} 条与参考三条 CDR 完全相同，{missing} 条尚无可用编号。')
        return {'summary': lines, 'reference_cutoff': before, 'unique_sequences': len(ids),
                'new_to_known_sequences': sum(self.local.candidates[c].sequence not in known for c in ids),
                'previously_passing_sequences': sum(self.local.candidates[c].sequence in previous_pass for c in ids),
                'valid_pass_sequences': len(passed), 'newly_passing_sequences': len(newly_passed),
                'new_sequence_passes': len(novel_pass),
                'evaluation_records': dict(Counter(e.verdict for e in evaluations)),
                'input_issue_evaluations': [e.id for e in evaluations if not self.local.valid(e)],
                'numbering_unavailable': missing, 'identical_cdrs_to_prior_pass': same_cdrs,
                'reference_count': len(references), 'parent_ids': parents,
                'examples': examples, 'omitted_examples': max(0, len(ids) - limit),
                'history_errors': self.history_errors,
                'meaning': 'IMGT CDR edit distances describe sequence differences, not independent families, affinity or a new V4 gate.'}

    def job(self, value):
        result = value.get('result') or {}
        ids, evaluations = set(), []
        batch = self.state.get(result.get('candidate_set_id'))
        if isinstance(batch, CandidateSet):
            ids.update(i['candidate_id'] for i in batch.items)
        for eid in result.get('evaluation_ids', []):
            evaluation = self.state.get(eid)
            if isinstance(evaluation, Evaluation):
                evaluations.append(evaluation)
                ids.add(evaluation.candidate_id)
        if batch is None and not evaluations:
            return None
        return self.batch(ids, value['created_at'], evaluations)


def brief(value):
    """Readable event feedback with bounded examples and complete usable IDs."""
    import json
    if isinstance(value, dict) and 'jobs' in value and 'cursor' in value:
        return '\n\n'.join(brief(job) for job in value['jobs']) + '\n' + json.dumps(
            {k: v for k, v in value.items() if k != 'jobs'}, ensure_ascii=False)
    if isinstance(value, dict) and value.get('discovery'):
        feedback = value['discovery']
        rest = {k: v for k, v in value.items() if k != 'discovery'}
        lines = [json.dumps(rest, ensure_ascii=False, separators=(',', ':')), *feedback['summary']]
        for example in feedback['examples']:
            nearest = example.get('nearest')
            if nearest:
                d = nearest['cdr_edit_distances']
                lines.append(f"{example['candidate_id']}：最近通过参考 {nearest['candidate_id']}；"
                             f"CDR1/2/3 编辑距离 {d['cdr1']}/{d['cdr2']}/{d['cdr3']}。")
        if feedback['input_issue_evaluations']:
            lines.append('输入来源异常的评价：' + ', '.join(feedback['input_issue_evaluations']))
        if feedback['history_errors']:
            lines.append('部分历史读取失败：' + json.dumps(feedback['history_errors'], ensure_ascii=False))
        lines.append('这些差异不等于新家族。完整批次：lab show results <set或candidate-id>；结构化反馈用 --format compact。')
        return '\n'.join(lines)
    return json.dumps({'schema_version': 2, 'result': value}, ensure_ascii=False, indent=2)
