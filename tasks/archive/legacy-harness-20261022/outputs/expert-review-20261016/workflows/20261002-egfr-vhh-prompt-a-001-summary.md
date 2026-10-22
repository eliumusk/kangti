已完成四路并行探索及第二轮 CDR／框架交换验证，所有子智能体均已正常结束。

共完成 **37 次有效评分，覆盖 36 条独特序列（35 条新候选＋seed）**；另保留64条MPNN提案。共48次AF3推理、96个扩散样本，无评分缺失。两个新候选通过全部15项结构筛选：

| 候选 | sc_rmsd Å | ipTM | ipSAE | CDR3热点接触数 |
|---|---:|---:|---:|---:|
| mpnn-018 | 3.01 | 0.82 | 0.6456 | 9 |
| mpnn-031 | 4.00 | 0.87 | 0.6991 | 6 |

保守突变、CDR采样、骨架／姿态变化、框架采样及两个交换体均未全部过筛。主要失败指标为 pDockQ2、ipTM、pTM、PAE、ipSAE（各35次）及 sc_rmsd（34次）；全部指标与失败记录见[逐候选评分表](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-001/workers/root_analysis/scores.tsv)。

[完整总结与原始证据索引](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-001/workers/root_analysis/result.md)及[通过候选序列](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-001/workers/root_analysis/screening_pass.fasta)已保存；设计结构、参数、预测和源码均保留，未用AF3结构回填设计。

已知结合的7D12 seed也未通过本协议，因此这些结果仅支持计算结构筛选，不能推断实验结合或生物学成功率。建议优先测定018、031与seed的表达、稳定性及SPR/BLI结合，并验证全长细胞表面EGFR情境。