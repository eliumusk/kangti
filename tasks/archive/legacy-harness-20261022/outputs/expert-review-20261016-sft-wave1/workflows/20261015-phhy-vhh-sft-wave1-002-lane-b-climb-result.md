# result.md — lane-b-climb (B-01, conservative climb on the validated 15/15 recipe)

Generated 2026-10-15T14:37:35Z by `workers/lane-b-climb/make_result.py`.

## 0. What this lane did

Goal: turn the one validated 15/15 recipe from run `20261014-phhy-vhh-night-r1b-001` (PHYH / 2A1X,
binder = 123 aa VHH-family scaffold `all-t01-s17__mpnn-025` + 7 point mutations = `main-combo-025-combo-14`)
into as many independently rewarded 15/15 candidates as the window allows, and record every non-passing rule.

- Reward records produced by **this run** (`tools.py reward`, fresh AF3 + pinned PyRosetta):
  - `workers/lane-b-climb/reward-wave1/` (complete)
  - `workers/lane-b-climb/reward-wave2/` (complete)
  - `workers/lane-b-climb/reward-wave3/` (complete)
  - `workers/lane-b-climb/reward-wave4/` (complete)
  - `workers/lane-b-climb/reward-wave5/` (complete)
  - `workers/lane-b-climb/reward-wave7/` (complete)
- `workers/lane-b-climb/reward-wave6/` — **rejected at input validation** (`Duplicate candidate sequences`); see section 7.
- Reused (read-only, copied into this run before use): r1b `combos/*` (16 designs), r1b `neighbors/*` (18 designs),
  the parent design `design-all-t01-s17__mpnn-025.pdb`, plus r1b's `batch_screen.py` (only its `WS` constant changed).
- New material generated here with the pinned tools: `tools.py design` (fixed-backbone repack) for every `g2*/g3*/g4*/g5*/g6*` variant,
  `tools.py sample` (ProteinMPNN, CPU) for two CDR3/CDR12 resampling sets, `tools.py number` pre-checks, and two local
  re-implementations of the reward's own measurement code (`local_probe.py`, `local_full_judge.py`).

**Scoring is structural screening, not experimental binding evidence.** Every number below comes from pinned AF3
inference plus PyRosetta geometry; none of it is an SPR/BLI measurement. The binder seed (`2a1xnano_13473`) does carry
external SPR evidence (kd 6.48/9.19 nM, `context.json`), but **no** candidate in this lane has been measured.
**No AF3 prediction was ever used as a design structure**: every `structure_file` below is a `tools.py design` output
(fixed-backbone PyRosetta repack) - r1b's for the reused `main-*` candidates, this lane's own for the `g*` candidates -
and AF3 outputs only ever appear under `screen-wave1/` and `reward-wave*/` as measurements.

## 1. Official reward results (this run)

- reward records: 33 (one candidate, `g3-safe-44S-76S-123S`, appears twice: numbering timeout in wave3 and 15/15 in wave7), **16 with 15/15** (7 reused r1b structures, 9 designed in this run).

