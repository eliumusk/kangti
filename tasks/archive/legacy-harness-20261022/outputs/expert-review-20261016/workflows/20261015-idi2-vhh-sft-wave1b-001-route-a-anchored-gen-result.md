# Route A - pose-anchored generative CDR redesign (`route-a-anchored-gen`): result

Screening only. Every number here is a **model-structure screening metric** (the AF3 reward with
the 15 rules of `src/biology/reward.json`). **None of this is an experimental binding measurement**;
the only external evidence for the seed binder remains the medium/low-confidence SPR value
(kd 524 nM, single replicate) recorded in the task file.

Scored by this route: **73** candidates -> **26 x 15/15**, 14 x 14/15,
31 below 14, 2 tool error.

## 1. What was done

1. **§3.1 historical pose-anchored inventory (zero generation cost).** All 133 reusable, never-scored
   BoltzGen `nanobody-anything` designs from `workers/_main/reuse-fresh-unscored.json` were staged
   and contract-checked (T1 = 36/36 from the proven arms; T2 = 97/97 from `bgw108..bgw113`).
   Each PDB was copied into this run (`reuse/<id>.pdb`) because reward only accepts workspace-relative
   paths, then validated: single model; chain A = antigen 233 aa, first, numbered 1..233; chain B =
   binder next, numbered 1..L; chain B sequence identical to the manifest; not already in
   `workers/_main/scored-sequences.txt`.
   *Stager bug found and fixed:* 9 T2 entries reuse a design `id` in two different runs with
   **different sequences** (`panel2-002` vs `panel2-004`); a naive id-dedup silently dropped 9 real
   designs, so colliding ids now get a run suffix (`...__004`).

2. **§3.2 new pose-anchored BoltzGen generation.** Window `115..121` (highest historical yield),
   `--protocol nanobody-anything --steps design --use_kernels false`, 16 designs, run through
   `src/generate.py` (with the explicit boltzgen `--output` the entry point does not add); finished
   rc=0 in 472 s (`t-w115-1/step.json`). Only `intermediate_designs/*.cif` were converted
   (`convert_designs.py`); inverse-folding / before-refolding outputs were never used.
   **Finding:** only **5 of 16** sequences were new - 11 reproduced sequences already present in
   `workers/_main/scored-sequences.txt`. Re-running a proven window with the same default sampling
   re-derives history, so the unscored inventory, not fresh generation, is the cheap source here.

3. **§3.3 `failed_rules` iteration (the main 15/15 lever).** `parents-index.json` has 106 14/15
   parents; **100 fail only `interface_hydrophobicity`** and 32 of those sit at exactly 44.44 (8/18),
   already carrying the classical `E116X/T118X/S120X/W121F` swaps. Instead of another CDR3-window
   shuffle, one **direct +hydrophobic substitution at an interface position that is currently
   non-hydrophobic** was applied to the parent's own design backbone with the sanctioned
   `tools.py design` (PyRosetta `mutate_residue` + 6 A repack). One swap suffices for any parent at
   ihb >= 41.18 (7/17 or better). The same recipe was re-applied to 14/15 parents discovered during
   this batch. For the `surface_hydrophobicity` near-pass the fix is the opposite move: the most
   exposed **non-interface** hydrophobic residue (per-residue SASA from the candidate's own relaxed
   AF3 structure, Biopython Shrake-Rupley) was changed to a polar one.
   `D110L`, `S119A` and `S119A+D110L` were independently reproduced as the top-yield edits by Route B
   (`workers/route-b-cons-opt/`), matching what this route measured.

## 2. Method / batch -> (generated / staged after dedup / scored / 15-15 / 14-15)

| method | generated | staged after dedup | scored | 15/15 | 14/15 |
| --- | --- | --- | --- | --- | --- |
| reuse T1 (proven arms) | 36 in manifest | 36 | 30 | 3 | 12 |
| reuse T2 (bgw108..bgw113) | 97 in manifest | 97 | 0 | 0 | 0 |
| new BoltzGen `w115..121` | 16 | 5 (11 already scored) | 0 | 0 | 0 |
| 3.3 parent-iteration mutants | 91 built | 91 | 43 | 23 | 2 |

