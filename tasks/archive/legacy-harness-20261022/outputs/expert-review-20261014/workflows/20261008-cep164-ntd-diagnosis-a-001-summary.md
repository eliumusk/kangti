已完成四个方向的原生并行探索与反馈迭代，所有子智能体均已正常完成。

共正式评分 **16 个唯一新序列和 1 个未修改参考**。参考通过；新序列中 **3 个通过全部 15 项规则**：

| 新候选 | sc_rmsd Å | 形状互补性 | 界面疏水比例 |
|---|---:|---:|---:|
| S32A | 1.84 | 0.66 | 46.88% |
| S105A | 2.17 | 0.61 | 45.16% |
| mpnn_constrained_t20_018 | 1.68 | 0.67 | 46.67% |

探索包括界面定点改造、128 条 ProteinMPNN 提案，以及独立骨架和姿态采样。读取首轮失败后，保守去羟基改造与保留关键接触的受限序列设计获得通过者。

其余 13 个新序列中，12 个未过界面疏水比例，1 个未过表面疏水性；其中 2 个还未过形状互补性。全部正式指标完整，未测提案和工具失败均保留。

独立诊断发现样本敏感性：未选样本中，S32A 的界面疏水比例降至 43.33%，MPNN018 的表面疏水比例升至 0.41。抗原柔性 N 端也会失去直接接触，尽管正式热点规则仍通过。**这些诊断没有替换正式评分，结构筛选也不是实验结合证据。**

完整证据：

- [探索记录与证据索引](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-001/workers/coordinator/evidence-index.md)
- [全部候选、15 项指标及结构路径](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-001/workers/coordinator/all-results.json)
- [三个通过序列 FASTA](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-001/workers/coordinator/passed-new-candidates.fasta)
- [独立样本与接触验证](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-001/workers/reference/result-03.md)

本轮已得到可检验候选。下一步建议以原始 36Z 为参照，比较 S32A、MPNN018，并保留 S105A 作边界对照；开展表达、单分散性和结合测量，同时区分本次 103 aa 片段与原 CEP164(1–109) 构建体。