# Task 04 — ProteinMPNN sequence exploration

**48 unique proposals; 20 unique sequences confirmed IMGT-numberable; 12 unique complete A/B designs freshly evaluated; 2/12 pass all 15 screening gates.** No metrics are missing and no scientific tool call failed. The 2 passing candidates are `mpnn-018` and `mpnn-031`. This is a result for a selected computational subset, not an experimental binding rate or an estimate for all 48 proposals.

## Work performed

The fixed antigen is EGFR domain III chain A from the experimental 4KRL/7D12 seed; hotspots remain A44/A47/A49. ProteinMPNN `v_48_020` generated 32 full-chain sequences at T=0.35, seed 20260929, then 16 framework-only sequences at T=0.2, seed 20261002. The second arm fixed configured CDR positions 26–33, 51–58, 97–113 and cysteines B22/B96. All proposals have 122 canonical residues. The full-chain pool contains 26 two-cysteine and 6 three-cysteine sequences; the constrained pool contains 16 two-cysteine sequences.

Eight manually selected full-chain proposals span pairwise Hamming distances 34–52; four framework proposals span 19–29. Selection was intended to cover sequence chemistry and MPNN score, not to estimate an unbiased pass frequency. The initial low-confidence predictions motivated the CDR-preserving arm. Details and commands are in [exploration-notes.md](exploration-notes.md); native sampling scores are model likelihoods, not binding predictions.

All 20 unique sequences submitted to numbering passed full-domain heavy-chain IMGT numbering. Twelve selected sequences were independently built by the design tool on the experimental backbone before their scoring calls. Reward itself performed fresh AF3 prediction, so all prediction-stage native artifacts are inside the reward directories. The frozen protocol uses target-only MSA, no binder/paired MSA, no templates, AF3 seed 20260929, 10 recycles, 2 diffusion samples with native best-sample selection, and fixed Rosetta seed 20260929.

Original design PDBs were never replaced by AF3 structures. [design-provenance.json](design-provenance.json) verifies that each source design hash equals its reward-input copy and that each design finished before its reward call started. No historical candidate was reused.

## Complete metrics for the two screening passes

| Gate | Required | mpnn-018 | mpnn-031 |
|---|---|---:|---:|
| sc_rmsd | < 6.0 | 3.01 | 4.0 |
| clashes | < 1 | 0 | 0 |
| pdockq2 | > 0.23 | 0.635 | 0.7306 |
| external_plddt | ≥ 0.8 | 0.9202 | 0.927 |
| external_iptm | ≥ 0.75 | 0.82 | 0.87 |
| external_ptm | ≥ 0.8 | 0.88 | 0.9 |
| external_pae | < 8 | 4.9503 | 4.4731 |
| ipsae | ≥ 0.6 | 0.6456 | 0.6991 |
| binder_near_hotspot | = True | True | True |
| cdr3_hotspot_contacts | ≥ 1 | 9 | 6 |
| percent_interface_cdr | ≥ 0.5 | 0.625 | 0.619 |
| interface_shape_comp | ≥ 0.6 | 0.7 | 0.61 |
| interface_hbonds | ≥ 3 | 10.0 | 7.0 |
| surface_hydrophobicity | ≤ 0.4 | 0.32 | 0.38 |
| interface_hydrophobicity | ≥ 45 | 45.83 | 47.62 |

`mpnn-018` has 54 substitutions (18 configured CDR, 36 framework), two cysteines, and MPNN negative log likelihood 0.9025. `mpnn-031` has 59 substitutions (22 CDR, 37 framework), two cysteines, and MPNN negative log likelihood 0.8317. Their complete sequences are in [screening-pass.fasta](screening-pass.fasta) and all scored sequences and original structures are indexed in [candidates.json](candidates.json) and [candidates_fw.json](candidates_fw.json).

## Every evaluated candidate and failed gates