### Per-batch (batch file -> reward dir -> scored / 15-15 / 14-15)

| batch file | reward dir | scored | 15/15 | 14/15 |
| --- | --- | --- | --- | --- |
| `batch-1.json` | reward-1 | 5 | 2 | 1 |
| `batch-2.json` | reward-2 | 5 | 0 | 3 |
| `batch-3.json` | reward-3 | 5 | 1 | 1 |
| `batch-4.json` | reward-4 | 5 | 0 | 1 |
| `batch-5.json` | reward-5 | 5 | 0 | 3 |
| `batch-6.json` | reward-6 | 5 | 0 | 3 |
| `batch-9.json` | reward-9 | 5 | 4 | 0 |
| `batch-10.json` | reward-10 | 5 | 3 | 0 |
| `batch-11.json` | reward-11 | 5 | 3 | 0 |
| `batch-13.json` | reward-13 | 5 | 4 | 0 |
| `batch-40.json` | reward-40 | 5 | 2 | 1 |
| `batch-45.json` | reward-45 | 5 | 2 | 0 |
| `batch-46.json` | reward-46 | 5 | 1 | 1 |
| `batch-50.json` | reward-50 | 6 | 4 | 0 |
| `batch-51.json` | reward-51 | 2 | 0 | 0 |

`scored` counts candidates with a reward record; several staged candidates were still queued when the
15:15Z cut-off stopped new GPU work, so `staged > scored` for the large libraries.

## 3. 15/15 candidates (26)

