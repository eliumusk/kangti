# 多抗原探索输入

这里保存可直接运行的探索构建体；`data/antigens/` 继续保存原始全长序列。它们是开发探索输入，尚不是独立训练/验证/盲测划分。

| 输入 | 抗原构建体 | 热点依据 | 初始 VHH |
|---|---|---|---|
| IL-3 / `il3-germinal-site` | P08700 第 28–139 位，112 aa，固定 Germinal 版本提供的 WT 结构 | 同版本 `configs/target/il3.yaml`：本地 23/25/26/31/40/104 | 5JDS KN035 骨架刚体放置，未证实结合 IL-3 |
| IL-20 / `il20-il20ra-site` | Q9NYY1 第 25–176 位，152 aa，4DOH 链 A 去除非天然 N 端 Ala24 | 4DOH 链 A 与 R（IL20RA）接触：UniProt 60/63/67 → 本地 36/39/43 | 同上，未证实结合 IL-20 |
| IL-20 / `il20-il20rb-site` | 同一成熟链 | 4DOH 链 A 与 B（IL20RB）接触：UniProt 107/110/114 → 本地 83/86/90 | 同上 |
| IL-4 / `il4-il4ra-site` | P05112 第 25–153 位，129 aa，2.3 Å 实验结构 1IAR 链 A，无内部缺失 | 1IAR 与受体链 B 接触：本地 9/81/85/88；作为结构接触区域，未声称逐位点能量热点 | 同上，未证实结合 IL-4 |

IL-3 使用上游准备好的结构，来源记录不将其宣称为实验解析结构。IL-20 来源为 2.8 Å 实验受体复合物。每个来源文件、链号、UniProt 映射和热点接触距离均保存在 `sources/` 与 `*-provenance.json`。不拼接缺失的内部残基，不伪造未观测的原子。

起始 PDB 中 A 是抗原，B 是未改序列的 KN035 可编号 VHH 骨架；B 只经过独立于 AF3/Reward 的刚体放置。初始姿态仅供探索工具使用，不能算阳性对照，也不能作为初始结合成功证据。Agent 可以自主更换生成方法、序列、环长或构象。

`python -m scripts.prepare_cytokine_targets` 可从冻结源数据重新生成构建体、位点映射和起始姿态，需要项目 metrics 依赖。输入清理选择最高占有率的 alternate atom，保留完整标准骨架并逐链从 1 编号。

新增 IL-4 使用 `python -m scripts.prepare_cytokine_targets --antigen il4` 单独重建；默认仍只重建原有 IL-3/IL-20。IL-4 的 MSA 共 163 行（162 条不同对齐序列），对应完全相同的 129 aa 构建体；AF3 bucket 为 384，其余测量设置及 15 条规则沿用已有协议。

MSA 为相应抗原构建体的 ColabFold UniRef 搜索结果，IL-3 89 行，IL-20 1067 行；不使用配对 MSA、binder MSA 或模板。`target.a3m` 和 `msa-provenance.json` 固定查询、结果哈希与来源；不声称数据库版本与论文一致。

新 Reward 配置完整保留 PD-L1 v2 的 15 条规则和阈值，只为各抗原固定不同的目标 MSA、范围说明与 AF3 长度 bucket（IL-3 256，IL-20 384）。跨靶点适用性属于待实验检验的假设；计算通过统计与真实结合证据分别记录。
