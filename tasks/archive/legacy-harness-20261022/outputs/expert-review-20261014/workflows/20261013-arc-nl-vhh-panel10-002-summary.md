**本批结论**
两个并行生成式 lane 已完成收尾，无子智能体在跑。本轮把“15 项全门通过”规模从历史单批 ~17 条提升到**fresh reward 实测 106 条全通过 / 246 条完成评分**（另 10 条 incomplete），其中**生成式工具贡献 15 条全通过 + 35 条 14/15 近通过**。所有数字都是固定 15 项结构筛选的模型评分，不是实验结合证据。

**实际尝试**
- **BoltzGen lane**（`workers/gen-boltzgen/`）：主线为**姿态锚定** nanobody-anything——8QF4 晶体 H11 骨架固定、CDR `26..33,51..58,97..115` 就地重设计，抗原 A 链 + 热点 13/16/35 条件；另有 CDR3 长度可变对照与纯 inverse-fold 晶体扩量。生成 412 条 design（157 条唯一姿态），送评 278 条 / 18 个 reward 流。
- **IgGM + RFantibody lane**（`workers/gen-iggm-rfab/`）：IgGM 按反馈约束到实验姿态（`inverse_design`/CDR 重设计，epitope 13/16/35）产出 52 条唯一序列；RFantibody 走 RFdiffusion→ProteinMPNN→RF2 全链（12 骨架/48 序列/31 PDB）。
- **主会话干预（转折点）**：`workers/*/feedback-01.md` 用首批真实数据指出只有“设计姿态≈实验姿态”才能过门。BoltzGen 姿态锚定线随即从 0/3 变为 11 条全通过；IgGM 线据此停掉无效姿态并启用授权兜底 lane。

**证据与关键数字**
- 汇总：`workers/orchestration/aggregate.json`；官方判定见各 `workers/*/reward-*/reward-report.json` 与 `metrics.json`。
- 生成式最佳：`gen-a01_spec_h11_36` sc_rmsd 1.94 Å / ipTM 0.89 / ipSAE 0.7092 / pDockQ2 0.8018（15/15）；`gen-a04_spec_h11_01` pDockQ2 0.8293 / ipSAE 0.7508；inverse-fold `if1-19` 2.11 Å / ipTM 0.89。
- 兜底 lane 最佳（非生成式，单列）：`mpnn-024` 2.34 Å / ipTM 0.92 / ipSAE 0.7859；`fallback-fb-12` 2.77 Å / pDockQ2 0.827 / ipTM 0.91 / ipSAE 0.801。
- **失败工具如实保留**：IgGM 生成式 0/7（sc_rmsd 24–45 Å、ipTM ≤0.25、ipSAE≈0）；RFantibody de novo 0/3 评分（最佳 sc_rmsd 5.90 过门但 pDockQ2 0.013、ipTM 0.18）。mBER 本轮未试（时间不足，历史冒烟未过）。

**未通过指标**
- 近通过几乎只差一条：`ipsae` 0.45–0.60（阈值 ≥0.6）或 `interface_hydrophobicity` 41–44（阈值 ≥45）；少量差 `sc_rmsd`。
- 崩溃型失败集中在 CDR3 激进的 IgGM 序列和 de novo 姿态：sc_rmsd 20–55 Å、ipTM <0.3、ipSAE 0。
- 未完成 10 条：AF3 被容器 32 GB cgroup OOM SIGKILL、1 条未取得 GPU lease、写稿时 4 个 reward 流仍在跑（计为未完成，非失败非通过）。

**环境问题**
- IgGM 入口 venv 软链悬空且 `assets/` 只读，已用 `run_iggm.py` 复刻入口契约绕过；RFantibody CLI 向只读源树写 `temp.pdb`，已用 `RFANTIBODY_ROOT` 绕过。
- 并发 AF3 流 >6 触发 OOM，建议 ≤8 流；宿主 4 核超订拖慢 PyRosetta 几何步骤。

**下一步建议**
- 继续按预筛排序送评 BoltzGen lane 剩余 ~79 条生成式候选（通过率随规模线性增长）。
- 针对 `ipsae` / `interface_hydrophobicity` 两个边界做定向重采样（如 `gen-a04_spec_h11_19` 仅 ipSAE 0.5875）。
- 修复 iggm venv 与 RFantibody temp 路径；RFantibody 改用“种子骨架 + 其 proteinmpnn”而非 de novo；不再投入 de novo 姿态。