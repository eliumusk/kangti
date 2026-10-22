# Interface chemistry exploration result

Completed 12 fresh hypothesis-driven variants in two fixed six-candidate reward batches. **0/12 pass all 15 rules; E44Q and E102Q each pass 14/15, failing only interface hydrophobicity (36.36%, required ≥45%).** Every candidate has all 15 measured metrics; no unavailable values, numbering failures, design failures, or reward failures occurred. No experimental binding measurement was made. The exact prepared construct and every variant have unknown experimental binding.

The unchanged-sequence baseline is transparently reused from this run, at `workers/conservative_cdr/reward_seed/reward-report.json` and `metrics.json`: 6/15 pass, sc_rmsd 18.40 Å, ipTM 0.31, ipSAE 0.0142. No historical candidate or historical score was used. E102Q overlaps the conservative worker's same-run sequence proposal and is a replication/construction comparison, not another unique sequence in the combined campaign. Its entire metric vector, including sc_rmsd 1.32 Å, matches candidate `cdr3_E102Q` in `workers/conservative_cdr/reward_c/reward-report.json` exactly.

## Contact diagnosis and independent structural evidence

Custom heavy-atom distance analysis reproduces **22 cross-chain atom pairs <2.3 Å** in the unmodified composite: E107 OE2–B33 T CB 0.2496 Å, M115 SD–B59 W CD1 0.4755 Å, and Q136 OE1–B100 G CA 1.6481 Å are major examples. E107 also overlaps B33 backbone atoms. This means side-chain substitutions alone cannot repair the exact fixed-antigen, fixed-backbone pose. These are diagnostic all-heavy-atom overlaps; the fixed reward `clashes` rule instead counts Cα clashes in the relaxed AF3 prediction.

| Hotspot | Original 9H1F diagnostic geometry, mapped to run numbering | Transferred NMR composite | Interpretation |
|---|---|---|---|
| A107 E | OE1–B53 S OG 2.7722 Å; OE1–B33 T OG1 2.7870 Å | OE2–B33 T CB 0.2496 Å; charged R32 terminal group ≥6.51 Å | Original polar network becomes an overlap; proximity here cannot be counted as a favorable H bond. |
| A114 K | NZ–B33 T OG1 3.1162 Å | NZ–B99 V CG1 3.2688 Å | Proposed acceptor substitution at V99 tests the transferred local environment; it may disrupt the parent-like network. |
| A122 D | OD2–B45 R NH1 2.8108 Å | OD2–B45 R NH1 3.8015 Å; B44 E charged oxygen 5.3621 Å | Framework R45 provides the main source salt-pair geometry; E44Q tests nearby charge neutralization. |

The original source has zero atom pairs <2.3 Å under the same script. After the provenance's global transfer, source-vs-NMR E107 CA displacement is 3.4244 Å, K114 NZ 4.7177 Å, and M115 SD 5.9776 Å. Thus the transferred coordinate problem is not evidence that the published B12/CFL1 pair lacks binding.

At a diagnostic 6 Å minimum-heavy-atom cutoff, the original source interface contains 14 configured CDR residues out of 21 binder interface residues; the composite contains 14/28. These counts are separate from the official relaxed-prediction metric and do not predict its value. B44 and B59 are outside the actual ANARCII CDR lists for this panel. All 12 number as full 114-aa heavy-chain single domains, with the supplied CDR/CDR3 local positions unchanged.

Raw-coordinate Shrake–Rupley SASA (960 points, 1.4 Å probe) gives A107 isolated/complex SASA 151.08/15.19 Å²; A122 100.72/21.56 Å²; A114 29.07/12.80 Å². These burial estimates are distorted by the composite overlaps. B102 E remains mostly exposed (159.36/136.35 Å²), and its closest like-charge terminal contact to A142 E is 6.1538 Å; E102 charge swaps were exploratory rim controls, not proof of a buried electrostatic defect.

A shared construction concern was checked independently: B22–B96 sulfur separation is 3.9829 Å in the prepared seed and 3.9827 Å in the published-source coordinates. This is a coordinate/chemical-state diagnostic, not evidence of the experimental oxidation state. Canonical atom completeness alone does not establish a correctly formed disulfide.

Evidence: `seed_contacts.json`, `source_9H1F_contacts.json`, `source_comparison.json`, `disulfide_diagnostic.json`, and scripts `contact_analysis.py` / `source_comparison.py`. `literature/source_9H1F_renumbered_for_analysis_only.pdb` retains source internal gaps and is explicitly diagnostic-only; it was never submitted as a design.

## Construction and panel

