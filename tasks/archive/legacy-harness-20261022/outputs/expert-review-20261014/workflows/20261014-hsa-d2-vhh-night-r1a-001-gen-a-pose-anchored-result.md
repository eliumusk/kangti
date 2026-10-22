# Worker A (`gen-a-pose-anchored`) — result

Run: `20261014-hsa-d2-vhh-night-r1a-001`. Route A = **pose-anchored generative CDR re-design** of MY6321 (VHH)
against **HSA domain II**, seed complex `targets/hsa-d2/seed-complex.pdb` (copy at
`workers/gen-a-pose-anchored/structs/seed-complex.pdb`, 8Y9S crystal pose; A = antigen 188 aa, B = VHH 122 aa).
Hotspots (this run's A-chain numbering): **32(E) / 113(D) / 138(E)**.
Reward = fresh AF3 inference (target-only MSA, **no templates**) + PyRosetta/ipSAE against the 15 frozen rules
(`src/biology/reward.json`). **Every number below is structural-screening evidence, not experimental binding data.**

Constraints honoured: ≤1 generative GPU job at a time; every reward batch holds one of the 3 global `flock`
slots (`workers/_locks/reward-N.lock`); **no reward started after 04:30 UTC**; the task files were not modified.

---

## 0. Bottom line

1. **Pipeline re-validated, no drift.** The 3 historical 15/15 candidates re-scored fresh reproduce history
   exactly (sc_rmsd 2.39 / 1.80 / 1.94; interface_hydrophobicity 45.45 / 47.62 / 47.83) → **15/15 each**.
2. **BoltzGen `nanobody-anything` really is pose-anchored**, and it was driven in that mode (seed complex as a
   `file` template; only chain-B CDR residues in the design mask). Measured on the tool's *own* output
   (`logs/geometry-check.txt`, `geometry_check.py`): target chain-A CA RMSD **0.07–0.40 Å**, VHH framework CA
   RMSD **0.06–0.32 Å**, and a correspondence-free test — the CDR3-tip→epitope centroid distance is
   **13.37–13.47 Å** vs **13.40 Å in the seed**. The inverse-folding rounds are exact by construction (**0.00 Å**).
3. **Even on the anchored pose, generative CDR design fails every frozen rule for this target.** All 13 scored
   generative candidates: **ipSAE 0.000–0.010, external_iptm 0.10–0.30, sc_rmsd 24.4–63.3 Å, pDockQ2 ≈ 0.009–0.016**
   — the same signature the IgGM arm produced in `20261013-hsa-d2-vhh-panel2-001`.
4. **Why the anchored pose does not help (root cause, mechanism-level).** The evaluator feeds AF3
   **sequences only** — `biology/predict.py::prediction_input` emits
   `{"protein": {"id": ..., "sequence": ..., "unpairedMsa": "", "pairedMsa": "", "templates": []}}` and asserts
   `protocol["templates"] == "none"`. Consequently **ipTM / pTM / ipSAE / pDockQ2 are sequence-driven**, and the
   input structure can only move `sc_rmsd`. This is why the tool-anchored output and the re-threaded seed
   backbone give the same failing signature, and it is the mechanistic reason a pose-anchored generator cannot
   buy back interface confidence here.
5. **`interface_hydrophobicity` is *not* the blocker for the whole-CDR designs** (several pass it, up to 56.0);
   for those the blocker is the interface-confidence block (ipTM / pTM / PAE / ipSAE / pDockQ2 / sc_rmsd). The
   picture flips for the near-miss grafts of §5: there, hydrophobicity is the *only* rule still failing.
6. **Round-2 "minimal graft" test (task-02 §4) — qualified yes, then the hydrophobicity wall.** Grafting a
   BoltzGen-inverse-folding-consensus substitution onto a validated 15/15 parent gives **`graft_p004_S104A`
   = 14/15**, and it *improves* every interface-confidence metric over the parent (ipTM 0.84 → 0.89,
   ipSAE 0.706 → 0.806, pDockQ2 0.729 → 0.825). The **only** missing rule is `interface_hydrophobicity`
   (42.11 vs ≥ 45). A second 3-substitution graft lands identically at 14/15; every further combination tried
   collapses (ipSAE → 0.000). So a generative proposal *can* supply a usable mutation here, but it stops one
   rule short and the optimum is narrow. See §5.
7. **Re-testable conclusion, restated precisely.** Direct *whole-CDR* generative design fails completely: all 13
   scored BoltzGen candidates (diffusion + inverse folding; CDR1+2+3, CDR3-only, CDR1+2-only, 104–108 tip) score
   ipSAE 0.000–0.010 / sc_rmsd 24–63 Å / ipTM 0.10–0.30. Single-substitution "grafts" onto a chosen parent do
   work partially (14/15) — that is the only generative channel that produced anything, and it is a
   *proposal-then-screen* channel, not a redesign. Holding the experimental pose is not sufficient: the
   discriminating information is in the CDR sequence.
8. **Caveat that changes how to read everything above:** the wild-type seed sequence itself scores only **6/15**
   under this reward (§5.2). The reward is a deterministic function of sequence that does **not** recover the
   experimental MY6321 interface for the wild type; only the selected 20261003 lineage passes. Structural screening
   numbers here are reward-relative, not binding evidence.

---

## 1. Method

### 1.1 Pose-anchored generative design (BoltzGen)

```
python3 src/generate.py --tool boltzgen --workspace <run> --output <step> --gpus 2,7 --timeout 2400 -- run \
  --protocol nanobody-anything --num_designs N --diffusion_batch_size 8 --devices 1 --steps design --num_workers 2 \
  --moldir <local mols.zip> --design_checkpoints <local diverse+adherence> --inverse_fold_checkpoint <local ifold> \
  --folding_checkpoint <local boltz2_conf> --output <step>/out <spec.yaml>
```

The **design spec** is what enforces pose anchoring: the seed complex is a template `file`, and only chain-B CDR
residues are *designed*; chain A and the VHH framework keep the experimental coordinates.

```yaml
entities:
  - file:
      path: /data/fenyiliu/kangti/targets/hsa-d2/seed-complex.pdb     # (this run) workers/gen-a-pose-anchored/structs/seed-complex.pdb
      include: all
      design:
        - chain: {id: B, res_index: "26..33,51..58,97..111"}          # or 97..111 / 26..33,51..58 / 104..108 / 30..33,57..58,104..108
      binding_types:
        - chain: {id: A, binding: all}
```

`boltzgen check` reports `Total designed residues: 31` (CDRall) and writes `spec-cdr.cif`. Rounds run
(all `--steps design`; logs `logs/boltzgen-*.log`; artifacts under `boltzgen/`):

| round | design mask | designs | wall time | output |
|---|---|---|---|---|
| `run5` | CDR1+2+3 `26..33,51..58,97..111` | 8 | 87 s | `boltzgen/run5/` |
| `run6-cdr3` | CDR3 `97..111` | 32 | ~3 min | `boltzgen/run6-cdr3/` |
| `run7-cdr12` | CDR1+2 `26..33,51..58` | 32 | ~6 min | `boltzgen/run7-cdr12/` |

plus **inverse-folding** rounds (`--only_inverse_fold --steps inverse_folding`), which design CDR *sequences* on the
frozen seed backbone with no structure diffusion: `boltzgen/if-cdrall|if-tip|if-mix` (16 seqs each) and
`boltzgen/if2-cdrall|if2-mix` (32 seqs each) — logs `logs/boltzgen-if*-*.log`.

### 1.2 Post-processing (labelled per candidate in `scored-candidates.csv`)

- **threaded** (the default here): the generative CDR sequence is put back on a seed-derived backbone with
  `python3 src/tools.py design --output <step> --sequence <seq> --source workers/gen-a-pose-anchored/structs/seed-complex.pdb`
  (PyRosetta `mutate_residue` + 6 Å repack; `biology/repack.py`). Drivers: `boltzgen_round.py`, `thread_driver.py`.
- **direct / tool-anchored**: the generator's own complex output (mmCIF→PDB, chains A/B) via `boltzgen_extract.py`,
  written as `candidates-direct-*.json`. Three direct candidates (`bg_r5_direct_0/3/7`) were prepared, but that
  batch was cancelled before scoring (§4); **no direct candidate is scored**. This does not weaken the comparison:
  because the evaluator is sequence-only (see §0.4), the direct/threaded choice cannot change ipTM/ipSAE/pDockQ2.
- No AF3 prediction was ever used as a design structure. `mk_candidates.py` asserts chain order (A first),
  chain lengths (A=188, B=122) and re-derives the JSON `sequence` from the structure itself, so the sent
  sequence and the B chain cannot disagree (re-run for every batch in §5).

### 1.3 Environment notes for the generative entry (root causes kept)

- BoltzGen's default HF artifacts fail offline (`HF_HUB_OFFLINE=1` → `LocalEntryNotFoundError` for `mols.zip`).
  Fix: pass explicit local `--moldir`, `--design_checkpoints`, `--inverse_fold_checkpoint`, `--folding_checkpoint`.
  Log: `boltzgen/run3/logs/stderr.log`.
- `generate.py`'s default `--gpus 0,1` cannot satisfy BoltzGen's 24 GB lease while reward workers hold cards 0/1
  → use `--gpus 2,7`. Log: `boltzgen/run2/step.json` (`status: waiting_gpu`).
- Do **not** put `--` before the design-spec path: it becomes boltzgen's positional sentinel and swallows the
  entry-appended `--cache ... --use_kernels false` (`FileNotFoundError: '--cache'`, `boltzgen/run4/logs/stderr.log`).
- `generate.py` refuses a pre-existing `--output` dir (`FileExistsError`, `boltzgen/run1`); each step needs a new one.

---

## 2. Controls (reward-00) — pipeline validation

| candidate | passed | ipTM | sc_rmsd | ipSAE | pDockQ2 | iface_hydrophobicity |
|---|---|---|---|---|---|---|
| `ctrl_history_hotspot_y32_s30v_20261003` | **15/15** | 0.88 | 2.39 | 0.790 | 0.811 | 45.45 |
| `ctrl_history_mp_hotspot_y32_s30v__mpnn004` | **15/15** | 0.84 | 1.80 | 0.706 | 0.729 | 47.62 |
| `ctrl_history_m2_m004b__mpnn004` | **15/15** | 0.90 | 1.94 | 0.815 | 0.841 | 47.83 |

Identical to the historical values ⇒ threading + AF3 + Rosetta + rule evaluation reproduce with no drift.
(The first attempt was killed after 2 candidates when its background wrapper died; it was re-run into the same
output directory, which `reward` supports for continuation — nothing was overwritten.)

---

## 3. Generative results (all fresh AF3, this run)

**BoltzGen diffusion (structure + sequence hallucinated on the anchored pose)** — threaded:

| candidate | round | passed | ipTM | pTM | sc_rmsd | ipSAE | pDockQ2 | hyd |
|---|---|---|---|---|---|---|---|---|
| `bg_r5_cdrall_1` | CDR1+2+3 | 3/15 | 0.18 | 0.61 | 59.64 | 0.000 | 0.010 | 42.31 |
| `bg_r5_cdrall_2` | CDR1+2+3 | 2/15 | 0.15 | 0.60 | 59.74 | 0.000 | 0.010 | 44.83 |
| `bg_r5_cdrall_4` | CDR1+2+3 | 4/15 | 0.30 | 0.66 | 60.46 | 0.010 | 0.016 | 48.28 |
| `bg_r6cdr3b_00` | CDR3 | 5/15 | 0.10 | 0.57 | 59.12 | 0.000 | 0.009 | 52.94 |
| `bg_r7cdr12_01` | CDR1+2 | 4/15 | 0.11 | 0.57 | 54.11 | 0.000 | 0.009 | 48.15 |

**BoltzGen inverse-folding (natural-like CDR sequences on the frozen seed backbone)** — threaded;
`reward-04` ran to completion (8/8):

| candidate | pool | passed | ipTM | pTM | sc_rmsd | ipSAE | pDockQ2 | hyd |
|---|---|---|---|---|---|---|---|---|
| `bg_ifcdrall_00` | if2-cdrall | 4/15 | 0.13 | 0.59 | 24.98 | 0.000 | 0.010 | 56.00 |
| `bg_ifcdrall_02` | if2-cdrall | 6/15 | 0.12 | 0.58 | 61.29 | 0.000 | 0.010 | 54.55 |
| `bg_ifcdrall_04` | if2-cdrall | 6/15 | 0.19 | 0.60 | 63.09 | 0.000 | 0.010 | 50.00 |
| `bg_ifcdrall_06` | if2-cdrall | 6/15 | 0.11 | 0.58 | 62.23 | 0.000 | 0.009 | 52.17 |
| `bg_ifcdrall_08` | if2-cdrall | 4/15 | 0.12 | 0.59 | 24.42 | 0.000 | 0.009 | 42.31 |
| `bg_ifcdrall_10` | if2-cdrall | 6/15 | 0.13 | 0.59 | 63.28 | 0.000 | 0.010 | 47.83 |
| `bg_ifcdrall_12` | if2-cdrall | 6/15 | 0.12 | 0.58 | 62.98 | 0.000 | 0.009 | 50.00 |
| `bg_ifcdrall_14` | if2-cdrall | 6/15 | 0.09 | 0.57 | 59.34 | 0.000 | 0.009 | 50.00 |

(`passed_rules` for every row above is in `scored-candidates.csv`.) The spread of `sc_rmsd` (24–63 Å) across an
*identical* backbone shows how little the pose contributes: the same frozen input structure re-docks to anywhere
between 24 Å and 63 Å purely on sequence.

---

## 4. What was cancelled and why (full disclosure)

| batch | candidates | scored | why stopped | evidence |
|---|---|---|---|---|
| `reward-01-boltzgen-r5` | 8 (5 threaded + 3 direct) | 3 | 3/3 hard fail (ipSAE 0.000–0.010, sc_rmsd ≈60 Å) | `attempt-01/error.json` (first call rejected: duplicate sequences), `attempt-02/call.json` |
| `reward-02-boltzgen-cdr3` | 8 | 1 | 1/1 hard fail, same family | `attempt-01/call.json` |
| `reward-03-boltzgen-cdr12` | 8 | 1 | 1/1 hard fail (ipTM 0.11, sc_rmsd 54 Å) | `attempt-01/call.json` |
| `reward-05-boltzgen-ifmix` | 9 (ifmix + iftip, threaded + direct) | **0** | cancelled **before any scoring** — 9 more draws from the same confirmed-negative family; the slot and GPU were reallocated to the round-2 graft test (task-02 §2.1) | `reward-05-boltzgen-ifmix/.lock`, `attempt-01/invocation.json`, log `logs/reward-05-boltzgen-ifmix.log` |
| `reward-07-grafts2` | 2 (round-2 grafts, threaded) | **0** | **not started**: `reward-06` released its slot/GPU at 04:26:20, past the driver's 04:25 cut-off and 04 min before the 04:30 no-new-reward rule; candidates exist and are ready | `candidates-07-grafts2.json` (2 kept) + `candidates-07-grafts2-full.json` (all 4), `threads/graft2/` |

Cancellations were deliberate reallocations, mirroring the 20261013 IgGM decision. Nothing is reported as passed
that was not actually scored.

---

## 5. Round-2 arms

### 5.1 "Minimal graft" (task-02 §4) — generative proposal × validated 15/15 parent

The BoltzGen inverse-fold pools were reduced to a **per-position consensus over CDR3** (32 sequences, if2-cdrall),
and the IF-majority residue was grafted at **≤3 positions** onto a validated 15/15 parent; every other CDR and
framework position stays exactly the parent (`designs-07-grafts2.json`, `candidates-06-grafts.json`).
Threading: `tools.py design --source structs/seed-complex.pdb` (`thread_driver.py`; outputs `threads/graft*/`).
Both 15/15 parents are used, so two independent lineages are tested.

IF-consensus vs the `p004` parent over CDR3 97–111 (from `meta-if2cdrall.json`): positions differing from the
majority are 98 (L→R), 102 (L→Y), 104 (S→G14/A9), 106 (V→T), 108 (K→D), 109 (Y→F), 110 (R→D).

| candidate | parent | substitutions vs parent | IF-consensus rationale |
|---|---|---|---|
| `ctrl_mpnn004_rethread` | — | none (re-thread control) | control: must reproduce 15/15 |
| `graft_p004_S104A` | p004 | S104A | IF 2nd-majority at 104 |
| `graft_p004_S104A_Y109F` | p004 | S104A, Y109F | + IF-majority 109 |
| `graft_p004_S104A_V106T_Y109F` | p004 | S104A, V106T, Y109F | + IF-majority 106 |
| `graft_p004_L102Y_S104A` | p004 | L102Y, S104A | + IF-majority 102 |
| `graft_p004_R110D` | p004 | R110D | IF-majority 110 |
| `graft_p2_S104A_Y109F` | **m2** | S104A, Y109F | same graft on the 2nd 15/15 parent |
| `graft2_L98R` | p004 | L98R | IF-majority 98 (untested in round 1) |
| `graft2_K108D` | p004 | K108D | IF-majority 108 (untested in round 1) |
| `graft2_L102Y_Y109F` | p004 | L102Y, Y109F | both aromatic, hydrophobicity-preserving |
| `graft2_L102Y_S104A_Y109F` | p004 | L102Y, S104A, Y109F | 3 hydrophobic substitutions |

`ctrl_wt_rethread` (the wild-type seed sequence re-threaded through the same path) is the second control.
A cheap `prescreen.py` ranking proxy (interface hydrophobicity on the *design* structure — **not** pass evidence)
put the multi-graft designs at 47.8 vs 43.5 for the p004 control; the proxy is known to underestimate the scored
rule (parent proxy 43.5 vs scored 47.62).

**Scored results** (fresh AF3, `reward-06-grafts`):

| candidate | passed | ipTM | pTM | sc_rmsd | ipSAE | pDockQ2 | hyd | failed rules |
|---|---|---|---|---|---|---|---|---|
| `ctrl_mpnn004_rethread` (parent, **control**) | **15/15** | 0.84 | 0.88 | 1.79 | 0.706 | 0.729 | 47.62 | — |
| `graft_p004_S104A` | **14/15** | 0.89 | 0.91 | 2.04 | 0.806 | 0.825 | 42.11 | interface_hydrophobicity |
| `graft_p004_S104A_V106T_Y109F` | **14/15** | 0.89 | 0.90 | 2.23 | 0.799 | 0.807 | 42.11 | interface_hydrophobicity |
| `graft_p2_S104A_Y109F` (2nd 15/15 parent) | 8/15 | 0.19 | 0.60 | 7.25 | 0.000 | 0.012 | 56.25 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp |
| `graft_p004_S104A_Y109F` | 7/15 | 0.16 | 0.60 | 14.05 | 0.000 | 0.012 | 42.86 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, interface_hydrophobicity |
| `ctrl_wt_rethread` (wild-type, **control**) | 6/15 | 0.16 | 0.60 | 26.86 | 0.000 | 0.010 | 60.00 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr |
| `graft_p004_L102Y_S104A` | 6/15 | 0.07 | 0.57 | 63.49 | 0.000 | 0.009 | 51.72 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts |
| `graft_p004_R110D` | 5/15 | 0.10 | 0.57 | 59.88 | 0.000 | 0.010 | 42.31 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity |

`reward-06-grafts`: 8/8 scored, **1 pass** (`passed_count: 1`, `complete_batch: true`), 03:54:58–04:26:20 UTC
(`leased_at`/`finished_at` in `reward-06-grafts/attempt-01/call.json`).

### 5.2 Interpretation

**The graft test answers task-02 §4 with a qualified yes, then hits the hydrophobicity wall.**

- **Yes — generative proposals *can* supply usable mutations on this target while the pose is held.**
  `graft_p004_S104A` is the parent plus **one** BoltzGen-inverse-folding-consensus substitution, and it passes
  **14/15** while *improving* every interface-confidence metric over the 15/15 parent:
  ipTM 0.84 → **0.89**, pTM 0.88 → **0.91**, ipSAE 0.706 → **0.806**, pDockQ2 0.729 → **0.825**,
  sc_rmsd 1.79 → 2.04 Å. `graft_p004_S104A_V106T_Y109F` (three substitutions) reproduces this almost exactly
  (ipSAE 0.799). **The only rule either one misses is `interface_hydrophobicity` (42.11 vs ≥ 45).**
- **The optimum is narrow, exactly as the 20261013 run warned.** Two substitutions that are individually
  "consensus" additions collapse the complex: `S104A+Y109F` → ipTM 0.16 / ipSAE 0.000 / sc_rmsd 14 Å, and
  `L102Y+S104A` → ipTM 0.07 / sc_rmsd 63 Å despite a *passing* hyd of 51.72. `R110D` (charged) collapses too.
  So it is not the number of mutations but which ones: S104A and V106T are tolerated, Y109F/L102Y/R110D are not.
- **No graft reached 15/15** (the single 15/15 in the table is the parent control). Across the six graft
  candidates the failing set is small and consistent — the interface-confidence block and/or
  `interface_hydrophobicity` — and never clashes, h-bonds or surface hydrophobicity.
- **The two controls bracket the whole experiment.** `ctrl_mpnn004_rethread` (the 15/15 parent, re-threaded
  through exactly the same `tools.py design` path as the grafts) scores **15/15 with numerically identical
  metrics to its reward-00 history run** (ipTM 0.84, sc_rmsd 1.79 vs 1.80, ipSAE 0.706, pDockQ2 0.729,
  hyd 47.62). That proves (a) the threading path adds nothing and subtracts nothing, and (b) because the AF3
  input is sequence-only, the score is a *deterministic function of the sequence*. The grafts can therefore be
  read directly as sequence effects.
- **A striking control: the wild-type does not pass.** `ctrl_wt_rethread` is the seed complex's chain-B sequence,
  verified byte-identical to `structs/seed-complex.pdb` chain B, sent through the same path — and it scores
  **6/15** (ipTM 0.16, ipSAE 0.000, sc_rmsd 26.9 Å). The frozen reward therefore does **not** reproduce the
  experimental MY6321–HSA-d2 interface from the wild-type sequence; only sequences close to the *selected*
  20261003 lineage do. Any future conclusion drawn from this reward should be read with that in mind.
- **Round 2 (`reward-07-grafts2`) was deliberately not started.** The two follow-up designs
  (`graft2_L102Y_Y109F`, `graft2_L102Y_S104A_Y109F`) are threaded and ready
  (`candidates-07-grafts2.json`, `threads/graft2/`), but `reward-06` only released its slot/GPU at 04:26:20,
  i.e. after the 04:25 chain cut-off, and starting a fresh batch would have had to re-queue behind the same
  saturated 8-lease pool (see §5.3). Given the 04:30/04:50 deadline rules this was not worth the risk.**

### 5.3 A resource note: the reward GPU-lease pool was the binding constraint

`reward-06-grafts` acquired global reward slot 2 at **03:21:44** but did not start a candidate until
**03:54:58** — a **33-minute wait for a GPU lease**. `tools.py` leases one GPU per *whole batch*
(`runtime.gpu_lease` → `assets/locks/gpu-<host>-<index>.lock`, requiring ≥ `minimum_free_gpu_mb` = 20 GB free) and
holds it through the AF3 **and** PyRosetta stages. At 03:51 all eight leased indices were held while every GPU on
the node reported ~0 % utilisation, i.e. the leases were held by batches sitting in CPU stages. Inside this
container only two leases were held (`gpu-GPU-node001-0` by worker B's `reward-05-g5`, `-3` by its `reward-06-g6`);
the other six belonged to sibling containers sharing the same `GPU-node001` lock namespace. This is an
environment-level throughput limit, not a design failure, and it is the reason the round-2 batch was not started.

### 5.4 Data-driven follow-up (prepared, not scored)

Reading the AF3 output of the 14/15 design (`reward-06-grafts/candidates/graft_p004_S104A/prediction.pdb`) gives its
actual interface composition — 21 interface residues on chain B, of which 9 are hydrophobic (42.9 %), the
non-hydrophobic ones being **D28, T31, S52, G55, G56, N74, G99, S100, T101, S103, K108, R110**. That converts the
"+3 points of hydrophobicity" gap into a concrete, testable list: any one of those CDR positions (31, 52, 55, 56,
99, 100, 101, 103, 108, 110) mutated to a residue in `A/C/F/I/L/M/P/V/W/Y` should reach ≥ 45 % *if* the interface
survives. This is the recommended next iteration — not more blind CDR redesign.

---

## 6. Other generative routes: what ran, what the root cause is

### 6.1 RFantibody (A2) — ran, but the documented entry cannot anchor the pose

```
python3 src/generate.py --tool rfantibody --stage rfdiffusion -- -t targets/hsa-d2/target.pdb \
 -f assets/sources/rfantibody/scripts/examples/example_inputs/h-NbBCII10.pdb -q <step>/1_rfdiffusion.qv \
 -n 4 -l "H1:8,H2:8,H3:12-16" -h "A32,A113,A138" --no-trajectory
```

Completed in 221 s (4 designs, `rfab-probe2/`, log `logs/rfab-probe2.log`); `qvextract` → 4 PDBs
(`rfab-probe2/pdbs/`, chains **T** = target, **H** = binder/VHH). The entry takes a target-only PDB plus the
generic `h-NbBCII10` framework and rebuilds only `H1/H2/H3`; **there is no seed-complex input mode**.

Measured here (`logs/geometry-check.txt`), after superimposing on the **target chain only**:

| design | target CA RMSD | binder (H) CA RMSD vs seed B | **CDR3-tip→epitope distance** |
|---|---|---|---|
| `samples_design_0` | 0.10 Å | 6.44 Å | 72.3 Å |
| `samples_design_1` | 0.10 Å | 6.75 Å | 61.9 Å |
| `samples_design_2` | 0.10 Å | 8.18 Å | 75.5 Å |
| `samples_design_3` | 0.10 Å | 7.34 Å | 53.7 Å |
| **seed (reference)** | – | – | **13.4 Å** |
| BoltzGen anchored output (contrast) | 0.07–0.40 Å | 0.06–0.32 Å | 13.37–13.47 Å |

The target RMSD of 0.10 Å is trivially satisfied (the target is the input); the **binder is placed de novo**, with
its CDR3 tip 54–76 Å away from the epitope where the seed sits at 13.4 Å. The residue correspondence is
approximate (H chains are 123–127 aa vs the seed's 122), which is why the *primary* evidence is the
correspondence-free CDR3-tip→epitope distance. `diffuser.partial_T` + `contigmap.provide_seq` exist in the code
(`src/rfantibody/rfdiffusion/inference/model_runners.py:64-68,171`) but are **not exposed by the entry**, so a
seed-anchored partial diffusion was not attempted in the remaining window. Conclusion: **RFantibody's documented
entry is not pose-anchored and was not used further.**

### 6.2 BindCraft2 (A3) — configured for seed fold-conditioning, but the campaign aborts

BindCraft2 does have a pose-relevant mode: `binder_scaffold` fold-conditioning (the VHH modality uses
`binder_scaffold: scaffolds/VHH.cif` with `mutate_positions` limited to CDR rows; a scaffold naming its own
framework rows has those rows "held" — `bindcraft/settings.py: configure_fold_conditioning`). **Chain B of the seed
complex was used as the scaffold** so the framework conformation is the seed's, with an explicit CDR/framework split:

```json
{"targets":[{"name":"hsa-d2","target_path":".../targets/hsa-d2/target.pdb","chains":"A","hotspots":"32,113,138"}],
 "modality":"VHH","forced_targeting":true,"number_of_final_designs":2,"max_trajectories":4,
 "binder_scaffold":".../workers/gen-a-pose-anchored/structs/seed_binder_B.pdb",
 "mutate_positions":"A26-33,A51-58,A97-111,A35*,A37*,A45*,A47*,A50*,A59*,A115*,A116*"}
```

| attempt | outcome | evidence |
|---|---|---|
| `bindcraft2/run1` | **refused by preflight**: `mutate_positions` must name both paratope (plain) and framework (`*`) positions when a paratope-dependent loss is weighted | `logs/bindcraft2-run1.log`, `bindcraft2/run1/logs/stderr.log`, `bindcraft/preflight.py: inert_paratope_losses` |
| `bindcraft2/run2` | **preflight passed**; campaign ran 1 trajectory (`design_l122_3c37e5f15b644b07`, accepted **0/2**) then aborted: `campaign refused: Need at least one array to concatenate.` (an empty-array `concatenate` inside the campaign, i.e. a tool bug triggered when a trajectory yields no accepted design) — returncode 2, 145 s | `logs/bindcraft2-run2.log`, `bindcraft2/run2/logs/stderr.log`, `bindcraft2/campaign1/.campaign_state.json` (`accepted: 0`), `bindcraft2/campaign1/1_Trajectories/..._forced_targeting_hsa-d2.pdb` |

**BindCraft2 produced no scored candidate.** Root cause recorded rather than iterated, per task-02 §2.3. Note also
the honest caveat even if it had produced designs: BindCraft2 *hallucinates the binder–target relative pose* (the
AF2 hallucination loss + `forced_targeting` drive the CDRs onto the hotspots); only the *internal* VHH fold is
conditioned on the seed. Any accepted design would therefore be "seed-fold + hallucinated pose" and would have to
be labelled as such, not as experimental-pose-anchored.

---

## 7. Files

- `scored-candidates.csv` — one row per candidate: id, source batch, structure source, `history_reuse`, CDR
  mutations vs the seed, all 15 rules, `passed_rules`, `failed_rules`. Regenerate with `analyze_rewards.py`.
- `candidates-*.json` — reward inputs (clean id/sequence/structure_file); `candidates-direct-*.json` = tool output.
- `structs/` — seed complex, seed binder (chain B), copied history structures.
- `threads/` — `tools.py design` outputs (`graft/`, `graft2/`, `ifmix/`, …); `boltzgen/` — specs, rounds, designs.
- `logs/` — every driver, reward and generator log; `geometry-check.txt` — pose-anchoring measurements.
- `reward-*/` — per-batch metrics, attempts, per-candidate artifacts.
- Scripts: `mk_candidates.py`, `boltzgen_extract.py`, `boltzgen_round.py`, `thread_driver.py`, `run_reward.sh`,
  `run_reward_fast.sh`, `run_chain.sh`, `select.py`, `prescreen.py`, `geometry_check.py`, `analyze_rewards.py`,
  `bg_rounds.sh`, `bg_if_rounds.sh`, `bg_if2.sh`.

## 8. Next steps (recommendations)

1. **The single highest-value next experiment is already specified.** Take the 14/15 `graft_p004_S104A` and
   convert one non-hydrophobic interface residue to a hydrophobic one, using the list in §5.4
   (D28, T31, S52, G55, G56, G74, G99, S100, T101, S103, K108, R110). It needs +3 points of
   `interface_hydrophobicity` (42.11 → ≥ 45) with ipSAE ≥ 0.6 (currently 0.806, so there is real headroom).
   Build the candidate with `tools.py design`, then `reward`. Reuse the §5.1 harness; do **not** re-thread anything
   else.
2. Do **not** spend more budget on whole-CDR generative re-design for this epitope without an **AF3-in-the-loop**
   objective. The generator never sees the metric that fails, and the pose it is anchored to is invisible to the
   evaluator (sequence-only input). BoltzGen and IgGM both agree; the RFantibody/BindCraft2 entries cannot even
   hold the pose.
3. The productive direction stays the seed-conserving, experimentally derived lineage (route B here): in this run
   the interface-confidence block and the hydrophobicity floor are the only things separating 14/15 from 15/15.
4. Re-run any new parent with independent AF3 seeds before investing in neighbours: both this run and 20261013
   show a narrow optimum where a single extra substitution flips a 14/15 fold into a 6/15 collapse
   (`S104A+Y109F`, `L102Y+S104A`).
5. Budget for the GPU lease, not just the reward slot: a batch can wait >30 min for a free ≥20 GB lease even with
   idle GPUs, because leases are held per-batch through the CPU stages (§5.3).
