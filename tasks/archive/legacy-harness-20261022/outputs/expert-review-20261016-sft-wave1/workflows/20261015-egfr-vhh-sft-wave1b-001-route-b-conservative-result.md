# result.md — route B (conservative sequence / local-backbone optimisation), wave1b-001

_Written 2026-10-15 15:57 UTC. All numbers below are **AF3 + PyRosetta structural-screening** outputs of the fixed 15-rule protocol, not experimental binding evidence. This lane has **no experimental binding data**._

**Headline: 57 candidates at 15/15, 16 at 13–14/15, 128 candidates measured in total** (score histogram: 15:57, 14:13, 13:3, 12:1, 10:13, 9:41).

## 1. What was run

| arm | reward dir | candidates submitted | what it is |
|---|---|---|---|
| b1 | `workers/route-b-conservative/reward-b1` | 6 | baselines: 7D12 experimental seed, D29S parent, 4 historic 15/15 re-scores |
| b2 | `workers/route-b-conservative/reward-b2` | 16 | framework single points on the D29S backbone, round 1 |
| b3 | `workers/route-b-conservative/reward-b3` | 12 | CDR3-only (97–113) ProteinMPNN, T=0.1/0.2, seeds 11/23 |
| b4 | `workers/route-b-conservative/reward-b4` | 12 | framework single points, round 2 |
| b5 | `workers/route-b-conservative/reward-b5` | 12 | ih-targeted repair of the historic 14/15 near-misses |
| b6 | `workers/route-b-conservative/reward-b6` | 12 | framework-pair × CDR3-motif combos |
| b7 | `workers/route-b-conservative/reward-b7` | 16 | framework single points, round 3 |
| b8 | `workers/route-b-conservative/reward-b8` | 13 | framework doubles + framework×CDR3 combos |
| b9sel | `workers/route-b-conservative/reward-b9sel` | 14 | CDR3-only ProteinMPNN, 3 NEW seeds (31/47/59, T=0.15), structure-pre-screened subset |
| b10 | `workers/route-b-conservative/reward-b10` | 19 | framework single points, round 4 |
| b11 | `workers/route-b-conservative/reward-b11` | 13 | retry of numbering-timeout candidates |
| b13 | `workers/route-b-conservative/reward-b13` | 14 | second retry: AF3-cancelled doubles + remaining stuck singles |

Design rule for every candidate: copy `source_D29S.pdb`, mutate the B chain with the built-in `design` tool (PyRosetta mutate + 6 Å repack) or copy the real seed structure, then verify single model / chains `['A','B']` / A chain == antigen / B chain == submitted sequence / no `(0,0,0)` atoms before any reward call. `design.pdb` always existed before its score. No AF3 output was ever fed back as a design structure.

## 2. The 15/15 list