| candidate | structure_file | reward dir | verdict | failed rules | external_iptm | external_ptm | external_plddt | external_pae | ipsae | pdockq2 | sc_rmsd | clashes | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | binder_near_hotspot | cdr3_hotspot_contacts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `g2b-probe-114S` | `workers/lane-b-climb/designs/g2b-probe-114S/design.pdb` | `reward-wave3` | 15/15 | - | 0.870 | 0.900 | 0.897 | 5.532 | 0.765 | 0.721 | 4.230 | 0 | 0.889 | 0.600 | 7.000 | 0.340 | 50.000 | True | 4 |
| `g3-safe-44S-76S-122S-123S` | `workers/lane-b-climb/designs/g3-safe-44S-76S-122S-123S/design.pdb` | `reward-wave3` | 15/15 | - | 0.840 | 0.890 | 0.893 | 5.860 | 0.720 | 0.643 | 3.000 | 0 | 0.895 | 0.660 | 7.000 | 0.280 | 47.370 | True | 5 |
| `g3-safe-44S-76S-123S` | `workers/lane-b-climb/designs/g3-safe-44S-76S-123S/design.pdb` | `reward-wave7` | 15/15 | - | 0.810 | 0.880 | 0.892 | 6.032 | 0.692 | 0.589 | 2.890 | 0 | 0.938 | 0.620 | 7.000 | 0.260 | 56.250 | True | 5 |
| `g3b-safe-076S-123S` | `workers/lane-b-climb/designs/g3b-safe-076S-123S/design.pdb` | `reward-wave5` | 15/15 | - | 0.840 | 0.890 | 0.898 | 5.664 | 0.732 | 0.672 | 3.100 | 0 | 0.933 | 0.620 | 6.000 | 0.290 | 53.330 | True | 4 |
| `g4-swap-114T` | `workers/lane-b-climb/designs/g4-swap-114T/design.pdb` | `reward-wave3` | 15/15 | - | 0.860 | 0.900 | 0.895 | 5.718 | 0.754 | 0.707 | 4.320 | 0 | 0.833 | 0.650 | 9.000 | 0.340 | 55.560 | True | 4 |
| `g4-swap-123T` | `workers/lane-b-climb/designs/g4-swap-123T/design.pdb` | `reward-wave4` | 15/15 | - | 0.840 | 0.890 | 0.897 | 5.716 | 0.733 | 0.673 | 3.040 | 0 | 0.867 | 0.600 | 7.000 | 0.310 | 53.330 | True | 4 |
| `g5-safe-114S-044S-076S-123S` | `workers/lane-b-climb/designs/g5-safe-114S-044S-076S-123S/design.pdb` | `reward-wave4` | 15/15 | - | 0.850 | 0.890 | 0.895 | 5.868 | 0.738 | 0.695 | 3.670 | 0 | 0.833 | 0.630 | 9.000 | 0.260 | 55.560 | True | 4 |
| `g5-safe-114S-076S-123S` | `workers/lane-b-climb/designs/g5-safe-114S-076S-123S/design.pdb` | `reward-wave3` | 15/15 | - | 0.850 | 0.890 | 0.894 | 5.896 | 0.735 | 0.688 | 3.600 | 0 | 0.857 | 0.600 | 7.000 | 0.290 | 57.140 | True | 4 |
| `g6-safe-118S-044S-076S-123S` | `workers/lane-b-climb/designs/g6-safe-118S-044S-076S-123S/design.pdb` | `reward-wave5` | 15/15 | - | 0.830 | 0.890 | 0.895 | 5.863 | 0.699 | 0.636 | 3.620 | 0 | 0.850 | 0.650 | 7.000 | 0.260 | 50.000 | True | 5 |
| `main-combo-025-combo-07` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-07/design.pdb` | `reward-wave1` | 15/15 | - | 0.850 | 0.890 | 0.896 | 5.754 | 0.736 | 0.694 | 3.170 | 0 | 0.882 | 0.630 | 9.000 | 0.390 | 52.940 | True | 4 |
| `main-combo-025-combo-14` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-14/design.pdb` | `reward-wave1` | 15/15 | - | 0.860 | 0.900 | 0.899 | 5.590 | 0.754 | 0.728 | 3.250 | 0 | 0.833 | 0.620 | 9.000 | 0.340 | 55.560 | True | 4 |
| `main-nb14-nb-123S` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-123S/design.pdb` | `reward-wave2` | 15/15 | - | 0.840 | 0.890 | 0.895 | 5.864 | 0.725 | 0.677 | 3.270 | 0 | 0.812 | 0.600 | 9.000 | 0.320 | 62.500 | True | 4 |
| `main-nb14-nb-15N` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-15N/design.pdb` | `reward-wave5` | 15/15 | - | 0.880 | 0.910 | 0.905 | 5.264 | 0.771 | 0.748 | 3.810 | 0 | 0.889 | 0.680 | 7.000 | 0.330 | 50.000 | True | 5 |
| `main-nb14-nb-44S` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-44S/design.pdb` | `reward-wave2` | 15/15 | - | 0.860 | 0.900 | 0.902 | 5.328 | 0.773 | 0.726 | 3.530 | 0 | 0.857 | 0.600 | 7.000 | 0.320 | 57.140 | True | 4 |
| `main-nb14-nb-65T` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-65T/design.pdb` | `reward-wave5` | 15/15 | - | 0.860 | 0.900 | 0.897 | 5.691 | 0.735 | 0.718 | 3.110 | 0 | 0.941 | 0.650 | 5.000 | 0.360 | 47.060 | True | 4 |
| `main-nb14-nb-76S` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-76S/design.pdb` | `reward-wave2` | 15/15 | - | 0.850 | 0.890 | 0.897 | 5.788 | 0.737 | 0.696 | 3.470 | 0 | 0.833 | 0.630 | 9.000 | 0.310 | 55.560 | True | 4 |
| `g4-swap-114N` | `workers/lane-b-climb/designs/g4-swap-114N/design.pdb` | `reward-wave4` | 14/15 | interface_shape_comp | 0.840 | 0.890 | 0.890 | 5.928 | 0.727 | 0.668 | 3.800 | 0 | 0.824 | 0.580 | 8.000 | 0.320 | 52.940 | True | 4 |
| `g5-safe-114S-044S-076S` | `workers/lane-b-climb/designs/g5-safe-114S-044S-076S/design.pdb` | `reward-wave3` | 14/15 | interface_shape_comp | 0.850 | 0.890 | 0.895 | 5.840 | 0.746 | 0.704 | 3.640 | 0 | 0.857 | 0.570 | 7.000 | 0.300 | 57.140 | True | 4 |
| `g5-safe-114S-044S-076S-122S-123S` | `workers/lane-b-climb/designs/g5-safe-114S-044S-076S-122S-123S/design.pdb` | `reward-wave4` | 14/15 | interface_shape_comp | 0.860 | 0.900 | 0.895 | 5.674 | 0.743 | 0.688 | 4.330 | 0 | 0.824 | 0.590 | 9.000 | 0.280 | 52.940 | True | 4 |
| `g5-safe-114S-044S-122S-123S` | `workers/lane-b-climb/designs/g5-safe-114S-044S-122S-123S/design.pdb` | `reward-wave3` | 14/15 | interface_shape_comp | 0.840 | 0.890 | 0.895 | 5.895 | 0.732 | 0.678 | 3.740 | 0 | 0.938 | 0.570 | 8.000 | 0.280 | 56.250 | True | 4 |
| `g7-safe-044S-076S-122S-123S-114S-118S` | `workers/lane-b-climb/designs/g7-safe-044S-076S-122S-123S-114S-118S/design.pdb` | `reward-wave7` | 14/15 | interface_hydrophobicity | 0.790 | 0.870 | 0.871 | 6.737 | 0.666 | 0.530 | 3.380 | 0 | 1.000 | 0.690 | 5.000 | 0.270 | 41.180 | True | 4 |
| `main-combo-025-combo-05` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-05/design.pdb` | `reward-wave1` | 14/15 | interface_shape_comp | 0.830 | 0.890 | 0.895 | 5.869 | 0.695 | 0.627 | 2.750 | 0 | 0.889 | 0.560 | 5.000 | 0.400 | 50.000 | True | 4 |
| `main-combo-025-combo-09` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-09/design.pdb` | `reward-wave1` | 14/15 | interface_shape_comp | 0.840 | 0.890 | 0.897 | 5.804 | 0.729 | 0.690 | 3.220 | 0 | 0.882 | 0.540 | 7.000 | 0.390 | 58.820 | True | 4 |
| `main-combo-025-combo-12` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-12/design.pdb` | `reward-wave1` | 14/15 | interface_shape_comp | 0.850 | 0.890 | 0.897 | 5.726 | 0.744 | 0.703 | 3.410 | 0 | 0.938 | 0.550 | 6.000 | 0.360 | 56.250 | True | 4 |
| `main-nb14-nb-118S` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-118S/design.pdb` | `reward-wave5` | 14/15 | interface_shape_comp | 0.840 | 0.890 | 0.898 | 5.700 | 0.734 | 0.682 | 3.210 | 0 | 0.938 | 0.580 | 8.000 | 0.300 | 56.250 | True | 4 |
| `main-nb14-nb-122S` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-122S/design.pdb` | `reward-wave2` | 14/15 | interface_shape_comp | 0.810 | 0.880 | 0.886 | 6.343 | 0.677 | 0.582 | 3.320 | 0 | 0.882 | 0.590 | 6.000 | 0.320 | 52.940 | True | 5 |
| `main-nb14-nb-14N` | `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-14N/design.pdb` | `reward-wave5` | 14/15 | interface_shape_comp | 0.850 | 0.900 | 0.898 | 5.640 | 0.745 | 0.701 | 2.970 | 0 | 0.882 | 0.590 | 7.000 | 0.340 | 52.940 | True | 4 |
| `main-combo-025-combo-03` | `workers/lane-b-climb/reused-r1b/combos/main-combo-025-combo-03/design.pdb` | `reward-wave1` | 13/15 | interface_shape_comp, surface_hydrophobicity | 0.850 | 0.890 | 0.898 | 5.680 | 0.741 | 0.703 | 3.110 | 0 | 0.867 | 0.570 | 7.000 | 0.420 | 60.000 | True | 4 |
| `g2b-probe-004S` | `workers/lane-b-climb/designs/g2b-probe-004S/design.pdb` | `reward-wave2` | rejected | rejected before measurement: ValueError: Sequence numbering failed; inspect /data/fenyili | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| `g3-safe-004S-44S-76S-123S` | `workers/lane-b-climb/designs/g3-safe-004S-44S-76S-123S/design.pdb` | `reward-wave3` | rejected | rejected before measurement: ValueError: Sequence numbering failed; inspect /data/fenyili | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| `g3-safe-44S-76S-123S` | `workers/lane-b-climb/designs/g3-safe-44S-76S-123S/design.pdb` | `reward-wave3` | rejected | rejected before measurement: ValueError: Sequence numbering failed; inspect /data/fenyili | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| `g3b-safe-004S-044S` | `workers/lane-b-climb/designs/g3b-safe-004S-044S/design.pdb` | `reward-wave4` | rejected | rejected before measurement: ValueError: Sequence numbering failed; inspect /data/fenyili | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| `g3b-safe-max6` | `workers/lane-b-climb/designs/g3b-safe-max6/design.pdb` | `reward-wave4` | rejected | rejected before measurement: ValueError: Sequence numbering failed; inspect /data/fenyili | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |

