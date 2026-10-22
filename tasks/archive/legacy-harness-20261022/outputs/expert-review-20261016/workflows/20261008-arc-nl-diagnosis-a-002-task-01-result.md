# Task 01 result

Generated 8 focused ProteinMPNN proposals mutating CDR positions around ARC hotspots (A13/A16/A35 context), then built original design structures by PyRosetta mutate+6A repack and evaluated fixed Reward.

Evidence: `inspect-seed/result.json`; `sample-01/result.json`; `design-mpnn-001..008/result.json` and `design-mpnn-*/design.pdb`; aggregate `reward-01/result.json`, `reward-01/metrics.json`, `reward-01/reward-report.json`. AF3 predictions are retained under `reward-01/candidates/*/prediction.pdb` and were not submitted as design structures.

Reward version `germinal-af3-arc-nl-target-msa-screening-20261003`, evaluated 8/8, passed 3 (0.375).

- **mpnn-001**: fail; failed: ipsae
- **mpnn-002**: fail; failed: sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity
- **mpnn-003**: pass; failed: none
- **mpnn-004**: pass; failed: none
- **mpnn-005**: fail; failed: sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae
- **mpnn-006**: fail; failed: sc_rmsd, interface_hydrophobicity
- **mpnn-007**: pass; failed: none
- **mpnn-008**: fail; failed: sc_rmsd, external_ptm, external_pae, ipsae

Failed-rule counts: sc_rmsd=4, clashes=0, pdockq2=2, external_plddt=2, external_iptm=2, external_ptm=3, external_pae=3, ipsae=4, binder_near_hotspot=1, cdr3_hotspot_contacts=1, percent_interface_cdr=1, interface_shape_comp=0, interface_hbonds=0, surface_hydrophobicity=0, interface_hydrophobicity=2

Passing designs were mpnn-003, mpnn-004, and mpnn-007. Most severe failures were mpnn-002 and mpnn-005 with large sc_rmsd/interface confidence losses. No affinity assay is available; Reward is a computational screen only.
