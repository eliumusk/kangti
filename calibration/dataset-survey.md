# 校准用公开带标签数据集调研（2026-10-08）

目的：为 reward 管线（AF3 + 15 项结构规则 → 通过/不通过）寻找带真实实验标签的公开数据，用作校准的"标准答案"。所有数字由调研 agent 从原始论文、官方下载页或实际下载的数据文件核实，附来源链接。

## 结论先行

- **不存在**公开的、同时带阴性标签和亲和力数值的 VHH 专属 benchmark。阴性标签整体稀缺，是主要缺口。
- 最贴合"候选序列 + 抗原 → 比对实验标签"形态的现成数据：**IgDesign**（1,243 条 SPR 二元标签 + KD）和 **FLAb2 的 VHH 子集**（AVIDa-hIL6 573,892 条 bind/no-bind）。
- 重要警示：AbBiBench 官方 leaderboard 上 **AF3 置信度与亲和力的平均 Spearman 相关只有 −0.02**（最好的 ProteinMPNN 为 0.30）。校准面板必须包含这个基线对比，我们的 15 项规则需要证明超越它。
- FLAb2 中最大的两个结合数据集（li2023machine 3.16M 条、engelhart2022 352K 条）的标签是**模型预测值而非实验值**，校准用途必须剔除。

## 清单表

