"""The operator registry: named ways to expand an action into candidate specs.

Why a registry: the policy names operators and the loop executes them, so
the expensive part (materialising sequences through `tools.py` or
`generate.py`) must stay separable from the pure expansion that tests can
exercise without GPUs. An operator therefore splits in two: `tool_call`
(what the loop must execute, or None) and `expand` (a pure function from
action, pool view and tool results to specs). A spec is only a sequence
plus the source structure to repack it onto; building structures and
scoring are the loop's uniform job, so no operator reaches reward itself.
"""

from utils import digest

# Amino-acid classes behind the rule-fix table. C and G are structural
# (disulfide / backbone flexibility) and are never picked as mutation sites.
HYDROPHOBIC = frozenset("AILMVFYW")
POLAR = frozenset("STNQ")
PROTECTED = frozenset("CG")

# Data-driven failed-rule -> mutation-direction table; extend the operator
# by adding rows here, not by branching inside it. "from"/"to" name residue
# classes, "sites" names the position pool the fix draws from.
RULE_FIXES = {
    "surface_hydrophobicity": {"sites": "non_cdr", "from": HYDROPHOBIC, "to": POLAR},
    "interface_hydrophobicity": {"sites": "cdr", "from": POLAR, "to": HYDROPHOBIC},
}

DEFAULT_DRAWS = 24
DEFAULT_TEMPERATURE = 0.2
DEFAULT_CHILDREN = 6


def positions_ranges(positions):
    """[26,27,28,51,52] -> "26-28,51-52", the shape `tools.py sample` takes."""
    if not positions:
        return ""
    ranges, start, previous = [], positions[0], positions[0]
    for position in positions[1:]:
        if position == previous + 1:
            previous = position
            continue
        ranges.append((start, previous))
        start = previous = position
    ranges.append((start, previous))
    return ",".join(f"{a}-{b}" if a != b else str(a) for a, b in ranges)


def _candidate_or_seed(view, action):
    candidate_id = action.get("candidate_id")
    if candidate_id:
        for candidate in view.get("candidates") or []:
            if candidate["id"] == candidate_id:
                return candidate
        return None
    return view.get("seed") or None


def _stable_digest(text):
    return int(digest(text)[:8], 16)


def _spec(sequence, source, params):
    return {"sequence": sequence, "source": source, "params": params}


def expand_reproduce(action, view, results=None):
    """Re-score a known passing sequence unchanged: the scoring-chain control.

    `params.structure` carries the historical verified pose when known: the
    loop stages that file instead of repacking, because repack cannot change
    backbone length and some historical passers differ in CDR length.
    """
    params = action.get("params") or {}
    spec = _spec(params["sequence"], params.get("source"),
                 {"from_run": params.get("from_run"), "role": "control"})
    if params.get("structure"):
        spec["structure_path"] = params["structure"]
    return [spec]


def _resample_tool_call(operator):
    def tool_call(action, view):
        parent = _candidate_or_seed(view, action)
        if parent is None or not parent.get("sequence"):
            return None
        positions = parent.get("cdr3_positions") if operator == "resample_pose_cdr3" else parent.get("cdr_positions")
        if not positions:
            return None
        params = action.get("params") or {}
        arguments = {"positions": positions_ranges(positions),
                     "count": params.get("draws", DEFAULT_DRAWS),
                     "temperature": params.get("temperature", DEFAULT_TEMPERATURE),
                     "seed": params.get("seed", 20261019)}
        if parent.get("structure_file"):
            arguments["source"] = parent["structure_file"]
        return {"tool": "sample", "arguments": arguments}
    return tool_call


def _resample_expand(operator):
    def expand(action, view, results=None):
        parent = _candidate_or_seed(view, action)
        if parent is None:
            return []
        params = action.get("params") or {}
        pool_sequences = set(view.get("sequences") or [])
        history = view.get("history") or {}
        known = pool_sequences | set(history.get("sequences") or [])
        parent_cdr3 = parent.get("cdr3")
        known_cdr3s = set(history.get("cdr3s") or [])
        if parent_cdr3:
            known_cdr3s = known_cdr3s | {parent_cdr3}
        require_novel_cdr3 = operator == "resample_pose_cdr3" and params.get("require_novel_cdr3", False)
        specs = []
        for sample in ((results or {}).get("samples") or []):
            sequence = sample.get("sequence")
            if not sequence or sequence == parent.get("sequence") or sequence in known:
                continue
            if require_novel_cdr3:
                cdr3 = _cdr3_of(sequence, parent.get("cdr3_positions"))
                if not cdr3 or cdr3 in known_cdr3s:
                    continue
            specs.append(_spec(sequence, parent.get("structure_file"),
                               {"operator_note": operator,
                                "mutations": sample.get("mutations"),
                                "mpnn_negative_log_likelihood": sample.get("mpnn_negative_log_likelihood")}))
            if len(specs) >= action.get("count", DEFAULT_CHILDREN):
                break
        return specs
    return expand