Rules/thresholds (read-only `src/biology/reward.json`): sc_rmsd<6, clashes<1, pdockq2>0.23, external_plddt>=0.8, external_iptm>=0.75,
external_ptm>=0.8, external_pae<8, ipsae>=0.6, binder_near_hotspot==true, cdr3_hotspot_contacts>=1, percent_interface_cdr>=0.5,
interface_shape_comp>=0.6, interface_hbonds>=3, surface_hydrophobicity<=0.4, interface_hydrophobicity>=45.

Full machine-readable table: `workers/lane-b-climb/reward-summary.md`, `reward-summary.json`.

## 2. Everything that did NOT pass, with the exact rule that blocked it

- `g4-swap-114N` (reward-wave4, 14/15): interface_shape_comp=0.58
- `g5-safe-114S-044S-076S` (reward-wave3, 14/15): interface_shape_comp=0.57
- `g5-safe-114S-044S-076S-122S-123S` (reward-wave4, 14/15): interface_shape_comp=0.59
- `g5-safe-114S-044S-122S-123S` (reward-wave3, 14/15): interface_shape_comp=0.57
- `g7-safe-044S-076S-122S-123S-114S-118S` (reward-wave7, 14/15): interface_hydrophobicity=41.18
- `main-combo-025-combo-05` (reward-wave1, 14/15): interface_shape_comp=0.56
- `main-combo-025-combo-09` (reward-wave1, 14/15): interface_shape_comp=0.54
- `main-combo-025-combo-12` (reward-wave1, 14/15): interface_shape_comp=0.55
- `main-nb14-nb-118S` (reward-wave5, 14/15): interface_shape_comp=0.58
- `main-nb14-nb-122S` (reward-wave2, 14/15): interface_shape_comp=0.59
- `main-nb14-nb-14N` (reward-wave5, 14/15): interface_shape_comp=0.59
- `main-combo-025-combo-03` (reward-wave1, 13/15): interface_shape_comp=0.57, surface_hydrophobicity=0.42
- `g2b-probe-004S` (reward-wave2): **rejected before measurement** — `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b` (see `workers/lane-b-climb/reward-wave2/metrics.json`). No rule numbers exist for it.
- `g3-safe-004S-44S-76S-123S` (reward-wave3): **rejected before measurement** — `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b` (see `workers/lane-b-climb/reward-wave3/metrics.json`). No rule numbers exist for it.
- `g3-safe-44S-76S-123S` (reward-wave3): **rejected before measurement** — `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b` (see `workers/lane-b-climb/reward-wave3/metrics.json`). No rule numbers exist for it. Not a real failure: 390 s IMGT-numbering timeout under load; the same sequence scored 15/15 in `reward-wave7`.
- `g3b-safe-004S-044S` (reward-wave4): **rejected before measurement** — `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b` (see `workers/lane-b-climb/reward-wave4/metrics.json`). No rule numbers exist for it.
- `g3b-safe-max6` (reward-wave4): **rejected before measurement** — `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b` (see `workers/lane-b-climb/reward-wave4/metrics.json`). No rule numbers exist for it.

## 3. The two hard gates that are NOT part of the 15 rules

**(a) IMGT numbering gate.** The reward numbers the binder with pinned ANARCII 2.0.8 (IMGT) *before* any AF3 work and
rejects a sequence whose numbering does not cover it exactly. Two distinct failure modes appear in the records:

1. **Deterministic coverage failure.** Any substitution at chain-B position 4 (`L4S`, `L4T`, `L4N`) makes ANARCII drop/
   misplace a residue; `precheck_numbering.py` (86 sequences) and the reward agree, in 4-8 s, on all of them. 13 designed
   sequences in this lane are therefore unrewardable by construction (`numbering-check.json`). Reward evidence:
   `reward-wave2/metrics.json` -> `g2b-probe-004S`, `reward-wave3` -> `g3-safe-004S-44S-76S-123S`, `reward-wave4` ->
   `g3b-safe-004S-044S`, `g3b-safe-max6` (all `error = ValueError: Sequence numbering failed`).
2. **Concurrency timeout.** `g3-safe-44S-76S-123S` was rejected the same way, but its numbering sub-process ran
   **390.7 s** and was killed by the 120 s cap (`reward-wave3/candidates/g3-safe-44S-76S-123S/numbering-process/process.json`,
   `status = timeout`) while four other Rosetta/AF3 jobs were competing for 4 CPUs. Re-running the identical sequence
   numbers fine in ~4 s, and it was re-submitted as `reward-wave7`. **This is an environment artefact, not a sequence
   property** - the report keeps both records so the loss is auditable.

**(b) AF3 pose gate (proxy, not a rule).** Only ~1 in 3 single surface substitutions keeps AF3's predicted complex in the
validated pose, even for positions 15-30 A away from the interface (`workers/lane-b-climb/screen-wave1/screen.json`).
Passing the pose gate (screen ipTM>=0.78, PAE<=6.5, non-empty CDR3-hotspot contacts) is necessary but not sufficient.