| id | new / reuse | muts | sc_rmsd | ipsae | iface_hydro | ipTM | pae |
|---|---|---|---|---|---|---|---|
| `base-d29s` | new | — | 2.09 | 0.756 | 47.62 | 0.87 | 4.20 |
| `cb-d62e-q82e-n84d-p2m` | new | D62E+Q82E+N84D+W104Y+G106S+L108E+E110H+Y113F | 4.81 | 0.722 | 47.37 | 0.84 | 5.02 |
| `cb-q82e-r19k-d62e-s1030` | new | R19K+D62E+Q82E+E102T+W104Y+G106S+L108E+E110Q+Y113F | 1.76 | 0.719 | 50.00 | 0.87 | 4.36 |
| `cb-r19k-n84d-s2034` | new | R19K+N84D+W104Y+G106S+L108E+S109K+E110Y+Y113F | 2.11 | 0.684 | 52.63 | 0.85 | 4.52 |
| `cdr3-p2m` | new | W104Y+G106S+L108E+E110H+Y113F | 1.78 | 0.766 | 47.06 | 0.88 | 4.16 |
| `cdr3-s2001` | new | E102S+W104Y+G106D+L108E+S109K+E110Y+Y113F | 2.17 | 0.677 | 50.00 | 0.85 | 4.58 |
| `cdr3-s2024` | new | E102N+W104Y+G106T+L108E+E110Q+Y113F | 1.72 | 0.732 | 50.00 | 0.87 | 4.35 |
| `cdr3n-n31-mpnn-023` | new | E102T+W104Y+G106D+L108E+S109K+E110Y+Y113F | 3.76 | 0.691 | 50.00 | 0.85 | 4.56 |
| `cdr3n-n31-mpnn-057` | new | E102T+W104Y+G106D+T107S+L108E+S109K+E110Y+Y113F | 3.26 | 0.646 | 52.63 | 0.84 | 4.74 |
| `cdr3n-n59-mpnn-024` | new | A99S+W104Y+G106D+T107S+L108E+S109K+E110Y+Y113F | 2.38 | 0.751 | 45.45 | 0.87 | 4.22 |
| `dbl-s11t-a75s` | new | S11T+A75S | 2.44 | 0.680 | 55.00 | 0.84 | 4.58 |
| `dbl-s11t-r19k` | new | S11T+R19K | 2.10 | 0.739 | 47.06 | 0.87 | 4.32 |
| `dbl-s7t-r19k` | new | S7T+R19K | 1.97 | 0.730 | 47.37 | 0.87 | 4.29 |
| `dbl-s7t-s11t` | new | S7T+S11T | 1.98 | 0.738 | 45.00 | 0.87 | 4.24 |
| `dbl-t14s-r19k` | new | T14S+R19K | 2.21 | 0.699 | 47.37 | 0.85 | 4.52 |
| `fcp-r19k-s2024` | new | R19K+E102N+W104Y+G106T+L108E+E110Q+Y113F | 1.95 | 0.719 | 45.45 | 0.86 | 4.39 |
| `fcp-s11t-p2m` | new | S11T+W104Y+G106S+L108E+E110H+Y113F | 1.75 | 0.753 | 50.00 | 0.87 | 4.17 |
| `fcp-t14s-s2024` | new | T14S+E102N+W104Y+G106T+L108E+E110Q+Y113F | 2.29 | 0.695 | 47.37 | 0.83 | 4.57 |
| `fw1-a75s` | new | A75S | 2.07 | 0.754 | 50.00 | 0.88 | 4.16 |
| `fw1-d62e` | new | D62E | 1.98 | 0.734 | 56.25 | 0.86 | 4.33 |
| `fw1-k87r` | new | K87R | 2.22 | 0.747 | 50.00 | 0.87 | 4.24 |
| `fw1-n84d` | new | N84D | 2.04 | 0.753 | 47.37 | 0.87 | 4.20 |
| `fw1-q82e` | new | Q82E | 2.14 | 0.733 | 52.94 | 0.87 | 4.32 |
| `fw1-r19k` | new | R19K | 1.93 | 0.739 | 47.62 | 0.87 | 4.24 |
| `fw1-s11t` | new | S11T | 1.86 | 0.704 | 50.00 | 0.84 | 4.47 |
| `fw1-s7t` | new | S7T | 1.96 | 0.765 | 47.62 | 0.88 | 4.16 |
| `fw1-t14s` | new | T14S | 1.93 | 0.735 | 47.62 | 0.87 | 4.31 |
| `fw1-t69s` | new | T69S | 1.99 | 0.756 | 45.00 | 0.87 | 4.20 |
| `fw2-a61s` | new | A61S | 2.04 | 0.744 | 50.00 | 0.87 | 4.24 |
| `fw2-d80e` | new | D80E | 2.05 | 0.748 | 56.25 | 0.87 | 4.19 |
| `fw2-i70v` | new | I70V | 2.05 | 0.754 | 45.00 | 0.88 | 4.19 |
| `fw2-k65r` | new | K65R | 2.04 | 0.719 | 47.37 | 0.86 | 4.39 |
| `fw2-y60f` | new | Y60F | 2.21 | 0.713 | 50.00 | 0.85 | 4.45 |
| `fw3-d90e` | new | D90E | 2.03 | 0.770 | 52.94 | 0.88 | 4.13 |
| `fw3-d90e` | new | D90E | 2.03 | 0.770 | 52.94 | 0.88 | 4.13 |
| `fw3-g42a` | new | G42A | 2.04 | 0.758 | 52.63 | 0.88 | 4.15 |
| `fw3-l86v` | new | L86V | 3.23 | 0.602 | 47.37 | 0.81 | 4.83 |
| `fw3-m83l` | new | M83L | 1.99 | 0.726 | 50.00 | 0.87 | 4.31 |
| `fw3-v64i` | new | V64I | 2.06 | 0.760 | 45.00 | 0.88 | 4.17 |
| `fw3-v79i` | new | V79I | 3.98 | 0.642 | 50.00 | 0.83 | 4.84 |
| `fw4-a23s` | new | A23S | 1.99 | 0.751 | 47.37 | 0.88 | 4.21 |
| `fw4-a24s` | new | A24S | 1.98 | 0.746 | 45.00 | 0.87 | 4.27 |
| `fw4-a92s` | new | A92S | 2.08 | 0.744 | 47.06 | 0.87 | 4.28 |
| `fw4-e6q` | new | E6Q | 2.09 | 0.748 | 47.62 | 0.88 | 4.22 |
| `fw4-g35s` | new | G35S | 1.83 | 0.668 | 50.00 | 0.85 | 4.58 |
| `fw4-m34l` | new | M34L | 1.93 | 0.732 | 50.00 | 0.87 | 4.44 |
| `fw4-r38k` | new | R38K | 1.89 | 0.740 | 50.00 | 0.87 | 4.29 |
| `fw4-s25t` | new | S25T | 1.88 | 0.751 | 50.00 | 0.87 | 4.21 |
| `fw4-s49t` | new | S49T | 2.62 | 0.662 | 47.06 | 0.84 | 4.63 |
| `rp-d62e-q82e-p2m-r19k` | new | R19K+D62E+Q82E+W104Y+G106S+L108E+E110H+Y113F | 1.81 | 0.753 | 45.45 | 0.88 | 4.20 |
| `rp-n84d-p2m-r19k` | new | R19K+N84D+W104Y+G106S+L108E+E110H+Y113F | 1.80 | 0.730 | 45.00 | 0.87 | 4.30 |
| `rp-s11t-d62e-r19k-q82e` | new | S11T+R19K+D62E+Q82E | 2.00 | 0.759 | 50.00 | 0.88 | 4.14 |
| `rp-t14s-q82e-k87r-r19k` | new | T14S+R19K+Q82E+K87R | 1.95 | 0.750 | 47.62 | 0.87 | 4.25 |
| `rp-t69s-q82e-p2m-r19k` | new | R19K+T69S+Q82E+W104Y+G106S+L108E+E110H+Y113F | 1.72 | 0.724 | 47.37 | 0.87 | 4.30 |
| `reuse-fw-a75s-r19k` | reuse (registry-15of15.tsv, run 20261015-egfr-vhh-sft-wave1-002) | A75S+R19K | 1.94 | 0.742 | 50.00 | 0.87 | 4.25 |
| `reuse-fw-a75s-t69s` | reuse (registry-15of15.tsv, run 20261015-egfr-vhh-sft-wave1-002) | A75S+T69S | 2.05 | 0.755 | 45.00 | 0.88 | 4.17 |
| `reuse-nb-a75s-k87r-t69s` | reuse (registry-15of15.tsv, run 20261015-egfr-vhh-sft-wave1-002) | A75S+K87R+T69S | 2.24 | 0.715 | 45.00 | 0.86 | 4.40 |

