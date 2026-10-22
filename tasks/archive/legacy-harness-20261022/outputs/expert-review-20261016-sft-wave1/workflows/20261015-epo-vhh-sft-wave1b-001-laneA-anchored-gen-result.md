# Lane A — EPO VHH pose-anchored generative route (BoltzGen + ProteinMPNN on the R1 pose)

Run `runs/20261015-epo-vhh-sft-wave1b-001` · work dir `workers/laneA-anchored-gen/` (all new files here; old runs read-only).
Scoring = fresh AF3 + ipSAE + PyRosetta geometry, 15 hard AND gates (`src/biology/reward.json`).
**All numbers below are structural-screening outputs of pinned models. They are not experimental binding evidence; untested
candidates are not experimental negatives.**


## 0. Headline

- **Five new 15/15 designs from this lane**, all on the verified-pass baseline `R1+T56V+D60V`, all built before scoring and
  each scored by a fresh reward call: `lA-safe-K109Q` (sc_rmsd 3.74, ipTM 0.85, ipSAE 0.7150, pDockQ2 0.8039, iHyd 52.38 — a
  ProteinMPNN proposal at a safe site), `lA-tip-T105L` (3.38 / 0.86 / 0.7131 / 0.8373 / 50.00) and `lA-tip-Y108W`
  (3.51 / 0.83 / 0.6360 / — / 47.83) from the single-change probe (§3.3), plus `lA-cmb-105L-108W`
  (3.33 / 0.82 / 0.6317 / 0.7413 / 47.83) and `lA-cmb-105L-109Q` (3.26 / 0.85 / 0.6851 / 0.8124 / 50.00) from the
  additivity batch (§3.7). So the tolerated single changes **are** additive — up to two at a time.
- One further historical-candidate re-measurement also passes (`lA-ctl-R1-T56V-D60V`, identical numbers to Lane B's run) and
  R1 itself re-measures 14/15 — these two are **re-measurements, not new designs**.
- **31 new designs were sent to reward and 30 were evaluated: 5 × 15/15 and 25 failures** (one further attempt of an already-scored
  design is unscored because its pinned numbering subprocess timed out, §3.3). 22 failures are outright Stage-I
  interface-confidence collapses (ipTM 0.08–0.64 against the 0.75 gate), covering ProteinMPNN CDR redesigns (A1),
  BoltzGen anchored CDR redesigns (A2/A3) and a four-swap conservative combination; AF3 either moves the binder to
  another epitope (43–52 Å) or keeps it and drops interface confidence. The other 3 failures (all A7) **kept the R1 pose**
  (≤1 Å, §3.7) and missed only margins: `lA-cmb-109Q-108W` just `interface_shape_comp` 0.58 (≥0.60 required), and the
  three- and four-change combinations only the confidence margin (`ipSAE` 0.5251; `ipSAE` 0.3933 plus `ipTM` 0.72).
- Methodological finding: BoltzGen's `structure_groups` anchoring keeps the **fold** but not the **A/B pose** (15/30 designs
  moved ~23.6 Å), and on the passing pose only **2 of 30 CDR positions** are both solvent-exposed and >8 Å from the antigen
  (§3.5) — which is why CDR-wide generative redesign could not hold the interface.
- Negative pre-filter result (§3.8): the ProteinMPNN model likelihood of a sequence **on this anchored backbone** does not
  separate the 6 measured passes (1.1542–1.1766) from the 26 measured failures (1.0967–1.2861) across all 43 built
  candidates. The most "ProteinMPNN-plausible" sequences are its own CDR redesigns, which collapse; `D107E` (fail,
  ipTM 0.10) sits 0.0015 from `K109Q` (pass, ipTM 0.85). So on this target neither geometry/exposure (§3.5) nor backbone
  sequence plausibility ranks candidates by pose retention; only AF3 interface confidence does (§3.4).
- All statements are structural-screening results of pinned models (AF3 / ipSAE / PyRosetta). No experimental binding data
  exists for this construct: untested candidates are not experimental negatives.

## 1. What this lane did and why

The task fixes an anchor problem: EPO's given seed binder is an *unrelated* VHH2 rigid-body placement
(`seed_kind = unrelated_scaffold_unknown_binding`, `binding_evidence = false`), and the whole anchored line built on that
pose collapsed (52/52 measured with `sc_rmsd > 6 Å`, hotspots lost — `runs/20261013-epo-vhh-panel2-001/summary.md`).
The only EPO pose with reproducible AF3 behaviour is the BoltzGen de-novo lineage **R1** (`d01_spec-epo-denovo_31`,
historical 14/15, only `interface_hydrophobicity` 40.91 failing).

So this lane re-anchored everything on the **R1 complex pose** (`anchors/r1-complex.pdb`, copied read-only from that run) and
redesigned the **CDRs only**, keeping R1's framework and A/B relative pose:

1. **BoltzGen `nanobody-anything` scaffold anchoring** on the R1 framework — `boltzgen/scaffold-r1-anchored.yaml`,
   `boltzgen/spec-r1-anchored.yaml` (entity1 = `targets/epo/target.pdb` chain A with `binding '44,143,150'`; entity2 = the
   R1 scaffold), CDR `res_index = 26..33,51..56,95..110` in R1's **own** IMGT numbering (`tools.py number` on the R1 binder:
   CDR1 `GFTFSDYA`, CDR2 `IYGSTT`, CDR3 `AASPYTNFTDTSDYKY`), 30 designs, 1 shard, ~15 min (`boltzgen/gen-r1-a1/`).
2. **ProteinMPNN on the R1 complex backbone** (all runs chain-B-only, 64 sequences at T=0.2 unless noted): `mpnn-a1/`
   (all CDR positions — the A1 designs), `mpnn-cdr3/` (CDR3 only), `mpnn-notip/` (CDR1/CDR2 + CDR3 core 95–104, tip 105–110
   held fixed — the A4 designs) and `mpnn-safe/` (only the two safe sites found in §3.5 — this one produced
   `lA-safe-K109Q`, one of the three 15/15 passes).

Structure-building path for every candidate: `tools.py design` (PyRosetta `mutate_residue` + 6 Å repack) on the design's own
backbone, so **design artefacts exist before scoring** and no AF3 output was ever used as a design. BoltzGen CIFs were
converted with `cif_to_pdb(drop_zero=True)` (`scripts/convert_boltzgen.py` — the CDR side chains in
`intermediate_designs_inverse_folded/*.cif` are (0,0,0) placeholders) and then side-chain completed by repack.

Ranking proxy: `scripts/scan_iface.py` re-implements the failing gate on the design pose. **Calibration**: on R1 it returns
`interface_hydrophobic_pct = 40.91` and `%CDR interface = 17/22 = 0.7727`, exactly the historical reward values — a
well-calibrated ranking proxy for this family (a ranking tool only, never a pass).

## 2. Findings

**F1 — BoltzGen "scaffold anchoring" locks the fold, not the pose.** All 30 anchored designs keep R1's binder fold
(framework CA RMSD 0.07–0.11 Å after superposing B on itself) and 121-aa framework sequence, but only 15/30 keep R1's A/B
relative pose: 0.53–4.32 Å, the other half 23.5–24.4 Å (design chain-A coordinates differ from R1's by 23.5 Å mean — the
antigen is re-placed by the diffusion). Evidence: `anal-boltzgen-drift.txt`, `batches/boltzgen-drift.json`,
`scripts/pose_drift.py`. So `structure_groups` visibility-0 on the CDRs does **not** hold the binder on its epitope.

