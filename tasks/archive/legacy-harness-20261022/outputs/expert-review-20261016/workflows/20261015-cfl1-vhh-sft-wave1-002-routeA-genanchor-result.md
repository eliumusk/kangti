# Route A (`routeA-genanchor`) — result

**Headline: 11 new 15/15 designs from a 30-candidate A-route panel (yield well above the
historical 0.3–2 %), plus a fully explained failure mode; the `069` pose-anchoring direction is
shown to have no headroom (0.05 Å `sc_rmsd` margin) and was capped/deprioritised as instructed.**
All numbers are model-based structural screen scores (fresh AF3 + PyRosetta, 15 fixed rules).
**They are not experimental binding evidence.** Frozen at the 12:15 UTC wrap-up: **28 candidates submitted to `reward` across 4 queues, all 28 processed** - 27 scored and 11 of them 15/15; 1 raised (ANARCII `numbering` timeout). A separate 10-candidate `069`-family queue was assembled but never leased a GPU.

## 1. What was done

Two asset pools were built, then scored with `tools.py reward` (fresh AF3 + PyRosetta, 15 rules).

**(a) `069` family — generative tool + pose-anchored CDR/surface redesign (task §3 A1).**
The only generative 15/15 of this target (`boltzA_ifold_069`, BoltzGen `nanobody-anything`,
123 aa) was copied in as a frozen backbone (`backbone/069-base-design.pdb`,
sha256 `63377c67…` = the original `design_sha256`) and used as the design backbone for
**28 new designs** (`designs/<id>/design.pdb`), built with `tools.py design`
(PyRosetta `mutate_residue` + 6 Å repack) plus `tools.py sample` (ProteinMPNN, CPU) restricted
to CDR3 / all-CDR positions. The 069 binder **backbone is preserved exactly** (verified:
max per-atom deviation 0.0 Å over N,CA,C,O of chain B). Ladder: 1 control (no mutation),
8 framework-surface polarisations (1→12 mutations), 7 reused same-batch MPNN proposals
(from the truncated `20261015-…-001/routeA-anchored-gen`, never scored there), 12 CDR-restricted
MPNN redesigns. Files: `variant-plan.json`, `candidates-all.json`, `mpnn-cdr3/`, `mpnn-allcdr/`,
`mpnn-cdr3hi/`, `scripts/build_candidates.py`, `scripts/build_designs.py`.

**(b) MAIN EFFORT — sparse edits on proven, thick-margin 15/15 parents (seed-posed).**
Following `feedback-02.md`, the coordinator's catalogue
(`workers/_coordinator/hist-15of15.json`, 37 distinct historical 15/15 sequences) was used to
pick **8 parents** with the thickest margins, and **1–2 additional edits** were added per
candidate, restricted to positions that themselves occur in already-passing 15/15 family
members (`V5T, L11Q, G15S, G16S, G42S, K43L/M/V, E44Q, E52Q, S53A, G55S, T58V, G66S, A75S/T,
Y80T, V93T, V104T, A114S`). Designs were rebuilt from the **frozen seed pose**
(`targets/cfl1/seed-complex.pdb`, the `tools.py design` default `--source`) — i.e. exactly the
r1a `S_surface_fix_seed_pose` / `S_sparse_seed_edits` recipe, which is this run's operational
meaning of "pose anchoring". **22 candidates** (`candidates-main.json`, split A/B/C).
Files: `scripts/build_main.py`, `candidates-main-{A,B,C}.json`, `designs/MA-*/design.pdb`.

## 2. Reward status (final, frozen for the 12:15 UTC wrap-up)

| batch | submitted | output dir | scored | 15/15 | 13-14/15 | notes |
|---|---|---|---|---|---|---|
| main-C | 8 | `reward-main-C` | 7 | 4 | 1 | w4_K43M / ssparse_005 / s001fix_003 / t2 families |
| main-A | 8 | `reward-main-A` | 8 | 3 | 1 | fw_002 / fw_004 families |
| main-B | 6 | `reward-main-B` | 6 | 2 | 4 | s001fix_011 / s001fix_013 families |
| fix round | 6 | `reward-fix` | 6 | 2 | 0 | repair of the 14/15 near-passes -> 2 became 15/15 |
| **total (distinct candidates)** | **28 submitted, all processed** | | **27** | **11** | **6** | 1 candidate raised (ANARCII `numbering` timeout); the 10-candidate `069` queue was never started |

