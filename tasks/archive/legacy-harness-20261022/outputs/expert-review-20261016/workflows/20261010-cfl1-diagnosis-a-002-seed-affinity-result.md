# CFL1 VHH seed-preserving affinity exploration

## Scope and fixed inputs

- Target: human cofilin-1 (CFL1), antigen chain A; binder chain B is the transferred 114-aa Sybody B12 VHH.
- Seed sequence: `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA`.
- Fixed hotspot context: A107, A122 and A114; fixed target sequence and fixed AF3/Rosetta reward protocol from `context.json`.
- The shared target input was copied into the task workspace as `workers/seed-affinity/attempts/input-seed/seed-complex.pdb`; no target or old-run files were modified.
- Initial numbering and chain inspection succeeded in `workers/seed-affinity/attempts/number-seed-v2/result.json` and `workers/seed-affinity/attempts/inspect-seed-v2/result.json`. ANARCII 2.0.8 returned IMGT-numberable VHH and the expected A/B sequences.

## Methods and retained artifacts

- Every design used the original seed-complex backbone and PyRosetta `mutate_residue, 6A repack`, seed `20260929`; design metadata and original coordinates are in `workers/seed-affinity/attempts/design-*/`.
- Every reward call used new AF3 inference plus the fixed geometric/Rosetta measurements. AF3 prediction coordinates were not used as submitted design coordinates.
- Tool and environment details are recorded in each `call.json`, `invocation.json`, `request.json`, `metrics.json` and reward report under the corresponding reward directory. Reward version was `germinal-af3-cfl1-target-msa-screening-20261003`; no metric was unavailable in completed batches.

## Iteration 1: restrained CDR variants

The batch input is `workers/seed-affinity/attempts/reward-candidates-v2.json`; final results are in `workers/seed-affinity/attempts/reward-round1-v2/result.json` and `reward-report.json`.

| Candidate | Sequence changes | Submitted design structure | Result |
|---|---|---|---|
| `seed_reference` | none; reference only, not assumed positive | `workers/seed-affinity/attempts/design-seed_reference/design.pdb` | fail; 6/15 hard rules passed |
| `cdr1_S26Y` | IMGT S26Y; design metadata reports source index S25Y because of ANARCII gaps | `workers/seed-affinity/attempts/design-cdr1_S26Y/design.pdb` | fail only `sc_rmsd=10.96` and `percent_interface_cdr=0.25` |
| `cdr2_E51Q_E57Q` | IMGT E51Q + E57Q; source indices E46Q + E52Q | `workers/seed-affinity/attempts/design-cdr2_E51Q_E57Q-v2/design.pdb` | **pass, 15/15** |
| `cdr3_D98N_T99S` | intended IMGT CDR3 changes; source indices D90N + A92S in design metadata | `workers/seed-affinity/attempts/design-cdr3_D98N_T99S/design.pdb` | severe interface loss: `sc_rmsd=58.1`, `pdockq2=0.0103`, `ipsae=0`, no hotspot proximity/contacts |
| `cdr2_W52Y_cdr3_D98N` | intended CDR2/CDR3 changes; source indices W47Y + D90N | `workers/seed-affinity/attempts/design-cdr2_W52Y_cdr3_D98N/design.pdb` | fail 8 rules; `sc_rmsd=4.7`, but `pdockq2=0.0154`, `ipsae=0`, `interface_shape_comp=0.57` |

Round-1 batch summary: 5 evaluated, 1 passed, pass rate 0.20, no unavailable metrics. The seed reference itself failed `sc_rmsd=18.4`, `pdockq2=0.03`, external ipTM/pTM/PAE, IPSAE, CDR-interface fraction, shape complementarity and surface hydrophobicity. This is structural-screen evidence only and is not an experimental binding-negative label.