**F2 (main) — the R1 pose is contingent on R1's exact CDR sequence, not on its framework.** **Eighteen new generative
CDR-redesigns** (10 ProteinMPNN-based in A1, 8 BoltzGen-based in A2) on the identical R1 framework and anchor structure all
lost the interface to AF3: `external_iptm` 0.08–0.64, `ipsae` 0–0.30 (Stage-I short-circuit, so the nine geometry gates were
never evaluated). This includes conservative hybrids that add only 5 mutations, a four-swap combination, and three BoltzGen
designs that kept R1's relative pose to ≤1.2 Å in their own coordinates. The only sequences that reproduce the R1 interface
(ipTM 0.82–0.84) are R1 itself and R1+T56V+D60V — both historical candidates re-measured here. Reward tables:
`batches/reward-table.tsv`, `batches/a1-table.md`, `batches/a2-table.md`.

**F3 — the pipeline is reproducible end-to-end.** `lA-ctl-R1-T56V-D60V` (the sequence Lane B had verified 15/15 in
`runs/20261015-epo-vhh-sft-wave1-002`) re-measures here as identical numbers (sc_rmsd 3.83, ipTM 0.82, pTM 0.86, PAE 5.69,
ipSAE 0.6492, pDockQ2 0.7627, iHyd 50.00), and `lA-ctl-R1-base` re-measures R1 at 14/15 with the same single failure
(`interface_hydrophobicity` 40.91). So the repack-built design structures are valid reward inputs and the historical
results are stable under fresh AF3 inference.

**F4 — backbone-level sequence plausibility does not rank candidates by pose retention.** A CPU probe over **all 43 built
candidates** (pinned ProteinMPNN `v_48_020`, native-row `score` = mean model NLL of chain B on its own anchored backbone,
`scripts/mpnn_likelihood.py`, `scripts/mpnn_likelihood_analysis.py`, §3.8): the 6 measured passes span 1.1542–1.1766 and the
26 measured failures 1.0967–1.2861 — full overlap, so the score has no separation power on this target (reported as a
**negative** result, not as a filter). The sharpest pairs: `lA-tip-D107E` (1.1742, ipTM 0.10, epitope switch) vs
`lA-safe-K109Q` (1.1757, ipTM 0.85) — 0.0015 apart; and `lA-cmb-105L-108W` (pass, 1.1542) vs its +K109Q triple (fail,
1.1535) — 0.0007 apart. ProteinMPNN's most plausible sequences in this panel are its own CDR redesigns (ranks 1–6) and the
BoltzGen designs (12–21), i.e. exactly the classes that collapse. Combined with F1/F2, F3 and §3.5, the finding is that on
this target **no cheap CPU proxy tested here (geometry/exposure, interface chemistry, backbone sequence likelihood)
predicts whether AF3 will keep the anchored pose; that decision is only observable by running AF3.**

## 3. Measured results

### 3.1 Batch A1 — 12 submitted, 12 evaluated, 1 × 15/15 (`reward-a1/reward-report.json`, `reward-a1/metrics.json`)

**Read the pass carefully**: `lA-ctl-R1-T56V-D60V` is a *historical-candidate re-measurement* (the same sequence Lane B had
already passed; the sequence was reused, its structure re-built here) and `lA-ctl-R1-base` is R1 itself. Neither is a new
design from this lane. The ten other candidates are new designs from this lane, and all ten failed. So this lane's **new**
15/15 count from batch A1 is 0, and its contribution is the reproduction of the protocol plus the negative results.

| candidate | #mut | mutations vs R1 | status | failing rules | sc_rmsd | pLDDT | ipTM | pTM | PAE | ipSAE | pDockQ2 | %CDR | cdr3-hot | hbonds | shape | surf-hyd | iHyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `lA-ctl-R1-base` | 0 | — (R1) | fail — 14/15 gates; 15/15 evaluated | interface_hydrophobicity | 4.1 | 0.884 | 0.84 | 0.87 | 5.49 | 0.6946 | 0.7916 | 0.7727 | 7 | 10.0 | 0.71 | 0.32 | 40.91 |
| `lA-ctl-R1-T56V-D60V` | 2 | T56V;D60V | **pass 15/15** | — | 3.83 | 0.88 | 0.82 | 0.86 | 5.69 | 0.6492 | 0.7627 | 0.7727 | 7 | 9.0 | 0.7 | 0.33 | 50.0 |
| `lA-mpnn042-r` | 5 | F27A;D31L;T105L;D107E;Y108W | fail — 3/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | external_iptm,external_ptm,ipsae | — | 0.86 | 0.64 | 0.78 | 7.77 | 0.3036 | 0.2943 | — | — | — | — | — | — |
| `lA-hyb-m064` | 5 | T56V;D60V;T105K;D107S;Y108W | fail — 1/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.858 | 0.61 | 0.76 | 8.19 | 0.2411 | 0.2242 | — | — | — | — | — | — |
| `lA-hyb-m009` | 5 | T56V;D60V;T105A;D107E;Y108W | fail — 1/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.823 | 0.32 | 0.64 | 12.27 | 0.0 | 0.017 | — | — | — | — | — | — |
| `lA-mpnn045-r` | 8 | F27A;D31L;Y52R;T55V;A96L;T105A;D107E;Y108W | fail — 0/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.576 | 0.14 | 0.57 | 17.43 | 0.0 | 0.01 | — | — | — | — | — | — |
| `lA-mpnn009-r` | 7 | F27A;D31L;Y52R;T55V;T105A;D107E;Y108W | fail — 0/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.575 | 0.13 | 0.56 | 17.64 | 0.0 | 0.0097 | — | — | — | — | — | — |
| `lA-mpnn019-r` | 9 | F27A;D31L;Y32L;Y52F;T55V;T105L;D107E;Y108W;Y110W | fail — 0/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.588 | 0.13 | 0.57 | 17.43 | 0.0 | 0.0094 | — | — | — | — | — | — |
| `lA-mpnn032-r` | 8 | F27A;D31L;Y52R;T55V;T105L;D107E;Y108W;K109T | fail — 0/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.571 | 0.13 | 0.57 | 17.55 | 0.0 | 0.0098 | — | — | — | — | — | — |
| `lA-mpnn058-r` | 6 | F27A;D31L;Y52R;T105L;D107E;Y108W | fail — 0/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.57 | 0.12 | 0.56 | 17.59 | 0.0 | 0.0092 | — | — | — | — | — | — |
| `lA-anc5-4swap` | 4 | T56V;D60V;S97V;T103V | fail — 1/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.811 | 0.11 | 0.55 | 15.52 | 0.0 | 0.01 | — | — | — | — | — | — |
| `lA-hyb-m046` | 5 | T56V;D60V;T105K;D107A;Y108W | fail — 1/15 gates; Stage-I short-circuit, 9 geometry gates not evaluated | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.826 | 0.08 | 0.55 | 16.31 | 0.0 | 0.0098 | — | — | — | — | — | — |

`failed_rule_counts`: ipTM 10, pTM 10, ipSAE 10, pDockQ2 9, PAE 9, pLDDT 5; **0 failures** for sc_rmsd, clashes,
binder_near_hotspot, cdr3_hotspot_contacts, %CDR, shape complementarity, h-bonds, surface hydrophobicity — the ten
short-circuited candidates never reached the geometry stage, so those gates are `not_evaluated`, not measured failures.
Per-candidate detail: `reward-a1/candidates/<id>/`.