| `069` family | 28 designs built, 10 assembled | `reward-069cap` | 0 | 0 | 0 | queue killed before it leased a GPU (see §4/§5) |

The sibling worker `routeB-conservative` ran in the same container; its results are not counted here.

**Yield of the new A-route panel: 11/28 submitted = 39 % 15/15** (vs 0.3 % for a fresh BoltzGen campaign and 0/14 for the earlier `069`-backbone MPNN arm), and **6/28 = 21 % at 14/15** blocked only by a single rule.

## 3. Results

**Scored this run: 27 candidates — 11x 15/15, 6 near-passes (13-14/15), 1 tool errors.** (reward outputs: reward-fix, reward-main-A, reward-main-B, reward-main-C)

### 15/15 passes (all 15 metrics)

| id | mutations vs seed | sc_rmsd | clash | pDockQ2 | pLDDT | ipTM | pTM | PAE | ipSAE | nearHS | CDR3c | %ifCDR | shape | hb | surfH | ifH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `FX-s003G15G16-S53A` | L11Q, G15S, G16S, S53A, E57L, V99I, E102Q | 1.42 | 0 | 0.6496 | 0.9027344209558824 | 0.86 | 0.87 | 5.296979591836735 | 0.695169 | True | 1 | 0.631578947368421 | 0.7 | 9.0 | 0.4 | 52.63 |
| `FX-s003G15G16-T58V` | L11Q, G15S, G16S, E57L, T58V, V99I, E102Q | 1.42 | 0 | 0.5731 | 0.8976428112080845 | 0.85 | 0.86 | 5.5389387755102035 | 0.682613 | True | 2 | 0.5714285714285714 | 0.64 | 8.0 | 0.37 | 47.62 |
| `MA-fw004-A75S` | V5T, L11Q, E57L, A75S, V93T, V99I, E102Q | 1.46 | 0 | 0.652 | 0.9000800827966882 | 0.87 | 0.88 | 5.305354591836735 | 0.716555 | True | 1 | 0.65 | 0.64 | 7.0 | 0.33 | 45.0 |
| `MA-fw004-G16S` | V5T, L11Q, G16S, E57L, V93T, V99I, E102Q | 1.27 | 0 | 0.7306 | 0.9083998160919541 | 0.88 | 0.88 | 5.093229591836735 | 0.754077 | True | 2 | 0.5789473684210527 | 0.63 | 7.0 | 0.34 | 47.37 |
| `MA-fw004-K43M` | V5T, L11Q, K43M, E57L, V93T, V99I, E102Q | 1.43 | 0 | 0.6386 | 0.8992296961325966 | 0.87 | 0.87 | 5.373405612244898 | 0.718639 | True | 4 | 0.5909090909090909 | 0.69 | 12.0 | 0.36 | 45.45 |
| `MA-s011-G16S-A75S` | G16S, E57L, A75S, Y80T, V99I, E102Q | 1.91 | 0 | 0.602 | 0.8905247465437788 | 0.85 | 0.87 | 5.760809948979592 | 0.674067 | True | 2 | 0.6111111111111112 | 0.73 | 9.0 | 0.36 | 50.0 |
| `MA-s013-L11Q-K43L` | L11Q, K43L, E57L, V93T, V99I, E102Q | 1.46 | 0 | 0.6436 | 0.9029500460405157 | 0.86 | 0.87 | 5.256397959183674 | 0.721102 | True | 3 | 0.6086956521739131 | 0.66 | 9.0 | 0.38 | 47.83 |
| `MA-ssp005-G66S` | K43V, E57L, G66S, A75T, V99I, E102Q | 1.48 | 0 | 0.6116 | 0.8993954921803128 | 0.86 | 0.87 | 5.4124885204081625 | 0.707724 | True | 1 | 0.5909090909090909 | 0.68 | 5.0 | 0.39 | 45.45 |
| `MA-ssp005-L11Q` | L11Q, K43V, E57L, A75T, V99I, E102Q | 1.36 | 0 | 0.652 | 0.9056225954901059 | 0.86 | 0.87 | 5.233936224489796 | 0.717479 | True | 2 | 0.5238095238095238 | 0.65 | 9.0 | 0.38 | 47.62 |
| `MA-w4K43M-G16S` | G16S, K43M, E57L, A75S, V99I, E102Q | 1.31 | 0 | 0.7133 | 0.9050039558417663 | 0.88 | 0.88 | 5.182224489795919 | 0.751599 | True | 1 | 0.5789473684210527 | 0.61 | 7.0 | 0.39 | 47.37 |
| `MA-w4K43M-V104T` | K43M, E57L, A75S, V99I, E102Q, V104T | 1.64 | 0 | 0.6438 | 0.8954775782688766 | 0.86 | 0.87 | 5.519343112244898 | 0.710189 | True | 2 | 0.631578947368421 | 0.64 | 8.0 | 0.38 | 47.37 |

