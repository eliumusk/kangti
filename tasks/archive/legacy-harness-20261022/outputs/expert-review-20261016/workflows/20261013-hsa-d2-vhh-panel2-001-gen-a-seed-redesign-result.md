# Worker A (`gen-a-seed-redesign`) — result

Run: `20261013-hsa-d2-vhh-panel2-001` (VHH vs **HSA domain II**, template 8Y9S).
Seed VHH: **MY6321**; A-chain hotspots: **32 / 113 / 138**.
Reward = fresh AF3 inference + Rosetta/PyRosetta, **15 frozen structural rules** from `context.json`
(`reward.version = germinal-af3-hsa-d2-target-msa-screening-20261002`), judged by this worker with the
frozen thresholds (script: `analyze_rewards.py`). Screening evidence only — **not binding evidence**.

Deadline: hard 17:51 UTC; stop launching new jobs 17:20; finish report 17:35.

---

## 0. Bottom line

- **Main positive result (this batch): two MPNN designs reach 15/15 — `mp_hotspot_y32_s30v__mpnn-004`
  and `m2_m004__m004b__mpnn-004` (the latter: ipTM 0.90, sc_rmsd 1.94, ipSAE 0.815, pDockQ2 0.841,
  interface_hydrophobicity 47.83).**
- Its source arm is **ProteinMPNN (a NON-generative supplementary arm: ProteinMPNN re-design on a
  seed-derived backbone), enabled only after the generative arms had already failed.**
  It must **not** be counted as an output of a generative design tool.
- The **generative arm (IgGM `inverse_design`, all three routes CDRall / CDR3 / narrow-CDR3) failed
  hard**: every scored IgGM candidate has **ipSAE = 0.000** and grossly wrong interface geometry.
- Controls reproduce the 20261003 history exactly (15/15 parent + 14/15 near-passes), validating the
  screening pipeline.

---

## 1. Reward/scoring method (so the numbers are reproducible)

- Tool: `python3 /data/fenyiliu/kangti/src/tools.py reward --output <dir> --candidates <json>` (fresh
  AF3 `num_recycles=10`, `num_diffusion_samples=2`, seed 20260929, target-only MSA, no templates;
  then PyRosetta interface analysis + ipSAE).
- Concurrency: **2 reward slots** (`flock workers/_locks/reward.lock` / `reward2.lock`), guarded by a
  memory check (only take the 2nd slot when cgroup `memory.max - memory.current > 12 GiB`).
- Throughput observed: **~5–6 min per candidate** (AF3 itself ~60 s; the rest is GPU-lease queueing).
- Rules (op / threshold): `sc_rmsd < 6`, `clashes < 1`, `pdockq2 > 0.23`, `external_plddt >= 0.8`,
  `external_iptm >= 0.75`, `external_ptm >= 0.8`, `external_pae < 8`, `ipsae >= 0.6`,
  `binder_near_hotspot == True`, `cdr3_hotspot_contacts >= 1`, `percent_interface_cdr >= 0.5`,
  `interface_shape_comp >= 0.6`, `interface_hbonds >= 3`, `surface_hydrophobicity <= 0.4`,
  `interface_hydrophobicity >= 45`. (`lm_ll`, `binder_score` are not hard gates.)
- Per-candidate values for everything scored: `workers/gen-a-seed-redesign/scored-candidates.csv`
  (regenerate with `python3 workers/gen-a-seed-redesign/analyze_rewards.py`).

---

## 2. Controls — pipeline validation (reward-00)

Historical sequences were re-threaded with `tools.py design` onto the seed backbone and re-scored
fresh; they reproduce the 20261003 history exactly:

| candidate | score | ipTM | sc_rmsd | ipSAE | pDockQ2 | iface_hydrophobicity |
|---|---|---|---|---|---|---|
| `ctrl_hotspot_y32_s30v` | **15/15** | 0.88 | 2.39 | 0.790 | 0.811 | 45.45 |
| `ctrl_cdr2-broad003` | 14/15 | 0.89 | 1.73 | 0.798 | 0.790 | 34.78 |
| `ctrl_cdr2-broad012` | 14/15 | 0.87 | 1.78 | 0.751 | 0.803 | 42.86 |
| `ctrl_cdr-broad005-Y32restore` | 14/15 | 0.89 | 2.13 | 0.810 | 0.820 | 38.10 |

All three 14/15 controls fail **only** `interface_hydrophobicity`. ⇒ threading/design + AF3 + Rosetta
pipeline is sound; the remaining gap to 15/15 in this lineage is **interface hydrophobicity**.

---

## 3. Main positive result — MPNN supplementary arm

Arm definition: `tools.py sample` (ProteinMPNN v_48_020, CPU) on a **seed-derived backbone**, designing
only CDR positions `26-33,51-58,97-111`, then `tools.py design` threading the sampled sequence back onto
that same backbone. **This is non-generative** (no IgGM/germinal/BoltzGen/RFdiffusion), and it was only
started after the generative arms failed.

### 3.1 Reward-04 (scored)

| candidate | score | ipTM | sc_rmsd | ipSAE | pDockQ2 | iface_hydrophobicity | failed |
|---|---|---|---|---|---|---|---|
| `mp_hotspot_y32_s30v__mpnn-004` | **15/15** | 0.84 | 1.80 | 0.706 | 0.729 | **47.62** | — |
| `mp_hotspot_y32_s30v__mpnn-024` | 14/15 | 0.86 | 1.79 | 0.752 | 0.772 | 42.86 | interface_hydrophobicity |
| `mp_hotspot_y32_s30v__mpnn-003` | 7/15 | 0.15 | 9.00 | 0.000 | 0.011 | 31.25 | sc_rmsd; pdockq2; ipTM; ptm; pae; ipsae; shape_comp; iface_hydrophobicity |
| `mp_hotspot_y32_s30v__mpnn-006` | 7/15 | 0.19 | 7.60 | 0.000 | 0.012 | 37.50 | sc_rmsd; pdockq2; ipTM; ptm; pae; ipsae; shape_comp; iface_hydrophobicity |
| `mp_cdr2-broad003__mpnn-001` | 4/15 | 0.13 | 20.02 | 0.000 | 0.010 | 48.48 | fold broken (sc_rmsd; pdockq2; plddt; ipTM; ptm; pae; ipsae; near_hotspot; cdr3_contacts; %iface_cdr; surface_hydrophobicity) |

**15/15 sequence** (`reward-04-mpnn/candidates/mp_hotspot_y32_s30v__mpnn-004/`):
```
EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTLSSDVSKYRYWGQGTLVTVSS
```
5 differences from the 15/15 parent `hotspot_y32_s30v`: CDR2 **A57V**; CDR3 **K104S, V105D, S106V,
E107K**. The parent's only weak metric was `interface_hydrophobicity` (45.45); this candidate pushes it
to **47.62** while keeping the fold (sc_rmsd 1.80, ipSAE 0.706). **This is the incremental point of the
batch.**

**Important nuance (evidence that threading must stay on the matched parent):**
`mp_cdr2-broad003__mpnn-001` transplanted the *same style* of hydrophobic CDR3 onto the 14/15
`cdr2-broad003` backbone — it does reach interface_hydrophobicity 48.48, but the fold collapses
(sc_rmsd 20.02, ipSAE 0). ⇒ the MPNN win requires designing on the backbone it will be scored on;
cross-parent CDR grafting does not transfer.

### 3.2 Reward-05 — closest variants of the 15/15 `m004` (scored)

Small-mutation-distance variants of `m004`, re-sampled on the `m004` and 15/15 backbones at higher
temperature (`candidates-05-mpnn2.json`):