def _cdr3_of(sequence, cdr3_positions):
    if not sequence or not cdr3_positions or len(sequence) < max(cdr3_positions):
        return None
    return "".join(sequence[i - 1] for i in cdr3_positions)


def _wrong_side(check):
    """True when the check value failed on the side the fix expects."""
    op, value, threshold = check.get("op"), check.get("value"), check.get("threshold")
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
        return False
    if op in ("le", "lt"):
        return value > threshold
    if op in ("ge", "gt"):
        return value < threshold
    return False


def expand_directed_point(action, view, results=None):
    """Rule-targeted point mutations on the parent's sequence.

    The failed rules pick rows of RULE_FIXES; each row picks its position
    pool (CDR for interface fixes, non-CDR for surface fixes) and residue
    class swap. Variants form a ladder: variant k applies the first k
    chosen mutations, from most conservative to the full fix.
    """
    parent = _candidate_or_seed(view, action)
    if parent is None or not parent.get("sequence"):
        return []
    sequence = parent["sequence"]
    checks = parent.get("checks") or {}
    cdr = set(parent.get("cdr_positions") or [])
    chosen, mapped_rules = [], []
    for rule in parent.get("failed_rules") or []:
        table = RULE_FIXES.get(rule)
        if table is None or not _wrong_side(checks.get(rule) or {}):
            continue
        mapped_rules.append(rule)
        sites = cdr if table["sites"] == "cdr" else set(range(1, len(sequence) + 1)) - cdr
        for position in sorted(sites):
            residue = sequence[position - 1]
            if residue in table["from"] and residue not in PROTECTED and position not in [p for p, _ in chosen]:
                chosen.append((position, residue))
    params = action.get("params") or {}
    chosen = chosen[:params.get("max_mutations", 4)]
    if not chosen:
        return []
    to_sets = {rule: sorted(RULE_FIXES[rule]["to"]) for rule in mapped_rules}
    specs = []
    for variant in range(1, min(action.get("count", 1), len(chosen)) + 1):
        mutated, sites = list(sequence), []
        for index, (position, residue) in enumerate(chosen[:variant]):
            rule = next(rule for rule in mapped_rules
                        if residue in RULE_FIXES[rule]["from"] and
                        (position in cdr) == (RULE_FIXES[rule]["sites"] == "cdr"))
            options = to_sets[rule]
            mutated[position - 1] = options[(position + index) % len(options)]
            sites.append([position, residue, mutated[position - 1]])
        specs.append(_spec("".join(mutated), parent.get("structure_file"),
                           {"sites": sites, "rules": mapped_rules, "role": "directed"}))
    return specs


def denovo_tool_call(action, view):
    params = action.get("params") or {}
    return {"tool": "generate",
            "arguments": {"tool": params.get("tool", "boltzgen"), "stage": params.get("stage"),
                          "arguments": params.get("arguments") or [],
                          "timeout": params.get("timeout", 1800)}}


def expand_denovo(action, view, results=None):
    """Generator wrapper; the loop hands over sequences it parsed from the output."""
    specs = []
    for index, sequence in enumerate(((results or {}).get("sequences") or [])):
        if not sequence or sequence in set(view.get("sequences") or []):
            continue
        specs.append(_spec(sequence, None, {"generator_index": index}))
        if len(specs) >= action.get("count", DEFAULT_CHILDREN):
            break
    return specs


OPERATORS = {
    "reproduce": {
        "name": "reproduce", "needs_gpu": False, "tool_call": None,
        "describe": lambda: "Re-score a historical passing sequence unchanged (scoring-chain control).",
        "expand": expand_reproduce},
    "resample_pose_cdr": {
        "name": "resample_pose_cdr", "needs_gpu": False,
        "describe": lambda: "ProteinMPNN resampling of every CDR position on a verified pose (main route).",
        "tool_call": _resample_tool_call("resample_pose_cdr"),
        "expand": _resample_expand("resample_pose_cdr")},
    "resample_pose_cdr3": {
        "name": "resample_pose_cdr3", "needs_gpu": False,
        "describe": lambda: "ProteinMPNN resampling of CDR3 only on a verified pose (novelty route).",
        "tool_call": _resample_tool_call("resample_pose_cdr3"),
        "expand": _resample_expand("resample_pose_cdr3")},
    "directed_point": {
        "name": "directed_point", "needs_gpu": False, "tool_call": None,
        "describe": lambda: "Rule-targeted point mutations from the failed-rule fix table.",
        "expand": expand_directed_point},
    "denovo": {
        "name": "denovo", "needs_gpu": True,
        "describe": lambda: "Wrapped frozen generator (explore quota); params pass through.",
        "tool_call": denovo_tool_call,
        "expand": expand_denovo},
}
