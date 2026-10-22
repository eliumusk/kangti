已完成四条互补探索路线，所有子智能体均已正常收尾，汇总记录于 [result.md](/data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-b-002/result.md)。

- **基线 H11**：0/15 通过；sc_rmsd 41.43 Å、pDockQ2 0.0257、ipTM 0.46、ipSAE 0.0134，评分 CDR3 hotspot contacts=0。证据：[baseline/result.md](/data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-b-002/workers/baseline/result.md)。
- **ProteinMPNN 序列设计**：4 条中 2 条通过全部 15 项固定规则。  
  - mpnn-002：sc_rmsd 2.61 Å，ipTM 0.86，pDockQ2 0.4238，ipSAE 0.6114。  
  - mpnn-004：sc_rmsd 1.37 Å，ipTM 0.91，pDockQ2 0.7852，ipSAE 0.7404。  
  证据：[sequence/result.md](/data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-b-002/workers/sequence/result.md)。
- **姿态扰动**：2/2 未通过，最佳接近基线，另一候选 sc_rmsd 47.81 Å、ipTM 0.17。证据：[pose/result.md](/data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-b-002/workers/pose/result.md)。
- **局部结构突变**：seed、K100W、K100R/W116F 均未通过；CDR3 contacts=0。证据：[structure/result.md](/data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-b-002/workers/structure/result.md)。

当前最有依据的候选是 **mpnn-004**，其次是 **mpnn-002**。这些是固定 AF3/Rosetta 结构筛选结果，不是实验结合证据。下一步应优先对两者做独立 AF3 seed 或保守邻域复核，并进行 SPR/BLI 等湿实验验证；若复核失败，再系统探索 CDR3 长度与骨架共同设计。