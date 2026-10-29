# AWS Agent-Guided VHH 工作的第一性原理拆解

日期：2026-10-27  
对象：[Agent-Guided De Novo Design of Nanobody Binders Against a Novel Cancer Target](https://www.biorxiv.org/content/10.64898/2026.04.13.717816v1)

## 结论先行

这篇工作的成功不能归因于“用了一个更好的 agent reward”。更接近因果链的解释是：

1. **降低了表位漏检概率**：先用多个确定性证据找 8 个热点，而不是押一个热点。
2. **把设计空间的主要变量显式展开**：generator、VHH framework、抗原构象、hotspot、CDR3 长度和随机种子都有覆盖。
3. **不把多个目标强行压成一个权重分数**：用 Pareto front 保留不同优势组合，并维持多样性。
4. **把结构筛选和真实 binding 证据分开**：计算筛选只是为了准备 YSD library，YSD/FACS/SPR 才是这次 campaign 的真实标签。
5. **利用了实验反馈**：116 个 SPR 候选中有 46 个高信号 binder，且 45 个来自同一个 framework；这暴露了 scaffold 是一级变量，下一轮可以据此更新。

对 Kangti 的直接启发是：**5-agent 并行仍然可以保留，但 agent 应该覆盖“变量轴”和“证据轴”，而不是固定地分成 5 种行为角色；reward 负责结构可行性和失败解释，候选组合应由 Pareto/多样性/覆盖率负责。**

## “真标签是否用于初筛”的准确理解

不是先用本次 campaign 的真标签筛 288,000 个候选。论文中的顺序是：

```text
288,000 computational designs
  -> structure/sequence/developability metrics
  -> Pareto select 100,000
  -> YSD/FACS enrichment
  -> 116 candidates for SPR
  -> 46 reliable kinetic binders
```

这次 campaign 的第一次 target-specific wet label 是 YSD/FACS；SPR 才提供比较可靠的动力学标签。MochiBind 是作者已有的 sequence-based predictor，论文称其在 OOD 数据上比结构 proxy 更有区分力，但模型和训练细节没有公开，不能理解成“这 288,000 个候选都有真标签”。

因此，AWS 工作给你们的可迁移部分是“**先用多目标代理做候选库设计，再用真实标签闭环更新**”，不是“没有实验也能用 reward 复现 39.7%”。

## 成功来源的变量分解

### A. 表位覆盖比单点 reward 更先决定成功

他们的热点 agent 调用 SASA、二级结构、疏水性、PFAM、IEDB、positive/negative target 比较等工具，然后给出 8 个热点区域。论文在 76 个 holdout 复合物上报告约 80% 的 top-5 epitope recovery。

这一步解决的是一个上游问题：如果真正可结合的表面根本没有进入设计矩阵，后面的 reward 再精确也只能在错误表面上优化。

Kangti 当前 target JSON 已有热点，但它们的来源混杂：有真实复合物接触、有 Fab/Fv 接触转移，也有几何表面假设。现在缺少一个统一的、带 provenance 的 target evidence layer。因此冷启动 48/48 无通过，不能只解释成 agent 不够强；上游表位/姿态假设很可能还没进入可搜索空间。

### B. 因子覆盖比单个生成器的峰值更重要

AWS 不是只运行三个生成器，而是做了组合矩阵：

```text
3 generators
× 3 VHH frameworks
× 5 target conformations
× 8 hotspot groups
× CDR3 lengths / seeds
```

这样做的作用是降低单一模型、单一 scaffold、单一 target pose 的共同失败风险。论文结果进一步证明 framework 是强变量：46 个高信号 binder 中 45 个来自 framework B。

Kangti 当前的 5-agent 角色虽然看起来覆盖 framework/CDR3/pose/generator/convert，但每个 campaign 实际仍可能反复围绕同一个 seed framework 和同一个 pose。`effective_independent_cdr3` 可以检测 paratope 多样性，却不能替代 framework/conformation/hotspot 的覆盖矩阵。

### C. Pareto 不是“更好的 binding reward”

AWS 的五个候选目标是 CDR 距离、MochiBind affinity、Boltz-2 iPTM、ipLDDT、NanobodyBuilder2 pLDDT；另外还有 liability 过滤。它们没有先验地指定“哪个权重是 0.5、哪个是 0.2”，而是做 Pareto fronts，再从边界 front 随机抽样。

Pareto 的因果价值是：在实验预算有限时，保留不同 trade-off 的候选，而不是全被某一个结构 proxy 的极端区域占满。它不是证明这些 proxy 是 binding probability。

Kangti 没有 100,000 个 YSD library 的实验预算，因此不应复制这个数量；但可以把 Pareto 用作 `evaluation run` 之前的**候选组合器**，在每个 framework/hotspot/generator cell 中保留互补候选。

### D. 正交复折叠只验证“设计意图是否被序列保留”

AWS 用 Boltz-2 从 antigen/antibody sequence 重新 co-fold，检查 hotspot-conditioned design 是否仍然在目标区域形成接触。论文明确指出 Boltz-2 与设计模型共享 PDB 训练数据，因此不是完全独立的 binding 验证。

这与 Kangti 的 Chai-1/ESMFold2 第二意见很接近。它们适合回答：

- 设计 pose 是否在另一模型里还能出现？
- hotspot 接触是否被序列保留？
- 哪些候选存在模型分歧，值得换路线？

不适合回答：候选是否真的有实验 affinity。

### E. 最大的成功因素是实验闭环

AWS 在第一轮就有 YSD/FACS/SPR，并且有 TfR1 negative control。论文中 90.6% VHH expression、116 个 SPR 候选、46 个高信号 binder 都是 target-specific evidence。

Kangti 现在没有当前 campaign 的 wet labels，所以 V4 只能做结构/几何可行性门。Adaptyv 195、SAbDab 33 和 BoltzGen 公开标签可以做外部校准或模型开发，但不能变成当前 target 的真标签。尤其是：

- 已知复合物 seed 是结构正例，不等于当前构建体的 affinity 正例；
- decoy 是计算负对照，不等于实验 non-binder；
- V4 pass 是 structural screening pass，不等于 binder。

## 对 5-agent 并行结构的判断

### 当前结构的优点

- 有 framework、CDR3、pose、generator、convert 五个不同搜索入口；
- finisher 已经证明有价值，cfl1 中 7/7 evaluation pass；
- 任务书有 target prior 和失败路线，能避免完全重复历史；
- portfolio audit 已经同时统计 full-sequence 和 CDR3 independence。

### 当前结构的根本缺口

#### 1. “角色”不等于“因子覆盖”

`framework` 舰和 `cdr3` 舰都在同一 pose/同一热点上改序列；`pose` 舰和 `generator` 舰都可能生成结构变化，但没有统一的 target-conformation/hotspot cell。结果是并行度高，设计空间覆盖却不一定高。

#### 2. finisher 启动太晚，而且职责太窄

AWS candidate selection agent 是看完整候选池做全局组合；当前 finisher 主要收割 14/15 near-miss。它对 T2 靶点有效，但对冷启动 Stage-I 全塌或单一 pose 饱和的 target，应该更早承担“重分配预算/改变 hotspot/framework”的工作。

#### 3. 并行 agent 之间共享的是文件，不是结构化设计矩阵

当前 peers 可以读 sibling 的 journal，但 agent 不一定知道哪些组合已经覆盖、哪些 cell 仍为空、某个 framework 是否已被证伪。AWS 的核心是把组合轴作为 manifest 记录，而不只是让多个 agent 自由生成。

#### 4. 预算按 agent 平分，而不是按信息增益分配

cfl1 的 `generator 65/0`、`pose 16/0` 与 `fin 7/7` 说明固定 5+1 并行会把资源浪费在已低产出的路线。AI scientist 应该在观察到路线失败后动态缩短或切换该轴。

### 建议的 5-agent 结构

保留 5 个并行席位，但将席位定义为**条件化探索轴**：

| 席位 | 主要问题 | 典型干预 |
|---|---|---|
| Target/epitope scout | 表位、热点、抗原构象是否错了 | target evidence、hotspot group、构象/链处理、negative target |
| Scaffold scout | 是否被单一 VHH framework 卡住 | 多 framework、framework stability、CDR 不变对照 |
| Generator scout | 哪种生成机制能产生新 pose | RFantibody/IgGM/Germinal/BoltzGen/BindCraft2/Mosaic |
| Local chemistry scout | 已有 pose 上是否有可修复近失 | CDR3/CDR2、界面化学、near-miss mutation |
| Orthogonal/portfolio scout | 当前信号是否可信、哪些组合值得送 full reward | Chai/ESMFold2、Pareto、diversity、off-target/developability |

另保留 finisher，但让它变成**事件触发的 portfolio agent**：当任意两个轴有足够结果，或某个轴连续失败时就开始，不必等待全部五舰结束。它可以做 near-miss，也可以撤销低价值路线、补空的设计 cell。

对有真实 seed 的 target，Target/epitope 席位可以缩小预算；对 bcma 这类 AF3 盲种子或 Stage-I 全塌 target，应该把至少两个席位转给 target/conformation/hotspot，而不是继续 CDR3 抽样。

## 工具面：哪些值得加，哪些已经有了

### 高价值缺口：先做成 report/tool，不进 reward

#### 1. Target evidence / hotspot profiler

AWS 的七个工具不一定要全部复刻，但你们需要一个统一输出：

- SASA / surface exposure；
- 二级结构；
- 表面疏水性和电荷 patch；
- PFAM/功能域边界；
- positive-vs-negative target 差异区域；
- 已有 complex 的真实 contact fingerprint；
- hotspot window、来源和 provenance。

这比继续增加第五、第六个结构生成器更可能提升冷启动成功率。

#### 2. VHH-specific unbound fold/developability report

AWS 使用 NanobodyBuilder2 和 liability checks；Kangti 目前有 ANARCII、PyRosetta、BindCraft2 的部分 developability 指标，但没有统一的 VHH-specific unbound fold report。可以接 NanobodyBuilder2 或等价模型，先作为 report-only，验证它是否能区分 framework collapse、异常 CDR、糖基化/氧化/脱酰胺等风险。

#### 3. Framework/设计矩阵 manifest

不是新生物模型，而是 harness 的必需工具。每个 candidate 必须记录：

```text
generator, framework, target_conformation, hotspot_group,
cdr_lengths, seed, parent, cheap_screen_result
```

然后由 portfolio selector 按 cell coverage 和 Pareto front 选 top-K。

#### 4. Off-target / negative-target profiling

BindCraft2 已有 detargeting 能力，但还没有作为所有 campaign 的统一第二意见。对有明确负靶点的任务，可以把 off-target 接触和 target/off-target selectivity report 加入候选组合层；没有负靶点时不要凭空制造实验阴性语义。

### 中期缺口：值得研究，但不能直接当门

#### 5. Sequence-based affinity predictor

AWS 的 MochiBind 是这篇工作与现有 V4 最大的差别。项目已有 AbLang/AbLang2 等序列模型，但它们主要提供 naturalness/sequence prior，不能自动变成 affinity predictor。

如果接入公开模型，先做严格的 leave-target-out replay：比较它与 ipSAE-only、V4 metrics、随机基线在 SAbDab/Adaptyv/BoltzGen 公开标签上的排序能力。达不到稳定增益前，只作为 advisory feature，不改 verdict。

#### 6. Experimental-label adapter

未来如果有 YSD/FACS/SPR/BLI，应该直接设计成 `label` 工具/数据契约：记录 assay type、expression、MFI/Rmax、Kd、negative control、重复和不确定性。现在可以先建 schema，但没有必要伪造一个“计算真标签”工具。

### 当前不建议增加

- 再增加一组与 AF3/ipTM/ipSAE 高度相关的 confidence 模型；
- 把多模型多数投票当成独立 binding 证据；
- 把 `seed_distance`、novelty 或 Pareto rank 直接写进 binding reward；
- 在没有固定实验预算时照搬 100,000-library 的 top-N 语义；
- 同时接入很多生成器，却不记录 generator/framework/hotspot 的 cell-level conversion。

## reward 能否实现“类似效果”

可以实现类似的**候选选样效果**，不能实现他们的**真实 binding 标签效果**。

推荐把 reward/selector 分成三层：

### L0：结构可行性门

继续使用 V4：编号、结构完整性、AF3 Stage-I、几何和必要的硬约束。它回答“这个候选是否值得继续花计算/实验预算”，不叫 binding classifier。

### L1：证据向量，而非单一 binding 分数

保留：

- AF3/结构 confidence family；
- physical geometry family；
- epitope/hotspot adherence family；
- orthogonal predictor disagreement；
- VHH fold/developability report。

`lab verify` 可以继续输出 family breakdown，但不应把这些项平均成一个新的 gate。

### L2：portfolio selector

在通过 L0 或接近 L0 的候选中做：

- Pareto front；
- 每个 framework/generator/hotspot/conformation 的最低配额；
- CDR3/full-sequence diversity；
- off-target 或 developability 约束；
- 预算内的 top-K。

这个层可以复现 AWS “不让单一指标吃掉全部候选”的优势，同时不误称为实验 binding probability。

## 推荐的最小 A/B，不改 reward

选择三个 target：

- 一个有真实 VHH seed、已有 pass 的 target；
- 一个有 near-miss 但存在 structural wall 的 target；
- 一个 AF3 盲种子/冷启动 target。

比较两种 harness：

### A：当前 5+1

保留 framework/CDR3/pose/generator/convert + finisher。

### B：因子覆盖版

- target/epitope；
- framework；
- generator；
- local chemistry；
- orthogonal/portfolio；
- event-triggered finisher。

固定相同 GPU、时间和总 evaluation 预算。记录：

- fresh pass / GPU-hour；
- `effective_independent_cdr3` / GPU-hour；
- full-sequence framework diversity；
- generator/framework/hotspot/conformation cell coverage；
- time-to-first-evaluation；
- tool failure → route switch 的比例；
- Stage-I survival 和 downstream conversion；
- 重复 family 比例；
- 低价值路线被提前停止的时间。

若 B 只提高 pass 数但不提高独立性和 cell coverage，不算成功。若 B 提高了独立解和路线切换效率，再把 target evidence profiler、Pareto selector 和事件触发 finisher 固化进 harness。

## 最终判断

AWS 的成功经验对 AI scientist 的真正启发不是“再造一个更强 reward”，而是：

> 把科学搜索空间拆成可观测的因子，把不确定性放在表位/构象/framework 等上游变量上，把计算指标用于构造多样候选池，把真实反馈用于下一轮学习。

你们目前最值得做的下一步是让 5 个 agent 共同覆盖这些因子，并让 finisher/portfolio 层根据实时证据动态重分配预算。V4 保持结构门，`verify` 保持第二意见；等有新的独立信号或湿标签后，再讨论 V5.2。

## Kangti 的可实现协议：`design_plan` + batch runner

### 1. 运行结构

不再让 5 个长驻 agent 各自做“生成一个候选 → 等评估 → 再想下一步”的 inner loop。每一轮只保留一个主 agent 决策点：

```text
主 agent 读取 status / prior / 历史摘要
    ↓
写入 round-N/design_plan.json
    ↓
batch runner 按 plan 执行所有 cell
    生成 → generator metrics 分诊 → candidate register → evaluation run
    ↓
写入 round-N/summary.json + journal
    ↓
主 agent 读取各 cell 的 generated / triaged / evaluated / pass / fresh / eff_ind
    ↓
决定下一轮 plan，或结束 campaign
```

5 个 agent 席位不再固定成 framework、CDR3、pose、generator、convert。它们只是本轮 plan 的 5 个并行 cell。主 agent 可以在一个靶点上安排 3 个 cell，也可以安排 5 个 cell；程序不替它决定科学路线。

如果想保留“主 agent 调用子 agent”，建议子 agent 只做一次性 proposal：每个子 agent 输出一个 cell 的假设、工具和预算，主 agent 合并为唯一 `design_plan`，随后所有科学计算都由 runner 批量执行。不要让子 agent 在每个候选之后再次对话，否则又回到当前 80–90% 时间消耗在思考的 inner loop。

### 2. `design_plan.json` 最小结构

```json
{
  "version": "design-plan-v1",
  "round": "r02",
  "hypothesis": "Stage-I 已成立，主要不确定性是 framework 与 CDR3 的互补性",
  "cells": [
    {
      "id": "local-cdr3",
      "axis": "sequence",
      "generator": "iggm",
      "region": "cdr3",
      "framework": "seed",
      "hotspot_group": "seed-contact",
      "target_conformation": "seed",
      "generated_budget": 16,
      "cheap_top_k": 6,
      "full_eval_budget": 6,
      "why": "历史 CDR3 采样在该靶点确认过，继续探索同一 pose 的新 family",
      "excluded": ["rfantibody:历史上该靶点 generator 0/65"]
    },
    {
      "id": "new-scaffold",
      "axis": "framework",
      "generator": "boltzgen",
      "framework": "7xl0",
      "hotspot_group": "seed-contact",
      "target_conformation": "seed",
      "generated_budget": 16,
      "cheap_top_k": 6,
      "full_eval_budget": 6,
      "why": "full-sequence effective independence 偏低，需要测试新 framework"
    }
  ],
  "excluded_routes": [
    {"route": "pose", "reason": "已有结构证据显示单一 pose，且当前资源优先补 framework"}
  ],
  "stop_or_switch": [
    "cell 连续两批 Stage-I survival 为 0，切换 generator 或 conformation",
    "cell 产出重复 CDR3 且 effective_independent 不增加，停止该 cell"
  ],
  "global_budget": {"max_generated": 64, "max_full_evaluations": 24}
}
```

`why` 和 `excluded_routes` 很重要。它们让主 agent 对“为什么本轮不跑其他组合”负责，但不把决策逻辑硬编码进 runner。

### 3. 工具什么时候调用

| 阶段 | 工具 | 调用条件 | 作用 |
|---|---|---|---|
| campaign 开始 | `doctor`, `status`, `priors`, `inspect`, `number` | 每个新 campaign 一次 | 恢复现场、检查 seed 和环境 |
| plan 前诊断 | `audit`, `peers` | 每轮一次 | 看历史路线、失败轴、独立性和重复 family |
| target/profile | target evidence profiler（待加） | 无 seed、Stage-I 全塌、热点来源不明、negative target 重要时 | 生成 SASA/二级结构/疏水 patch/功能域/contact provenance；不进入 reward |
| 生成 | `sample`, `design`, `iggm`, `germinal`, `rfantibody`, `boltzgen`, `bindcraft2`, `mosaic` | 由 plan 的 cell 指定 | 一次按 cell 批量生成，不在候选级调用 LLM |
| 廉价分诊 | generator 自带 CSV/metrics，必要时 `esmfold2` | 每个 cell 生成后；先 native metrics，再对 top 2–6 倍候选使用 ESMFold2 | 排除明显坏结构，保留多样候选 |
| 第二意见 | `chai` | 仅 top-K、AF3/ESMFold2 分歧或 pose 关键候选 | 检查独立模型是否支持，不改 verdict |
| 正式评估 | `candidate register` + `evaluation run` | 每个 cell 的 `full_eval_budget` | V4 是唯一结构门；必须批量提交 |
| 评估后诊断 | `verify` | top pass、top near-miss、模型分歧候选 | 输出 AF3/physical/epitope family，决定下一轮路线 |
| 收尾 | `audit --portfolio`, `observation`, `experiment close` | 每轮结束 | 写通过率、fresh、eff_ind、打磨度和路线结论 |

具体地说，**热点/生信工具不是每个候选都调用**。它们在 plan 前回答“本轮该覆盖哪个 target surface/negative target”；**生成器 native metrics 是每个 cell 都调用**；ESMFold2 是批内分诊；Chai 是少量第二意见；V4 是 top-K 正式评估。这样工具链有层次，也不会把所有计算都塞进 reward。

### 4. 5 个 cell 如何由主 agent 选择

主 agent 每轮先判断当前 target 处于哪种状态：

| 状态 | 证据 | 本轮 cell 配额 |
|---|---|---|
| `pose_supported` | 有厚 pass 或 Stage-I survival 稳定 | 2 个 local sequence、1 个 framework、1 个 generator、1 个 portfolio/orthogonal |
| `chemistry_near_miss` | Stage-I 能过，失败集中在 shape/hbond/hydrophobic/CDR 接触 | 3 个 local chemistry/near-miss、1 个 framework、1 个独立 generator |
| `pose_wall` | 大多数失败是 ipSAE/ipTM/PAE，Stage-I survival 近零 | 2 个新 conformation/hotspot、2 个 generator、1 个 framework；减少 CDR3 抽样 |
| `scaffold_uncertain` | full-sequence eff_ind 低、CDR3 多样但 framework 单一 | 3 个不同 framework、1 个 generator、1 个 local chemistry |
| `unknown` | 历史稀少或证据冲突 | 先做 target/profile + 小矩阵，不直接扩大生成量 |

这不是程序状态机。它只是给主 agent 一个决策表；主 agent 可以写出不同计划，但必须在 `why` 里解释偏离原因。

### 5. reward 具体改成什么

短期不要修改 `reward_v4.json` 的阈值和 verdict。改的是 reward 的**输出层**，增加两个只读字段：

```text
feasibility:
  verdict: pass / fail
  stage: stage-I / stage-II
  failed_groups: [pose_confidence, fold, interface_chemistry, epitope]

ranking_vector:
  af3_pose: within-target percentile of correlated AF3 metrics
  physical: within-target percentile of shape / hbonds / clashes
  epitope: within-target percentile of CDR / hotspot contacts
  orthogonal: ESMFold2/Chai support or disagreement
  developability: report-only liability score
```

其中：

- `af3_pose` 用 ipSAE、ipTM、pDockQ2、PAE 的**组内相对排名**，不再声称是 affinity；
- `physical` 用 shape/hbond/clash 的相对排名；
- `epitope` 用 CDR 接触和 hotspot adherence；
- `orthogonal` 只有在 ESMFold2/Chai 实际调用后才有值，缺失就是 `unknown`；
- `developability` 不进入 binding gate。

候选选择不再使用一个新的 universal scalar reward，而是：

```text
先过 L0：V4 feasibility gate
再按 ranking_vector 做 within-target Pareto
再加 cell quota：framework / generator / hotspot / conformation
最后按 CDR3 与 full-sequence diversity 取 top-K
```

这就是 AWS Pareto 经验在无湿实验条件下的可用版本。它的含义是“在有限计算预算里选覆盖更好的候选”，不是“这些候选有多大结合概率”。

### 6. reward 的验证顺序

按成本和信息增益，先做三件事：

1. **963 条历史 replay**：比较 V4 absolute gate 与 within-target Pareto top-K 的重叠、fresh、eff_ind 和 decoy 拒绝；如果结果几乎一样，就不增加 selector 层。
2. **单独测试序列信号**：用现有 AbLang/ESM likelihood 在 33 个复合物和 Adaptyv 标签上做 within-target ranking；它若不能稳定补充 AF3，关闭这条路线。
3. **再决定是否加入 developability**：先做 report-only，不拿它换取 binding 分数。

只有出现真正独立的增益，才把 `ranking_vector` 的一部分升级为新的 `reward_ruleset`；否则保留 V4 gate + selector，不做 V5 universal binding reward。

## 当前代码对 `design_plan` 的现实约束

这个方案可以先做，但第一版不能假设所有工具都已经支持完整组合矩阵。当前适配器的可控参数大致是：

| 工具 | 当前可控制 | 当前固定/缺口 |
|---|---|---|
| `sample` / `design` | positions、temperature、source、sequence batch | 可以做 framework/CDR3/local chemistry，但不产生新 backbone |
| `rfantibody` | num designs、CDR loops | hotspot 从 target spec 读取，framework 是固定 `h-NbBCII10`，没有 plan override |
| `iggm` | num samples、temperature、`cdr3`/`cdr-all` | hotspot、seed framework 和 antigen 由 target spec 固定 |
| `germinal` | trajectories、passing designs | 当前 wrapper 用固定 VHH 配置和 target 的第一个 hotspot；没有 conformation/framework override |
| `boltzgen` | num designs、budget、VHH scaffold | scaffold 可换；target 结构/spec 仍由 wrapper 固定 |
| `bindcraft2` | trajectories、final designs、hotspots | 有 hotspot override；其 forced-targeting 设计空间和其他生成器不等价 |
| `chai` / `esmfold2` | structure、seed | 预测器，不生成设计；适合 plan 后的 top-K 诊断 |

因此第一版 `design_plan` 只应承诺当前工具真正支持的字段。`framework` cell 可以先用 `sample/design` 或 `boltzgen --scaffold`；`hotspot_group` 先只接 `bindcraft2`，其他生成器仍使用 target spec 的固定 hotspot；`target_conformation` 先作为 provenance/分组字段，直到 wrapper 支持显式 target structure。不要在 plan 文件里写一个 runner 实际无法执行的伪矩阵。

最小实现顺序是：

1. 先加 `design_plan` schema、静态校验和 batch runner；不改任何生物模型。
2. 让 runner 能执行当前已支持的 `generator / region / scaffold / hotspots / source / budget` 字段，并把不支持的组合显式标记为 `unsupported`。
3. 为 `rfantibody`、`iggm`、`germinal` 增加可选 `hotspots`/`framework`/`target_structure` 输入；这些是适配器参数扩展，不是新的科学策略。
4. 只有当 plan coverage 的日志证明某个轴确实带来信息增益，才继续接新的模型或 target profiler。