Every variant was constructed before reward from `inputs/seed-complex.pdb` using the fixed built-in `design` operation (PyRosetta `mutate_residue`, 6 Å repack, seed 20260929). The built-in operation can repack antigen side chains. Its original output is preserved at `designs/<id>/design.pdb`; exact source A heavy-atom records were then restored in the separate submitted `designs/<id>/fixed_antigen_design.pdb`. B heavy atoms from the build were retained. No AF3 coordinates entered construction or were copied back into designs.

`panel_manifest_submitted.json` contains all full sequences, mutations, hypotheses and source paths; `candidates_batch_1.json` / `candidates_batch_2.json` are the exact reward inputs. `construction_audit.json` and `final_audit.json` confirm complete canonical A/B heavy atoms, exact original A preservation, full-domain IMGT numbering, all 15 metrics present, and reward design hashes equal to the pre-existing submitted structures.

| Candidate | Mutations / purpose | Passed rules | sc_rmsd Å | ipTM | ipSAE | Interface hydrophobicity % |
|---|---|---:|---:|---:|---:|---:|
| ia_t33s | T33S | 6/15 (fail) | 5.78 | 0.46 | 0.0582 | 44.00 |
| ia_t33g | T33G | 7/15 (fail) | 6.86 | 0.50 | 0.1503 | 38.10 |
| ia_v99d | V99D | 7/15 (fail) | 8.67 | 0.15 | 0.0000 | 33.33 |
| ia_v99n | V99N | 7/15 (fail) | 21.25 | 0.20 | 0.0000 | 60.00 |
| ia_e102q | E102Q | 14/15 (fail) | 1.32 | 0.88 | 0.7492 | 36.36 |
| ia_e102k | E102K | 6/15 (fail) | 15.49 | 0.21 | 0.0109 | 54.55 |
| ia_w59f | W59F | 12/15 (fail) | 8.43 | 0.79 | 0.5509 | 54.55 |
| ia_e44q | E44Q | 14/15 (fail) | 1.42 | 0.89 | 0.7696 | 36.36 |
| ia_e102y | E102Y | 5/15 (fail) | 58.20 | 0.13 | 0.0000 | 52.38 |
| ia_t33s_v99d | T33S,V99D | 8/15 (fail) | 16.15 | 0.26 | 0.0143 | 48.15 |
| ia_v99d_e102q | V99D,E102Q | 5/15 (fail) | 63.90 | 0.16 | 0.0000 | 40.00 |
| ia_t33s_w59f_v99d | T33S,W59F,V99D | 7/15 (fail) | 19.97 | 0.25 | 0.0125 | 44.00 |

T33S/G tested side-chain-volume reduction near E107; W59F reduced aromatic volume near M115; V99D/N tested charged/neutral acceptors near K114; E102Q/K/Y tested neutralization, charge reversal, and aromatic/H-bond balance; E44Q tested framework acidic-charge neutralization near D122. Three combinations tested whether the local changes add coherently. Full per-candidate hypotheses are retained in the manifest.

All raw submitted designs retain 14–24 atom pairs <2.3 Å; T33G reduces the count from 22 to 14 but cannot remove backbone overlap. W59F has 24, despite its smaller ring system. V99D places OD2 2.4114 Å from K114 NZ in the submitted model, but this attractive local contact does not predict a favorable full-complex AF3 result. `submitted_design_diagnostics.json` preserves these results. Low sc_rmsd for E44Q/E102Q is therefore not a certificate of physically clean original design coordinates.

## Full fixed-gate results for the leading diagnostic candidates

| Rule | Fixed criterion | E44Q | E102Q | W59F |
|---|---|---:|---:|---:|
| sc_rmsd | lt 6.0 | 1.42 | 1.32 | 8.43 **FAIL** |
| clashes | lt 1 | 0 | 0 | 0 |
| pdockq2 | gt 0.23 | 0.7105 | 0.6869 | 0.3698 |
| external_plddt | ge 0.8 | 0.913 | 0.905 | 0.8911 |
| external_iptm | ge 0.75 | 0.89 | 0.88 | 0.79 |
| external_ptm | ge 0.8 | 0.89 | 0.88 | 0.83 |
| external_pae | lt 8 | 4.8754 | 5.1778 | 6.3654 |
| ipsae | ge 0.6 | 0.7696 | 0.7492 | 0.5509 **FAIL** |
| binder_near_hotspot | eq True | True | True | True |
| cdr3_hotspot_contacts | ge 1 | 3 | 4 | 1 |
| percent_interface_cdr | ge 0.5 | 0.5909 | 0.5909 | 0.2727 **FAIL** |
| interface_shape_comp | ge 0.6 | 0.67 | 0.64 | 0.77 |
| interface_hbonds | ge 3 | 10.0 | 12.0 | 3.0 |
| surface_hydrophobicity | le 0.4 | 0.39 | 0.4 | 0.38 |
| interface_hydrophobicity | ge 45 | 36.36 **FAIL** | 36.36 **FAIL** | 54.55 |

