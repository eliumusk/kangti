两条路线都跑完并已收尾（无 running 子会话、无遗留 GPU 进程，最后一次 reward 于 04:26 UTC 结束，早于 04:30 截止规则）。

**本批做了什么**
- 并发 2 个原生子智能体，两条路线各自独立送评，全程用 `src/generate.py` / `src/tools.py`，未跑嵌套 Codex，未用 AF3 预测回填设计结构（所有送评结构先于评分存在）。
- 全局 3 个 reward 槽（`workers/_locks/reward-{1,2,3}.lock` + `flock`），共 **67 条候选完成评分**（65 条有指标 + 2 条无指标）。
- 链路自证：9 条历史候选重评，15 项指标与 `20261013-hsa-d2-vhh-panel2-001` **逐位一致**（6×15/15、3×14/15）。

**结果：8 条全新 15/15，全部来自保守路线**
- 汇总表：`workers/orchestration/scored-candidates.csv`（15/15 共 15 条，其中 7 条是历史/对照重评，**8 条是本轮新设计**）。
- 4 条把历史上的 14/15 独立血统真正顶过门：`g1_mp024_S100A`（hyd 52.38）、`g1_mp024_G55A`（47.62）、`g5_mp024_G56A`（50.00）、`g5_m2027_G55A`（50.00）、`g6_ctrl012_S100A`（45.45）。
- 另外 3 条抬高已过门父本余量：`g6_m2004_S100A`、`g6_mp004_G56A`、`g5_m2004_S100A-G55A`。
- 明细：`workers/gen-b-conservative/result.md`、`workers/gen-b-conservative/scored-candidates.csv`（43 行，含 `parent`/`mutations`/15 指标）。
- 方法：父本 `design.pdb` → 定点疏水替换（`variants.py`）或 ProteinMPNN → `tools.py design` 移植 → `reward`。

**哪些指标未通过 / 关键负结果**
- 生成式路线（A）全灭：BoltzGen `nanobody-anything` **确实做到了姿态锚定**（靶点 CA 0.07–0.40 Å、CDR3-tip→表位 13.4 Å ≈ 种子 13.40 Å），但 13 条已评分生成式候选 **ipSAE 0.000–0.010、ipTM 0.10–0.30、sc_rmsd 24–63 Å**，与历史 IgGM 同签名。
- 机制根因（A 用源码验证）：`biology/predict.py::prediction_input` 只喂 AF3 序列（`templates: []`），ipTM/ipSAE/pDockQ2 是**序列驱动**的，姿态只能影响 `sc_rmsd`。
- 生成式唯一可用通道 = 最小嫁接：`graft_p004_S104A` **14/15**，界面置信度反而优于 15/15 亲本（ipTM 0.84→0.89、ipSAE 0.706→0.806），唯一未过项 `interface_hydrophobicity` 42.11 < 45。
- RFantibody 入口经检验**并非姿态锚定**（CDR3-tip 距表位 54–76 Å），BindCraft2 在零接受轨迹后内部 `concatenate` 报错；二者根因与日志已记录。
- 保守路线新负结果：`G99A`/`T101A`/`S103A`/`S52A`/`K110M` 单点即崩；容错性是「位点 × 替换 × 父本」组合属性（同一 `S100A` 在 m2027/ctrl003/ctrl005 崩）；ProteinMPNN 384 条序列对界面疏水比 **零收益**；新出现第二条脆边界 `interface_shape_comp` 0.57–0.58（`g5_m2004_G55A`、`g5_ctrl012_G55A` hyd 已达标却卡此项）。
- 重要口径警告（A 的对照）：**野生型种子序列重评只有 6/15**，说明本 reward 是序列的确定性函数、不能从野生型找回实验结合界面；所有数字是结构筛选证据，不是实验结合证据。

**下一步建议**
- 对 8 条新 15/15 做**跨 AF3 seed / diffusion sample 复跑**（当前奖励固定 seed 20260929，历史 panel50 已显示种子敏感性）。
- 用一个明确的组合实验打通 A/B 两条线：`graft_p004_S104A`（界面置信度最高）+ 一个已证明容错的疏水位点（`G56A`/`S100A`）→ 有望同时拿到高 ipSAE 与 hyd ≥45。
- 针对 `interface_shape_comp` 边界（`g5_m2004_G55A`/`g5_ctrl012_G55A`、`g5_m2004_G55A`）改用局部骨架松弛或 G→V/L 替换；`G55`/`G56`/`S100` 命中率最高，值得加密度枚举。
- 未评分项（模型已建好、时窗/预算原因，非未通过）清单见两份 `result.md`，含 `candidates-07-grafts2.json`、`threads/graft2/`、`thread-g6/`。