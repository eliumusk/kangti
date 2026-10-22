# Reference 阶段结果：7O0S / 36Z（阶段完成）

本阶段只提交了未修改的实验种子 `7O0S` 复合物，作为本 run 的 reference 正式评分基线；没有将其称为新设计，也没有修改正式筛选协议。输入、结构及其来源副本位于 [`inputs/`](inputs/)，正式调用结果位于 [`reward-01/`](reward-01/)。

## 正式 reward（germinal-af3-live）

`reward-01/result.json` 与 `reward-report.json` 显示 fresh AF3 已执行（target-only 冻结 MSA、seed 20260929、10 recycles、2 diffusion samples、best、single relaxation），reference 通过 15/15 规则。AF3 选中的 sample 是 `seed-20260929_sample-0`（ranking score 0.8783881；sample-1 为 0.8503086）。完整可机读指标复制于 [`candidate-15-metrics.json`](candidate-15-metrics.json)。

|指标|值|阈值|结果|
|---|---:|---:|---|
|sc_rmsd|2.26 Å|< 6|通过|
|clashes|0|< 1|通过|
|pdockq2|0.4035|> 0.23|通过|
|external_plddt|0.8819|≥ 0.8|通过|
|external_iptm|0.86|≥ 0.75|通过|
|external_ptm|0.87|≥ 0.8|通过|
|external_pae|5.2027 Å|< 8|通过|
|ipsae|0.7702|≥ 0.6|通过|
|binder_near_hotspot|true|true|通过|
|cdr3_hotspot_contacts|4|≥ 1|通过|
|percent_interface_cdr|0.6364|≥ 0.5|通过|
|interface_shape_comp|0.63|≥ 0.6|通过|
|interface_hbonds|15|≥ 3|通过|
|surface_hydrophobicity|0.36|≤ 0.4|通过|
|interface_hydrophobicity|45.45%|≥ 45%|通过|

最接近边界的是 interface_hydrophobicity（45.45%，只高于 45% 0.45 个百分点）及 interface_shape_comp（0.63，余量 0.03）；设计方向改变 CDR/骨架时应避免降低这两项。该 reward 是结构筛选分数，不是此次 run 的新亲和力实验。

## 输入与结构完整性

[`inspect-01/result.json`](inspect-01/result.json) 确认链 A/B 序列分别为固定 103 aa CEP164 片段与 117 aa 36Z。[`diagnosis-01/diagnosis.json`](diagnosis-01/diagnosis.json) 以 canonical heavy atoms 独立复核：A/B 均无缺失重原子、无内部缺口、残基连续；相邻 C–N 距离 A 1.314–1.340 Å、B 1.320–1.341 Å；与原始 `targets/cep164-ntd/sources/7O0S.cif` 对应原子最大坐标差 0.00085 Å（浮点/格式转换量）。reference 设计 SHA256 为 `70d644397a1c2664cb8b02ac1aafa1ea4dc74db2106c2d5202bc92b15ac174a2`。ANARCII 2.0.8 / IMGT 编号结果位于 [`number-01/result.json`](number-01/result.json)，CDR/CDR3 位置与任务固定列表一致。

## 预测与晶体姿态的成因诊断（非正式门槛）

[`diagnosis-01/diagnosis.json`](diagnosis-01/diagnosis.json) 读取 crystal、AF3 selected sample-0、其 relaxed 结构及未选 sample-1；没有把预测坐标写回设计。统一 canonical heavy-atom 4 Å 接触统计显示：

- 晶体界面有 26 个 B 残基；AF3 sample-0 有 29 个，native residue-pair 恢复率 73.7%，pair Jaccard 0.553。预测保留大部分主体界面，但接触集合发生合理重排。
- 热点 A1 在晶体中最近 B 原子 2.213 Å，在 AF3 sample-0 中为 10.927 Å；A21 为 1.918 Å，A6 为 2.461 Å。因正式 `binder_near_hotspot` 使用热点 5.3 Å 邻域并要求至少 3 个 CDR 接触，A1 缺少直接接触并不导致规则失败。
- A 链全局 CA 对齐 RMSD 为 2.06 Å；A1–22 局部偏差为 4.19 Å，而 A23–103 为 0.78 Å（局部自对齐分别 3.58 Å 与 0.59 Å）。B 在 A 对齐后 all-heavy RMSD 为 2.26 Å，B 自身 CA 拟合为 1.15 Å；CDR3 自身拟合 0.67 Å，CDR1 偏差较大（2.74 Å）。Relaxed 结构使 B 对晶体偏差增至 2.67 Å，但仍在 sc_rmsd 门槛内。
- AF3 sample-1 的诊断 B RMSD 更低（1.34 Å），但 native ranking 低于 sample-0；正式协议要求 sample-0，不能用 sample-1 替换或回填设计。

