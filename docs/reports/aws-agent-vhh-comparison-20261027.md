# AWS Agent-Guided VHH 工作流与 Kangti 对比

日期：2026-10-27  
论文：[Agent-Guided De Novo Design of Nanobody Binders Against a Novel Cancer Target](https://www.biorxiv.org/content/10.64898/2026.04.13.717816v1)  
状态：bioRxiv v1 预印本；以下数字和方法均按论文当前版本记录。

## 结论

这篇工作做的确实是 **VHH / nanobody**，而且是与你们相当接近的“agent 串科学工具和生成器”的路线。它的贡献不只是调用一个生成模型，而是把以下漏斗固定下来：

```text
target sequence/structure + negative target
    -> hotspot recommendation agent
    -> 3 generators × 3 VHH frameworks × 5 antigen conformations
       × 8 hotspot groups × CDR3-length/seeds
    -> independent refolding + structural/sequence/developability metrics
    -> Pareto candidate selection
    -> YSD/FACS
    -> SPR kinetic confirmation
    -> future target-specific DBTL model
```

对 Kangti 最重要的判断是：**可以参考他们的流程，并由你们自己的 agent 来串起来；但优先借鉴的是“证据驱动的热点和设计矩阵、Pareto/多样性选择、实验反馈接口”，不是直接照搬他们的 reward。**

## 论文做了什么

### 1. 目标与 agent 热点推荐

目标是一个新的 DSRCT 肿瘤靶点。论文强调没有实验结构，也没有公开抗体信息，因此不能直接做已知 paratope 的模板转移。

热点推荐 agent 使用 Claude Sonnet 4，并调用七类确定性工具：

1. 正靶点与 negative target 的序列区域比较，排除可能导致非特异性的区域；
2. IEDB 表位数据库搜索；
3. PFAM 功能域注释；
4. 抗原表面 SASA；
5. 二级结构；
6. 表面疏水性；
7. 已有复合物可用时的 interface analyzer。

LLM 只负责把工具输出综合成有理由的热点候选，不直接凭参数记忆“猜表位”。论文对一个 76 个复合物的 holdout 报告了约 80% 的 top-5 epitope recovery；实验目标上最终给出 8 个热点区域。这个 agent 的策略是**宽覆盖优先**：新靶点早期漏掉一个可行表位的代价，被认为高于多测一些候选的代价。

### 2. VHH 设计矩阵

三种生成方法分别代表不同的搜索机制：

- RFantibody：扩散生成 CDR backbone，再用 ProteinMPNN/相关流程赋序列；
- IgGM：结构和序列联合扩散；
- mBER：通过结构预测模型反传优化 CDR sequence logits，并带 sequence prior。

设计空间同时变化：

- 8 个热点区域；
- 3 个 VHH framework；
- 5 个抗原结构输入（Boltz-2 两种设置、Chai-1、IntelliFold、AlphaFold2）；
- CDR3 长度 4–13（论文方法段对具体子实验还写了 6–13）；
- 多个随机种子。

总共生成 288,000 个 VHH 设计。这里的关键不是“生成得多”，而是把 generator、framework、target conformation、hotspot、CDR 长度作为**可审计的设计因子**，避免一个模型或一个 scaffold 的偏差主导结果。

### 3. 评分和候选选择

他们没有把五个目标压成一个加权总分，而是先计算：

- NanobodyBuilder2 的平均 pLDDT；
- Boltz-2 complex iPTM；
- Boltz-2 complex ipLDDT；
- CDR 到抗原的最小距离；
- MochiBind 序列模型的预测 affinity；
- CDR/framework liability 检查（糖基化、脱酰胺、断裂、氧化、异构化、异常 cysteine 等）。

随后由 candidate selection agent 做多目标 Pareto 排序。论文选择前 9 个 Pareto front，并从第 10 个 front 随机抽样，得到 100,000 个进入 YSD 的序列。这样做的直接目的，是避免手工设定“ipTM 比 affinity predictor 重要多少”。

### 4. 实验闭环

- YSD library 的 VHH expression rate：90.6%；
- 两轮 FACS 富集；
- 116 个候选进入 SPR；
- 46/116（39.7%）达到 `Rmax ≥ 30 RU` 且有可靠 kinetic fit；
- `K_D` 范围 0.66–305 nM，中位数 31.7 nM；
- 所有 116 个对 TfR1 negative control 都没有可检测结合。

论文还报告了很有用的分层结果：46 个高信号 binder 中有 45 个来自 framework B；IgGM 贡献 33 个，mBER 贡献 13 个；RFantibody 的 3 个设计虽然拟合出的 `K_D` 很低，但 `Rmax` 都只有 11.1–16.4 RU，因此作者明确把这些 affinity 估计视为低信号下的不确定结果。

这说明**framework 选择和实验信号质量非常重要**，而且“预测出的低 Kd”不能脱离表达量和 `Rmax` 解读。

## 与 Kangti 的逐项对照

| 层 | AWS 工作 | Kangti 当前状态 | 判断 |
|---|---|---|---|
| 目标输入 | 新靶点、无实验结构、无抗体先验 | 大量靶点来自已有 PDB 复合物；部分 target 使用真实 VHH seed，部分使用 Fab/Fv 接触 patch 或几何 hotspot | 你们更适合把“有 seed”和“无 seed”分成两种 protocol，不应共用同一条路线 |
| 热点/表位 | 7 个确定性分析工具 + LLM，输出 8 个热点组 | target JSON 已有热点和 CDR 窗口，prior card 有历史失败轴；没有统一的热点推荐 evidence bundle | 这是最值得补的 harness 层，且不应先进入 reward |
| 生成器 | RFantibody、IgGM、mBER | RFantibody、IgGM、Germinal、BoltzGen、BindCraft2，Mosaic 接入中 | 你们生成器已经更丰富；缺的是统一设计矩阵和产出统计 |
| Framework | 3 个 VHH framework，结果显示一个 framework 贡献 45/46 binder | 历史中常出现同一 framework + 多 CDR3；cfl1 full-sequence eff 1.45，而 CDR3 eff 5.05 | 需要把 framework 作为一级实验因子和配额，而不只是角色名 |
| Target conformations | 5 个抗原结构输入 | target spec 通常固定一个 seed/target；有 Chai-1、ESMFold2 第二意见，AF3 是主测量 | 可做“多构象输入臂”，但要把构象一致性作为诊断，不直接多数投票 |
| 独立复折叠 | Boltz-2 sequence-only cofolding 检查热点是否被序列保留 | 有 AF3、Chai-1、ESMFold2；BoltzGen 自带 refold/filter | 可以加入 hotspot adherence 记录；不要把共折叠信号直接变成 binding gate |
| Affinity proxy | 内部 MochiBind，论文称其在 OOD 数据上优于结构 proxy；模型未公开 | 暂无同类独立 sequence affinity predictor；V5.1 family score 在 pilot 上不稳定 | 不能用现有 AF3/Rosetta 指标伪装 MochiBind；reward 暂时不要升级 |
| Developability | liability report/filter 与 binding 目标并列，但未做完整实验 | 部分 BindCraft2 有疏水性/MHC 等 report-only 指标；V4 主要是结构/几何门 | 继续 report-only，和 binding evidence 分开 |
| Candidate selection | Pareto fronts + 随机抽样到固定实验库规模 | agent 目前读逐规则失败并自主选下一步；没有统一 Pareto/配额选择器 | 这是最适合用你们 agent 加强的地方 |
| 事实与恢复 | AWS HealthOmics/master manifest 批处理 | journal append-only、candidate/evaluation/tool run、memory/prior card | 你们的可追溯性更强；可以把设计矩阵和 Pareto 选择写入 journal |
| 最终证据 | YSD/FACS/SPR，包含 negative control | 目前是计算 reward；无湿实验 | 不能把 44 个 computational pass 和 46/116 SPR binder 比较 |
| DBTL | 第一轮 Design/Build/Test 完成；Learn 尚未完成 | 历史 campaign/prior card 已有，但没有真实 wet labels 回写 | 未来一旦有湿标签，结构应直接支持 target-specific model，而不是重写 universal reward |

## 最关键的相似点和差异

### 相似点：你们已经具备“计算部分”的大部分积木

你们现在的 agent-native lab 已经有：

- 多生成器：RFantibody、IgGM、Germinal、BoltzGen、BindCraft2；
- 正交预测器：Chai-1、ESMFold2；
- target spec 中的 hotspot、CDR 位点和 seed；
- V4 版本化 reward；
- prior card、journal、portfolio audit；
- 生成后先廉价分诊，再送正式 evaluation 的纪律。

所以“把他们流程用我们的 agent 串起来”是可行的，而且不需要从头重写实验室。

### 差异一：他们的 agent 不是一个完全自主的长程科学家

这篇文章里的两个 agent 主要承担两个局部决策：

- hotspot recommendation agent：把确定性工具结果变成候选热点；
- candidate selection agent：在已计算好的指标上做 Pareto 选择。

生成参数、批处理和实验漏斗大多是预先配置好的。它并不是让一个 LLM 在 2 小时内自由决定所有实验路线。你们当前的 agent 反而更开放、更像科学家，但也更容易出现“工具调用很多、没有正式 evaluation”或“生成器路线选错”的问题。

### 差异二：他们有真实实验标签，所以可以使用 affinity model

MochiBind 是内部模型，论文没有给出可复现的公开模型入口。它不能直接替代成 `ipTM + ipSAE + Rosetta` 的加权分数。论文自己的 Figure S7 也显示，多数结构 proxy 与 SPR 结果相关性弱，MochiBind 在 116 个 SPR 候选的 binder/non-binder 分组中表现最好，但这仍是单靶点、单 campaign 的证据。

### 差异三：他们的“成功率”不是纯计算成功率

`46/116` 的分子是经过 FACS 选出的候选，不是 288,000 个设计的随机命中率，也不是 100,000 个 YSD 序列全部做 SPR 后的比例。正确口径是：

> 在大规模 YSD/FACS 富集后进入 SPR 的 116 个候选中，46 个达到作者定义的高信号可靠 kinetics。

这个 funnel 对你们最有价值的不是数字本身，而是**计算→低成本筛选→少量高成本验证**的层级结构。

## 可以直接借鉴的实现方案

### A. 增加“热点证据包”，不要先增加 reward

建议为每个 target 生成只读 artifact，例如 `artifacts/target-profile.json`，至少记录：

- 正目标与 negative target 的序列差异区域；
- surface accessibility / SASA；
- 二级结构；
- 表面疏水性；
- PFAM 或功能域边界；
- 已知复合物的真实 contact residues（如果有）；
- hotspot 候选的 10-residue window、来源和证据理由；
- `validated`, `experimental_complex`, `geometric_hypothesis` 等 provenance 标签。

对已有复合物的靶点，优先使用真实 interface contact fingerprint；对无 seed 的靶点，再启用 evidence-based hotspot discovery。LLM 只负责解释和提出候选，不直接写入 target spec 或修改 reward。

### B. 把设计矩阵变成 agent 可检查的 campaign contract

每次 campaign 启动时固定并记录：

```text
generator × framework × target-conformation × hotspot-group × CDR3-length × seed
```

agent 可以选择其中的子集，但必须记录没有覆盖哪些轴，以及原因。这样才能回答：

- 失败是 generator 失败，还是 framework 失败？
- 是某个热点不行，还是整个 target pose 不行？
- 是否只是同一 framework 的 CDR3 变体重复通过？

这正好对应你们当前 `effective_independent` 与 `effective_independent_cdr3` 的审计需求。

### C. 增加 Pareto/多样性选择层，但保持它不是 reward gate

候选选择可以用五类维度：

1. binder fold quality；
2. interface/pose quality；
3. independent predictor 或 hotspot adherence；
4. sequence developability；
5. diversity / framework coverage。

选择目标是从每个 generator、framework、hotspot 组保留一批互补候选，然后才送 `evaluation run`。它服务的是**有限 GPU 与未来实验预算下的选样**，不是把计算 proxy 宣称为真实 binding probability。

### D. 把失败反馈结构化为路由事件

论文的流程几乎没有暴露长程 agent 的失败恢复；你们已有 journal，可以多记录：

```text
failure_class: input_mismatch | pose_unsupported | interface_chemistry |
                generator_zero_yield | framework_collapse | duplicate_family |
                tool_runtime
next_route: change_parent | change_hotspot | change_framework |
            change_generator | add_orthogonal_prediction | stop_axis
```

这样可以评估“失败是否导致了正确的路线切换”，而不是只统计 pass 数。

## 建议的最小复现实验

不要立即复刻 288,000 规模。先选一个有真实 VHH seed、一个只有 Fab/Fv hotspot 的靶点，保持 V4 不变，只增加新 harness 层：

1. 为每个靶点准备 3–4 个 hotspot group，并标明来源；
2. 固定 2–3 个 framework，至少让 framework 成为显式分层变量；
3. 让 RFantibody、IgGM、Germinal/BoltzGen 各跑相同的小预算；
4. 用 Chai/ESMFold2 做廉价第二意见和 hotspot adherence 诊断；
5. 用 Pareto + framework/hotspot 配额选 top-K；
6. 只对 top-K 做正式 V4 evaluation；
7. 用 `fresh pass/GPU-hour`、`effective_independent_cdr3/GPU-hour`、各轴 stage conversion、首次 evaluation 时间、输入错误率和重复 family 比例比较旧 prompt 与新 harness。

如果未来能接上 YSD 或哪怕小规模表达/结合实验，再把真实标签写进 journal，训练 target-specific affinity/developability model。那时 reward 才有理由从 universal V4 gate 走向 per-target calibrated evidence。

## 不能直接照搬的部分

- AWS 内部的 MochiBind 不公开，不能假设你们可以复现其 affinity 预测能力；
- 论文使用的 RFantibody 加速实现是内部优化版本，不能按论文吞吐量估算你们的 GPU 成本；
- 100,000 个 YSD 序列和 116 个 SPR 候选的实验分层，不能折算成“计算 pass rate”；
- 其 target 是无先验新靶点，而你们很多 target 有真实复合物和 seed，问题设定不同；
- 论文只证明 target binding 和预测热点附近的计算接触，作者也明确说没有做实验 epitope mapping；
- 论文的 full DBTL 中 Learn 阶段尚未完成，因此还没有证明 agent 能根据湿标签持续提高下一轮命中率。

## 最终判断

这篇工作不是在证明“更复杂的 reward 就能解决抗体设计”，而是在证明一种更完整的**设计矩阵 + 多目标选样 + 低 N 实验闭环**可以产出 VHH binder。对你们最有价值的迁移顺序是：

1. 先把 hotspot/target evidence 结构化；
2. 再把 generator/framework/conformation/CDR3 设计轴显式化；
3. 加入 Pareto 和多样性选样；
4. 把失败和路线切换写入 journal；
5. 最后才在有新标签时升级 reward。