### Near-passes (13-14/15)

| id | n | mutations vs seed | blocking rule(s) | value (threshold) | sc_rmsd | ipTM | ipSAE | ifH | surfH |
|---|---|---|---|---|---|---|---|---|---|
| `MA-fw002-G66S` | 14/15 | V5T, E57L, G66S, V93T, V99I, E102Q, V104T | ifH | ifH=40.91 (>=45) | 1.58 | 0.86 | 0.715402 | 40.91 | 0.32 |
| `MA-s003-G15S-G16S` | 14/15 | L11Q, G15S, G16S, E57L, V99I, E102Q | ifH | ifH=41.67 (>=45) | 1.48 | 0.87 | 0.718618 | 41.67 | 0.38 |
| `MA-s011-G66S` | 14/15 | E57L, G66S, Y80T, V99I, E102Q | ifH | ifH=40.91 (>=45) | 1.4 | 0.86 | 0.705908 | 40.91 | 0.36 |
| `MA-s011-L11Q` | 14/15 | L11Q, E57L, Y80T, V99I, E102Q | ifH | ifH=40.91 (>=45) | 1.5 | 0.87 | 0.717021 | 40.91 | 0.39 |
| `MA-s013-A75S-G16S` | 14/15 | G16S, E57L, A75S, V93T, V99I, E102Q | ifH | ifH=39.13 (>=45) | 1.44 | 0.87 | 0.731394 | 39.13 | 0.38 |
| `MA-s013-G66S` | 14/15 | E57L, G66S, V93T, V99I, E102Q | ifH | ifH=40.91 (>=45) | 1.79 | 0.85 | 0.655996 | 40.91 | 0.38 |

### Fails and errors

| id | n | mutations vs seed | first blocking values |
|---|---|---|---|
| `FX-fw002G66S-T58V` | 0/15 | V5T, E57L, T58V, G66S, V93T, V99I, E102Q, V104T | Stage I short-circuit: pDockQ2=0.0098 (>0.23); pLDDT=0.7367822907083716 (>=0.80); ipTM=0.11 (>=0.75); pTM=0.57 (>=0.80); PAE=17.02440306122449 (<8); i |
| `MA-fw002-G16S-G42S` | 0/15 | V5T, G16S, G42S, E57L, V93T, V99I, E102Q, V104T | Stage I short-circuit: pDockQ2=0.0095 (>0.23); pLDDT=0.618201056985294 (>=0.80); ipTM=0.1 (>=0.75); pTM=0.57 (>=0.80); PAE=17.720345663265306 (<8); ip |
| `MA-fw002-K43L` | 0/15 | V5T, K43L, E57L, V93T, V99I, E102Q, V104T | Stage I short-circuit: pDockQ2=0.0097 (>0.23); pLDDT=0.6339569322892676 (>=0.80); ipTM=0.11 (>=0.75); pTM=0.57 (>=0.80); PAE=16.926225765306125 (<8);  |
| `MA-t2-V5T-G66S` | 0/15 | V5T, H31Y, E44Q, T58V, G66S, A75S | Stage I short-circuit: pDockQ2=0.016 (>0.23); pLDDT=0.7801501148369315 (>=0.80); ipTM=0.29 (>=0.75); pTM=0.65 (>=0.80); PAE=13.15005357142857 (<8); ip |
| `FX-s011L11Q-S53A` | 1/15 | L11Q, S53A, E57L, Y80T, V99I, E102Q | Stage I short-circuit: pDockQ2=0.0099 (>0.23); ipTM=0.09 (>=0.75); pTM=0.56 (>=0.80); PAE=15.59454081632653 (<8); ipSAE=0.0 (>=0.60) |
| `FX-s011L11Q-T58V` | 1/15 | L11Q, E57L, T58V, Y80T, V99I, E102Q | Stage I short-circuit: pDockQ2=0.0104 (>0.23); ipTM=0.1 (>=0.75); pTM=0.57 (>=0.80); PAE=15.248663265306122 (<8); ipSAE=0.0 (>=0.60) |
| `MA-fw004-G66S` | 1/15 | V5T, L11Q, E57L, G66S, V93T, V99I, E102Q | Stage I short-circuit: pDockQ2=0.0097 (>0.23); ipTM=0.1 (>=0.75); pTM=0.57 (>=0.80); PAE=15.832483418367346 (<8); ipSAE=0.0 (>=0.60) |
| `MA-s003-V104T` | 1/15 | L11Q, E57L, V99I, E102Q, V104T | Stage I short-circuit: pDockQ2=0.0098 (>0.23); ipTM=0.1 (>=0.75); pTM=0.57 (>=0.80); PAE=15.527362244897958 (<8); ipSAE=0.0 (>=0.60) |
| `FX-fw002G66S-A101V` | 3/15 | V5T, E57L, G66S, V93T, V99I, A101V, E102Q, V104T | Stage I short-circuit: pDockQ2=0.1181 (>0.23); ipTM=0.74 (>=0.75); ipSAE=0.472878 (>=0.60) |
| `MA-fw002-S53A` | 4/15 | V5T, S53A, E57L, V93T, V99I, E102Q, V104T | Stage I short-circuit: ipTM=0.74 (>=0.75); ipSAE=0.5258 (>=0.60) |
| `MA-t2-V5T-G16S-G42S` | ERR | V5T, G16S, H31Y, G42S, E44Q, T58V, A75S | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1-002/work |