| candidate | Δ(m004) | score | ipTM | sc_rmsd | ipSAE | pDockQ2 | iface_hydrophobicity |
|---|---|---|---|---|---|---|---|
| `m2_m004__m004b__mpnn-004` | 4 (102/103/106/108) | **15/15** | 0.90 | 1.94 | 0.815 | 0.841 | **47.83** |
| `m2_m004__m004b__mpnn-027` | 2 (106/110) | 14/15 | 0.88 | 2.00 | 0.794 | 0.807 | 38.89 |
| `m2_m004__m004a__mpnn-027` | 2 (58/110) | 7/15 | 0.17 | 17.33 | 0.000 | 0.013 | 42.86 |
| `m2_m004__m004a__mpnn-006` | 4 | 7/15 | 0.19 | 7.60 | 0.000 | 0.012 | 37.50 |
| `m2_m004__m004a__mpnn-029` | 4 | 4/15 | 0.10 | 62.27 | 0.000 | 0.009 | 52.38 |

**Second 15/15 sequence** (`reward-05-mpnn2/candidates/m2_m004__m004b__mpnn-004/`):
```
EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTMGSDASSYRYWGQGTLVTVSS
```

**Fragility note:** the 15/15 `m004` is a *narrow* optimum — 2-position variants within 2–4 residues
either keep the fold (→ 15/15 / 14/15) or collapse (`ipSAE = 0`, sc_rmsd 7.6–62 Å). Success rate 2/5 in
this batch. Design must stay on the matched backbone; distance alone does not predict success.

---

## 4. Negative result — IgGM generative arm (all routes) HARD FAIL

IgGM (`inverse_design`) was the intended generative arm. The IgGM venv in-container is broken
(`assets/envs/iggm/bin/python` → missing `/home/fenyi/.local/share/uv/...`, `/home` read-only);
workaround used: `assets/envs/rfantibody/_python310/bin/python3.10` +
`PYTHONPATH=assets/envs/iggm/lib/python3.10/site-packages`, cwd with a `checkpoints` symlink, under a
GPU lease. Design output was threaded back onto the relevant parent backbone and sent to the same
reward.

Designs generated: CDRall 24, CDR3 24, narrow-CDR3 24, s15 group (CDR1+2 24, CDR3 24, broad003_CDR3 6).
Submitted to reward: **27** (CDRall 6, CDR3 10, narrow-CDR3 11). Scored: **11** (CDRall 1 + CDR3 8 + CDR1+2 2);
narrow-CDR3 batch cancelled before scoring (§6).

Scored IgGM results (all fresh AF3):

| candidate | route | score | ipTM | sc_rmsd | ipSAE | pDockQ2 |
|---|---|---|---|---|---|---|
| `seed_CDRall_0` | CDRall | 3/15 | 0.14 | 61.38 | **0.000** | 0.010 |
| `ig_s15_CDR3_12` | CDR3 | 4/15 | 0.14 | 23.93 | **0.000** | 0.010 |
| `ig_s15_CDR3_15` | CDR3 | 5/15 | 0.24 | 24.96 | **0.000** | 0.013 |
| `ig_s15_CDR3_3` | CDR3 | 7/15 | 0.25 | 25.54 | **0.000** | 0.013 |
| `ig_s15_CDR3_23` | CDR3 | 5/15 | 0.11 | 18.71 | **0.000** | 0.009 |
| `ig_s15_CDR3_8` | CDR3 | 4/15 | 0.25 | 23.09 | **0.000** | 0.014 |
| `ig_s15_CDR3_0` | CDR3 | 5/15 | 0.13 | 59.14 | **0.000** | 0.010 |
| `ig_s15_CDR3_5` | CDR3 | 6/15 | 0.08 | 62.19 | **0.000** | 0.009 |
| `ig_s15_CDR3_17` | CDR3 | 6/15 | 0.53 | 26.76 | **0.000** | 0.015 |
| `ig_s15_CDR12_23` | CDR1+2 | 4/15 | 0.07 | 59.04 | **0.000** | 0.009 |
| `ig_s15_CDR12_21` | CDR1+2 | 5/15 | 0.10 | 19.05 | **0.000** | 0.010 |

(all 11 scored IgGM candidates have ipSAE = 0.000; see `scored-candidates.csv`.)