## 4. `interface_shape_comp` is the only recurring blocker

| candidate | interface_shape_comp | verdict |
|---|---|---|
| `main-combo-025-combo-09` | 0.54 | 14/15 |
| `main-combo-025-combo-12` | 0.55 | 14/15 |
| `main-combo-025-combo-05` | 0.56 | 14/15 |
| `g5-safe-114S-044S-076S` | 0.57 | 14/15 |
| `g5-safe-114S-044S-122S-123S` | 0.57 | 14/15 |
| `main-combo-025-combo-03` | 0.57 | 13/15 |
| `g4-swap-114N` | 0.58 | 14/15 |
| `main-nb14-nb-118S` | 0.58 | 14/15 |
| `g5-safe-114S-044S-076S-122S-123S` | 0.59 | 14/15 |
| `main-nb14-nb-122S` | 0.59 | 14/15 |
| `main-nb14-nb-14N` | 0.59 | 14/15 |
| `g2b-probe-114S` | 0.60 | 15/15 |
| `g4-swap-123T` | 0.60 | 15/15 |
| `g5-safe-114S-076S-123S` | 0.60 | 15/15 |
| `main-nb14-nb-123S` | 0.60 | 15/15 |
| `main-nb14-nb-44S` | 0.60 | 15/15 |
| `g3-safe-44S-76S-123S` | 0.62 | 15/15 |
| `g3b-safe-076S-123S` | 0.62 | 15/15 |
| `main-combo-025-combo-14` | 0.62 | 15/15 |
| `g5-safe-114S-044S-076S-123S` | 0.63 | 15/15 |
| `main-combo-025-combo-07` | 0.63 | 15/15 |
| `main-nb14-nb-76S` | 0.63 | 15/15 |
| `g4-swap-114T` | 0.65 | 15/15 |
| `g6-safe-118S-044S-076S-123S` | 0.65 | 15/15 |
| `main-nb14-nb-65T` | 0.65 | 15/15 |
| `g3-safe-44S-76S-122S-123S` | 0.66 | 15/15 |
| `main-nb14-nb-15N` | 0.68 | 15/15 |
| `g7-safe-044S-076S-122S-123S-114S-118S` | 0.69 | 14/15 |

Every non-passing scored candidate fails `interface_shape_comp` (0.54-0.59 vs the 0.60 threshold) **except** the 6-substitution
variant `g7-safe-044S-076S-122S-123S-114S-118S`, which is the first candidate to fail on the other side of the balance:
over-polarising the surface drops `interface_hydrophobicity` below its floor (its value is in the table in section 1).
`combo-03` additionally fails `surface_hydrophobicity` (0.42 vs <=0.40, because it lacks the 15S/65S/66S polar substitutions).
`ipsae`, `sc_rmsd`, `clashes`, `interface_hbonds`, `percent_interface_cdr` and the hotspot rules are never the blocker here -
which is why the whole lane reduces to one question: can `interface_shape_comp` be pushed from 0.54-0.59 to >=0.60 while
`interface_hydrophobicity` stays >=45 and `surface_hydrophobicity` stays <=0.40.

## 5. Local pre-filter that mirrors the reward's own code (pre-filter, NOT a reward)

`local_full_judge.py` re-runs the reward's measurement chain on an *existing* AF3 output using the repository's own
`biology.af3.confidence_metrics`, `biology.ipsae.calculate`, `biology.geometry.calculate` and `biology.rules.passes`,
so its 15-rule verdict reproduces the reward's. Parity check: judged on r1b's own screen output for combo-14 it returns
**15/15 with byte-identical metric values** to the r1b/official reward record (`ctrl-rewardparity-combo-14`).

| candidate | local verdict | failed | shape_comp | surface_hyd | interface_hyd | ipsae | sc_rmsd |
|---|---|---|---|---|---|---|---|
| `ctrl-combo-14` | 15/15 | - | 0.620 | 0.340 | 55.560 | 0.754 | 3.250 |
| `ctrl-rewardparity-combo-14` | 15/15 | - | 0.620 | 0.340 | 55.560 | 0.754 | 3.250 |
| `g2b-probe-004S` | 15/15 | - | 0.630 | 0.350 | 52.380 | 0.743 | 3.480 |
| `g2b-probe-114S` | 15/15 | - | 0.600 | 0.340 | 50.000 | 0.765 | 4.230 |
| `g3-safe-004S-44S-76S-123S` | 14/15 | interface_shape_comp | 0.560 | 0.300 | 52.940 | 0.728 | 4.160 |
| `g3-safe-44S-76S-122S-123S` | 15/15 | - | 0.660 | 0.280 | 47.370 | 0.720 | 3.000 |
| `g3-safe-44S-76S-123S` | 15/15 | - | 0.620 | 0.260 | 56.250 | 0.692 | 2.890 |
| `g3b-safe-004S-044S` | 15/15 | - | 0.620 | 0.330 | 53.330 | 0.743 | 4.000 |
| `g3b-safe-004S-044S-076S` | 14/15 | interface_shape_comp | 0.580 | 0.290 | 52.940 | 0.734 | 3.130 |
| `g3b-safe-076S-123S` | 15/15 | - | 0.620 | 0.290 | 53.330 | 0.732 | 3.100 |
| `g3b-safe-max6` | 14/15 | interface_shape_comp | 0.560 | 0.250 | 60.000 | 0.734 | 3.670 |
| `g4-swap-114N` | 14/15 | interface_shape_comp | 0.580 | 0.320 | 52.940 | 0.727 | 3.800 |
| `g4-swap-114T` | 15/15 | - | 0.650 | 0.340 | 55.560 | 0.754 | 4.320 |
| `g4-swap-123T` | 15/15 | - | 0.600 | 0.310 | 53.330 | 0.733 | 3.040 |
| `g5-safe-114S-044S-076S` | 14/15 | interface_shape_comp | 0.570 | 0.300 | 57.140 | 0.746 | 3.640 |
| `g5-safe-114S-044S-076S-122S-123S` | 14/15 | interface_shape_comp | 0.590 | 0.280 | 52.940 | 0.743 | 4.330 |
| `g5-safe-114S-044S-076S-123S` | 15/15 | - | 0.630 | 0.260 | 55.560 | 0.738 | 3.670 |
| `g5-safe-114S-044S-122S-123S` | 14/15 | interface_shape_comp | 0.570 | 0.280 | 56.250 | 0.732 | 3.740 |
| `g5-safe-114S-076S-123S` | 15/15 | - | 0.600 | 0.290 | 57.140 | 0.735 | 3.600 |
| `g6-safe-118S-044S-076S-123S` | 15/15 | - | 0.650 | 0.260 | 50.000 | 0.699 | 3.620 |
| `g6-safe-118S-114S-044S-076S-123S` | 14/15 | interface_shape_comp | 0.590 | 0.250 | 50.000 | 0.742 | 3.410 |
| `main-nb14-nb-118S` | 14/15 | interface_shape_comp | 0.580 | 0.300 | 56.250 | 0.734 | 3.210 |
| `main-nb14-nb-122S` | 14/15 | interface_shape_comp | 0.590 | 0.320 | 52.940 | 0.677 | 3.320 |
| `main-nb14-nb-123S` | 15/15 | - | 0.600 | 0.320 | 62.500 | 0.725 | 3.270 |
| `main-nb14-nb-13N` | 14/15 | interface_shape_comp | 0.590 | 0.330 | 56.250 | 0.706 | 3.250 |
| `main-nb14-nb-14N` | 14/15 | interface_shape_comp | 0.590 | 0.340 | 52.940 | 0.745 | 2.970 |
| `main-nb14-nb-15N` | 15/15 | - | 0.680 | 0.330 | 50.000 | 0.771 | 3.810 |
| `main-nb14-nb-44S` | 15/15 | - | 0.600 | 0.320 | 57.140 | 0.773 | 3.530 |
| `main-nb14-nb-65T` | 15/15 | - | 0.650 | 0.360 | 47.060 | 0.735 | 3.110 |
| `main-nb14-nb-76S` | 15/15 | - | 0.630 | 0.310 | 55.560 | 0.737 | 3.470 |

