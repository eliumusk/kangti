"""The candidate pool: an append-only event stream, rebuilt from the disk.

Why an event log and not a state file: the loop is killed at arbitrary
wall-clock boundaries (deadline, preemption), so the disk has to be enough
to resume exactly where the run stopped. Every mutation is one JSON line in
`workers/loop/pool.jsonl`; the in-memory state is a cache rebuilt by
replaying the log, the same way `runs/` itself is append-only evidence.

History (earlier runs of the same site) is read-only context for novelty,
mirroring `tasks/tools/reuse_split.py`: a sequence is *reused* when it was
submitted by an earlier run of this site, *new* otherwise. Only `runs/`
top level is scanned, exactly like the fleet counters.
"""
import json
from pathlib import Path

from fleet import VERDICT_RANK
from utils import digest, iter_jsonl, read_json, safe_id

SCHEMA_VERSION = 1
EVENT_TYPES = ("proposed", "scored", "note")

# Panels sit at whatever depth a driver chose (see reuse_split.PANEL_DEPTH);
# the walk stops descending once it finds a reward-report.json directory.
PANEL_DEPTH = 6
# IMGT 105..117, the same CDR3 rule as biology/numbering.py:mapping; loop code
# must not import biology, so the range is restated here rather than shared.
CDR3_IMGT_RANGE = range(105, 118)
# A historical fail with at least this many rules passed counts as a near-miss
# a warm start can borrow the pose of (hard sites have no passers at all).
NEAR_MISS_MIN = 12


def rules_passed(checks):
    """Count gates the candidate actually cleared; missing data never passes."""
    return sum(1 for check in (checks or {}).values() if check.get("status") == "pass")


def cdr3_of(sequence, cdr3_positions):
    """The CDR3 substring from a numbering result; None when positions are unusable."""
    if not sequence or not cdr3_positions:
        return None
    try:
        return "".join(sequence[i - 1] for i in cdr3_positions)
    except IndexError:
        return None


def failure_margin(checks, failed_rules):
    """How far the failed values sit from their thresholds, normalised per rule.

    Smaller is closer to passing, so near-misses sort by rules passed first
    and by this margin second. Rules without usable numbers sort last-ish by
    contributing a flat 1.0 each.
    """
    margin = 0.0
    for name in failed_rules or []:
        check = (checks or {}).get(name) or {}
        value, threshold = check.get("value"), check.get("threshold")
        if (not isinstance(value, (int, float)) or isinstance(value, bool) or
                not isinstance(threshold, (int, float)) or isinstance(threshold, bool)):
            margin += 1.0
            continue
        margin += abs(value - threshold) / (abs(threshold) or 1.0)
    return margin