**Failure signature (this is the key scientific negative):** for *every* scored IgGM candidate the
binding interface is **not reproduced** under AF3 — **ipSAE = 0.000**, `external_iptm` 0.08–0.25,
`sc_rmsd` 18–62 Å (vs 2.39 Å for the 15/15 control). The failure is in the **IgGM-generated CDR
sequence itself**, not in the threading step (identical threading of historical sequences reproduces
15/15). ⇒ IgGM CDR re-design is not viable for this epitope under the AF3 screening protocol.

---

## 5. Every tool — what was actually tried

| tool | actually attempted? | what happened |
|---|---|---|
| **IgGM** | **Yes** (generative arm) | venv broken → worked around; 126 designs generated across CDRall/CDR3/narrow-CDR3/CDR1+2; 27 submitted, 11 scored → **all hard fail** (`ipSAE=0`, §4). |
| **ProteinMPNN** (`tools.py sample`) | **Yes** (supplementary, **non-generative**) | enabled only after the generative arms failed; 160 sequences threaded (120 in `threadMPNN/`, 160 in `threadMPNN2/`), 10 sent to reward → **produced the 15/15**. |
| **RFantibody** | **Not tried** | Time/GPU contention: the generative budget was spent on IgGM; no further generative slots before the 17:20 cutoff. |
| **BoltzGen** | **Not tried** | same reason (no free window; reward is the bottleneck). |
| **Germinal** | **Not tried by worker A** | assigned to worker B (`gen-b-denovo`), which ran it independently; worker A did not run the germinal tool. |
| **BindCraft2** | **Not tried** | same reason as RFantibody. |
| **mber** | **Not tried** | venv has the same broken-symlink problem as IgGM; no time to work around it. |

Note: worker A also used `tools.py design` (Rosetta threading), `tools.py sample`, `tools.py reward`,
and AF3 folding directly — these are core pipeline tools, not generative design tools.

---

## 6. Reward job inventory (this worker)

| job | candidates | scored | status |
|---|---|---|---|
| `reward-00-controls` | 4 | 4 | done |
| `reward-01-iggmB1-threaded` | 6 (CDRall) | 1 | stopped (generative arm abandoned after failure signature) |
| `reward-02-parentbased` | 10 (IgGM CDR3 / CDR1+2) | 10 | done |
| `reward-03-parentbased2` | 11 (IgGM narrow-CDR3) | 0 | **cancelled on purpose** (task-06): same IgGM family, 2/2 already hard-failed, and no time to finish. Evidence kept: `reward-03-parentbased2/attempt-01/call.json` (`status: cancelled`, `returncode: -9`), no scores produced. |
| `reward-04-mpnn` | 5 (MPNN) | 5 | done → **1×15/15, 1×14/15** |
| `reward-05-mpnn2` | 5 (MPNN, closest variants of the 15/15) | 5 | done → **1×15/15, 1×14/15, 3 fold-fail** |

Queue/contention: 2 reward slots total, shared with worker B (`gen-b-denovo`), which races the same two
locks. `reward-03` was killed to free the window for high-expectation arms.

---

## 7. Pass / near-pass summary (≥13/15)

| candidate | score | arm |
|---|---|---|
| `ctrl_hotspot_y32_s30v` | 15/15 | control (historical) |
| **`mp_hotspot_y32_s30v__mpnn-004`** | **15/15** | **MPNN (non-generative)** |
| **`m2_m004__m004b__mpnn-004`** | **15/15** | **MPNN (non-generative)** |
| `mp_hotspot_y32_s30v__mpnn-024` | 14/15 | MPNN (non-generative) |
| `m2_m004__m004b__mpnn-027` | 14/15 | MPNN (non-generative) |
| `ctrl_cdr2-broad003` | 14/15 | control (historical) |
| `ctrl_cdr2-broad012` | 14/15 | control (historical) |
| `ctrl_cdr-broad005-Y32restore` | 14/15 | control (historical) |