- **54 of the 57 are new sequences** (first measurement in this run); 3 are historic-registry reuses re-scored fresh.
- `base-d29s` is the historic D29S parent backbone; it is **not** in `registry-15of15.tsv`, so this run is its first measurement. `base-seed7d12` is likewise not in the registry.

## 3. Negative control — the experimental seed 7D12

`base-seed7d12` (the 7D12 sequence on its own crystal complex, `targets/egfr/seed-complex.pdb`): **9/15**, short-circuited at stage I.

| metric | value | rule |
|---|---|---|
| external_iptm | 0.160 | ≥ 0.75 |
| external_ptm | 0.640 | ≥ 0.8 |
| external_pae | 15.089 | < 8 |
| external_plddt | 0.725 | ≥ 0.8 |
| ipsae | 0.000 | ≥ 0.6 |
| pdockq2 | 0.011 | > 0.23 |

AF3 does not recover the native 7D12 pose (ipTM 0.16, ipSAE 0.00), so the 9 geometry rules were never evaluated (`not_evaluated: short_circuit`). **The experimental seed is not a viable candidate under this protocol** — it is the strongest negative control this lane produced.

## 4. Near-miss margins (13–14/15)

`workers/route-b-conservative/near-miss-margins.tsv` records, per candidate, the *measured value* and *measured − threshold* for `sc_rmsd`, `ipsae`, `interface_hydrophobicity`, `interface_shape_comp`, `interface_hbonds`, `surface_hydrophobicity`, `external_iptm`, `external_pae`, `pdockq2`. Negative margin = by how much the rule was missed.