## 6. Single-substitution tolerance map on the combo-14 backbone

Everything below is one extra polar substitution on top of `combo-14` (plus the r1b `nb-*` set, which also reverts one of
combo-14's own mutations). Screen ipTM/PAE are the pinned AF3 numbers (identical to the reward's `external_iptm`/`external_pae`).

| variant | substitution | screen ipTM | screen PAE | pose gate | official verdict |
|---|---|---|---|---|---|
| `main-nb14-nb-15N` | 15N | 0.880 | 5.264 | pass | 15/15 |
| `g2b-probe-114S` | 114S | 0.870 | 5.532 | pass | 15/15 |
| `main-nb14-nb-44S` | 44S | 0.860 | 5.328 | pass | 15/15 |
| `g4-swap-114T` | 114T | 0.860 | 5.718 | pass | 15/15 |
| `main-nb14-nb-65T` | 65T | 0.860 | 5.691 | pass | 15/15 |
| `main-nb14-nb-76S` | 76S | 0.850 | 5.788 | pass | 15/15 |
| `g2b-probe-004S` | 004S | 0.850 | 6.010 | pass | rejected |
| `main-nb14-nb-14N` | 14N | 0.850 | 5.640 | pass | 14/15 |
| `main-nb14-nb-123S` | 123S | 0.840 | 5.864 | pass | 15/15 |
| `g4-swap-114N` | 114N | 0.840 | 5.928 | pass | 14/15 |
| `g4-swap-123T` | 123T | 0.840 | 5.716 | pass | 15/15 |
| `main-nb14-nb-118S` | 118S | 0.840 | 5.700 | pass | 14/15 |
| `main-nb14-nb-13N` | 13N | 0.830 | 6.060 | pass | not rewarded |
| `main-nb14-nb-122S` | 122S | 0.810 | 6.343 | pass | 14/15 |
| `main-nb14-nb-10N` | 10N | 0.780 | 6.892 | fail | not rewarded |
| `g4-swap-004T` | 004T | 0.720 | 8.510 | fail | not rewarded |
| `main-nb14-nb-95S` | 95S | 0.340 | 13.643 | fail | not rewarded |
| `main-nb14-nb-41S` | 41S | 0.290 | 13.153 | fail | not rewarded |
| `g4-swap-122T` | 122T | 0.210 | 13.939 | fail | not rewarded |
| `g2b-probe-020S` | 020S | 0.170 | 15.452 | fail | not rewarded |
| `main-nb14-nb-42S` | 42S | 0.160 | 15.171 | fail | not rewarded |
| `g2b-probe-092S` | 092S | 0.150 | 15.757 | fail | not rewarded |
| `g4-swap-044T` | 044T | 0.150 | 15.886 | fail | not rewarded |
| `g2b-probe-064S` | 064S | 0.140 | 16.307 | fail | not rewarded |
| `g4-swap-044N` | 044N | 0.140 | 15.629 | fail | not rewarded |
| `main-nb14-nb-40S` | 40S | 0.120 | 16.603 | fail | not rewarded |
| `main-nb14-nb-75S` | 75S | 0.120 | 16.657 | fail | not rewarded |
| `main-nb14-nb-88S` | 88S | 0.120 | 17.076 | fail | not rewarded |
| `g2b-probe-119S` | 119S | 0.120 | 16.574 | fail | not rewarded |
| `g2b-probe-121S` | 121S | 0.120 | 16.768 | fail | not rewarded |
| `g4-swap-076T` | 076T | 0.120 | 16.621 | fail | not rewarded |
| `g4-swap-076N` | 076N | 0.120 | 16.854 | fail | not rewarded |
| `g2b-probe-070S` | 070S | 0.110 | 16.789 | fail | not rewarded |
| `g2b-probe-116S` | 116S | 0.110 | 16.361 | fail | not rewarded |
| `main-nb14-nb-89S` | 89S | 0.100 | 17.006 | fail | not rewarded |
| `g2b-probe-012S` | 012S | 0.100 | 15.991 | fail | not rewarded |
| `g2b-probe-068S` | 068S | 0.100 | 17.083 | fail | not rewarded |
| `g4-swap-004N` | 004N | 0.100 | 16.768 | fail | not rewarded |

## 7. Open problems and next steps

- **`interface_shape_comp` is the only real bottleneck** (0.54-0.59 vs >=0.60). It is computed by PyRosetta InterfaceAnalyzer on
  the *relaxed* AF3 model, so it moves with the pose, not with the sequence: identical-looking surface variants land on either
  side of the line (0.60 vs 0.59 vs 0.63). Concretely, the neighbour `main-nb14-nb-44S` gives 0.60 (pass) while
  `main-nb14-nb-122S` gives 0.59 (fail) with essentially the same pose quality. A dedicated shape-complementarity search
  (e.g. explicit interface repacking / larger side chains at 103-111 while keeping the AF3 pose gate) is the natural next step;
  this lane only did single/multi polar surface substitutions, which barely move sc.