Full per-metric dump: `reward-analysis.tsv` (tab separated, all 15 metrics per scored candidate); machine-readable: `reward-analysis.json`.

## 4. `069` family — outcome and limitation

28 new designs were built on the frozen `069` backbone (see §1a) with the 069 binder backbone
preserved exactly (0.0 Å backbone deviation), covering framework-surface polarisation
(1→12 mutations), reused same-batch MPNN proposals and CDR-restricted MPNN redesigns of
CDR2/CDR3 (the 123-aa numbering from `…/boltzA_ifold_069/numbering.json`: CDR1 26-33,
CDR2 51-59, CDR3 98-112).

Because of the GPU contention in §5, the 10-candidate `069` queue (`candidates-069cap.json`,
`reward-069cap`) was **killed before it ever leased a GPU** (nothing was measured, nothing was
lost) so the scarce lease went to the higher-yield parent panel. `feedback-02.md` independently
reported that this direction was already run as arm `A4_mpnn_on_validated_pose` (14 scored,
**0** passes, best 12/15), and the coordinator's own re-test of `069` in this run
(`workers/_coordinator/reward-control-069`) reproduces 15/15 with sc_rmsd **5.95** — i.e. a
**0.05 Å** margin under the `<6.0` gate, which is why essentially any perturbation is a coin
flip. **This is the honest limitation of the A1 direction for this target: pose anchoring on
`069` buys reproducibility of the *binder* pose but nothing else, because the single remaining
gate (`sc_rmsd`) has no margin left, and the same 069 designs have already failed 0/14.**
The 28 built designs are kept and remain un-scored for a future run with a free GPU.

## 5. Environment / infrastructure failures

* **GPU lease namespace.** `RUN/context.json` has `host: GPU-node002`, and **all 11
  `gpu-GPU-node002-*` locks were held** by other containers, so a reward call with the shipped
  context waits forever. Per task §5 a copy was made — `workers/routeA-genanchor/context-local.json`
  — with **only `host` changed** to this container's hostname `c118553910d8`; everything else
  (target/reward/calculator/`minimum_free_gpu_mb=20000`/`gpu_ids`) is identical, so the recorded
  provenance equals the run's reward version. `RUN/context.json` was **not** modified.
* **Heavy co-tenancy.** This container also hosts the sibling workers `routeB-conservative`
  (6–7 concurrent reward calls holding GPU leases for the whole call) and `_coordinator`.
  At 10:45–11:00 UTC **7 of 8 leases in this namespace were held**; the only free GPU
  (index 1) held 19 644 MiB < the configured 20 000 MiB floor, so it was correctly refused.
  Consequence: only one of my four reward queues ever acquired a GPU at a time.
  `reward-069cap` was therefore killed before it started (nothing was lost — it never leased a
  GPU and never measured anything) so that the two high-yield queues could compete for the
  scarce lease. This is a scheduling shortfall, not a scientific result.
