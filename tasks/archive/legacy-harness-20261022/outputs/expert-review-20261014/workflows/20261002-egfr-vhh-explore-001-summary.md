本次 EGFR 探索找到 1 条通过全部 15 项结构筛选的新 VHH：`cc_mpnnfold_D29S`。它是在 MPNN r1-02 折叠兼容背景上，将 IMGT29 的 D 恢复为原生 S；设计先于 AF3 评分，未使用预测坐标回填。

序列：

```text
QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGQGTQVTV
```

结构：[design_D29S/design.pdb](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-explore-001/workers/contact_control/task02/design_D29S/design.pdb)  
完整评分：[reward-report.json](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-explore-001/workers/contact_control/task02/reward/reward-report.json)

关键指标：sc_rmsd 2.09 Å、pDockQ2 0.7814、pLDDT 0.9327、ipTM 0.87、pTM 0.90、PAE 4.2019 Å、ipSAE 0.7564、CDR3 热点接触 8、界面 CDR 0.619、形状互补 0.69、氢键 10、表面疏水性 0.31、界面疏水性 47.62%，其余 clashes 和 hotspot gate 也通过。两个 AF3 样本均保持高置信折叠。

各方向累计结果：

| 方向 | 独特提案 | 构建序列 | 完整评分 | 全通过 |
|---|---:|---:|---:|---:|
| 接触引导 | 16 | 16 | 6 | 1 |
| ProteinMPNN | 74 | 9 | 9 | 0 |
| 骨架/姿态 | 3 | 3（18 个结构） | 3 | 0 |
| 框架/表面 | 24 | 8 | 6 | 0 |

跨方向去重后：116 条独特新序列提案、35 条构建序列、24 条完整新候选评分、1 条全通过；另有 seed 和末端对照各 1 次完整评分，均未通过。所有 26 次完整评分无缺失指标，协议、设计哈希和评分前时间审计均通过：[score_audit.json](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-explore-001/analysis/score_audit.json)。

主要失败证据是：实验 7D12 seed 本身仅通过 3/15，VHH 自身 RMSD 9.16 Å、ipTM 0.16；MPNN、框架替换和姿态改造分别出现“折叠恢复但姿态错误”或“热点几何改善但折叠丢失”。D29F 对照仅通过 6/15，而 D29S 通过 15/15，支持 Ser 的序列背景和侧链化学具有特异作用。

完整阶段记录见：[final_summary.md](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-explore-001/analysis/final_summary.md)。下一步建议优先对 D29S 做独立实验或正交结构验证；这些分数仍是计算筛选结果，不是实验结合证据。