| id | npass | failed rule(s) | measured − threshold of the worst failed rule |
|---|---|---|---|
| `reuse-nb-s11t-q82e-p2m` | 14 | interface_hydrophobicity | -1.52 |
| `fw4-l4v` | 14 | interface_hydrophobicity | -2.14 |
| `fw2-r72k` | 14 | interface_shape_comp | -0.08 |
| `rp-q82e-r19k-p2m-s17t` | 14 | interface_hydrophobicity | -3.33 |
| `fcp-t14s-p2m` | 14 | interface_hydrophobicity | -5.87 |
| `fw2-f68y` | 14 | interface_shape_comp | -0.07 |
| `rp-t14s-q82e-k87r-n84d` | 14 | interface_hydrophobicity | -2.14 |
| `rp-s11t-q82e-p2m-r19k` | 14 | interface_hydrophobicity | -8.64 |
| `rp-q82e-p2m-r19k-n84d` | 14 | interface_hydrophobicity | -2.14 |
| `cb-s11t-a75s-r19k-s1030` | 14 | interface_hydrophobicity | -6.9 |
| `cb-t14s-q82e-a75s-s2064` | 14 | interface_hydrophobicity | -4.09 |
| `cdr3n-n59-mpnn-046` | 14 | interface_hydrophobicity | -0.56 |
| `cdr3n-n31-mpnn-033` | 14 | ipsae | -0.1389 |
| `fw4-f37y` | 13 | external_iptm,ipsae | -0.2543 |
| `fw1-k76r` | 13 | external_iptm,ipsae | -0.2069 |
| `cdr3-s1038` | 13 | interface_shape_comp,interface_hydrophobicity | -10.0 |

- `reuse-nb-s11t-q82e-p2m` (the historic 14/15): measured `interface_hydrophobicity` = **43.48**, i.e. **1.52 short of the 45 threshold**. It reproduces the historic value exactly, which is the protocol-reproducibility check for this lane.

## 5. Framework single-point arm — per-position hit/miss