- **Lost to the stop rule (recorded, not hidden)**: `reward-wave6` (6 candidates) was rejected at input validation with
  `Duplicate candidate sequences` - `g7-safe-044S-076S-123S-118S-114S` and `g6-safe-118S-114S-044S-076S-123S` are the
  same sequence - and, per the 14:00Z stop instruction, was not relaunched. Five pose-verified, numbering-OK candidates
  therefore have **screen numbers but no reward record**: `g7-safe-044S-076S-123S-14N` (ipTM 0.85/PAE 5.61),
  `g7-safe-044S-076S-123S-65T` (0.85/5.81), `g7-safe-044S-076S-123S-118S-114S` (0.84/5.72),
  `g6-safe-118S-114S-044S-076S-123S` (0.84/5.72), `main-nb14-nb-13N` (0.83/6.06). They are the cheapest next reward batch.
- **The most actionable single lead**: `g7-safe-044S-076S-122S-123S-114S-118S` scores `interface_shape_comp = 0.69`, the
  highest in the whole lane (>=0.60 for the first time on a non-15/15 candidate) - its only failure is
  `interface_hydrophobicity = 41.18` (floor 45). Six polar surface swaps pushed the interface too hydrophilic. Putting one
  apolar surface residue back on the rim (e.g. a 95/118-type position, not the 26-112 paratope) should restore >=45 while
  keeping sc near 0.69; that is the single cheapest route to a 15/15 that the current tooling did not get to test.
- **Two AF3-level gates dominate yield**: (i) the IMGT numbering gate rejects any position-4 variant before prediction;
  (ii) only ~35% of surface variants keep the predicted complex (~1 in 3, and it is combined-mutation dependent - e.g.
  `44S+76S` fails but `44S+76S+123S` passes). Sequence-to-pose epistasis in this family is strong and non-additive;
  a small ML surrogate over screen data would be the cheap way to pick the next batch.
- **Unrewarded but promising material left on the table**: `main-nb14-nb-min13` (not screened) and the CDR-resampling sets
  (`sample-cdr3-t0.20`, `sample-cdr3-t0.35`, `sample-cdr12-t0.20`) were never taken through design+screen+reward.
- **The r1b 14/15 combos are one substitution away**: `combo-05/09/12` fail only sc (0.54-0.56). Since sc is pose-derived,
  the productive move is to re-fold those sequences with the same pinned protocol and a different diffusion sample
  (`num_diffusion_samples` / seed is fixed by the protocol, so this needs a protocol-level change), not more surface edits.

## 8. Candidate inventory (this run's new designs vs reused r1b material)


