# Broad scan result — ARC N-lobe / H11 VHH

## Scope and provenance

- Fixed target: `targets/arc-nl/seed-complex.pdb` (A sequence immutable) and H11 VHH B; hotspots A13/A16/A35; CDR positions B26–33, B51–58, B97–115.
- Reward definition: `germinal-af3-arc-nl-target-msa-screening-20261003`, AF3 commit `a66cc5226d5fbcf7b08af4495af6fd7262178e38`, target-only MSA (`targets/arc-nl/target.a3m`), no binder MSA/templates, seeds/settings from `context.json`; all predictions were freshly executed on original design coordinates.
- Sampling: ProteinMPNN commit `8907e6671bfbfc92303b5f79c4b5e6ce47cdef57` (model `v_48_020`, CPU, seed 20261003, temperature 0.3, 24 sequences; all CDR positions). Independent CDR3-only panel used seed 20261004, temperature 0.2, 24 sequences. Raw outputs: [sample_cdr_v2](artifacts/sample_cdr_v2), [sample_cdr3](artifacts/sample_cdr3).
- Selection for initial reward: six full-CDR samples (`full-01..06`), six CDR3-only samples (`cdr3-01,05,09,13,17,24`), and an H11 seed-reference. All selected sequences passed ANARCII 2.0.8 IMGT numbering (`artifacts/number2_*`).
- Design structures: PyRosetta `mutate_residue, 6A repack`, seed 20261003; one complete canonical A/B PDB per candidate in `artifacts/design_*`. `panel.json` records sequence, PDB, mutation list, and MPNN likelihood. The seed reference is a copied original PDB (`seed_reference.pdb`) and is reported only as a baseline.

## Tool failures preserved

- `artifacts/sample_cdr`: initial explicit source path failed because the run workspace does not contain `targets/arc-nl/seed-complex.pdb`; the tool's default target path was then used successfully. This is a path-resolution failure, not a biological result.
- `artifacts/reward_panel`: rejected before inference for duplicate sequence (`cdr3-05`/`cdr3-21`).
- `artifacts/reward_panel2`: rejected before inference because `cdr3-21` sequence did not match its PDB (manual replacement used wrong PVDIS/PRDIS variant). Both failure directories and logs are retained. `feedback-01.md` documents the required correction.
- After correction, every candidate sequence was checked against the B chain of its own original design PDB and A chain against the fixed target before reward. No metrics were missing in the corrected runs (`unavailable_rules=[]` for all candidates).

## Initial 13-candidate reward (`artifacts/reward_panel3/reward-report.json`)

Five of 13 candidates passed all 15 gates (38.46%). Full-CDR candidates `full-02..06` each passed all gates; `full-01` failed seven. CDR3-only candidates mostly exhibited AF3 pose collapse. Exact metrics follow (all values are evaluator output; `clashes` is CA clash count):

| id | gates/15 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| full-01 | 8 | 17.78 | 0 | 0.0172 | 0.8439 | 0.23 | 0.66 | 11.0259 | 0.0 | True | 5 | 0.9167 | 0.69 | 2.0 | 0.34 | 50.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hbonds |
| full-02 | 15 | 1.71 | 0 | 0.7965 | 0.9316 | 0.9 | 0.9 | 3.3547 | 0.7583 | True | 6 | 0.75 | 0.75 | 10.0 | 0.34 | 58.33 | none |
| full-03 | 15 | 2.34 | 0 | 0.8161 | 0.9256 | 0.91 | 0.9 | 3.4691 | 0.7809 | True | 7 | 0.7826 | 0.77 | 16.0 | 0.33 | 56.52 | none |
| full-04 | 15 | 2.28 | 0 | 0.7338 | 0.9195 | 0.87 | 0.87 | 3.8344 | 0.6831 | True | 7 | 0.7692 | 0.73 | 14.0 | 0.32 | 50.0 | none |
| full-05 | 15 | 1.75 | 0 | 0.8204 | 0.9342 | 0.91 | 0.9 | 3.1713 | 0.764 | True | 7 | 0.75 | 0.72 | 10.0 | 0.36 | 54.17 | none |
| full-06 | 15 | 2.36 | 0 | 0.7503 | 0.9177 | 0.89 | 0.88 | 3.817 | 0.7095 | True | 7 | 0.75 | 0.73 | 16.0 | 0.29 | 45.83 | none |
| cdr3-01 | 4 | 25.5 | 0 | 0.0122 | 0.4962 | 0.23 | 0.43 | 17.351 | 0.0 | True | 0 | 0.36 | 0.57 | 10.0 | 0.4 | 32.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| cdr3-05 | 5 | 22.38 | 0 | 0.0109 | 0.5204 | 0.17 | 0.41 | 16.1691 | 0.0 | True | 2 | 0.35 | 0.59 | 9.0 | 0.36 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| cdr3-09 | 5 | 24.07 | 0 | 0.0252 | 0.5736 | 0.42 | 0.58 | 11.7237 | 0.0347 | True | 4 | 0.44 | 0.6 | 11.0 | 0.41 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, surface_hydrophobicity, interface_hydrophobicity |
| cdr3-13 | 6 | 27.05 | 0 | 0.0108 | 0.6422 | 0.14 | 0.43 | 14.8578 | 0.0 | True | 3 | 0.3333 | 0.55 | 8.0 | 0.38 | 53.33 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp |
| cdr3-17 | 14 | 6.12 | 0 | 0.4203 | 0.881 | 0.86 | 0.83 | 4.8081 | 0.6449 | True | 6 | 0.8 | 0.71 | 11.0 | 0.37 | 55.0 | sc_rmsd |
| cdr3-24 | 7 | 24.45 | 0 | 0.0106 | 0.5158 | 0.14 | 0.4 | 17.8256 | 0.0 | True | 5 | 0.7308 | 0.62 | 5.0 | 0.41 | 57.69 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, surface_hydrophobicity |
| seed-reference | 5 | 41.43 | 0 | 0.0257 | 0.5651 | 0.46 | 0.57 | 12.5971 | 0.0134 | True | 0 | 0.28 | 0.6 | 10.0 | 0.37 | 44.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity |

