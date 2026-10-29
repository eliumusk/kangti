# 抗体设计 agent、reward 与 harness 快速调研

日期：2026-10-27  
目的：判断当前项目下一步应优先优化 reward，还是优化 agent harness、工具路由和提示词。

## 先给结论

当前不建议继续堆 AF3/Rosetta 同族特征，也不建议马上把 V5.1 综合分变成新的门。项目已有证据显示 `binding_evidence` 在富集的 Adaptyv pilot 上 AUC 0.618，且 `pmvk` 方向反转；最新的 `adaptyv-family-report-20261027.md` 仍判为 ambiguous。V4 在 10 靶点上已经完成一次可解释的校准，实际通过靶点从 2/10 到 5/10，厚 pass 从 2 到 9，但解的独立性和靶点差异仍是主要问题。

因此下一阶段应以 **harness 行为和路线选择** 为主，reward 只保留冻结的 V4 门和只读的 `lab verify`。推荐投入比例约为 80% harness / 20% reward，后者只做离线 replay、数据收集和未来真正独立信号的准备。

## 近期高信号论文与系统

| 工作 | 年份/来源 | 主要做法 | 对本项目的启示 | 开放入口 |
|---|---|---|---|---|
| The Virtual Lab of AI agents designs new SARS-CoV-2 nanobodies | Nature 2025 | LLM PI 组织多个专长 agent，通过 team/individual meetings 设计 ESM + AlphaFold-Multimer + Rosetta 管线；92 个设计，湿实验得到跨变体有效候选 | 最接近 agent harness 的公开范例，但依赖人类高层反馈；核心是角色分工、会议式信息汇总和实验闭环，不是一个更复杂的 scalar reward | [论文](https://doi.org/10.1038/s41586-025-09442-9)；[GitHub](https://github.com/zou-group/virtual-lab) |
| Agent-Guided De Novo Design of Nanobody Binders Against a Novel Cancer Target | bioRxiv 2026 | hotspot 推荐 agent → RFantibody/IgGM/mBER 多生成器、多结构和多 framework → 多指标 Pareto → YSD/FACS → SPR；288,000 设计，116 个进入 SPR，46 个有可靠 kinetic fit | 目前最像“agent + 工具面 + 实验”的新范例。它把 agent 用在目标/热点和路线编排，把最终判定留给 YSD/SPR；多样 generator、framework 和 Pareto 选择比 universal reward 更关键 | [预印本](https://doi.org/10.64898/2026.04.13.717816) |
| An autonomous LLM-agent platform for computational binder design and conjugation-aware prioritization of ADCs | bioRxiv 2026 | 32 个容器化工具、tier-based routing、ipSAE 路由过滤、265 个案例的 failure-to-knowledge distillation；结果仍是计算预测，未做实验验证 | 对 harness 的直接参考是分层路由和失败知识蒸馏；其计算结果不能证明 reward 有真实 binding 语义 | [预印本](https://doi.org/10.64898/2026.04.21.719907) |
| MIMOSA: Guiding De Novo Antibody Design with Natural Interaction Fingerprints | bioRxiv 2026 | 从已知 cognate binder 提取残基身份和几何指纹，作为推理时约束，兼容 RFantibody 与 BoltzGen；在 3 个 unconstrained 几乎为零的靶点上报告 20–26% hit rate | 有已知结构种子时，最值得加强的是 interaction fingerprint / hotspot transfer，而不是把 novelty 加进 reward；这和本项目的 seed、prior card 方向一致 | [预印本](https://doi.org/10.64898/2026.09.24.753155) |
| Efficient generation of epitope-targeted antibodies with Germinal | Nature Biotechnology 2026 | ColabDesign hallucination + AbMPNN + 结构共折叠；支持 nanobody/scFv、表位约束和多模型配置，公开代码与协议 | 不是 agent，但说明成熟 pipeline 是“结构生成 → 抗体序列重设计 → 共折叠/多次 relax → 过滤”，并将 developability 与 binding 分开；可作为工具路由基线 | [论文](https://doi.org/10.1038/s41587-026-03187-0)；[GitHub](https://github.com/SantiagoMille/germinal) |
| BoltzGen: Toward Universal Binder Design | bioRxiv 2025 | 全原子生成，规格语言显式约束结合位点；refold、质量过滤、排序和 diversity set 分开；9 个低同源新靶点中 6 个得到 nM binder 的靶点级报告 | 生成器输出应先独立过滤和多样性选择，再送昂贵 reward；不要让 agent 把中间 trajectory 当最终候选 | [预印本](https://doi.org/10.1101/2025.11.20.689494)；[GitHub](https://github.com/HannesStark/boltzgen) |
| mBER: Controllable de novo antibody design with million-scale experimental screening | bioRxiv 2025 | 结构 template + sequence conditioning 的反向优化；超过 1M VHH、145 靶点实验筛选；代码开放 | 说明 target/template/format conditioning 可能比继续微调通用阈值更有价值；也说明实验标签规模是 reward 能否升级的前提 | [预印本](https://doi.org/10.1101/2025.09.26.678877)；[GitHub](https://github.com/manifoldbio/mber-open) |
| Atomically accurate de novo design of antibodies with RFdiffusion | Nature 2025 | RFdiffusion + ProteinMPNN + RF2，VHH/scFv/全抗体；YSD、SPR、亲和成熟和 cryo-EM 结构验证 | 结构姿态正确、真实 binding 和亲和成熟是不同证据层；计算 pass 不能替代实验，也不能把 pose proxy 当 affinity reward | [论文](https://doi.org/10.1038/s41586-025-09721-5)；[GitHub](https://github.com/RosettaCommons/RFantibody) |
| Zero-shot antibody design in a 24-well plate（Chai-2） | bioRxiv 2025 | 低 N 直接设计，52 个无已知 PDB binder 靶点，每格式最多 20 个候选；报告 26/52 靶点有 hit、VHH 平均命中率 20% | 强调“每靶点少量候选 + 尽快实验”比无限计算优化更能检验真实价值；模型闭源，作为外部性能参考而非复现基线 | [预印本](https://doi.org/10.1101/2025.07.05.663018) |

## 可直接查看的仓库

| 仓库 | 角色 | 当前可复用部分 |
|---|---|---|
| [virtual-lab](https://github.com/zou-group/virtual-lab) | LLM team/meeting harness | 角色分工、会议式汇总、科学工具调用；纳米抗体示例公开 |
| [boltzgen](https://github.com/HannesStark/boltzgen) | 全原子生成与后过滤 | config/spec、refold、filter、rank、diversity set；README 明确支持独立重跑 filtering |
| [RFantibody](https://github.com/RosettaCommons/RFantibody) | 结构生成 | RFdiffusion + ProteinMPNN + RF2 的清晰三段式 CLI |
| [germinal](https://github.com/SantiagoMille/germinal) | 表位条件的 VHH/scFv pipeline | hallucination、AbMPNN、cofolding、multi-relax 和 fail-loud filter |
| [mber-open](https://github.com/manifoldbio/mber-open) | template/sequence-conditioned binder design | 模块化 template、trajectory、evaluation 和 protocol 配置 |
| [IgGM](https://github.com/TencentAI4S/IgGM) | 抗体生成模型 | 可作为独立生成器和序列/结构条件化路线 |
| [EasyNano](https://github.com/YueHuLab/EasyNano) | ESMFold2 可微 CDR 设计 | 轻量、表位定向的 CDR 优化；目前主要是计算证据 |
| [mosaic](https://github.com/escalante-bio/mosaic) | 组合目标梯度设计框架 | 可把多个预测器组合成生成器；VHH 示例尚无公开湿实验命中率 |

## 与本项目的对应关系

当前项目已有很多论文中常见的科学组件：RFantibody、IgGM、Germinal、BoltzGen、BindCraft2、Mosaic（环境收尾中）、Chai-1、ESMFold2、V4 逐规则 reward、先验卡和 portfolio audit。短板主要不在“还缺不缺一个生成器”，而在以下可测的 harness 问题：

1. **路由是否真正改变了行为。** cfl1 舰队中 `fin` 的 7/7 evaluation 通过，`generator` 65/0，`pose` 16 次工具调用却没有正式 evaluation；这说明角色和工具的实际转化率差异很大，需要做路由 A/B，而不是继续盲加工具。
2. **失败是否快速转成下一步决策。** 已出现设计坐标与候选序列不一致的输入错误；prompt 目前要求 agent 自主恢复，但还没有把“失败类型 → 明确切换动作”做成可统计的 harness 事件。
3. **多 agent 是否产生互补信息。** 当前 5+1 是并行 campaign，已有跨舰共享序列为 0；需要比较“独立探索 + finisher”与“共享中间摘要后再分工”，而不是默认更多 agent 就更好。
4. **工具是否按成本分层。** 外部开放 pipeline 普遍是廉价生成后过滤，再把少量候选送昂贵结构/实验；当前 prompt 已有这一纪律，但应把每个生成器的候选数、top-K、stage conversion 和 GPU-hour 记录成统一指标。
5. **种子/表位先验是否被真正利用。** MIMOSA 的最新信号表明，已知 binder 的 interaction fingerprint 可能比通用 reward 更有价值；项目已有 seed 和 prior card，可优先做“热点/接触指纹 → 生成规格”的小实验。

## 路线判断

### Reward

短期冻结 V4 作为门，保留 `lab verify` 只读第二意见。只做三件事：

- 离线 replay 现有历史和公开湿标签，避免在 39 条 pilot 上拟合权重；
- 记录每靶点、每生成器、每 evidence family 的分布漂移和校准样本量；
- 只有在拿到真正独立的信号（序列亲和力模型、足够的每靶点标签或湿实验）后，再设计 V5.2。

### Harness

优先做一个小型、可回退的 A/B，而不是全面重写：

1. 固定 2–3 个已有靶点、相同 seed、相同 GPU 和时间上限。
2. 比较当前 prompt 与“失败类型路由 + sibling 摘要 + 明确 top-K/停止条件”的版本。
3. 保持生成器集合不变；只改变工具选择和信息流。
4. 主要指标用 `fresh pass / GPU-hour`、`effective_independent_cdr3 / GPU-hour`、`time-to-first-evaluation`、`stage conversion`、输入错误率和跨舰共享率。
5. 先完成 Mosaic 适配器作为一个可选生成器，但不把它的输出自动视为更优，也不因接入它就重写 reward。

最小成功标准是：在相同预算下，harness 让有效独立解或到达正式 evaluation 的比例上升，同时不靠重复同一 framework 的 pass 数膨胀。若 A/B 没有改善，再考虑换 prompt 或减少角色；不要同时改 reward、工具和任务书。

## 证据边界

- 外部论文中最可信的结果都把 YSD/FACS、SPR/BLI 或功能实验作为最终证据；计算分数只用于生成、过滤和排序。
- 2026 年的 agent 平台论文里有不少只有计算结果的工作，不能用来证明其 reward 能预测真实 binding。
- 不同工作的“命中率”分母不同（靶点级、候选级、格式级），不能横向排成排行榜。
- 当前项目的 V4、Adaptyv 和舰队数字来自仓库内报告，不是本次外部检索重新计算的结果。

## Safe queries used

- `antibody design agent`
- `nanobody design agent`
- `autonomous laboratory antibody design`
- `agent-guided de novo nanobody design`
- `BoltzGen antibody`, `Germinal nanobody`, `RFantibody`, `Virtual Lab antibody design`, `mBER antibody`, `Chai-2 antibody`

