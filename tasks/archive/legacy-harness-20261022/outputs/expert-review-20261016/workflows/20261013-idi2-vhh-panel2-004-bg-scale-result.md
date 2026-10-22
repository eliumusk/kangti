# result — bg-scale (IDI2 / VHH BoltzGen seed-cognate CDR3-family short-window redesign, panel2-004)

_Generated 2026-10-14 01:06:43 UTC._

## 0. Bottom line
- Designs generated (raw BoltzGen diffusion cifs): **208** across 13 windows; unique candidate sequences prepared: **154**.
- Submitted to fresh reward: **62**; scored: **60**; errored: 2; still pending at write time: 6.
- **15/15 = 10**  |  **14/15 = 23**.
- These are fresh AF3 + PyRosetta structural screening metrics (the 15 rules in `context.json`), NOT experimental binding evidence.

## 1. What was done
BoltzGen (`nanobody-anything`, `--steps design` only) short-window, length-preserving generative redesign of the cognate seed VHH `2pnynano_38813` on `targets/idi2/seed-complex.pdb` (chain B scaffold, chain A antigen, binding_types A: 177,184,187). Only diffusion products (`<step>/intermediate_designs/*.cif`) were converted to strict single-model A/B PDBs (antigen chain A first, binder chain B second, B sequence identical to the candidate JSON); inverse-folded/`before_refolding` outputs (0,0,0 side-chain placeholders) were never used.

## 2. Windows and yield
| window tag | res_index (1-based) | raw cifs generated | unique candidates | evaluated | 15/15 | 14/15 |
|---|---|---|---|---|---|---|
| w108 | 108..113 | 16 | 16 | 0 | 0 | 0 |
| w109 | 109..115 | 16 | 16 | 0 | 0 | 0 |
| w110 | 110..116 | 16 | 15 | 0 | 0 | 0 |
| w111 | 111..117 | 16 | 14 | 0 | 0 | 0 |
| w112 | 112..118 | 16 | 16 | 0 | 0 | 0 |
| w113 | 113..119 | 16 | 15 | 8 | 0 | 4 |
| w114 | 114..120 | 16 | 15 | 15 | 1 | 3 |
| w115 | 115..121 | 16 | 10 | 10 | 4 | 5 |
| w115r1 | 115..121 | 16 | 4 | 4 | 0 | 1 |
| w115r2 | 115..121 | 16 | 9 | 9 | 5 | 1 |
| w116 | 116..122 | 16 | 10 | 10 | 0 | 6 |
| w117 | 117..123 | 16 | 9 | 4 | 0 | 3 |
| w118 | 118..123 | 16 | 5 | 0 | 0 | 0 |
| **total** | | **208** | **154** | **60** | **10** | **23** |

## 3. 15/15 candidates
| id | window | mutations vs seed | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|---|---|---|
| `bgw114_design-w114_15` | bgw114 | S119A, S120A | 0.89 | 5.902 | 2.0 | 0.78 | 52.94 | 0.37 | `workers/bg-scale/reward-90` |
| `bgw115_design-w115_04` | bgw115 | E116L, T118P, S120A, W121F | 0.88 | 5.764 | 1.83 | 0.764 | 47.06 | 0.38 | `workers/bg-scale/reward-4` |
| `bgw115_design-w115_12` | bgw115 | E116S, K117R, T118P, S120A, W121F | 0.9 | 5.335 | 2.15 | 0.807 | 50.0 | 0.35 | `workers/bg-scale/reward-5` |
| `bgw115_design-w115_13` | bgw115 | E116T, T118A, S120A, W121F | 0.9 | 5.388 | 1.89 | 0.804 | 50.0 | 0.38 | `workers/bg-scale/reward-5` |
| `bgw115_design-w115_14` | bgw115 | E116A, T118E, S119G, S120A, W121F | 0.88 | 5.88 | 2.15 | 0.786 | 47.37 | 0.38 | `workers/bg-scale/reward-6` |
| `bgw115r2_design-w115r2_00` | bgw115r2 | T118D, S120A, W121F | 0.85 | 5.74 | 2.34 | 0.747 | 50.0 | 0.34 | `workers/bg-scale/reward-94` |
| `bgw115r2_design-w115r2_02` | bgw115r2 | T118P, S119A, S120A, W121F | 0.89 | 5.558 | 1.8 | 0.778 | 47.06 | 0.38 | `workers/bg-scale/reward-95` |
| `bgw115r2_design-w115r2_05` | bgw115r2 | E116K, T118D, S119A, S120A, W121F | 0.88 | 5.607 | 2.63 | 0.776 | 52.38 | 0.35 | `workers/bg-scale/reward-95` |
| `bgw115r2_design-w115r2_12` | bgw115r2 | E116L, T118E, S120A, W121F | 0.88 | 5.755 | 1.96 | 0.777 | 47.37 | 0.34 | `workers/bg-scale/reward-97` |
| `bgw115r2_design-w115r2_15` | bgw115r2 | E116T, S119G, S120A, W121F | 0.86 | 5.929 | 2.24 | 0.72 | 47.37 | 0.36 | `workers/bg-scale/reward-98` |

