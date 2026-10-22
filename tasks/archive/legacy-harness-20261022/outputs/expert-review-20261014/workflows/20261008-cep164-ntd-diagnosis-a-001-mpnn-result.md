# 阶段结果：ProteinMPNN 结构条件序列探索

本阶段已完成（2026-10-08）。固定实验复合物骨架为 `workers/mpnn/inputs/seed-complex.pdb`，A 链和 36Z B 链没有改动；先运行 ProteinMPNN，再用 PyRosetta 在原始骨架上突变并 6 Å repack 生成设计结构，设计结构在相应 AF3 Reward 之前保存。所有提案、参数、过程日志和结构都保留在 `workers/mpnn/`。

## 探索与可复现输入

- ProteinMPNN commit `8907e6671bfbfc92303b5f79c4b5e6ce47cdef57`，模型 `v_48_020`，CPU。
- 全 CDR 位置 `26-32,50-56,95-106` 在温度 0.2、0.35、0.5 各采样 32 条：`sample_t20/result.json`、`sample_t35/result.json`、`sample_t50/result.json`。
- 读取实验复合物的重原子接触后，追加受限采样（温度 0.2，32 条）：`sample_constrained_t20/result.json`。受限组保留原生 S51/D53、V55、A98/V99、R102/Y106 等接触锚点，设计其余 CDR 位点。
- 采样共 128 条，126 条唯一序列；全组突变数 10–17，受限组 6–9。序列统计和每条提案状态在 [proposal_status_manifest.json](proposal_status_manifest.json)；原始 MPNN 结果未被覆盖。
- 实验接触位置、方法和距离在 [experimental_contacts.json](experimental_contacts.json)；设计结构 canonical A/B 链和 canonical 重原子完整性检查在 [design_heavy_atom_validation_v2.json](design_heavy_atom_validation_v2.json)（10/10 完整）。

## 正式 Reward 结果

严格使用 context 中的 `germinal-af3-live-pdl1-v1`、target-only 冻结 MSA、AF3 seed 20260929、10 recycles、2 diffusion samples、best sample、single relaxation。六条真正新序列已执行新 AF3 推理，结果分别保存在 [reward01/reward-report.json](reward01/reward-report.json) 和 [reward02/reward-report.json](reward02/reward-report.json)。完整的机读汇总为 [candidate_results.json](candidate_results.json)，逐指标 CSV 为 [candidate_metrics.csv](candidate_metrics.csv)。

| 候选 | 结果 | sc_rmsd | pdockq2 | iptM | shape | hbonds | surface hydrophobicity | interface hydrophobicity | 未通过项 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| mpnn_constrained_t20_018 | **15/15 通过** | 1.68 | 0.5108 | 0.86 | 0.67 | 20 | 0.39 | 46.67 | — |
| mpnn_constrained_t20_023 | 14/15 | 1.90 | 0.3818 | 0.84 | 0.63 | 11 | 0.39 | 40.00 | interface_hydrophobicity |
| mpnn_constrained_t20_024 | 14/15 | 1.83 | 0.4071 | 0.84 | 0.66 | 17 | 0.35 | 39.29 | interface_hydrophobicity |
| mpnn_t20_007 | 14/15 | 2.28 | 0.5532 | 0.87 | 0.65 | 18 | 0.34 | 35.71 | interface_hydrophobicity |
| mpnn_constrained_t20_003 | 14/15 | 1.68 | 0.4807 | 0.86 | 0.64 | 14 | 0.39 | 44.83 | interface_hydrophobicity |
| mpnn_constrained_t20_005 | 14/15 | 2.07 | 0.4170 | 0.82 | 0.62 | 16 | 0.41 | 46.43 | surface_hydrophobicity |

正式通过的新序列为 [passed_candidates.json](passed_candidates.json)：
`QVQLQESGGGLVQAGGSLNLSCVASSSSSFTHMGWYRQAPGKQRDLVADISRDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCQGVAVAGRAFAYWGQGTQVTVSS`。其设计结构在 [design_constrained_t20_018/design.pdb](design_constrained_t20_018/design.pdb)，设计哈希及来源记录在 [candidate_results.json](candidate_results.json)。这是结构筛选结果，不是亲和力或实验阳性证据。

## 额外诊断与未测提案

[hotspot_native_contact_diagnostics.json](hotspot_native_contact_diagnostics.json) 是诊断文件，不增加正式门槛。它报告 A1、A21、A6 到 B 的最小 canonical 重原子距离，以及 seed 原生 residue-pair 联系在 design/AF3 relaxed 结构中的保留率。四条 reward01 候选的 relaxed A1/A21/A6 距离（Å）依次为：018 `5.28/2.43/3.13`，023 `5.05/2.58/2.88`，024 `2.91/2.67/2.78`，t20_007 `3.59/2.65/2.88`；reward02 的 003 为 `5.26/2.34/2.76`，005 为 `4.55/2.59/4.87`。这些直接距离和正式 expanded-hotspot 规则分开解释。

10 个设计结构已构建，9 条唯一结构序列；其中 6 条已正式评分，3 条构建但未评分（`design_t20_001`、`design_t35_008`、`design_t35_021`）。另外 120 条唯一 MPNN 序列仍为未测提案，117 条未构建；它们只在 `proposal_status_manifest.json` 标注，不能称为通过或失败。没有后台科学进程留存；`reward01` 和 `reward02` 的 `call.json` 均为 completed。

阶段结论：结构条件 ProteinMPNN 在保留关键原生接触的受限采样中获得一条正式 15/15 通过的新 VHH；六条正式测试中五条仅因界面疏水性相关门槛失败，显示局部序列邻域对 AF3 relaxed 接触组成敏感。后续如需扩大设计，应围绕通过者的锚点组合和界面组成做少量有假设的邻域测试，不能把 MPNN NLL 或局部 Rosetta 能量当作结合改进证据。