| candidate | origin | screen ipTM | screen PAE | numbering | reward | local verdict |
|---|---|---|---|---|---|---|
| `ctrl-combo-04` | control: r1b 14/15 combo-04 | 0.760 | 6.710 | ok | not rewarded | - |
| `ctrl-combo-14` | control: r1b 15/15 combo-14 | 0.860 | 5.590 | ok | not rewarded | 15/15 |
| `g2-cdr2-56T-57T` | combo-14 + {"56": "T", "57": "T"} | - | - | ok | not rewarded | - |
| `g2-cdr3-104T-109T` | combo-14 + {"104": "T", "109": "T"} | - | - | ok | not rewarded | - |
| `g2-cdr3-106N-112N` | combo-14 + {"106": "N", "112": "N"} | - | - | ok | not rewarded | - |
| `g2-cdr3-97S-98S` | combo-14 + {"97": "S", "98": "S"} | - | - | ok | not rewarded | - |
| `g2-surf-04S-12S-20Q` | combo-14 + {"4": "S", "12": "S", "20": "Q"} | - | - | fail | not rewarded | - |
| `g2-surf-04S-12S-20Q-64S-68S-70T-92S-119S` | combo-14 + {"4": "S", "12": "S", "20": "Q", "64": "S", "68": "S", "70" | - | - | fail | not rewarded | - |
| `g2-surf-04S-12S-64S-68S-119S` | combo-14 + {"4": "S", "12": "S", "64": "S", "68": "S", "119": "S"} | - | - | fail | not rewarded | - |
| `g2-surf-12S-68S-92S-121T` | combo-14 + {"12": "S", "68": "S", "92": "S", "121": "T"} | - | - | ok | not rewarded | - |
| `g2-surf-20Q-114S-116S` | combo-14 + {"20": "Q", "114": "S", "116": "S"} | - | - | fail | not rewarded | - |
| `g2-surf-20Q-64S-119S-121T` | combo-14 + {"20": "Q", "64": "S", "119": "S", "121": "T"} | - | - | ok | not rewarded | - |
| `g2-surf-40S-42S-76S-89S` | combo-14 + {"40": "S", "42": "S", "76": "S", "89": "S"} | - | - | ok | not rewarded | - |
| `g2-surf-64S-68S-70T` | combo-14 + {"64": "S", "68": "S", "70": "T"} | - | - | ok | not rewarded | - |
| `g2-surf-74S-04S` | combo-14 + {"4": "S", "74": "S"} | - | - | fail | not rewarded | - |
| `g2-surf-92S-119S-121T` | combo-14 + {"92": "S", "119": "S", "121": "T"} | - | - | ok | not rewarded | - |
| `g2-surf-all9` | combo-14 + {"4": "S", "12": "S", "20": "Q", "64": "S", "68": "S", "70" | - | - | fail | not rewarded | - |
| `g2b-probe-004S` | combo-14 + 4S (single surface Probe) | 0.850 | 6.010 | fail | rejected | 15/15 |
| `g2b-probe-012S` | combo-14 + 12S (single surface Probe) | 0.100 | 15.991 | ok | not rewarded | - |
| `g2b-probe-020S` | combo-14 + 20S (single surface Probe) | 0.170 | 15.452 | ok | not rewarded | - |
| `g2b-probe-064S` | combo-14 + 64S (single surface Probe) | 0.140 | 16.307 | ok | not rewarded | - |
| `g2b-probe-068S` | combo-14 + 68S (single surface Probe) | 0.100 | 17.083 | ok | not rewarded | - |
| `g2b-probe-070S` | combo-14 + 70S (single surface Probe) | 0.110 | 16.789 | ok | not rewarded | - |
| `g2b-probe-092S` | combo-14 + 92S (single surface Probe) | 0.150 | 15.757 | ok | not rewarded | - |
| `g2b-probe-114S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.87 PA | 0.870 | 5.532 | ok | 15/15 | 15/15 |
| `g2b-probe-116S` | combo-14 + 116S (single surface Probe) | 0.110 | 16.361 | ok | not rewarded | - |
| `g2b-probe-119S` | combo-14 + 119S (single surface Probe) | 0.120 | 16.574 | ok | not rewarded | - |
| `g2b-probe-121S` | combo-14 + 121S (single surface Probe) | 0.120 | 16.768 | ok | not rewarded | - |
| `g2b-union-04+88S89S` | combo-04 + 88S + 89S | 0.710 | 7.226 | ok | not rewarded | - |
| `g2b-union-14+88S89S` | combo-14 + 88S + 89S | 0.130 | 16.496 | ok | not rewarded | - |
| `g3-safe-004S-44S-76S-123S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.85 PA | 0.850 | 5.854 | fail | rejected | 14/15 |
| `g3-safe-44S-76S` | combo-14 + {44: 'S', 76: 'S'} (multi-safe surface) | 0.310 | 12.772 | ok | not rewarded | - |
| `g3-safe-44S-76S-122S-123S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.84 PA | 0.840 | 5.860 | ok | 15/15 | 15/15 |
| `g3-safe-44S-76S-123S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.81 PA | 0.810 | 6.032 | ok | 15/15 | 15/15 |
| `g3b-safe-004S-044S` | combo-14 + {4: 'S', 44: 'S'} (multi-safe surface, this run) | 0.850 | 5.938 | fail | rejected | 15/15 |
| `g3b-safe-004S-044S-076S` | combo-14 + {4: 'S', 44: 'S', 76: 'S'} (multi-safe surface, this run) | 0.840 | 5.792 | fail | not rewarded | 14/15 |
| `g3b-safe-044S-122S` | combo-14 + {44: 'S', 122: 'S'} (multi-safe surface, this run) | 0.090 | 16.837 | ok | not rewarded | - |
| `g3b-safe-076S-123S` | combo-14 + {76: 'S', 123: 'S'} (multi-safe surface, this run) | 0.840 | 5.664 | ok | 15/15 | 15/15 |
| `g3b-safe-max6` | combo-14 + {4: 'S', 44: 'S', 76: 'S', 122: 'S', 123: 'S'} (multi-safe  | 0.850 | 5.869 | fail | rejected | 14/15 |
| `g4-swap-004N` |  | 0.100 | 16.768 | ok | not rewarded | - |
| `g4-swap-004T` |  | 0.720 | 8.510 | fail | not rewarded | - |
| `g4-swap-044N` |  | 0.140 | 15.629 | ok | not rewarded | - |
| `g4-swap-044T` |  | 0.150 | 15.886 | ok | not rewarded | - |
| `g4-swap-076N` |  | 0.120 | 16.854 | ok | not rewarded | - |
| `g4-swap-076T` |  | 0.120 | 16.621 | ok | not rewarded | - |
| `g4-swap-114N` |  | 0.840 | 5.928 | ok | 14/15 | 14/15 |
| `g4-swap-114T` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.86 PA | 0.860 | 5.718 | ok | 15/15 | 15/15 |
| `g4-swap-122T` |  | 0.210 | 13.939 | ok | not rewarded | - |
| `g4-swap-123T` |  | 0.840 | 5.716 | ok | 15/15 | 15/15 |
| `g5-safe-114S-044S-076S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.85 PA | 0.850 | 5.840 | ok | 14/15 | 14/15 |
| `g5-safe-114S-044S-076S-122S-123S` |  | 0.860 | 5.674 | ok | 14/15 | 14/15 |
| `g5-safe-114S-044S-076S-123S` |  | 0.850 | 5.868 | ok | 15/15 | 15/15 |
| `g5-safe-114S-044S-122S-123S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.84 PA | 0.840 | 5.895 | ok | 14/15 | 14/15 |
| `g5-safe-114S-076S-123S` | this run: combo-14 backbone + polar surface swaps (screen ipTM=0.85 PA | 0.850 | 5.896 | ok | 15/15 | 15/15 |
| `g6-safe-004S-044S-076S-118S-123S` | combo-14 + {4: 'S', 44: 'S', 76: 'S', 118: 'S', 123: 'S'} (multi-safe, | - | - | fail | not rewarded | - |
| `g6-safe-118S-044S-076S-123S` | this run: combo-14 + polar surface swaps (screen ipTM=0.83 PAE=5.86) | 0.830 | 5.863 | ok | 15/15 | 15/15 |
| `g6-safe-118S-114S-044S-076S-122S-123S` | combo-14 + {118: 'S', 114: 'S', 44: 'S', 76: 'S', 122: 'S', 123: 'S'}  | 0.790 | 6.737 | ok | not rewarded | - |
| `g6-safe-118S-114S-044S-076S-123S` | combo-14 + {118: 'S', 114: 'S', 44: 'S', 76: 'S', 123: 'S'} (multi-saf | 0.840 | 5.717 | ok | not rewarded | 14/15 |
| `g6-safe-13N-044S-076S-123S` | combo-14 + {13: 'N', 44: 'S', 76: 'S', 123: 'S'} (multi-safe, this run | 0.150 | 16.393 | ok | not rewarded | - |
| `g7-safe-044S-076S-122S-123S-114S-118S` | this run: combo-14 + polar surface swaps; re-submitted after the wave3 | 0.790 | 6.737 | not checked | 14/15 | - |
| `g7-safe-044S-076S-123S-118S-114S` | combo-14 + {44: 'S', 76: 'S', 123: 'S', 118: 'S', 114: 'S'} (multi-saf | 0.840 | 5.717 | not checked | not rewarded | - |
| `g7-safe-044S-076S-123S-14N` | combo-14 + {44: 'S', 76: 'S', 123: 'S', 14: 'N'} (multi-safe, last bat | 0.850 | 5.613 | not checked | not rewarded | - |
| `g7-safe-044S-076S-123S-15N` | combo-14 + {44: 'S', 76: 'S', 123: 'S', 15: 'N'} (multi-safe, last bat | 0.250 | 14.737 | not checked | not rewarded | - |
| `g7-safe-044S-076S-123S-65T` | combo-14 + {44: 'S', 76: 'S', 123: 'S', 65: 'T'} (multi-safe, last bat | 0.850 | 5.808 | not checked | not rewarded | - |
| `main-combo-025-combo-01` |  | - | - | ok | not rewarded | - |
| `main-combo-025-combo-03` | all-t01-s17__mpnn-025 + {'100': 'D', '10': 'S', '13': 'S', '14': 'S'} | - | - | ok | 13/15 | - |
| `main-combo-025-combo-05` | all-t01-s17__mpnn-025 + {'100': 'D', '10': 'S', '13': 'S', '65': 'S'} | - | - | ok | 14/15 | - |
| `main-combo-025-combo-07` | all-t01-s17__mpnn-025 + {'100': 'D', '13': 'S', '14': 'S', '15': 'S'} | - | - | ok | 15/15 | - |
| `main-combo-025-combo-09` | all-t01-s17__mpnn-025 + {'100': 'D', '10': 'S', '13': 'S', '14': 'S',  | - | - | ok | 14/15 | - |
| `main-combo-025-combo-10` |  | - | - | ok | not rewarded | - |
| `main-combo-025-combo-12` | all-t01-s17__mpnn-025 + {'100': 'D', '10': 'S', '13': 'S', '14': 'S',  | - | - | ok | 14/15 | - |
| `main-combo-025-combo-14` | all-t01-s17__mpnn-025 + {'100': 'D', '10': 'S', '13': 'S', '14': 'S',  | - | - | ok | 15/15 | - |
| `main-combo-025-surfonly-01` |  | - | - | ok | not rewarded | - |
| `main-combo-025-surfonly-02` |  | - | - | ok | not rewarded | - |
| `main-nb14-nb-10N` |  | 0.780 | 6.892 | ok | not rewarded | - |
| `main-nb14-nb-118S` | r1b combo-14 neighbor, reused design structure, first reward (screen i | 0.840 | 5.700 | ok | 14/15 | 14/15 |
| `main-nb14-nb-122S` | r1b combo-14 neighbor (reused structure, first reward) | 0.810 | 6.343 | ok | 14/15 | 14/15 |
| `main-nb14-nb-123S` | r1b combo-14 neighbor (reused structure, first reward) | 0.840 | 5.864 | ok | 15/15 | 15/15 |
| `main-nb14-nb-13N` |  | 0.830 | 6.060 | ok | not rewarded | 14/15 |
| `main-nb14-nb-14N` | r1b combo-14 neighbor, reused design structure, first reward (screen i | 0.850 | 5.640 | ok | 14/15 | 14/15 |
| `main-nb14-nb-15N` | r1b combo-14 neighbor, reused design structure, first reward (screen i | 0.880 | 5.264 | ok | 15/15 | 15/15 |
| `main-nb14-nb-40S` |  | 0.120 | 16.603 | ok | not rewarded | - |
| `main-nb14-nb-41S` |  | 0.290 | 13.153 | ok | not rewarded | - |
| `main-nb14-nb-42S` |  | 0.160 | 15.171 | ok | not rewarded | - |
| `main-nb14-nb-44S` | r1b combo-14 neighbor (reused structure, first reward) | 0.860 | 5.328 | ok | 15/15 | 15/15 |
| `main-nb14-nb-65T` | r1b combo-14 neighbor, reused design structure, first reward (screen i | 0.860 | 5.691 | ok | 15/15 | 15/15 |
| `main-nb14-nb-75S` |  | 0.120 | 16.657 | ok | not rewarded | - |
| `main-nb14-nb-76S` | r1b combo-14 neighbor (reused structure, first reward) | 0.850 | 5.788 | ok | 15/15 | 15/15 |
| `main-nb14-nb-88S` |  | 0.120 | 17.076 | ok | not rewarded | - |
| `main-nb14-nb-89S` |  | 0.100 | 17.006 | ok | not rewarded | - |
| `main-nb14-nb-95S` |  | 0.340 | 13.643 | ok | not rewarded | - |
| `main-nb14-nb-min13` |  | - | - | ok | not rewarded | - |

## 9. Files

- `workers/lane-b-climb/cand-wave1-reward.json`
- `workers/lane-b-climb/cand-wave2-reward.json`
- `workers/lane-b-climb/cand-wave3-reward.json`
- `workers/lane-b-climb/cand-wave4-reward.json`
- `workers/lane-b-climb/cand-wave5-reward.json`
- `workers/lane-b-climb/cand-wave6-reward.json`
- `workers/lane-b-climb/cand-wave7-reward.json`
- `workers/lane-b-climb/cand-screen-wave1.json`
- `workers/lane-b-climb/cand-screen-wave2.json`
- `workers/lane-b-climb/cand-screen-wave3.json`
- `workers/lane-b-climb/cand-gen2.json`
- `workers/lane-b-climb/cand-gen2b.json`
- `workers/lane-b-climb/cand-gen3.json`
- `workers/lane-b-climb/cand-gen3b.json`
- `workers/lane-b-climb/cand-gen4.json`
- `workers/lane-b-climb/cand-gen5.json`
- `workers/lane-b-climb/cand-gen6.json`
- `workers/lane-b-climb/cand-gen7.json`
- `workers/lane-b-climb/screen-wave1/screen.json`
- `workers/lane-b-climb/numbering-gen7.json`
- `workers/lane-b-climb/judge-list-wave5.txt`
- `workers/lane-b-climb/judge-list-controls.txt`
- `workers/lane-b-climb/fulljudge/ (local 15-rule pre-filter records)`
- `workers/lane-b-climb/numbering-check.json`
- `workers/lane-b-climb/reward-summary.md`
- `workers/lane-b-climb/reward-summary.json`
- `workers/lane-b-climb/batch_screen.py`
- `workers/lane-b-climb/local_probe.py`
- `workers/lane-b-climb/local_full_judge.py`
- `workers/lane-b-climb/precheck_numbering.py`
- `workers/lane-b-climb/collect.py`
- `workers/lane-b-climb/make_result.py`
- `workers/lane-b-climb/run_designs*.sh`
- `workers/lane-b-climb/watch_judge.sh`
- `workers/lane-b-climb/reused-r1b/` — r1b combos/neighbors/parent designs copied in for reuse (read-only source run).
- `workers/lane-b-climb/sample-cdr3-t0.20|t0.35|cdr12-t0.20/` — ProteinMPNN CDR resampling outputs (CPU; sequences not rewarded:
  resampling reverted 100D back to 100E, i.e. away from the step that made this family work).

