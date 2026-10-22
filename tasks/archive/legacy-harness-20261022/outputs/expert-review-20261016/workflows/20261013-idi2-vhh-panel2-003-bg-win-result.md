# result — bg-win (IDI2 / VHH BoltzGen seed-cognate short-window redesign, panel2-003)

_Generated 2026-10-13 22:15:18 UTC._

## 1. What was done

BoltzGen (`nanobody-anything` protocol, `--steps design` only) short-window generative
redesign of the cognate seed VHH `2pnynano_38813` on the IDI2 seed complex
(`targets/idi2/seed-complex.pdb`). Only the diffusion products
(`<step>/intermediate_designs/*.cif`) were converted to strict single-model A/B PDBs;
inverse-folded / before_refolding outputs were never used (they carry (0,0,0) placeholders).

**Generation arms** (window + `--num_designs`, all `--steps design`, length unchanged):

| arm | window | num_designs | out | unique candidates |
|---|---|---|---|---|
| w115 | 115..120 | 32 | `workers/bg-win/t-w115` | 26 |
| w113 | 113..118 | 32 | `workers/bg-win/t-w113` | 30 |
| w114 | 114..120 | 32 | `workers/bg-win/t-w114` | 16 |
| w115b | 115..121 | 32 | `workers/bg-win/t-w115b` | 7 |
| w116 | 116..122 | 32 | `workers/bg-win/t-w116` | 5 |
| w117 | 117..123 | 32 | `workers/bg-win/t-w117` | 12 |
| w114b | 114..120 | 16 (targeted, feedback-02) | `workers/bg-win/t-w114b` | 13 |

Total prepared candidates: **109** (`candidates-final.json` / `candidates-all3.json`,
`candidates-w114b.json`), split into reward batches of 4 (`batch-*.json`, `batch-manifest.json`).

**Reward**: `python3 /data/fenyiliu/kangti/src/tools.py --context workers/bg-win/context-reward.json
reward --output workers/bg-win/reward-<N> --candidates workers/bg-win/batch-<N>.json`, kept 4 streams
saturated (`reward_scheduler.py`), resuming partial batches with the same file+output.

## 2. Provenance

- Per-candidate source cif, relative mutations and PDB sha256: `candidate-provenance-all3.json`,
  `prov-w114b.json` (also re-recorded inside each `reward-*/metrics.json` under `artifact_provenance`).
- Reward output directories: `workers/bg-win/reward-0` … `reward-14` (plus `reward-smoke` for the
  initial 2-candidate smoke test and `reward-100` … `reward-103` for the final end-of-run streams).
- Structural design files: `workers/bg-win/designs/<id>.pdb`.

## 3. 15/15 and 14/15 candidates

**Evaluated: 61  |  15/15 = 5  |  14/15 = 24**

### 15/15

| id | window | mutations | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|---|---|---|
| `bgw114_design-w114_06` | bgw114 | T118P, S120A | 0.88 | 5.614 | 2.13 | 0.764 | 50.0 | 0.37 | reward-2 |
| `bgw114_design-w114_23` | bgw114 | E116T, T118A, S120A | 0.87 | 5.764 | 2.14 | 0.762 | 47.37 | 0.36 | reward-12 |
| `bgw114b_design-w114_07` | bgw114b | T118P, S120A | 0.88 | 5.614 | 1.91 | 0.764 | 50.0 | 0.37 | reward-9 |
| `bgw115b_design-w115b_05` | bgw115b | T118D, S120A, W121F | 0.85 | 5.74 | 2.9 | 0.747 | 50.0 | 0.34 | reward-103 |
| `bgw116_design-w116_00` | bgw116 | T118P, S120G, W121F | 0.89 | 5.39 | 1.75 | 0.773 | 47.37 | 0.35 | reward-8 |

### 14/15

