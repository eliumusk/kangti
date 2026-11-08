"""Attribution shared by evaluation responses and stored-result views."""
NOTE_WARNING = ("[UNVERIFIED HISTORICAL NOTE — Prior agent's interpretation, NOT a verified system fact. "
                "Verify against raw object metrics before relying on negative conclusions.]")
PREDICTION_MECHANISM = (
    "AF3 uses antigen and antibody amino-acid sequences and fixed prediction conditions (sequence_only). "
    "Submitted 3D design coordinates are not an initial pose or prediction input; they are used only "
    "for design-vs-prediction consistency. Translating/rotating a design without changing its sequence "
    "does not change the prediction. Reuse is not an independent replicate or evidence of zero variance.")
REPACK_MECHANISM = (
    "repack builds side chains for an equal-length sequence on the fixed source_structure_id backbone. "
    "Backbone coordinates are identical to the source. The output is a Design Structure to test, "
    "not a model prediction.")


def reuse_info(evaluation, reused):
    pid = evaluation.source.get('prediction_id')
    shared = evaluation.source.get('prediction_reused', False)
    messages = []
    if reused:
        messages.append(f'[CACHE HIT] Reused existing evaluation {evaluation.id}. No new calculation was performed.')
    if pid and (shared or reused):
        messages.append(f'[SHARED PREDICTION] AF3 prediction {pid} is sequence-only and shared across '
                        f'all structures of candidate {evaluation.candidate_id} under the same prediction conditions.')
    return {'evaluation_id': evaluation.id, 'candidate_id': evaluation.candidate_id,
            'structure_id': evaluation.structure_id, 'evaluation_reused': reused,
            'prediction_id': pid, 'prediction_reused': bool(pid and (shared or reused)),
            'prediction_reused_from': pid if pid and (shared or reused) else None,
            'messages': messages}


def evaluation_response(lab, ids, reused_ids=(), job_id=None, experiment_id=None):
    from .domain import EvaluationUse
    from .lab import new_id
    from kernel.utils import now
    evaluations = [lab.get(eid) for eid in ids]
    items = [reuse_info(e, e.id in reused_ids) for e in evaluations]
    if items:
        lab.store.put(EvaluationUse(id=new_id('evaluse'), created_at=now(),
                                   items=items, job_id=job_id, experiment_id=experiment_id))
    return {'evaluation_ids': ids, 'verdicts': {e.id: e.verdict for e in evaluations}, 'count': len(ids),
            'evaluation_reused': bool(items) and all(i['evaluation_reused'] for i in items),
            'reused_evaluation_count': sum(i['evaluation_reused'] for i in items),
            'evaluations': items, 'prediction_mechanism': PREDICTION_MECHANISM,
            'messages': [m for item in items for m in item['messages']]}


def historical_notes(state, campaign_id):
    from .domain import Experiment, Note
    items = []
    for obj in state.values():
        if isinstance(obj, Note):
            items.append({'campaign_id': campaign_id, 'note_id': obj.id, 'experiment_id': obj.experiment_id,
                          'text': obj.text, 'evidence_ids': obj.evidence_ids})
        elif isinstance(obj, Experiment):
            items.append({'campaign_id': campaign_id, 'experiment_id': obj.id,
                          'hypothesis': obj.hypothesis, 'conclusion': obj.conclusion})
    return {'warning': NOTE_WARNING, 'verified': False, 'items': items}
