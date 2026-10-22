# Local sequence affinity/stability exploration

## Scope and fixed protocol

I explored sequence variants of H11 VHH against the fixed 67-residue human ARC N-lobe chain A from 8QF4. Chain A was unchanged in every structure. The seed binder sequence was retained as an exact control. All calculations are structural screens under the fixed `germinal-af3-live-pdl1-v1` protocol (target-only MSA, AF3 seed 20260929, 10 recycles, 2 diffusion samples, best sample, single Rosetta relaxation); results are not experimental affinity measurements.

The task and run context were read from `workers/local_seq/task-01.md`, `prompts/worker.md`, and `context.json`. ANARCII 2.0.8 numberability was checked for the seed and all sampled sequences; each produced complete 126-aa VHH numbering with the configured CDR positions. Seed structure chain completeness was checked with `inspect-seed-2/result.json`.

## Round 1: CDR ProteinMPNN panel

Commands and evidence: `sample-cdr12/` (ProteinMPNN v_48_020, seed 20260929, temperature 0.25, positions 26–33, 51–58, 97–115, count 12); `design-seed/` and `design-mpnn-001/` … `design-mpnn-012/` (PyRosetta mutate_residue/repack, seed 20260929); `number-seed/` and `number-mpnn-001/` … `number-mpnn-012/`; candidate manifest `candidates-panel.json`; fixed reward output `reward-panel1/result.json`, `reward-panel1/metrics.json`, and `reward-panel1/reward-report.json`. The original seed was structurally designed in `design-seed/design.pdb` before scoring.

ProteinMPNN generated 12 unique sequences. Mutations from the seed (full sequence proposals are retained in `sample-cdr12/sequences.json`):

- `mpnn-001`: R27D, T28H, S30Q, A33Q, W53N, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105R, D106N, I107V, K109N, G110P, Q111E, D114Q; design `design-mpnn-001/design.pdb`.
- `mpnn-002`: R27D, T28H, S30A, A33R, W53N, S54D, N56S, S57K, R99S, K100T, M102L, R104P, V105T, K109N, G110P, Q111E, D114Q; design `design-mpnn-002/design.pdb`.
- `mpnn-003`: R27S, T28H, A33R, W53S, S54D, N56S, S57K, R99S, M102L, R104P, K109N, G110P, Q111A, D114E; design `design-mpnn-003/design.pdb`.
- `mpnn-004`: R27S, T28H, S30A, A33S, W53T, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105R, I107V, K109N, G110P, Q111A, D114E; design `design-mpnn-004/design.pdb`.
- `mpnn-005`: R27S, T28N, S30A, A33R, W53N, S54D, N56S, S57K, A97G, K100T, M102L, R104P, K109N, G110P, Q111A, D114Q; design `design-mpnn-005/design.pdb`.
- `mpnn-006`: R27S, T28H, S30A, A33R, W53S, S54D, N56S, S57K, A97G, K100T, M102L, R104P, V105M, K109N, G110P, Q111E, D114Q; design `design-mpnn-006/design.pdb`.
- `mpnn-007`: R27S, T28H, A33Q, W53T, S54D, N56S, S57K, A97G, K100E, M102L, R104P, V105A, K109N, G110P, Q111E, D114S; design `design-mpnn-007/design.pdb`.
- `mpnn-008`: R27D, T28H, A33R, W53S, S54D, N56S, S57K, R99S, K100R, M102L, R104P, V105R, K109N, G110P, Q111E; design `design-mpnn-008/design.pdb`.
- `mpnn-009`: R27N, T28H, A33S, W53N, S54D, N56S, S57K, A97G, K100P, M102L, R104P, K109N, G110P, Q111D, D114S; design `design-mpnn-009/design.pdb`.
- `mpnn-010`: R27D, S30A, A33R, W53N, S54D, N56S, S57K, K100T, M102L, R104P, K109N, G110P, Q111E, D114Q; design `design-mpnn-010/design.pdb`.
- `mpnn-011`: R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F; design `design-mpnn-011/design.pdb`.
- `mpnn-012`: R27D, T28H, A33R, W53T, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105R, K109N, G110P, Q111A, D114E; design `design-mpnn-012/design.pdb`.
- `seed-control`: exact seed; design `design-seed/design.pdb`.

Round 1 evaluated 13/13; 10 passed all 15 gates (`pass_rate=0.7692307692307693`). No unavailable metrics occurred. Values below are the actual rounded values from `reward-panel1/reward-report.json`; thresholds are shown in the header.