这些结果与论文的结构描述一致：原文（Rosa E Silva *et al.*, *Structure* 2022, DOI 10.1016/j.str.2021.08.007；原文副本 [`sources/article-bioc.json`](sources/article-bioc.json)，全文文本 [`sources/article-text.txt`](sources/article-text.txt)）报告 CEP164<sup>1–109</sup> 的最前 1–23 残基在溶液中高度灵活，且 36Z CDR3 位于 WW 域与 α 螺旋束之间、形成桥连接触。因而 AF3 在 A1–22 的偏移并非整体折叠失败；主体 A23–103 及 CDR3 保持接近晶体，而 N 端局部姿态可变。论文还报告 36Z-CEP164<sup>1–109</sup> 晶体分辨率 1.7 Å（7O0S），并使用单独表达/纯化的 CEP164<sup>1–109</sup> 与 36Z；这些是结构/构建信息，不等同于本次 candidate 的新结合测定。

## 固定协议中各指标的结构归属

|指标组|实际读取的结构/数据|
|---|---|
|sc_rmsd|提交 design 经 A 链 CA 对齐至 unrelaxed AF3 后，用 pinned PyRosetta RMSDMetric 默认 all-heavy 比较 B；无 B 自对齐|
|external_plddt / external_pae|selected AF3 全复合物 atom_plddts 平均 / 完整 PAE 矩阵平均|
|external_iptm / external_ptm|selected AF3 原生 summary_confidences|
|ipsae / pdockq2|selected unrelaxed AF3 结构与 PAE，经 pinned ipSAE 程序的 A/B Type=max 行|
|clashes / hotspot / CDR / shape / hbonds / hydrophobicity 共 8 项|selected AF3 经过 single constrained Rosetta relaxation 后的结构|

特别应区分：`hotspot_residues` 以 relaxed PDB 内**全部原子（含保留的氢）**计算 4 Å 界面；formal `interface_hydrophobicity=15/33=45.45%`。独立 canonical-heavy-only 诊断为 11/27=40.74%，多出的全原子界面残基是 B1、2、29、58、59、98。此差异不是新的正式失败，也不允许改门槛；应在设计诊断时采用与门槛一致的定义。源码和实际计数见 [`diagnosis-01/interface-atom-definition.json`](diagnosis-01/interface-atom-definition.json)。正式 CA-only `clashes=0` 也不意味着所有重原子短接触为零。

热点邻域由 A 链 **CA–CA** 距离 ≤5.3 Å 构成；随后 `get_residue_contacts` 检查 key-atoms ≤6 Å（并纳入其识别的氢键）。选中 relaxed 结构的 hotspot_region 为 A[1,2,20,21,22,5,6,7,11,12]，unique CDR contacts=12，unique CDR3 contacts=4。

每残基的靶标 CA 位移与 AF3 pLDDT 已逐残基写入 `diagnosis-01/diagnosis.json`；尝试绘图时运行环境缺少 matplotlib，失败日志保留在 `diagnostic-failures.md`。坐标计算、两个原生 AF3 sample 的证据均未改变设计结构。

## 构建体和证据边界

7O0S 是由 CEP164<sup>1–109</sup> 单独结晶构建体得到的 103 aa 连续观测片段；输入省略未观测的构建体末端残基，不连接内部缺口。36Z 是骆驼科 VHH 序列，输入为连续 117 aa 可 IMGT 编号域。该 reference 保留了实验观察到的选定原子坐标，且 `prepared_seed_is_known_binder=true` 只表示原始同源复合物的结构证据。来源论文做过复合物结构和其他 CEP164/TTBK2 生化实验，但本任务没有重新测定 36Z 或任何新构建体亲和力，不能推断全长 CEP164、细胞功能或 TTBK2 招募。

## 过程记录与后续建议

- 工具日志、AF3 原生 confidence、ipSAE 表、relaxed 结构、numbering、输入哈希均保存在 `reward-01/candidates/reference_36Z_unmodified/`。
- 诊断源码及其固定副本见 [`diagnosis-01/diagnose.py`](diagnosis-01/diagnose.py) 与 [`source-code/manifest.json`](source-code/manifest.json)。一次早期诊断脚本迭代因错误迭代 Bio.PDB `Structure` 对象失败，记录在 [`diagnostic-failures.md`](diagnostic-failures.md)；不影响正式 reward。
- 对其他方向的实质建议：保留能稳定重现 A23–103/WW–螺旋束主体姿态的骨架和 CDR3 形状；不要把 A1 的直接接触当作硬性目标，因为正式热点规则允许热点邻域接触且参考 sample-0 已通过；序列/骨架修改需重点监视 interface_hydrophobicity（45.45%）与 interface_shape_comp（0.63），并保持 CDR3 至少一个热点接触。所有新候选须先保存独立设计坐标，再进行正式 reward。

**本阶段已完成：reference 的唯一正式评分、输入完整性审计、AF3/晶体姿态成因和 CEP164<sup>1–109</sup>/36Z 构建体证据边界均已记录。**
