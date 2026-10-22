# Route B (conservative) — CTLA4 VHH SFT wave1b-001, worker `routeB-conservative`

Task file: `task-01.md` (+ feedback rounds `task-02.md` ... `task-06.md`). Hard deadline **16:04 UTC**, delivery **15:50 UTC**.

**Scope / disclaimer.** All numbers below are `reward` = fresh AlphaFold3 inference + official ipSAE + PyRosetta geometry, scored against the 15 structural-screening rules of `germinal-af3-live-pdl1-v1` (`src/biology/reward.json`). This is *structural screening evidence only*: no experimental binding, affinity, expression or functional claim is made anywhere in this report. Any rule that did not produce a value is reported as `not_evaluated`/`unavailable` (short-circuit gating), never as a pass.

## 1. Headline counts

- Unique candidate sequences scored by this worker: **178** (all checked against both ledgers: `624` keys each in `evidence/baseline-global-ledger-upto-wave1-001.json` and `runs/20261015-ctla4-vhh-sft-wave1-001/evidence/global-verdict-ledger.json`; **0 overlaps**, so every sequence below is `NEW`).
- **15/15 (all rules pass): 14**
- **14/15: 4**
- **13/15: 0**
- AF3-inference failures (candidate went in, no metrics; recorded as `incomplete`, not as a fail): see §6.

## 2. 15/15 candidates

Every id below was checked **twice** against both 624-key ledgers (before submission by `scripts/plan_grid*.py`, after scoring by `scripts/analyze.py` -> `origin`): all 14 are `NEW`, i.e. the exact 125-residue binder sequence does **not** occur in `baseline-global-ledger-upto-wave1-001.json` or `global-verdict-ledger.json` (0 `HIST-REUSE`).

| # | id | non-mosaic mutations (vs seed) | full mutation set (vs seed) | ipsae | hyd(iface) | surf | ipTM | PAE | sc_rmsd | pct_cdr | shape | hbonds | pdockq2 | dedup | evidence dir |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `x05_retry_109I_30A_56A` | D109I S30A T56A | A98S D109I N114S R103V S107P S30A T56A W105Y Y115V | 0.665098 | 50.0 | 0.38 | 0.84 | 4.922 | 1.51 | 0.8 | 0.77 | 15.0 | 0.7517 | NEW | `workers/routeB-conservative/reward-11/candidates/x05_retry_109I_30A_56A` |
| 2 | `v06_g1166S` | D109M G66S S30A T56A | A98S D109M G66S N114S R103V S107P S30A T56A W105Y Y115V | 0.65645 | 57.89 | 0.37 | 0.82 | 5.061 | 1.24 | 0.895 | 0.77 | 14.0 | 0.7163 | NEW | `workers/routeB-conservative/reward-12/candidates/v06_g1166S` |
| 3 | `x06_retry_109A_30A_56A` | D109A S30A T56A | A98S D109A N114S R103V S107P S30A T56A W105Y Y115V | 0.639868 | 50.0 | 0.38 | 0.83 | 4.932 | 0.98 | 0.818 | 0.78 | 16.0 | 0.7803 | NEW | `workers/routeB-conservative/reward-11/candidates/x06_retry_109A_30A_56A` |
| 4 | `g30_109V_30A_76L_56V` | D109V K76L S30A T56V | A98S D109V K76L N114S R103V S107P S30A T56V W105Y Y115V | 0.634263 | 55.56 | 0.38 | 0.84 | 5.046 | 1.63 | 0.833 | 0.74 | 14.0 | 0.7415 | NEW | `workers/routeB-conservative/reward-03/candidates/g30_109V_30A_76L_56V` |
| 5 | `g11_109M_30A_56A` | D109M S30A T56A | A98S D109M N114S R103V S107P S30A T56A W105Y Y115V | 0.634006 | 55.0 | 0.4 | 0.82 | 5.263 | 1.87 | 0.85 | 0.77 | 15.0 | 0.7041 | NEW | `workers/routeB-conservative/reward-02/candidates/g11_109M_30A_56A` |
| 6 | `v03_g1142S` | D109M G42S S30A T56A | A98S D109M G42S N114S R103V S107P S30A T56A W105Y Y115V | 0.633947 | 57.89 | 0.38 | 0.82 | 5.316 | 2.44 | 0.895 | 0.78 | 13.0 | 0.7048 | NEW | `workers/routeB-conservative/reward-12/candidates/v03_g1142S` |
| 7 | `r07_n18_A23S` | A23S D109M K76L N31A T56V | A23S A98S D109M K76L N114S N31A R103V S107P T56V W105Y Y115V | 0.623887 | 52.38 | 0.39 | 0.83 | 5.201 | 1.37 | 0.857 | 0.8 | 13.0 | 0.7179 | NEW | `workers/routeB-conservative/reward-08/candidates/r07_n18_A23S` |
| 8 | `p04_109T_30A_56A` | D109T S30A T56A | A98S D109T N114S R103V S107P S30A T56A W105Y Y115V | 0.622225 | 47.62 | 0.35 | 0.83 | 4.991 | 0.98 | 0.81 | 0.77 | 14.0 | 0.7654 | NEW | `workers/routeB-conservative/reward-06/candidates/p04_109T_30A_56A` |
| 9 | `m11_h3_109T` | D109T T56A | A98S D109T N114S R103V S107P T56A W105Y Y115V | 0.613412 | 45.0 | 0.37 | 0.82 | 5.219 | 1.54 | 0.8 | 0.76 | 15.0 | 0.7109 | NEW | `workers/routeB-conservative/reward-04/candidates/m11_h3_109T` |
| 10 | `r08_n18_G66S` | D109M G66S K76L N31A T56V | A98S D109M G66S K76L N114S N31A R103V S107P T56V W105Y Y115V | 0.612636 | 57.89 | 0.39 | 0.82 | 5.364 | 1.42 | 0.842 | 0.79 | 15.0 | 0.6999 | NEW | `workers/routeB-conservative/reward-08/candidates/r08_n18_G66S` |
| 11 | `w04_109Q_30A_56A` | D109Q S30A T56A | A98S D109Q N114S R103V S107P S30A T56A W105Y Y115V | 0.606773 | 50.0 | 0.34 | 0.82 | 5.299 | 1.57 | 0.8 | 0.76 | 15.0 | 0.7041 | NEW | `workers/routeB-conservative/reward-11/candidates/w04_109Q_30A_56A` |
| 12 | `x01_retry_30A_56A_109N` | D109N S30A T56A | A98S D109N N114S R103V S107P S30A T56A W105Y Y115V | 0.606336 | 50.0 | 0.37 | 0.83 | 5.093 | 1.71 | 0.818 | 0.76 | 16.0 | 0.7261 | NEW | `workers/routeB-conservative/reward-10/candidates/x01_retry_30A_56A_109N` |
| 13 | `p10_109S_30A_56A_102A` | G102A S30A T56A | A98S D109S G102A N114S R103V S107P S30A T56A W105Y Y115V | 0.606261 | 50.0 | 0.34 | 0.82 | 5.249 | 1.95 | 0.8 | 0.79 | 16.0 | 0.6942 | NEW | `workers/routeB-conservative/reward-06/candidates/p10_109S_30A_56A_102A` |
| 14 | `y03_m10_31A` | D109N N31A T56A | A98S D109N N114S N31A R103V S107P T56A W105Y Y115V | 0.603436 | 50.0 | 0.38 | 0.82 | 5.39 | 1.62 | 0.8 | 0.79 | 13.0 | 0.6819 | NEW | `workers/routeB-conservative/reward-10/candidates/y03_m10_31A` |

Full 15-metric dump (verbatim) for each 15/15:

- `x05_retry_109I_30A_56A` — mutations `A98S D109I N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.84, "external_pae": 4.921797151518231, "external_plddt": 0.9094593126385808, "external_ptm": 0.87, "interface_hbonds": 15.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.77, "ipsae": 0.665098, "pdockq2": 0.7517, "percent_interface_cdr": 0.8, "sc_rmsd": 1.51, "surface_hydrophobicity": 0.38}`
- `v06_g1166S` — mutations `A98S D109M G66S N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.061415095937273, "external_plddt": 0.90116650055371, "external_ptm": 0.85, "interface_hbonds": 14.0, "interface_hydrophobicity": 57.89, "interface_shape_comp": 0.77, "ipsae": 0.65645, "pdockq2": 0.7163, "percent_interface_cdr": 0.8947368421052632, "sc_rmsd": 1.24, "surface_hydrophobicity": 0.37}`
- `x06_retry_109A_30A_56A` — mutations `A98S D109A N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.83, "external_pae": 4.931976832799878, "external_plddt": 0.912922431982232, "external_ptm": 0.87, "interface_hbonds": 16.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.78, "ipsae": 0.639868, "pdockq2": 0.7803, "percent_interface_cdr": 0.8181818181818182, "sc_rmsd": 0.98, "surface_hydrophobicity": 0.38}`
- `g30_109V_30A_76L_56V` — mutations `A98S D109V K76L N114S R103V S107P S30A T56V W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.84, "external_pae": 5.046373350945824, "external_plddt": 0.9115211751662972, "external_ptm": 0.87, "interface_hbonds": 14.0, "interface_hydrophobicity": 55.56, "interface_shape_comp": 0.74, "ipsae": 0.634263, "pdockq2": 0.7415, "percent_interface_cdr": 0.8333333333333334, "sc_rmsd": 1.63, "surface_hydrophobicity": 0.38}`
- `g11_109M_30A_56A` — mutations `A98S D109M N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.263249165946925, "external_plddt": 0.8999143569844789, "external_ptm": 0.85, "interface_hbonds": 15.0, "interface_hydrophobicity": 55.0, "interface_shape_comp": 0.77, "ipsae": 0.634006, "pdockq2": 0.7041, "percent_interface_cdr": 0.85, "sc_rmsd": 1.87, "surface_hydrophobicity": 0.4}`
- `v03_g1142S` — mutations `A98S D109M G42S N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.3161882504360785, "external_plddt": 0.8999009966777409, "external_ptm": 0.85, "interface_hbonds": 13.0, "interface_hydrophobicity": 57.89, "interface_shape_comp": 0.78, "ipsae": 0.633947, "pdockq2": 0.7048, "percent_interface_cdr": 0.8947368421052632, "sc_rmsd": 2.44, "surface_hydrophobicity": 0.38}`
- `r07_n18_A23S` — mutations `A23S A98S D109M K76L N114S N31A R103V S107P T56V W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.83, "external_pae": 5.200763772460161, "external_plddt": 0.9047069290465631, "external_ptm": 0.86, "interface_hbonds": 13.0, "interface_hydrophobicity": 52.38, "interface_shape_comp": 0.8, "ipsae": 0.623887, "pdockq2": 0.7179, "percent_interface_cdr": 0.8571428571428571, "sc_rmsd": 1.37, "surface_hydrophobicity": 0.39}`
- `p04_109T_30A_56A` — mutations `A98S D109T N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.83, "external_pae": 4.9911802062693695, "external_plddt": 0.9130125901275652, "external_ptm": 0.87, "interface_hbonds": 14.0, "interface_hydrophobicity": 47.62, "interface_shape_comp": 0.77, "ipsae": 0.622225, "pdockq2": 0.7654, "percent_interface_cdr": 0.8095238095238095, "sc_rmsd": 0.98, "surface_hydrophobicity": 0.35}`
- `m11_h3_109T` — mutations `A98S D109T N114S R103V S107P T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.219455028874324, "external_plddt": 0.9051762749445676, "external_ptm": 0.86, "interface_hbonds": 15.0, "interface_hydrophobicity": 45.0, "interface_shape_comp": 0.76, "ipsae": 0.613412, "pdockq2": 0.7109, "percent_interface_cdr": 0.8, "sc_rmsd": 1.54, "surface_hydrophobicity": 0.37}`
- `r08_n18_G66S` — mutations `A98S D109M G66S K76L N114S N31A R103V S107P T56V W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.364078985249538, "external_plddt": 0.9012963988919668, "external_ptm": 0.86, "interface_hbonds": 15.0, "interface_hydrophobicity": 57.89, "interface_shape_comp": 0.79, "ipsae": 0.612636, "pdockq2": 0.6999, "percent_interface_cdr": 0.8421052631578947, "sc_rmsd": 1.42, "surface_hydrophobicity": 0.39}`
- `w04_109Q_30A_56A` — mutations `A98S D109Q N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.29871462683534, "external_plddt": 0.90413567867036, "external_ptm": 0.86, "interface_hbonds": 15.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.76, "ipsae": 0.606773, "pdockq2": 0.7041, "percent_interface_cdr": 0.8, "sc_rmsd": 1.57, "surface_hydrophobicity": 0.34}`
- `x01_retry_30A_56A_109N` — mutations `A98S D109N N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.83, "external_pae": 5.093332655929821, "external_plddt": 0.9116089246119734, "external_ptm": 0.86, "interface_hbonds": 16.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.76, "ipsae": 0.606336, "pdockq2": 0.7261, "percent_interface_cdr": 0.8181818181818182, "sc_rmsd": 1.71, "surface_hydrophobicity": 0.37}`
- `p10_109S_30A_56A_102A` — mutations `A98S D109S G102A N114S R103V S107P S30A T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.2490592558722415, "external_plddt": 0.9055341098169717, "external_ptm": 0.85, "interface_hbonds": 16.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.79, "ipsae": 0.606261, "pdockq2": 0.6942, "percent_interface_cdr": 0.8, "sc_rmsd": 1.95, "surface_hydrophobicity": 0.34}`
- `y03_m10_31A` — mutations `A98S D109N N114S N31A R103V S107P T56A W105Y Y115V`
  - `{"binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "clashes": 0, "external_iptm": 0.82, "external_pae": 5.389925316262765, "external_plddt": 0.9011988901220866, "external_ptm": 0.86, "interface_hbonds": 13.0, "interface_hydrophobicity": 50.0, "interface_shape_comp": 0.79, "ipsae": 0.603436, "pdockq2": 0.6819, "percent_interface_cdr": 0.8, "sc_rmsd": 1.62, "surface_hydrophobicity": 0.38}`

## 3. 14/15 and 13/15 (missing rule + distance to threshold)

| id | passed | missing rule(s) | value vs threshold | reading | ipsae | hyd(iface) | surf | sc_rmsd | evidence dir |
|---|---|---|---|---|---|---|---|---|---|
| `z07_q02_76L_102A` | 14/15 | interface_hydrophobicity | interface_hydrophobicity: 42.8600 (need >= 45, short by 2.1400) | resolved the ipsae side of `q02` (0.6104 -> 0.6548) but only moved hyd 40.0 -> 42.86; needs one more apolar residue in the 4 A interface set. The seven second-round attempts (`reward-13/c*`) all lost more ipsae than the 0.0548 margin. | 0.654813 | 42.86 | 0.37 | 1.55 | `workers/routeB-conservative/reward-11/candidates/z07_q02_76L_102A` |
| `n18_d12_109M` | 14/15 | surface_hydrophobicity | surface_hydrophobicity: 0.4100 (need <= 0.4, over by 0.0100) | **solved in this run**: the same parent plus one non-interface/non-CDR apolar-surface -> polar change (`A23S` = `r07_n18_A23S` 15/15, `G66S` = `r08_n18_G66S` 15/15, both surf 0.39). Listed here as the parent record only. | 0.62041 | 55.0 | 0.41 | 1.39 | `workers/routeB-conservative/reward-05/candidates/n18_d12_109M` |
| `q02_56S_109G` | 14/15 | interface_hydrophobicity | interface_hydrophobicity: 40.0000 (need >= 45, short by 5.0000) | **unresolved**: 17 dedicated path-A/path-B attempts in this run (10 in `reward-10/11`, 7 in `reward-13`; see section 8) all fall below the ipsae gate; on `T56S` every added interface apolar residue costs 0.014-0.13 ipsae. | 0.6104 | 40.0 | 0.34 | 1.61 | `workers/routeB-conservative/reward-07/candidates/q02_56S_109G` |
| `m10_h3_109N` | 14/15 | interface_hydrophobicity | interface_hydrophobicity: 42.8600 (need >= 45, short by 2.1400) | **solved in this run**: `N31A` (path A partner, not an interface hydrophobization) -> `y03_m10_31A` 15/15 (hyd 42.86 -> 50.0, ipsae 0.6034). | 0.603916 | 42.86 | 0.34 | 1.71 | `workers/routeB-conservative/reward-04/candidates/m10_h3_109N` |