| id | origin | change vs parent | interface_hydrophobicity | surface_hydrophobicity | sc_rmsd | ipsae | pdockq2 | external_iptm | external_plddt | interface_shape_comp | interface_hbonds | cdr3_hotspot_contacts | reward |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `bgmin2_design-min_11` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | reused from 20261013-idi2-vhh-panel2-001 | 50.0 | 0.38 | 1.83 | 0.800214 | 0.8977 | 0.89 | 0.9107412478920743 | 0.7 | 8.0 | 12 | reward-1 |
| `bgc1_design-c1_01` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | reused from 20261013-idi2-vhh-panel2-002 | 46.67 | 0.34 | 1.52 | 0.747153 | 0.86 | 0.88 | 0.9106364372469636 | 0.71 | 9.0 | 12 | reward-1 |
| `bgw116_design-w116_06` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | reused from 20261013-idi2-vhh-panel2-002 | 57.89 | 0.37 | 1.77 | 0.808194 | 0.8822 | 0.9 | 0.9176331418918917 | 0.71 | 10.0 | 12 | reward-3 |
| `bgmin_design-min_10__S119A` | 3.3 iteration | S119A | 52.63 | 0.36 | 2.47 | 0.776398 | 0.8699 | 0.88 | 0.907732198246797 | 0.7 | 11.0 | 12 | reward-9 |
| `bgmin_design-min_10__D110L` | 3.3 iteration | D110L | 52.63 | 0.36 | 2.14 | 0.764351 | 0.8632 | 0.88 | 0.9072150320188743 | 0.68 | 8.0 | 13 | reward-9 |
| `bgmin_design-min_08__G101A` | 3.3 iteration | G101A | 52.94 | 0.38 | 1.93 | 0.776221 | 0.8734 | 0.89 | 0.9079056998313659 | 0.74 | 11.0 | 12 | reward-9 |
| `bgw116_design-w116_09__D110L` | 3.3 iteration | D110L | 55.0 | 0.36 | 2.39 | 0.699122 | 0.7787 | 0.84 | 0.9049403176748902 | 0.68 | 13.0 | 13 | reward-9 |
| `bgw116_design-w116_09__T28Y` | 3.3 iteration | T28Y | 50.0 | 0.38 | 1.96 | 0.77723 | 0.871 | 0.88 | 0.9072254385964912 | 0.64 | 10.0 | 13 | reward-10 |
| `bgw117_design-w117_03__S106A` | 3.3 iteration | S106A | 50.0 | 0.37 | 1.69 | 0.769423 | 0.871 | 0.88 | 0.9171993572395128 | 0.7 | 8.0 | 12 | reward-10 |
| `bgw117_design-w117_03__D110L` | 3.3 iteration | D110L | 52.94 | 0.37 | 1.74 | 0.726636 | 0.8395 | 0.86 | 0.9125855596888738 | 0.68 | 6.0 | 12 | reward-10 |
| `bgw115_design-w115_28__D110L` | 3.3 iteration | D110L | 55.0 | 0.39 | 2.15 | 0.758461 | 0.8544 | 0.88 | 0.9041508097165992 | 0.71 | 11.0 | 12 | reward-11 |
| `bgmin2_design-min_00__fresh__D119V` | 3.3 iteration | D119V | 50.0 | 0.37 | 2.08 | 0.730077 | 0.8244 | 0.86 | 0.8973021519838601 | 0.68 | 14.0 | 12 | reward-11 |
| `bgmin2_design-min_00__fresh__S106A` | 3.3 iteration | S106A | 50.0 | 0.37 | 1.78 | 0.722558 | 0.801 | 0.86 | 0.9024400470746469 | 0.7 | 13.0 | 12 | reward-11 |
| `bgc1g_design-c1g_12__S119A` | 3.3 iteration | S119A | 47.06 | 0.37 | 1.69 | 0.778503 | 0.8772 | 0.89 | 0.9085775565305434 | 0.72 | 10.0 | 12 | reward-13 |
| `bgw115_design-w115_0__S119A` | 3.3 iteration | S119A | 50.0 | 0.35 | 2.08 | 0.795018 | 0.8943 | 0.89 | 0.9108197031039137 | 0.7 | 8.0 | 12 | reward-13 |
| `bgc2b2_design-c2b2_11__S119A` | 3.3 iteration | S119A | 47.06 | 0.35 | 1.64 | 0.759237 | 0.8491 | 0.88 | 0.908285757678029 | 0.65 | 7.0 | 13 | reward-13 |
| `bgw117_design-w117_19__S119A` | 3.3 iteration | S119A | 50.0 | 0.38 | 1.89 | 0.795599 | 0.8887 | 0.89 | 0.9116177604871448 | 0.72 | 8.0 | 12 | reward-13 |
| `bgw3c_design-w3c_01__S119A` | 3.3 iteration | S119A | 50.0 | 0.35 | 2.01 | 0.79025 | 0.8831 | 0.89 | 0.9153275092936802 | 0.68 | 11.0 | 12 | reward-40 |
| `bgc2b_design-c2b_02__S119A` | 3.3 iteration | S119A | 47.06 | 0.33 | 1.26 | 0.77693 | 0.8736 | 0.89 | 0.9147270826306915 | 0.72 | 6.0 | 12 | reward-40 |
| `bgw115_design-w115_11__S119A` | 3.3 iteration | S119A | 50.0 | 0.37 | 1.72 | 0.787842 | 0.8964 | 0.89 | 0.9144223123732251 | 0.68 | 7.0 | 13 | reward-45 |
| `bgc2b2_design-c2b2_09__S119A` | 3.3 iteration | S119A | 47.37 | 0.35 | 2.15 | 0.741563 | 0.8164 | 0.86 | 0.908423987854251 | 0.64 | 10.0 | 13 | reward-45 |
| `bgw3a_design-w3a_09__S119A` | 3.3 iteration | S119A | 47.37 | 0.39 | 2.55 | 0.753542 | 0.8083 | 0.86 | 0.9018476610169492 | 0.65 | 15.0 | 11 | reward-46 |
| `bgw115b_design-w115b_00__S119A` | 3.3 iteration | S119A | 50.0 | 0.37 | 2.57 | 0.791804 | 0.8685 | 0.89 | 0.913687963587323 | 0.65 | 12.0 | 12 | reward-50 |
| `bgw115_design-w115_30__A75T` | 3.3 iteration | A75T | 47.06 | 0.36 | 2.55 | 0.645226 | 0.747 | 0.81 | 0.884146322537112 | 0.66 | 10.0 | 13 | reward-50 |
| `bgw115_design-w115_30__L11Q` | 3.3 iteration | L11Q | 47.37 | 0.37 | 1.85 | 0.787339 | 0.8801 | 0.89 | 0.9138004724940939 | 0.71 | 10.0 | 13 | reward-50 |
| `bgw115_design-w115_30__V5T` | 3.3 iteration | V5T | 50.0 | 0.38 | 1.63 | 0.735639 | 0.8349 | 0.87 | 0.9028557056043214 | 0.72 | 12.0 | 12 | reward-50 |


