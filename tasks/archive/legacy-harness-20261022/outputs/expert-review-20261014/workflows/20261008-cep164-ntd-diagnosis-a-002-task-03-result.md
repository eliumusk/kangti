# Task 03: structure-guided contact redesign

I read `task-03.md` and `prompts/worker.md`, inspected the 7O0S seed and computed explicit heavy atom contacts. Seed hotspot contacts were: A1 (ALA) closest B53 ASP (2.21 Å), B51 SER (2.56), B55 VAL (3.69); A21 (TYR) closest B106 TYR (2.47), B98 ALA (3.59), B100 ALA (3.69), B104 PHE (3.73); A6 (ARG) closest B49 ASP (2.76), B36 TYR (2.81), B46 LEU (3.48), B57 ASN (3.66). Contact analysis is in `contact_analysis.txt`; initial structure inspection is `seed-inspect-2/result.json`.

Five canonical IMGT-numberable VHH sequences were designed with PyRosetta `mutate_residue, 6A repack` from the fixed seed. Original design coordinates were written before reward scoring under `design2-*/design.pdb`; design metadata and energies are in each `result.json`. Candidate input is `reward_candidates.json`. An initial five-candidate reward batch completed with AF3 fresh inference and full geometry scoring (`reward-1/result.json`, GPU 2, protocol version `germinal-af3-cep164-ntd-target-msa-screening-20261003`).

| candidate | mutations | status | sc_rmsd | pdockq2 | pLDDT | ipTM | pTM | PAE | ipSAE | CDR3 contacts | % CDR interface | shape | H-bonds | surface hydrophobicity | interface hydrophobicity | failed rules |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| seed | none | PASS | 2.26 | 0.4035 | 0.8819 | 0.86 | 0.87 | 5.2027 | 0.7702 | 4 | 0.6364 | 0.63 | 15 | 0.36 | 45.45 | none |
| polar_hot21 | A98N,A100S | fail | 20.37 | 0.0115 | 0.7652 | 0.15 | 0.54 | 14.7548 | 0 | 4 | 0.4783 | 0.65 | 10 | 0.35 | 34.78 | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, %CDR, interface hydrophobicity |
| hot1_hot6 | S51T,D53E,N57Q | fail | 2.60 | 0.4351 | 0.8881 | 0.86 | 0.87 | 5.0859 | 0.7743 | 3 | 0.7273 | 0.68 | 14 | 0.35 | 42.42 | interface hydrophobicity |
| combined | S51T,D53E,N57Q,A98N,A100S | fail | 1.56 | 0.3308 | 0.8843 | 0.85 | 0.86 | 5.2559 | 0.7628 | 4 | 0.6970 | 0.67 | 17 | 0.35 | 36.36 | interface hydrophobicity |
| aromatic_hot21 | A98Y,A100Y | fail | 1.62 | 0.2501 | 0.8804 | 0.85 | 0.86 | 5.3283 | 0.7601 | 5 | 0.5758 | 0.61 | 13 | 0.37 | 42.42 | interface hydrophobicity |

All candidates had zero clashes and passed binder-near-hotspot, shape, H-bond and surface hydrophobicity rules. The seed was the only complete pass (1/5). The polar A98N/A100S design catastrophically lost AF3 interface confidence despite geometric hotspot contact retention. Contact-focused A1/A6 mutations retained strong AF3 metrics and improved shape (0.68) but failed only interface hydrophobicity (42.42 < 45). Combined and aromatic variants similarly retained all structural gates except interface hydrophobicity. Since interface hydrophobicity is a frozen screen metric rather than affinity, these results support retaining the seed or exploring conservative substitutions that preserve hydrophobic interface fraction while adding polar contacts (e.g., single A98Y or one A1/A6 substitution) in a subsequent batch.

A failed initial attempt using absolute `--source /data/.../seed-complex.pdb` was recorded in `design-seed/call.json`/tool output (`Artifact paths must be relative`); successful design calls omitted `--source` and used context's fixed seed path. No antigen coordinates or scoring protocol were modified, and no AF3 prediction was used as submitted design coordinates.