Nearest-approach (ipsae >= 0.5 but short-circuited at the ipsae gate; nothing else was measured, so they are **not** 13/15 or 14/15):

| id | ipsae (needed >= 0.6) | hyd(iface) | evidence dir |
|---|---|---|---|
| `q10_30A_56S_109G` | 0.5987 (need >= 0.6, short by 0.0013) | None | `workers/routeB-conservative/reward-07/candidates/q10_30A_56S_109G` |
| `v01_g1123S` | 0.5981 (need >= 0.6, short by 0.0019) | None | `workers/routeB-conservative/reward-12/candidates/v01_g1123S` |
| `e02_109K_30A_56A` | 0.5976 (need >= 0.6, short by 0.0024) | None | `workers/routeB-conservative/reward-12/candidates/e02_109K_30A_56A` |
| `z06_q02_76L_31A` | 0.5962 (need >= 0.6, short by 0.0038) | None | `workers/routeB-conservative/reward-11/candidates/z06_q02_76L_31A` |
| `m09_h3_109P` | 0.5920 (need >= 0.6, short by 0.0080) | None | `workers/routeB-conservative/reward-04/candidates/m09_h3_109P` |
| `q04_56S_109V` | 0.5908 (need >= 0.6, short by 0.0092) | None | `workers/routeB-conservative/reward-07/candidates/q04_56S_109V` |
| `p13_109F_30A_56A` | 0.5870 (need >= 0.6, short by 0.0130) | None | `workers/routeB-conservative/reward-06/candidates/p13_109F_30A_56A` |
| `q05_56S_109P` | 0.5843 (need >= 0.6, short by 0.0157) | None | `workers/routeB-conservative/reward-07/candidates/q05_56S_109P` |
| `q01_56S_109M` | 0.5815 (need >= 0.6, short by 0.0185) | None | `workers/routeB-conservative/reward-07/candidates/q01_56S_109M` |
| `q06_56S_109N` | 0.5790 (need >= 0.6, short by 0.0210) | None | `workers/routeB-conservative/reward-07/candidates/q06_56S_109N` |
| `p12_109L_30A_56A` | 0.5779 (need >= 0.6, short by 0.0221) | None | `workers/routeB-conservative/reward-06/candidates/p12_109L_30A_56A` |
| `g01_109M_30M_56V` | 0.5778 (need >= 0.6, short by 0.0222) | None | `workers/routeB-conservative/reward-02/candidates/g01_109M_30M_56V` |

## 4. 30 x 56 x 109 compatibility matrix

# 30 x 56 x 109 compatibility matrix (mosaic CDR3 background)

cell best = max ipsae; PASS = any 15/15 (or 14/15 marked) entry in that cell. HIST = historical ledger, reward-0N = this run.