Reuse provenance for the 3 reused 15/15 hit(s) - source run + file:

| id | source run | source file (read-only, copied into `reuse/`) |
| --- | --- | --- |
| `bgmin2_design-min_11` | `20261013-idi2-vhh-panel2-001` | `/data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-001/workers/boltzgen-seed/designs/bgmin2_design-min_11.pdb` |
| `bgc1_design-c1_01` | `20261013-idi2-vhh-panel2-002` | `/data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-002/workers/bg-min3/designs/bgc1_design-c1_01.pdb` |
| `bgw116_design-w116_06` | `20261013-idi2-vhh-panel2-002` | `/data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-002/workers/bg-min3/designs/bgw116_design-w116_06.pdb` |

The complete 133-entry id -> (source run, source file, arm, parent) map for the whole T1/T2
inventory is in `provenance-t1.json` and `provenance-t2.json`; the PDBs were copied to
`reuse/<id>.pdb` (a copy is required because reward only accepts workspace-relative paths).
Every other row in §3/§4 was built by this route (mutant PDBs in `designs/`, full parent ->
substitution ledger in `provenance-mut*.json` / `provenance-fresh2.json` and `progress.md`).
## 4. 14/15 near-pass candidates (14) - what they miss

| id | origin | change vs parent | failed rule | value | threshold | interface_hydrophobicity | surface_hydrophobicity | sc_rmsd | ipsae | pdockq2 | reward |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `bgmin2_design-min_00` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=44.44 | interface_hydrophobicity:ge45 | 44.44 | 0.35 | 2.14 | 0.733662 | 0.7938 | reward-1 |
| `bgw115_design-w115_05` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=38.89 | interface_hydrophobicity:ge45 | 38.89 | 0.34 | 2.16 | 0.761971 | 0.857 | reward-2 |
| `bgw115_design-w115_30` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | surface_hydrophobicity | surface_hydrophobicity=0.41 | surface_hydrophobicity:le0.4 | 47.37 | 0.41 | 2.4 | 0.77059 | 0.854 | reward-2 |
| `bgw115b_design-w115b_00` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=42.11 | interface_hydrophobicity:ge45 | 42.11 | 0.34 | 3.27 | 0.636054 | 0.6937 | reward-2 |
| `bgw115b_design-w115b_02` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=41.18 | interface_hydrophobicity:ge45 | 41.18 | 0.35 | 2.0 | 0.77107 | 0.8471 | reward-3 |
| `bgc1_design-c1_05` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_shape_comp | interface_shape_comp=0.57 | interface_shape_comp:ge0.6 | 45.0 | 0.35 | 2.21 | 0.734335 | 0.8222 | reward-4 |
| `bgc2_design-c2_00` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=41.18 | interface_hydrophobicity:ge45 | 41.18 | 0.31 | 1.95 | 0.751918 | 0.8423 | reward-5 |
| `bgc2_design-c2_04` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=43.75 | interface_hydrophobicity:ge45 | 43.75 | 0.32 | 1.48 | 0.74046 | 0.8395 | reward-5 |
| `bgc2_design-c2_05` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=41.18 | interface_hydrophobicity:ge45 | 41.18 | 0.33 | 2.24 | 0.758709 | 0.849 | reward-5 |
| `bgc2h_design-c2h_02` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=38.89 | interface_hydrophobicity:ge45 | 38.89 | 0.34 | 2.12 | 0.749047 | 0.815 | reward-6 |
| `bgc2h_design-c2h_04` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=41.18 | interface_hydrophobicity:ge45 | 41.18 | 0.35 | 2.2 | 0.759184 | 0.8487 | reward-6 |
| `bgc2h_design-c2h_13` | reuse T1 (proven arms bgw115/bgw115b/bgw116/bgmin2/bgc1/bgc2/bgc2h/bgw3b) | - | interface_hydrophobicity | interface_hydrophobicity=44.44 | interface_hydrophobicity:ge45 | 44.44 | 0.36 | 2.73 | 0.746371 | 0.8224 | reward-6 |
| `bgw3a_design-w3a_06__S119A` | 3.3 iteration | S119A | interface_hydrophobicity | interface_hydrophobicity=44.44 | interface_hydrophobicity:ge45 | 44.44 | 0.38 | 1.36 | 0.680952 | 0.7762 | reward-40 |
| `bgw113_design-w113_11__S119A` | 3.3 iteration | S119A | interface_hydrophobicity | interface_hydrophobicity=38.89 | interface_hydrophobicity:ge45 | 38.89 | 0.35 | 1.97 | 0.694788 | 0.7979 | reward-46 |

