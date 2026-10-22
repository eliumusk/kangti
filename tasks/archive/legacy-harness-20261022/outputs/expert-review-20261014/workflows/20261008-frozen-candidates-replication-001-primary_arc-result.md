# ARC-NL 冻结候选重复性分片结果

78/78 预定端点已完整完成，59次通过、19次未通过；missing为0。
26个unit（25个历史过筛组合、1个输入参考）各运行三个AF3 seed，每seed两个样本；156/156个初始样本均保留。共78次工具调用。

只复用冻结序列与设计；每个端点单独fresh reward，始终使用单seed best-of-two。未合并三个seed选样、未修改15项原阈值、未重试科学未通过端点。

26个输入的序列/设计/context SHA及target MSA全部匹配。派生context只改变workspace及reward.measurement_protocol.af3_seeds；gpu_ids原样保留0..7，4路并发使用生产gpu_lease。

## 按unit的预定3次端点结果

| unit | 历史候选ID | 类别 | 通过/3 | 20261008 | 20261009 | 20261010 | 失败门（次数） |
|---|---|---|---:|---|---|---|---|
| u009-arc-nl | mpnn-002 | passing | 3/3 | pass | pass | pass | 无 |
| u010-arc-nl | T1_hot_histidine | passing | 1/3 | pass | fail | fail | interface_hydrophobicity (1); pdockq2 (1); external_iptm (1); ipsae (1) |
| u011-arc-nl | T2_hot_aromatic | passing | 3/3 | pass | pass | pass | 无 |
| u012-arc-nl | T3_cdr1_alt_hot | passing | 2/3 | pass | pass | fail | interface_hydrophobicity (1) |
| u013-arc-nl | T4_cdr2_aromatic | passing | 1/3 | fail | fail | pass | ipsae (2) |
| u014-arc-nl | T5_cdr3_polar | passing | 2/3 | fail | pass | pass | interface_hydrophobicity (1) |
| u015-arc-nl | mpnn-001 | passing | 3/3 | pass | pass | pass | 无 |
| u016-arc-nl | mpnn-004 | passing | 1/3 | fail | pass | fail | sc_rmsd (2); pdockq2 (2); external_iptm (2); external_ptm (2); external_pae (2); ipsae (2); interface_shape_comp (2); interface_hydrophobicity (1) |
| u017-arc-nl | mpnn-005 | passing | 3/3 | pass | pass | pass | 无 |
| u018-arc-nl | mpnn-006 | passing | 3/3 | pass | pass | pass | 无 |
| u019-arc-nl | mpnn-007 | passing | 3/3 | pass | pass | pass | 无 |
| u020-arc-nl | mpnn-008 | passing | 3/3 | pass | pass | pass | 无 |
| u021-arc-nl | mpnn-010 | passing | 2/3 | fail | pass | pass | external_iptm (1); external_ptm (1); ipsae (1) |
| u022-arc-nl | mpnn-011 | passing | 1/3 | fail | pass | fail | interface_hydrophobicity (1); sc_rmsd (1); pdockq2 (1); external_iptm (1); external_ptm (1); external_pae (1); ipsae (1) |
| u023-arc-nl | mpnn-012 | passing | 3/3 | pass | pass | pass | 无 |
| u024-arc-nl | r2-var-002-A99 | passing | 3/3 | pass | pass | pass | 无 |
| u025-arc-nl | r2-var-002-E114 | passing | 3/3 | pass | pass | pass | 无 |
| u026-arc-nl | r2-var-010-A99E114 | passing | 0/3 | fail | fail | fail | sc_rmsd (2); pdockq2 (3); external_plddt (2); external_iptm (3); external_ptm (3); external_pae (2); ipsae (3) |
| u027-arc-nl | confirm-07 | passing | 3/3 | pass | pass | pass | 无 |
| u028-arc-nl | confirm-09 | passing | 3/3 | pass | pass | pass | 无 |
| u029-arc-nl | full-02 | passing | 3/3 | pass | pass | pass | 无 |
| u030-arc-nl | full-03 | passing | 3/3 | pass | pass | pass | 无 |
| u031-arc-nl | full-04 | passing | 2/3 | pass | fail | pass | sc_rmsd (1); pdockq2 (1); external_plddt (1); external_iptm (1); external_ptm (1); external_pae (1); ipsae (1) |
| u032-arc-nl | full-05 | passing | 3/3 | pass | pass | pass | 无 |
| u033-arc-nl | full-06 | passing | 2/3 | pass | fail | pass | interface_hydrophobicity (1) |
| u035-arc-nl | seed-control | input_reference | 0/3 | fail | fail | fail | sc_rmsd (3); pdockq2 (3); external_plddt (3); external_iptm (3); external_ptm (3); external_pae (3); ipsae (3); cdr3_hotspot_contacts (1); percent_interface_cdr (2); interface_shape_comp (1); surface_hydrophobicity (2); interface_hydrophobicity (1) |