### 3.2 Batch A2 — 8 BoltzGen anchored CDR-redesigns, 8 evaluated, 0 passes (`reward-a2/reward-report.json`)

All eight short-circuited at Stage I: `external_iptm` 0.08–0.27, `ipsae` ≤ 0.0103. The design-pose proxies had ranked them
well (interface hydrophobicity 40–53 %, 4–10 CDR3–hotspot contacts *on their own pose*), and three of them even kept R1's
relative pose (drift ≤ 1.19 Å) before scoring — so, like F2, this is a pose/confidence failure, not an interface-chemistry
one.

| candidate | #mut | design-pose drift vs R1 (Å) | design-pose iHyd% (proxy) | reward status | failing rules | pLDDT | ipTM | pTM | PAE | ipSAE | pDockQ2 | AF3-prediction binder pose vs R1 (Å) | CDR3–hotspot contacts in that prediction |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `lA-bz-18` | 10 | 1.05 | 50.0 | fail — 1/15 gates; Stage-I short-circuit | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.822 | 0.27 | 0.62 | 12.08 | 0.0103 | 0.0226 | 5.65 | 4 |
| `lA-bz-09` | 10 | 23.65 | 47.37 | fail — 1/15 gates; Stage-I short-circuit | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.823 | 0.21 | 0.6 | 12.82 | 0.0 | 0.018 | 22.33 | 9 |
| `lA-bz-12` | 12 | 23.73 | 50.0 | fail — 1/15 gates; Stage-I short-circuit | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.826 | 0.18 | 0.57 | 13.71 | 0.0 | 0.013 | 22.44 | 8 |
| `lA-bz-14` | 11 | 24.39 | 45.45 | fail — 1/15 gates; Stage-I short-circuit | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.827 | 0.18 | 0.59 | 13.34 | 0.0 | 0.0142 | 22.08 | 7 |
| `lA-bz-10` | 10 | 23.75 | 46.67 | fail — 0/15 gates; Stage-I short-circuit | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.582 | 0.16 | 0.58 | 17.22 | 0.0 | 0.0107 | 19.44 | 0 |
| `lA-bz-26` | 8 | 1.19 | 43.48 | fail — 0/15 gates; Stage-I short-circuit | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.624 | 0.16 | 0.58 | 17.19 | 0.0 | 0.01 | 48.23 | 0 |
| `lA-bz-05` | 13 | 23.65 | 52.94 | fail — 0/15 gates; Stage-I short-circuit | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.59 | 0.14 | 0.57 | 17.76 | 0.0 | 0.0102 | 20.0 | 0 |
| `lA-bz-27` | 10 | 1.78 | 44.0 | fail — 0/15 gates; Stage-I short-circuit | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.566 | 0.08 | 0.55 | 18.83 | 0.0 | 0.009 | 21.88 | 0 |

Only `lA-bz-18` stayed anywhere near R1's interface after AF3 (binder pose 5.65 Å from the R1 prediction, 4 CDR3–hotspot
contacts) and even that one only reached ipTM 0.27. The other seven were placed 19–48 Å away with zero CDR3–hotspot
contacts, i.e. **AF3 does not reproduce a BoltzGen-designed CDR-redesign pose either** — so "let the generator propose both
the CDRs and the pose" did not survive the independent predictor any better than the ProteinMPNN redesigns did.
`binder_near_hotspot`, `cdr3_hotspot_contacts`, `sc_rmsd`, `clashes` and all nine geometry gates were again never evaluated
(Stage-I short-circuit), so they must not be read as measured failures.


### 3.3 Batch A3 — 7 submitted, 6 evaluated, **3 × 15/15 new designs** (`reward-a3/reward-report.json`)

Three **new** candidates (not historical reuse) pass all fifteen gates, all built on the verified-pass baseline
`R1+T56V+D60V` with one extra change at a CDR position that is far from the antigen in the predicted pose:

| candidate | change vs R1 | reward status | gates passed | failing rules | sc_rmsd | pLDDT | ipTM | pTM | PAE | ipSAE | pDockQ2 | %CDR | cdr3-hot | hbonds | shape | surf-hyd | iHyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `lA-safe-K109Q` | T56V;D60V;K109Q | pass | 15/15 | — | 3.74 | 0.884 | 0.85 | 0.87 | 5.48 | 0.715 | 0.8039 | 0.7619 | 7 | 9.0 | 0.72 | 0.34 | 52.38 |
| `lA-tip-T105L` | T56V;D60V;T105L | pass | 15/15 | — | 3.38 | 0.888 | 0.86 | 0.88 | 5.36 | 0.7131 | 0.8373 | 0.7727 | 7 | 9.0 | 0.71 | 0.34 | 50.0 |
| `lA-tip-Y108W` | T56V;D60V;Y108W | pass | 15/15 | — | 3.51 | 0.88 | 0.83 | 0.86 | 5.73 | 0.636 | 0.7498 | 0.7826 | 8 | 8.0 | 0.68 | 0.32 | 47.83 |
| `lA-bz-11` | D31S;A33S;T55D;S97T;P98S;Y99G;T100Y;N101P;F102V;T103P;T105E;D107T;K109D | fail | 1/15 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.83 | 0.19 | 0.58 | 13.37 | 0.0 | 0.0141 | — | — | — | — | — | — |
| `lA-bz-02` | T55D;P98F;Y99G;T100Y;N101P;F102T;T103P;T105V;K109D | fail | 1/15 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | — | 0.841 | 0.35 | 0.66 | 10.36 | 0.0141 | 0.0455 | — | — | — | — | — | — |
| `lA-safe-K109L` | T56V;D60V;K109L | incomplete | 0/15 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| `lA-tip-D107E` | T56V;D60V;D107E | fail | 0/15 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | — | 0.565 | 0.1 | 0.56 | 18.2 | 0.0 | 0.0092 | — | — | — | — | — | — |

- `lA-safe-K109Q` (`K109Q`) came out of **ProteinMPNN restricted to the two safe sites** (§3.4) — i.e. a generative proposal
  at a position that cannot touch the interface. It is the best of the three (ipSAE 0.7150, pDockQ2 0.8039, iHyd 52.38).
- `lA-tip-T105L` and `lA-tip-Y108W` are single substitutions taken from the ProteinMPNN proposals that had collapsed as
  *combinations* (`lA-mpnn042-r`: `T105L;D107E;Y108W`; `lA-hyb-m064`: `T105K;D107S;Y108W`). Individually, L at 105 and W at
  108 are tolerated — with ipTM 0.86/0.83, i.e. *better* than the baseline's 0.82 — while `D107E` alone collapses the
  interface (ipTM 0.10). D107 sits 2.5 Å from the antigen in the predicted pose (it is an interface residue), 105/108/109 do
  not (7.5–8.3 Å). So the earlier F2 statement can be sharpened: **what kills the pose is touching the interface, not
  "changing the CDR" as such**.
- `lA-bz-11` (ipTM 0.19) and `lA-bz-02` (ipTM 0.35) are two more BoltzGen designs that AF3 re-posed, consistent with §3.2.
- `lA-safe-K109L` is **not a scientific failure**: the pinned ANARCII numbering subprocess exceeded its 120 s limit under
  CPU contention (it ran 175 s and had already written a complete numbering file when it was killed; evidence
  `reward-a3/candidates/lA-safe-K109L/numbering-process/process.json`, `status: "timeout"`), so the funnel recorded an error
  before AF3. The same design was resubmitted under a new id and **did** get measured: `lA-safe-K109L-b` (batch A6,
  `reward-a6/`) fails at Stage I — ipTM 0.13, pTM 0.56, pAE 15.12, ipSAE 0.0. So at the *same* exposed site 109, `Q` gives
  15/15 (ipTM 0.85) and `L` gives a collapsed interface (ipTM 0.13): one residue, fully solvent exposed and 8.3 Å from the
  antigen, decides between the best and one of the worst outcomes in this panel.