class Pool:
    """Candidate pool rooted at a run's `workers/loop` directory."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.path = self.directory / "pool.jsonl"
        self.candidates = {}
        self.sequences = {}
        self.events = 0

    def append(self, event):
        event = dict(event)
        kind = event.get("type")
        if kind not in EVENT_TYPES:
            raise ValueError(f"Unknown pool event type: {kind!r}")
        if kind == "proposed":
            self._check_proposal(event)
        self.directory.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as handle:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        self._apply(event)
        return event

    def _check_proposal(self, event):
        safe_id(event.get("id"))
        if event["id"] in self.candidates:
            raise ValueError(f"Duplicate candidate id: {event['id']}")
        if event["sequence"] in self.sequences:
            raise ValueError(f"Duplicate candidate sequence: {event['sequence'][:24]}...")
        if not event.get("structure_file"):
            raise ValueError("A proposal needs its built structure_file")

    def _apply(self, event):
        self.events += 1
        kind = event["type"]
        if kind == "note":
            return
        if kind == "proposed":
            self.candidates[event["id"]] = {
                "id": event["id"], "sequence": event["sequence"],
                "structure_file": event["structure_file"], "operator": event.get("operator"),
                "parent_id": event.get("parent_id"), "generation": event.get("generation") or 0,
                "params": event.get("params") or {}, "round": event.get("round") or 0,
                "cdr3": event.get("cdr3"), "cdr_positions": event.get("cdr_positions") or [],
                "cdr3_positions": event.get("cdr3_positions") or [], "novelty": event.get("novelty"),
                "scored": None}
            self.sequences[event["sequence"]] = event["id"]
            return
        record = self.candidates.get(event["id"])
        if record is None:
            raise ValueError(f"Scored event for unknown candidate: {event['id']}")
        record["scored"] = {key: event.get(key) for key in (
            "status", "failed_rules", "not_evaluated_rules", "unavailable_rules",
            "rules_passed", "short_circuited", "checks", "scored_at")}

    def rebuild(self):
        """Replay the log from the disk; the disk is the only source of truth.

        An identical duplicate proposal (same id, same sequence) is skipped,
        not fatal: two loop processes sharing one run directory — a survivor
        of an incomplete kill — propose deterministically identical
        candidates, and the log must stay replayable after such accidents.
        A duplicate that disagrees on the sequence is real corruption and
        still raises.
        """
        self.candidates, self.sequences, self.events = {}, {}, 0
        self.duplicates_skipped = 0
        if self.path.is_file():
            for _, event in iter_jsonl(self.path):
                if event is None or event.get("type") not in EVENT_TYPES:
                    continue
                if event["type"] == "proposed" and (event["id"] in self.candidates or
                                                    event["sequence"] in self.sequences):
                    existing = self.candidates.get(event["id"])
                    if existing is not None and existing["sequence"] == event["sequence"]:
                        self.duplicates_skipped += 1
                        continue
                    raise ValueError(f"Corrupt pool log: duplicate proposal {event['id']}")
                self._apply(event)
        return self

    @property
    def ordered(self):
        return list(self.candidates.values())

    def unscored(self):
        return [record for record in self.ordered if record["scored"] is None]

    def near_misses(self, minimum, rules_total):
        """Evaluated non-passers ranked by rules passed, then by failure margin."""
        rows = []
        for record in self.ordered:
            scored = record["scored"]
            if not scored or scored["status"] != "fail":
                continue
            passed = scored["rules_passed"]
            if not minimum <= passed <= rules_total - 1:
                continue
            rows.append((passed, failure_margin(scored["checks"], scored["failed_rules"]), record))
        rows.sort(key=lambda row: (-row[0], row[1], row[2]["id"]))
        return [record for _, _, record in rows]

    def view(self, history=None, seed=None, site=None, near_miss_min=13, rules_total=15):
        """A JSON-serialisable snapshot; the policy's whole world."""
        history = history or {}
        history_sequences = set(history.get("sequences") or [])
        candidates = []
        for record in self.ordered:
            scored = record["scored"] or {}
            candidates.append({
                "id": record["id"], "sequence": record["sequence"], "status": scored.get("status", "proposed"),
                "structure_file": record["structure_file"], "operator": record["operator"],
                "parent_id": record["parent_id"], "generation": record["generation"],
                "params": record["params"], "round": record["round"], "cdr3": record["cdr3"],
                "cdr_positions": record["cdr_positions"], "cdr3_positions": record["cdr3_positions"],
                "failed_rules": scored.get("failed_rules") or [], "rules_passed": scored.get("rules_passed"),
                "short_circuited": scored.get("short_circuited"),
                "checks": scored.get("checks") or {},
                "novelty": record["novelty"] or ("reused" if record["sequence"] in history_sequences else "new")})
        parents = [c for c in candidates
                   if c["status"] in ("pass", "fail") and not c["short_circuited"] and c["structure_file"]]
        parents.sort(key=lambda c: (-(c["rules_passed"] or 0), c["id"]))
        return {"schema_version": SCHEMA_VERSION, "site": site,
                "seed": seed, "candidates": candidates,
                "sequences": sorted(self.sequences),
                "parents": parents[:50],
                "near_misses": self.view_near_misses(near_miss_min, rules_total),
                "history": {"sequences": sorted(history_sequences),
                            "passing": history.get("passing") or [],
                            "cdr3s": sorted(history.get("cdr3s") or []),
                            "runs": history.get("runs") or 0},
                "totals": {"proposed": len(self.candidates),
                           "scored": sum(c["scored"] is not None for c in self.ordered),
                           "passed": sum((c["scored"] or {}).get("status") == "pass" for c in self.ordered)}}

    def view_near_misses(self, minimum, rules_total):
        """Near-miss view rows, same shape as `view()['candidates']`."""
        rows = []
        for record in self.near_misses(minimum, rules_total):
            scored = record["scored"] or {}
            rows.append({
                "id": record["id"], "sequence": record["sequence"], "status": scored.get("status"),
                "structure_file": record["structure_file"], "operator": record["operator"],
                "parent_id": record["parent_id"], "generation": record["generation"],
                "params": record["params"], "round": record["round"], "cdr3": record["cdr3"],
                "cdr_positions": record["cdr_positions"], "cdr3_positions": record["cdr3_positions"],
                "failed_rules": scored.get("failed_rules") or [], "rules_passed": scored.get("rules_passed"),
                "short_circuited": scored.get("short_circuited"),
                "checks": scored.get("checks") or {}, "novelty": record["novelty"]})
        return rows