| S30 | T56 | D109 | best ipsae | best entry | 15/15? | hyd | source |
|---|---|---|---|---|---|---|---|
| S30(S) | T56(T) | D109S(mosaic) | 0.0 | r9_109D | no | 52.94 | HIST |
| S30(S) | T56(T) | D109A | 0.6463 | r1_76L_102A_109A | YES | 55.56 | HIST |
| S30(S) | T56(T) | D109C | 0.0 | r9_109C | no | 47.37 | HIST |
| S30(S) | T56(T) | D109E | 0.0 | r9_109E | no | 50.0 | HIST |
| S30(S) | T56(T) | D109F | 0.5905 | r6_109F_31A | no/14 | 47.62 | HIST |
| S30(S) | T56(T) | D109G | 0.6998 | b2_31A_109G_76L | YES | 47.37 | HIST |
| S30(S) | T56(T) | D109H | 0.0 | r8_109H | no | 50.0 | HIST |
| S30(S) | T56(T) | D109I | 0.6504 | r5_109I_31A | YES | 47.37 | HIST |
| S30(S) | T56(T) | D109L | 0.4958 | r4_109L_55A | no/14 | 47.62 | HIST |
| S30(S) | T56(T) | D109M | 0.6359 | r1_102A_109M | YES | 47.62 | HIST |
| S30(S) | T56(T) | D109N | 0.6546 | r9_76L_109N | YES | 47.37 | HIST |
| S30(S) | T56(T) | D109P | 0.562 | r8_109P | no/14 | 50.0 | HIST |
| S30(S) | T56(T) | D109Q | 0.0 | r4_109Q_55A | no | 56.25 | HIST |
| S30(S) | T56(T) | D109S | 0.5706 | ga06_G102A | no/14 | 45.0 | HIST |
| S30(S) | T56(T) | D109T | 0.5925 | r8_109T | no/14 | 47.37 | HIST |
| S30(S) | T56(T) | D109V | 0.6782 | r1_102A_109V | YES | 45.0 | HIST |
| S30(S) | T56(T) | D109W | 0.6287 | sw_S109W_N31A | YES | 50.0 | HIST |
| S30(S) | T56(T) | D109Y | 0.5817 | mv15_S109Y | no | 42.11 | HIST |
| S30(S) | T56A | D109S(mosaic) | 0.3274 | iggm_d108_110_0 | no | None | HIST |
| S30(S) | T56A | D109A | 0.6636 | ctrl_rb15_d15 | YES | 60.0 | HIST |
| S30(S) | T56A | D109F | 0.1204 | h9_31A_109F_56A | no | None | HIST |
| S30(S) | T56A | D109G | 0.5418 | m01_k8_109G | no | None | reward-04 |
| S30(S) | T56A | D109I | 0.6016 | r5_109I_56A | YES | 45.0 | HIST |
| S30(S) | T56A | D109M | 0.5835 | h8_31A_109M_56A | no | None | HIST |
| S30(S) | T56A | D109N | 0.6034 | y03_m10_31A | YES | 50.0 | reward-10 |
| S30(S) | T56A | D109P | 0.592 | m09_h3_109P | no | None | reward-04 |
| S30(S) | T56A | D109S | 0.5462 | w19_109S_76L_56A | no | None | reward-11 |
| S30(S) | T56A | D109T | 0.6134 | m11_h3_109T | YES | 45.0 | reward-04 |
| S30(S) | T56A | D109V | 0.6064 | ctrl_rb14_d14 | YES | 47.62 | HIST |
| S30(S) | T56A | D109W | 0.5211 | r6_109W_31A_56A | no/14 | 55.0 | HIST |
| S30(S) | T56D | D109A | 0.5756 | bz4p5456_design-p5456_0 | no | None | HIST |
| S30(S) | T56D | D109I | 0.0 | g1_design-g1-cdr2_21 | no | 61.9 | HIST |
| S30(S) | T56G | D109S(mosaic) | 0.0 | iggm_invdes_leversP_7 | no | None | HIST |
| S30(S) | T56G | D109A | 0.0 | b1des_design-b1_02 | no | None | HIST |
| S30(S) | T56G | D109I | 0.0121 | g1_design-g1-cdr2_16 | no | 52.94 | HIST |
| S30(S) | T56G | D109S | 0.3168 | m23_design-mosaic-cdr2cdr3_28 | no | 47.37 | HIST |
| S30(S) | T56I | D109A | 0.0 | g4c_design-g4-cdr2-mG102A_S109A_14 | no | 46.67 | HIST |
| S30(S) | T56I | D109I | 0.639 | x_i_56I | YES | 55.0 | HIST |
| S30(S) | T56I | D109S | 0.1573 | m2310c2_design-m2310-cdr2_012 | no | 58.82 | HIST |
| S30(S) | T56L | D109I | 0.0 | x_i_56L | no | 58.82 | HIST |
| S30(S) | T56L | D109S | 0.0 | g2o_design-ga04-cdr2only_054 | no | 64.71 | HIST |
| S30(S) | T56M | D109I | 0.0 | r5_109I_56M | no | 55.0 | HIST |
| S30(S) | T56N | D109A | 0.3491 | cmb_ISGLGNAT | no | 62.5 | HIST |
| S30(S) | T56N | D109F | 0.5289 | igl_109F | no/14 | 50.0 | HIST |
| S30(S) | T56N | D109I | 0.0 | mpnn_cdr2_f2i_mpnn-003 | no | None | HIST |
| S30(S) | T56N | D109S | 0.549 | m2o_design-mosaic-cdr2only_032 | no/14 | 45.0 | HIST |
| S30(S) | T56N | D109W | 0.0121 | igl_109W_31A | no | 57.89 | HIST |
| S30(S) | T56N | D109Y | 0.5094 | igl_109Y | no/14 | 52.63 | HIST |
| S30(S) | T56S | D109A | 0.6133 | bz2_design-cdr2sub-rb15_1 | YES | 55.56 | HIST |
| S30(S) | T56S | D109G | 0.6548 | z07_q02_76L_102A | no/14 | 42.86 | reward-11 |
| S30(S) | T56S | D109I | 0.5612 | x_i_56S | no | 42.86 | HIST |
| S30(S) | T56S | D109L | n/a | q08_56S_109L | no | None | reward-07 |
| S30(S) | T56S | D109M | 0.5815 | q01_56S_109M | no | None | reward-07 |
| S30(S) | T56S | D109N | 0.579 | q06_56S_109N | no | None | reward-07 |
| S30(S) | T56S | D109P | 0.5843 | q05_56S_109P | no | None | reward-07 |
| S30(S) | T56S | D109S | 0.4322 | m23_design-mosaic-cdr2cdr3_01 | no | 45.0 | HIST |
| S30(S) | T56S | D109T | 0.0101 | q07_56S_109T | no | None | reward-07 |
| S30(S) | T56S | D109V | 0.5908 | q04_56S_109V | no | None | reward-07 |
| S30(S) | T56S | D109W | 0.0 | q03_56S_109W | no | None | reward-07 |
| S30(S) | T56V | D109A | 0.0 | g4c_design-g4-cdr2-mG102A_S109A_01 | no | None | HIST |
| S30(S) | T56V | D109F | 0.0 | g10_109F_56V | no | None | reward-02 |
| S30(S) | T56V | D109G | 0.5906 | d12_b2_56V | no | None | HIST |
| S30(S) | T56V | D109I | 0.6073 | r5_109I_56V | YES | 47.37 | HIST |
| S30(S) | T56V | D109M | 0.6239 | r07_n18_A23S | YES | 52.38 | reward-08 |
| S30(S) | T56V | D109S | 0.0147 | m2o_design-mosaic-cdr2only_031 | no | 50.0 | HIST |
| S30(S) | T56V | D109V | 0.5454 | i11_31A_76L_109V_56V | no | None | HIST |
| S30(S) | T56V | D109W | 0.0 | n17_d12_109W | no | None | reward-05 |
| S30(S) | T56W | D109S | 0.0107 | mv21_T56W | no | 53.33 | HIST |
| S30A | T56(T) | D109A | 0.5735 | r_29A_30A | no/14 | 55.56 | HIST |
| S30A | T56(T) | D109G | 0.0 | d11_b2_30A | no | None | HIST |
| S30A | T56(T) | D109I | 0.5959 | r5_109I_30A_76L | no/14 | 50.0 | HIST |
| S30A | T56(T) | D109M | 0.0 | p02_109M_30A | no | None | reward-06 |
| S30A | T56(T) | D109V | 0.0 | r7_109V_31A_30A | no | 50.0 | HIST |
| S30A | T56(T) | D109W | 0.6332 | r6_109W_31A_30A | YES | 52.38 | HIST |
| S30A | T56A | D109A | 0.6399 | x06_retry_109A_30A_56A | YES | 50.0 | reward-11 |
| S30A | T56A | D109E | 0.0 | e01_109E_30A_56A | no | None | reward-12 |
| S30A | T56A | D109F | 0.587 | p13_109F_30A_56A | no | None | reward-06 |
| S30A | T56A | D109G | n/a | m23_k5_109G | no | None | reward-04 |
| S30A | T56A | D109H | 0.56 | e04_109H_30A_56A | no | None | reward-12 |
| S30A | T56A | D109I | 0.6761 | x_i_56A_30A | YES | 55.0 | HIST |
| S30A | T56A | D109K | 0.5976 | e02_109K_30A_56A | no | None | reward-12 |
| S30A | T56A | D109L | 0.5779 | p12_109L_30A_56A | no | None | reward-06 |
| S30A | T56A | D109M | 0.6564 | v06_g1166S | YES | 57.89 | reward-12 |
| S30A | T56A | D109N | 0.6063 | x01_retry_30A_56A_109N | YES | 50.0 | reward-10 |
| S30A | T56A | D109P | n/a | m24_k5_109P | no | None | reward-04 |
| S30A | T56A | D109Q | 0.6068 | w04_109Q_30A_56A | YES | 50.0 | reward-11 |
| S30A | T56A | D109S | 0.6063 | p10_109S_30A_56A_102A | YES | 50.0 | reward-06 |
| S30A | T56A | D109T | 0.6222 | p04_109T_30A_56A | YES | 47.62 | reward-06 |
| S30A | T56A | D109V | 0.5905 | k5_109V_30A_56A | no | None | HIST |
| S30A | T56A | D109W | 0.5322 | r7_109W_31A_30A_56A | no/14 | 57.14 | HIST |
| S30A | T56A | D109Y | 0.4792 | w25_109Y_30A_56A | no | None | reward-11 |
| S30A | T56I | D109I | 0.1749 | d4_F2I_30A_56I | no | None | HIST |
| S30A | T56N | D109S(mosaic) | 0.4729 | b04_bz2k3_57A | no | None | reward-13 |
| S30A | T56S | D109G | 0.5987 | q10_30A_56S_109G | no | None | reward-07 |
| S30A | T56S | D109M | 0.0 | p03_109M_30A_56S | no | None | reward-06 |
| S30A | T56S | D109W | 0.0 | q11_30A_56S_109W | no | None | reward-07 |
| S30A | T56V | D109A | 0.0 | r10_g30_109A | no | None | reward-08 |
| S30A | T56V | D109F | 0.0 | g08_109F_30A_56V | no | None | reward-02 |
| S30A | T56V | D109I | 0.6392 | k3_109I_30A_56V | YES | 50.0 | HIST |
| S30A | T56V | D109M | 0.0 | g05_109M_30A_56V | no | None | reward-02 |
| S30A | T56V | D109N | 0.0 | s11_g30fam_109N | no | None | reward-09 |
| S30A | T56V | D109T | 0.0 | s12_g30fam_109T | no | None | reward-09 |
| S30A | T56V | D109V | 0.6343 | g30_109V_30A_76L_56V | YES | 55.56 | reward-03 |
| S30A | T56V | D109W | 0.0 | x_w_56V | no | 50.0 | HIST |
| S30I | T56(T) | D109I | 0.0 | r5_109I_30I | no | 62.5 | HIST |
| S30K | T56A | D109A | 0.5522 | s30_rb15_mpnn-001 | no | None | HIST |
| S30K | T56A | D109V | 0.0 | s30_rb14_mpnn-005 | no | None | HIST |
| S30K | T56D | D109S(mosaic) | 0.0 | mpnn_levers_f2i_b_mpnn-008 | no | None | HIST |
| S30K | T56D | D109S | 0.0 | mpnn_levers_f2i_b_mpnn-005 | no | None | HIST |
| S30L | T56(T) | D109I | 0.6222 | r5_109I_30L | no/14 | 42.11 | HIST |
| S30L | T56(T) | D109V | 0.0 | r7_109V_31A_30L | no | 47.83 | HIST |
| S30L | T56V | D109I | 0.0 | h11_109I_30L_56V | no | None | HIST |
| S30M | T56(T) | D109A | 0.0204 | b3_F1_109A_30M | no | 55.0 | HIST |
| S30M | T56(T) | D109G | 0.0 | b5_31A_109G_76L_30M | no | 45.83 | HIST |
| S30M | T56(T) | D109I | 0.6051 | r8_109I_31A_30M | YES | 47.62 | HIST |
| S30M | T56(T) | D109W | 0.0 | nov_30M_31A_101L_109W | no | 60.0 | HIST |
| S30M | T56A | D109A | 0.0 | dir_S30M | no | None | HIST |
| S30M | T56A | D109I | 0.6149 | k9_109I_30M_56A_76L | YES | 54.55 | HIST |
| S30M | T56A | D109M | 0.5551 | g31_109M_30M_56A_76L | no | None | reward-03 |
| S30M | T56A | D109V | 0.5648 | k4_109V_30M_56A | no | None | HIST |
| S30M | T56A | D109W | 0.0 | g32_109W_30M_56A_76L | no | None | reward-03 |
| S30M | T56V | D109A | 0.0 | p14_109A_30M_56V | no | None | reward-06 |
| S30M | T56V | D109F | 0.0 | g04_109F_30M_56V | no | None | reward-02 |
| S30M | T56V | D109G | 0.0 | p16_109G_30M_56V | no | None | reward-06 |
| S30M | T56V | D109I | 0.6407 | h12_109I_30M_56V | YES | 50.0 | HIST |
| S30M | T56V | D109L | 0.0 | p15_109L_30M_56V | no | None | reward-06 |
| S30M | T56V | D109M | 0.5778 | g01_109M_30M_56V | no | None | reward-02 |
| S30M | T56V | D109N | 0.0 | g14_109N_30M_56V | no | None | reward-02 |
| S30M | T56V | D109T | 0.0 | g13_109T_30M_56V | no | None | reward-02 |
| S30M | T56V | D109V | 0.5308 | r12_g30_30M | no | None | reward-08 |
| S30M | T56V | D109W | 0.5746 | g03_109W_30M_56V | no | None | reward-02 |
| S30M | T56V | D109Y | 0.0 | p17_109Y_30M_56V | no | None | reward-06 |
| S30P | T56(T) | D109A | 0.2608 | cdr1_27L_28T_30P_32I | no | 64.71 | HIST |
| S30P | T56A | D109V | 0.0124 | s30_rb14_mpnn-001 | no | None | HIST |
| S30R | T56A | D109A | 0.0 | s2_3059_rb15_mpnn-005 | no | None | HIST |
| S30T | T56(T) | D109I | 0.0 | b3_31A_109I_30T | no | 50.0 | HIST |
| S30V | T56(T) | D109I | 0.0 | r5_109I_30V_52V | no | 50.0 | HIST |

