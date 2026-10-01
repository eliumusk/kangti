# Reward 来源与实现审计（2026-09-29）

**15 项阈值及比较符与 Germinal 的 PD-L1 VHH 最终过滤配置一致。** 本次补充指标定义、预测器约束、输入绑定及边界验证，形成 `configs/rewards/germinal-af3-v1.json`；原 R0 保留在 archive 中。

这证明判定规则与选定上游版本一致，**不代表已验证真实结合预测能力**。后续已接通 AF3/PyRosetta，完成 4 个真实候选的全部 15 项计算和几何对照；未改造 KN035 的同协议对照也未过线，独立实验校准仍未完成，训练准入关闭。当前结果见 [真实两轮结果](pilot-results.md)，问题解释见 [记录与目标差距](autonomous-exploration.md)。此前 4 项公开 AF3 指标重算的历史证据见 [指标复现](metric-reproduction.md)。论文正文受订阅限制；2026-09-30 已获取完整补充 PDF/数据表，发现论文表 S2/S4 与锁定 GitHub 配置不完全一致，详见 [实验校准](reward-calibration.md)。不声称复现完整论文。

## 来源

- [论文](https://www.nature.com/articles/s41587-026-03187-0)的 Code availability 指向作者仓库，Data availability 指向 [Zenodo](https://doi.org/10.5281/zenodo.20221721)。
- 固定作者仓库 commit：`1e1c1a5b79884ae45abae030c9df90d9423a990a`。
- [最终门槛](https://github.com/SantiagoMille/germinal/blob/1e1c1a5b79884ae45abae030c9df90d9423a990a/configs/filter/final/vhh_pdl1.yaml)。
- `verification/sources/germinal/` 保存原始配置/代码、LICENSE 和逐文件 SHA-256 manifest，测试不随远端 main 自动更新。

## 指标核对

以下行号相对固定 commit。FU = `germinal/filters/filter_utils.py`，AF = `germinal/filters/af3.py`，PR = `germinal/filters/pyrosetta_utils.py`，U = `germinal/utils/utils.py`。

| 指标 | 门槛 | 定义与依据 |
|---|---|---|
| sc_rmsd | < 6 Å | 先对齐抗原，再用 PyRosetta RMSDMetric 默认设置比较生成/外部预测 binder 子结构，不单独重新对齐 binder。固定 Rosetta 源码默认 all-heavy/robust/superimpose=false；后续已通过实际 PyRosetta 平移和侧链对照复核。FU 262、PR 452 |
| clashes | < 1 | 松弛后复合物 CA clash，排除相邻残基。FU 120/140、U 455 |
| pdockq2 | > 0.23 | 当前代码使用 `ipsae 10 10` 输出的 pDockQ2 标量。FU 748、AF 517 |
| external_plddt | ≥ 0.80 | 全复合物 atom_plddts 均值 / 100，不是 binder/CDR-only。AF 499 |
| external_iptm | ≥ 0.75 | 选定 AF3 样本 summary_confidences.iptm。AF 511 |
| external_ptm | ≥ 0.8 | 选定 AF3 样本 summary_confidences.ptm。AF 510 |
| external_pae | < 8 Å | 完整 PAE 矩阵均值，不是界面 PAE。AF 503 |
| ipsae | ≥ 0.6 | 上游取 `ipsae 10 10` 末尾汇总行 ipSAE，AF 517–527。本项目诊断适配器固定官方工具版本并显式选目标/binder 的 max 行；不支持含多个蛋白界面的含糊选择。 |
| binder_near_hotspot | true | 指定热点附近的 CDR 接触条件；多目标链用 AND 汇总。FU 675 |
| cdr3_hotspot_contacts | ≥ 1 | 唯一接触 CDR3 残基数，不是原子对数量。FU 546 |
| percent_interface_cdr | ≥ 0.5 | binder 界面中 CDR 残基比例，0–1。U 940 |
| interface_shape_comp | ≥ 0.6 | PyRosetta InterfaceAnalyzer sc_value。PR 153 |
| interface_hbonds | ≥ 3 | PyRosetta 界面氢键指标。PR 157 |
| surface_hydrophobicity | ≤ 0.4 | LayerSelector 定义的 binder 表面疏水/芳香残基比例，0–1。PR 204–229 |
| interface_hydrophobicity | ≥ 45 | binder 界面疏水残基占比 × 100，不能误用 0.45。PR 133–149 |

`lm_ll`、`binder_score` 不属于这 15 项硬门槛。完整批次通过率的分母固定为要求的候选数量；少交候选或缺指标时没有完整批次通过率。

## 发现与处理

1. **上游默认配置漂移。** 当前 `configs/run/vhh_pdl1.yaml` 第 63/65 行是 Protenix/worst，README 第 515 行仍明确阈值按 AF3 标定。项目显式选择 AF3/best/single-relax 作为待复现基线，属于项目选择，不声称是完整论文配方。改变预测器/样本选择必须版本化，Boltz/Protenix 不能换名套用阈值。
2. **pDockQ2 定义变更。** 当前 commit 使用 ipSAE 工具结果，不能接回旧的 chain-specific 计算而沿用同一版本。
3. **舍入影响门槛。** 上游 PR 253/488 先将界面指标和 sc_rmsd 保留两位小数，FU 443–446 再对汇总值保留四位小数。本地按指标执行相同精度并保留 raw_value；例如 0.79996 变为 0.8000 后判定。
4. **旧结果重放。** 协议 v2 核对候选、靶点、Reward、测量协议哈希及计算器定义版本，仅版本名相同不够。
5. **非法值。** 缺失、非有限数字、错误布尔类型、模型错配、负距离/负计数不能通过；非法规则范围提前拒绝。
6. **科学状态。** 报告携带核验状态，未验证抗体 Reward 和合成任务不会自动进入训练数据。

项目输入/类型/范围检查比上游裸比较函数严格。缺失指标在上游导致过滤失败，本项目记为 incomplete 且批次通过率为空，避免把计算故障视为生物学负例。

## 验证与未完成项

- 逐项核对 15 个门槛和比较符、固定源文件哈希。
- 提取已审阅的上游纯 `evaluate_filters` 函数，在 44 组边界输入上交叉比较，不导入预测器。
- 单独测试舍入、非法范围、输入/协议错配和快照篡改。
- 官方 ipSAE 已固定工具版本，并在真实 AURKA/TPX2 AF3 输出上重算；ipSAE=0.866498、pDockQ2=0.7120 对齐作者参考表。该例子不是抗体，只有 4/15 项可计算，不用于抗体成功率。
- 后续已接通 AF3 推理和 PyRosetta，锁定权重、运行库和随机种子，执行全部 15 项抗体指标及几何对照；本次无 MSA 的局部改造协议不等于完整论文复现。
- 尚需用独立实验正负例评估误判、漏判和适用靶点，之后才能讨论真实结合预测的可信度。

2026-09-30 后续：完成 target MSA 单因素对照、21 对抗原突变/11 个明确负例及 28 例几何评分。阳性置信度改善但仍误放；新 target-MSA 配置仅为研究候选，十五项全过的科学校准未完成。临时诊断脚本的四舍五入选样错误已在新目录补录纠正，原生产 CSV 选样逻辑不受影响。详见 [后续实测](reward-calibration.md#后续实测target-msa-与匹配突变负例)。