def _walk_bounded(root, marker, depth_limit):
    """Directories under root (max depth) containing a marker file."""
    found, stack = [], [(Path(root), 0)]
    while stack:
        directory, depth = stack.pop()
        if not directory.is_dir():
            continue
        if (directory / marker).is_file():
            found.append(directory)
            continue
        if depth < depth_limit:
            stack += [(child, depth + 1) for child in directory.iterdir()
                      if child.is_dir() and not child.is_symlink()]
    return sorted(found)


def run_sequences_and_passing(run_dir):
    """Submitted, passing and near-miss sequences of one run, straight from its panels.

    Returns (submitted sequences, {passing sequence: structure path or None},
    near-misses) where a near-miss is a failed candidate that still cleared at
    least NEAR_MISS_MIN rules: {sequence: {"structure": path or None,
    "rules_passed": n}}. Structures are the candidates' own design files when
    still on disk; a warm start needs real poses, not just sequences.
    """
    submitted, structures, best = {}, {}, {}
    for panel in _walk_bounded(Path(run_dir) / "workers", "reward-report.json", PANEL_DEPTH):
        report = read_json(panel / "reward-report.json")
        if report.get("measurement_complete") is False or "candidates" not in report:
            continue
        request = panel / "request.json"
        if request.is_file():
            try:
                payload = read_json(request)
                for candidate in payload.get("candidates") or []:
                    if isinstance(candidate.get("sequence"), str):
                        submitted[candidate["id"]] = candidate["sequence"]
                        structure = candidate.get("structure_file")
                        if isinstance(structure, str) and structure:
                            structures[candidate["id"]] = structure
            except ValueError:
                pass
        for row in report["candidates"]:
            passed_count = rules_passed(row.get("checks") or {})
            previous = best.get(row["id"])
            if (previous is None or VERDICT_RANK[row["status"]] > VERDICT_RANK[previous[0]]
                    or (row["status"] == previous[0] and passed_count > previous[1])):
                best[row["id"]] = (row["status"], passed_count)

    def structure_of(cid):
        relative = structures.get(cid)
        path = Path(run_dir) / relative if relative else None
        return str(path) if path is not None and path.is_file() else None

    passing, near_misses = {}, {}
    for cid, (status, passed_count) in best.items():
        if cid not in submitted:
            continue
        if status == "pass":
            passing[submitted[cid]] = structure_of(cid)
        elif status == "fail" and passed_count >= NEAR_MISS_MIN:
            near_misses[submitted[cid]] = {"structure": structure_of(cid),
                                           "rules_passed": passed_count}
    return set(submitted.values()), passing, near_misses


def run_cdr3s(run_dir):
    """CDR3 strings from numbering side-products a run left under workers/."""
    found = set()
    for path in _walk_bounded(Path(run_dir) / "workers", "numbering.json", PANEL_DEPTH):
        try:
            numbering = read_json(path / "numbering.json")
            letters = [aa for (position, _), aa in numbering.get("raw", {}).get("numbering", [])
                       if position in CDR3_IMGT_RANGE and aa != "-"]
        except (ValueError, TypeError):
            continue
        if letters:
            found.add("".join(letters))
    return found


def load_history(root, site, exclude=None):
    """Every earlier run of this site: submitted sequences, passing ones, CDR3s.

    A candidate sequence is *reused* when any earlier run of the same site
    already submitted it; a CDR3 is reused when it shows up in any earlier
    run's numbering side-product. Runs are walked in `started_at` order,
    exactly like `tasks/tools/reuse_split.py`.
    """
    runs = []
    for record_path in (Path(root) / "runs").glob("*/run.json"):
        try:
            record = read_json(record_path)
        except ValueError:
            continue
        if record.get("site") == site and record_path.parent.name != exclude:
            runs.append((record.get("started_at") or "", record_path.parent))
    sequences, cdr3s, passing, near_misses = set(), set(), [], []
    for _, run_dir in sorted(runs):
        run_sequences, run_passing, run_near = run_sequences_and_passing(run_dir)
        sequences |= run_sequences
        cdr3s |= run_cdr3s(run_dir)
        passing += [{"sequence": sequence, "run": run_dir.name,
                     **({"structure": structure} if structure else {})}
                    for sequence, structure in sorted(run_passing.items())]
        near_misses += [{"sequence": sequence, "run": run_dir.name,
                         "rules_passed": entry["rules_passed"],
                         **({"structure": entry["structure"]} if entry["structure"] else {})}
                        for sequence, entry in sorted(run_near.items())]
    near_misses.sort(key=lambda entry: (-entry["rules_passed"], entry["sequence"]))
    return {"sequences": sorted(sequences), "passing": passing, "cdr3s": sorted(cdr3s),
            "near_misses": near_misses[:200], "runs": len(runs)}


def candidate_id(operator, generation, sequence):
    """Deterministic id: the same sequence under one operator names itself."""
    return f"{operator}-g{generation}-{digest(sequence)[:8]}"
