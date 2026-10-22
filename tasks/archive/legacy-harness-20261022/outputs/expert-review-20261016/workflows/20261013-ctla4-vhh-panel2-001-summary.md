两个子智能体都已完成并关闭，无孤儿进程，GPU 已释放。以下是本批最终总结。

**本批做了什么**
- 起 2 个原生子智能体并行、无嵌套 Codex、无嵌套进程：A 线 `gen-boltzgen`（BoltzGen `nanobody-anything`，全部用 6RPJ seed 骨架引导），B 线 `gen-rfab`（RFantibody 主力 + BindCraft2 补充 + seed 框架 CDR 扫描补充）。
- 派发前按要求写入自包含任务文件 `workers/gen-boltzgen/task-01.md`、`workers/gen-rfab/task-01.md`，中途按证据追加 `task-02.md`（seed 对照标定与筛选优先级）与 `task-03.md`（收尾节奏）。
- 入池候选统一为单 model、A 链抗原在前、B 链 binder 在后、B 链序列与提交 `sequence` 一致的 PDB；设计坐标先于评分存在，**未**用 AF3 预测回填设计结构。

**结果与证据**
- 协调者汇总（从真实 `metrics.json`/`reward-report.json` 生成，102 条记录）：`workers/coordinator/all_results.json`、脚本 `workers/coordinator/collect.py`。
- 子智能体完整记录：`workers/gen-rfab/result.md:1`、`workers/gen-boltzgen/result.md:1`、逐项表 `workers/gen-boltzgen/final-tables.md:1`。
- **首个 15/15 全过候选：`seedcdr3resc2_mG102A_S109A`**（sc_rmsd 2.91、pdockq2 0.6416、ipTM 0.79、pTM 0.85、PAE 5.112、ipSAE 0.6087、interface_hydrophobicity 50.0），见 `workers/gen-rfab/reward-06/reward-report.json:1`、候选与设计坐标 `workers/gen-rfab/candidates-mutants-02.json:1`。它来自 seed 框架 CDR 扫描 + 定向疏水补救，**不是** RFantibody/BindCraft2 产物。
- **近通过 ≥13/15 共 12 条**：1×15/15、7×14/15、4×13/15（`workers/gen-rfab/reward-02/reward-report.json:1` 等）。
- **生成式工具实际情况**：BoltzGen 两套 seed 骨架配置（固定环长 / 环长可变）各 110 生成 → 各 36 条多样性集，新设计已评分 58 条、**最高 9/15**、14 条 pending；RFantibody 四阶段跑通、产出 96 条 A/B 复合物但 reward **系统性崩解（最高 5/15）**；BindCraft2 `forced_targeting:true` 复现 i_pTM 墙（0 accepted、无 binder 坐标），`false` 对照因 GPU 被占**未执行**；IgGM/mBER/Germinal 本批未尝试。
- **标定对照**：原始 6RPJ 实验共晶对本身只过 **8/15**（ipTM 0.22、ipSAE 0.0101、sc_rmsd 14.74），见 `workers/gen-boltzgen/reward-control/reward-report.json:1` —— 说明门衡量的是"设计构象是否 AF3 可高置信复现"，而非"是否像晶体姿态"。

**未通过指标**
- BoltzGen 线：58 条几乎全部未过 `pdockq2 / external_iptm / external_ptm / external_pae / ipsae`；BoltzGen 内部 ipTM 中位 0.41 与 fresh AF3 结果脱节。
- 14/15 组：多数只差 `ipsae`（0.48–0.58，门 ≥0.6）；`seedcdr3_mpnn-001` 只差 `interface_hydrophobicity`（40.0，门 ≥45）。
- 机理发现：`interface_hydrophobicity ≥45` 与 `ipSAE ≥0.6` 在本协议下拮抗，靠跨区双突变 `G102A + S109A` 才同时过门。
- 如实保留的缺测/失败：gen-rfab 8 条 `incomplete`（32 GiB cgroup 下多流 AF3 被 OOM-kill，已重试 5 条）、1 批 8 条未启动评分；gen-boltzgen 14 条 pending——均标注"未测量 ≠ 阴性"。
- 提醒：这些是结构筛选计算结果，不是实验结合/亲和力证据。

**下一步建议**
- 优先扩量"seed 框架 CDR 扫描 + 跨区双突变"这条已验证路径（CDR3 端 + 框架邻近位配对），它在 CTLA4 上是唯一产出 15/15 的方向。
- 先清掉未测量存量（BoltzGen 14 条 pending + gen-rfab 8 条未启动），再开新生成。
- RFantibody 需解决姿态锚定：CLI 下 `antibody.*` 覆盖被 checkpoint 静默忽略、`partial_T` 被 `inference.input_pdb` 断言挡住，只能走默认 `single_T` 重 docking（根因见 `workers/gen-rfab/result.md:1` 第 1.1 节），应改为传入 `input_pdb` 或直接改配置。
- BindCraft2 的 `forced_targeting:false` 对照仍未跑，GPU 空闲时补做。