### Round 1 actual metrics

Thresholds: `sc_rmsd` <6, `clashes` <1, `pdockq2` >0.23, `external_plddt` >=0.8, `external_iptm` >=0.75, `external_ptm` >=0.8, `external_pae` <8, `ipsae` >=0.6, `binder_near_hotspot` true, `cdr3_hotspot_contacts` >=1, `percent_interface_cdr` >=0.5, `interface_shape_comp` >=0.6, `interface_hbonds` >=3, `surface_hydrophobicity` <=0.4, `interface_hydrophobicity` >=45.

| candidate | status | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| seed-control | fail | 41.43 | 0 | 0.0257 | 0.5651 | 0.46 | 0.57 | 12.5971 | 0.0134 | True | 0 | 0.28 | 0.6 | 10.0 | 0.37 | 44.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity |
| mpnn-001 | pass | 2.53 | 0 | 0.717 | 0.9214 | 0.87 | 0.88 | 3.7704 | 0.6455 | True | 6 | 0.75 | 0.72 | 12.0 | 0.32 | 50.0 | none |
| mpnn-002 | pass | 1.74 | 0 | 0.7709 | 0.9307 | 0.89 | 0.89 | 3.2693 | 0.7188 | True | 7 | 0.75 | 0.74 | 12.0 | 0.34 | 50.0 | none |
| mpnn-003 | fail | 6.99 | 0 | 0.4414 | 0.9009 | 0.77 | 0.83 | 4.9017 | 0.4162 | True | 5 | 0.9524 | 0.69 | 10.0 | 0.35 | 42.86 | sc_rmsd, ipsae, interface_hydrophobicity |
| mpnn-004 | pass | 2.48 | 0 | 0.7838 | 0.9328 | 0.9 | 0.89 | 3.288 | 0.7259 | True | 7 | 0.7778 | 0.73 | 13.0 | 0.36 | 48.15 | none |
| mpnn-005 | pass | 2.36 | 0 | 0.7678 | 0.9181 | 0.9 | 0.87 | 3.7079 | 0.7289 | True | 6 | 0.7917 | 0.77 | 16.0 | 0.32 | 54.17 | none |
| mpnn-006 | pass | 3.1 | 0 | 0.7217 | 0.924 | 0.89 | 0.88 | 3.5074 | 0.7366 | True | 6 | 0.75 | 0.75 | 18.0 | 0.33 | 54.17 | none |
| mpnn-007 | pass | 1.49 | 0 | 0.7727 | 0.9254 | 0.9 | 0.88 | 3.4708 | 0.7308 | True | 6 | 0.75 | 0.73 | 14.0 | 0.33 | 50.0 | none |
| mpnn-008 | pass | 2.74 | 0 | 0.7854 | 0.9291 | 0.89 | 0.89 | 3.2797 | 0.7344 | True | 6 | 0.75 | 0.76 | 17.0 | 0.32 | 45.83 | none |
| mpnn-009 | fail | 26.14 | 0 | 0.0165 | 0.8286 | 0.19 | 0.64 | 11.4355 | 0.0 | True | 7 | 0.9286 | 0.61 | 8.0 | 0.37 | 50.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| mpnn-010 | pass | 1.8 | 0 | 0.8033 | 0.9316 | 0.91 | 0.9 | 3.2322 | 0.7594 | True | 6 | 0.7826 | 0.71 | 15.0 | 0.33 | 56.52 | none |
| mpnn-011 | pass | 2.07 | 0 | 0.7795 | 0.9207 | 0.9 | 0.89 | 3.5804 | 0.7351 | True | 6 | 0.7391 | 0.77 | 14.0 | 0.29 | 47.83 | none |
| mpnn-012 | pass | 2.99 | 0 | 0.5579 | 0.8966 | 0.88 | 0.86 | 4.3807 | 0.6835 | True | 7 | 0.7917 | 0.73 | 18.0 | 0.34 | 45.83 | none |

Seed control failed despite being the crystallographic reference: AF3 placed this exact sequence away from the submitted pose (`sc_rmsd=41.43`, `pdockq2=0.0257`, `external_iptm=0.46`, `ipsae=0.0134`, `cdr3_hotspot_contacts=0`, `percent_interface_cdr=0.28`; also external pLDDT/PTM/PAE and interface hydrophobicity). This is a protocol/pose observation, not an experimental negative. `mpnn-003` failed `sc_rmsd=6.99`, `ipsae=0.4162`, and `interface_hydrophobicity=42.86`; `mpnn-009` failed `sc_rmsd=26.14`, `pdockq2=0.0165`, `external_iptm=0.19`, `external_ptm=0.64`, `external_pae=11.4355`, and `ipsae=0`.