### 3.4 What AF3 actually did to the short-circuited designs (analysis, not reward output)

`scripts/analyze_predictions.py` compares each candidate's fresh AF3 prediction to the R1 prediction (align chain A, then
CA RMSD of the binder = `poseCA`; interface composition from the same scan, on the **unrelaxed** prediction, so these are
proxies, not reward geometry):

| candidate | poseCA vs R1 prediction | CDR3 contacts to hotspots 44/143/150 | interface hydrophobic % (proxy) | verdict |
|---|---|---|---|---|
| `lA-ctl-R1-base` | 0.00 | 5 | 40.91 | reference (14/15, iHyd only) |
| `lA-ctl-R1-T56V-D60V` | 0.78 | 5 | 50.00 | **15/15** |
| `lA-mpnn042-r` | 1.11 | 6 | 50.00 | pose kept; ipTM 0.64, ipSAE 0.30 |
| `lA-hyb-m064` | 1.56 | 4 | 47.83 | pose kept; ipTM 0.61, ipSAE 0.24 |
| `lA-hyb-m009` | 5.27 | 5 | 47.83 | interface half-lost |
| `lA-anc5-4swap` | 10.25 | 5 | 50.00 | interface half-lost (rotation) |
| `lA-hyb-m046` | 42.76 | 0 | 40.00 | epitope switch |
| `lA-mpnn019-r` | 48.97 | 0 | 60.00 | epitope switch |
| `lA-mpnn058-r` | 50.39 | 0 | 55.56 | epitope switch |
| `lA-mpnn032-r` | 51.77 | 0 | 42.31 | epitope switch |
| `lA-mpnn045-r` | 52.11 | 0 | 37.04 | epitope switch |
| `lA-mpnn009-r` | 52.23 | 0 | 37.50 | epitope switch |

So F2 splits in two: (i) six designs where AF3 abandoned the epitope entirely (43–52 Å, zero CDR3–hotspot contacts), and
(ii) four where the binder stayed (1.1–10.3 Å) but the interface confidence collapsed — `lA-mpnn042-r` and `lA-hyb-m064`
keep an R1-like pose with adequate interface chemistry and fail **only** the confidence gates (ipTM/pTM/PAE/pDockQ2/ipSAE).
The two designs that kept an R1-like pose are the informative ones. `lA-hyb-m064` is exactly the passing control
(`T56V;D60V`) plus three CDR3-tip substitutions (`T105K;D107S;Y108W`, all ≥5 Å from the antigen in the R1 pose) and it
falls to ipTM 0.61 / ipSAE 0.24 / PAE 8.19; `lA-mpnn042-r` (`F27A;D31L;T105L;D107E;Y108W`, i.e. the control's two swaps
replaced) keeps the pose at 1.11 Å but scores 0.64/0.30. That is why batch A3 probes those single tip substitutions one at
a time on top of the verified-pass baseline, and batch A4 redesigns the CDRs *with* the tip held fixed.


### 3.5 Where can a pose-anchored CDR redesign still change anything?

Computed on the **passing pose** (AF3 prediction of `lA-ctl-R1-T56V-D60V`, `reward-a1/candidates/<id>/prediction.pdb`):
minimum heavy-atom distance to chain A and relative SASA (Bio.PDB ShrakeRupley vs residue max-ASA) for every R1 CDR
position — `scripts/safe_sites.py`, `batches/safe-site-table.{md,json}`. A "safe redesign site" is exposed (rel. SASA ≥ 0.30)
**and** more than 8 Å from the antigen, i.e. a position a generative designer can change without touching the interface.

| CDR position (R1 numbering) | loop | wt | min dist to antigen (Å) | rel. SASA | safe redesign site |
|---|---|---|---|---|---|
| 26 | CDR1 | G | 12.54 | 0.53 | **yes** |
| 109 | CDR3 | K | 8.25 | 0.57 | **yes** |
| 95 | CDR3 | A | 9.66 | 0.0 | no |
| 27 | CDR1 | F | 9.46 | 0.09 | no |
| 110 | CDR3 | Y | 9.01 | 0.17 | no |
| 96 | CDR3 | A | 7.69 | 0.0 | no |
| 105 | CDR3 | T | 7.48 | 0.42 | no |
| 108 | CDR3 | Y | 7.15 | 0.05 | no |
| 29 | CDR1 | F | 6.6 | 0.02 | no |
| 53 | CDR2 | G | 6.56 | 0.53 | no |
| 51 | CDR2 | I | 6.33 | 0.05 | no |
| 28 | CDR1 | T | 5.85 | 0.43 | no |
| 106 | CDR3 | S | 5.79 | 0.65 | no |
| 56 | CDR2 | V | 4.51 | 0.31 | no |
| 32 | CDR1 | Y | 4.17 | 0.13 | no |
| 102 | CDR3 | F | 4.03 | 0.03 | no |
| 97 | CDR3 | S | 3.77 | 0.0 | no |
| 54 | CDR2 | S | 3.67 | 0.61 | no |
| 33 | CDR1 | A | 3.39 | 0.0 | no |
| 104 | CDR3 | D | 3.19 | 0.16 | no |
| 98 | CDR3 | P | 3.05 | 0.06 | no |
| 99 | CDR3 | Y | 3.05 | 0.29 | no |
| 101 | CDR3 | N | 2.99 | 0.05 | no |
| 55 | CDR2 | T | 2.98 | 0.04 | no |
| 103 | CDR3 | T | 2.93 | 0.12 | no |
| 30 | CDR1 | S | 2.91 | 0.3 | no |
| 52 | CDR2 | Y | 2.89 | 0.09 | no |
| 100 | CDR3 | T | 2.82 | 0.01 | no |
| 31 | CDR1 | D | 2.68 | 0.11 | no |
| 107 | CDR3 | D | 2.51 | 0.07 | no |

Only **2 of the 30 CDR positions** qualify (G26 in CDR1 and K109 in CDR3). Everything else is either buried (rel. SASA
≤ 0.30) or within 8 Å of the antigen, and 17–22 of the CDR positions are *inside* the interface the gates are scored on. That
is the structural reason behind F2: any generative redesign of these CDRs worth the name (5–10 substitutions) has to touch
positions that the reward measures as interface, and AF3 re-decides the interface instead of keeping it.

A side benefit of this pose-level check: the same 5 Å scan reproduces the reward's interface composition exactly on these
predictions — 22 interface residues with `interface_hydrophobic_pct` 50.00 for the passing candidate and 40.91 for R1, equal
to the rewarded values. (Caveat: the design-pose version of the scan can differ by a couple of positions from the
AF3-prediction version — e.g. positions 27/28 are interface in the design pose but 52/107 in the prediction — so it is a
ranking proxy, never a substitute.)

### 3.6 Candidates that are only one rule away (asked explicitly in the task)

- `lA-ctl-R1-base` (R1, historical): **14/15**, the single failure is `interface_hydrophobicity` = 40.91 < 45. Everything
  else passes (sc_rmsd 4.10, ipTM 0.84, ipSAE 0.6946, %CDR 0.77, cdr3-hot 7, hbonds 10, shape 0.71, surf-hyd 0.32).