Complete gate values and raw values for all 12 candidates are in `summary.json`, with a flat full-metric table in `all_metrics.tsv`. Authoritative reports and metric provenance are `reward_batch_1/{reward-report.json,metrics.json}` and `reward_batch_2/{reward-report.json,metrics.json}`. Every rule used the immutable context thresholds. Predictions used the frozen target MSA, no binder/paired MSA or templates, seed 20260929, 10 recycles, two diffusion samples, native best sample selection, and the pinned single-relax protocol. These are one fixed prediction protocol's results, not estimates of experimental affinity or reproducibility across prediction seeds.

The score's dependency matters: design coordinates affect `sc_rmsd`; the other eight geometry rules operate on the relaxed AF3 prediction. Six confidence/interface-uncertainty metrics come from AF3/ipSAE. AF3 inference consumes sequence and frozen target MSA, not the submitted design pose. Thus the original design's severe atomic overlaps can coexist with zero fixed-score Cα clashes.

E44Q's relaxed prediction restores E107–B53 S OG proximity (2.7702 Å) and K114–B33 T OG1 proximity (2.8275 Å), but D122's closest binder heavy atom is B45 R CB at 5.2992 Å. Q44 itself instead approaches A2 backbone N through OE1 at 2.9495 Å. The observed improvement therefore does not establish the original hypothesized direct D122 mechanism. E102Q similarly preserves E107–T33 and K114–T33 polar geometry. W59F achieves shape complementarity 0.77 but shifts toward framework contacts, with CDR interface fraction 0.2727 and D122 minimum separation 5.9578 Å. `prediction_contact_summary.json` and `prediction_diagnostics/` hold the extra contact analyses; atom proximity is not itself an H-bond assignment.

V99D alone produces low ipTM 0.15 and ipSAE 0; V99D+E102Q loses the otherwise strong E102Q prediction, reaching sc_rmsd 63.90 Å and no hotspot/CDR3 contact gate. E102Y likewise has sc_rmsd 58.20 Å and fails hotspot coverage. These combinations show nonadditivity in this calculation. They do not measure biochemical epistasis.

## Sources, failures, and recommendation

Independent public sources were retrieved and retained in `literature/` with URLs/timestamps in `literature/sources.json`: [RCSB 9H1F](https://www.rcsb.org/structure/9H1F), [RCSB entry API](https://data.rcsb.org/rest/v1/core/entry/9H1F), and [PubMed 40064451](https://pubmed.ncbi.nlm.nih.gov/40064451/) / [DOI 10.1016/j.bcp.2025.116866](https://doi.org/10.1016/j.bcp.2025.116866). The Europe PMC core record preserves the abstract. It reports parent B12 approximately 27 nM and a 1.8 Å crystal structure and describes actin-related assays. Those published parent-pair experiments do not label this exact prepared construct or any variant. The 1Q8G NMR source is described by DOI 10.1074/jbc.M310148200 (PubMed 14627701), as recorded in input provenance; that paper was not independently retrieved here.

Both reward batches and all 12 builds completed; no metrics are missing. Non-scientific shell lookup/diagnostic errors are retained in `failures.md`. Scripts, command stdout/stderr, calls, invocation parameters, tool process logs, original builds, submitted PDBs, AF3 outputs, ipSAE outputs and relaxed predictions remain on disk. No dependencies were installed or shared environments modified. Custom work was CPU-only; fixed reward used the provided GPU lease mechanism.

**Next step:** retain E44Q and E102Q as the best local follow-up sequences, while keeping their formal status **fail**. First repair original design geometry independently of AF3, including the source disulfide geometry and steric overlaps; the pose worker's audited independent constructions are possible new source backbones. Any follow-up hydrophobic-balance substitutions should preserve the source-like E107/T33/S53 and K114/T33 polar network and be evaluated as a fresh panel. The current 36.36% value is 8 hydrophobic residues out of a 22-residue predicted interface; even one isolated polar-to-hydrophobic substitution may not satisfy 45% if the interface set stays fixed, and increasing exposed hydrophobicity risks the ≤0.40 surface gate. Avoid assuming additive improvements or changing the fixed rule to select a pass. Keep experimental validation of the prepared construct separate from this structural screen.