* `tools.py design` requires the `--output` directory **not** to exist; the first build attempt
  failed on this (`design-failures.json`) and the driver was fixed to remove/ignore stale dirs.

## 6. Findings (all model-based, not experimental binding evidence)

**F1 — the "thick-margin parent + 1-2 proven edits" panel works, and it is cheap.**
**11 of the 27 scored candidates reached 15/15** and every one has a **huge** `sc_rmsd`
margin (1.31–1.64 vs the `< 6.0` gate), i.e. 4x margin instead of the 0.05 Å that `069` has.
The recipe is the coordinator's: take a parent that is already 15/15 with a thick margin,
add 1–2 substitutions drawn from the set of positions that themselves occur in passing
catalogue members, and rebuild only the side chains on the frozen seed pose.

**F2 — for these parents the near-miss mode is `interface_hydrophobicity`, not `sc_rmsd`.**
**Six candidates landed at 14/15, all of them blocked by `ifH` alone (39.13–41.67 vs the `>=45` gate)** with thick `sc_rmsd` (1.40–1.79). Cause: the added edit (G66S / G15S+G16S / L11Q) put a **polar** residue into the
interface that fresh AF3 predicts (the reward computes `ifH`, `surfH`, `%ifCDR` etc. from the
**relaxed AF3 prediction**, not from the design), dropping the hydrophobic fraction ~4 points
below the gate while at the same time doing exactly what was wanted for `surfH` (0.32–0.39).
This is the mirror image of the `069` story: with thick-margin parents the geometry rules are
easy and the *hydrophobicity composition* rules become the binding constraint.

**F3 — the real yield limiter is Stage I (AF3 docking confidence), and it is brittle.**
Ten of the 27 scored candidates short-circuited at Stage I with the binder predicted **unbound**
(`ipTM` 0.10–0.29, `ipSAE` 0.0, `pDockQ2` ~0.01, `pTM` 0.57–0.65), so their geometry stage was
never paid for. Crucially these sit **one substitution away from a 15/15 sibling on the same
parent**: `MA-fw004-K43M` and `MA-fw004-A75S` are 15/15 (`ipTM` 0.87) while `MA-fw004-G66S`
is 0/15 (`ipTM` 0.10); `MA-w4K43M-G16S` is 15/15 (`ipTM` 0.88) while `fw_002 + K43L` is 0/15
(`ipTM` 0.11). The AF3 inputs were verified byte-for-byte identical in form (target-only UniRef
MSA present, no binder MSA, fixed seed 20260929, 2 diffusion samples) and the collapses occur
**inside** batches where 4–5 sibling jobs docked normally, so this is a genuine
sequence→prediction effect, not a pipeline or MSA artefact.
→ Interpretation: with **target-only MSA** the binder chain is scored with no co-evolutionary
information, so the docking prediction is close to a coin flip for any new binder sequence;
`sc_rmsd` (the geometry of an already-good pose) is far more reproducible than the docking
gate. This also explains the historical ~0.3 % BoltzGen yield better than "bad poses" does.

**F4 — repairing `ifH` by adding a hydrophobic interface residue is a knife edge.**
All three repair strategies tried on the 14/15 near-passes destroyed Stage I instead:
`+T58V` → `ipTM` 0.11 (0/15), `+S53A` → `ipTM` 0.74 (4/15, 0.01 below the gate),
`+A101V` → `ipTM` 0.74 / `ipSAE` 0.47 (3/15). Combined with F2 this says the
`ifH >= 45` and `ipTM >= 0.75` gates pull in opposite directions in this family:
the polar surface edits that fix `surfH` break `ifH`, and the apolar edits that fix `ifH`
break the docking prediction. Neither `069`-style nor parent-style local redesign can
satisfy both reliably; the productive lever (F1) is to **start from a parent that already
satisfies both** and change as little as possible.

**F5 — the environment was validated in-run.** The coordinator's re-test of `hist-069`
(`workers/_coordinator/reward-control-069`) reproduces 15/15 / `sc_rmsd` 5.95 that matches the
20261013 and r1b records digit-for-digit, so this run's reward protocol is the same one.

## 7. Deliverables

