# EGFR 接触引导方向结果

更新：2026-10-02T09:45:00Z（task02追加完成）

首轮与追加轮累计新候选提出 16 个、独特序列 16 个、构建 16 个、完整 IMGT 编号 16 个；完整 reward 已完成 6 个，其中全 15 项通过 1 个（D29S）。原始实验 7D12 独立对照完整评分 1 个，全通过 0 个。

本次新序列包括首轮12个实验接触单突变、S29Y/Y105F组合、MPNN r1-02背景D29Y，以及追加轮D29S/D29F。其余首轮单突变仅做局部物理筛查，未把局部能量当作完整 reward。所有 B 均为122 aa、2 Cys，固定 A 序列不变，全部新设计实际通过 ANARCII2.0.8 全长 IMGT 编号。

## 已完成的完整评分

| 指标 | 原始7D12对照 | Y105F | S29Y | S29Y+Y105F | 折叠背景D29Y |
|---|---:|---:|---:|---:|---:|
| sc_rmsd | 19.3 ✗ | 19.39 ✗ | 22.61 ✗ | 22.21 ✗ | 12.44 ✗ |
| clashes | 0 ✓ | 0 ✓ | 0 ✓ | 0 ✓ | 0 ✓ |
| pdockq2 | 0.0105 ✗ | 0.0123 ✗ | 0.0144 ✗ | 0.0141 ✗ | 0.0133 ✗ |
| external_plddt | 0.7254 ✗ | 0.7277 ✗ | 0.7746 ✗ | 0.7672 ✗ | 0.8177 ✓ |
| external_iptm | 0.16 ✗ | 0.23 ✗ | 0.27 ✗ | 0.26 ✗ | 0.22 ✗ |
| external_ptm | 0.64 ✗ | 0.67 ✗ | 0.67 ✗ | 0.67 ✗ | 0.66 ✗ |
| external_pae | 15.0892 ✗ | 13.7974 ✗ | 12.9248 ✗ | 13.0456 ✗ | 12.5447 ✗ |
| ipsae | 0.0 ✗ | 0.0 ✗ | 0.0 ✗ | 0.0 ✗ | 0.0 ✗ |
| binder_near_hotspot | False ✗ | False ✗ | True ✓ | True ✓ | True ✓ |
| cdr3_hotspot_contacts | 0 ✗ | 0 ✗ | 4 ✓ | 4 ✓ | 6 ✓ |
| percent_interface_cdr | 0.1053 ✗ | 0.0385 ✗ | 0.5 ✓ | 0.5143 ✓ | 0.75 ✓ |
| interface_shape_comp | 0.56 ✗ | 0.65 ✓ | 0.62 ✓ | 0.61 ✓ | 0.65 ✓ |
| interface_hbonds | 3.0 ✓ | 10.0 ✓ | 12.0 ✓ | 10.0 ✓ | 11.0 ✓ |
| surface_hydrophobicity | 0.35 ✓ | 0.35 ✓ | 0.36 ✓ | 0.44 ✗ | 0.28 ✓ |
| interface_hydrophobicity | 21.05 ✗ | 26.92 ✗ | 50.0 ✓ | 54.29 ✓ | 45.0 ✓ |

所有完整评分均使用 germinal-af3-egfr-target-msa-screening-20261002；固定 target-only MSA、seed、10 recycles、2 diffusion samples、best sample 和 single relax。没有改 context 或评分源码。所有15项精确数值、检查结果、序列、结构路径、来源和阶段状态在 [summary.json](summary.json) 与 [summary.tsv](summary.tsv)。

## 证据与解释

1. 原始实验7D12本次仅3/15项通过。AF3预测A自身CA RMSD0.51Å、B自身9.16Å；B框架自身RMSD8.16Å，B平均CA pLDDT52.86，而A为89.72。C22–C96预测SG距离1.998Å，仍维持二硫键；无法把失败解释为4-Cys错误配对。实验种子本身失败，说明本固定筛选未能复现这个已知结合几何，不足以把所有新序列的失败解释为真实不结合。证据：[seed_fold_diagnosis.json](seed_fold_diagnosis.json)、[reward_seed](reward_seed/reward-report.json)。

2. 实验接触分析保留 R30–A49、E110–A47、D112–A44/A47 等盐桥/氢键锚点。未relax的原晶体调用pinned几何函数时，shape .71、hbonds9、surface .28、interface hydrophobicity62.5、CDR .8125、near=true、CDR3 contacts8；这是诊断而非 fresh reward。pinned界面采用4Å重原子集合（16个B残基），描述性6Å shell为22个B残基/CDR比例.727，两者定义不同。证据：[seed_contact_analysis.json](seed_contact_analysis.json)、[experimental_geometry_diagnostic.json](experimental_geometry_diagnostic.json)。

3. 首轮12个真实构建的接触变体测试了B29/B31芳香边缘、B99/B100体积、B105芳香环、B108疏水packing。初始局部能量选择S29Y、Y105F；独立chi-only最小化固定了实验骨架和整体姿态，进一步支持S29Y/Y105F组合的相容性。A99/A100加大侧链普遍增拥挤。局部模型仅提出假设，不证明结合能或通过本筛选。证据：[contact_scan/scan.json](contact_scan/scan.json)、[local_refinement/scores.json](local_refinement/scores.json)。