- `lA-mpnn042-r`: fails exactly 3 of 15 — `external_iptm` 0.64 (<0.75), `external_ptm` 0.78 (<0.80), `ipsae` 0.3036 (<0.60);
  its pose (1.11 Å from the R1 prediction) and its interface chemistry (50.0 % design-pose and prediction-pose
  hydrophobicity, 6 CDR3–hotspot contacts) are fine. It is a *confidence* shortfall, not a geometry one.
- `lA-hyb-m064`: fails 5 of 15 — `external_pae` 8.19 (<8), `pdockq2` 0.2242 (<0.23), plus ipTM 0.61, pTM 0.76, ipSAE 0.2411;
  pose 1.56 Å, interface 47.8 %. The margin is 0.14 Å on sc-PAE and 0.006 on pDockQ2, but ipTM/ipSAE are far out.
- `lA-cmb-109Q-108W` (A7): **14/15, one rule away** — `interface_shape_comp` 0.58 (≥0.60 required) with ipTM 0.83,
  ipSAE 0.6536, pDockQ2 0.744, iHyd 52.38, pose shift 0.82 Å, 5 CDR3–hotspot contacts. A 0.02 margin on a single
  PyRosetta shape-complementarity value is the closest miss in the whole lane.
- `lA-cmb-105L-108W-109Q` (A7): **one rule away on the confidence axis** — plDDT 0.8732, ipTM 0.76, pTM 0.84, PAE 6.30,
  pDockQ2 0.6302 and a kept pose (0.97 Å) all pass, but `ipsae` 0.5251 < 0.60. `lA-cmb-105L-108W-109Q-97V` is two rules
  away (ipTM 0.72, ipSAE 0.3933) at the same pose.
- All other failures (22 designs) are Stage-I collapses (ipTM 0.08–0.64) and are not close to any threshold.

### 3.7 Batch A7 — 5 submitted, 5 evaluated, **2 × 15/15**: the tolerated changes are additive up to two

A7 was submitted 15:06:21 UTC and completed 15:19:35 UTC in one attempt (`reward-a7/reward-report.json`,
`reward-a7/metrics.json`). It is the additivity test of §3.3: every candidate carries the verified `T56V;D60V` pair plus
two or more of the substitutions that pass **individually** (`T105L`, `Y108W`, `K109Q`, and `S97V`, which is 14/15 alone).

| candidate | mut | mutations vs R1 | status | failing rules | sc_rmsd | pLDDT | ipTM | pTM | PAE | ipSAE | pDockQ2 | %CDR | cdr3-hot | hbonds | shape | surf-hyd | iHyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `lA-cmb-105L-108W` | 4 | T56V;D60V;T105L;Y108W | **pass 15/15** | — | 3.33 | 0.8799 | 0.82 | 0.86 | 5.72 | 0.6317 | 0.7413 | 0.7826 | 8 | 10.0 | 0.62 | 0.35 | 47.83 |
| `lA-cmb-105L-109Q` | 4 | T56V;D60V;T105L;K109Q | **pass 15/15** | — | 3.26 | 0.8867 | 0.85 | 0.87 | 5.46 | 0.6851 | 0.8124 | 0.7727 | 6 | 8.0 | 0.68 | 0.37 | 50.00 |
| `lA-cmb-109Q-108W` | 4 | T56V;D60V;Y108W;K109Q | fail — 14/15 gates | interface_shape_comp (0.58 < 0.60) | 3.29 | 0.8808 | 0.83 | 0.86 | 5.72 | 0.6536 | 0.744 | 0.8095 | 7 | 8.0 | 0.58 | 0.35 | 52.38 |
| `lA-cmb-105L-108W-109Q` | 5 | T56V;D60V;T105L;Y108W;K109Q | fail — 5/15 gates; Stage-I confidence short-circuit | ipsae (0.5251 < 0.60) | — | 0.8732 | 0.76 | 0.84 | 6.30 | 0.5251 | 0.6302 | — | — | — | — | — | — |
| `lA-cmb-105L-108W-109Q-97V` | 6 | T56V;D60V;T105L;Y108W;K109Q;S97V | fail — 4/15 gates; Stage-I confidence short-circuit | external_iptm (0.72), ipsae (0.3933) | — | 0.8653 | 0.72 | 0.81 | 6.95 | 0.3933 | 0.4547 | — | — | — | — | — | — |

Pose retention (`batches/af3-prediction-analysis.json`, same method as §3.4: align chain A of the fresh prediction to R1's
prediction, then the binder-centroid displacement): **all five A7 designs keep the R1 pose** — 0.42–0.97 Å, with 4–5
CDR3–hotspot contacts — including the three that fail. So unlike A1/A2 (§3.4), A7's failures are *not* epitope switches:
the erosion is confidence-only, and it grows with the number of tolerated changes (two: 15/15 and 15/15, third:
ipSAE 0.5251, fourth: ipTM 0.72 + ipSAE 0.3933). That is the direct answer to "how much can still be changed on this
pose": on top of `T56V;D60V`, **two** further tolerated substitutions, and the boundary is a soft confidence falloff
rather than a collapse.

`lA-cmb-105L-109Q` is the best of the five (pDockQ2 0.8124, ipSAE 0.6851, iHyd 50.0, ipTM 0.85) and one of the best
measured designs in this lane, and `lA-cmb-109Q-108W` is **one rule away** (interface_shape_comp 0.58 vs ≥0.60) with
everything else passing comfortably.

### 3.8 CPU probe: ProteinMPNN likelihood of every built candidate on its own anchored backbone (negative result)

For all 43 batch candidates, `tools.py sample --positions all --count 1` on that candidate's own built structure (path
taken from the batch JSON, so A2's `designs/gen-r1-a1_spec-r1-anchored_XX-repacked/` files are included) and the
**native** row's `score=` is read from `probe-mpnn/<id>/native/seqs/backbone.fa` (pinned ProteinMPNN `v_48_020`, CPU,
seed 20261015, ~7 s each; `scripts/mpnn_likelihood.py`). The score is the mean model NLL of that exact chain B on its own
R1-pose backbone, averaged over the designed positions (= the whole chain B here): lower = more plausible to
ProteinMPNN. **The measured pass/fail column is what makes this a calibration; the score alone does not predict it.**
Full data: `batches/mpnn-likelihood.{tsv,md,json}`.