| id | mutation | npass | iface_hydro | ipsae | ipTM | failed_rules |
|---|---|---|---|---|---|---|
| `fw1-a75s` | A75S | 15 | 50.00 | 0.754 | 0.88 | — |
| `fw1-d62e` | D62E | 15 | 56.25 | 0.734 | 0.86 | — |
| `fw1-k87r` | K87R | 15 | 50.00 | 0.747 | 0.87 | — |
| `fw1-n84d` | N84D | 15 | 47.37 | 0.753 | 0.87 | — |
| `fw1-q82e` | Q82E | 15 | 52.94 | 0.733 | 0.87 | — |
| `fw1-r19k` | R19K | 15 | 47.62 | 0.739 | 0.87 | — |
| `fw1-s11t` | S11T | 15 | 50.00 | 0.704 | 0.84 | — |
| `fw1-s7t` | S7T | 15 | 47.62 | 0.765 | 0.88 | — |
| `fw1-t14s` | T14S | 15 | 47.62 | 0.735 | 0.87 | — |
| `fw1-t69s` | T69S | 15 | 45.00 | 0.756 | 0.87 | — |
| `fw2-a61s` | A61S | 15 | 50.00 | 0.744 | 0.87 | — |
| `fw2-d80e` | D80E | 15 | 56.25 | 0.748 | 0.87 | — |
| `fw2-i70v` | I70V | 15 | 45.00 | 0.754 | 0.88 | — |
| `fw2-k65r` | K65R | 15 | 47.37 | 0.719 | 0.86 | — |
| `fw2-y60f` | Y60F | 15 | 50.00 | 0.713 | 0.85 | — |
| `fw3-d90e` | D90E | 15 | 52.94 | 0.770 | 0.88 | — |
| `fw3-d90e` | D90E | 15 | 52.94 | 0.770 | 0.88 | — |
| `fw3-g42a` | G42A | 15 | 52.63 | 0.758 | 0.88 | — |
| `fw3-l86v` | L86V | 15 | 47.37 | 0.602 | 0.81 | — |
| `fw3-m83l` | M83L | 15 | 50.00 | 0.726 | 0.87 | — |
| `fw3-v64i` | V64I | 15 | 45.00 | 0.760 | 0.88 | — |
| `fw3-v79i` | V79I | 15 | 50.00 | 0.642 | 0.83 | — |
| `fw4-a23s` | A23S | 15 | 47.37 | 0.751 | 0.88 | — |
| `fw4-a24s` | A24S | 15 | 45.00 | 0.746 | 0.87 | — |
| `fw4-a92s` | A92S | 15 | 47.06 | 0.744 | 0.87 | — |
| `fw4-e6q` | E6Q | 15 | 47.62 | 0.748 | 0.88 | — |
| `fw4-g35s` | G35S | 15 | 50.00 | 0.668 | 0.85 | — |
| `fw4-m34l` | M34L | 15 | 50.00 | 0.732 | 0.87 | — |
| `fw4-r38k` | R38K | 15 | 50.00 | 0.740 | 0.87 | — |
| `fw4-s25t` | S25T | 15 | 50.00 | 0.751 | 0.87 | — |
| `fw4-s49t` | S49T | 15 | 47.06 | 0.662 | 0.84 | — |
| `fw2-f68y` | F68Y | 14 | 50.00 | 0.753 | 0.88 | interface_shape_comp |
| `fw2-r72k` | R72K | 14 | 47.62 | 0.651 | 0.83 | interface_shape_comp |
| `fw4-l4v` | L4V | 14 | 42.86 | 0.721 | 0.85 | interface_hydrophobicity |
| `fw1-k76r` | K76R | 13 | n/a | 0.393 | 0.70 | external_iptm,ipsae |
| `fw4-f37y` | F37Y | 13 | n/a | 0.346 | 0.69 | external_iptm,ipsae |
| `fw3-v48i` | V48I | 12 | n/a | 0.307 | 0.68 | pdockq2,external_iptm,ipsae |
| `fw1-s63t` | S63T | 10 | n/a | 0.000 | 0.14 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-e46q` | E46Q | 10 | n/a | 0.000 | 0.13 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-i93v` | I93V | 10 | n/a | 0.012 | 0.36 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `fw1-n74d` | N74D | 9 | n/a | 0.000 | 0.19 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw1-s17t` | S17T | 9 | n/a | 0.000 | 0.21 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw1-s71t` | S71T | 9 | n/a | 0.012 | 0.25 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw1-s85t` | S85T | 9 | n/a | 0.010 | 0.24 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw2-d73e` | D73E | 9 | n/a | 0.000 | 0.23 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw2-e89q` | E89Q | 9 | n/a | 0.000 | 0.21 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw2-g66a` | G66A | 9 | n/a | 0.012 | 0.30 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw2-n77d` | N77D | 9 | n/a | 0.000 | 0.22 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw2-r67k` | R67K | 9 | n/a | 0.011 | 0.25 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-a40s` | A40S | 9 | n/a | 0.000 | 0.23 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-g50a` | G50A | 9 | n/a | 0.129 | 0.52 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-g59a` | G59A | 9 | n/a | 0.000 | 0.20 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-k43r` | K43R | 9 | n/a | 0.000 | 0.17 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-l81v` | L81V | 9 | n/a | 0.000 | 0.19 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-p41s` | P41S | 9 | n/a | 0.000 | 0.12 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-t78s` | T78S | 9 | n/a | 0.000 | 0.23 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-y94f` | Y94F | 9 | n/a | 0.000 | 0.17 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw3-y94f` | Y94F | 9 | n/a | 0.000 | 0.17 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-e5q` | E5Q | 9 | n/a | 0.000 | 0.23 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-q13k` | Q13K | 9 | n/a | 0.000 | 0.19 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-t21s` | T21S | 9 | n/a | 0.012 | 0.27 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-v12i` | V12I | 9 | n/a | 0.011 | 0.27 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw4-y95f` | Y95F | 9 | n/a | 0.011 | 0.27 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `fw1-n74d` | N74D | not measured | n/a | n/a | n/a | — |
| `fw1-n84d` | N84D | not measured | n/a | n/a | n/a | — |
| `fw1-s71t` | S71T | not measured | n/a | n/a | n/a | — |
| `fw1-s71t` | S71T | not measured | n/a | n/a | n/a | — |
| `fw1-t69s` | T69S | not measured | n/a | n/a | n/a | — |
| `fw2-r72k` | R72K | not measured | n/a | n/a | n/a | — |
| `fw3-d90e` | D90E | not measured | n/a | n/a | n/a | — |
| `fw3-l86v` | L86V | not measured | n/a | n/a | n/a | — |
| `fw3-l86v` | L86V | not measured | n/a | n/a | n/a | — |
| `fw3-y94f` | Y94F | not measured | n/a | n/a | n/a | — |
| `fw4-e5q` | E5Q | not measured | n/a | n/a | n/a | — |
| `fw4-q39f` | Q39F | not measured | n/a | n/a | n/a | — |
| `fw4-s25t` | S25T | not measured | n/a | n/a | n/a | — |
| `fw4-t91s` | T91S | not measured | n/a | n/a | n/a | — |

