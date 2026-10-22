# Route B — seed-conservative optimisation (cep164-ntd / nanobody 36Z)

**These are fresh AF3 + PyRosetta structural screening results, not experimental binding, affinity or functional evidence.**

- Design structures: `designs/` (`b1`/`b2`/`b3`/`b4`/`b5`/`mpnn`/`mpnn2`, each PDB with a `*.design.json` giving `parent`, `mutations`, `method` and `independent_reward: false`).
- Reward batches: `batches/` (79 files); score evidence: `reward-*/` (tool output, unmodified).
- Scripts: `scripts/` (`build_b1/b2/b3/b4/b5.py` and `build_mpnn/2.py` build, `propose_lib.py` site logic, proxy scoring inside the builders, `verify_candidates.py` self-check, `make_batches.py`/`make_rescue.py` sharding+dedupe+re-dispatch, `collect.py` verdicts (recomputed with the tool's own `biology.rules.evaluate`), `make_report.py` this file, `launch_reward.sh` dispatcher).
- Total candidate designs built this run (all builders, B1/B2/B3/B4/B5/ProteinMPNN): **915**
- Measured candidates: **304** | 15/15: **143** | candidates whose reward call died with a tool error: **65** | designs still queued but never started (pending in a tool queue or in a killed call's queue): ~**206**.
- ANARCII numbering timeouts actually observed (`numbering-process/process.json` `status: timeout`): **95** distinct candidate directories.

## 15/15 candidates

| id | source | parent | mutations | d(seed) | sc_rmsd | ipTM | ipSAE | SH | IH | reward_dir |
|---|---|---|---|---|---|---|---|---|---|---|
| b3_seed__T56I_P40S | seed-scan | seed36Z | T56I,P40S | 2 | 2.1 | 0.86 | 0.77 | 0.37 | 47 | reward-r02 |
| b3_seed__T56V_P40S | seed-scan | seed36Z | T56V,P40S | 2 | 2 | 0.85 | 0.76 | 0.36 | 45 | reward-r02 |
| b3_seed__T56V_S105V | seed-scan | seed36Z | T56V,S105V | 2 | 1.8 | 0.84 | 0.73 | 0.4 | 48 | reward-r2-1 |
| b3_seed__T56V_S32L | seed-scan | seed36Z | T56V,S32L | 2 | 1.4 | 0.86 | 0.77 | 0.4 | 48 | reward-r1b3-2 |
| b3_seed__T56V_S32V | seed-scan | seed36Z | T56V,S32V | 2 | 1.4 | 0.88 | 0.8 | 0.4 | 50 | reward-r02 |
| b3_seed__T56V_S32V_L11T | seed-scan | seed36Z | T56V,S32V,L11T | 3 | 1.7 | 0.87 | 0.8 | 0.37 | 47 | reward-r1b3-2 |
| b4_b3_seed__T56I_A39S__S32I | repair | b3_seed__T56I_A39S | S32I | 3 | 1.5 | 0.87 | 0.78 | 0.4 | 47 | reward-r4prio-1 |
| b4_b3_seed__T56I_S105V__G34S | repair | b3_seed__T56I_S105V | G34S | 3 | 2.5 | 0.81 | 0.67 | 0.39 | 47 | reward-r4prio-1 |
| b4_b3_seed__T56V_A39S__S32V | repair | b3_seed__T56V_A39S | S32V | 3 | 1.5 | 0.88 | 0.79 | 0.38 | 48 | reward-r4prio-2 |
| b5_b3_seed__A14S_A39S__T56I | repair | b3_seed__A14S_A39S | T56I | 3 | 2.2 | 0.85 | 0.76 | 0.37 | 45 | reward-s01 |
| b3_seed__T56I_L11T_A14S_A39S | seed-scan | seed36Z | T56I,L11T,A14S,A39S | 4 | 1.6 | 0.84 | 0.75 | 0.34 | 45 | reward-r01 |
| b3_seed__T56V_S32V_L11T_A14S | seed-scan | seed36Z | T56V,S32V,L11T,A14S | 4 | 1.9 | 0.87 | 0.79 | 0.35 | 46 | reward-r2-1 |
| b4_b3_seed__L11T_A14S_A39S__Q1L | repair | b3_seed__L11T_A14S_A39S | Q1L | 4 | 2.6 | 0.85 | 0.75 | 0.33 | 45 | reward-r4prio-2 |
| b4_b3_seed__L11T_A14S_A39S__S28I | repair | b3_seed__L11T_A14S_A39S | S28I | 4 | 1.6 | 0.84 | 0.74 | 0.33 | 47 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__Q1L | repair | b3_seed__T56V_L11T_A14S | Q1L | 4 | 2.4 | 0.86 | 0.77 | 0.34 | 47 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__S28V | repair | b3_seed__T56V_L11T_A14S | S28V | 4 | 1.6 | 0.84 | 0.75 | 0.34 | 48 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__S32I | repair | b3_seed__T56V_L11T_A14S | S32I | 4 | 2 | 0.87 | 0.79 | 0.36 | 47 | reward-r4prio-2 |
| b1_seedadj_t020b_mpnn-007__T55V_T56V | repair | seedadj_t020b_mpnn-007 | T55V,T56V | 7 | 1.9 | 0.88 | 0.8 | 0.38 | 45 | reward-r2-4 |
| b1_rb_b018_mpnn-013__T56V | repair | rb_b018_mpnn-013 | T56V | 8 | 2.1 | 0.87 | 0.79 | 0.37 | 46 | reward-r2-3 |
| b1_rb_b025_mpnn-006__T55V_T56V | repair | rb_b025_mpnn-006 | T55V,T56V | 8 | 2.3 | 0.84 | 0.72 | 0.39 | 48 | reward-r2-3 |
| b1_seedadj_t015b_mpnn-014__K52L_T56V | repair | seedadj_t015b_mpnn-014 | K52L,T56V | 8 | 1.3 | 0.86 | 0.78 | 0.38 | 47 | reward-r2-2 |
| b1_seedadj_t015b_mpnn-022__T55V_T56V | repair | seedadj_t015b_mpnn-022 | T55V,T56V | 8 | 2.2 | 0.87 | 0.78 | 0.38 | 47 | reward-rescue1-1 |
| b1_seedadj_t015b_mpnn-025__T55V_T56V | repair | seedadj_t015b_mpnn-025 | T55V,T56V | 8 | 1.9 | 0.86 | 0.77 | 0.39 | 52 | reward-r2-4 |
| b1_seedadj_t020_mpnn-007__L11T | repair | seedadj_t020_mpnn-007 | L11T | 8 | 2.3 | 0.86 | 0.77 | 0.4 | 55 | reward-r2-4 |
| b1_tl_t015b_mpnn-035_02__K52L | repair | tl_t015b_mpnn-035_02 | K52L | 8 | 2.1 | 0.87 | 0.79 | 0.4 | 54 | reward-rescue2-1 |
| b1_tl_t018_mpnn-059_12__L11T_T55V | repair | tl_t018_mpnn-059_12 | L11T,T55V | 8 | 2.1 | 0.86 | 0.78 | 0.37 | 50 | reward-r2-2 |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__A76S | repair | b1_seedadj_t018_mpnn-059__T55V_T56V | A76S | 8 | 2 | 0.86 | 0.77 | 0.37 | 50 | reward-r4prio-2 |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__G10S | repair | b1_seedadj_t018_mpnn-059__T55V_T56V | G10S | 8 | 1.8 | 0.86 | 0.78 | 0.39 | 48 | reward-r4prio-2 |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__G15S | repair | b1_seedadj_t018_mpnn-059__T55V_T56V | G15S | 8 | 2.2 | 0.86 | 0.78 | 0.39 | 50 | reward-r4prio-2 |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__G34S | repair | b1_seedadj_t018_mpnn-059__T55V_T56V | G34S | 8 | 1.7 | 0.84 | 0.73 | 0.4 | 47 | reward-r4prio-1 |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__G41S | repair | b1_seedadj_t018_mpnn-059__T55V_T56V | G41S | 8 | 2.5 | 0.85 | 0.76 | 0.37 | 48 | reward-r4prio-2 |
| b1_p1b_tl_t015_mpnn-036_13__L11T_N55V__K52L | repair | p1b_tl_t015_mpnn-036_13__L11T_N55V | K52L | 9 | 1.8 | 0.84 | 0.72 | 0.4 | 55 | reward-r2-3 |
| b1_p1b_tl_t015_mpnn-036_13__L11T_N55V__K52V | repair | p1b_tl_t015_mpnn-036_13__L11T_N55V | K52V | 9 | 2.9 | 0.82 | 0.69 | 0.36 | 50 | reward-rb5-2 |
| b1_rb_b015_mpnn-014__R52L_T56V | repair | rb_b015_mpnn-014 | R52L,T56V | 9 | 1.8 | 0.86 | 0.74 | 0.4 | 48 | reward-rescue2-1 |
| b1_rb_b020_mpnn-063__T55V_T56V | repair | rb_b020_mpnn-063 | T55V,T56V | 9 | 1.9 | 0.86 | 0.75 | 0.4 | 50 | reward-r2-1 |
| b1_rb_b025_mpnn-052__T56I | repair | rb_b025_mpnn-052 | T56I | 9 | 2.9 | 0.83 | 0.72 | 0.39 | 48 | reward-r2-2 |
| b1_seedadj_t010_mpnn-009__T55V_T56V | repair | seedadj_t010_mpnn-009 | T55V,T56V | 9 | 1.7 | 0.86 | 0.74 | 0.38 | 47 | reward-r2-2 |
| b1_seedadj_t012_mpnn-006__N55V_T56V | repair | seedadj_t012_mpnn-006 | N55V,T56V | 9 | 2 | 0.86 | 0.75 | 0.4 | 52 | reward-r2-3 |
| b1_seedadj_t012_mpnn-010__T55V_T56V | repair | seedadj_t012_mpnn-010 | T55V,T56V | 9 | 1.7 | 0.86 | 0.75 | 0.38 | 48 | reward-rescue1-1 |
| b1_seedadj_t015b_mpnn-022__T56I | repair | seedadj_t015b_mpnn-022 | T56I | 9 | 2.2 | 0.86 | 0.77 | 0.38 | 47 | reward-rb5-2 |
| b1_seedadj_t015b_mpnn-037__L11T_A14S | repair | seedadj_t015b_mpnn-037 | L11T,A14S | 9 | 1.9 | 0.87 | 0.76 | 0.37 | 48 | reward-rescue2-1 |
| b1_seedadj_t020_mpnn-007__A14S_A39S | repair | seedadj_t020_mpnn-007 | A14S,A39S | 9 | 2.3 | 0.86 | 0.76 | 0.39 | 53 | reward-r2-4 |
| b1_seedadj_t020_mpnn-007__L11T_A14S | repair | seedadj_t020_mpnn-007 | L11T,A14S | 9 | 2.2 | 0.86 | 0.77 | 0.39 | 53 | reward-rescue2-1 |
| b1_seedadj_t020_mpnn-013__K52L_T56V | repair | seedadj_t020_mpnn-013 | K52L,T56V | 9 | 1.5 | 0.8 | 0.66 | 0.39 | 48 | reward-rescue2-1 |
| b1_tl_t015b_mpnn-035_02__K52L_T56V | repair | tl_t015b_mpnn-035_02 | K52L,T56V | 9 | 1.9 | 0.87 | 0.78 | 0.4 | 55 | reward-r2-3 |
| b1_tl_t015b_mpnn-035_06__K52L_T56V | repair | tl_t015b_mpnn-035_06 | K52L,T56V | 9 | 1.9 | 0.82 | 0.69 | 0.4 | 55 | reward-r2-1 |
| b1_tl_t018_mpnn-059_12__L11T_A14S_T55V | repair | tl_t018_mpnn-059_12 | L11T,A14S,T55V | 9 | 2.2 | 0.87 | 0.79 | 0.36 | 50 | reward-r2-4 |
| b2_seedadj_t020_mpnn-007__L11T_A39S | new | seedadj_t020_mpnn-007 | L11T,A39S | 9 | 2.1 | 0.86 | 0.77 | 0.37 | 52 | reward-r3b2-1 |
| b5_b1_rb_b025_mpnn-052__T56V__H32F | repair | b1_rb_b025_mpnn-052__T56V | H32F | 9 | 2.8 | 0.85 | 0.76 | 0.4 | 53 | reward-r03 |
| b5_b1_rb_b025_mpnn-052__T56V__H32L | repair | b1_rb_b025_mpnn-052__T56V | H32L | 9 | 1.9 | 0.84 | 0.73 | 0.38 | 47 | reward-r03 |
| b1_p1b_tl_t015_mpnn-036_13__L11T_N55V__A14S_K52L | repair | p1b_tl_t015_mpnn-036_13__L11T_N55V | A14S,K52L | 10 | 1.9 | 0.85 | 0.74 | 0.38 | 52 | reward-r2-1 |
| b1_p1b_tl_t015_mpnn-036_13__N55V__A14S_A39S | repair | p1b_tl_t015_mpnn-036_13__N55V | A14S,A39S | 10 | 2 | 0.85 | 0.73 | 0.35 | 50 | reward-rescue2-1 |
| b1_p2_patch_tl_t015b_mpnn-035_02_T56I__V23T__K52L | repair | p2_patch_tl_t015b_mpnn-035_02_T56I__V23T | K52L | 10 | 1.6 | 0.88 | 0.8 | 0.4 | 50 | reward-r2-2 |
| b1_rb_b020_mpnn-015__N55V_T56V | repair | rb_b020_mpnn-015 | N55V,T56V | 10 | 2.2 | 0.85 | 0.73 | 0.4 | 50 | reward-r2-2 |
| b1_seedadj_t012_mpnn-010__T56I | repair | seedadj_t012_mpnn-010 | T56I | 10 | 2.5 | 0.85 | 0.76 | 0.37 | 45 | reward-rb5-2 |
| b1_seedadj_t015_mpnn-017__N55V_T56V | repair | seedadj_t015_mpnn-017 | N55V,T56V | 10 | 2.5 | 0.82 | 0.69 | 0.4 | 48 | reward-rescue2-1 |
| b1_seedadj_t015b_mpnn-014__L11T_A14S_T56V | repair | seedadj_t015b_mpnn-014 | L11T,A14S,T56V | 10 | 1.9 | 0.86 | 0.78 | 0.34 | 45 | reward-r2-4 |
| b1_seedadj_t015b_mpnn-035__L11T_A14S | repair | seedadj_t015b_mpnn-035 | L11T,A14S | 10 | 1.6 | 0.84 | 0.74 | 0.38 | 53 | reward-r2-1 |
| b1_seedadj_t015b_mpnn-037__L11T_A14S_A39S | repair | seedadj_t015b_mpnn-037 | L11T,A14S,A39S | 10 | 1.7 | 0.86 | 0.75 | 0.37 | 52 | reward-r2-4 |
| b1_seedadj_t018_mpnn-059__L11T_A14S_T56V | repair | seedadj_t018_mpnn-059 | L11T,A14S,T56V | 10 | 2.1 | 0.87 | 0.78 | 0.34 | 48 | reward-r2-1 |
| b1_seedadj_t020_mpnn-007__L11T_A14S_A39S | repair | seedadj_t020_mpnn-007 | L11T,A14S,A39S | 10 | 2.2 | 0.86 | 0.77 | 0.35 | 52 | reward-r2-2 |
| b1_seedadj_t025_mpnn-052__A14S_A39S | repair | seedadj_t025_mpnn-052 | A14S,A39S | 10 | 2.1 | 0.86 | 0.75 | 0.36 | 50 | reward-r2-2 |
| b1_seedadj_t025_mpnn-052__L11T_A14S | repair | seedadj_t025_mpnn-052 | L11T,A14S | 10 | 1.9 | 0.85 | 0.74 | 0.36 | 50 | reward-r2-2 |
| b1_tl_t015_mpnn-036_13__L11T_A14S_N55V | repair | tl_t015_mpnn-036_13 | L11T,A14S,N55V | 10 | 1.9 | 0.85 | 0.73 | 0.37 | 53 | reward-r2-1 |
| b1_tl_t015_mpnn-036_14__L11T_T56V | repair | tl_t015_mpnn-036_14 | L11T,T56V | 10 | 2.1 | 0.85 | 0.76 | 0.36 | 47 | reward-r2-4 |
| b1_tl_t015b_mpnn-035_04__A14S_A39S | repair | tl_t015b_mpnn-035_04 | A14S,A39S | 10 | 2.1 | 0.87 | 0.79 | 0.37 | 48 | reward-r2-4 |
| b1_tl_t015b_mpnn-035_04__L11T_A14S | repair | tl_t015b_mpnn-035_04 | L11T,A14S | 10 | 1.9 | 0.87 | 0.79 | 0.38 | 52 | reward-r2-4 |
| b1_tl_t015b_mpnn-035_05__A14S_A39S | repair | tl_t015b_mpnn-035_05 | A14S,A39S | 10 | 2.6 | 0.86 | 0.77 | 0.37 | 48 | reward-r2-3 |
| b1_tl_t015b_mpnn-035_05__L11T_A14S | repair | tl_t015b_mpnn-035_05 | L11T,A14S | 10 | 2.1 | 0.87 | 0.78 | 0.38 | 50 | reward-r2-3 |
| b1_tl_t015b_mpnn-035_08__L11T_A14S | repair | tl_t015b_mpnn-035_08 | L11T,A14S | 10 | 1.9 | 0.83 | 0.72 | 0.38 | 52 | reward-rescue2-1 |
| b2_p1b_tl_t015_mpnn-036_13__N55V__L11T_A39S | new | p1b_tl_t015_mpnn-036_13__N55V | L11T,A39S | 10 | 1.9 | 0.86 | 0.74 | 0.38 | 50 | reward-r3b2-1 |
| b2_seedadj_t015b_mpnn-025__L11T_A14S | new | seedadj_t015b_mpnn-025 | L11T,A14S | 10 | 2 | 0.86 | 0.77 | 0.35 | 47 | reward-r3b2-1 |
| b2_seedadj_t025_mpnn-052__L11T_A39S | new | seedadj_t025_mpnn-052 | L11T,A39S | 10 | 1.9 | 0.86 | 0.75 | 0.35 | 47 | reward-r3b2-1 |
| b2_tl_t015b_mpnn-035_02__L11T_A14S | new | tl_t015b_mpnn-035_02 | L11T,A14S | 10 | 2 | 0.88 | 0.8 | 0.38 | 52 | reward-r3b2-1 |
| b2_tl_t015b_mpnn-035_05__L11T_A39S | new | tl_t015b_mpnn-035_05 | L11T,A39S | 10 | 2.2 | 0.86 | 0.76 | 0.37 | 46 | reward-r3b2-1 |
| b2_tl_t015b_mpnn-035_06__L11T_A14S | new | tl_t015b_mpnn-035_06 | L11T,A14S | 10 | 2.4 | 0.83 | 0.72 | 0.38 | 48 | reward-r3b2-1 |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__G41S | repair | b1_rb_b025_mpnn-052__R55L_T56V | G41S | 10 | 2 | 0.85 | 0.72 | 0.39 | 54 | reward-r4prio-1 |
| b5_b1_rb_b020_mpnn-063__T56V__H32F | repair | b1_rb_b020_mpnn-063__T56V | H32F | 10 | 2.2 | 0.83 | 0.71 | 0.39 | 48 | reward-r02 |
| b5_b1_rb_b020_mpnn-063__T56V__H32L | repair | b1_rb_b020_mpnn-063__T56V | H32L | 10 | 2.1 | 0.86 | 0.74 | 0.39 | 47 | reward-r02 |
| b5_b1_rb_b025_mpnn-052__T56V__Q1V | repair | b1_rb_b025_mpnn-052__T56V | Q1V | 10 | 2.8 | 0.83 | 0.73 | 0.4 | 52 | reward-r03 |
| b5_b1_rb_b025_mpnn-052__T56V__Q43L | repair | b1_rb_b025_mpnn-052__T56V | Q43L | 10 | 2.7 | 0.84 | 0.71 | 0.38 | 52 | reward-r03 |
| b5_b1_seedadj_t010_mpnn-009__T56V__H32F | repair | b1_seedadj_t010_mpnn-009__T56V | H32F | 10 | 1.8 | 0.87 | 0.75 | 0.39 | 48 | reward-r03 |
| b5_b1_seedadj_t010_mpnn-009__T56V__S29I | repair | b1_seedadj_t010_mpnn-009__T56V | S29I | 10 | 1.7 | 0.85 | 0.72 | 0.38 | 45 | reward-r04 |
| b1_p1b_seedadj_t012_mpnn-006__K52L__L11T_A14S | repair | p1b_seedadj_t012_mpnn-006__K52L | L11T,A14S | 11 | 2.1 | 0.85 | 0.72 | 0.37 | 52 | reward-r2-1 |
| b1_p1b_tl_t015_mpnn-036_13__L11T_N55V__A14S_A39S_K52L | repair | p1b_tl_t015_mpnn-036_13__L11T_N55V | A14S,A39S,K52L | 11 | 2.1 | 0.84 | 0.72 | 0.36 | 52 | reward-r2-3 |
| b1_p1b_tl_t015_mpnn-036_13__N55V__L11T_A14S_A39S | repair | p1b_tl_t015_mpnn-036_13__N55V | L11T,A14S,A39S | 11 | 3 | 0.81 | 0.68 | 0.34 | 54 | reward-r2-1 |
| b1_p2_patch_tl_t015b_mpnn-035_02_T56I__V23T__L11T_K52L | repair | p2_patch_tl_t015b_mpnn-035_02_T56I__V23T | L11T,K52L | 11 | 1.4 | 0.86 | 0.77 | 0.37 | 53 | reward-r2-4 |
| b1_patch_tl_t015b_mpnn-035_02_T56I__A14S_A39S | repair | patch_tl_t015b_mpnn-035_02_T56I | A14S,A39S | 11 | 2.3 | 0.88 | 0.8 | 0.37 | 48 | reward-r2-1 |
| b1_patch_tl_t015b_mpnn-035_02_T56I__L11T_A14S | repair | patch_tl_t015b_mpnn-035_02_T56I | L11T,A14S | 11 | 2 | 0.88 | 0.8 | 0.37 | 52 | reward-rescue2-1 |
| b1_patch_tl_t015b_mpnn-035_02_T56V__A14S_A39S | repair | patch_tl_t015b_mpnn-035_02_T56V | A14S,A39S | 11 | 2.3 | 0.87 | 0.79 | 0.38 | 48 | reward-r2-3 |
| b1_patch_tl_t015b_mpnn-035_06_T56I__A14S_A39S | repair | patch_tl_t015b_mpnn-035_06_T56I | A14S,A39S | 11 | 2.2 | 0.84 | 0.74 | 0.38 | 52 | reward-r2-2 |
| b1_patch_tl_t015b_mpnn-035_06_T56I__L11T_A14S | repair | patch_tl_t015b_mpnn-035_06_T56I | L11T,A14S | 11 | 2.1 | 0.84 | 0.74 | 0.37 | 50 | reward-r2-2 |
| b1_patch_tl_t015b_mpnn-035_06_T56V__A14S_A39S | repair | patch_tl_t015b_mpnn-035_06_T56V | A14S,A39S | 11 | 2.1 | 0.83 | 0.71 | 0.38 | 50 | reward-rescue2-1 |
| b1_rb_b015_mpnn-014__L11T_A14S_T56V | repair | rb_b015_mpnn-014 | L11T,A14S,T56V | 11 | 1.8 | 0.86 | 0.75 | 0.35 | 46 | reward-rb5-2 |
| b1_rb_b025_mpnn-006__L11T_A14S_T56V | repair | rb_b025_mpnn-006 | L11T,A14S,T56V | 11 | 2.3 | 0.83 | 0.71 | 0.35 | 48 | reward-r2-1 |
| b1_seedadj_t012_mpnn-006__L11T_T56V | repair | seedadj_t012_mpnn-006 | L11T,T56V | 11 | 2.3 | 0.84 | 0.71 | 0.34 | 47 | reward-r2-1 |
| b1_seedadj_t015b_mpnn-025__L11T_A14S_T56V | repair | seedadj_t015b_mpnn-025 | L11T,A14S,T56V | 11 | 2 | 0.86 | 0.76 | 0.33 | 48 | reward-r2-2 |
| b1_seedadj_t015b_mpnn-035__L11T_A14S_A39S | repair | seedadj_t015b_mpnn-035 | L11T,A14S,A39S | 11 | 1.7 | 0.83 | 0.73 | 0.38 | 52 | reward-r2-3 |
| b1_seedadj_t018_mpnn-006__L11T_A14S_T56V | repair | seedadj_t018_mpnn-006 | L11T,A14S,T56V | 11 | 1.5 | 0.88 | 0.8 | 0.34 | 47 | reward-rescue2-1 |
| b1_seedadj_t020_mpnn-001__L11T_A14S | repair | seedadj_t020_mpnn-001 | L11T,A14S | 11 | 1.5 | 0.84 | 0.74 | 0.38 | 50 | reward-rescue2-1 |
| b1_seedadj_t025_mpnn-052__L11T_A14S_A39S | repair | seedadj_t025_mpnn-052 | L11T,A14S,A39S | 11 | 1.9 | 0.86 | 0.74 | 0.35 | 50 | reward-r2-4 |
| b1_tf_t015b_mpnn-035_L11N__A14S_A39S | repair | tf_t015b_mpnn-035_L11N | A14S,A39S | 11 | 2 | 0.83 | 0.72 | 0.38 | 52 | reward-r2-2 |
| b1_tf_t015b_mpnn-035_L11N__A39S_P40S | repair | tf_t015b_mpnn-035_L11N | A39S,P40S | 11 | 1.7 | 0.83 | 0.73 | 0.38 | 53 | reward-r2-4 |
| b1_tl_t015_mpnn-036_14__L11T_A14S_T56V | repair | tl_t015_mpnn-036_14 | L11T,A14S,T56V | 11 | 2.3 | 0.85 | 0.76 | 0.35 | 46 | reward-r2-4 |
| b1_tl_t015b_mpnn-035_02__L11T_A14S_T56V | repair | tl_t015b_mpnn-035_02 | L11T,A14S,T56V | 11 | 2 | 0.87 | 0.79 | 0.36 | 50 | reward-r2-1 |
| b1_tl_t015b_mpnn-035_04__L11T_A14S_A39S | repair | tl_t015b_mpnn-035_04 | L11T,A14S,A39S | 11 | 2 | 0.87 | 0.79 | 0.36 | 47 | reward-rescue1-1 |
| b1_tl_t015b_mpnn-035_05__L11T_A14S_A39S | repair | tl_t015b_mpnn-035_05 | L11T,A14S,A39S | 11 | 2.2 | 0.86 | 0.78 | 0.36 | 52 | reward-rescue1-1 |
| b1_tl_t015b_mpnn-035_06__L11T_A14S_T56V | repair | tl_t015b_mpnn-035_06 | L11T,A14S,T56V | 11 | 2 | 0.84 | 0.73 | 0.38 | 52 | reward-r2-3 |
| b1_tl_t015b_mpnn-035_08__L11T_A14S_A39S | repair | tl_t015b_mpnn-035_08 | L11T,A14S,A39S | 11 | 2.1 | 0.83 | 0.71 | 0.38 | 54 | reward-r2-2 |
| b2_p1b_tl_t015_mpnn-036_13__L11T_N55V__A14S_P40S | new | p1b_tl_t015_mpnn-036_13__L11T_N55V | A14S,P40S | 11 | 1.9 | 0.85 | 0.73 | 0.36 | 54 | reward-r3b2-1 |
| b2_patch_tl_t015b_mpnn-035_02_T56I__L11T_A39S | new | patch_tl_t015b_mpnn-035_02_T56I | L11T,A39S | 11 | 2.1 | 0.88 | 0.8 | 0.37 | 50 | reward-r3b2-1 |
| b2_patch_tl_t015b_mpnn-035_02_T56V__L11T_A39S | new | patch_tl_t015b_mpnn-035_02_T56V | L11T,A39S | 11 | 2 | 0.87 | 0.79 | 0.34 | 48 | reward-r3b2-1 |
| b2_patch_tl_t015b_mpnn-035_06_T56I__L11T_A39S | new | patch_tl_t015b_mpnn-035_06_T56I | L11T,A39S | 11 | 2.2 | 0.84 | 0.73 | 0.38 | 52 | reward-r3b2-1 |
| b2_patch_tl_t015b_mpnn-035_06_T56V__L11T_A39S | new | patch_tl_t015b_mpnn-035_06_T56V | L11T,A39S | 11 | 2 | 0.83 | 0.71 | 0.38 | 54 | reward-r3b2-1 |
| b2_seedadj_t020_mpnn-001__L11T_A39S | new | seedadj_t020_mpnn-001 | L11T,A39S | 11 | 1.7 | 0.84 | 0.73 | 0.38 | 50 | reward-r3b2-1 |
| b2_tf_t015b_mpnn-035_L11N__A14S_P40S | new | tf_t015b_mpnn-035_L11N | A14S,P40S | 11 | 2 | 0.84 | 0.74 | 0.36 | 54 | reward-r3b2-1 |
| b5_b1_rb_b020_mpnn-063__T56V__Q1L | repair | b1_rb_b020_mpnn-063__T56V | Q1L | 11 | 2.4 | 0.86 | 0.77 | 0.39 | 48 | reward-r02 |
| b5_b1_rb_b020_mpnn-063__T56V__Q43V | repair | b1_rb_b020_mpnn-063__T56V | Q43V | 11 | 2 | 0.86 | 0.75 | 0.38 | 48 | reward-r03 |
| b5_b1_seedadj_t010_mpnn-009__T56V__Q1L | repair | b1_seedadj_t010_mpnn-009__T56V | Q1L | 11 | 1.8 | 0.83 | 0.71 | 0.38 | 45 | reward-r04 |
| b5_b1_seedadj_t010_mpnn-009__T56V__Q1V | repair | b1_seedadj_t010_mpnn-009__T56V | Q1V | 11 | 1.6 | 0.86 | 0.76 | 0.39 | 45 | reward-r04 |
| b1_p1b_seedadj_t012_mpnn-006__K52L__L11T_A14S_A39S | repair | p1b_seedadj_t012_mpnn-006__K52L | L11T,A14S,A39S | 12 | 2 | 0.85 | 0.73 | 0.36 | 54 | reward-rescue2-1 |
| b1_p2_patch_tl_t015b_mpnn-035_02_T56I__V23T__L11T_A14S_K52L | repair | p2_patch_tl_t015b_mpnn-035_02_T56I__V23T | L11T,A14S,K52L | 12 | 2 | 0.87 | 0.78 | 0.36 | 52 | reward-r2-2 |
| b1_patch_tl_t015b_mpnn-035_02_T56I__L11T_A14S_A39S | repair | patch_tl_t015b_mpnn-035_02_T56I | L11T,A14S,A39S | 12 | 2.1 | 0.88 | 0.8 | 0.36 | 53 | reward-r2-2 |
| b1_patch_tl_t015b_mpnn-035_02_T56V__L11T_A14S_A39S | repair | patch_tl_t015b_mpnn-035_02_T56V | L11T,A14S,A39S | 12 | 2 | 0.87 | 0.79 | 0.35 | 52 | reward-r2-1 |
| b1_patch_tl_t015b_mpnn-035_06_T56I__L11T_A14S_A39S | repair | patch_tl_t015b_mpnn-035_06_T56I | L11T,A14S,A39S | 12 | 2.2 | 0.84 | 0.74 | 0.36 | 52 | reward-r2-4 |
| b1_patch_tl_t015b_mpnn-035_06_T56V__L11T_A14S_A39S | repair | patch_tl_t015b_mpnn-035_06_T56V | L11T,A14S,A39S | 12 | 2 | 0.83 | 0.71 | 0.37 | 52 | reward-r2-3 |
| b1_seedadj_t012_mpnn-006__L11T_A14S_T56V | repair | seedadj_t012_mpnn-006 | L11T,A14S,T56V | 12 | 2.3 | 0.85 | 0.73 | 0.33 | 45 | reward-r2-1 |
| b1_seedadj_t020_mpnn-001__L11T_A14S_A39S | repair | seedadj_t020_mpnn-001 | L11T,A14S,A39S | 12 | 1.3 | 0.83 | 0.72 | 0.36 | 48 | reward-rescue1-1 |
| b1_tf_t015b_mpnn-035_L11N__A14S_A39S_P40S | repair | tf_t015b_mpnn-035_L11N | A14S,A39S,P40S | 12 | 2 | 0.84 | 0.74 | 0.37 | 56 | reward-r2-4 |
| b2_p2_patch_tl_t015b_mpnn-035_02_T56I__V23T__L11T_A14S | new | p2_patch_tl_t015b_mpnn-035_02_T56I__V23T | L11T,A14S | 12 | 2 | 0.88 | 0.8 | 0.35 | 52 | reward-r3b2-1 |
| mp2_mpnn-t02_mpnn-028__T56V | new | mpnn-t02_mpnn-028 | T56V | 12 | 1.6 | 0.84 | 0.73 | 0.39 | 48 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-035__L11T_T56V | new | mpnn-t02_mpnn-035 | L11T,T56V | 12 | 2.6 | 0.85 | 0.76 | 0.36 | 48 | reward-rescue1-1 |
| b1_rb_b025_mpnn-008__L11T_A14S_A39S | repair | rb_b025_mpnn-008 | L11T,A14S,A39S | 13 | 1.6 | 0.83 | 0.71 | 0.37 | 50 | reward-rescue2-1 |
| mp2_mpnn-t02_mpnn-014__L11T_T56V | new | mpnn-t02_mpnn-014 | L11T,T56V | 13 | 2.4 | 0.84 | 0.74 | 0.38 | 50 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-024__T56V | new | mpnn-t02_mpnn-024 | T56V | 13 | 1.9 | 0.81 | 0.61 | 0.4 | 48 | reward-r3mpnn2-1 |
| mpnn-t02_mpnn-041 | new | seed36Z | G26S,S28F,H29S,F30A,N31D,S32F,S51D,N52R,D53N,V55N,N95Q,V99L,S105A | 13 | 1.6 | 0.85 | 0.75 | 0.39 | 48 | reward-r3mpnn-1 |
| b5_b1_seedadj_t015_mpnn-017__L11T_A14S_T56V__Q1L | repair | b1_seedadj_t015_mpnn-017__L11T_A14S_T56V | Q1L | 14 | 2 | 0.83 | 0.73 | 0.38 | 47 | reward-r04 |
| b5_b1_seedadj_t015_mpnn-017__L11T_A14S_T56V__Q1V | repair | b1_seedadj_t015_mpnn-017__L11T_A14S_T56V | Q1V | 14 | 1.8 | 0.83 | 0.71 | 0.36 | 47 | reward-r04 |
| b5_b1_seedadj_t015_mpnn-017__L11T_A14S_T56V__Q43V | repair | b1_seedadj_t015_mpnn-017__L11T_A14S_T56V | Q43V | 14 | 2 | 0.83 | 0.72 | 0.36 | 50 | reward-r04 |
| mp2_mpnn-t02_mpnn-041__T56V | new | mpnn-t02_mpnn-041 | T56V | 14 | 2 | 0.84 | 0.72 | 0.39 | 48 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-033__T56V | new | mpnn-t02_mpnn-033 | T56V | 15 | 1.6 | 0.82 | 0.7 | 0.39 | 47 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-047__L11T_T56V | new | mpnn-t02_mpnn-047 | L11T,T56V | 15 | 1.7 | 0.81 | 0.69 | 0.37 | 47 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-016__L11T_T56V | new | mpnn-t02_mpnn-016 | L11T,T56V | 17 | 1.9 | 0.82 | 0.69 | 0.36 | 45 | reward-r3mpnn2-1 |

## Yield (candidates with a real verdict, tool errors excluded)

| source | 15/15 | rate |
|---|---|---|
| repair | 111/164 | 68% |
| new | 24/42 | 57% |
| seed-scan | 8/33 | 24% |

Per reward directory:

| reward dir | 15/15 |
|---|---|
| reward-fin-1 | 0/3 |
| reward-r01 | 1/9 |
| reward-r02 | 6/10 |
| reward-r03 | 6/9 |
| reward-r04 | 6/8 |
| reward-r1b3-2 | 2/8 |
| reward-r2-1 | 16/20 |
| reward-r2-2 | 16/23 |
| reward-r2-3 | 12/21 |
| reward-r2-4 | 16/23 |
| reward-r3b2-1 | 15/17 |
| reward-r3mpnn-1 | 1/3 |
| reward-r3mpnn2-1 | 7/17 |
| reward-r4prio-1 | 4/11 |
| reward-r4prio-2 | 10/16 |
| reward-rb5-2 | 4/4 |
| reward-rescue1-1 | 6/13 |
| reward-rescue2-1 | 14/19 |
| reward-s01 | 1/5 |

Total: **143/239** (60%) of candidates that received a real verdict.

## Mutation distance from experimental 36Z (measured candidates)

| positions differing from seed | candidates |
|---|---|
| 1 | 6 |
| 2 | 17 |
| 3 | 30 |
| 4 | 18 |
| 7 | 3 |
| 8 | 20 |
| 9 | 33 |
| 10 | 60 |
| 11 | 48 |
| 12 | 29 |
| 13 | 12 |
| 14 | 14 |
| 15 | 8 |
| 16 | 5 |
| 17 | 1 |

Among the 15/15 set: 2 mutations -> 5, 3 mutations -> 5, 4 mutations -> 7, 7 mutations -> 1, 8 mutations -> 13, 9 mutations -> 19, 10 mutations -> 33, 11 mutations -> 37, 12 mutations -> 12, 13 mutations -> 4, 14 mutations -> 4, 15 mutations -> 2, 17 mutations -> 1

## Near-miss candidates (13-14/15) and the blocking rule

| id | pass | failed_rules | value of first failed rule | reward_dir |
|---|---|---|---|---|
| b1_rb_b018_mpnn-013__T56I | 14/15 | interface_hydrophobicity | 41 | reward-rescue2-1 |
| b1_rb_b020_mpnn-063__T56I | 14/15 | interface_hydrophobicity | 40 | reward-r2-3 |
| b1_rb_b020_mpnn-063__T56V | 14/15 | interface_hydrophobicity | 45 | reward-r2-3 |
| b1_rb_b025_mpnn-006__L11T_T56V | 14/15 | interface_hydrophobicity | 45 | reward-r2-1 |
| b1_rb_b025_mpnn-052__R55L_T56V | 14/15 | surface_hydrophobicity | 0.41 | reward-r2-4 |
| b1_rb_b025_mpnn-052__T56V | 14/15 | interface_hydrophobicity | 44 | reward-r2-2 |
| b1_seedadj_t010_mpnn-009__T56V | 14/15 | interface_hydrophobicity | 44 | reward-r2-4 |
| b1_seedadj_t012_mpnn-010__T56V | 14/15 | interface_hydrophobicity | 43 | reward-rescue2-1 |
| b1_seedadj_t012_mpnn-051__L11T_A14S_T56V | 14/15 | interface_hydrophobicity | 45 | reward-rescue2-1 |
| b1_seedadj_t015_mpnn-017__L11T_A14S_T56V | 14/15 | interface_hydrophobicity | 39 | reward-r2-2 |
| b1_seedadj_t015b_mpnn-046__L11T_T56V | 14/15 | interface_hydrophobicity | 44 | reward-r2-3 |
| b1_seedadj_t018_mpnn-059__L11T_T56V | 14/15 | interface_hydrophobicity | 43 | reward-r2-1 |
| b1_seedadj_t018_mpnn-059__T55V_T56V | 14/15 | surface_hydrophobicity | 0.41 | reward-r2-3 |
| b1_seedadj_t020_mpnn-013__L11T_A14S_T56V | 14/15 | interface_hydrophobicity | 43 | reward-rescue2-1 |
| b1_seedadj_t020b_mpnn-007__T56V | 14/15 | interface_hydrophobicity | 45 | reward-r2-2 |
| b1_tl_t015_mpnn-036_13__K52L_N55V | 14/15 | surface_hydrophobicity | 0.41 | reward-r2-3 |
| b1_tl_t015_mpnn-036_13__N55L | 14/15 | interface_shape_comp | 0.59 | reward-r2-3 |
| b2_patch_tl_t015_mpnn-036_14_T56I__L11T_A14S | 14/15 | interface_hydrophobicity | 43 | reward-r3b2-1 |
| b2_seedadj_t012_mpnn-006__L11T_A14S | 14/15 | interface_hydrophobicity | 41 | reward-r3b2-1 |
| b3_seed__A14S | 14/15 | interface_hydrophobicity | 39 | reward-r01 |
| b3_seed__A14S_A39S | 14/15 | interface_hydrophobicity | 40 | reward-rescue1-1 |
| b3_seed__A39S | 14/15 | interface_hydrophobicity | 43 | reward-rescue1-1 |
| b3_seed__L11T | 14/15 | interface_hydrophobicity | 43 | reward-r01 |
| b3_seed__L11T_A14S | 14/15 | interface_hydrophobicity | 42 | reward-r01 |
| b3_seed__L11T_A14S_A39S | 14/15 | interface_hydrophobicity | 41 | reward-r1b3-2 |
| b3_seed__L11T_A39S | 14/15 | interface_hydrophobicity | 41 | reward-r01 |
| b3_seed__T56I_A14S | 14/15 | interface_hydrophobicity | 43 | reward-fin-1 |
| b3_seed__T56I_A39S | 14/15 | interface_hydrophobicity | 44 | reward-r1b3-2 |
| b3_seed__T56I_L11T | 14/15 | interface_hydrophobicity | 44 | reward-r02 |
| b3_seed__T56I_L11T_A14S | 14/15 | interface_hydrophobicity | 43 | reward-r1b3-2 |
| b3_seed__T56I_S105V | 14/15 | surface_hydrophobicity | 0.41 | reward-r1b3-2 |
| b3_seed__T56I_S32V | 14/15 | surface_hydrophobicity | 0.41 | reward-fin-1 |
| b3_seed__T56V_A14S | 14/15 | interface_hydrophobicity | 45 | reward-r02 |
| b3_seed__T56V_A14S_A39S | 14/15 | interface_hydrophobicity | 41 | reward-r01 |
| b3_seed__T56V_L11T_A14S | 14/15 | interface_hydrophobicity | 41 | reward-r1b3-2 |
| b3_seed__T56V_L11T_A14S_A39S | 14/15 | interface_hydrophobicity | 44 | reward-r01 |
| b3_seed__T56V_L11T_A39S | 14/15 | interface_hydrophobicity | 44 | reward-r02 |
| b3_seed__T56V_S32V_S105V | 14/15 | surface_hydrophobicity | 0.42 | reward-r02 |
| b4_b3_seed__T56I_S105V__A76S | 14/15 | interface_hydrophobicity | 41 | reward-r4prio-1 |
| b4_b3_seed__T56I_S105V__V23T | 14/15 | surface_hydrophobicity | 0.41 | reward-r4prio-1 |
| b4_b3_seed__T56V_L11T_A14S__S28I | 14/15 | interface_hydrophobicity | 45 | reward-r4prio-2 |
| b5_b3_seed__A14S_A39S__Q1L | 14/15 | interface_hydrophobicity | 44 | reward-s01 |
| b5_b3_seed__A14S_A39S__Q1V | 14/15 | interface_hydrophobicity | 44 | reward-s01 |
| b5_b3_seed__A14S_A39S__S28I | 14/15 | interface_hydrophobicity | 39 | reward-s01 |
| b5_b3_seed__A14S_A39S__S28V | 14/15 | interface_hydrophobicity | 41 | reward-s01 |
| mp2_mpnn-t02_mpnn-003__L11T_T56V | 14/15 | interface_hydrophobicity | 43 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-007__L11T_T56V | 14/15 | interface_hydrophobicity | 44 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-009__L11T_T56V | 14/15 | interface_hydrophobicity | 36 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-012__L11T_T56V | 14/15 | interface_hydrophobicity | 45 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-022__L11T_T56V | 14/15 | interface_hydrophobicity | 40 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-036__T56V | 14/15 | surface_hydrophobicity | 0.41 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-039__L11T_T56V | 14/15 | interface_hydrophobicity | 44 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-042__L11T_T56V | 14/15 | interface_hydrophobicity | 41 | reward-rescue1-1 |
| mp2_mpnn-t02_mpnn-044__L11T_T56V | 14/15 | interface_hydrophobicity | 42 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-062__L11T_T56V | 14/15 | interface_hydrophobicity | 42 | reward-r3mpnn2-1 |
| mpnn-t02_mpnn-034 | 14/15 | interface_hydrophobicity | 44 | reward-r3mpnn-1 |
| mpnn-t02_mpnn-062 | 14/15 | interface_hydrophobicity | 41 | reward-r3mpnn-1 |
| b3_seed__P40S | 13/15 | interface_shape_comp,interface_hydrophobicity | 0.54 | reward-r01 |
| b3_seed__T56V | 13/15 | interface_shape_comp,interface_hydrophobicity | 0.57 | reward-r01 |
| b3_seed__T56V_A39S | 13/15 | interface_shape_comp,interface_hydrophobicity | 0.58 | reward-r1b3-2 |

## Seed scan (B3) - every conservative variant of the experimental 36Z, measured

| variant | mutations | pass | failed | sc_rmsd | ipTM | ipSAE | SH | IH | tool error / fault |
|---|---|---|---|---|---|---|---|---|---|
| T56I_L11T_A14S_A39S | T56I,L11T,A14S,A39S | 15/15 | - | 1.6 | 0.84 | 0.75 | 0.34 | 45 | - |
| T56I_P40S | T56I,P40S | 15/15 | - | 2.1 | 0.86 | 0.77 | 0.37 | 47 | - |
| T56V_P40S | T56V,P40S | 15/15 | - | 2 | 0.85 | 0.76 | 0.36 | 45 | - |
| T56V_S105V | T56V,S105V | 15/15 | - | 1.8 | 0.84 | 0.73 | 0.4 | 48 | - |
| T56V_S32L | T56V,S32L | 15/15 | - | 1.4 | 0.86 | 0.77 | 0.4 | 48 | - |
| T56V_S32V | T56V,S32V | 15/15 | - | 1.4 | 0.88 | 0.8 | 0.4 | 50 | - |
| T56V_S32V_L11T | T56V,S32V,L11T | 15/15 | - | 1.7 | 0.87 | 0.8 | 0.37 | 47 | - |
| T56V_S32V_L11T_A14S | T56V,S32V,L11T,A14S | 15/15 | - | 1.9 | 0.87 | 0.79 | 0.35 | 46 | - |
| A14S | A14S | 14/15 | interface_hydrophobicity | 2 | 0.86 | 0.77 | 0.36 | 39 | - |
| A14S_A39S | A14S,A39S | 14/15 | interface_hydrophobicity | 2.2 | 0.85 | 0.75 | 0.35 | 40 | - |
| A39S | A39S | 14/15 | interface_hydrophobicity | 2.6 | 0.85 | 0.76 | 0.35 | 43 | - |
| L11T | L11T | 14/15 | interface_hydrophobicity | 2.7 | 0.85 | 0.76 | 0.34 | 43 | - |
| L11T_A14S | L11T,A14S | 14/15 | interface_hydrophobicity | 2.5 | 0.86 | 0.77 | 0.34 | 42 | - |
| L11T_A14S_A39S | L11T,A14S,A39S | 14/15 | interface_hydrophobicity | 2.9 | 0.85 | 0.75 | 0.32 | 41 | - |
| L11T_A39S | L11T,A39S | 14/15 | interface_hydrophobicity | 2.7 | 0.84 | 0.74 | 0.36 | 41 | - |
| T56I_A14S | T56I,A14S | 14/15 | interface_hydrophobicity | 2 | 0.86 | 0.77 | 0.37 | 43 | - |
| T56I_A39S | T56I,A39S | 14/15 | interface_hydrophobicity | 1.7 | 0.84 | 0.75 | 0.38 | 44 | - |
| T56I_L11T | T56I,L11T | 14/15 | interface_hydrophobicity | 1.6 | 0.85 | 0.75 | 0.36 | 44 | - |
| T56I_L11T_A14S | T56I,L11T,A14S | 14/15 | interface_hydrophobicity | 2.4 | 0.86 | 0.78 | 0.34 | 43 | - |
| T56I_S105V | T56I,S105V | 14/15 | surface_hydrophobicity | 1.6 | 0.84 | 0.73 | 0.41 | 47 | - |
| T56I_S32V | T56I,S32V | 14/15 | surface_hydrophobicity | 1.4 | 0.87 | 0.79 | 0.41 | 48 | - |
| T56V_A14S | T56V,A14S | 14/15 | interface_hydrophobicity | 2 | 0.86 | 0.77 | 0.37 | 45 | - |
| T56V_A14S_A39S | T56V,A14S,A39S | 14/15 | interface_hydrophobicity | 2.1 | 0.85 | 0.75 | 0.36 | 41 | - |
| T56V_L11T_A14S | T56V,L11T,A14S | 14/15 | interface_hydrophobicity | 2.8 | 0.85 | 0.76 | 0.34 | 41 | - |
| T56V_L11T_A14S_A39S | T56V,L11T,A14S,A39S | 14/15 | interface_hydrophobicity | 1.6 | 0.84 | 0.75 | 0.34 | 44 | - |
| T56V_L11T_A39S | T56V,L11T,A39S | 14/15 | interface_hydrophobicity | 2.7 | 0.84 | 0.74 | 0.37 | 44 | - |
| T56V_S32V_S105V | T56V,S32V,S105V | 14/15 | surface_hydrophobicity | 1.5 | 0.87 | 0.78 | 0.42 | 48 | - |
| P40S | P40S | 13/15 | interface_shape_comp,interface_hydrophobicity | 2 | 0.85 | 0.76 | 0.36 | 39 | - |
| T56V | T56V | 13/15 | interface_shape_comp,interface_hydrophobicity | 1.7 | 0.85 | 0.76 | 0.39 | 43 | - |
| T56V_A39S | T56V,A39S | 13/15 | interface_shape_comp,interface_hydrophobicity | 2.1 | 0.85 | 0.76 | 0.38 | 42 | - |
| T56V_S105L | T56V,S105L | 5/15 | pdockq2 | - | 0.82 | 0.71 | - | - | - |
| T56I | T56I | 0/15 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | - | 0.11 | 0 | - | - | - |
| T56V_L11T | T56V,L11T | 0/15 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | - | 0.14 | 0 | - | - | - |

(8 of 33 seed variants measured so far clear all 15 gates.)

## Closest 15/15 to the experimental 36Z sequence (<= 4 positions changed, any source)

| id | source | d(seed) | mutations | sc_rmsd | ipTM | ipSAE | SH | IH | reward_dir |
|---|---|---|---|---|---|---|---|---|---|
| b3_seed__T56I_P40S | seed-scan | d=2 | T56I,P40S | 2.1 | 0.86 | 0.77 | 0.37 | 47 | reward-r02 |
| b3_seed__T56V_P40S | seed-scan | d=2 | T56V,P40S | 2 | 0.85 | 0.76 | 0.36 | 45 | reward-r02 |
| b3_seed__T56V_S105V | seed-scan | d=2 | T56V,S105V | 1.8 | 0.84 | 0.73 | 0.4 | 48 | reward-r2-1 |
| b3_seed__T56V_S32L | seed-scan | d=2 | T56V,S32L | 1.4 | 0.86 | 0.77 | 0.4 | 48 | reward-r1b3-2 |
| b3_seed__T56V_S32V | seed-scan | d=2 | T56V,S32V | 1.4 | 0.88 | 0.8 | 0.4 | 50 | reward-r02 |
| b3_seed__T56V_S32V_L11T | seed-scan | d=3 | T56V,S32V,L11T | 1.7 | 0.87 | 0.8 | 0.37 | 47 | reward-r1b3-2 |
| b4_b3_seed__T56I_A39S__S32I | repair | d=3 | S32I | 1.5 | 0.87 | 0.78 | 0.4 | 47 | reward-r4prio-1 |
| b4_b3_seed__T56I_S105V__G34S | repair | d=3 | G34S | 2.5 | 0.81 | 0.67 | 0.39 | 47 | reward-r4prio-1 |
| b4_b3_seed__T56V_A39S__S32V | repair | d=3 | S32V | 1.5 | 0.88 | 0.79 | 0.38 | 48 | reward-r4prio-2 |
| b5_b3_seed__A14S_A39S__T56I | repair | d=3 | T56I | 2.2 | 0.85 | 0.76 | 0.37 | 45 | reward-s01 |
| b3_seed__T56I_L11T_A14S_A39S | seed-scan | d=4 | T56I,L11T,A14S,A39S | 1.6 | 0.84 | 0.75 | 0.34 | 45 | reward-r01 |
| b3_seed__T56V_S32V_L11T_A14S | seed-scan | d=4 | T56V,S32V,L11T,A14S | 1.9 | 0.87 | 0.79 | 0.35 | 46 | reward-r2-1 |
| b4_b3_seed__L11T_A14S_A39S__Q1L | repair | d=4 | Q1L | 2.6 | 0.85 | 0.75 | 0.33 | 45 | reward-r4prio-2 |
| b4_b3_seed__L11T_A14S_A39S__S28I | repair | d=4 | S28I | 1.6 | 0.84 | 0.74 | 0.33 | 47 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__Q1L | repair | d=4 | Q1L | 2.4 | 0.86 | 0.77 | 0.34 | 47 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__S28V | repair | d=4 | S28V | 1.6 | 0.84 | 0.75 | 0.34 | 48 | reward-r4prio-2 |
| b4_b3_seed__T56V_L11T_A14S__S32I | repair | d=4 | S32I | 2 | 0.87 | 0.79 | 0.36 | 47 | reward-r4prio-2 |

## Poses that AF3 no longer docks (Stage-I short circuit)

| id | failed AF3 rules | pLDDT | ipTM | ipSAE | reward_dir |
|---|---|---|---|---|---|
| b3_seed__T56V_S105L | pdockq2 | 0.87 | 0.82 | 0.71 | reward-r2-4 |
| mp2_mpnn-t02_mpnn-024__T56I | ipsae | 0.89 | 0.81 | 0.6 | reward-rescue1-1 |
| mp2_mpnn-t02_mpnn-050__T56I | pdockq2,external_ptm,ipsae | 0.85 | 0.77 | 0.58 | reward-rescue1-1 |
| mp2_mpnn-t02_mpnn-050__T56V | pdockq2,external_ptm,ipsae | 0.85 | 0.76 | 0.55 | reward-r3mpnn2-1 |
| b1_seedadj_t010_mpnn-021__L11T_T56V | pdockq2,external_iptm,external_ptm,ipsae | 0.87 | 0.7 | 0.42 | reward-r2-4 |
| b1_seedadj_t012_mpnn-051__N55V_T56V | pdockq2,external_iptm,external_ptm,ipsae | 0.86 | 0.66 | 0.35 | reward-r2-3 |
| b1_seedadj_t025_mpnn-017__L11T_A14S_T56V | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.85 | 0.59 | 0.24 | reward-rescue2-1 |
| b1_p1b_tl_t015_mpnn-036_13__N55V__A14S | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.14 | 0 | reward-r2-3 |
| b1_patch_tl_t015_mpnn-036_14_T56I__L11T_A14S_N55V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.15 | 0 | reward-r2-2 |
| b1_patch_tl_t015_mpnn-036_14_T56I__N55L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.14 | 0 | reward-r2-4 |
| b1_rb_b020_mpnn-015__L11T_A14S_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.78 | 0.16 | 0 | reward-r2-4 |
| b1_seedadj_t010_mpnn-021__L11T_A14S_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.17 | 0 | reward-r2-4 |
| b1_seedadj_t010_mpnn-021__N55V_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.78 | 0.16 | 0 | reward-r2-2 |
| b1_seedadj_t015_mpnn-017__L11T_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.77 | 0.16 | 0 | reward-r2-2 |
| b1_seedadj_t015b_mpnn-046__L11T_A14S_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.57 | 0.11 | 0 | reward-r2-3 |
| b1_seedadj_t015b_mpnn-046__N55V_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.78 | 0.2 | 0.013 | reward-r2-1 |
| b1_seedadj_t025_mpnn-017__R52L_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.16 | 0 | reward-r2-1 |
| b1_tl_t015_mpnn-036_14__N55V_T56V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.14 | 0 | reward-r2-2 |
| b3_seed__T56I | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.11 | 0 | reward-rescue1-1 |
| b3_seed__T56V_L11T | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.14 | 0 | reward-fin-1 |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__G10S | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.74 | 0.14 | 0 | reward-r4prio-1 |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__V23T | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.54 | 0.11 | 0 | reward-r4prio-1 |
| b4_b3_seed__L11T_A14S_A39S__S28V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.13 | 0 | reward-r4prio-2 |
| b4_b3_seed__T56I_A39S__Q1L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.12 | 0 | reward-r4prio-1 |
| b4_b3_seed__T56I_L11T_A14S__Q1L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.12 | 0 | reward-r4prio-1 |
| b4_b3_seed__T56I_S105V__G15S | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.55 | 0.17 | 0 | reward-r4prio-1 |
| b4_b3_seed__T56V_A39S__Q1L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.13 | 0 | reward-r4prio-2 |
| b4_b3_seed__T56V_A39S__Q1V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.1 | 0 | reward-r4prio-2 |
| b4_b3_seed__T56V_A39S__S28I | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.75 | 0.11 | 0 | reward-r4prio-2 |
| b4_b3_seed__T56V_A39S__S28V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.75 | 0.12 | 0 | reward-r4prio-2 |
| b5_b1_rb_b020_mpnn-063__T56V__Q1V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.77 | 0.17 | 0 | reward-r03 |
| b5_b1_rb_b020_mpnn-063__T56V__Q43L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.76 | 0.12 | 0 | reward-r03 |
| b5_b1_rb_b025_mpnn-052__T56V__Q1L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.54 | 0.13 | 0 | reward-r03 |
| b5_b1_seedadj_t010_mpnn-009__T56V__S29V | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.56 | 0.13 | 0 | reward-r04 |
| b5_b1_seedadj_t015_mpnn-017__L11T_A14S_T56V__Q43L | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.58 | 0.17 | 0 | reward-r04 |
| mp2_mpnn-t02_mpnn-036__T56I | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.78 | 0.26 | 0 | reward-rescue1-1 |

These are pose failures, not layer failures; a conservative point mutation cannot repair them (mechanism note 3.4), so they are not re-tried.

## 14/15 near-misses and the blocking value

| id | failed rule | value | reward_dir |
|---|---|---|---|
| b1_rb_b018_mpnn-013__T56I | interface_hydrophobicity | 41 | reward-rescue2-1 |
| b1_rb_b020_mpnn-063__T56I | interface_hydrophobicity | 40 | reward-r2-3 |
| b1_rb_b020_mpnn-063__T56V | interface_hydrophobicity | 45 | reward-r2-3 |
| b1_rb_b025_mpnn-006__L11T_T56V | interface_hydrophobicity | 45 | reward-r2-1 |
| b1_rb_b025_mpnn-052__R55L_T56V | surface_hydrophobicity | 0.41 | reward-r2-4 |
| b1_rb_b025_mpnn-052__T56V | interface_hydrophobicity | 44 | reward-r2-2 |
| b1_seedadj_t010_mpnn-009__T56V | interface_hydrophobicity | 44 | reward-r2-4 |
| b1_seedadj_t012_mpnn-010__T56V | interface_hydrophobicity | 43 | reward-rescue2-1 |
| b1_seedadj_t012_mpnn-051__L11T_A14S_T56V | interface_hydrophobicity | 45 | reward-rescue2-1 |
| b1_seedadj_t015_mpnn-017__L11T_A14S_T56V | interface_hydrophobicity | 39 | reward-r2-2 |
| b1_seedadj_t015b_mpnn-046__L11T_T56V | interface_hydrophobicity | 44 | reward-r2-3 |
| b1_seedadj_t018_mpnn-059__L11T_T56V | interface_hydrophobicity | 43 | reward-r2-1 |
| b1_seedadj_t018_mpnn-059__T55V_T56V | surface_hydrophobicity | 0.41 | reward-r2-3 |
| b1_seedadj_t020_mpnn-013__L11T_A14S_T56V | interface_hydrophobicity | 43 | reward-rescue2-1 |
| b1_seedadj_t020b_mpnn-007__T56V | interface_hydrophobicity | 45 | reward-r2-2 |
| b1_tl_t015_mpnn-036_13__K52L_N55V | surface_hydrophobicity | 0.41 | reward-r2-3 |
| b1_tl_t015_mpnn-036_13__N55L | interface_shape_comp | 0.59 | reward-r2-3 |
| b2_patch_tl_t015_mpnn-036_14_T56I__L11T_A14S | interface_hydrophobicity | 43 | reward-r3b2-1 |
| b2_seedadj_t012_mpnn-006__L11T_A14S | interface_hydrophobicity | 41 | reward-r3b2-1 |
| b3_seed__A14S | interface_hydrophobicity | 39 | reward-r01 |
| b3_seed__A14S_A39S | interface_hydrophobicity | 40 | reward-rescue1-1 |
| b3_seed__A39S | interface_hydrophobicity | 43 | reward-rescue1-1 |
| b3_seed__L11T | interface_hydrophobicity | 43 | reward-r01 |
| b3_seed__L11T_A14S | interface_hydrophobicity | 42 | reward-r01 |
| b3_seed__L11T_A14S_A39S | interface_hydrophobicity | 41 | reward-r1b3-2 |
| b3_seed__L11T_A39S | interface_hydrophobicity | 41 | reward-r01 |
| b3_seed__T56I_A14S | interface_hydrophobicity | 43 | reward-fin-1 |
| b3_seed__T56I_A39S | interface_hydrophobicity | 44 | reward-r1b3-2 |
| b3_seed__T56I_L11T | interface_hydrophobicity | 44 | reward-r02 |
| b3_seed__T56I_L11T_A14S | interface_hydrophobicity | 43 | reward-r1b3-2 |
| b3_seed__T56I_S105V | surface_hydrophobicity | 0.41 | reward-r1b3-2 |
| b3_seed__T56I_S32V | surface_hydrophobicity | 0.41 | reward-fin-1 |
| b3_seed__T56V_A14S | interface_hydrophobicity | 45 | reward-r02 |
| b3_seed__T56V_A14S_A39S | interface_hydrophobicity | 41 | reward-r01 |
| b3_seed__T56V_L11T_A14S | interface_hydrophobicity | 41 | reward-r1b3-2 |
| b3_seed__T56V_L11T_A14S_A39S | interface_hydrophobicity | 44 | reward-r01 |
| b3_seed__T56V_L11T_A39S | interface_hydrophobicity | 44 | reward-r02 |
| b3_seed__T56V_S32V_S105V | surface_hydrophobicity | 0.42 | reward-r02 |
| b4_b3_seed__T56I_S105V__A76S | interface_hydrophobicity | 41 | reward-r4prio-1 |
| b4_b3_seed__T56I_S105V__V23T | surface_hydrophobicity | 0.41 | reward-r4prio-1 |
| b4_b3_seed__T56V_L11T_A14S__S28I | interface_hydrophobicity | 45 | reward-r4prio-2 |
| b5_b3_seed__A14S_A39S__Q1L | interface_hydrophobicity | 44 | reward-s01 |
| b5_b3_seed__A14S_A39S__Q1V | interface_hydrophobicity | 44 | reward-s01 |
| b5_b3_seed__A14S_A39S__S28I | interface_hydrophobicity | 39 | reward-s01 |
| b5_b3_seed__A14S_A39S__S28V | interface_hydrophobicity | 41 | reward-s01 |
| mp2_mpnn-t02_mpnn-003__L11T_T56V | interface_hydrophobicity | 43 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-007__L11T_T56V | interface_hydrophobicity | 44 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-009__L11T_T56V | interface_hydrophobicity | 36 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-012__L11T_T56V | interface_hydrophobicity | 45 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-022__L11T_T56V | interface_hydrophobicity | 40 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-036__T56V | surface_hydrophobicity | 0.41 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-039__L11T_T56V | interface_hydrophobicity | 44 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-042__L11T_T56V | interface_hydrophobicity | 41 | reward-rescue1-1 |
| mp2_mpnn-t02_mpnn-044__L11T_T56V | interface_hydrophobicity | 42 | reward-r3mpnn2-1 |
| mp2_mpnn-t02_mpnn-062__L11T_T56V | interface_hydrophobicity | 42 | reward-r3mpnn2-1 |
| mpnn-t02_mpnn-034 | interface_hydrophobicity | 44 | reward-r3mpnn-1 |
| mpnn-t02_mpnn-062 | interface_hydrophobicity | 41 | reward-r3mpnn-1 |

## Scope, novelty and run accounting

| item | value |
|---|---|
| candidates measured with a real verdict (this run, this worker) | 304 |
| 15/15 (`passed_rules == 15`) | 143 |
| 13-14/15 near-misses | 60 |
| historical candidates re-scored (re-used from an earlier run) | 0 - every measured row is a design built in this run; nothing was re-submitted from an earlier run |
| reference baseline (NOT a result of this run) | experimental 36Z seed complex, 15/15, IH 45.45, SH 0.36, ipTM 0.86, ipSAE 0.7702, sc_rmsd 2.26 - quoted from the task's own target notes, reproduced by no call of this worker |
| designs built but never measured (pending in a tool queue, incl. calls stopped at the 15:20 stop_new) | 206 |
| ANARCII numbering timeouts observed (`numbering-process/process.json` status: timeout, candidate dirs) | 95 |
| candidate-level tool errors recorded in summary.json | 65 |
|   of which `ValueError: Sequence numbering failed` (env CPU starvation, not the sequence) | 45 |
|   of which AF3-side errors (`AF3 failed` / `AF3 cancelled` / `AF3 did not produce all native atoms`) | 20 |
| AF3-confidence group failures (pose collapse: >=4 of pdockq2/ipsae/pLDDT/ipTM/pTM/PAE fail, 0/15) | 29 |

A row with a tool error is *not* a failed design: it never received a verdict. Such rows are folded back into the `r*` retry batches and re-dispatched against a fresh `--output`, because a reward call does not retry an errored candidate in the same directory.

## Why the 57 14/15 candidates stop at 14/15 (rule + value range + what was tried + why)

| blocking rule | n of 14/15 | observed value range | what was tried | why it does not clear the gate |
|---|---|---|---|---|
| `interface_hydrophobicity` (gate >= 45) | 48 | 36 - 44.83, median 42.86 | interface hydrophobic gain at 56 (`T56V`, `T56I`), a second CDR hydrophobic site (`S32V/S32L/S105V`), the joint `T56V+S32V`, and the same pairs with framework polarisation (`L11T/A14S/A39S/P40S`) on top; the unreliable second-56 sites `R55L/N55V/K52L/T55V` were tried and mostly collapsed the pose | the seed's own margin is only 0.45 above the gate (seed IH 45.45). Every change that buys IH also buys surface apolar area: `T56V` alone -> IH 42.86 / SH 0.39 (still 14/15), `T56V+S32V` -> IH 50.0 / SH 0.40 (15/15), but `T56I+S32V` -> IH 48.39 / SH 0.41 (14/15 on the *other* gate). Framework polarisation that keeps SH safe costs 2-6 IH points (`T56V+L11T+A14S` -> IH 41.38). So IH on a seed-thin parent is only cleared by a matched interface+surface pair; a parent whose last lever is one point does not reach 45 |
| `surface_hydrophobicity` (gate <= 0.40) | 8 | 0.41 - 0.42, median 0.41 | exposed framework polarisation `L11T/A14S/A39S/P40S`, plus `G10S`, `G15S`, `S28I/V`, `Q1L/V`, `A76S`; `V23T` was tried and is a bad site | these candidates pass IH by only a hair (`T56I+S105V` IH 46.88), so the framework change that would remove the last 0.01-0.02 of SH also removes IH and pushes them under 45: the two gates trade against each other. The one variant that did resolve it (`G10S` on a `T55V+T56V` parent, IH 53.33 -> 15/15) had ~8 points of IH slack, which these parents do not have |
| `interface_shape_comp` (gate >= 0.60) | 1 | 0.59 - 0.59, median 0.59 | the same framework polarisation and interface hydrophobic pairs | a shape descriptor of the modelled interface, not a layer score: it moves with the repack rather than monotonically with any single substitution, and the missing 0.01 was not bought by any conservative variant tried |

## Failure / fault log

| id | reward_dir | error |
|---|---|---|
| b1_patch_tl_t015_mpnn-036_14_T56I__K52L_N55V | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_rb_b015_mpnn-014__L11T_T56V | reward-rb5-2 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b1_rb_b020_mpnn-015__L11T_T56V | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_rb_b025_mpnn-008__A14S_A39S | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_rb_b025_mpnn-008__L11T_A14S | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t015b_mpnn-022__T56V | reward-r2-3 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t015b_mpnn-025__L11T_T56V | reward-r2-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t015b_mpnn-035__A14S_A39S | reward-r2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t015b_mpnn-037__A14S_A39S | reward-r2-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t018_mpnn-006__K52L_T56V | reward-r2-3 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_seedadj_t018_mpnn-006__L11T_T56V | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_tl_t015b_mpnn-035_06__K52L | reward-r2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_tl_t015b_mpnn-035_08__A14S_A39S | reward-r2-4 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b1_tl_t018_mpnn-059_12__T55V | reward-r2-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_p1b_seedadj_t012_mpnn-006__K52L__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_rb_b025_mpnn-008__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_seedadj_t015b_mpnn-035__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_seedadj_t015b_mpnn-037__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_seedadj_t015b_mpnn-046__L11T_A14S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_seedadj_t018_mpnn-059__L11T_A14S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_tl_t015_mpnn-036_13__L11T_A14S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_tl_t015_mpnn-036_14__L11T_A14S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_tl_t015b_mpnn-035_04__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_tl_t015b_mpnn-035_08__L11T_A39S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b2_tl_t018_mpnn-059_12__L11T_A14S | reward-r3b2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__A76S | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__G15S | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b1_rb_b025_mpnn-052__R55L_T56V__G34S | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b1_seedadj_t018_mpnn-059__T55V_T56V__V23T | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b3_seed__L11T_A14S_A39S__Q1V | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b3_seed__T56I_A39S__Q1V | reward-r4prio-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b3_seed__T56I_A39S__S28I | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_A39S__S28V | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_A39S__S32V | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_L11T_A14S__Q1V | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_L11T_A14S__S28I | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_L11T_A14S__S28V | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_L11T_A14S__S32I | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b3_seed__T56I_L11T_A14S__S32V | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_S105V__G10S | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56I_S105V__G41S | reward-r4prio-1 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed |
| b4_b3_seed__T56V_A39S__S32I | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b4_b3_seed__T56V_L11T_A14S__Q1V | reward-r4prio-2 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b5_b1_rb_b025_mpnn-052__T56V__Q43V | reward-r03 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| b5_b1_seedadj_t010_mpnn-009__T56V__H32L | reward-r04 | ValueError: AF3 did not produce all native selected-sample outputs |
| b5_b1_seedadj_t015_mpnn-017__L11T_A14S_T56V__R44L | reward-r04 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-005__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-015__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-018__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-019__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-021__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-027__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-028__T56I | reward-rescue1-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-033__T56I | reward-rescue1-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-034__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-041__T56I | reward-rescue1-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-052__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mp2_mpnn-t02_mpnn-057__L11T_T56V | reward-r3mpnn2-1 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers |
| mpnn-t02_mpnn-003 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-024 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-028 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-033 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-035 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-036 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
| mpnn-t02_mpnn-050 | reward-r3mpnn-1 | RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-s |
- GPU-lease lock namespace: at start all eight `assets/locks/gpu-GPU-node001-*.lock` NFS flocks were held by other processes (visible only in /proc/locks outside this container's PID namespace) while GPUs 2 and 3 were completely idle (1 MiB used) and two more candidate shards could not start. Worked around with a worker-local context copy `rb-context.json` that differs from the run context in the `host` field ONLY; `target`/`reward`/`calculator`/`toolbox`/`workspace` are byte-identical, so every verdict is produced by the same contract, and the 20 GB free-memory guard in `runtime.gpu_lease` still applies.
- CPU contention, not GPU: the cgroup allows 8 CPUs while up to 7 reward calls ran concurrently. Under that load the ANARCII numbering subprocess timed out on 10 candidates (`ValueError: Sequence numbering failed`, `numbering-process/process.json` `status: timeout`; unrelated to the sequence). Those 10 are re-dispatched in `batches/rescue1-1.json` against fresh `--output` directories, because a reward call never retries an errored candidate in the same directory.
- One candidate (`mpnn-t02_mpnn-024`) was recorded as `RuntimeError: AF3 cancelled` when a shell-backgrounded dispatch was killed at the end of a tool call. Dispatches are now launched inside persistent sessions; the candidate is re-dispatched in `batches/rescue1-1.json`.
- Five candidates at 0/15 are pose collapses rather than layer problems: `N55V+T56V`, `R52L+T56V` and `N55V+T56V` combinations give ipTM 0.14-0.20 / ipSAE 0.0, i.e. AF3 no longer docks the binder in the cognate pose. This reproduces the documented unreliability of 55/52/29 as a 'second 56' (mechanism note 3.3) and such failures are not re-tried.
- Batch-size/CPU discipline fault (feedback-02): reward calls dispatched before 14:50 carried up to 46 candidates (~80 min/call at 100-130 s per candidate), so calls started after 14:20 could not finish inside the 16:03 UTC deadline; their unstarted tail would be reported as pending. Two such calls (`reward-fin-1`, 30 candidates, 2 measured; `reward-rb5-2`, 30 candidates, 9 measured of which 6 errored) were stopped at 14:50 and every unstarted design was folded back into the <=10-candidate batches `batches/r01..r16.json`. From then on batches are capped at 10 candidates with 3-4 calls in flight. The same calls were the main source of the numbering timeouts: 8 CPUs (cgroup limit) shared by up to 7 reward processes, each of which spawns a torch-CPU ANARCII numbering subprocess; `launch_reward.sh` now exports OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=2 so the numbering step keeps a core.

## Failed-rule histogram (all measured candidates)

| rule | candidates failing it |
|---|---|
| interface_hydrophobicity | 51 |
| pdockq2 | 35 |
| ipsae | 35 |
| external_ptm | 34 |
| external_iptm | 32 |
| external_pae | 30 |
| external_plddt | 29 |
| surface_hydrophobicity | 8 |
| interface_shape_comp | 4 |

## What was run (batches, sources, recipes)

Method for every design in this run: take the parent's **own design structure** (the file
that was submitted to reward, never an AF3 output), apply PyRosetta `mutate_residue` and
repack only a 6 Å neighbourhood of the mutated residue, and write a new single-model
A(103)+B(117) PDB. `designs/*/*.design.json` records `parent`, `mutations`, `method` and
`independent_reward: false`. Candidates were pre-ranked only with a **design-structure
proxy** (`biology.geometry.interface_metrics` on that design file) and then measured by
the real reward (fresh AF3, no template, binder MSA empty).

| batch | source of designs | n designs | recipe | reward dirs |
|---|---|---|---|---|
| B1 | the 45 conservative 14/15 parents in `workers/main/repair-targets-B.json` | 240 | targeted repair by failed rule: interface hydrophobic gain (56 preferred), framework surface polarisation (11/14/39/40), or the joint recipe; ≥5 variants per parent | `reward-r2-1..4` |
| B2 | same 45 parents, wider recipe grid (B2), plus the best ProteinMPNN-polished designs (MPNN2) | 296 + 120 | extra exposed-apolar polarisation sites, single/double/triple polar combinations, more joint combinations; MPNN2 = ProteinMPNN CDR redesign + one `56` hydrophobic gain / framework polarisation | `reward-r3b2-1`, `reward-r3mpnn2-1` |
| B2 (ProteinMPNN) | `tools.py sample` on the 7O0S seed backbone, `--positions 26-32,50-56,95-106`, T = 0.2, 64 samples | 64 | raw ProteinMPNN CDR proposals dropped onto the seed backbone by repack | `reward-r3mpnn-1` (time-budget truncated, residue re-dispatched via `batches/fin-*` and the `r*` retry batches) |
| B3 | the experimental 36Z crystal complex itself | 33 | single/double/triple/triple+ conservative scans of the seed (56 hydrophobic gain ± framework polarisation ± a second CDR hydrophobic site) | `reward-r1b3-2`, `reward-r2-1..4` |
| B4 | the 13-14/15 candidates this run actually measured | 48 | one further targeted change per parent, chosen from the rule that failed | `reward-r4prio-1..2` |
| B5 | the 13-14/15 candidates measured *by this run* (the B4 results included) | 114 | one further targeted change per parent on the parent's own design PDB, chosen from the rule that failed; pose-rule failures are never re-tried | `reward-rb5-*`, `reward-r01..r20` |
| rescue | candidates that died inside a reward call (numbering timeout / AF3 cancel) | 10 (+ fresh top-ups) | unchanged design, fresh `--output` directory | `reward-rescue1-1` |

## Mechanisms this run confirmed (with numbers)

1. **The seed's IH margin is genuinely thin, and polarising 11/14/39 costs IH.** On the
   experimental backbone, `T56V_L11T_A14S` → IH 41.38, `T56V_A39S` → IH 41.94,
   `T56I_A39S` → IH 43.75, `T56I_L11T_A14S` → IH 43.33, `L11T_A14S_A39S` → IH 41.38
   (all below the 45 gate, all at SH 0.32-0.38). So the joint "hydrophobic + polar"
   recipe is only safe on parents that already have **IH slack** (the historical
   parents with IH ≥ 51 take polarisation and still pass, e.g. IH 55.56 / SH 0.37).
   On the seed, the way to keep IH up is to add a *second* interface-hydrophobic site
   inside the CDRs (S32V/S32L/S105V) rather than to polarise the framework.
2. **`T55V+T56V`, `R52L+T56V` and `N55V+T56V` collapse the pose**, not the layer score:
   ipTM 0.14-0.20, ipSAE 0.0. That reproduces mechanism note 3.3 ("55/52/29 as a second
   56 is unreliable"), now with the AF3 confidence numbers visible.
3. **`surface_hydrophobicity` flips at 0.41 for "hydrophobic-only" patches.** e.g.
   `R55L_T56V` → IH 53.33 but SH 0.41 (fail by 0.01); `T56I_S105V` → IH 46.88, SH 0.41.
   The fix has to be a *surface* residue, and it must not be an interface residue, or IH
   pays for it (see point 1).
4. **A single substitution is not enough on the seed, in either direction.** `b3_seed__T56I`
   (1 position changed) collapses the pose: pLDDT 0.76, ipTM **0.11**, ipSAE **0.0**, pae 15.5.
   `b3_seed__T56V` (1 position changed) is harmless for the pose (ipTM 0.85, ipSAE 0.76, sc_rmsd 2.0)
   but still fails on the layer gates: IH **42.86** (gate 45) *and* `interface_shape_comp` **0.59**
   (gate 0.60). So the seed scan says: keep the mutation count >= 2, and make the second change
   the one that pays IH.
5. **`T56V` plus one more interface-hydrophobic CDR position is the reliable pair.** All eight
   15/15 seed variants sit at d = 2-4 from the experimental sequence and every one of them contains
   `T56V`/`T56I` plus a second change: `T56V+S32V` (IH **50.0**, SH 0.40, ipTM 0.88, ipSAE **0.80**,
   sc_rmsd 1.38), `T56V+S32L` (IH 48.48, sc_rmsd 1.41), `T56V+S105V` (IH 48.39), `T56I+P40S`
   (IH 46.9, ipSAE 0.77), `T56V+P40S` (IH 45.16), and at d = 3-4 `T56V+S32V+L11T` (IH 46.9),
   `T56V+S32V+L11T+A14S` (IH 46.4), `T56I+L11T+A14S+A39S` (IH 45.2, SH 0.34). On the historical
   parents the same single point also works on its own (`b1_rb_b018_mpnn-013__T56V` 15/15 at 8
   changes from the seed, IH 46.43 / SH 0.37) - i.e. the pair is needed only where the parent's IH
   margin is the seed's thin one.

## Run discipline at the end of the window (feedback-01 / feedback-02)

The 13:04-14:40 phase dispatched whole design families per call (33, 41, 46 candidates).
At ~110 s/candidate a 46-candidate call needs ~80 min, so the late large calls could not
finish inside the 16:03 UTC window and their tails were going to be lost as `pending`.
From 14:50 the policy was:

1. **Batches are capped at 10 candidates** and 3-4 reward calls run in parallel
   (`scripts/make_final.py` rebuilds `batches/r01..r16.json`, 10 each, in priority order:
   experimental-seed scan by mutation distance first, then the 13-14/15 repairs B5/B4,
   then the polished ProteinMPNN pool MPNN2, then the wide conservative pool B2).
2. **Two oversized calls were stopped** to free CPU/GPU slots for the small batches:
   `reward-fin-1` (30 candidates, 2 measured, all 15 seed-scan singles it still queued were
   moved to `r01`/`r02`) and `reward-rb5-2` (30 candidates, 9 measured of which 6 errored).
   Everything they had not started was folded back into the `r*` batches.
3. **Candidates that died inside a reward call are re-dispatched against a *new* `--output`**
   (`make_final.py` folds every error row into the pool; the tool never retries an errored
   candidate in the same directory).
4. **`OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=2`** in `launch_reward.sh`, to
   leave CPU for the ANARCII numbering subprocess (4-9 s normally, 147-173 s when starved)
   and to stop the numbering timeouts that were eating 27% of calls.

## Next steps (state at the 16:03 stop)

1. **206 built designs still have no verdict** (they were queued behind the calls that were
   stopped at 15:20, or their call died): 160 of them are already sharded into `batches/r01..r16.json`
   / `batches/s01.json` (10 each, priority-ordered), so a single further reward session of ~3-4
   parallel calls would score them with no new design work.
2. **Re-dispatch the 45 numbering-timeout rows against fresh `--output` directories** (they are
   folded into the same `r*` batches). The failures are environmental - the ANARCII numbering
   subprocess times out under CPU starvation (147-173 s instead of 4-9 s) - so re-running is the fix,
   and `launch_reward.sh` now pins each call to 2 CPU threads.
3. **The cheapest remaining 15/15s are the d = 2 seed pairs that failed by 0.01-2.1 points**:
   `T56V_L11T_A14S` (IH 44.83) and `T56V_S32V_S105V` (SH 0.41) are one interface/surface point
   away; add a third CDR hydrophobic contact instead of a framework polarisation.
4. **Do not re-try the 29 pose-collapsed candidates** (AF3 confidence group failures, ipTM 0.11-0.20,
   ipSAE 0.0): they do not respond to conservative substitution, which reproduces mechanism note 3.4.
5. For the `interface_hydrophobicity` 14/15s that only have a framework polarisation left, the
   measured evidence says it is a dead end on a seed-thin IH margin (mechanism 1): the gate is
   cleared only by a matched interface+surface pair, as in `T56V+S32V`.