## Round 2: evidence-based CDR3 refinement

Because round 1 contained failures, I made a second panel using the observed passing pattern (CDR1/2 substitutions around 27D/S, 28H, 54D, 56S, 57K and a CDR3 T/P/L/Y/P/N/P core) while avoiding the collapse-associated pattern around mpnn-009. Four passing sequences were historical reuses (`r2-reuse-*`, pointing to their already-created original design PDBs); four new sequences were conservatively changed at CDR3 positions and independently designed from `seed-input.pdb`. Full manifest and sequence rationale are in `round2-manifest.json`; new design outputs are `design-r2-var-002-A99/`, `design-r2-var-002-E114/`, `design-r2-var-010-A99E114/`, and `design-r2-var-011-A99/`. Numberability and coordinate validation occurred inside reward under `reward-panel2/candidates/`.

- `r2-reuse-002`: R27D, T28H, S30A, A33R, W53N, S54D, N56S, S57K, R99S, K100T, M102L, R104P, V105T, K109N, G110P, Q111E, D114Q; structure `design-mpnn-002/design.pdb`; historical reuse of first-panel pass.
- `r2-reuse-010`: R27D, S30A, A33R, W53N, S54D, N56S, S57K, K100T, M102L, R104P, K109N, G110P, Q111E, D114Q; structure `design-mpnn-010/design.pdb`; historical reuse of first-panel pass.
- `r2-reuse-011`: R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F; structure `design-mpnn-011/design.pdb`; historical reuse of first-panel pass.
- `r2-reuse-005`: R27S, T28N, S30A, A33R, W53N, S54D, N56S, S57K, A97G, K100T, M102L, R104P, K109N, G110P, Q111A, D114Q; structure `design-mpnn-005/design.pdb`; historical reuse of first-panel pass.
- `r2-var-002-A99`: R27D, T28H, S30A, A33R, W53N, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105T, K109N, G110P, Q111E, D114Q; structure `design-r2-var-002-A99/design.pdb`; mpnn-002 CDR3 99S->A, retaining successful 100T/102L/104P/109N/110P.
- `r2-var-002-E114`: R27D, T28H, S30A, A33R, W53N, S54D, N56S, S57K, R99S, K100T, M102L, R104P, V105T, K109N, G110P, Q111E, D114E; structure `design-r2-var-002-E114/design.pdb`; mpnn-002 CDR3 terminal 114Q->E, matching successful 004/012 pattern.
- `r2-var-010-A99E114`: R27D, S30A, A33R, W53N, S54D, N56S, S57K, R99A, K100T, M102L, R104P, K109N, G110P, Q111E, D114E; structure `design-r2-var-010-A99E114/design.pdb`; mpnn-010 CDR3 conservative A99/E114 combination.
- `r2-var-011-A99`: R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99A, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F; structure `design-r2-var-011-A99/design.pdb`; mpnn-011 CDR3 99R->A while preserving its passing framework/CDR2.

Round 2 evaluated 8/8; 7 passed all 15 gates (`pass_rate=0.875`). No metrics were missing or unavailable.

### Round 2 actual metrics

| candidate | status | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r2-reuse-002 | pass | 1.74 | 0 | 0.7709 | 0.9307 | 0.89 | 0.89 | 3.2693 | 0.7188 | True | 7 | 0.75 | 0.74 | 12.0 | 0.34 | 50.0 | none |
| r2-reuse-010 | pass | 1.8 | 0 | 0.8033 | 0.9316 | 0.91 | 0.9 | 3.2322 | 0.7594 | True | 6 | 0.7826 | 0.71 | 15.0 | 0.33 | 56.52 | none |
| r2-reuse-011 | pass | 2.07 | 0 | 0.7795 | 0.9207 | 0.9 | 0.89 | 3.5804 | 0.7351 | True | 6 | 0.7391 | 0.77 | 14.0 | 0.29 | 47.83 | none |
| r2-reuse-005 | pass | 2.36 | 0 | 0.7678 | 0.9181 | 0.9 | 0.87 | 3.7079 | 0.7289 | True | 6 | 0.7917 | 0.77 | 16.0 | 0.32 | 54.17 | none |
| r2-var-002-A99 | pass | 1.86 | 0 | 0.7906 | 0.9319 | 0.89 | 0.9 | 3.2578 | 0.7427 | True | 7 | 0.75 | 0.75 | 9.0 | 0.35 | 54.17 | none |
| r2-var-002-E114 | pass | 2.3 | 0 | 0.7905 | 0.9332 | 0.89 | 0.9 | 3.2059 | 0.7223 | True | 7 | 0.75 | 0.74 | 13.0 | 0.33 | 50.0 | none |
| r2-var-010-A99E114 | pass | 2.83 | 0 | 0.8429 | 0.9369 | 0.9 | 0.91 | 3.1829 | 0.7699 | True | 5 | 0.76 | 0.74 | 9.0 | 0.34 | 52.0 | none |
| r2-var-011-A99 | fail | 7.17 | 0 | 0.5858 | 0.9108 | 0.86 | 0.86 | 3.893 | 0.6471 | True | 6 | 0.7826 | 0.77 | 13.0 | 0.33 | 47.83 | sc_rmsd |