Reading the matrix (data only): `S30A+T56A` tolerates `D109M/T/V/...` (g11 `109M` 0.6340, p04 `109T` 0.6222); `S30A+T56V` only tolerates `D109V` (g30 0.6343) — `109I/W/N/T/A/M` there are 0.0-0.59; `N31A+T56V+K76L` tolerates `109M` (n18 0.6204) and history `109V/109A` (`i11`/`h6`); `T56S` collapses for `109T/W` (0.01/0.0) and never reaches the ipsae gate for `109M/V/P/N`.

## 5. `hyd` mechanism evidence: framework hydrophobization vs CDR levers

*This is the task-03 §2 / task-04 §3 boundary evidence, reported as raw data.*

### 5a. Framework-position hydrophobization (`h3q_*`, 14/14 rejected)

| id | mutations | ipsae | verdict |
|---|---|---|---|
| `h3q_74W` | D109V N74W T56A | 0.57399 | ipsae fail |
| `h3q_76F` | D109V K76F T56A | 0.562345 | ipsae fail |
| `h3q_74M` | D109V N74M T56A | 0.549533 | ipsae fail |
| `h3q_74V` | D109V N74V T56A | 0.53497 | ipsae fail |
| `h3q_47F` | D109V R47F T56A | 0.531376 | ipsae fail |
| `h3q_74L` | D109V N74L T56A | 0.500072 | ipsae fail |
| `h3q_74F` | D109V N74F T56A | 0.481424 | ipsae fail |
| `h3q_108L` | D109V R108L T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_108V` | D109V R108V T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_47L` | D109V R47L T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_47V` | D109V R47V T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_74I` | D109V N74I T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_76I` | D109V K76I T56A | 0.0 | collapse (pdockq2=0.01) |
| `h3q_76V` | D109V K76V T56A | 0.0 | collapse (pdockq2=0.01) |

- Backbone of this family: `h3_109V_56A`; all 14 attempts put a hydrophobic side chain at a **framework** position (47/74/76/108) that is *not* part of the mosaic CDR3 levers.
- Result: ipsae drops from 0.602 (parent) to 0.48-0.574 for the 7 that were still measurable, and to 0.0 (pdockq2 ~0.01, i.e. no predicted complex) for the other 7. None reached the ipsae gate, so `hyd` was never even evaluated (`short_circuited = stage_i`).
- Interpretation (as required by task-05 §1): framework hydrophobization is **not viable** in this family; the `hyd` lever that works is the CDR/CDR3 set (`109`, plus `30/56/76/31/102` background partners).

### 5b. CDR-based `hyd` levers

| id | mutations | ipsae | hyd(iface) | pass |
|---|---|---|---|---|
| `v06_g1166S` | D109M G66S S30A T56A | 0.65645 | 57.89 | 15 |
| `v03_g1142S` | D109M G42S S30A T56A | 0.633947 | 57.89 | 15 |
| `r08_n18_G66S` | D109M G66S K76L N31A T56V | 0.612636 | 57.89 | 15 |
| `g30_109V_30A_76L_56V` | D109V K76L S30A T56V | 0.634263 | 55.56 | 15 |
| `g11_109M_30A_56A` | D109M S30A T56A | 0.634006 | 55.0 | 15 |
| `n18_d12_109M` | D109M K76L N31A T56V | 0.62041 | 55.0 | 14 |
| `r07_n18_A23S` | A23S D109M K76L N31A T56V | 0.623887 | 52.38 | 15 |
| `x05_retry_109I_30A_56A` | D109I S30A T56A | 0.665098 | 50.0 | 15 |
| `x06_retry_109A_30A_56A` | D109A S30A T56A | 0.639868 | 50.0 | 15 |
| `w04_109Q_30A_56A` | D109Q S30A T56A | 0.606773 | 50.0 | 15 |
| `x01_retry_30A_56A_109N` | D109N S30A T56A | 0.606336 | 50.0 | 15 |
| `p10_109S_30A_56A_102A` | G102A S30A T56A | 0.606261 | 50.0 | 15 |
| `y03_m10_31A` | D109N N31A T56A | 0.603436 | 50.0 | 15 |
| `p04_109T_30A_56A` | D109T S30A T56A | 0.622225 | 47.62 | 15 |
| `m11_h3_109T` | D109T T56A | 0.613412 | 45.0 | 15 |
| `z07_q02_76L_102A` | D109G G102A K76L T56S | 0.654813 | 42.86 | 14 |
| `m10_h3_109N` | D109N T56A | 0.603916 | 42.86 | 14 |
| `q02_56S_109G` | D109G T56S | 0.6104 | 40.0 | 14 |

### 5c. `surface_hydrophobicity` rescue: one apolar surface residue -> polar

Parent `n18_d12_109M` (`N31A T56V K76L D109M`, 14/15: surf 0.41 vs <= 0.40). Surface set was reproduced with `LayerSelector(pick_surface=True)` on reward's own `geometry/relaxed.pdb` (`scripts/surface_rescue.py`: 63 surface residues, 26 apolar -> 0.4127, matching reward's 0.41). Candidates kept the 6 A interface and the CDR positions (26-33/51-58/97-115) untouched and changed exactly one non-interface, non-CDR apolar surface residue to a polar residue:

| id | single change | ipsae | hyd(iface) | surf | verdict |
|---|---|---|---|---|---|
| `r07_n18_A23S` | A23S | 0.623887 | 52.38 | 0.39 | **15/15** |
| `r08_n18_G66S` | G66S | 0.612636 | 57.89 | 0.39 | **15/15** |
| `r05_n18_M93Q` | M93Q | 0.0 | None | None | ipsae collapse (0.0) |
| `r06_n18_M93T` | M93T | 0.0 | None | None | ipsae collapse (0.0) |
| `s01_n18_A14S` | A14S | 0.0 | None | None | ipsae collapse (0.0) |
| `s02_n18_G119S` | G119S | 0.0 | None | None | ipsae collapse (0.0) |
| `s03_n18_F80H` | F80H | 0.0 | None | None | ipsae collapse (0.0) |
| `s04_n18_Y95N` | Y95N | 0.0 | None | None | ipsae collapse (0.0) |

Result: 2 of 8 single-point polar surface substitutions passed all 15 rules (`A23S`, `G66S`); a third (`G42S` on the `S30A+T56A+D109M` background, `v03_g1142S`) also passed in §5d, flipping `surface_hydrophobicity` 0.41 -> 0.39 while ipsae stayed >= 0.61. The other 6 (A14S, G119S, F80H, Y95N, M93Q, M93T) collapsed the predicted complex (ipsae 0.0). So this rescue is *possible but position-dependent*, not uniformly safe.

### 5d. Surface polar substitution on other proven parents (reward-12)

The `A23S`/`G66S` lever of §5c is **background-dependent**: on `S30A+T56A+D109M` (= `g11`) both `G66S` and `G42S` pass (and raise hyd to 57.89), `A23S` lands at 0.5981 (just below the gate); on `T56A+D109T` (= `m11`), `S30A+T56A+D109T` (= `p04`) and `S30A+T56A+G102A+D109S` (= `p10`) every surface probe at 23/66/42 collapsed ipsae to 0.0-0.01.

| candidate | parent | change | ipsae | hyd | verdict |
|---|---|---|---|---|---|
| `v01_g1123S` | `g11_109M_30A_56A` | A23S | 0.59812 | None | ipsae fail (0.5981) |
| `v06_g1166S` | `g11_109M_30A_56A` | G66S | 0.65645 | 57.89 | **15/15 PASS** |
| `v03_g1142S` | `g11_109M_30A_56A` | G42S | 0.633947 | 57.89 | **15/15 PASS** |
| `v17_m1123S` | `m11_h3_109T` | A23S | 0.0101 | None | ipsae fail (0.0101) |
| `v21_m1166S` | `m11_h3_109T` | G66S | 0.0 | None | ipsae fail (0.0000) |
| `v09_p0423S` | `p04_109T_30A_56A` | A23S | 0.0 | None | ipsae fail (0.0000) |
| `v14_p0466S` | `p04_109T_30A_56A` | G66S | 0.0 | None | ipsae fail (0.0000) |
| `v24_p1023S` | `p10_109S_30A_56A_102A` | A23S | 0.0 | None | ipsae fail (0.0000) |
| `v38_g3066S` | `g30_109V_30A_76L_56V` | G66S | 0.0 | None | ipsae fail (0.0000) |
| `v10_p0431A` | `p04_109T_30A_56A` | N31A | 0.576788 | None | ipsae fail (0.5768) |
| `v19_m1155A` | `m11_h3_109T` | G55A | 0.536481 | None | ipsae fail (0.5365) |
| `v30_p1076L` | `p10_109S_30A_56A_102A` | K76L | 0.0 | None | ipsae fail (0.0000) |
| `e06_30A_31A_56A_109N` | `g11 (via y03)` | S30A on the N31A+T56A+D109N parent | 0.567146 | None | ipsae fail (0.5671) |

### 5e. `D109` pivot sweep in the two productive cells

| cell | 109 residue | best ipsae | verdict |
|---|---|---|---|
| N31A+T56V+K76L | F | 0 | fail |
| N31A+T56V+K76L | I | 0 | fail |
| N31A+T56V+K76L | M | 0.6204 | 14/15 |
| N31A+T56V+K76L | N | 0.5643 | fail |
| N31A+T56V+K76L | P | 0 | fail |
| N31A+T56V+K76L | W | 0 | fail |
| S30A+T56A | A | 0.6399 | **PASS** |
| S30A+T56A | E | 0 | fail |
| S30A+T56A | F | 0.587 | fail |
| S30A+T56A | G | 0 | fail |
| S30A+T56A | H | 0.56 | fail |
| S30A+T56A | I | 0.6651 | **PASS** |
| S30A+T56A | K | 0.5976 | fail |
| S30A+T56A | L | 0.5779 | fail |
| S30A+T56A | M | 0.634 | **PASS** |
| S30A+T56A | N | 0.6063 | **PASS** |
| S30A+T56A | P | 0.592 | fail |
| S30A+T56A | Q | 0.6068 | **PASS** |
| S30A+T56A | T | 0.6222 | **PASS** |
| S30A+T56A | W | 0.5696 | fail |
| S30A+T56A | Y | 0.4792 | fail |

## 6. Run log / honesty notes

| reward dir | candidates submitted | scored | notes |
|---|---|---|---|
| `reward-01` | 14 | 14 | complete |
| `reward-02` | 15 | 15 | complete |
| `reward-03` | 16 | 16 | complete |
| `reward-04` | 23 | 11 | AF3/numbering failures: `m02_k8_109I`, `m03_k8_109M`, `m04_k8_109W`, `m05_k8_109P`, `m06_k8_109N`, `m07_h3_109G`, `m17_h8_109G`, `m18_h8_109P`, `m23_k5_109G`, `m24_k5_109P`, `m25_k5_109N`, `m26_h10_109T` |
| `reward-05` | 14 | 8 | AF3/numbering failures: `n02_h3_109W_59F`, `n03_h3_109I_59F`, `n05_h3_109W_102A`, `n06_h3_109I_30A`, `n07_h3_109A_30A`, `n08_b2g_109P` |
| `reward-06` | 17 | 17 | complete |
| `reward-07` | 11 | 10 | AF3/numbering failures: `q08_56S_109L` |
| `reward-08` | 13 | 12 | AF3/numbering failures: `r01_m10_102A` |
| `reward-09` | 9 | 9 | complete |
| `reward-10` | 16 | 15 | AF3/numbering failures: `x02_retry_76L_56A_109N` |
| `reward-11` | 19 | 19 | complete |
| `reward-12` | 16 | 16 | complete |
| `reward-13` | 10 | 10 | complete |

- **Last batch.** `reward-13` (10 candidates: 3 `bz2k3_design-k3p56109_0` path-B probes + 7 second-round `q02` probes) was launched 14:43 UTC, obtained a lease at ~14:57 UTC after ~14 min of `waiting_gpu` (all eight `gpu-GPU-node001-*` leases in this lock namespace were held by other workers - the lease is always taken through the normal lock, never bypassed) and finished with 10/10 scored. No batch was started after 14:43 UTC, i.e. nothing new was launched after the 15:25 UTC cut-off.
- **AF3 capacity failures are reported as `incomplete`, never as fails.** `reward-04` lost 12/23 candidates and `reward-05` 6/14 to `RuntimeError: AF3 failed`; `q08_56S_109L` failed with `ValueError: Sequence numbering failed`. Re-running `reward` on the same output does **not** retry them (`resume_state` skips any recorded id), so the highest-value ones were resubmitted under new ids in `reward-10`/`reward-11` (`x01`-`x07`).
- **Resubmissions of AF3-failed designs.** The `x*` ids in `reward-10`/`reward-11` are byte-identical re-runs of designs whose first submission died inside AF3: `x01_retry_30A_56A_109N` = `m25_k5_109N`, `x02_retry_76L_56A_109N` = `m06_k8_109N`, `x03_retry_76L_56A_109M` = `m03_k8_109M` (all reward-04); `x04_retry_102A_56A_109N` = `r01_m10_102A` (reward-08); `x05_retry_109I_30A_56A` = `n06_h3_109I_30A`, `x06_retry_109A_30A_56A` = `n07_h3_109A_30A`, `x07_retry_109W_56A_102A` = `n05_h3_109W_102A` (all reward-05). Their sequences were already counted as new on first submission; here only the missing metrics were produced. `x02` failed again with `ValueError: Sequence numbering failed`.
- Dedup: every candidate sequence was checked against both 624-key ledgers **before** submission (`scripts/plan_grid*.py` drop `in_ledger` rows) and again after scoring (`origin=NEW` for 178/178 unique sequences).
- **Mechanism (source-level, confirmed by the main session reading `src/biology/geometry.py`/`measure.py`).** Of the 15 rules, only `sc_rmsd` uses the **design** coordinates; the other 14 are pure functions of the candidate **sequence** plus the fresh AF3 prediction and its PyRosetta relax (`geometry/relaxed.pdb`). Consequence used deliberately in this route: hyd/ipsae can only be moved by changing the sequence, not by re-modelling. Every candidate here went through `tools.py design` (PyRosetta mutate + 6 A repack) for its design coordinates; an AF3 `prediction.pdb` was never used as design input, and nothing was back-filled from predictions.
- No `tools.py sample` (ProteinMPNN) was used anywhere in this route.

## 7. Open items / recommendations for the next round

- `m10_h3_109N` (hyd 42.86) was resolved by `N31A` (`y03_m10_31A`, 15/15). `q02_56S_109G` (hyd 40.0) resisted all 10 dedicated path-A/path-B attempts (see §8) and is reported as unresolved.
- `T56A` and `T56V` are separate compatibility subspaces: `109M` passes only in the `S30A+T56A` cell, `109V` only in `S30A+T56V`; mixing them (e.g. `30M+56V+109V` = 0.0137, `30A/M+56V+109{F,T,N}` = 0.0) collapses the predicted complex. Do not cross the two sub-spaces without a fresh repack.
- Framework hydrophobization is a dead end for `hyd` in this family (§5a); spend the budget on CDR levers and on `surface_hydrophobicity` polar substitutions instead.

## 8. Dedicated `interface_hydrophobicity` rescue campaigns (`m10`, `q02`, `bz2k3`; task-05/task-06)

Target rule: `interface_hydrophobicity >= 45`, where the value is `100 * (# interface residues in ACFILMPVWY) / (# interface residues)`, with the interface set taken from reward's own `geometry/relaxed.pdb` (`scripts/iface.py <relaxed.pdb> 4.0` reproduces reward exactly: `m10` 9/21 = 42.86, `q02` 8/20 = 40.00, `bz2k3` 8/20 = 40.00).

**Path A (change the background of the hyd-limited parent, keeping the interface polarity untouched):**

| parent | candidate | change(s) | ipsae | hyd | verdict |
|---|---|---|---|---|---|
| `m10_h3_109N` | `y03_m10_31A` | D109N N31A T56A | 0.603436 | 50.0 | **15/15 PASS** |
| `m10_h3_109N` | `e06_30A_31A_56A_109N` | D109N N31A S30A T56A | 0.567146 | None | ipsae fail (0.5671) |
| `m10_h3_109N` | `y05_m10_76L_109T` | D109T K76L T56A | 0.554534 | None | ipsae fail (0.5545) |
| `m10_h3_109N` | `y07_m10_55A` | D109N G55A T56A | 0.550088 | None | ipsae fail (0.5501) |
| `m10_h3_109N` | `y08_m10_57A` | D109N G57A T56A | 0.509055 | None | ipsae fail (0.5091) |
| `m10_h3_109N` | `r02_m10_29L` | D109N N29L T56A | 0.463063 | None | ipsae fail (0.4631) |
| `m10_h3_109N` | `r01_m10_102A` | D109N G102A T56A | None | None | AF3 failure (unscored, not a fail) |
| `m10_h3_109N` | `r03_m10_52V` | D109N S52V T56A | 0.0 | None | ipsae fail (0.0000) |
| `m10_h3_109N` | `r04_m10_53A` | D109N G53A T56A | 0.0 | None | ipsae fail (0.0000) |
| `m10_h3_109N` | `y09_m10_31A_102A` | D109N G102A N31A T56A | 0.0 | None | ipsae fail (0.0000) |
| `q02_56S_109G` | `z07_q02_76L_102A` | D109G G102A K76L T56S | 0.654813 | 42.86 | 14/15 |
| `q02_56S_109G` | `z06_q02_76L_31A` | D109G K76L N31A T56S | 0.596227 | None | ipsae fail (0.5962) |
| `q02_56S_109G` | `z01_q02_76L` | D109G K76L T56S | 0.558883 | None | ipsae fail (0.5589) |
| `q02_56S_109G` | `z03_q02_102A` | D109G G102A T56S | 0.55748 | None | ipsae fail (0.5575) |
| `q02_56S_109G` | `z04_q02_55A` | D109G G55A T56S | 0.542258 | None | ipsae fail (0.5423) |
| `q02_56S_109G` | `z08_q02_76L_55A` | D109G G55A K76L T56S | 0.519209 | None | ipsae fail (0.5192) |
| `q02_56S_109G` | `z05_q02_57A` | D109G G57A T56S | 0.483976 | None | ipsae fail (0.4840) |
| `q02_56S_109G` | `z02_q02_31A` | D109G N31A T56S | 0.0 | None | ipsae fail (0.0000) |
| `q02_56S_109G` | `z09_q02_31A_102A` | D109G G102A N31A T56S | 0.0 | None | ipsae fail (0.0000) |
| `q02_56S_109G` | `z10_q02_31A_55A` | D109G G55A N31A T56S | 0.0 | None | ipsae fail (0.0000) |
| `bz2k3_k3p56109_0` | `b04_bz2k3_57A` | G57A S30A T56N | 0.472864 | None | ipsae fail (0.4729) |
| `bz2k3_k3p56109_0` | `b02_bz2k3_55A` | G55A S30A T56N | 0.0 | None | ipsae fail (0.0000) |
| `bz2k3_k3p56109_0` | `b03_bz2k3_52A` | S30A S52A T56N | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A` | `c03_q02_76L_102A_31A` | D109G G102A K76L N31A T56S | 0.524418 | None | ipsae fail (0.5244) |
| `z07_q02_76L_102A` | `c05_q02_76L_102A_29A` | D109G G102A K76L N29A T56S | 0.507592 | None | ipsae fail (0.5076) |
| `z07_q02_76L_102A` | `c02_q02_76L_102A_57A` | D109G G102A G57A K76L T56S | 0.398766 | None | ipsae fail (0.3988) |
| `z07_q02_76L_102A` | `c01_q02_76L_102A_55A` | D109G G102A G55A K76L T56S | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A` | `c04_q02_76L_102A_52A` | D109G G102A K76L S52A T56S | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A` | `c06_q02_76L_102A_53A` | D109G G102A G53A K76L T56S | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A` | `c07_q02_76L_102A_30A` | D109G G102A K76L S30A T56S | 0.0 | None | ipsae fail (0.0000) |

**Path B (controlled: polar interface residue -> small hydrophobic A/V/L, single point):**

| parent | candidate | single change | ipsae | hyd | verdict |
|---|---|---|---|---|---|
| `m10_h3_109N` | `y07_m10_55A` | G55A | 0.550088 | None | ipsae fail (0.5501) |
| `m10_h3_109N` | `y08_m10_57A` | G57A | 0.509055 | None | ipsae fail (0.5091) |
| `m10_h3_109N` | `y03_m10_31A` | N31A (path A partner) | 0.603436 | 50.0 | **15/15 PASS** |
| `q02_56S_109G` | `z01_q02_76L` | K76L (framework) | 0.558883 | None | ipsae fail (0.5589) |
| `q02_56S_109G` | `z02_q02_31A` | N31A | 0.0 | None | ipsae fail (0.0000) |
| `q02_56S_109G` | `z03_q02_102A` | G102A | 0.55748 | None | ipsae fail (0.5575) |
| `q02_56S_109G` | `z04_q02_55A` | G55A | 0.542258 | None | ipsae fail (0.5423) |
| `q02_56S_109G` | `z05_q02_57A` | G57A | 0.483976 | None | ipsae fail (0.4840) |
| `bz2k3_k3p56109_0` | `b02_bz2k3_55A` | G55A | 0.0 | None | ipsae fail (0.0000) |
| `bz2k3_k3p56109_0` | `b03_bz2k3_52A` | S52A | 0.0 | None | ipsae fail (0.0000) |
| `bz2k3_k3p56109_0` | `b04_bz2k3_57A` | G57A | 0.472864 | None | ipsae fail (0.4729) |
| `z07_q02_76L_102A (round 2)` | `c01_q02_76L_102A_55A` | G55A | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A (round 2)` | `c02_q02_76L_102A_57A` | G57A | 0.398766 | None | ipsae fail (0.3988) |
| `z07_q02_76L_102A (round 2)` | `c03_q02_76L_102A_31A` | N31A | 0.524418 | None | ipsae fail (0.5244) |
| `z07_q02_76L_102A (round 2)` | `c04_q02_76L_102A_52A` | S52A | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A (round 2)` | `c05_q02_76L_102A_29A` | N29A | 0.507592 | None | ipsae fail (0.5076) |
| `z07_q02_76L_102A (round 2)` | `c06_q02_76L_102A_53A` | G53A | 0.0 | None | ipsae fail (0.0000) |
| `z07_q02_76L_102A (round 2)` | `c07_q02_76L_102A_30A` | S30A | 0.0 | None | ipsae fail (0.0000) |

**Path A vs path B, and the `h3q_*` control (task-05 §1 / task-06):**

- Path A on `m10_h3_109N` succeeded: `N31A` (a CDR1 partner, *not* an interface-hydrophobization) lifts `hyd` 42.86 -> 50.0 while ipsae holds 0.6039 -> 0.6034 (`y03_m10_31A`, 15/15). `m10` is therefore **resolved**, and `m10_h3_109N` remains only as the 14/15 parent record.
- Path A on `q02_56S_109G` (10 attempts) failed in every combination: `S30A+56S+109M` = `q09` (0.0), `K76L` 0.5589, `N31A` 0.0, `G102A` 0.5575, `G55A` 0.5423, `G57A` 0.4840, `K76L+N31A` 0.5962, `K76L+G102A`/`K76L+G55A`/`N31A+G102A`/`N31A+G55A` and `S30A+56S+109M` (history `q09` 0.0) all stay below the 0.6 ipsae gate. On the `T56S` background every added interface apolar residue costs 0.014-0.13 ipsae, which is more than `q02`'s 0.0104 margin.
- Round 2 on `z07_q02_76L_102A` (ipsae 0.6548, hyd 42.86, i.e. 0.0548 of ipsae head-room): the 7 single additions all spend more than that - `G55A` 0.0, `G57A` 0.3988, `N31A` 0.5244, `S52A` 0.0, `N29A` 0.5076, `G53A` 0.0, `S30A` 0.0. All stay below the gate, so `q02` is left as a 14/15.
- Path B on `m10`: `G55A` 0.5501, `G57A` 0.5091 (both below gate); on `q02`: 0.5423/0.4840. I.e. **the same class of operation that failed in `h3q_{74,76,47,108}*` also fails here**, even though the replacement residues are the small `A` (not `W/F/M`): the difference between the `h3q_*` set and these is only the parent's ipsae margin (0.6039 / 0.6104 vs 0.6021) and the substituent volume — and neither was enough. Conclusion (data, not inference): on this scaffold, **`hyd` cannot be bought by editing interface residues**; it must come from the CDR3 `109` pivot and its `30/56/76/31` partners, which is exactly how `g11`/`p04`/`w04`/`y03`/`m11` reach 45-55.
- `bz2k3_design-k3p56109_0` (route A's BoltzGen product, ipsae 0.6012 / hyd 40.0, margin 0.0012) was reused read-only as a parent (`sources/bz2k3_k3p56109_0_design.pdb`). All three path-B probes (`b02` G55A` 0.0, `b03` S52A` 0.0, `b04` G57A` 0.4729) collapse ipsae, consistent with its 0.0012 margin: with that little head-room no interface edit is affordable, and the hyd-only fix would have to come from the same 109-pivot/background route used for `m10`.

## 9. Deliverables, artefacts and reproduction

| artefact | content |
|---|---|
| `result.md` (this file) | full report |
| `task-01-result.json` | machine-readable: counts, every `new_15of15`, `near_pass_13_14`, and all 178 candidate rows with metrics/mutations/evidence dir |
| `all_results.json` / `unique_results.json` | merged per-candidate rows from every `reward-*/metrics.json` (183 scored rows -> 168 unique sequences) |
| `analysis/15of15.md`, `analysis/near-pass.md`, `analysis/compat-matrix.md`, `analysis/mech-tables.json`, `analysis/rescue-n18.json` | the tables in §2-§5 |
| `usage-batch-01..13.json` | exact `reward` inputs (id, sequence, structure_file) |
| `design-g*`, `design-h*` | PyRosetta design coordinates per candidate (`tools.py design`, seed 20260929) |
| `reward-01..13/` | reward outputs: `metrics.json`, `candidates/<id>/{design.pdb,prediction.pdb,geometry/relaxed.pdb,numbering.json}`, `attempt-*/call.json` (GPU index + lease time) |
| `logs/` | design + reward logs (one per batch) |

Reproduce: `/data/fenyiliu/kangti/assets/envs/biology/bin/python /data/fenyiliu/kangti/src/tools.py --workspace <run> --context <run>/workers/routeB-conservative/context-reward.json reward --output workers/routeB-conservative/reward-NN --candidates workers/routeB-conservative/usage-batch-NN.json`, then `scripts/analyze.py` -> `scripts/report.py` -> `scripts/compat_matrix.py` -> `scripts/mech_tables.py` -> `scripts/finalize2.py` -> `scripts/build_result_md.py`.

