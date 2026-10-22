完成16个冻结unit的48/48次预定fresh reward：6次通过、42次未通过、0 missing；96/96个初始AF3样本均保留。没有工具失败、没有恢复重试、没有新序列或设计。

所有评价各自使用单一AF3 seed（20261008、20261009、20261010）和每seed两个diffusion samples。Rosetta seed固定20260929；target-only MSA、无模板、10 recycles、原best-of-two、single relax和15项阈值保持原协议。源context只改变workspace和单AF3 seed，48份字段差异均已保存。

逐unit结果：

| unit / 原ID | 类别 | 通过次数 | 三seed状态（08/09/10） | 失败门计数 |
|---|---|---:|---|---|
| u001-cep164-ntd / hotspot_v99l | 历史过筛候选 | 0/3 | fail / fail / fail | interface_hydrophobicity:3 |
| u002-cep164-ntd / anchor-mpnn-012 | 历史过筛候选 | 1/3 | fail / fail / pass | sc_rmsd:1; pdockq2:1; external_plddt:1; external_iptm:1; external_ptm:1; external_pae:1; ipsae:1; interface_shape_comp:1; interface_hydrophobicity:1 |
| u003-cep164-ntd / anchor-mpnn-014 | 历史过筛候选 | 0/3 | fail / fail / fail | interface_hydrophobicity:3 |
| u004-cep164-ntd / module-cdr1 | 历史过筛候选 | 2/3 | pass / fail / pass | interface_hydrophobicity:1 |
| u005-cep164-ntd / module-cdr23 | 历史过筛候选 | 0/3 | fail / fail / fail | interface_hydrophobicity:3 |
| u006-cep164-ntd / ref_S32A | 历史过筛候选 | 2/3 | pass / fail / pass | interface_hydrophobicity:1 |
| u007-cep164-ntd / ref_S32H | 历史过筛候选 | 1/3 | pass / fail / fail | interface_hydrophobicity:2 |
| u008-cep164-ntd / reference_36z_crystal | 输入参考 | 0/3 | fail / fail / fail | sc_rmsd:2; pdockq2:2; external_plddt:2; external_iptm:2; external_ptm:2; external_pae:2; ipsae:2; binder_near_hotspot:1; cdr3_hotspot_contacts:1; percent_interface_cdr:1; interface_hydrophobicity:2 |
| u034-hsa-d2 / hotspot_y32_s30v | 历史过筛候选 | 0/3 | fail / fail / fail | sc_rmsd:3; pdockq2:3; external_plddt:2; external_iptm:3; external_ptm:3; external_pae:3; ipsae:3; binder_near_hotspot:3; cdr3_hotspot_contacts:3; interface_shape_comp:1; surface_hydrophobicity:2; interface_hydrophobicity:1 |
| u036-hsa-d2 / MY6321_reference | 输入参考 | 0/3 | fail / fail / fail | sc_rmsd:3; pdockq2:3; external_plddt:3; external_iptm:3; external_ptm:3; external_pae:3; ipsae:3; surface_hydrophobicity:3; binder_near_hotspot:2; percent_interface_cdr:2; interface_shape_comp:2; cdr3_hotspot_contacts:1 |
| u037-cfl1 / control_seed_unmodified | 输入参考 | 0/3 | fail / fail / fail | sc_rmsd:2; percent_interface_cdr:3; surface_hydrophobicity:3; pdockq2:2; external_iptm:2; external_ptm:2; external_pae:2; ipsae:2; interface_shape_comp:2 |
| u038-gsn / nb11_repaired_reference | 输入参考 | 0/3 | fail / fail / fail | sc_rmsd:3; pdockq2:3; external_iptm:3; external_ptm:3; external_pae:3; ipsae:3; binder_near_hotspot:1; cdr3_hotspot_contacts:3; interface_hydrophobicity:3; interface_shape_comp:1 |
| u039-cd9-ec2 / reference_4e8_repaired | 输入参考 | 0/3 | fail / fail / fail | sc_rmsd:3; pdockq2:3; external_plddt:3; external_iptm:3; external_ptm:3; external_pae:3; ipsae:3; binder_near_hotspot:2; cdr3_hotspot_contacts:2; percent_interface_cdr:1; surface_hydrophobicity:3 |
| u040-cfl1 / cons_E102Q | 近通过对照 | 0/3 | fail / fail / fail | interface_hydrophobicity:2; percent_interface_cdr:1 |
| u041-gsn / mpnn_p4 | 近通过对照 | 0/3 | fail / fail / fail | pdockq2:2; external_iptm:2; external_ptm:2; external_pae:2; ipsae:2; interface_hydrophobicity:3; sc_rmsd:1; binder_near_hotspot:1; cdr3_hotspot_contacts:1; interface_shape_comp:1 |
| u042-cd9-ec2 / conf_i57v_g111a | 近通过对照 | 0/3 | fail / fail / fail | sc_rmsd:3; pdockq2:3; external_plddt:3; external_iptm:3; external_ptm:3; external_pae:3; ipsae:3; binder_near_hotspot:1; cdr3_hotspot_contacts:1; surface_hydrophobicity:1; interface_hbonds:1 |