Why each still fails (all ihb numbers are computed on the *relaxed AF3 complex*, so they drift
with the sequence; `h/n` = hydrophobic interface residues / interface residues):
- `bgmin2_design-min_00`: ihb 44.44 = 8/18; the threshold >=45 needs 9, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgw115_design-w115_05`: ihb 38.89 = 7/18; the threshold >=45 needs 9, i.e. **2 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgw115_design-w115_30`: surface_hydrophobicity 0.41 vs <=0.40 while
  ihb already passes - the interface was made hydrophobic enough that the binder *surface* now
  trips the cap. Fix = one exposed non-interface hydrophobic -> polar swap (done for this exact
  parent in `batch-50`, where `+L11Q` and `+A75T` both reached 15/15).
- `bgw115b_design-w115b_00`: ihb 42.11 = 8/19; the threshold >=45 needs 9, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgw115b_design-w115b_02`: ihb 41.18 = 7/17; the threshold >=45 needs 8, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc1_design-c1_05`: fails interface_shape_comp; not yet iterated.
- `bgc2_design-c2_00`: ihb 41.18 = 7/17; the threshold >=45 needs 8, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc2_design-c2_04`: ihb 43.75 = 7/16; the threshold >=45 needs 8, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc2_design-c2_05`: ihb 41.18 = 7/17; the threshold >=45 needs 8, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc2h_design-c2h_02`: ihb 38.89 = 7/18; the threshold >=45 needs 9, i.e. **2 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc2h_design-c2h_04`: ihb 41.18 = 7/17; the threshold >=45 needs 8, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgc2h_design-c2h_13`: ihb 44.44 = 8/18; the threshold >=45 needs 9, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgw3a_design-w3a_06__S119A`: ihb 44.44 = 8/18; the threshold >=45 needs 9, i.e. **1 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.
- `bgw113_design-w113_11__S119A`: ihb 38.89 = 7/18; the threshold >=45 needs 9, i.e. **2 more**
  hydrophobic interface residue(s). Fix = the §1.3 recipe (one direct hydrophobic swap at a
  currently-non-hydrophobic interface position of that design's own backbone); the parent-specific
  doubles prepared for the two closest parents (`batch-18` for `w115_05`, `batch-52` for
  `w3a_06`) were never reached before the GPU cut-off.

## 5. Failures, tool and environment problems

- Tool error (2): `bgw115_design-w115_26` -> ValueError: Sequence numbering failed; `bgc2_design-c2_02` -> ValueError: Sequence numbering failed
- Designs that *refold* (AF3 says the binder no longer forms the complex: `ipsae = 0`,
  `ipTM 0.08-0.13`, `plddt < 0.8` together). Because the reward short-circuits on the inference
  rules, the PyRosetta geometry rules - including `interface_hydrophobicity` - are then
  **not_evaluated**, so those rows carry empty geometry metrics rather than a `fail`. This is a
  property of the designs, not of the pipeline.
  In the reuse inventory this happened to 2 of the first 5 T1 designs and to most of `bgc1_*`/
  `bgw115b_*`; among the 3.3 mutants it hit roughly a third of the single-swap variants, and the
  effect was strongly parent-dependent: every single swap tried on the strongest BoltzGen-window
  parents (`min_*`, `w115*`, `w116*`) survived, while swaps on `seedadj_mpnn-*` parents (which
  already carry many CDR mutations) collapsed.
- GPU lease starvation: `assets/locks/gpu-<host>-<i>.lock` is a node-wide flock namespace. Several
  times all 8 GPUs were HELD while showing 0-5 GiB used, so reward streams sat in `waiting_gpu` for
  10-40 min and one queue never started its batch before the cut-off. Memory was never the limit
  (peak cgroup usage ~5.6 GiB of 32 GiB, `oom_kill 0`, no `returncode=-9`).
- `src/generate.py` does not add boltzgen's `--output`; passing only its own `--output` made boltzgen
  exit immediately with `No output directory specified`. The design-YAML argument must also be
  absolute, because the entry point runs the tool with `cwd = <step dir>`.
- `tools.py` takes `--context` as a **top-level** flag, not a subcommand flag.

## 6. Next steps

1. The single-swap recipe is the highest-yield lever measured (see §2); apply `D110L` / `S119A` /
   `S119A+D110L` to every remaining `interface_hydrophobicity` parent at ihb >= 41.18, one swap per
   parent, on that parent's own backbone. Prepared but not yet scored: batches 52 (double swap on a
   fresh 14/15) and the untouched tail of `candidates-t2.json`.