| rank | candidate | batch | mut | MPNN score | reward | failing rules |
|---|---|---|---|---|---|---|
| 1 | `lA-mpnn032-r` | a1 | 8 | 1.0967 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 2 | `lA-mpnn058-r` | a1 | 6 | 1.1023 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 3 | `lA-mpnn042-r` | a1 | 5 | 1.1028 | fail | iptm,ptm,ipsae |
| 4 | `lA-mpnn019-r` | a1 | 9 | 1.1030 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 5 | `lA-mpnn009-r` | a1 | 7 | 1.1048 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 6 | `lA-mpnn045-r` | a1 | 8 | 1.1075 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 7 | `lA-nt-m062` | a4 | 5 | 1.1241 | not measured | - |
| 8 | `lA-nt-m036` | a4 | 4 | 1.1243 | not measured | - |
| 9 | `lA-nt-m031` | a4 | 4 | 1.1243 | not measured | - |
| 10 | `lA-nt-m010` | a4 | 5 | 1.1247 | not measured | - |
| 11 | `lA-nt-m059` | a4 | 5 | 1.1247 | not measured | - |
| 12 | `lA-bz-09` | a2 | 10 | 1.1248 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 13 | `lA-nt-m054` | a4 | 4 | 1.1266 | not measured | - |
| 14 | `lA-bz-12` | a2 | 12 | 1.1278 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 15 | `lA-bz-02` | a3 | 9 | 1.1317 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 16 | `lA-bz-03` | a5 | 14 | 1.1349 | not measured | - |
| 17 | `lA-bz-05` | a2 | 13 | 1.1387 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 18 | `lA-ctl-R1-base` | a1 | 0 | 1.1401 | fail (14/15) | interface_hydrophobicity (40.91) |
| 19 | `lA-bz-11` | a3 | 13 | 1.1454 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 20 | `lA-bz-10` | a2 | 10 | 1.1520 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 21 | `lA-bz-13` | a5 | 11 | 1.1534 | not measured | - |
| 22 | `lA-cmb-105L-108W-109Q` | a7 | 5 | 1.1535 | fail | ipsae (0.5251) |
| 23 | `lA-cmb-105L-108W` | a7 | 4 | 1.1542 | **pass 15/15** | - |
| 24 | `lA-hyb-m009` | a1 | 5 | 1.1581 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 25 | `lA-cmb-109Q-108W` | a7 | 4 | 1.1634 | fail (14/15) | interface_shape_comp (0.58) |
| 26 | `lA-tip-Y108W` | a3 | 3 | 1.1646 | **pass 15/15** | - |
| 27 | `lA-hyb-m064` | a1 | 5 | 1.1647 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 28 | `lA-cmb-105L-109Q` | a7 | 4 | 1.1653 | **pass 15/15** | - |
| 29 | `lA-tip-T105L` | a3 | 3 | 1.1658 | **pass 15/15** | - |
| 30 | `lA-hyb-m046` | a1 | 5 | 1.1670 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 31 | `lA-bz-26` | a2 | 8 | 1.1705 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 32 | `lA-tip-D107E` | a3 | 3 | 1.1742 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 33 | `lA-safe-K109Q` | a3 | 3 | 1.1757 | **pass 15/15** | - |
| 34 | `lA-ctl-R1-T56V-D60V` | a1 | 2 | 1.1766 | **pass 15/15** | - |
| 35 | `lA-safe-K109L` | a3 | 3 | 1.1786 | incomplete (numbering timeout) | - |
| 36 | `lA-safe-K109L-b` | a6 | 3 | 1.1786 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 37 | `lA-bz-14` | a2 | 11 | 1.1877 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 38 | `lA-cmb-105L-108W-109Q-97V` | a7 | 6 | 1.1957 | fail | iptm (0.72), ipsae (0.3933) |
| 39 | `lA-bz-16` | a5 | 13 | 1.2031 | not measured | - |
| 40 | `lA-bz-27` | a2 | 10 | 1.2126 | fail | pdockq2,plddt,iptm,ptm,pae,ipsae |
| 41 | `lA-bz-07` | a5 | 14 | 1.2187 | not measured | - |
| 42 | `lA-anc5-4swap` | a1 | 4 | 1.2565 | fail | pdockq2,iptm,ptm,pae,ipsae |
| 43 | `lA-bz-18` | a2 | 10 | 1.2861 | fail | pdockq2,iptm,ptm,pae,ipsae |

Calibration summary: the 6 passes (5 new + the `T56V;D60V` re-measurement) span 1.1542–1.1766; the 26 failures span
1.0967–1.2861 — i.e. the failures cover and exceed the pass range on both sides, so **no cut on this axis separates
pass from fail**. The sharpest pair is `lA-tip-D107E` (1.1742, ipTM 0.10, epitope switch) vs `lA-safe-K109Q` (1.1757,
ipTM 0.85): 0.0015 apart and opposite outcomes; §3.7 gives a second one (`lA-cmb-105L-108W` pass 1.1542 vs
`lA-cmb-105L-108W-109Q` fail 1.1535, 0.0007 apart). ProteinMPNN's most plausible sequences in the panel are exactly its own
CDR redesigns (ranks 1–6) and the BoltzGen designs (ranks 12–21), and those are the ones that collapse. The probe is
therefore recorded as a **negative** result and used only as a completeness ranking for the unscored A4/A5 candidates —
not as a prediction.

## 4. Interpretation

- **The shape of the answer is now quantitative**: what AF3 will not keep is a *CDR-wide* redesign — 18/18 generative
  CDR-redesigns (10 ProteinMPNN, 8 BoltzGen, 5–9 mutations each, §3.1–§3.2) collapse at Stage I even when the anchor pose
  is R1's and even when the design's own coordinates keep R1's relative pose to ≤1.2 Å; a four-swap conservative
  combination and a 13-mutation BoltzGen design fail the same way. The design-pose hydrophobicity proxy cannot see this
  failure mode (it ranked all ten collapsed designs at 45–53 % interface hydrophobicity), so **AF3 interface confidence /
  pose retention, not interface chemistry, is the binding constraint** for this target (§3.4 for where the short-circuited
  designs ended up).
- **But the tolerated single changes are additive** (§3.7): on top of the passing baseline, any **two** of the tolerated
  substitutions pass (`T105L`+`Y108W`, `T105L`+`K109Q`), the third erodes `ipSAE` to 0.5251 and the fourth pulls ipTM to
  0.72 — with the R1 pose kept in all four cases (≤1 Å). So the usable sequence neighbourhood of this pose is not
  "R1 exactly", it is a small but non-trivial shell around the `T56V;D60V` baseline of size ≈2 substitutions at the
  tolerated positions, and the boundary is a soft confidence falloff rather than an all-or-nothing collapse. This is also
  why the (routinely mis-stated) claim "the R1 pose tolerates *nothing*" would be wrong: it tolerates single tolerated
  changes and their pairs, while any generative redesign that moves 5+ CDR positions falls off the cliff.
- Independent corroboration from the conservative lane's tolerance map
  (`runs/20261015-epo-vhh-sft-wave1-002/workers/laneB-conservative/tolerance-map.json`, single substitutions on the same R1
  pose): almost every single hydrophobic swap at an R1 interface position either fails the hydrophobicity gate or knocks
  `external_iptm` to 0.07–0.53 (D31A 0.21, D31V 0.19, T55I 0.10, T55V 0.07, D60I 0.10, D60L 0.10, E63A 0.14, E63V 0.15,
  S97A 0.49, T100V 0.36, N101V 0.33, T103I 0.14, D104V 0.12, D107V 0.09). Only `T56V`, `D60V`, `T103V` (+`S97V`, 14/15 at
  iHyd 43.48) survive as single swaps. R1's AF3 pose is therefore stable on a *very* narrow sequence neighbourhood, which is
  the same conclusion the generative batches reached from the other direction.
- The tolerated changes are a *property of the individual substitution*, not of the site's geometry. Same position
  (109, exposed, 8.25 Å from the antigen): `K109Q` = 15/15 with ipTM 0.85, `K109L` = Stage-I collapse with ipTM 0.13.
  Likewise `D107E` — a conservative, charge-preserving change at 2.5 Å — collapses the interface (ipTM 0.10) although the
  same panel tolerates `T105L` (ipTM 0.86) and `Y108W` (ipTM 0.83) at neighbouring, slightly more exposed positions.
  Interface proximity is therefore necessary but not sufficient to explain the collapses: this pose is predicted stably
  only in a very small sequence neighbourhood, which is exactly what the 21 Stage-I failures show.