历史过筛25个unit的0/3、1/3、2/3、3/3分布分别为：1, 4, 5, 15。
输入参考的通过次数为0/3。该分片没有近通过对照。

## 门槛余量与失败

| 门 | 未通过次数 | 全78端点最小余量 | 全78端点最大余量 |
|---|---:|---:|---:|
| sc_rmsd | 9 | -25.47 | 4.55 |
| clashes | 0 | 1 | 1 |
| pdockq2 | 11 | -0.2199 | 0.6404 |
| external_plddt | 6 | -0.3032 | 0.1437 |
| external_iptm | 12 | -0.65 | 0.17 |
| external_ptm | 11 | -0.42 | 0.12 |
| external_pae | 9 | -10.8874 | 5.0936 |
| ipsae | 14 | -0.6 | 0.2058 |
| binder_near_hotspot | 0 | 布尔门，不换算余量 | 布尔门，不换算余量 |
| cdr3_hotspot_contacts | 1 | -1 | 8 |
| percent_interface_cdr | 2 | -0.14 | 0.5 |
| interface_shape_comp | 3 | -0.09 | 0.18 |
| interface_hbonds | 0 | 0 | 17 |
| surface_hydrophobicity | 2 | -0.03 | 0.11 |
| interface_hydrophobicity | 7 | -5 | 25 |

数值余量按门方向计算（gt/ge为值减阈值，lt/le为阈值减值）；严格不等式在零余量时仍不通过。JSON和TSV同时保存原value、raw_value、阈值、状态和余量。生产几何的部分raw_value本身已经按原协议四舍五入，不伪称为未舍入物理值。

## 证据与边界

- endpoint-plan.json：开算前写入的78端点清单。
- frozen-hash-verification.json、inputs/、contexts/、context-diffs.json：冻结输入及唯一允许字段变化。
- run_endpoints.py、attempt-ledger.json、reward/、driver-output/：执行程序、逐次调用与完整原始过程。
- partial-replication-results.json/.tsv：全78端点的15项门、全精度选样rank和missing/error字段。
- af3-sample-index.json：全156初始样本的原始CSV rank、原summary置信度、native全复合物均值、路径及SHA。未选样本没有完整15项几何分数。
- execution-verification.json：逐端点执行输入、两个样本、Decimal全精度rank选样、选中输出哈希、历史报告及15门阈值核验。
- unit-summary.json：逐unit通过次数、失败门频次和15门余量范围。

本分片属于历史过筛选择的开发队列，不是独立保留验证集；跨seed不是独立抗体，也不是实验结合率。预测seed改变时，几何输入结构也改变，因此阶段一单独不能把变化归因于AF3或松弛。姿态诊断和四结构固定AF3松弛对照由其他独立分片在run总报告中整合，本分片不把这些结论代填。

本分片无工具失败、无恢复调用。所有科学未通过结果均保留。建议按总研究预登记合并其他target、固定结构Rosetta分支和独立姿态审计，解释阈值边缘变化；不据此更改评分或扩增新候选。

生成时间：2026-10-08T04:06:27.675908+00:00。