4. 实际完整评分显示：S29Y通过全部8项预测几何，但7项AF/RMSD均失败；Y105F没有恢复热点；组合同样未恢复正确VHH折叠，并额外出现surface .44失败。因此单靠局部实验接触改善不能保证固定AF3下的折叠/相对姿态。各候选自身折叠诊断见 [reward_fold_diagnosis.json](reward_fold_diagnosis.json)，全部失败规则逐项说明及预测界面残基见 [failure_diagnoses.json](failure_diagnoses.json)。

5. 跨方向读入本次MPNN r1-02（12突变）原始设计与反馈，它恢复B自身CA RMSD .455Å，却没有正确目标姿态。仅将其D29改成Y，保留P31和其他序列，检验本方向接触位点在可折叠背景上的相容性。源是评分前的原始实验骨架设计，绝未使用AF3坐标。局部chi-only比较保留7个氢键/shape约.67，能量基本相近；完整结果见 [reward_fold_contact](reward_fold_contact/reward-report.json)。这不是原样复用MPNN候选，而是新单点因果探针。最终9/15通过：全部8项几何加整体pLDDT .8177；RMSD12.44Å、pDockQ2 .0133、ipTM .22、pTM .66、PAE12.5447Å、ipSAE0仍失败。其B自身CA RMSD3.97Å、FR3.59Å，比原始接触变体更接近实验，但相对MPNN父序列 .455/.428Å明显变差；B原子pLDDT由84.70降至72.18，三个CDR均偏移。这支持接触改善与自身折叠存在序列背景依赖，不能声称已保留父序列的稳定折叠。分区证据见 [fold_contact_comparison.json](fold_contact_comparison.json)。

## 可核验记录

- 提出/构建/评分前hash清单：seed_submission_manifest.json、round1_submission_manifest.json、combo_submission_manifest.json、fold_contact_submission_manifest.json。
- 完整评分原始结果：reward_seed、reward_round1、reward_combo、reward_fold_contact。
- 全部结构的固定A/声明B/hash与评分前mtime核对：[submission_audit.json](submission_audit.json)。
- 编号：contact_proposals_numbering.json、number_combo、number_fold_contact；正式reward各自也重新编号。
- 错误：[error_registry.json](error_registry.json)。两个离开workspace的路径尝试被拒绝；诊断JSON最初NumPy序列化错误；全部已在新输出目录或保留日志的重试中修复。一个失败design调用还含手工序列拼写错误，未构建；实际retry从已记录提案读取序列，已核对完全匹配，不计为新的设计假设。
- 原始seed复制、Rosetta写回seed、14个chi-only诊断PDB存在同序列/不同侧链构象重复；不计入新独特序列或额外fresh对照。没有同序列重复reward，没有把预测结构回填设计。

## 阶段结论

D29S 已成为本方向唯一全15项通过的新候选；其余候选仍按各自失败规则保留。建议优先依据单点因果结果分离VHH自身折叠和EGFR相对姿态；在固定协议不能复现实验种子的背景下，局部接触或几何过筛不能作为实验结合证据。不建议把S29Y+Y105F当作优于S29Y的组合，亦不建议按AF3坐标重摆设计来降低sc_rmsd。

## Task 02 追加：D29S/D29F 位点分解

在 MPNN r1-02 的原始评分前设计背景上，仅将 29 位分别改为原生 Ser 或 Phe，保留 P31 和其余折叠支持序列。两者均独立构建、编号、检查并完成 fresh 15 项评分；未使用 AF3 坐标。

| 候选 | 通过项 | 主要结果 |
|---|---:|---|
| cc_mpnnfold_D29S | **15/15** | sc_rmsd 2.09 Å，pDockQ2 .7814，pLDDT .9327，ipTM .87，pTM .90，PAE 4.2019 Å，ipSAE .7564；near=true，CDR3=8，interface_CDR=.619，shape=.69，hbonds=10，surface=.31，interface_hydrophobicity=47.62 |
| cc_mpnnfold_D29F | 6/15 | sc_rmsd 19.66 Å，pDockQ2 .0117，pLDDT .706，ipTM .20，pTM .65，PAE 14.4302 Å，ipSAE=0；near=true 但 CDR3=0、interface_hydrophobicity=44.12 |

D29S 两个 AF3 样本都恢复了近实验折叠（B CA RMSD .389/.412 Å，FR .377/.406 Å，B 原子 pLDDT 94.13/93.53）和高界面置信度（ipTM .87/.85）。D29F 两个样本均明显失折叠。固定实验骨架上的 chi-only 局部物理分数在父、D29Y、D29S、D29F 之间接近，说明 D29S 全通过来自序列背景与侧链化学的共同作用，不能归因于局部 Rosetta 能量排序。29 位在原晶体及 D29S 预测中与 A51 最近约 6.14 Å，没有直接芳香堆积证据；其效果更可能是保持正确的 VHH/界面构象。

本轮累计更新：提出/构建/编号 16 个独特新序列，完整评分 6 个，1 个全15项通过。详细追加结果见 [task02/result.md](task02/result.md)、[task02/summary.json](task02/summary.json)、[task02/reward/reward-report.json](task02/reward/reward-report.json)；累计逐候选清单见 [summary.json](summary.json)、[summary.tsv](summary.tsv)。D29S 是目前本方向唯一全通过候选，属于结构筛选结果而非实验结合证据。