The broad panel's recurring failures were AF3 interface confidence and pose metrics, rather than clashes or surface hydrophobicity. `failed_rule_counts` in the report are: sc_rmsd 8, clashes 0, pDockQ2 7, external_plddt 6, external_iptm 7, external_ptm 7, external_pae 7, ipSAE 7, binder_near_hotspot 0, CDR3 contacts 2, percent-interface CDR 5, shape complementarity 3, H-bonds 1, surface hydrophobicity 2, interface hydrophobicity 4. The H11 seed reference failed 10 rules under the independent AF3 evaluation (including sc_rmsd 41.43 Å); this is a scoring baseline and not an experimental negative.

## Confirmatory full-CDR reward (`artifacts/reward_confirm/reward-report.json`)

Three additional ProteinMPNN full-CDR samples (`confirm-07..09`, sampled from the same 24-sequence output but held out from the initial panel) were built and independently rewarded. Two passed all 15 gates; one collapsed, demonstrating both reproducibility and sequence-specific variance:

| id | gates/15 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| confirm-07 | 15 | 1.64 | 0 | 0.7851 | 0.9329 | 0.91 | 0.9 | 3.2157 | 0.7552 | True | 6 | 0.7308 | 0.72 | 13.0 | 0.3 | 50.0 | none |
| confirm-08 | 6 | 16.51 | 0 | 0.0106 | 0.6966 | 0.11 | 0.46 | 14.9422 | 0.0 | True | 0 | 0.4286 | 0.63 | 9.0 | 0.36 | 47.62 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr |
| confirm-09 | 15 | 2.58 | 0 | 0.7807 | 0.9268 | 0.89 | 0.89 | 3.4475 | 0.7321 | True | 6 | 0.75 | 0.75 | 18.0 | 0.29 | 50.0 | none |

## Best candidates and interpretation

- `full-02`, `full-03`, `full-04`, `full-05`, `full-06`, `confirm-07`, and `confirm-09` are complete 15/15 structural-screen candidates. Their sc_rmsd range is 1.64–2.58 Å, pDockQ2 0.7338–0.8204, ipTM 0.87–0.91, ipSAE 0.6831–0.7809, CDR3-hotspot contacts 6–7, interface shape 0.72–0.77, and 10–18 interface H-bonds. These are the highest-evidence candidates by gate count.
- `cdr3-17` is a useful near-pass: all other 14 gates pass, but sc_rmsd is 6.12 Å against the strict <6 Å cutoff. Its pDockQ2 0.4203, ipTM 0.86, ipSAE 0.6449, and CDR3 contacts 6 indicate that a small backbone/sequence adjustment may be informative, although changing submitted coordinates to an AF3 prediction would violate provenance rules.
- CDR3-only `cdr3-01/05/09/13/24` mostly fail sc_rmsd (22.38–27.05 Å), pDockQ2 (0.0106–0.0252), ipTM (0.14–0.42), PAE (11.72–17.83 Å), and ipSAE (0–0.0347); `cdr3-01/05` also lose interface hydrophobicity and CDR fraction. `confirm-08` independently collapses (sc_rmsd 16.51 Å, pDockQ2 0.0106, ipTM 0.11, ipSAE 0, CDR3 contacts 0) despite being a full-CDR sample, showing sequence-specific AF3 instability rather than a universal full-CDR guarantee.
- All runs are structural screening evidence only. They do not establish biochemical affinity, specificity, expression, or safety.

## Recommended next step

Use the seven 15/15 candidates for diversity-aware confirmatory modeling and experimental prioritization, retaining `cdr3-17` as a near-pass control. Keep CDR1/2 and CDR3 co-designed; avoid CDR3-only mutation campaigns unless a structure-preserving scaffold or additional pose sampling is introduced. Preserve original design PDBs and rerun the fixed reward for any new sequence; do not substitute AF3 predicted coordinates into submitted designs.

