# CEP164 NTD：结构条件多位点序列探索结果

本 worker 已完成：4 组 ProteinMPNN 采样共 128 条、96 个独特序列；从中挑选 5 个非冗余序列，并构建 1 个有明确机制问题的 H32S 精确回退，共 6 个新候选执行完整固定 reward。2 个通过全部 15 项，4 个仅界面疏水比例未过，无缺失指标或预测/评分工具失败。未读取或复用旧 run 候选，原36Z参考由 baseline worker 单独评分。

这些结果支持真实7O0S骨架上的多位点序列可设计性；不构成实验亲和力改善证据，也没有全长CEP164、细胞或TTBK2功能结论。

## 完成内容与保留证据

- 原样输入副本：`inputs/seed-complex.pdb`；来源/hash：`inputs/manifest.json`。SHA256为`70d644397a1c2664cb8b02ac1aafa1ea4dc74db2106c2d5202bc92b15ac174a2`。
- 采样：`sample_cdr3_t015`、`sample_allcdr_t015`、`sample_anchor_t025`、`sample_cdr12_t015`，各32条；各目录保存全部原生FASTA、分数、固定位置、实际调用、种子、版本及输出。ProteinMPNN commit`8907e6671bfbfc92303b5f79c4b5e6ce47cdef57`，模型`v_48_020`，CPU执行。
- 选择理由：`selection_round1.json`、`selection_round2.json`、`selection_round3.json`。前两轮为实际MPNN样本，第三轮为anchor9的H32S精确回退，不冒充新MPNN样本。
- 全部提案及是否实测：`proposal_inventory.json`；96个独特MPNN序列中5个实测，91个明确标为未测。无亲和力分值赋给未测序列。
- 全部6个实测序列、突变、结构路径、15项指标和失败项：`scored_candidates.json`、`scored_candidates.csv`。通过者提交清单：`final_candidates.json`。
- 结构：`design_<id>/design.pdb`；每个结构均在其AF3推理前从原种子通过PyRosetta mutate_residue/6Å邻域repack生成并保存。未使用AF3坐标回填/修正任何设计。
- 编号：`number_<id>/result.json`。所有候选是117 aa、ANARCII 2.0.8/IMGT编号的完整单H链；原VHH框架保持不变。
- 固定reward：`reward_<id>/reward-report.json`、`metrics.json`及其`candidates/<id>/`下全部AF3双样本、ipSAE、prediction.pdb、geometry/relaxed.pdb等。
- 独立完整性审计：`summarize.py`、`structure_validation.json`、`summary-validation.txt`。6个设计/预测/松弛结构均序列完全吻合固定A及声明B，规范必需重原子无缺失，C22/C94身份完整保留。
- 独立原生接触：`contact_diagnostic.py`、`seed_contacts.json`；后验预测/松弛接触解释：`compare_contacts.py`、`contact_comparison.json`、`contact_comparison_final.txt`。这些诊断与固定reward分开记录。
- 未安装依赖、未修改项目源码/共享环境。环境版本与固定协议校验由`doctor/result.json`和各reward provenance保存；新AF3 commit`a66cc5226d5fbcf7b08af4495af6fd7262178e38`，PyRosetta`2026.29+releasequarterly.80a0635615`。全部6个reward协议hash相同：`50ccd0b2d720b42488fa924e01fa11130c48050cae577f911ef6aa5207ad8594`。

## 固定协议实际结果

| id | 通过项 | sc_rmsd Å | ipTM | ipSAE | pDockQ2 | shape | hbonds | surface | interface % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mpnn_cdr3_core4 | 14/15 | 1.90 | .84 | .7389 | .3135 | .60 | 11 | .38 | 38.46 |
| mpnn_allcdr_consensus11 | 14/15 | 2.38 | .86 | .7507 | .5030 | .67 | 17 | .37 | 43.33 |
| mpnn_anchor9 | 15/15 | 1.92 | .85 | .7251 | .4707 | .66 | 14 | .38 | 48.39 |
| mpnn_cdr12_match9 | 14/15 | 2.08 | .86 | .7670 | .4239 | .66 | 19 | .33 | 40.00 |
| mpnn_allcdr_L105_12 | 14/15 | 2.33 | .83 | .6903 | .3899 | .65 | 17 | .38 | 40.74 |
| mpnn_anchor8_S32 | 15/15 | 1.60 | .83 | .7199 | .2995 | .70 | 18 | .38 | 46.67 |

