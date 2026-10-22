# Chemistry worker result: CEP164 NTD VHH local-contact designs

## Scope and fixed evidence

I analyzed the prepared 7O0S experimental A/B coordinates (`/data/fenyiliu/kangti/targets/cep164-ntd/seed-complex.pdb`, SHA256 `70d644397a1c2664cb8b02ac1aafa1ea4dc74db2106c2d5202bc92b15ac174a2`) before making designs. All designs use fixed antigen A and a single 117-residue VHH B. The contact/SASA script and complete values are in [contact_map.py](scripts/contact_map.py) and [seed-contact-map.json](analysis/seed-contact-map.json). The fixed A6–B49 Asp/A6–B36 Tyr network, A21–B106 Tyr/Tyr plus A27/B106 polar contact, and B102 Arg network were retained as anchor evidence. A1 contacts are near the observed N terminus and were not optimized because the prepared A construct omits the upstream Met and source waters.

The source 7O0S CIF was checked for omitted crystal water. [source-water-diagnostic.json](analysis/source-water-diagnostic.json) records water A209 at 2.511 Å from B32 Ser OG and water B226 at 2.945 Å from B32 OG / 2.743 Å from A65 Gln OE1 / 3.030 Å from B95 Asn OD1. B99 also has a nearby source water (3.269 Å to B99 CG1, 2.787 Å to A15 Glu OE1). Consequently, a dry-model loss of a B32 OH contact cannot be called a proven unsatisfied polar group. See [stage-03-water-correction.md](analysis/stage-03-water-correction.md).

## Designs and independent diagnostics

Five one-site variants were built first with the pinned design adapter (PyRosetta `mutate_residue`, 6 Å repack, seed 20260929), before any corresponding prediction: S32T, S32A, V99T, F104Y, A103V. Inputs, commands, and design structures are in [local-proposals-01.json](inputs/local-proposals-01.json) and `design-*-01/design.pdb`; design method/energy records are in each `result.json`. Independent dry full-atom checks are in [local-diagnostics-01.json](analysis/local-diagnostics-01.json).

- S32T introduced no side-chain hydrogen bond and increased the local site energy (+1.243 REU in the built model); it was retained as an unscored proposal.
- S32A removed the B32 OH while retaining the B32/B97 backbone pairing. Because of the source-water result, this is a water-network removal/hydrophobic perturbation hypothesis, not a confirmed affinity improvement.
- V99T changed the side-chain contact geometry near A15 Glu but did not produce a new side-chain hydrogen bond in the built model.
- F104Y put the new OH at 2.512 Å from A53-Ile O and 2.758 Å from its side-chain carbon in the repacked design; it was treated as overpacked and not submitted to fixed reward.
- A103V put a new CG2 at 2.527 Å from A63-Pro CB and had a large local site energy increase (+30.189 REU); it was not submitted to fixed reward.

Because water suggested an alternative polar hypothesis, S32N was then built independently (same design adapter/seed) before its AF3 run. Its design structure is `design-s32n-01/design.pdb`; input and pre-reward hash are in [reward-round02.json](inputs/reward-round02.json) and `pre-reward-s32n-sha256.txt`.

## Fixed reward results

The exact frozen reward protocol was used for each submitted candidate, with fresh AF3 inference and Rosetta geometry. Full artifacts and provenance are in [reward-round01/reward-report.json](reward-round01/reward-report.json), [reward-round02/reward-report.json](reward-round02/reward-report.json), and their `metrics.json` files.

| candidate | result | sc_rmsd | pDockQ2 | ipTM | ipSAE | shape | hbonds | surface hydro | interface hydro |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| chem_s32a | 15/15 pass | 1.84 | 0.3842 | 0.86 | 0.7767 | 0.66 | 14 | 0.38 | 46.88% |
| chem_v99t | 14/15; failed interface_hydrophobicity | 2.32 | 0.3058 | 0.84 | 0.7371 | 0.66 | 12 | 0.37 | 40.00% |
| chem_s32n | 15/15 pass | 1.70 | 0.5418 | 0.88 | 0.8042 | 0.63 | 18 | 0.38 | 45.45% |

All other fixed checks (clashes, pLDDT, pTM, PAE, hotspot proximity, CDR3 hotspot contacts, percent-interface CDR) passed for all three submissions. These structural-screening outcomes are not measured affinity or a cellular/TTBK2 functional result.

## Mechanism check after AF3/Rosetta

I compared saved prediction/relaxed PDBs independently in [af3-contact-comparison.json](analysis/af3-contact-comparison.json) and [final-mechanism-diagnostic.json](analysis/final-mechanism-diagnostic.json). In selected relaxed AF3 models:

- Reference B32 Ser keeps a 3.957 Å minimum to A65 Gln OE1; S32A replaces this with a nonpolar CB contact at 3.972 Å.
- S32N prediction briefly places B32 ND2 at 3.736 Å from A65 OE1, but the selected relaxed S32N model shifts the closest B32 atom to A65 OE1 to 5.292 Å. Its observed new B32 side-chain hydrogen bond is intrachain B32 Asn ND2 → B31 Asn OD1 (2.658 Å, independent PyRosetta HBondSet); no direct B32–A65 hydrogen bond was identified. It therefore supports increased local polar-network capacity/alternative intrachain packing, not the originally proposed direct Gln65 water replacement.
- B32 backbone/B97 pairing persists in all saved models. The A21–B106 Tyr/Tyr contact remains close in S32N (2.316 Å) and S32A is less close (2.880 Å in the selected relaxed models); this is a model-specific contact difference, not an affinity measurement.

## Limitations and next step

The fixed reward uses a dry prepared complex, a frozen target-only MSA, and a best AF3 sample; interface hydrophobicity is defined by the protocol's 4 Å all-PDB-atom contact convention. S32A and S32N passing all structural rules should be reported as research candidates. S32N has the strongest fresh AF3 screening numbers in this local set, but its mechanism is not a direct A65-Gln hydrogen bond and its interface hydrophobicity is exactly near the threshold. S32A is a useful water-network deletion comparison. V99T is an unmeasured polar comparison variant that failed only the 40.00% interface-hydrophobicity rule; it is not an experimental negative. F104Y and A103V remain constructed but unscored due to local overpacking. Experimental binding assays would be needed to distinguish water-mediated recognition from dry-model packing and to test any affinity claim.

## Tool status and retained failures

All six built variants and all three fixed reward submissions completed. No missing fixed metrics or numbering failures occurred. No dependencies were installed, and shared source/environment files were read only. The initial standalone contact-comparison JSON dump failed because BioPython returned a NumPy float32; it was corrected with explicit float conversion and rerun successfully. That script failure does not affect fixed rewards. Its record is retained in analysis/diagnostic-failure-01.json. Source-water and saved-structure diagnostics were read-only and no submitted design was replaced with an AF3 output.