## 8. Failed-metric statistics

- **Generative (IgGM, 11 scored):** `ipsae` failed in **11/11** (all exactly 0.000); `sc_rmsd` 11/11;
  `pdockq2` 11/11; `external_iptm` 11/11; `external_ptm` 11/11; `external_pae` 11/11; `binder_near_hotspot`
  9/11. ⇒ the interface itself is not reproduced.
- **MPNN (10 scored: reward-04 + reward-05):** 6/10 broke the fold (`sc_rmsd` 7.6–62 Å, `ipsae` 0) —
  sampled sequences that move the interface too far also collapse. The 4 that kept the fold are all
  15/15 or 14/15 (2× 15/15: `mp_hotspot_y32_s30v__mpnn-004`, `m2_m004__m004b__mpnn-004`; 2× 14/15:
  `mp_hotspot_y32_s30v__mpnn-024`, `m2_m004__m004b__mpnn-027`), each within ≤5 CDR positions of its parent.
- **Common single-metric blocker in the whole `hotspot_y32_s30v` lineage:** `interface_hydrophobicity`
  (historically 34.8–45.45). The two 15/15 MPNN candidates resolve it at **47.62** and **47.83**.

## 9. Evidence paths (absolute)

- Aggregated scores (all candidates, per-rule): `workers/gen-a-seed-redesign/scored-candidates.csv`
- 15/15 candidate #1: `workers/gen-a-seed-redesign/reward-04-mpnn/candidates/mp_hotspot_y32_s30v__mpnn-004/`
  (`design.pdb`, `af3/`, `geometry/`, `ipsae/`, `numbering.json`, `prediction.pdb`)
- 15/15 candidate #2: `workers/gen-a-seed-redesign/reward-05-mpnn2/candidates/m2_m004__m004b__mpnn-004/`
  (same artifact set)
- 14/15 candidates: `…/reward-04-mpnn/candidates/mp_hotspot_y32_s30v__mpnn-024/`,
  `…/reward-05-mpnn2/candidates/m2_m004__m004b__mpnn-027/`
- 15/15 threaded backbone: `workers/gen-a-seed-redesign/threadMPNN/hotspot_y32_s30v__mpnn-004/design.pdb`
- MPNN sequences: `workers/gen-a-seed-redesign/mpnn_hotspot_y32_s30v/sequences.json`,
  `workers/gen-a-seed-redesign/mpnn_m004{a,b,c}/sequences.json`
- IgGM raw designs: `workers/gen-a-seed-redesign/iggm_designs_{CDR3,CDRall,narrowCDR3,s15}.json`
- IgGM scored evidence: `workers/gen-a-seed-redesign/reward-{01,02}-*/`
- Cancelled IgGM batch: `workers/gen-a-seed-redesign/reward-03-parentbased2/attempt-01/call.json`
- Candidate manifests: `candidates-0{0..5}-*.json`

## 10. Pending / unfinished (recorded as-is, not fabricated)

- `reward-05-mpnn2`: **finished** (5/5 scored).
- `reward-01-iggmB1-threaded`: 5 CDRall candidates never scored (stopped).
- 2 further unique MPNN variants (`m004__m004b__mpnn-006`, `m004__m004a__mpnn-024`) were mined but
  **not submitted** (reward slots saturated; launch cutoff).

## 11. Next steps (highest value first)

1. Submit the 2 remaining mined MPNN variants (`m004__m004b__mpnn-006`, `m004__m004a__mpnn-024`) when a
   reward slot frees.
2. Re-run the 15/15 MPNN design with independent AF3 seeds to confirm the fold is not seed-specific.
3. Investigate `interface_hydrophobicity` deliberately: it is the single recurring blocker in this
   lineage; the winning edit (CDR3 104–108 + CDR2 57) is a concrete, testable hypothesis.
4. Do **not** scale IgGM on this epitope (0/11, ipSAE ≡ 0).
5. If generative diversity is required, try RFantibody / BoltzGen with a protected time window
   (not attempted here).
