All verified. Final summary:

**本批结果（2026-10-13, PD-L1 VHH panel2-002）**
本次 run 共 **195 条候选完成本 run fresh 的 15 项结构筛选**（AF3 + PyRosetta，`germinal-af3-live-pdl1-v1`），通过数分布：
`15/15×1、14/15×8、13/15×20、12/15×24、11/15×15、10/15×14…`。**显著超过历史单批规模**（panel2-001 71 条时仅 15/15×1、14/15×5）。另有 `pending_candidates=231`，可同文件同 `--output` 续跑。

- **15/15**：`p3-fw-s9a-mpnn-038`（ipsae 0.684、ipTM 0.83、pTM 0.89、pDockQ2 0.819、sc_rmsd 1.83、pAE 3.57）。证据 `workers/iggm-designer/reward-r0/metrics.json`。
- **14/15×8**：7 条只差 `surface_hydrophobicity`（0.42–0.51 vs ≤0.40）或 `ipsae`；1 条 RFantibody 只差 `interface_hydrophobicity`。证据分别见 `workers/iggm-designer/reward-r*/metrics.json`、`workers/rfab-anchored/reward-p3-b1/metrics.json`。
- 汇总：本 run `aggregate_reward.json`（`aggregate_reward.py` 生成），worker 结论 `workers/iggm-designer/result.md`、`workers/rfab-anchored/result.md`。

**生成式工具实际尝试**
- **RFantibody**：两条锚点（mpnn-008、15/15 `fw-s9b`）各 12 骨架 rfdiffusion + 3 次 proteinmpnn + 3 次 qvextract，共 240 条新候选，272/272 通过结构合规与 IMGT 核验；已评 69 条，最佳 14/15（`rfab-mp8hi-rfsamples_design_2_dldesign_3`，sc_rmsd 2.31、ipsae 0.616）。同时补评了 panel2-001 遗留的 32 条 RFantibody 候选（此前从未评分）。
- **IgGM**：修复了入口被 venv 断链阻塞的问题，跑通 4×12 条 `inverse_design`（两锚点 × CDR3/CDR_All）；姿态归因显示设计侧与锚点 **0.00 Å**，但 AF3 会重新对接（21.7/20.3 Å）→ sc_rmsd 必挂，故只评 3 条代表（5–7/15），未盲目扩量。
- **BoltzGen / BindCraft2 / mBER**：**未运行**——宿主 8 张卡的 lease 全程被 reward 流占满，如实记为未尝试（非阴性）。

**未通过指标**
`ipsae>=0.6` 与 `external_iptm>=0.75` 仍是主卡点（非 proven 路线几乎全挂）；近通过候选集中在 `surface_hydrophobicity`（偏极性）与 `interface_hydrophobicity`；`clashes`、`interface_hbonds`、`external_plddt` 基本全过。**这些都是结构筛选输出，不是实验结合证据。**

**下一步建议**
- 续跑 231 条 pending：优先 `p3-fw-s9a/s9b` 家族与 RFantibody 的 `design_2` 骨架（已出 14/15，最可能先到 15/15）。
- 对 7 条只差 `surface_hydrophobicity` 的 14/15 做靶向表面疏水突变（先设计后评分，不得回填预测结构）。
- 把已验证的"姿态锚定 + proven 框架"配方作为主力，生成式从零折叠路线（BoltzGen/IgGM `design`）在本靶点对 `sc_rmsd` 仍无解。