四个未通过者都仅失败于`interface_hydrophobicity >=45%`；其余14项通过。六个候选均无CA clash，均通过热点/CDR指标；完整指标见JSON/CSV，不以表中节选替代全15项报告。baseline的原参考15/15通过不计为新候选。

通过的候选序列：

`mpnn_anchor9`，G26S/S28F/H29S/F30A/S32H/N52K/V99L/A100S/S105L：

```text
QVQLQESGGGLVQAGGSLNLSCVASSSFSANHMGWYRQAPGKQRDLVADISKDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALSGRAFLYWGQGTQVTVSS
```

`mpnn_anchor8_S32`，相对anchor9仅H32S回退；相对原参考8突变：

```text
QVQLQESGGGLVQAGGSLNLSCVASSSFSANSMGWYRQAPGKQRDLVADISKDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALSGRAFLYWGQGTQVTVSS
```

## 机制判断与边界

1. **存在条件耦合。** 仅CDR3采样中N95Q为31/32，A96G/A98E/V99L为32/32；联合CDR1/2采样时A96却25/32保留原生A，A98也15/32保留A。G101/R102/A103/F104/Y106在自由采样中均32/32原生，符合重要原生接触/骨架约束，但这些频率不是结合概率。
2. **保留完整原CDR3有益于部分指标，并非保证过筛。** 精确CDR1/2-match9对照相较allcdr11，ipSAE从.7507升至.7670，hbonds17→19，surface.37→.33；interface43.33→40.00%。因此不能把N95Q/V99L视为简单、有独立证据的改善。
3. **S105L不是单向增益。** allcdr11+S105L的ipSAE降至.6903，interface也降至40.74%；原生A71邻近packing提案获得了负向检验结果。接触集合变化使指标分子与分母均变，不能用单纯残基计数解释anchor9通过。
4. **S32H不是协调候选通过所必需。** H32S精确回退仍15/15，shape.70、hbonds18；但ipTM/ipSAE、pDockQ2下降。原生晶体S32参与水桥的证据来自`workers/chemistry/analysis/stage-03-water-correction.md`，所以保留S32的控制有物理依据。当前无显式水预测，不能声称水网络已被恢复。
5. **“保护锚点”指序列，非所有几何保持。** anchor9的A19–N31极性距离由原2.816变为relaxed10.899Å，A88–R102由2.757变为5.769Å；A65–N95仍3.052Å、A21–Y106仍2.524Å。anchor8_S32对应A19–N31为4.845Å、A88–R102为2.753Å、A65–N95为3.201Å、A21–Y106为2.544Å。H32S回退与部分原生接触的改善相伴，但不能据单一固定种子推出因果或亲和力提升。
6. **疏水门槛存在原子定义敏感性。** 固定定义包含Rosetta氢；anchor9为15/31=48.39%，anchor8为14/30=46.67%。独立heavy-only 4Å诊断分别12/27=44.44%、11/26=42.31%；参考也有此敏感性。后者不是替代评分，不据其更改通过状态。
7. **二硫键身份与几何必须区分。** 原种子及所有未松弛提交设计的B22 SG–B94 SG为3.561Å；Cys身份及全重原子保留，但不是标准成键距离。AF3预测约2.04–2.16Å，固定relaxed约2.02Å。发现后未回填设计；已交主会话/来源方向核查原7O0S连接与物理意义。不能写成原提交结构已形成正常二硫键。

## 失败记录、限制和后续

唯一科学工具调用失败是初始跨workspace的inspect：`inspect_seed/error.json`（Artifact path leaves its workspace）。原样复制输入并记录hash后，以`inspect_seed_copy/result.json`恢复；doctor、全部4次sample、6次design、6次number、6次reward均完成。没有未完成科学进程。`selection_round*.json`保留选择当时的状态，最终是否实测以`proposal_inventory.json`/`scored_candidates.json`为准。

两条通过序列相对原参考没有全面占优：参考ipTM .86、ipSAE .7702，而anchor9为.85/.7251、anchor8为.83/.7199。建议将它们作为多位点设计及S32必要性检验的候选保留，先依据已生成第二AF3样本和独立物理模型评估鲁棒性，再决定实验优先级。91个未测MPNN序列不是失败也不是成功，不建议仅按NLL补量。进一步序列探索应由具体接触/溶剂或构象假设驱动；最终改进仍需表达、稳定性及实测结合验证。