| id | window | failed rule | mutations | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `bgw113_design-w113_00` | bgw113 | interface_hydrophobicity | W113P, E116K, K117R, T118A | 0.85 | 6.22 | 2.71 | 0.717 | 42.11 | 0.37 | reward-1 |
| `bgw113_design-w113_01` | bgw113 | interface_hydrophobicity | W113P, K117R, T118E, S119D | 0.85 | 6.036 | 2.34 | 0.721 | 42.11 | 0.35 | reward-2 |
| `bgw113_design-w113_09` | bgw113 | interface_hydrophobicity | W113Y, E116Q, T118E | 0.88 | 5.563 | 1.96 | 0.767 | 42.11 | 0.34 | reward-12 |
| `bgw113_design-w113_11` | bgw113 | interface_hydrophobicity | W113Y, E116Q, K117R, T118E | 0.87 | 5.836 | 1.91 | 0.755 | 41.18 | 0.35 | reward-13 |
| `bgw113_design-w113_12` | bgw113 | interface_hydrophobicity | W113F, K117R, T118P, S119E | 0.84 | 6.123 | 1.84 | 0.702 | 35.0 | 0.32 | reward-14 |
| `bgw114_design-w114_16` | bgw114 | interface_hydrophobicity | E116L, T118P, S120G | 0.89 | 5.747 | 1.6 | 0.773 | 38.89 | 0.38 | reward-100 |
| `bgw114b_design-w114_00` | bgw114b | interface_hydrophobicity | T118E, S120A | 0.89 | 5.562 | 1.5 | 0.789 | 44.44 | 0.34 | reward-9 |
| `bgw114b_design-w114_02` | bgw114b | interface_hydrophobicity | E116D, T118V, S120A | 0.89 | 5.668 | 1.8 | 0.775 | 44.44 | 0.35 | reward-10 |
| `bgw114b_design-w114_10` | bgw114b | interface_hydrophobicity | S120A | 0.89 | 5.85 | 2.05 | 0.772 | 44.44 | 0.33 | reward-9 |
| `bgw115_design-w115_02` | bgw115 | interface_hydrophobicity | E116L, K117R, T118P, S119E, S120M | 0.87 | 6.018 | 2.42 | 0.748 | 44.44 | 0.36 | reward-0 |
| `bgw115_design-w115_06` | bgw115 | interface_hydrophobicity | E116Q, K117R, T118P, S119A, S120Q | 0.89 | 5.759 | 2.21 | 0.777 | 44.44 | 0.37 | reward-1 |
| `bgw115_design-w115_18` | bgw115 | interface_hydrophobicity | T118E, S120A | 0.89 | 5.562 | 1.86 | 0.789 | 44.44 | 0.34 | reward-4 |
| `bgw115_design-w115_21` | bgw115 | interface_hydrophobicity | S120A | 0.89 | 5.85 | 2.04 | 0.772 | 44.44 | 0.33 | reward-12 |
| `bgw115_design-w115_28` | bgw115 | interface_hydrophobicity | E116L, T118P, S120A | 0.89 | 5.67 | 1.64 | 0.782 | 44.44 | 0.38 | reward-14 |
| `bgw115b_design-w115b_01` | bgw115b | interface_hydrophobicity | T118P, S120A, W121F | 0.88 | 5.899 | 1.99 | 0.765 | 44.44 | 0.37 | reward-103 |
| `bgw115b_design-w115b_04` | bgw115b | interface_hydrophobicity | K117R, T118P, S120A, W121F | 0.88 | 5.73 | 2.04 | 0.77 | 44.44 | 0.35 | reward-7 |
| `bgw116_design-w116_11` | bgw116 | interface_hydrophobicity | T118E, S120G, W121F | 0.88 | 6.072 | 2.32 | 0.762 | 43.75 | 0.35 | reward-8 |
| `bgw117_design-w117_00` | bgw117 | interface_hydrophobicity | T118E, S120A, W121F, Y123L | 0.88 | 5.46 | 1.36 | 0.776 | 43.75 | 0.34 | reward-0 |
| `bgw117_design-w117_01` | bgw117 | interface_hydrophobicity | T118D, S120A, W121F, Y123L | 0.88 | 5.815 | 2.11 | 0.764 | 43.75 | 0.36 | reward-1 |
| `bgw117_design-w117_03` | bgw117 | interface_hydrophobicity | S119E, S120A, W121F, Y123L | 0.89 | 5.407 | 1.65 | 0.795 | 44.44 | 0.34 | reward-3 |
| `bgw117_design-w117_06` | bgw117 | interface_hydrophobicity | T118P, S120A, W121F, Y123L | 0.87 | 5.71 | 1.56 | 0.752 | 43.75 | 0.36 | reward-4 |
| `bgw117_design-w117_07` | bgw117 | interface_shape_comp | K117R, T118D, S120A, W121F, Y123L | 0.88 | 5.651 | 1.68 | 0.773 | 47.37 | 0.36 | reward-11 |
| `bgw117_design-w117_19` | bgw117 | interface_hydrophobicity | T118P, S120A, W121F, Y123V | 0.88 | 5.805 | 1.82 | 0.78 | 44.44 | 0.37 | reward-7 |
| `bgw117_design-w117_23` | bgw117 | interface_hydrophobicity | T118E, S120A, W121F, D122S, Y123L | 0.88 | 5.458 | 1.61 | 0.786 | 41.18 | 0.34 | reward-8 |

