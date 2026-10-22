# Task 04 broad orthogonal VHH sequence exploration

Generated 8 ProteinMPNN VHH sequence proposals over CDR1 (26-33), CDR2 (51-58), and CDR3 (97-115), fixed ARC N-lobe chain A and H11 backbone. Sampling used seed 42, temperature 0.2; complete A/B design structures were then built by PyRosetta mutate/repack before scoring. Candidate source is [sample3/sequences.json](sample3/sequences.json), design structures/results are `designA1..designA8/`, and reward input is [candidates.json](candidates.json).

Reward was run with fresh AF3 inference and Rosetta using [reward1/result.json](reward1/result.json), [reward1/reward-report.json](reward1/reward-report.json), and [reward1/metrics.json](reward1/metrics.json). All 8 candidates were evaluated; 6 passed all 15 structural screening rules (75% pass rate): vhh04-01, vhh04-03, vhh04-04, vhh04-05, vhh04-06, vhh04-07. Representative passing metrics: sc_rmsd 2.01–2.49 A, pdockq2 0.7114–0.8391, ipSAE 0.6821–0.7969, external pLDDT 0.9155–0.9355, interface H-bonds 14–17.

Unmet rules: vhh04-02 failed sc_rmsd 6.82, pdockq2 0.1204, external ipTM 0.60, external pTM 0.76, ipSAE 0.1364, interface hydrophobicity 39.13%; vhh04-08 failed sc_rmsd 7.96 and ipSAE 0.4689. No clashes or hotspot-contact failures occurred. These are reward-screen metrics only and do not establish experimental binding.

Command/failure logs: `logs/sample1.log` (workspace/source path failures), `logs/design*.log` (initial duplicate-directory failures), and tool process logs under `sample3/`, `designA*/`, and `reward1/`. Initial sample attempts failed because artifact paths left workspace and target source was outside workspace; rerun omitted `--source` to use configured seed. Original design PDBs remain separate from AF3 `prediction.pdb` outputs under `reward1/candidates/*`; prediction structures were not used as designs.

Next step: retain passing sequence diversity and optionally rescore a smaller panel with altered CDR charge/aromatic balance; preserve complete design structures and provenance.