## 4. 14/15 candidates
| id | window | failed rule | mutations vs seed | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `bgw113_design-w113_00` | bgw113 | interface_hydrophobicity | W113S, E116L, K117R, T118E | 0.86 | 6.055 | 1.91 | 0.73 | 33.33 | 0.34 | `workers/bg-scale/reward-19` |
| `bgw113_design-w113_01` | bgw113 | interface_hydrophobicity | W113P, T118E | 0.86 | 5.969 | 1.75 | 0.737 | 38.89 | 0.34 | `workers/bg-scale/reward-19` |
| `bgw113_design-w113_02` | bgw113 | interface_hydrophobicity | W113Y, K117R, T118L | 0.88 | 5.955 | 1.59 | 0.756 | 36.84 | 0.35 | `workers/bg-scale/reward-19` |
| `bgw113_design-w113_08` | bgw113 | interface_hydrophobicity | W113A, E116L, T118P | 0.85 | 6.075 | 1.8 | 0.709 | 42.11 | 0.37 | `workers/bg-scale/reward-21` |
| `bgw114_design-w114_01` | bgw114 | interface_hydrophobicity | T118E, S120A | 0.89 | 5.562 | 2.01 | 0.789 | 44.44 | 0.34 | `workers/bg-scale/reward-0` |
| `bgw114_design-w114_10` | bgw114 | interface_hydrophobicity | E116L, T118P, S120A | 0.89 | 5.67 | 1.52 | 0.782 | 44.44 | 0.38 | `workers/bg-scale/reward-1` |
| `bgw114_design-w114_13` | bgw114 | interface_hydrophobicity | F114R, E116L, T118P, S119G, S120A | 0.88 | 5.788 | 1.84 | 0.75 | 38.89 | 0.35 | `workers/bg-scale/reward-3` |
| `bgw115_design-w115_01` | bgw115 | interface_hydrophobicity | T118E, S120A, W121F | 0.89 | 5.791 | 2.28 | 0.786 | 44.44 | 0.35 | `workers/bg-scale/reward-4` |
| `bgw115_design-w115_02` | bgw115 | interface_hydrophobicity | S120A, W121F | 0.89 | 5.4 | 1.54 | 0.778 | 44.44 | 0.34 | `workers/bg-scale/reward-4` |
| `bgw115_design-w115_08` | bgw115 | interface_hydrophobicity | E116T, T118P, S120A, W121F | 0.89 | 5.753 | 1.66 | 0.779 | 44.44 | 0.35 | `workers/bg-scale/reward-5` |
| `bgw115_design-w115_11` | bgw115 | interface_hydrophobicity | L115M, E116S, T118P, S120A, W121F | 0.89 | 5.556 | 1.78 | 0.788 | 43.75 | 0.35 | `workers/bg-scale/reward-5` |
| `bgw115_design-w115_15` | bgw115 | interface_hydrophobicity | T118P, S119G, S120A, W121F | 0.89 | 5.593 | 1.68 | 0.777 | 44.44 | 0.37 | `workers/bg-scale/reward-6` |
| `bgw115r1_design-w115r1_03` | bgw115r1 | interface_hydrophobicity | E116S, T118E, S120A, W121F | 0.88 | 5.592 | 1.72 | 0.778 | 44.44 | 0.34 | `workers/bg-scale/reward-92` |
| `bgw115r2_design-w115r2_08` | bgw115r2 | interface_hydrophobicity | E116T, T118E, S120A, W121F | 0.89 | 5.677 | 1.69 | 0.788 | 41.18 | 0.33 | `workers/bg-scale/reward-96` |
| `bgw116_design-w116_01` | bgw116 | interface_hydrophobicity | T118E, S120A, W121F, D122N | 0.88 | 5.565 | 1.92 | 0.77 | 41.18 | 0.34 | `workers/bg-scale/reward-8` |
| `bgw116_design-w116_02` | bgw116 | interface_hydrophobicity | E116Q, T118E, S120A, W121F | 0.89 | 5.538 | 1.66 | 0.793 | 42.11 | 0.34 | `workers/bg-scale/reward-8` |
| `bgw116_design-w116_03` | bgw116 | interface_hydrophobicity | T118P, S120A, W121F | 0.88 | 5.899 | 2.09 | 0.765 | 44.44 | 0.37 | `workers/bg-scale/reward-8` |
| `bgw116_design-w116_05` | bgw116 | interface_hydrophobicity | T118E, S120A, W121F, D122S | 0.87 | 5.567 | 2.37 | 0.771 | 41.18 | 0.33 | `workers/bg-scale/reward-9` |
| `bgw116_design-w116_09` | bgw116 | interface_hydrophobicity | E116S, T118P, S120A, W121F | 0.9 | 5.504 | 2.02 | 0.805 | 44.44 | 0.36 | `workers/bg-scale/reward-10` |
| `bgw116_design-w116_13` | bgw116 | interface_hydrophobicity | T118E, S120G, W121F | 0.88 | 6.072 | 2.3 | 0.762 | 43.75 | 0.35 | `workers/bg-scale/reward-11` |
| `bgw117_design-w117_01` | bgw117 | interface_hydrophobicity | T118E, S120A, W121F, Y123L | 0.88 | 5.46 | 1.1 | 0.776 | 43.75 | 0.34 | `workers/bg-scale/reward-12` |
| `bgw117_design-w117_03` | bgw117 | interface_hydrophobicity | T118P, S120A, W121F, Y123V | 0.88 | 5.805 | 1.91 | 0.78 | 44.44 | 0.37 | `workers/bg-scale/reward-12` |
| `bgw117_design-w117_04` | bgw117 | interface_hydrophobicity | S120A, W121F, Y123L | 0.88 | 5.466 | 1.44 | 0.779 | 43.75 | 0.35 | `workers/bg-scale/reward-12` |