| 数据集 | 规模（可用条目） | 标签形式 | 抗体格式 | 抗体序列 | 抗原序列 | 结构 | 许可 | 适配用途 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [SKEMPI 2.0](https://life.bsc.es/pid/skempi2) ([论文](https://doi.org/10.1093/bioinformatics/bty635)) | 7,085 条突变；其中抗体-抗原(AB/AG) 1,149 条 / 53 个复合物 | wt/mut Kd，可换算 ΔΔG（−4.91~+7.94 kcal/mol），有方向 | 混合（Fab 为主；EGFR-VHH 3 个复合物仅 8 条） | 有（经 PDB） | 有 | 有（PDB） | **CC BY 4.0** | ΔΔG 方向/幅度敏感性校准 |
| [AB-Bind](https://github.com/sarahsirin/AB-Bind-Database) ([论文](https://doi.org/10.1002/pro.2829)) | 1,101 条突变 / 32 个复合物；\|ΔΔG\|>1 高置信子集 527 条 | ΔΔG（kcal/mol），有方向 | 混合，Fab/Fv 为主 | 部分（经 PDB） | 部分（经 PDB） | 有（仓库附带 PDB） | **无明确许可**（社区事实标准） | 与 SKEMPI 合并去重后做突变效应校准 |
| [AbBiBench](https://github.com/MSBMI-SAFE/AbBiBench) ([arXiv](https://arxiv.org/abs/2506.04235), [HF 数据](https://huggingface.co/datasets/AbBibench/Antibody_Binding_Benchmark_Dataset)) | >184,500 条测量，14 抗体 × 9 抗原 | −log Kd 或 log enrichment（连续） | 双链 Fv（scFv/Fab），无 VHH | 有 | 有 | 有（WT 复合物 PDB） | **CC BY 4.0** | 连续值/排序校准（Spearman） |
| [AbRank](https://github.com/biochunan/AbRank-WALLE-Affinity) ([arXiv](https://arxiv.org/abs/2506.17857)) | 342,357 条配对 Ab-Ag | 异质连续值（Kd/IC50/escape），官方任务为 ≥10× 亲和力差的成对排序 | Fv，无 VHH | 有 | 有 | 无实验结构（官方提供预测结构） | **CC BY-NC 4.0** | 强弱结合对排序验证 |
| [FLAb](https://github.com/Graylab/FLAb) ([bioRxiv](https://www.biorxiv.org/content/10.1101/2024.01.13.575504v1.full)) | ~13,384 条 / 17 个景观 | 混合（表达/Tm/聚集/亲和力） | 双链，无 VHH | 有 | 无（需回填） | 无 | 逐数据集混合 | 已被 FLAb2 覆盖，不单独用 |
| [FLAb 2](https://github.com/Graylab/FLAb) ([论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12767642/)) | >4M 数据点 / 240 个数据集 / 7 类性质 | 混合；结合类多为 bind/no-bind 二分类 | 混合，**含 VHH** | 有 | 无（抗原固定，可回填） | 无 | 逐数据集；VHH 子集 **CC BY-NC** | **VHH 二分类校准首选** |
| ↳ AVIDa-hIL6（FLAb2 子集） | **573,892 条 VHH**，固定抗原 hIL6 | bind / no-bind 二分类 | VHH | 有 | 固定（hIL6） | 无 | CC BY-NC | VHH 通过/不通过判别校准 |
| ↳ SARS-CoV-2 VHH corpus（FLAb2 子集） | **77,004 条 VHH** | bind / no-bind 二分类 | VHH | 有 | 固定（Spike） | 无 | CC BY-NC | 同上，第二个抗原 |
| [SAbDab2](https://sabdab2.opig.stats.ox.ac.uk/) ([论文](https://www.biorxiv.org/content/10.64898/2026.06.16.732554v1.full)) | 22,548 结构实例；**VHH 2,542 实例 / 812 独特序列** | **无结合标签**（新版已移除亲和力字段） | 混合含 VHH | 有 | 有 | 有（mmCIF） | **CC BY 4.0** | 真阳性结构集 + AF3 输入模板来源 |
| [IgDesign](https://github.com/AbSciBio/igdesign) ([bioRxiv](https://www.biorxiv.org/content/10.1101/2023.12.08.570889.full)) | **1,243 条变体 / 7 抗原体系**（binder 258 条，带 KD 321 条） | SPR 二元标签 + KD(nM) | Fab（CDR-H 移植设计） | 部分（HCDR1-3 + 参考框架 PDB 可拼全） | 有 | 有（每体系参考复合物） | **MIT** | 形态最匹配：设计序列 + 抗原 + 二元标签；阴性为"设计失败"语义 |
| [CoV-AbDab](http://opig.stats.ox.ac.uk/webapps/covabdab/) ([论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7558925/)) | 12,918 条；**719 条带完整序列的 VHH** | 条目式（Binds/Doesn't Bind/Neutralising），Nb 阴性仅 34 条，无数值 | 混合含 VHH | 部分 | 隐含（均为冠状病毒蛋白） | 124 条 Nb 有 PDB | **CC BY 4.0**（2024-02 后停更） | VHH 真实阳性召回校准 |
| [sdAb-DB](http://www.sdab-db.ca) | 1,446 条 sdAb 序列 | 无结合标签 | VHH | 有 | 无 | 195 条有 | 未明确 | 仅作序列库，不进校准 |
| [INDI/INDI2](https://naturalantibody.com/indi2/) | 11M+ NGS 序列 | 无结合标签 | VHH | 有 | 无 | 部分 | 非商业免费 | 仅作序列库 |
| [PLAbDab-nano](https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkae881/7816862) | ~5,000 条 VHH/VNAR | 无结合标签 | VHH | 有 | 无 | 部分 | 免费 web | 仅作序列库 |

## 结构性局限（校准设计时必须面对）

1. **阴性标签稀缺**：SKEMPI/AB-Bind 是"已知复合物上的点突变"，校准的是突变效应敏感性，不是"全新序列判别力"；IgDesign 的阴性是"设计失败"，不是天然阴性；CoV-AbDab 的 VHH 阴性只有 34 条。阴性面板大概率需要**自行构造错配抗原对**（同一 VHH × 无关抗原）来补。
2. **格式错配**：带 KD/ΔΔG 的高质量数据几乎全是双链抗体；VHH 数据只有二分类标签。两层结论要分开下，不能混成一个准确率。
3. **许可分层**：SKEMPI 2.0 / AbBiBench / SAbDab2 / CoV-AbDab / IgDesign 许可干净（CC BY / MIT）；AVIDa-hIL6、AbRank 为 CC BY-NC，学术研究可用、商用训练受限；AB-Bind 无书面许可。采样时按许可分组记录。
4. **标签噪声分级**：SPR/ITC 测的 Kd > 展示筛选的 enrichment > 高通量 bind/no-bind。校准报告按标签质量分层，不混算。