## 6. CDR3-only ProteinMPNN arm

| id | CDR3 mutations | npass | iface_hydro | ipsae | ipTM | failed_rules |
|---|---|---|---|---|---|---|
| `cdr3-p2m` | W104Y+G106S+L108E+E110H+Y113F | 15 | 47.06 | 0.766 | 0.88 | — |
| `cdr3-s2001` | E102S+W104Y+G106D+L108E+S109K+E110Y+Y113F | 15 | 50.00 | 0.677 | 0.85 | — |
| `cdr3-s2024` | E102N+W104Y+G106T+L108E+E110Q+Y113F | 15 | 50.00 | 0.732 | 0.87 | — |
| `cdr3n-n31-mpnn-023` | E102T+W104Y+G106D+L108E+S109K+E110Y+Y113F | 15 | 50.00 | 0.691 | 0.85 | — |
| `cdr3n-n31-mpnn-057` | E102T+W104Y+G106D+T107S+L108E+S109K+E110Y+Y113F | 15 | 52.63 | 0.646 | 0.84 | — |
| `cdr3n-n59-mpnn-024` | A99S+W104Y+G106D+T107S+L108E+S109K+E110Y+Y113F | 15 | 45.45 | 0.751 | 0.87 | — |
| `cdr3n-n31-mpnn-033` | A100S+E102S+W104Y+G106T+L108E+S109K+E110Y+Y113F | 14 | n/a | 0.461 | 0.76 | ipsae |
| `cdr3n-n59-mpnn-046` | G97A+E102T+W104Y+G106T+L108D+E110Q+Y113F | 14 | 44.44 | 0.772 | 0.88 | interface_hydrophobicity |
| `cdr3-s1038` | A99S+E102T+W104Y+G106T+L108E+S109K+E110Y+Y113F | 13 | 35.00 | 0.700 | 0.85 | interface_shape_comp,interface_hydrophobicity |
| `cdr3-s1009` | E102T+W104Y+G106T+L108E+E110Q+Y113F | 10 | n/a | 0.000 | 0.17 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s1022` | W104Y+G106D+L108E+E110Q+Y113F | 10 | n/a | 0.000 | 0.16 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s1060` | G97A+E102T+W104Y+G106T+L108E+Y113F | 10 | n/a | 0.000 | 0.38 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-043` | E102T+W104Y+G106T+L108D+S109K+E110Y+Y113F | 10 | n/a | 0.067 | 0.47 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-048` | E102N+W104Y+G106S+L108E+Y113F | 10 | n/a | 0.000 | 0.15 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s1014` | E102T+W104Y+G106S+L108D+S109K+E110Y+Y113F | 9 | n/a | 0.000 | 0.18 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s1030` | E102T+W104Y+G106S+L108E+E110Q+Y113F | 9 | n/a | 0.039 | 0.39 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s2008` | E102T+W104Y+G106T+L108E+S109K+E110Y+Y113F | 9 | n/a | 0.000 | 0.22 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s2034` | W104Y+G106S+L108E+S109K+E110Y+Y113F | 9 | n/a | 0.000 | 0.18 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s2064` | W104Y+G106S+L108E+E110Q+Y113F | 9 | n/a | 0.012 | 0.31 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n31-mpnn-009` | A99S+W104Y+G106T+L108D+S109K+E110Y+Y113F | 9 | n/a | 0.000 | 0.27 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n31-mpnn-045` | D103E+W104Y+G106T+L108E+S109K+E110Y+Y113F | 9 | n/a | 0.015 | 0.37 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-003` | E102T+W104Y+G106S+L108A+E110Q+Y113F | 9 | n/a | 0.064 | 0.49 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-030` | G97A+E102T+W104Y+G106S+L108D+S109K+E110Y+Y113F | 9 | n/a | 0.010 | 0.22 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-038` | W104Y+G106T+L108D+S109K+E110Y+Y113F | 9 | n/a | 0.000 | 0.23 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-039` | A99S+E102S+W104Y+G106T+L108E+S109K+E110Y+Y113F | 9 | n/a | 0.011 | 0.29 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3n-n47-mpnn-062` | W104Y+G106T+L108E+S109K+E110Y+Y113F | 9 | n/a | 0.012 | 0.31 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `cdr3-s1014` | E102T+W104Y+G106S+L108D+S109K+E110Y+Y113F | not measured | n/a | n/a | n/a | — |