## 5. Failed-metric distribution (all scored candidates)
- interface_hydrophobicity=35, sc_rmsd=27, pdockq2=27, external_plddt=27, external_iptm=27, external_ptm=27, external_pae=27, ipsae=27, surface_hydrophobicity=19, percent_interface_cdr=18, cdr3_hotspot_contacts=17, binder_near_hotspot=16, interface_shape_comp=15
- of the 23 14/15 candidates, **23 fail only `interface_hydrophobicity`** (values 33.33-44.44, threshold 45)
- catastrophic pose failures (all of sc_rmsd/pdockq2/iptm/ptm/pae/ipsae/plddt failing together): 27 of 60

## 6. Errors and handling
- `reward-0`: `bgw114_design-w114_15` -> RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-004/workers/bg-scale/reward-0/candidates/bgw114_design
- `reward-20`: `bgw113_design-w113_06` -> RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-004/workers/bg-scale/reward-20/candidates/bgw113_de

## 7. Environment / deviations
- `generate.py` entry enforces boltzgen `minimum_free_gpu_mb=24000`, which cannot lease on a contended 24564 MiB RTX 4090. Sanctioned fallback `run_pipeline.py` used `src/runtime.py:gpu_lease` (threshold 14000, host namespace `bg-scale`), with the same protocol/`--use_kernels false`/`--cache assets/models/boltzgen`/cleared PYTHONPATH/cwd as the entry point. No docker wrapper.
- Reward context deviation (`workers/bg-scale/context-reward.json`): `minimum_free_gpu_mb` 20000 -> 14000, `host` GPU-node002 -> `bg-scale`, `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` 4 -> 1 (4-core host shared with worker B). Pinned calculator/reward snapshot fields unchanged.
- Reward concurrency capped at 3 streams (task rule). The host container has only a 32 GiB cgroup memory limit shared with worker B (2 reward streams + up to 2 BoltzGen jobs); concurrent JAX compilation spikes hit it. One candidate (`bgw114_design-w114_15`) was OOM-killed on the first launch; it was re-run in a fresh output (`reward-90`) and scored 15/15. `cat /sys/fs/cgroup/memory.events` recorded `oom_kill 1` for the whole run.
- `reward-20:bgw113_design-w113_06` shows `AF3 cancelled`: that is a deliberate SIGTERM from this worker during the 01:06 shutdown (in-flight streams were stopped so no orphan AF3/Rosetta processes survived); it is not a tool failure.
- Incidental cross-worker interference (recorded honestly): while tearing down my own reward process groups at ~01:06 the pattern-based kill also terminated one AF3 child (PID 30365, `workers/alt-gen2/reward-c1h`). Worker B's `tools.py` will record that candidate as failed; it can be re-run with a fresh `--output`. No worker-B files were modified.

## 8. Not done / next steps
- Windows `96..102`, `99..105`, `101..107`, `103..109` were prepared in `make_yamls.py` but not generated (time/CPU budget); the CDR3 N-terminal sub-windows remain unexplored in panel2-004.
- Reward throughput is CPU-bound (host has 4 cores shared with worker B, `/proc/loadavg` ~7.6). Observed ~3-7 min/candidate/stream with 3 streams (AF3 inference itself is only 55-100 s/candidate; most time is numbering + PyRosetta relaxation + ipSAE on a saturated CPU). 60 scored in ~2 h 25 m.
- 94 of the 154 prepared candidates were never scored (queue deeper than the reward budget); 6 batches were still `pending_candidates` at shutdown.
- The run-level goal of >=8x15/15 was met by this worker alone (10x15/15); >=160 designs generated (208 raw cifs) and >=70 submitted (62) were not both met - only 60 were scored.
- `115..121` repeats (`w115r1`/`w115r2`) confirmed the window was the highest-yield arm (5x15/15, 1x14/15 out of 13 unique designs evaluated).
- Next: raise `interface_hydrophobicity` deterministically (a single extra hydrophobic interface residue is worth ~5.6 points and moves the many 44.44 candidates over the 45 threshold); window `115..121` had the best 15/15 rate in this run.

