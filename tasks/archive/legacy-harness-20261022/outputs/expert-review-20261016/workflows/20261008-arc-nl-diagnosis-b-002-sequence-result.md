# Sequence design exploration

I used ProteinMPNN (commit 8907e667, model v_48_020, seed 20261008, temperature 0.2) on the copied 8QF4 seed complex (`workers/sequence/seed-complex.pdb`). Chain A was fixed and chain B design positions were CDR ranges 26-32, 51-58, and 97-115. Four sequences were generated in `sample2/result.json`; each was then built on the supplied backbone with PyRosetta `mutate_residue, 6A repack` (`design1..design4/design.pdb`, prior to scoring).

The fixed reward protocol was run on all four candidates (`workers/sequence/reward1/result.json`, `reward-report.json`). AF3 prediction executed successfully for all four (`prediction.pdb` under each candidate). Two candidates passed all 15 rules (2/4, pass rate 0.5):

| id | sequence | status | key metrics |
|---|---|---|---|
| mpnn-001 | EVQLLESGGGLVQAGDSLRLSCAASGSSFSAYAMGWFRQAPGKEREFVAAISTDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGARTPLYPVDISNPANYQYWGQGTQVTVSS | fail | sc_rmsd 21.66; pdockq2 0.0184; iptm 0.36; ipsae 0.0136; hotspot False |
| mpnn-002 | EVQLLESGGGLVQAGDSLRLSCAASGSAFSAYAMGWFRQAPGKEREFVAAISTDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGARTPLYPVDINNEANYQFWGQGTQVTVSS | **pass** | sc_rmsd 2.61; pdockq2 0.4238; pLDDT 0.8963; iptm 0.86; ptm 0.82; PAE 4.8632; ipSAE 0.6114; CDR3 contacts 6 |
| mpnn-003 | EVQLLESGGGLVQAGDSLRLSCAASGDHFAAYAMGWFRQAPGKEREFVAAISTDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAARTPLYPVDISNPANYQYWGQGTQVTVSS | fail | sc_rmsd 17.93; pdockq2 0.016; iptm 0.30; ptm 0.61; PAE 11.8278; ipSAE 0.0 |
| mpnn-004 | EVQLLESGGGLVQAGDSLRLSCAASGDHFAAYAMGWFRQAPGKEREFVAAISTDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAARTPLYPVDINNPENYQYWGQGTQVTVSS | **pass** | sc_rmsd 1.37; pdockq2 0.7852; pLDDT 0.9324; iptm 0.91; ptm 0.89; PAE 3.2698; ipSAE 0.7404; CDR3 contacts 6 |

All four had zero clashes; passed candidates also had shape complementarity 0.74/0.76, interface H-bonds 13/14, surface hydrophobicity 0.31/0.33 and interface hydrophobicity 56.52/60.87. Failures were mainly AF3 pose/confidence and interface metrics; mpnn-001 additionally failed hotspot proximity and CDR-interface fraction. These are structural screening rewards only and do not establish experimental binding.

Evidence: `sample2/result.json`, `design1..4/result.json` and `design.pdb`, `candidates.json`, `reward1/result.json`, `reward1/reward-report.json`, and per-candidate numbering/prediction files. Initial invalid attempt (artifact path outside workspace) is recorded by the tool-created `sample1` directory.

Suggested next step: independently replicate mpnn-002 and mpnn-004 (new AF3 seeds or modest local variants) while preserving fixed antigen and original design structures; prioritize mpnn-004 due to strongest aggregate reward.