## 4. Failed-metric statistics and errors

- Failed-rule counts over all evaluated candidates:
  - `interface_hydrophobicity`: 38
  - `external_iptm`: 32
  - `external_ptm`: 32
  - `external_pae`: 32
  - `ipsae`: 32
  - `sc_rmsd`: 31
  - `pdockq2`: 31
  - `external_plddt`: 31
  - `interface_shape_comp`: 18
  - `percent_interface_cdr`: 17
  - `binder_near_hotspot`: 16
  - `surface_hydrophobicity`: 14
  - `cdr3_hotspot_contacts`: 12
- Error candidates (recorded, not retried): **0**
- Unscored candidates at write time: **48** of 109 prepared
  (still queued in live batches: 9).

## 5. Environment, tooling and deviations

- `generate.py` enforces boltzgen `minimum_free_gpu_mb=24000`, which cannot lease on a contended
  24564 MiB RTX 4090. Sanctioned fallback used: `run_pipeline.py` with `src.runtime.gpu_lease`
  (threshold 14000); `--protocol nanobody-anything`, `--use_kernels false`,
  `--cache assets/models/boltzgen`, cleared PYTHONPATH, cwd = worker dir — identical to the entry point.
- Reward context deviation (`context-reward.json`): `minimum_free_gpu_mb` 20000 -> 14000 and
  `host` GPU-node002 -> `bg-win` (dedicated lease namespace, as in panel2-002);
  `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` 4 -> 1 (4-core host running 4 reward streams).
  The pinned reward calculator fields used for resume were NOT modified.
- Host had only 4 usable cores shared with worker B; reward throughput was CPU-bound (~11 min/candidate
  per stream at 4 streams vs ~6.7 min single-stream in panel2-001).
- Reward streams: 3 -> 4 (feedback-02); a targeted w114 arm (16 designs) was added per feedback-02.
- Reward concurrency kept at 4; no `AF3 failed` errors were observed during the run, and no candidate
  was submitted with a mismatched A/B chain or binder sequence (all 61 evaluations validated).
- **Bookkeeping bug (honest record)**: the queue priority was applied by re-ordering
  `batch-manifest.json`, which broke the manifest-index -> `reward-<i>` mapping in
  `reward_scheduler.py`. One batch (`batch-6.json`) was therefore evaluated twice
  (`reward-6` and `reward-12`; candidate `bgw114_design-w114_23`, identical metrics), and several
  late batches were never launched. This is why 48 of 109 candidates were never scored. No metric was
  changed or deleted; the duplicate is preserved in the raw `reward-*/metrics.json` and removed by
  candidate id only in the summary counts here.
- Between 21:59 and 22:14, with all streams idle and the 22:00 cut-off imminent, four fresh streams were
  started on unscored candidates (`batch-100..103` -> `reward-100..103`) so no reward stream idled.

## 6. Next steps

- The dominant near-miss is `interface_hydrophobicity` (43.8-44.4, threshold 45 = 8/18 -> 9/19).
  Screens should target binder interface positions 117/119/120/122 (and, more aggressively,
  99-107) with hydrophobic identities; a design with 9 hydrophobic interface residues passes.
- Score the remaining prepared candidates (same batches, same output dirs).
- ~40% of designs adopt a non-cognate pose (sc_rmsd > 20, ipTM < 0.3); pre-filtering on AF3 ipTM
  before the expensive PyRosetta step would roughly double usable throughput.
