"""The policy interface and the v0 near-miss heuristic.

Why a pure function over JSON dicts: the policy is the pluggable brain of
the loop, and the only boundary a future LLM/MASS planner has to honour is
`plan(view, budget) -> actions` over `schema_version: 1` documents. No
subprocesses, no disk, no clocks — the same input must give the same plan.

v0 `near-miss` spends its exploit quota on near-passers (13-14 of 15
rules), routed by what they failed: confidence-only failures get a fresh
CDR resampling on the verified pose, the hydrophobicity failures get the
rule-fix mutation table, and pose failures (sc_rmsd) are visited only half
as often because sequence tweaks cannot rescue a bad pose. Explore resamples
CDR3 on verified poses (a CDR3 unseen in history counts as new), control
re-scores historical passers, and when the pool is empty the seed pose
bootstraps the first round.
"""
from typing import Protocol

from .budget import allocate
from .operators import RULE_FIXES
from utils import digest

SCHEMA_VERSION = 1

CONFIDENCE_RULES = frozenset({"ipsae", "external_iptm", "external_ptm", "external_pae", "pdockq2"})
# Sequence-level edits cannot fix a failed pose; down-weight these parents.
POSE_RULES = frozenset({"sc_rmsd"})
# Bootstrap attempts on the bare seed pose before declaring a site barren.
MAX_BOOTSTRAPS = 8


class Policy(Protocol):
    def plan(self, view: dict, budget: dict) -> list: ...


def _stable_digest(text):
    return int(digest(text)[:8], 16)


class NearMissPolicy:
    name = "near-miss"

    def __init__(self, near_miss_min=13, temperature=0.2, draws=24, children=6,
                 max_actions=24):
        self.near_miss_min = near_miss_min
        self.temperature = temperature
        self.draws = draws
        self.children = children
        # Each action is a batch of up to `children` candidates and rounds
        # repeat anyway, so the slot budget is capped: a round must not plan
        # more tool calls than the host can chew through.
        self.max_actions = max_actions

    def plan(self, view, budget):
        remaining = budget["candidates"]["remaining"]
        if remaining <= 0:
            return []
        allocation = allocate(min(remaining, self.max_actions), budget.get("quota"))
        actions = self._exploit(view, allocation["exploit"])
        actions += self._explore(view, allocation["explore"] + allocation["exploit"] - len(actions))
        control = self._control(view, allocation["control"], view.get("sequences") or [])
        actions += control
        # Control has no backlog of its own: when history passers run out, its
        # slots go back to exploit rather than being wasted.
        unused = allocation["control"] - len(control)
        if unused > 0:
            used = {action.get("candidate_id") for action in actions}
            actions += self._exploit(view, unused, exclude=used)
        return [action for action in actions if action is not None]

    def _exploit(self, view, slots, exclude=None):
        actions = []
        for candidate in view.get("near_misses") or []:
            if len(actions) >= slots:
                break
            if exclude and candidate["id"] in exclude:
                continue
            operator = self._operator_for(candidate)
            if operator is None:
                continue
            actions.append({"operator": operator, "candidate_id": candidate["id"],
                            "params": self._params(candidate)})
        return actions

    def _operator_for(self, candidate):
        failed = set(candidate.get("failed_rules") or [])
        structural = failed - CONFIDENCE_RULES
        pose_burden = structural & POSE_RULES
        if pose_burden and not _stable_digest(candidate["id"]) % 2:
            return None
        if structural & set(RULE_FIXES):
            return "directed_point"
        if failed and failed <= CONFIDENCE_RULES:
            if _stable_digest(candidate["id"]) % 2:
                return "resample_pose_cdr3"
            return "resample_pose_cdr"
        if pose_burden:
            # Only the pose failed: a fresh CDR3 sample is the cheap retry.
            return "resample_pose_cdr3"
        return None

    def _params(self, candidate):
        return {"temperature": self.temperature, "draws": self.draws, "count": self.children,
                "seed": 20261019 + _stable_digest(candidate["id"]) % 100000,
                "require_novel_cdr3": False}

    def _explore(self, view, slots):
        actions = []
        parents = view.get("parents") or []
        # Resampling with the same seed on the same parent reproduces the same
        # MPNN draws, which the pool then filters as known: without a per-round
        # salt the loop would stall on any site whose parents stop changing.
        rounds_seen = max([c.get("round") or 0 for c in view.get("candidates") or []] or [0])
        seed_used = False
        for index in range(slots):
            if parents:
                parent = parents[index % len(parents)]
                actions.append({"operator": "resample_pose_cdr3", "candidate_id": parent["id"],
                                "params": {"temperature": self.temperature, "draws": self.draws,
                                           "count": self.children, "require_novel_cdr3": True,
                                           "seed": 20261019 + (_stable_digest(parent["id"] + ":explore")
                                                               + rounds_seen * 7919) % 100000}})
            elif view.get("seed") and not seed_used:
                # Bootstrap: nothing scored yet, so resample every CDR on the seed pose.
                # Each empty round escalates the seed and temperature; after
                # MAX_BOOTSTRAPS fruitless rounds the site is genuinely barren
                # and the policy returns nothing rather than burning GPU.
                seed_used = True
                bootstraps = sum(1 for c in view.get("candidates") or []
                                 if c["operator"] == "resample_pose_cdr" and not c.get("parent_id"))
                n = bootstraps // max(1, self.children)
                if n >= MAX_BOOTSTRAPS:
                    continue
                actions.append({"operator": "resample_pose_cdr", "candidate_id": None,
                                "params": {"temperature": min(0.2 + 0.1 * n, 0.5),
                                           "draws": self.draws, "count": self.children,
                                           "seed": 20261019 + n * 7919,
                                           "require_novel_cdr3": False}})
        return actions

    def _control(self, view, slots, pool_sequences):
        actions = []
        for entry in (view.get("history") or {}).get("passing") or []:
            if len(actions) >= slots:
                break
            if entry["sequence"] in pool_sequences:
                continue
            params = {"sequence": entry["sequence"], "from_run": entry["run"], "count": 1}
            if entry.get("structure"):
                params["structure"] = entry["structure"]
            actions.append({"operator": "reproduce", "candidate_id": None, "params": params})
        return actions


POLICIES = {NearMissPolicy.name: NearMissPolicy}