## Task 02 focused rescue panel

### Design and validation

The follow-up was kept in fresh `task02_*` artifacts and did not modify task-01 outputs. Starting from the completed `cdr3-17` sequence (the only initial near-pass, sc_rmsd 6.12 Å), I made four genuinely new single substitutions in CDR3: `S114N`, `P110G`, `R105T`, and `D109N`. Each was submitted to the `design` tool with the prior `design_cdr3-17/design.pdb` supplied only as a structural reference; PyRosetta generated a new `design.pdb` and repacked it with seed 20261003. The new designs and provenance are in `task02_designs/` and `task02_candidates.json`. A copy of the prior `full-02` 15/15 design was placed in `task02_designs/full-02_control/design.pdb` as a reused positive structural reference; it was not re-optimized.

All five candidate PDBs were checked with `inspect`: A exactly matched the fixed 67-residue antigen, and B exactly matched its candidate sequence. All five passed ANARCII 2.0.8 IMGT numbering. The first validator invocation had a CLI argument-order error; its exact parser failure is preserved in `task02_validate_initial_failure.log`; the corrected validation outputs are in `task02_number_*` and `task02_inspect_*`.

### Reward results

One of five candidates passed all 15 gates: the reused `full-02_control`. None of the four minimal CDR3 changes rescued `cdr3-17`; all four lost the near-pass AF3 interface pose and had sc_rmsd far above the <6 Å cutoff. The fresh AF3/Rosetta result is `task02_reward/reward-report.json` with no unavailable metrics.

| id | substitution/provenance | gates/15 | sc_rmsd | clashes | pDockQ2 | pLDDT | ipTM | pTM | PAE | ipSAE | hotspot near | CDR3 contacts | CDR fraction | shape | H-bonds | surface hydrophobicity | interface hydrophobicity | failed rules |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| cdr3-17_S114N | new single CDR3 S114N | 5 | 25.25 | 0 | 0.0161 | 0.5647 | 0.28 | 0.49 | 13.7336 | 0.0 | false | 1 | 0.3043 | 0.69 | 8 | 0.42 | 52.17 | sc_rmsd, pDockQ2, pLDDT, ipTM, pTM, PAE, ipSAE, binder_near_hotspot, percent_interface_cdr, surface_hydrophobicity |
| cdr3-17_P110G | new single CDR3 P110G | 7 | 45.09 | 0 | 0.014 | 0.7446 | 0.18 | 0.59 | 12.8356 | 0.0 | true | 5 | 1.0 | 0.65 | 6 | 0.36 | 33.33 | sc_rmsd, pDockQ2, pLDDT, ipTM, pTM, PAE, ipSAE, interface_hydrophobicity |
| cdr3-17_R105T | new single CDR3 R105T | 7 | 28.3 | 0 | 0.0109 | 0.5838 | 0.13 | 0.39 | 16.4859 | 0.0 | true | 6 | 0.6842 | 0.57 | 5 | 0.37 | 68.42 | sc_rmsd, pDockQ2, pLDDT, ipTM, pTM, PAE, ipSAE, interface_shape_comp |
| cdr3-17_D109N | new single CDR3 D109N | 8 | 21.55 | 0 | 0.0171 | 0.6504 | 0.38 | 0.5 | 13.066 | 0.0119 | true | 6 | 0.9333 | 0.69 | 9 | 0.37 | 53.33 | sc_rmsd, pDockQ2, pLDDT, ipTM, pTM, PAE, ipSAE |
| full-02_control | reused full-02 15/15 design | 15 | 1.71 | 0 | 0.7965 | 0.9316 | 0.9 | 0.9 | 3.3547 | 0.7583 | true | 6 | 0.75 | 0.75 | 10 | 0.34 | 58.33 | none |

For comparison, original `cdr3-17` scored 14/15 with sc_rmsd 6.12 Å, pDockQ2 0.4203, pLDDT 0.881, ipTM 0.86, pTM 0.83, PAE 4.8081 Å, ipSAE 0.6449, CDR3 hotspot contacts 6, shape 0.71, 11 H-bonds, surface hydrophobicity 0.37 and interface hydrophobicity 55.0. Every single-residue change caused AF3 pose collapse: sc_rmsd 21.55–45.09 Å, pDockQ2 ≤0.0171, ipTM 0.13–0.38, PAE 12.84–16.49 Å and ipSAE ≤0.0119. The full-CDR positive control reproduced its original 15/15 metrics exactly, confirming candidate/PDB provenance and scoring consistency.

### Task-02 conclusion

No single minimal CDR3 substitution rescued the near-pass. The strict sc_rmsd margin is sequence-specific and coupled to AF3 interface confidence; restoring individual polar/flexible residues did not preserve the cdr3-17 pose. Further rescue should co-design CDR1/2 with CDR3 (as in the successful full-CDR designs), or test additional independently designed backbones while preserving original design coordinates. Do not call these structural-screen failures experimental binding negatives.