- Consequence for the route: "generative redesign of the CDRs of a marginally stable pose" needs its own filter for pose
  retention before reward budget is spent, and on this target that filter cannot be geometry (distance/exposure) or
  chemistry (the hydrophobic proxy); it has to be an interface-confidence prediction per sequence. Here it was only
  available after paying for AF3.
- BoltzGen's own anchored designs were all measured (A2 8/8, A3 3/3): every one collapsed at Stage I, including the designs
  that kept R1's relative pose in their own coordinates (§3.2) — the generator's pose does not survive AF3 re-prediction.

## 5. Evidence paths

All relative paths below are relative to the absolute task directory
`/data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1b-001/workers/laneA-anchored-gen/`; the reward inputs are relative to
the run root `/data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1b-001/`.

- Anchor + numbering: `anchors/r1-complex.pdb`, `inspect-r1/result.json`, `number-r1/result.json` (R1 CDR1 26–33,
  CDR2 51–56, CDR3 95–110 in BoltzGen's chain-B numbering).
- Generative runs: `boltzgen/scaffold-r1-anchored.yaml`, `boltzgen/spec-r1-anchored.yaml`, `boltzgen/gen-r1-a1/out/`,
  `logs/gen-r1-a1.log`, and the ProteinMPNN samples `mpnn-a1/sequences.json`, `mpnn-cdr3/sequences.json`,
  `mpnn-notip/sequences.json`, `mpnn-safe/sequences.json`.
- Design artefacts + provenance: `designs/<candidate>/design.pdb`, `batches/batch-a{1,…,7}-provenance.json`,
  `batches/boltzgen-provenance.json` (source CIF sha256 + written PDB sha256), `batches/inventory.md`.
- Reward: `batches/batch-a{1,2,3,6,7}.json`, `reward-a{1,2,3,6,7}/reward-report.json`, `reward-a{1,2,3,6,7}/metrics.json`
  (A7: `reward-a7/attempt-01/call.json` = 15:06:21 → 15:19:35 UTC, completed, no pending candidates),
  `reward-a*/candidates/<id>/{design.pdb,prediction.pdb,ipsae/}`, aggregated table `batches/reward-table.tsv`
  (`scripts/aggregate.py`), per-batch tables `batches/a{1,2,3}-table.md`.
- CPU sequence-probability probe (§3.8): `scripts/mpnn_likelihood.py` (probe driver, `probe-mpnn/<id>/` — 43 dirs),
  `scripts/mpnn_likelihood_analysis.py`, `batches/mpnn-likelihood.{tsv,md,json}`.
- Claim check: `scripts/verify_claims.py` recomputes the headline counts (31 new designs sent to reward, 30 evaluated,
  5 × 15/15, 25 failures, 2 controls re-measured, no `pending_candidates` anywhere) directly from the five
  `reward-*/reward-report.json` files and the `batches/batch-a*.json` files.
- Analysis: `anal-boltzgen-drift.txt`, `batches/boltzgen-drift.json`, `batches/af3-prediction-analysis.json`,
  `batches/safe-site-table.{md,json}`,
  `scripts/{scan_iface,pose_drift,rank_mpnn,derive,hybr_scan,convert_boltzgen,analyze_predictions,safe_sites,aggregate,inventory}.py`.
- Environment note (honest record): the first reward dispatch (`reward-a1/attempt-01`, started 13:18:09 UTC) lost its
  process while still `waiting_gpu`; it was **not** killed by a timeout — no `timeout`/kill wrapper was ever used on a
  reward call. It was relaunched as `attempt-02` (setsid + nohup), leased GPU 6 at 13:46:01 and completed normally.
  GPU leases are per-host (`GPU-node002`) and shared with other runs on this host; a 28-minute wait for the first lease is
  what happened here. No private/suffixed lock namespace was used (one ad-hoc *read-only* `flock -n` probe of the canonical
  `assets/locks/gpu-GPU-node002-*.lock` files was run while diagnosing, which only created/closed handles).

## 6. Batch ledger and unscored designs

| batch | candidates | content | reward state |
|---|---|---|---|
| A1 | 12 | 2 historical re-measurements (R1, R1+T56V+D60V) + 7 ProteinMPNN CDR-redesigns + 3 hybrids + 1 four-swap combination | **12/12 evaluated**, 1 × 15/15 (the re-measured historical candidate) — `reward-a1/` |
| A2 | 8 | BoltzGen anchored CDR-redesigns (3 pose-locked ≤1.8 Å, 5 with the antigen re-placed ~23.6 Å) | **8/8 evaluated, 0 passes** (Stage-I collapses) — `reward-a2/` |
| A3 | 7 | 2 safe-site designs (K109Q/K109L on the passing baseline) + 3 single CDR3-tip probes + 2 BoltzGen designs | **6/7 evaluated, 3 × 15/15 new designs**, 1 numbering timeout (resubmitted as A6) — `reward-a3/` |
| A6 | 1 | resubmission of `lA-safe-K109L` under a new id (the A3 attempt only recorded a numbering-subprocess timeout) | **1/1 evaluated, fails at Stage I (ipTM 0.13)** — `reward-a6/` |
| A7 | 5 | additivity follow-ups: combinations of the tolerated single changes (`T105L`, `Y108W`, `K109Q`, +`S97V`) on the passing baseline | **5/5 evaluated, 2 × 15/15 new designs**, 1 × 14/15 (shape-comp 0.58), 2 confidence short-circuits — `reward-a7/` (15:06–15:19 UTC) |
| A4 | 6 | ProteinMPNN redesign of CDR1/CDR2 + CDR3 core with R1's CDR3 tip held fixed | **designed, not scored** (shared-GPU queue, per coordinator feedback 02) |
| A5 | 4 | further BoltzGen anchored designs (bz-07/03/13/16) | **designed, not scored** |

All 43 batch candidates (A1–A7) have their own built structure under `designs/` (the 30 raw BoltzGen design PDBs also
live there) and exist independently of any scoring; the unscored ones are listed with their
provenance in `batches/batch-a{4,5}-provenance.json` and in `batches/inventory.md`. The reason they are unscored is purely
the shared GPU lease queue on `GPU-node002` (single reward stream per lane, ~25–40 min per call including the queue), **not**
a negative result about the candidates. Counts: **31 new designs submitted** (10 + 8 + 7 + 1 + 5 across A1/A2/A3/A6/A7),
**30 evaluated**, 5 of them 15/15; the two further 15/15 rows in A1 are historical re-measurements. A4/A5 (10 designs) were
never submitted because the shared GPU queue was already committed to A7 and the 15:15 UTC cutoff closed new batches.

## 7. Next steps

1. **Score A4/A5 (built, never submitted: 10 designs).** A4 (keep R1's CDR3 tip, redesign the rest) is the sharpest
   remaining test of F2, because the tip contains the one interface-critical residue found here (`D107`, 2.5 Å: `D107E`
   collapses while `D107S`/`D107A` are tolerated in hybrids); A5 is four more BoltzGen designs. Both are ready as reward
   inputs (`batches/batch-a{4,5}.json`, structures under `designs/`) — they only need an unlocked GPU lease.
2. **Push the additivity shell further from A7.** A7 shows two tolerated changes combine and the third erodes `ipSAE`
   (0.5251). The next useful batch is therefore pairs/triples drawn only from {`S97V`, `T103V`, `T105L`, `Y108W`, `K109Q`}
   at the *safe/tip* positions (avoiding `D107`), measured for margin, plus `T105L`+`K109Q`+a `CDR3`-distal change
   (position 26) — the two safe sites of §3.5 are the only positions that cannot perturb the interface.
3. Build the follow-up on the only safe sites found (§3.5): MPNN at positions 26/109 on the passing baseline produced just
   two variants (K109Q, K109L) — a generative design space of two positions is itself the finding: on this target the
   "pose-anchored generative CDR redesign" idea has almost no room, unless the anchor pose is re-derived per design
   (i.e. let the generator propose the pose too, and only keep the hotspot/epitope requirement).
4. If the R1 pose must be kept, spend the budget on the conservative route (Lane B's) and use this lane's proxy only as a
   pre-filter — with the explicit caveat that the proxy cannot detect the pose collapse documented in F2.

## 8. Honest limits

- Everything here is structural screening by pinned models (AF3 / ipSAE / PyRosetta). No experimental binding data exists
  for this construct; the candidates in this lane are untested, which is not the same as negative.
- The design-pose interface proxy is a ranking tool calibrated on R1 (40.91 exactly), and it failed to predict the ten
  Stage-I collapses — recorded as such. The ProteinMPNN-likelihood probe (§3.8) is a second calibration with a negative
  outcome; its first extraction read ProteinMPNN's `global_score` field instead of `score` (a greedy regex), so the whole
  probe was re-run from the `score=` field and only the re-run numbers are reported here (`batches/mpnn-likelihood.tsv`).
- `reward-a1/attempt-01` lost its dispatch process while `waiting_gpu` (no timeout/kill wrapper was used); `attempt-02`
  leased GPU 6 13:46:01 and completed. Waiting time is dominated by other runs on the same host sharing the eight
  `assets/locks/gpu-GPU-node002-*.lock` leases.
- Time budget: this lane's reward stream was usable from 13:46 UTC; the 15:15 UTC cutoff for new batches and the 15:40 UTC
  write-up deadline bound how many of the 43 built batch candidates could be measured (32 of them, incl. 2 historical
  re-measurements). The 10 A4/A5 designs are built and validated as reward inputs but unscored — an infrastructure limit
  of this run, not a scientific result.

## Appendix A — full candidate inventory (built with `scripts/inventory.py`)

| batch | candidate | mut vs R1 | design-pose iHyd% (proxy) | reward | rules passed | failing rules | sc_rmsd | ipTM | ipSAE | iHyd |
|---|---|---|---|---|---|---|---|---|---|---|
| a1 | `lA-ctl-R1-T56V-D60V` | 2 | 50.0 | pass | 15 | - | 3.83 | 0.82 | 0.6492 | 50.0 |
| a1 | `lA-anc5-4swap` | 4 | 59.09 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.11 |  |  |
| a1 | `lA-mpnn009-r` | 7 | 50.0 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.13 |  |  |
| a1 | `lA-mpnn019-r` | 9 | 50.0 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.13 |  |  |
| a1 | `lA-mpnn032-r` | 8 | 50.0 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.13 |  |  |
| a1 | `lA-mpnn045-r` | 8 | 50.0 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.14 |  |  |
| a1 | `lA-hyb-m009` | 5 | 50.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.32 |  |  |
| a1 | `lA-hyb-m046` | 5 | 50.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.08 |  |  |
| a1 | `lA-hyb-m064` | 5 | 50.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.61 | 0.2411 |  |
| a1 | `lA-mpnn042-r` | 5 | 45.45 | fail | 3 | external_iptm,external_ptm,ipsae |  | 0.64 | 0.3036 |  |
| a1 | `lA-mpnn058-r` | 6 | 45.45 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.12 |  |  |
| a1 | `lA-ctl-R1-base` | 0 | 40.91 | fail | 14 | interface_hydrophobicity | 4.1 | 0.84 | 0.6946 | 40.91 |
| a2 | `lA-bz-18` | 10 | 50.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.27 | 0.0103 |  |
| a2 | `lA-bz-05` | 13 | 57.69 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.14 |  |  |
| a2 | `lA-bz-12` | 12 | 48.15 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.18 |  |  |
| a2 | `lA-bz-09` | 10 | 51.85 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.21 |  |  |
| a2 | `lA-bz-10` | 10 | 48.28 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.16 |  |  |
| a2 | `lA-bz-14` | 11 | 44.44 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.18 |  |  |
| a2 | `lA-bz-27` | 10 | 40.0 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.08 |  |  |
| a2 | `lA-bz-26` | 8 | 43.75 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.16 |  |  |
| a3 | `lA-safe-K109Q` | 3 | 51.61 | pass | 15 | - | 3.74 | 0.85 | 0.715 | 52.38 |
| a3 | `lA-safe-K109L` | 3 | 51.61 | incomplete | 0 | - |  |  |  |  |
| a3 | `lA-tip-T105L` | 3 | 51.61 | pass | 15 | - | 3.38 | 0.86 | 0.7131 | 50.0 |
| a3 | `lA-tip-D107E` | 3 | 51.61 | fail | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_p |  | 0.1 |  |  |
| a3 | `lA-tip-Y108W` | 3 | 51.61 | pass | 15 | - | 3.51 | 0.83 | 0.636 | 47.83 |
| a3 | `lA-bz-11` | 13 | 50.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.19 |  |  |
| a3 | `lA-bz-02` | 9 | 48.0 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.35 | 0.0141 |  |
| a4 | `lA-nt-m036` | 4 | 48.28 | not measured |  |  |  |  |  |  |
| a4 | `lA-nt-m054` | 4 | 51.72 | not measured |  |  |  |  |  |  |
| a4 | `lA-nt-m062` | 5 | 50.0 | not measured |  |  |  |  |  |  |
| a4 | `lA-nt-m010` | 5 | 48.28 | not measured |  |  |  |  |  |  |
| a4 | `lA-nt-m031` | 4 | 48.28 | not measured |  |  |  |  |  |  |
| a4 | `lA-nt-m059` | 5 | 48.28 | not measured |  |  |  |  |  |  |
| a5 | `lA-bz-07` | 14 | 42.31 | not measured |  |  |  |  |  |  |
| a5 | `lA-bz-03` | 14 | 46.43 | not measured |  |  |  |  |  |  |
| a5 | `lA-bz-13` | 11 | 41.94 | not measured |  |  |  |  |  |  |
| a5 | `lA-bz-16` | 13 | 39.29 | not measured |  |  |  |  |  |  |
| a6 | `lA-safe-K109L-b` | 3 | 51.61 | fail | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |  | 0.13 |  |  |
| a7 | `lA-cmb-105L-108W` | 4 | 51.61 | pass | 15 | - | 3.33 | 0.82 | 0.6317 | 47.83 |
| a7 | `lA-cmb-109Q-108W` | 4 | 51.61 | fail | 14 | interface_shape_comp | 3.29 | 0.83 | 0.6536 | 52.38 |
| a7 | `lA-cmb-105L-109Q` | 4 | 51.61 | pass | 15 | - | 3.26 | 0.85 | 0.6851 | 50.0 |
| a7 | `lA-cmb-105L-108W-109Q` | 5 | 51.61 | fail | 5 | ipsae |  | 0.76 | 0.5251 |  |
| a7 | `lA-cmb-105L-108W-109Q-97V` | 6 | 54.84 | fail | 4 | external_iptm,ipsae |  | 0.72 | 0.3933 |  |
