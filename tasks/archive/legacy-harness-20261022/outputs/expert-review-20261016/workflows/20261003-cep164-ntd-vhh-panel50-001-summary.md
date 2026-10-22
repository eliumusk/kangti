已完成 4 个原生子智能体的两轮探索与交叉核查，所有子会话均正常结束。实际检验了参考邻域单点、热点化学、ProteinMPNN 联合设计、框架亲水化，并根据结果追加模块拆分和背景对照。

共提出 **38 条独特新序列**：23 条完成正式评分，**7 条通过全部 15 项**，16 条未全通过；另 15 条未测。未改 36Z 参考单独评估，也通过全部规则。评分协议保持不变，未使用 AF3 输出回填设计。

优先建议以下候选与原 36Z 配对实验比较：

| 候选 | 改变 | sc_rmsd Å | ipTM |
|---|---|---:|---:|
| S32H | CDR1 单点 | 2.04 | 0.88 |
| V99L | CDR3 单点 | 1.42 | 0.86 |
| anchor-014 | 6 处联合改变 | 2.22 | 0.87 |

主要失败证据：13 条仅未达到界面疏水比例要求；F104Y 另有形状互补失败；007 与 L11S/V23T 分别出现明显的 VHH 自身预测失稳和复合物定位不确定性。

通过候选的两份原生样本整体姿态较一致，但属于同一随机种子；**A1 原晶体接触仍未可靠复现**。这些结果不构成实验结合或亲和力提升证据。下一步应测匹配抗原构建体上的结合、表达及单分散性，并加入仅比例失败的对照检验筛选规则。

完整产物：[综合报告](/data/fenyiliu/kangti/runs/20261003-cep164-ntd-vhh-panel50-001/results/research-note-final.md) · [全部候选与指标](/data/fenyiliu/kangti/runs/20261003-cep164-ntd-vhh-panel50-001/results/candidate-catalog.tsv) · [7 条通过序列 FASTA](/data/fenyiliu/kangti/runs/20261003-cep164-ntd-vhh-panel50-001/results/passed-new-candidates.fasta) · [逐规则结果图](/data/fenyiliu/kangti/runs/20261003-cep164-ntd-vhh-panel50-001/results/screening-rules.png)。