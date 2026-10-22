两条路线均已进入终态，独立复核完成。最终汇总如下。

**结论**
- 本批 2 个子智能体并行跑通两条路线，**两条都送 `reward` 且都产出 15/15**。独立重算（`workers/main/aggregate_run.py`，按本次 context 同一套 15 项规则本地复算，序列取自每个候选自己的 `reward-*/candidates/<id>/design.pdb` B 链）：**414 条已评分记录 / 356 条唯一序列 → 169 条唯一 15/15，其中 168 条是本批新序列**（唯一"历史复用"是主会话的 seed 基线）。另有 91 条唯一 14/15、6 条 13/15、121 条未评分/报错记录。
- 分路线唯一 15/15：**路线 A（姿态锚定生成式+定向修补）43 条**，**路线 B（保守优化）125 条**，主会话基线 1 条。
- 提交格式独立复核 `workers/main/verify_run.py`：193 条通过记录的设计结构全部单 model、只有 A/B 链、A 链 103 aa 等于固定抗原、B 链 117 aa、序列与候选一致、`design.pdb` 与 `prediction.pdb` sha256 不同（**没有把 AF3 预测回填成设计**），问题数 **0**。
- 所有分数都是 fresh AF3 + PyRosetta 的**结构筛选结果，不是实验结合/亲和力/功能证据**。

**两条路线做了什么**
- 路线 A `workers/route-a-anchored/`：① 新增姿态锚定 BoltzGen `nanobody-anything` 臂（scaffold=seed 36Z B 链、设计区 `26..32,50..56,95..106`、热点 `1,6,21`），`e4` 跑通 24/24 并全部送评 → **0 条 15/15、最好 14/15×6**（卡两条疏水规则），新姿态已落地待修补；② 把 r1a 从未评分的 `designs-a1`（36 条 `boltzgen1_diverse` 臂）全部送评 → **4 条 15/15**；③ 对生成式谱系 14/15 做定向修补 102 条 → 15/15 的主力。汇总 `summary.json`、`result.md`。
- 路线 B `workers/route-b-seed-patch/`：seed 骨架 ProteinMPNN 新库 + PyRosetta `mutate_residue`+6 Å repack 修补 + seed 单/双点扫描，全部为本批新建结构（0 条历史复用）。**与 36Z 只差 2–4 个突变的 15/15 有 15 条**，如 `b3_seed__T56V_S32V`（d=2，sc_rmsd 1.38、ipTM 0.88、ipSAE 0.804、SH 0.40、IH 50.0）。汇总 `result.md`/`summary.json`。

**未通过指标（可复核）**
- 14/15 唯一序列卡点：`interface_hydrophobicity` 66 条（36.0–44.83，阈值 ≥45）、`surface_hydrophobicity` 22 条（0.41–0.43，阈值 ≤0.40）、`interface_shape_comp` 3 条（0.59）。
- 机制：本靶点 seed 基线就是 15/15 但 **IH 45.45 只比阈值高 0.45**（`workers/main/baseline.md`，与 r1b/wave1-001/wave1-002 的 seed 参考逐项一致到 4 位小数），所以单补界面疏水会把 SH 顶到 0.41；只有**界面疏水（T56V/T56I）+ 表面极性化（L11T/A14S/A39S/P40S）联合**才稳定翻过。`ipsae`/ipTM 整组失败（路线 B 29 组、路线 A 66 条）是姿态没落回 cognate，保守突变救不回来，已按"不可修补"记录并停止投入。13–14/15 的规则+区间+已试突变+原因写在两个 `result.md` 里。
- 环境问题：ANARCII 编号步骤在 CPU 抢占下超时（`numbering-process/process.json` `status: timeout`，正常 4–9 s，超时 147–173 s），路线 B 95 条、路线 A 9 条；已通过小批次（≤10）、限并行、`OMP/MKL/OPENBLAS_NUM_THREADS=2` 与换新 `--output` 重跑缓解。路线 A 的子会话最后因自身响应体过大触发过一次 API payload 报错，产物已全部落盘、`result.md`/`summary.json` 完整，无残留进程。

**证据路径**
- 共享索引与审计：`workers/main/README.md`、`scored-index.json`（845 条历史唯一序列）、`pass15-sequences.json`、`near-miss-index.json`、`repair-targets-A.json`/`-B.json`、`aggregate_run.py`、`verify_run.py`、`run-scored.json`、`run-pass15.json`、`baseline.md`、`reward-ref/`。
- 路线证据：`workers/route-a-anchored/{result.md,summary.json,boltzgen/e4,reward-*}`、`workers/route-b-seed-patch/{result.md,summary.json,reward-*,batches/}`。

**下一步建议**
- 优先修补路线 A 的 `e4` 24 条新姿态（6 条已在 14/15，同样用"界面疏水+表面极性化"联合配方）与路线 B 的 206 条已建未评设计结构（本运行时间预算内排不完，结构都留好了）。
- 剩余卡点集中在 IH<45 的深卡（中位数 43.3，部分 36.0）：这类 parent 单点补丁无效，应回到 CDR2/CDR3 重新做 2–3 点协同疏水化，而不是继续叠加表面极性化。
- 编号超时是环境性损耗，下批应默认小批次 + 低并行 + 线程数钉死，避免 20%+ 的候选槽位浪费。