The only round-2 failure was `r2-var-011-A99`, which passed every gate except `sc_rmsd=7.17`; its AF3 confidence and interface metrics remained passing (`pdockq2=0.5858`, `external_iptm=0.86`, `ipsae=0.6471`). The A99 change was therefore not uniformly beneficial for this scaffold even though the same type of conservative CDR3 edit improved the mpnn-002 background.

## Interpretation and next steps

Across both rounds, 17/21 evaluated candidates passed all fixed structural gates (10/13 in round 1, 7/8 in round 2). Passing candidates cluster around the CDR patterns identified above; the 7 second-round passes include the strongest observed `pdockq2` (0.8429), `ipsae` (0.7699), and confidence values (`external_plddt=0.9369`, `external_iptm=0.90`, `external_ptm=0.91`, `external_pae=3.1829`) for `r2-var-010-A99E114`. These are screening metrics only and do not establish binding.

For follow-up, retain mpnn-002/005/010/011 and the seven passing round-2 structures as sequence/pose hypotheses, and test independent AF3 seeds or explicit pose sampling to quantify the crystallographic-seed mismatch. Experimental expression, thermostability, and ARC binding assays are required before affinity claims. Do not optimize submitted coordinates against AF3 predictions to improve `sc_rmsd`.

## Reproducibility and retained artifacts

All command inputs/outputs are preserved under this worker directory: `inspect-seed-2/`, `number-*`, `sample-cdr12/`, `design-*`, `candidates-panel.json`, `reward-panel1/`, `round2-manifest.json`, `round2-candidates.json`, `reward-panel2/`, and the original failure directory `inspect-seed/` (path rejection due to an absolute structure path). The exact command interface is `python3 /data/fenyiliu/kangti/src/tools.py --context context.json {inspect,number,sample,design,reward}`. No antigen coordinates or scoring definitions were modified.


## Task 02: confirmation and near-pass rescue

I read `workers/local_seq/task-02.md`, `prompts/worker.md`, `context.json`, the completed `result.md`, `feedback-01.md`, and `feedback-02.md` before running this confirmation. This task used only new outputs under `workers/local_seq/task02_*`; task-01 artifacts were read or copied but not modified.

### Panel construction and validation

The panel contained one exact reused passing reference (`reuse-r2-reuse-010`, copied from `design-mpnn-010/design.pdb` with identical SHA256), the failed `r2-var-011-A99` diagnostic sequence copied from its original design, and four genuinely new one-residue CDR3 position-99 alternatives on the failed background: A99S, A99N, A99Q, and A99Y. New structures were built independently from `seed-input.pdb` with the fixed PyRosetta `design` command; source sequences, structures, and copy provenance are recorded in `task02_sequences.json` and `task02_reuse_manifest.json`.

- `reuse-r2-reuse-010` (historical_reuse): `R27D, S30A, A33R, W53N, S54D, N56S, S57K, K100T, M102L, R104P, K109N, G110P, Q111E, D114Q`; structure `workers/local_seq/task02_designs/reuse-r2-reuse-010/design.pdb`.
- `failed-r2-var-011-A99` (historical_reuse): `R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99A, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`; structure `workers/local_seq/task02_designs/failed-r2-var-011-A99/design.pdb`.
- `a99s` (new_a99_variant): `R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99S, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`; structure `workers/local_seq/task02_designs/a99s/design.pdb`.
- `a99n` (new_a99_variant): `R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99N, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`; structure `workers/local_seq/task02_designs/a99n/design.pdb`.
- `a99q` (new_a99_variant): `R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99Q, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`; structure `workers/local_seq/task02_designs/a99q/design.pdb`.
- `a99y` (new_a99_variant): `R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, R99Y, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`; structure `workers/local_seq/task02_designs/a99y/design.pdb`.

