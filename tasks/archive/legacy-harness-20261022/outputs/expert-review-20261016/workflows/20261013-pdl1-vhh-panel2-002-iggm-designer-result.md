# worker iggm-designer — result (task-01 + task-02 + task-03)

All numbers are from tools that actually ran (fresh AF3 + PyRosetta, `prediction_executed=true`);
nothing is extrapolated. Screening scores are a structural screening protocol, **not**
experimental binding evidence. Pending candidates and failures are kept as-is.
Final check: 2026-10-13T21:44Z.

## 0. Environment fix (blocking, resolved and kept)
The shared `assets/envs/iggm` venv is broken in this container: `bin/python` symlinks to
`/home/fenyi/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, which does
not exist here and `/home` is read-only. `src/generate.py` therefore refuses to launch IgGM
(`entry()` requires the entry path to be a file). Workaround: installed uv cpython 3.10.22 under
`workers/iggm-designer/tools/pythons/` and ran `assets/sources/iggm/design.py` with the venv
site-packages on `PYTHONPATH` via `scripts/run_iggm.py`, which leases GPUs through
`src/runtime.gpu_lease` (same lock files / host name as the entry point). IgGM weights symlink
`runs/<run>/checkpoints` created as `prepare_iggm` does.

## 1. IgGM capability check
- `--run_task inverse_design` **writes only FASTA** (`design.py` calls `_output_to_pdb` only for
  `design`/`fr_design`). Output is sequence-only, length-preserving (127 aa).
- Inside the model `inverse_design` sets `mask_ab=0` for the binder and never loads binder
  coordinates (`predict()` loads only chain `ids[-1]`); the binder sits at zero coordinates.
  **IgGM inverse_design is not pose-anchored** — it designs CDRs from the antigen + framework
  sequence alone.
- Smoke (mpnn-008 anchor, CDR3 97-117 as X, 2 samples, gpu4): 47.5 s → `mpnn-008_CDR3_{0,1}.fasta`.

## 2. P0 pose-attribution diagnostic — `pose-diagnostic.json`, `scripts/pose_diagnostic.py`
Chain-A-superimposed binder (chain B) CA RMSD vs the input anchor:

| comparison | RMSD |
|---|---|
| repacked design structure vs anchor | **0.00 Å** |
| AF3 prediction vs anchor (cdr3-0) | **21.70 Å** |
| AF3 prediction vs anchor (cdr3-1) | **20.33 Å** |
| IgGM `design`-task output vs anchor | **3.96 Å** |

The design-side pose equals the anchor to machine precision (repack preserves backbone), and
AF3 re-docks the novel CDR3 by ~21 Å (equal to the reported `sc_rmsd`). So the IgGM failure is
**AF3 re-docking of de-novo CDR3 sequences**, not a design-side pose shift — the same failure
class as from-scratch co-folding. `sc_rmsd<6` is not reachable this way; IgGM CDR redesign was
reduced to representative sampling and the GPU budget moved to the proven pool.

## 3. IgGM batches and actual scores
Generated (inverse_design, epitope 44 49 96, 12 samples each): `iggm/gen_mpnn-008_CDR3`,
`iggm/gen_mpnn-008_CDR_All`, `iggm/gen_fw-s9b_CDR3`, `iggm/gen_fw-s9b_CDR_All`
(~12 valid 127-aa sequences each; `fw-s9b_CDR3` rerun logged in its `run/`).
Each candidate was repacked onto its anchor (`scripts/repack.py`), IMGT-numbered
(`tools.py number`, `chain_type=H`, `error=null`), then scored fresh.
**IgGM fresh scores: 6/15, 5/15 (smoke) and 7/15 (one representative)** — 3 candidates total,
all failing `sc_rmsd`/`ipsae`/`external_iptm`. Deliberately not scaled (see §2);
`iggm/gen_*` holds 4×12 generated sequences, most unscored.

## 4. Proven-pool fresh scoring (main line, task-02 P1 / task-03)
`scripts/prepare_p3.py` stages unscored conservative `fw-*` designs from
`20261013-pdl1-vhh-night-n006-001`. Dedupe set = panel2-001 `aggregate_reward.json` `rows[].id`
∪ every `workers/*/reward*/metrics.json` `candidates[].id` in **both** runs, compared on bare and
`n6-`/`p3-`/`iggm-` prefixed ids, plus an already-scored-sequence filter.
144 `fw-*` → **95 staged** (49 skipped as already scored); priority fw-s9b → fw-s10 → fw-s11 → fw-s9a.
`scripts/prepare_other.py` additionally staged 107 unscored `s5x-*`/`w1*`/`w2*` designs.
`scripts/summarize.py` re-evaluates the 15 context rules over every `reward-*/metrics.json`.

Repack fix (`scripts/repack.py`): both anchors carry a **B33-B106 disulfide inside CDR1/CDR3**;
`PyRosetta mutate_residue` silently refuses to change a `CYS:disulfide`, so `biology.repack.build`
left position 106 unchanged (sequence mismatch). The script breaks a disulfide first whenever a
mutation removes one of its cysteines, then repacks (6 Å shell). The 4 IgGM `CDR_All` designs that
hit this were rebuilt with the fixed script.

## 5. Results — this worker, fresh AF3
**99 candidates with real metrics** (100 records total; one in-flight record
`p3-fw-s10-mpnn-061` from a killed call has empty metrics and was re-scored later).

15-item pass-count distribution:
`15/15 × 1`, `14/15 × 7`, `13/15 × 20`, `12/15 × 22`, `11/15 × 14`, `10/15 × 9`, `9/15 × 13`,
`8/15 × 5`, `7/15 × 3`, `6/15 × 2`, `5/15 × 3`.
Proven pool (`p3-*`): **96** fresh. IgGM: 3.
Run-wide aggregate (both workers, `aggregate_reward.py 'workers/*/reward*/metrics.json' 'workers/*/*/reward*/metrics.json'`):
177 measured; the single `15/15` and `14/15 × 7` of the `14/15 × 8` are from this worker; `pending_candidates` summed 249.

Top candidates (fresh, this run):
- **15/15 `p3-fw-s9a-mpnn-038`** — ipsae 0.684, ipTM 0.83, pTM 0.89, PAE 3.57, sc_rmsd 1.83, pDockQ2 0.819, surf_hyd 0.38. `reward-r0/metrics.json`
- 14/15 `p3-fw-s9a-mpnn-029` ipsae 0.625 (fail surf_hyd 0.46); `p3-fw-s9a-mpnn-024` ipsae 0.685, sc 1.18 (fail surf_hyd 0.46); `p3-fw-s9a-mpnn-006` ipsae 0.622 (fail surf_hyd 0.42)
- 14/15 `p3-fw-s9b-mpnn-051` ipsae 0.603, sc 1.53 (fail surf_hyd 0.44); `p3-fw-s9b-mpnn-020` (fail ipsae 0.595 only); `p3-fw-s9b-mpnn-022` ipsae 0.611 (fail surf_hyd 0.51)
- 14/15 `p3-fw-s11-mpnn-038` ipsae 0.619, sc 2.02 (fail surf_hyd 0.48)
- 13/15 ×20, mostly `ipsae` (0.39–0.74) + `surface_hydrophobicity`; two add sc_rmsd/interface_hbonds (`p3-fw-s10-mpnn-059` ipsae 0.736 but sc 13.41).

The two dominant residual gates across the pool are **`ipsae`** (90/100) and
**`surface_hydrophobicity`** (83/100); `external_iptm` (63) and `external_ptm` (46) follow.
"Closest to the gate" (only `surface_hydrophobicity` left, ipsae already ≥0.6):
`p3-fw-s9a-mpnn-029/024/006`, `p3-fw-s9b-mpnn-051/022`, `p3-fw-s11-mpnn-038`.
Closest with only `ipsae` left: `p3-fw-s9b-mpnn-020` (0.595), `p3-fw-s11-mpnn-023` (0.5998).

## 6. BoltzGen / BindCraft2 (P2) — NOT attempted
No run was started. Reason (resource): for the whole window all 8 GPUs were continuously
lock-held by the peer worker's reward streams plus mine (at peak peer held 6–9 reward jobs);
a 24 GB GPU was never free, and both are 24 GB tools. The instruction gated P2 on an empty
reward queue, which never happened (53 proven candidates still pending at the end). No result is
claimed for either tool.

## 7. Not done / next steps
- **53 proven-pool candidates remain pending** (in `reward-*/metrics.json` `pending_candidates`,
  e.g. the unstarted `r1/r3` tails and the staged `proven2/` `s5x-*`/`w1*`/`w2*` set of 107).
  Re-run e.g. `python3 src/tools.py reward --output workers/iggm-designer/reward-s9a2 --candidates workers/iggm-designer/candidates-s9a2.json`
  to continue; `aggregate_reward.py 'workers/*/reward*/metrics.json' 'workers/*/*/reward*/metrics.json'` for the totals.
- Highest expected yield next: finish `p3-fw-s9a-*`/`p3-fw-s9b-*` (the 15/15 and most 14/15 come
  from `fw-s9a`/`fw-s9b`), then the staged `s5x-*`/`w1*`/`w2*` set.
- The `surface_hydrophobicity` (≤0.40) gate is the last wall for ~6 near-passes; a targeted
  apolar-to-polar surface mutation on those sequences (design first, then fresh reward) is the
  obvious next experiment — do not treat any of these as validated binders.
- IgGM: sequences generated (4×12) are archived; IgGM inverse_design is not pose-anchored here,
  so further CDR-redesign scaling is not recommended.

## 8. Kept artifacts
`anchors/*.pdb` (+sha256), `iggm/inputs/*` and `iggm/gen_*`, `iggm/designtask_*`,
`designs/`, `number/`, `proven/` (+`provenance-p3.json`), `proven2/` (+`provenance-other.json`),
`candidates-*.json`, `reward-*/{metrics.json,attempt-*/}`, `pose-diagnostic.json`,
`summary-rows.json`, `scripts/*.py`, `tools/` (uv + cpython 3.10.22 install record),
and this `result.md`.