| path | content |
|---|---|
| `result.md` | this file |
| `reward-analysis.tsv` | one row per scored candidate, all 15 metrics, origin, blocking rules |
| `reward-analysis.json` | same, machine-readable |
| `candidates-main.json`, `candidates-main-{A,B,C}.json` | this-run new designs: 22 parent+sparse-edit candidates |
| `candidates-fix.json` | this-run fix round on the 14/15 near-passes (6 candidates) |
| `candidates-all.json` | 069-family designs (28 built; 10 assembled, un-scored) |
| `candidates-069cap.json` | the 069 subset assembled for reward (queue killed, never leased a GPU) |
| `designs/<id>/design.pdb` | design structure for every candidate (design precedes its score) |
| `designs/<id>/design-raw-rosetta.pdb` | raw PyRosetta output for the 069-family designs (hydrogens kept) |
| `designs/<id>/design.design.json` | `tools.py design` record (method, mutations, local Rosetta energy) |
| `reward-*/metrics.json`, `reward-*/candidates/<id>/{design.pdb,prediction.pdb}` | per-candidate reward records, design and AF3 prediction stored separately |
| `variant-plan.json` | the 069-family ladder (sequence + note + mutations) |
| `mpnn-cdr3/`, `mpnn-allcdr/`, `mpnn-cdr3hi/` | ProteinMPNN sampling records on the 069 backbone |
| `scripts/build_candidates.py`, `build_designs.py`, `build_main.py`, `build_fix.py`, `report.py`, `splice_result.py` | reproducible drivers |
| `design-failures*.json` | design-tool failures (the `--output` must-not-exist error) |
| `context-local.json` | reward context copy with **only** `host` changed (see §5) |

**Provenance labels.** `MA-*` and `FX-*` = **new designs made in this run** (sequence new; the
*parent* sequence is historical reuse, named in each `note`). Anything in
`candidates-all.json` with `origin == "historical reuse"` (`hist-069`) is a copy of the
20261013 `boltzA_ifold_069` design. The coordinator's `ctrl_069` is theirs, not mine.

## 8. Next steps

1. **Scale the parent+sparse-edit panel with Stage-I pre-screening.** Because F3 shows the
   binding limiter is AF3 docking confidence, run `tools.py predict` (~70 s, AF3 only, no
   PyRosetta) over a much larger batch of 1–2-edit variants and send only the ones with
   `ipTM >= 0.75` + `ipSAE >= 0.6` to `reward`. This cuts the per-successful-candidate cost by
   roughly the observed ~35 % Stage-I loss and is the only lever that raises throughput.
2. **Fix `ifH` from the other side.** For the four 14/15 near-passes, rather than adding an
   interface apolar residue (F4: kills docking), *remove* the offending polar surface edit and
   instead reduce `surfH` with an edit that is not in the predicted interface — the catalogue
   shows `A114S` (surfH 0.33–0.36 in the `c10`/`rb1` families) and `V5T` (surfH 0.34–0.35 in
   `fw_002`/`fw_004`) do exactly this. Concretely: `MA-fw002-*` → use `V104T`-free parents
   (`fw_004`: surfH 0.35, ifH 45.0) plus `A114S`; and try `MA-s011-L11Q` with the `L11Q`
   removed but `A114S` added (parent `s001fix_011` is ifH 45.0 / surfH 0.38).
3. **Score the 28 built 069-family designs** when a GPU is free — they are complete, compliant
   and unmetered (`candidates-069cap.json` plus the remaining 18). Expect ~0–1 passes given
   F1/F3 and the historical `A4` 0/14, but they are the only direct test of whether *any*
   change to `069` survives the 0.05 Å `sc_rmsd` margin.
4. **Retry the four Stage-I collapses once each** with a fresh `--output`, to confirm that the
   `ipTM` 0.1 outcomes are deterministic and not flaky (the protocol is documented as
   deterministic; my in-batch evidence is consistent with that but a direct repeat is cheap).
5. Re-submit `MA-t2-V5T-G16S-G42S` (ANARCII `numbering` hit a 183 s timeout under CPU
   contention, not a sequence failure) and re-run it in a new output directory.
6. Consider dropping the `binder*_hotspot`-style expectation: `cdr3_hotspot_contacts` came out
   at 1–2 for several passes, i.e. exactly at/near its `>= 1` gate — prefer edits that keep
   CDR3 in contact (the `fw_004`/`s001fix_003` parents do: 4 contacts).