The exact round-1 sequences are preserved in `workers/seed-affinity/attempts/reward-candidates-v2.json`; in order, they are seed/reference, S26Y, E51Q+E57Q, D98N+T99S, and W52Y+D98N variants. The exact sequence for every scored item is therefore available in the submitted reward input, while the round-2 exact sequences are listed below.

The successful `cdr2_E51Q_E57Q` round-1 metrics were: `sc_rmsd=3.32`, `pdockq2=0.5396`, external pLDDT `0.9005`, ipTM `0.82`, pTM `0.85`, PAE `5.5252`, IPSAE `0.6020`, hotspot proximity true, CDR3 hotspot contacts `4`, CDR-interface fraction `0.50`, shape complementarity `0.72`, interface H-bonds `8`, surface hydrophobicity `0.39`, and interface hydrophobicity `50.0`.

## Iteration 2: focused E51Q/E57Q ablation

The corrected equal-length designs and batch input are under `workers/seed-affinity/attempts/design-round2-*-v2/` and `workers/seed-affinity/attempts/reward-candidates-round2-v2.json`. Results are in `workers/seed-affinity/attempts/reward-round2-v2/result.json` and `reward-report.json`.

| Candidate | Exact sequence | Result |
|---|---|---|
| `cdr2_E51Q` | `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKERQWVAAIESHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | fail: `sc_rmsd=20.08`, `pdockq2=0.0115`, pLDDT `0.6841`, ipTM `0.17`, PAE `15.8522`, IPSAE `0`, CDR-interface fraction `0.20`, surface hydrophobicity `0.45` |
| `cdr2_E57Q` | `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIQSHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | fail only `interface_hydrophobicity=34.78` vs threshold `45`; all other 14 rules passed |
| `cdr2_E51Q_E57Q_recheck` | `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKERQWVAAIQSHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | fail only `interface_hydrophobicity=40.91` vs threshold `45`; all other 14 rules passed |

The best single-mutant metrics for `cdr2_E57Q` were `sc_rmsd=1.34`, `pdockq2=0.7254`, pLDDT `0.9100`, ipTM `0.89`, pTM `0.88`, PAE `5.0242`, IPSAE `0.7588`, hotspot proximity true, CDR3 hotspot contacts `2`, CDR-interface fraction `0.6087`, shape complementarity `0.71`, H-bonds `10`, surface hydrophobicity `0.38`, and interface hydrophobicity `34.78`. The independent confirmation is `workers/seed-affinity/attempts/reward-E57Q-replicate/result.json`; it reproduced exactly the same values and the same single failed rule.

The first attempted E51Q/E57Q design had a length error and was preserved rather than overwritten: `workers/seed-affinity/attempts/design-cdr2_E51Q_E57Q/error.json`. The initial reward validation failure is preserved in `workers/seed-affinity/attempts/reward-round1/error.json`.

## Interpretation

- The strongest reproducible structural-screen signal is IMGT CDR2 E57Q (source sequence index E52): it preserves the pose and all interface-quality/hotspot rules, but lowers the configured interface-hydrophobicity metric below its hard threshold.
- E51Q alone is not supported: it destabilized or redirected the predicted complex across multiple independent metrics. The original round-1 two-mutation candidate passed once, but its independent combination recheck retained good geometry and failed only interface hydrophobicity; this indicates the combination is promising but AF3/relax output and hard-gate outcome can vary between sequences/rounds.
- CDR3 edits tested here were rejected because they moved away from the target interface or lost hotspot contacts. CDR1 S26Y improved most interaction-confidence metrics but did not satisfy the fixed RMSD and CDR-interface-fraction gates.
- These are computational structural-screen outcomes, not experimental affinity measurements. The transferred seed complex is not experimentally validated, and neither positive nor failed reward status establishes binding experimentally.

## Next steps

1. Experimentally test `cdr2_E57Q` first, alongside the original B12 seed and the round-1 `cdr2_E51Q_E57Q` construct as separate constructs; do not infer affinity from the reward pass/fail.
2. If another computational round is warranted, make only surface/interface hydrophobicity-focused substitutions around the E57Q design while preserving its observed pose and hotspot contacts; score each new original design structure independently.
3. Avoid further CDR3 remodeling until a rebuilt backbone/pose or experimental epitope evidence supports it; the tested CDR3 changes were not seed-preserving in the fixed screen.

## Follow-up task 02: hydrophobicity rescue around reproducible E57Q

This follow-up used only new task-02 artifact directories and retained the fixed antigen, numbering and reward protocol. The baseline E57Q reference was not resubmitted in this batch because it had already been independently reproduced twice at 14/15 rules; the new candidates were compared against that evidence. Original design coordinates came from the seed complex and PyRosetta mutation/repack, not AF3 predictions.

The reward input is `workers/seed-affinity/task-02/reward-candidates.json`; the complete fixed-protocol result is `workers/seed-affinity/task-02/reward-round1/result.json` and `reward-report.json`. The batch evaluated 3/3 candidates, had no unavailable rules, and passed 0/3.

| Candidate | Exact sequence | Original design structure | Reward outcome |
|---|---|---|---|
| `E57Q_W52Y` | `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWYAAIQSHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | `workers/seed-affinity/task-02/designs/E57Q_W52Y/design.pdb` | fail: `interface_shape_comp=0.57` and `interface_hydrophobicity=43.48`; pose/confidence remained strong (`sc_rmsd=1.71`, `pdockq2=0.5665`, ipTM `0.86`, PAE `5.4719`, IPSAE `0.7089`) |
| `E57Q_S26Y` | `QVQLVESGGGLVQAGGSLRLSCAASYFPVNHRTMAWYRQAPGKEREWVAAIQSHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | `workers/seed-affinity/task-02/designs/E57Q_S26Y/design.pdb` | hydrophobicity passed at `62.5`, but major pose/interface losses: `sc_rmsd=55.71`, `pdockq2=0.0132`, ipTM `0.19`, pTM `0.59`, PAE `13.7617`, IPSAE `0`, hotspot proximity false, CDR3 contacts `0`, CDR-interface fraction `0.4375`, shape `0.56` |
| `E57Q_A55V` | `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAVIQSHGQETWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA` | `workers/seed-affinity/task-02/designs/E57Q_A55V-v2/design.pdb` | fail: `pdockq2=0.0901`, ipTM `0.54`, pTM `0.75`, PAE `8.4409`, IPSAE `0.1172`, shape `0.55`, interface hydrophobicity `31.58`; hotspot proximity and CDR3 contacts remained pass (`true`, `3`) |

All three had zero clashes; interface H-bonds were 7, 6 and 11 respectively, and surface hydrophobicity remained at or below the `0.4` threshold. Thus the apparent hydrophobicity rescue from S26Y is not acceptable because it destroys the predicted pose. W52Y is the best tradeoff among the new candidates—it improved interface hydrophobicity from the reproducible E57Q value `34.78` to `43.48` while retaining strong pose metrics—but still missed both the shape and hydrophobicity hard gates.

One construction retry is preserved separately: `workers/seed-affinity/task-02/designs/E57Q_A55V/` contains the first indexing attempt, which was actually I56V+E57Q rather than the intended A55V+E57Q and was not scored. The corrected A55V design is the `-v2` path above.

### Follow-up recommendation

Stop this sequence-only hydrophobicity-rescue sub-round. No candidate improved the failed rule without a relevant tradeoff: W52Y was closest but remained below the hydrophobicity gate and lost shape complementarity; S26Y crossed hydrophobicity only by losing the interface; A55V degraded both. Retain E57Q as the most reproducible computational candidate for experimental testing, and only resume computational optimization after experimental epitope/affinity evidence or a backbone/interface redesign strategy is available. These results remain computational structural-screen evidence, not experimental binding evidence.
