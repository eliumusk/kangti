All sub-agents completed; no orphaned processes; evidence verified. Final summary below.

**Outcome**
- Route B (conservative optimization) produced **3 official 15/15 candidates**: `rb-s31r` (S31R), `r1-p103LW` (L103W), `r1-p102DY-retry` (D102Y) — three independent single-point mechanisms on the historical `bgcd86_design_012` lineage.
- Route A (pose-anchored generative) produced **0× 15/15** in 65 evaluated candidates, but **2× 14/15** that clear all six inference gates and miss only `interface_hydrophobicity` (43.75 vs ≥45).

**What was run**
- Two native sub-agents, one per route, each with a self-contained `task-01.md`; five written feedback rounds fed back after reading real result files. No nested agents. All sub-agents are in terminal `completed` state.
- Route A: BoltzGen `nanobody-anything`, hotspot `43,50,34`, caplacizumab 7eow scaffold, pose anchored — `native-100` finished design/inverse-folding/folding (100/100/100), then 11 reward batches.
- Route B: sequence-level search on the anchored 012 pose (213-sequence single-point screen) plus official reward confirmation.
- Two口径 findings that reshaped both routes mid-run: this revision's reward is a **two-stage funnel** (any of the 6 AF3 gates failing short-circuits the 9 geometry gates to `not_evaluated`), and **AF3 receives only sequences** (target-MSA, no templates), so `ipsae`/`ipTM`/`pTM`/`PAE`/`pLDDT`/`pDockQ2` are pure functions of the binder sequence — backbone/pose changes cannot move them.

**Evidence paths**
- Route B: `workers/route-b-conservative/result.md`, three passes in `reward-1/reward-report.json`, `reward-2/`, `reward-4/`; full screen in `scan-table.csv` / `scan-table.md` / `position-map.md`.
- Route A: `workers/route-a-anchored-gen/result.md`, `reward-summary.json`, `reward-t1/` (`t1-relax` 14/15), `reward-t2/` (`t2-ctl2` 14/15), `reward-r2a|r2b/` (13/15), `native-100/`, `run-a1.sh`.

**Metrics that did not pass**
- Route A blocker: `interface_hydrophobicity` 43.75 (≥45) on both 14/15s — 1.25 pp short; `sc_rmsd` was fixed (6.33 → 5.90) by PyRosetta FastRelax. On the passing backbone, only position 102 tolerated hydrophobic swaps (best `D102L` ipsae 0.5293, 0.071 short of 0.6); CDR1/framework aromatics collapsed ipTM to 0.19–0.31, deep interface positions collapsed ipsae below 0.21.
- Route A generative batch: best `bgn100_design_51` fails only `ipsae` (0.4534); `bgn100_design_89` ipTM 0.74 + ipsae 0.4948.
- Route B near misses: `S99T` 0.5895, `L108M` 0.5654, `S31R+L103W` 0.5991 — benign single points **do not stack**.
- `reward-3` never landed (attempt-02 sat in `waiting_gpu`); it is recorded as unfinished with its resume command, not as a failure.
- Infra: both sessions were interrupted once by 502s and resumed; no work was lost.

**Next steps**
- Route B: build on the position-102 inlet and the L103W/D102Y mechanisms; keep screening one site at a time (combinations don't add) and avoid tuning candidates within 0.01 of the ipsae line.
- Route A: pair the proven FastRelax rebuild (`sc_rmsd` → 5.90, inference-neutral) with one sequence-side polar→hydrophobic swap to lift `interface_hydrophobicity` past 45; `t2-D102L` (only `ipsae` failing, 0.5293) is the best base.
- Resume `reward-3` with the existing `candidates-reward-3.json` when GPUs are free.

All numbers above are fresh-AF3 + PyRosetta structural screening scores, **not** experimental binding, affinity, or functional evidence.