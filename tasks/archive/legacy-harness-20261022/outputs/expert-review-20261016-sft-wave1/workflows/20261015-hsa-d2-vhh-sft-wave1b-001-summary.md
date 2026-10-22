All sub-agents are terminal and no compute is left running. Final summary:

**Result: 104 candidates scored under the frozen 15-rule reward, 32× 15/15** (29 first-time in this run = 13 new designs + 16 historical-reuse first-scored, plus 3 main-session control re-evaluations), and **19× 14/15**. Both mandated routes delivered.

**What was done**
- Verified GPU/CUDA healthy (`doctor` ok on host GPU-node003) before dispatching.
- Diagnosed the two failed sibling runs: `20261015-hsa-d2-vhh-sft-wave1-001/002` both died on host GPU-node004 CUDA breakage, leaving ~380 built-but-never-scored designs. Staged those into this run under a stricter "scored" rule (CUDA-failed entries don't count as measured), verified each (single model, chain A = 188 aa first, B-chain sequence byte-equal), and ranked them by distance to a validated 15/15 parent.
- Dispatched 2 native sub-agents (`fork_context=false`), route A pose-anchored generative (`workers/track-a-generative/task-01.md`) and route B conservative (`workers/track-b-conservative/task-01.md`), then iterated with 5 written feedback files (`workers/_shared/FEEDBACK-01..05.md`).
- Main-session control: re-scored 3 known 15/15 parents → reproduced history **bit-identically** (`ipSAE 0.790089 / hyd 45.45 / shape 0.64 / sc 2.39`), proving the pipeline and that the collapses are real AF3 behavior.

**Both routes delivered**
- Route B (conservative): 12 new designs passed, built with `tools.py design` from 4 validated parents; best margins `R3_ctrl012_S100A_T101A` (hyd 55.00/shape 0.69), `R3_ctrl012_S100A_K108L` (52.63), `R4_m2004_S108L_S100A` (52.63).
- Route A (generative): ran BoltzGen `nanobody-anything` narrow-mask inverse folding on 3 validated parent poses, grafted proposals, plus 16 first-scored historical reuse. `a1_p004_K108L/S/T`, `a2c108_ctrl012_K108L/Q/V`, `b2a_mp004_K108D` (hyd 50.0/shape 0.71/ipSAE 0.814), and IF-derived `newR_p004_S104F_K108L` all passed.

**Key mechanism findings**
- Reward is a two-stage short-circuit: if any entrance rule (`ipSAE/ipTM/pTM/pae/pdockq2/plddt`) fails, the 9 geometry rules (**including hyd/shape**) are never measured. 52/104 candidates short-circuited — the dominant failure mode is **interface-recognition collapse**, not the hyd wall.
- Among candidates reaching geometry: 15 of 19 near-misses failed only `interface_hydrophobicity` (38.89–44.44), 3 `surface_hydrophobicity` (0.41–0.42), 1 `interface_shape_comp` (0.59).
- **Base > substituted letter**: `ctrl012/mp004/m2004/ctrlhot` tolerate second/third points; the `m2027` lineage rejected 5/5 single points.
- **`108→L` beats `108→D`** by +5.26 hyd on the same base, but BoltzGen IF proposed `D` on all three poses and never `L` → IF consensus is a *position* proposer, not a letter oracle.

**Evidence**
- `workers/orchestration/scored-candidates.csv` (103+ rows recomputed from raw `metrics.json` against `reward.json`), `workers/orchestration/verify.py`, control at `workers/orchestration/reward-control/`.
- `workers/track-a-generative/result.md`, `workers/track-b-conservative/result.md`, plus `negative-combos.csv` (parent × position × letter collapse table), `scored-candidates.csv`, and raw `reward-*/metrics.json` under each worker.
- Shared inputs: `workers/_shared/EVIDENCE.md`, `reuse/index.csv`, `reuse/priority-remaining.csv`, `reuse/staging-report.json`.

**Not passed / not measured**
- 19× 14/15 with exact gaps listed above; 7 of the 32 passes have zero margin (`hyd` exactly 45.00 or `shape` exactly 0.60).
- Tool failure: 3 candidates hit the ANARCII numbering **120 s timeout** (188 s elapsed under CPU contention); re-run in fresh `--output` dirs recovered 2 (one became 15/15). Same `--output` never retries errored ids — a real trap.
- ~40 golden (≤1 mutation from a 15/15 parent) candidates remain unscored due to the 3-hour budget and host-level GPU-lease contention.

**Next steps**
- Finish `priority-remaining.csv`: `priA-03` (`a1_p004_K108{R,G,H,I,M,P,W}`), `priL-01`, `b2a_mp004_S104A/T101A`.
- Fix `R4_ctrl012_K108L_S100A_G55A` (hyd 57.89, fails only `surface_hydrophobicity` 0.42) and `R4_m2004_S108L_G55A` (shape 0.59).
- Spread `108→L` across all validated parents; re-replicate the 15/15 set across AF3 seeds/diffusion samples; raise or serialize the numbering step.

All numbers are structural screening evidence (fresh AF3 + PyRosetta + ipSAE against 15 frozen rules), not experimental binding evidence.