| Candidate | Gates passed | sc_rmsd Å | ipTM | ipSAE | Failed gates |
|---|---:|---:|---:|---:|---|
| mpnn-001 | 4/15 | 11.75 | 0.19 | 0.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| mpnn-003 | 4/15 | 20.2 | 0.19 | 0.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity |
| mpnn-006 | 6/15 | 15.27 | 0.61 | 0.2271 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_hydrophobicity |
| mpnn-011 | 5/15 | 22.18 | 0.18 | 0.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr |
| mpnn-018 | 15/15 | 3.01 | 0.82 | 0.6456 | None |
| mpnn-026 | 4/15 | 25.26 | 0.22 | 0.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| mpnn-031 | 15/15 | 4.0 | 0.87 | 0.6991 | None |
| mpnn-032 | 9/15 | 3.3 | 0.57 | 0.1314 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hydrophobicity |
| mpnn-fw-004 | 9/15 | 13.33 | 0.22 | 0.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| mpnn-fw-008 | 7/15 | 13.16 | 0.27 | 0.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, interface_hydrophobicity |
| mpnn-fw-011 | 7/15 | 15.85 | 0.18 | 0.0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr |
| mpnn-fw-013 | 4/15 | 20.39 | 0.23 | 0.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp |

Exact full 15-metric vectors, native checks and failure counts are preserved in [metrics.csv](metrics.csv), [combined-results.json](combined-results.json), [reward_batch8/reward-report.json](reward_batch8/reward-report.json), and [reward_fw_batch4/reward-report.json](reward_fw_batch4/reward-report.json). Both reward reports declare complete batches (8/8 and 4/4 evaluated, respectively).

The dominant failures were pDockQ2, ipTM, pTM, mean PAE and ipSAE (10/12 candidates each), followed by sc_rmsd (9/12). All 12 passed clashes, interface hydrogen-bond count and surface hydrophobicity. Framework-only candidates all failed pose agreement and confidence gates despite retaining the configured CDR sequence. The lowest-MPNN-score full-chain candidate (`026`) also failed 11 gates; sequence likelihood alone did not identify the two screen passes.

## Interpretation and next steps

Full-chain sampling found two distinct candidates whose predicted complexes retain the intended hotspot patch and agree with the independently built design pose. The CDR-preserving arm did not reproduce those outcomes in its four selected candidates, so future computational work should focus on the two passing sequence backgrounds rather than general framework-only resampling.

`018` has stronger geometry margins (sc_rmsd 3.01 Å, shape 0.70), but interface hydrophobicity is only 0.83 percentage points above its threshold and ipSAE is 0.0456 above threshold. `031` has stronger AF3 confidence but shape 0.61 and surface hydrophobicity 0.38 are close to their thresholds. Follow-up can test conservative sequence changes around these specific limitations while preserving the crystal-derived pose and promising CDR3 backgrounds, with fresh inference and no AF3 coordinate backfill. Both sequences warrant independent assessment of expression/stability and actual EGFR binding before any biological claim.

The shared current-run known 7D12 seed control had selected ipTM=0.16 and pTM=0.64 (see [../round1-interim-feedback.md](../round1-interim-feedback.md)). Therefore confidence-gate failure here does not establish absent binding, and passing does not establish experimental affinity. The isolated domain-III construct omits full-length EGFR, glycans and membrane context. The selected 12-candidate subset and single fixed AF3 seed do not support an experimental success-rate estimate.

## Evidence and execution notes

- Native MPNN input masks, backbone, FASTA and score NPZs: [mpnn_all_t035_n32](mpnn_all_t035_n32/) and [mpnn_fw_t020_n16](mpnn_fw_t020_n16/).
- Pool statistics and exact mutation counts: [sequence-analysis.json](sequence-analysis.json); generating script [analyze_sequences.py](analyze_sequences.py).
- Design and numbering artifacts: `design_*` and `number_*` directories; complete reward numbering, AF3 inputs/outputs, ipSAE files, relaxed geometry and input design copies: `reward_batch8/candidates/*` and `reward_fw_batch4/candidates/*`.
- Code for constrained-arm construction and report aggregation: [prepare_framework.py](prepare_framework.py), [aggregate_results.py](aggregate_results.py), [write_report.py](write_report.py).
- The initial shell command `python` was unavailable; tool help and every actual scientific operation used `/usr/bin/python3`. This caused no loss of scientific artifacts. Scientific sample, numbering, design and reward calls all completed successfully. No candidate was silently dropped after scoring.
- The full-chain reward batch took 1723.354 s and the framework batch took 891.154 s. These elapsed times include their own complete sequential evaluation pipelines; batches overlapped on separate leased GPUs.