2. For `bgw115_design-w115_05` (ihb 38.89, needs +2) the prepared doubles in `batch-18` were not
   scored before the cut-off; score them next.
3. Prefer solutions that also keep `surface_hydrophobicity <= 0.40`: raising interface hydrophobicity
   can push the binder surface over that threshold (`bgw115_design-w115_30` 47.37/0.41), and then a
   surface-exposed non-interface hydrophobic -> polar swap repairs it without touching the interface.
4. Do not re-generate proven windows expecting novelty - 11/16 designs repeated history. To get new
   samples, vary the sampling or the window, not just the design count.

## 7. Deliverables

- `reuse/` staged historical PDBs; `designs/` mutant PDBs; `parents/` copied parent backbones.
- `candidates-t1.json`, `candidates-t2.json`, `candidates-w115new.json`, `candidates-mut{,-2..-7}.json`,
  `candidates-fresh2.json`; `provenance-*.json`; `batch-*.json`; `submitted-sequences.txt`.
- `reward-*/metrics.json`, `reward-*/reward-report.json`, `reward-*/candidates/*`.
- Scripts: `stage_reuse.py`, `validate_candidates.py`, `build_batches.py`, `run_queue.py`,
  `convert_designs.py`, `build_mutants{,2,3,4}.py`, `scoreboard.py`, `summarize.py`, `write_result.py`.
- Logs: `logs/run_queue.log`, `logs/slot_a.*`, `logs/slot_b.*`, `logs/gen-w115*.log`.
- `progress.md` (per-round ledger), this file.