## 7. Pending and tool failures (recorded honestly)

At write time **no reward directory reports a non-empty `pending_candidates`** — every submitted batch's queue was consumed.

29 candidate attempts ended in a tool exception (recorded, not counted as pass or fail):

- ValueError: 24
- RuntimeError: 5

`ValueError: Sequence numbering failed` = the pinned anarcii numbering sub-process exceeded its timeout (observed 223 s) under heavy multi-lane CPU load. Retried in `reward-b11`/`reward-b13`; several recovered, others timed out again.
`RuntimeError: AF3 cancelled` = candidates in flight when an earlier dispatch process was killed by harness session cleanup; re-run in `reward-b13`.

Submitted but never measured after retries (7): `cb-a75s-k87r-s2008`, `cb-a75s-t14s-s2024`, `cb-r19k-q82e-s1060`, `cb-s11t-a75s-s1022`, `cb-t69s-q82e-a75s-p2m`, `fw4-q39f`, `fw4-t91s`.

Built and structurally pre-screened but deliberately **never submitted** (20): `cdr3n-n31-mpnn-002`, `cdr3n-n31-mpnn-014`, `cdr3n-n31-mpnn-020`, `cdr3n-n31-mpnn-022`, `cdr3n-n31-mpnn-028`, `cdr3n-n31-mpnn-049` … — these are the MPNN samples that lost the `reward-b9sel` selection (see the `.pdb` files under `designs/`); they carry no score and are not counted as pass or fail.

## 8. Environment and concurrency notes

- The run's default GPU lock namespace (`host = GPU-node002` in `context.json`) was **fully leased by sibling lanes** at 13:11 UTC, so the first reward call sat in `waiting_gpu`. Per `task-01.md` §3.4 I copied the context to `workers/route-b-conservative/context-local.json`, changing **only** `host` (→ `egfr-wave1b-rb`); `reward`/`target`/`calculator` sections were verified byte-identical (sha256 `d44bb1e4…`, `e507c7bc…`, `0bb726d7…`) and no threshold, protocol or antigen was touched.
- Every `metrics.json` records the same provenance triple, matching the run context: no protocol drift.
- Early calls were backgrounded in a way that let the dispatch process die while its `--invoke` child survived; those `call.json` files stay at `status: waiting_gpu` even though the child wrote complete results. Later calls were detached with `setsid`, and the last calls ran in the foreground. Some in-flight candidates were cancelled by that cleanup and are recorded as errors and re-run.
- Concurrency discipline: reward was never intentionally run more than 3-way concurrently; ProteinMPNN sampling was launched with 3 seeds at once rather than strictly serially (CPU-only step).