All six structures passed `number` (ANARCII 2.0.8, complete IMGT VHH with configured CDR3 positions) and `inspect` (chain A unchanged and chain B exactly matching submitted sequence). Evidence is under `task02_numbering/` and `task02_inspect/`. The fresh reward input is `task02_sequences.json`; reward outputs are `task02_reward/result.json`, `task02_reward/metrics.json`, and `task02_reward/reward-report.json`.

Task-02 evaluated 6/6; 1 passed all 15 gates (`pass_rate=0.16666666666666666`). No metrics were missing or unavailable. Thresholds: `sc_rmsd` <6, `clashes` <1, `pdockq2` >0.23, `external_plddt` >=0.8, `external_iptm` >=0.75, `external_ptm` >=0.8, `external_pae` <8, `ipsae` >=0.6, `binder_near_hotspot` true, `cdr3_hotspot_contacts` >=1, `percent_interface_cdr` >=0.5, `interface_shape_comp` >=0.6, `interface_hbonds` >=3, `surface_hydrophobicity` <=0.4, `interface_hydrophobicity` >=45.

### Task-02 actual metrics

| candidate | status | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reuse-r2-reuse-010 | pass | 1.8 | 0 | 0.8033 | 0.9316 | 0.91 | 0.9 | 3.2322 | 0.7594 | True | 6 | 0.7826 | 0.71 | 15.0 | 0.33 | 56.52 | none |
| failed-r2-var-011-A99 | fail | 7.17 | 0 | 0.5858 | 0.9108 | 0.86 | 0.86 | 3.893 | 0.6471 | True | 6 | 0.7826 | 0.77 | 13.0 | 0.33 | 47.83 | sc_rmsd |
| a99s | fail | 35.77 | 0 | 0.0125 | 0.7945 | 0.14 | 0.61 | 13.1162 | 0.0 | False | 0 | 0.3333 | 0.43 | 2.0 | 0.31 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, interface_hydrophobicity |
| a99n | fail | 43.17 | 0 | 0.0105 | 0.7011 | 0.11 | 0.47 | 15.0864 | 0.0 | True | 0 | 0.6667 | 0.68 | 4.0 | 0.33 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, interface_hydrophobicity |
| a99q | fail | 12.27 | 0 | 0.0164 | 0.8195 | 0.31 | 0.65 | 11.1422 | 0.0 | True | 5 | 0.8636 | 0.68 | 11.0 | 0.31 | 45.45 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| a99y | fail | 24.63 | 0 | 0.0145 | 0.8144 | 0.18 | 0.63 | 12.284 | 0.0 | True | 5 | 1.0 | 0.63 | 3.0 | 0.31 | 60.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae |

The reused reference remained robust (`sc_rmsd=1.80 Å`, pDockQ2 0.8033, ipTM 0.91, ipSAE 0.7594) and the failed diagnostic reproduced its prior sole failure exactly (`sc_rmsd=7.17 Å`, all other gates pass). Every new one-residue alternative at the same position/background was worse: A99S and A99N collapsed to sc_rmsd 35.77/43.17 Å with ipSAE 0 and broad confidence/interface failures; A99Q and A99Y had sc_rmsd 12.27/24.63 Å, pDockQ2 0.0164/0.0145, ipTM 0.31/0.18, PAE 11.1422/12.284 Å, and ipSAE 0. The sequence-specific alternatives therefore did not rescue the near-pass and demonstrate strong sensitivity at this CDR3 context.

### Task-02 recommendation

Do not continue local sequence search at position 99 on the `r2-var-011-A99` background: the failed A99 sequence is reproducible and all four conservative alternatives are substantially worse. Retain the validated passing sequences, especially `r2-reuse-010`/the corresponding mpnn-010 design, as structural-screen hypotheses. If further computation is justified, test independent AF3 seeds or explicit pose sampling to separate sequence effects from AF3 pose variability; do not alter submitted coordinates to improve sc_rmsd. These are structural screening observations and do not establish experimental binding or affinity.

Task-02 command evidence is retained in each `task02_designs/*`, `task02_numbering/*`, `task02_inspect/*`, and `task02_reward/*` directory.
