本次四路探索均已完成，固定抗原、热点和 15 项 AF3/Rosetta 评分协议未改动；所有子智能体已正常收尾。

- **局部序列/ProteinMPNN**：首轮 10/13、第二轮 7/8 全门通过，累计 17/21。最佳新候选 `r2-var-010-A99E114`：sc_rmsd 2.83 Å、pDockQ2 0.8429、ipTM 0.90、ipSAE 0.7699。A99S/N/Q/Y 对唯一近通过背景均未救援。证据：[local_seq/result.md](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/workers/local_seq/result.md)、[reward-panel2/result.json](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/result.json)。

- **广泛全 CDR 扫描**：full-02–06 全部 15/15 通过，确认面板 confirm-07、confirm-09 也 15/15；CDR3-only 设计多次 AF3 姿态崩溃。`cdr3-17` 仅 sc_rmsd 6.12 Å 未过，四个单点修复均恶化。证据：[broad_scan/result.md](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/result.md)。

- **文献/ motif 转移**：初始 19 个候选均未通过，主要失败为 sc_rmsd、pDockQ2、ipTM、pTM、PAE、ipSAE；引入成功 MPNN motif 后 T0–T5 中 6/7 全门通过，T6 仅 interface_hydrophobicity 44.0 未过。公开结构与 UniProt 证据保存在 [literature/sources/README.md](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/literature/sources/README.md)，完整结果在 [literature/result.md](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/literature/result.md)。

- **结构姿态路线**：两轮 13 个候选均未通过；sc_rmsd 约 19–48 Å、ipTM ≤0.46、pDockQ2 ≤0.026、ipSAE ≤0.014。部分 Rosetta 局部形状和氢键通过，但未改善 AF3 界面置信度。证据：[pose/result.md](/data/fenyiliu/kangti/runs/20261003-arc-nl-vhh-panel50-001/workers/pose/result.md)。

种子 H11 本身在本协议下 sc_rmsd 41.43 Å、ipTM 0.46、pDockQ2 0.0257、ipSAE 0.0134，说明实验晶体姿态与无模板 AF3 预测存在明显差异；这属于结构筛选结果，不是实验阴性。建议优先保留 15/15 通过的全 CDR 候选，进行表达、热稳定性和 ARC N-lobe SPR/BLI/ITC 测试，并用 A13/A16/A35 及 B30/B31/B53/B100–104 突变验证接触；继续计算时应采用独立 AF3 seed 或姿态采样，避免继续在已排除的 CDR3-only/A99 背景上搜索。