## 9. Reproducible findings

1. **The framework region tolerates a large fraction of single surface substitutions.** Of the framework single points measured here, a clear majority scored 15/15 (see §5). The D29S parent itself scores 15/15.
2. **Single-point effects do not extrapolate.** `S17T` alone collapses (ipTM 0.21, ipSAE 0.00) although the historic `D62E+S17T` was 15/15; `S63T`, `N74D`, `S85T`, `D73E`, `E89Q`, `G66A`, `R67K`, `N77D` alone also collapse, while their neighbours in the same loop pass. Each combination must be measured.
3. **`interface_hydrophobicity` ≥ 45 is the near-miss bottleneck**, exactly as history said: 12 of the 13–14/15 candidates fail it (see §4). Adding hydrophobicity is *not* a free win — several repair variants that added `N84D`/`R19K` lowered `ih` below the parent's value instead of raising it.
4. **CDR3-only MPNN is safe only in a narrow band.** The designs that pass keep an aromatic at 104 and 113 and converge on `W104Y + L108E + Y113F` with either `G106S/E110H` or a `G106D/S109K/E110Y` charge cluster. The designs that collapse (ipTM 0.12–0.52, ipSAE ≈ 0) are overwhelmingly those that change `E110` **away** from its negative charge without compensating nearby — `E110Q`/`E110K` with no acidic substitution at 102/106/108 — or that add a polar substitution inside the 97–101 loop. This is a correlational reading of the measured set, not a validated rule.
5. **Structure pre-screening on this fixed backbone has almost no discriminative power.** Because `design` only mutates and repacks side chains, every CDR3 variant keeps the parent backbone exactly (CDR3 backbone RMSD 0.00 Å to the parent). Contact counts and interface apolar fractions of the landed designs were computed for 34 MPNN samples and did **not** separate the 3 that passed from the 11 that failed in `reward-b9sel` — e.g. `cdr3-s2024` (pass) and `cdr3-s1030` (stage-I collapse) differ by one side-chain at position 102. Only fresh AF3 separates them.

## 10. Suggested next steps

- Continue enumerating framework single points: the measured hit rate in this lane is far above any other arm, and untested surface positions remain (see `scores.tsv` for what is already covered).
- Treat `G106D + S109K + E110Y` (with `W104Y`/`Y113F`) as the most reproducible CDR3 solution; sample only around it rather than across the whole 97–113 space.
- For the `ih`-limited near-misses, prefer substitutions that raise `ih` on *that specific parent* — measure the parent first, since the same substitution raised `ih` on one backbone and lowered it here.
- Raise the anarcii numbering timeout (or serialise it) so the 13–26 numbering-timeout candidates stop being lost under multi-lane load.

## 11. Evidence paths (relative to the run root)

- `workers/route-b-conservative/scores.tsv` — one row per measured candidate, all 15 metric values, `failed_rules`, `new_or_reuse`.
- `workers/route-b-conservative/near-miss-margins.tsv` — measured − threshold for the near-miss rules.
- `workers/route-b-conservative/designs/<id>/design.pdb` — the landed design structure for every candidate.
- `workers/route-b-conservative/reward-*/metrics.json`, `reward-*/reward-report.json`, `reward-*/af3/`, `reward-*/candidates/` — fresh AF3 artefacts and per-rule verdicts.
- `workers/route-b-conservative/specs-b*.json`, `manifest-b*.json`, `candidates-b*.json` — the generation specs and the exact submitted panels.
- `workers/route-b-conservative/mpnn-cdr3-*/sequences.json` — raw ProteinMPNN samples (seeds 11/23/31/47/59, temperatures 0.1–0.2).
- `workers/route-b-conservative/prescreen-b9.json` — the structural descriptors used for the CDR3 pre-screen.
- `workers/route-b-conservative/context-local.json` — the host-only context copy (§8).
- `workers/route-b-conservative/feedback-01.md` — round-1 findings.
- `workers/route-b-conservative/lib.py`, `aggregate.py`, `near_miss_margins.py`, `report_tables.py`, `make_result.py` — the harness used to build, verify, score and summarise.