按角色分别统计unit的0/3、1/3、2/3、3/3通过分布：

| 类别 | 0/3 | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|
| 历史过筛候选 | 4 | 2 | 2 | 0 |
| 输入参考 | 5 | 0 | 0 | 0 |
| 近通过对照 | 3 | 0 | 0 | 0 |

失败门总计（同一endpoint可涉及多个门）：interface_hydrophobicity 25；pdockq2 22；external_iptm 22；external_ptm 22；external_pae 22；ipsae 22；sc_rmsd 21；external_plddt 14；cdr3_hotspot_contacts 12；surface_hydrophobicity 12；binder_near_hotspot 11；interface_shape_comp 8；percent_interface_cdr 8；interface_hbonds 1。

门槛余量在JSON/TSV中按实际用于判定的value记录：ge/gt为value−threshold，le/lt为threshold−value；strict_boundary另标识严格不等式。boolean门不伪造连续余量。原raw_value也完整保留；几何生产函数内已发生的两位小数舍入不能从report恢复为更高精度。界面疏水残基分子/分母由生产界面集合及冻结序列直接派生，未重新计算几何。

输出核验完成48/48：冻结设计/序列/source-context SHA与清单匹配，调用context与本地派生context逐字段一致，实际AF3输入的target/binder序列、目标MSA、无binder/paired MSA及无模板一致。采用Decimal对CSV全精度rank重新选取最大行；选中summary/full data字节哈希与对应样本完全相同，结构只允许AF3导出时间元数据差异。原历史report的15项checks与冻结清单一致。

证据文件：

- `endpoint-plan.json`：开算前冻结48项端点与分片unit原记录。
- `input-hash-verification.json`、`inputs/`：冻结输入副本和SHA核验。
- `contexts/`、`context-diffs.json`：48份派生context及严格字段差异。
- `run_endpoints.py`、`attempt-ledger.json`：真实调用脚本、48次过程和完成状态。
- `partial-replication-results.json` / `.tsv`：48个端点的15项原值、raw_value、阈值、状态、余量、历史来源、选样及完整产物来源。
- `af3-sample-index.json`：96个原始样本的路径、哈希、原rank和原生置信度；未选样本没有填入15项完整几何。
- `unit-summary.json`、`pass-distributions.json`：逐unit失败门、余量及分层通过分布。
- `verify_outputs.py`、`output-verification.json`：执行输入、完整排序和导出来源核验。
- `reward/<unit>-seed-<seed>/attempt-01/`：所有原始reward/metrics、AF3两样本、ranking_scores CSV及生产几何；每次命令输出在相邻`attempt-01-command-output.txt`。

本分片只执行阶段一预定计算。姿态稳定性诊断与阶段二固定历史结构的Rosetta变化由其他独立分工整合；这里的sc_rmsd仅为原reward定义，不能代替跨seed姿态稳定性的独立对齐诊断。这是历史筛选开发队列的计算重复性结果，跨seed不是独立抗体，亦不赋实验结合标签。
