# Reward V5.1 与 Agent 停止策略设计建议

> 基于 `Reward V5 设计文档（v5.0-draft, 2026-10-26）` 与后续讨论整理。  
> 目标：形成一份可供其他 AI、算法工程师与生物方向成员继续审阅和迭代的设计决策稿。  
> 重点：从第一性原理出发，解释 V4 的问题、V5 的价值与陷阱，并给出一个不过度复杂、可以实际落地的 V5.1 Reward + Agent Stop Policy。

---

## 0. 一页结论

当前系统面对的本质问题是：

> Agent 可以持续生成 VHH 候选，但短期没有湿实验，因此必须依赖计算信号来决定“继续、换路线、停止”以及“哪些候选更值得保留”。

V4 的主要问题并非“规则不够多”，而是 **大量规则都围绕 AF3 置信度与结构几何展开，同时采用严格 AND 门控，因此它更像一个“结构可检测性 / 结构自然度过滤器”，并不能稳定代表真实 binding quality**。

V5 的核心方向是正确的：

1. 把有效性、结合证据、表位一致性、可开发性拆开；
2. 把多个计算信号从“15 个硬门”改成“证据综合”；
3. 加入 `unknown`，允许系统承认证据不足；
4. 引入更多工具，降低单一 AF3 信号的支配；
5. 加入 audit、diversity、stop policy 等机制。

但 V5 原稿存在过度设计与若干统计语义问题。尤其需要避免把“多个相似模型的共识”误解为“多个独立证据”，也不必在当前阶段投入过多精力阻止 agent 优化 reward。

我们最终达成的核心观点是：

> **允许 agent 优化 reward。只要 reward 足够接近真实目标，agent 越擅长优化 reward 越好。真正的问题是 reward 是否是一个正确、稳定、少冗余的真实目标代理。**

因此推荐的 V5.1 思路是：

- 保留一个主 `Binding Evidence Reward`，让 agent 明确优化它；
- 将高度相关的 AF3 指标先聚合成证据组，避免重复计票；
- Epitope 根据任务作为约束或辅助 reward；
- Developability 默认 report-only；
- 对 top candidates 再做更严格的重复测量 / 多 seed 稳定性确认；
- 保留 `pass / unknown / fail` 作为解释层，但不要过度声称它是“真实结合概率”；
- Agent 保留 120 min hard cap，同时加入 local patience + global patience 的主动停止逻辑；
- 把“meaningful progress”定义清楚，作为 continue / reset / stop 的核心依据。

这是当前阶段最值得实现的版本。

---

# 1. 系统到底在解决什么问题

## 1.1 抽象问题

将生物背景暂时拿掉，可以把系统抽象成：

1. Agent 生成一个候选；
2. 若干计算工具对候选进行评价；
3. Reward 告诉 agent 当前候选是否更值得保留；
4. Agent 根据反馈修改设计；
5. 循环，直到 agent 主动停止或达到时间上限。

这里的困难在于：

- 没有即时湿实验标签；
- reward 只能使用 AF3、Rosetta、Chai、Boltz 等 proxy；
- agent 会持续看到 reward，并据此迭代；
- 不同 target 的难度、适用域、结构特点差异很大。

因此 reward 的角色并不是最终证明一个候选“现实中一定能结合”，而是：

> **在缺少湿实验的情况下，给 agent 一个尽可能可信的计算方向信号。**

这是后面所有设计判断的出发点。

---

# 2. V4 到底出了什么问题

## 2.1 V4 的结构

V4 可以理解成一套“15 项体检”。

主要包括两类信号：

- AF3 / ipSAE 等结构预测与界面置信度信号；
- PyRosetta / 几何 / 接触 / hotspot 等结构合理性信号。

V4 采用严格 AND：

> 只要某个硬规则失败，candidate 就 fail。

而且 AF3 Stage-I 在最前面，只要 Stage-I 失败，后续 Rosetta 不运行。

因此在实践中：

> **AF3 实际拥有非常大的否决权。**

---

## 2.2 V4 的第一个根本问题：测量目标发生了偏移

我们真正想知道的是：

> 这个 VHH 在现实中是否具有好的 binding potential？

但 AF3 主要告诉我们的是：

> 我对这个复合物结构预测有多自信？

这两个变量可能相关，但不是同一个变量。

可以类比为：

- 真正目标：一个工程师入职后能不能把项目做成功；
- AF3 proxy：这个人的简历和面试表现看起来是否像优秀工程师。

后者可以帮助判断前者，但不能等价。

原始数据已经显示这个偏差很明显：

- 33 个真实 VHH-antigen binder，只有 2 个通过原 Stage-I；
- AF3 类指标与 Kd 的排序关系很弱；
- binder MSA 可以显著提高 AF3 自信度，但并没有同步提高 Kd 排序能力。

这说明：

> **AF3 置信度中含有大量“可预测性、自然度、进化上下文”信号，而不仅是 binding 信号。**

这也是为什么 V4 容易把搜索引向 seed 附近。

---

## 2.3 第二个问题：15 个 AND 会放大假阴性

V4 的逻辑近似于：

```text
rule_1 pass
AND rule_2 pass
AND rule_3 pass
...
AND rule_15 pass
=> final pass
```

这在工程安全系统里有时合理，但对 discovery reward 非常危险。

一个真实不错的 candidate，可能在：

- AF3 上很好；
- Rosetta 上很好；
- epitope 也正确；
- 但某一个 heuristic 指标略差。

V4 会直接 fail。

因此 V4 是典型的高 precision / 低 recall 过滤器。

对于一次性筛选，这可能还能接受。

对于 agent 搜索，它会造成两个后果：

1. 很多潜在正确方向被早期静默丢掉；
2. agent 被迫寻找“所有规则都看起来漂亮”的特殊区域，而不一定是 binding 最好的区域。

---

## 2.4 第三个问题：大量指标其实并不独立

例如：

- ipTM
- ipSAE
- interface PAE
- pDockQ2
- pLDDT

看起来是 5 个指标。

实际上很多都来自同一个 AF3 prediction。

因此它们更像：

> 同一个专家从五个角度描述自己的判断。

而不是：

> 五个完全独立专家进行投票。

如果简单把这些指标当成多个独立证据，很容易产生“伪证据累积”。

---

## 2.5 第四个问题：agent 会收敛到 reward 的高分区域

这一点本身不应该被描述成“agent 做错了”。

只要 agent 是优化器，它就应该这么做。

V4 中观察到：

- 大量 pass 靠近 seed；
- 很多 candidate 只是少量突变；
- 真正独立的新 paratope family 很少。

这意味着 reward landscape 在告诉 agent：

> “离已知天然 / seed-like 结构近，是最容易得高分的路线。”

agent 只是忠实地优化了这个 landscape。

因此真正需要问的是：

> **reward landscape 是否真的是我们想要的 landscape？**

---

# 3. 对“reward hacking”的最终态度

## 3.1 我们不应该把“agent 优化 reward”本身当成问题

经过讨论后，我们认为一个更准确的表述是：

> **Agent 优化 reward 完全可以，甚至应该。**

如果 reward 与最终目标完全一致，那么强优化能力只会带来更好的结果。

问题在于当前 reward 只是 proxy。

例如：

```text
真实目标 = Real-world binding utility

我们观测到的 proxy =
AF3 confidence
+ interface geometry
+ Rosetta energy
+ hotspot contact
+ ...
```

当 proxy 与真实目标之间存在偏差时，agent 越强，越有可能进入 proxy 的极端区域。

所以真正需要控制的是：

> **Reward misspecification，而不是 optimization 本身。**

---

## 3.2 一个更准确的风险模型

我们不需要假设 agent “故意作弊”。

更合理的模型是：

1. reward 与真实目标存在近似关系；
2. agent 不断寻找更高 reward；
3. 在普通区域 reward 与真实目标相关；
4. 在极端区域，这种相关可能失效；
5. agent 最终可能把这种小偏差放大。

这就是典型的 proxy optimization。

因此防护重点应当是：

- 减少错误 proxy；
- 减少重复 proxy；
- 识别噪声；
- 对 top candidate 做额外确认；
- 持续用湿标签 / 公开数据检查 reward 是否仍然具有真实 binding signal。

而不是一开始就设计大量“防 agent”的机制。

---

# 4. V5 为什么总体方向是对的

V5 做对了几个关键转变。

## 4.1 从 hard rules 变成 evidence aggregation

V4：

```text
15 个规则全部通过 => pass
```

V5：

```text
多个证据来源 => 一个综合 evidence score
```

这更适合 discovery 场景。

因为现实生物系统中的信号很少是单一阈值决定的。

---

## 4.2 引入 `unknown`

这一点非常重要。

在缺乏湿实验时，系统必须允许：

> “我无法判断。”

否则：

- out-of-domain target；
- 模型之间强烈冲突；
- measurement 非常不稳定；
- 缺少关键特征；

最终都会被粗暴归为 fail。

因此：

```text
pass
unknown
fail
```

比单纯二分类更符合当前科学现实。

---

## 4.3 使用不同工具降低单一 AF3 的支配

V5 引入：

- AF3 / ipSAE；
- Boltz；
- Chai；
- ESMFold；
- Rosetta；
- interface geometry；
- epitope / hotspot evidence；
- developability features。

这个直觉是合理的。

但需要强调：

> **多模型数量不等于独立证据数量。**

AF3、Boltz、Chai 可能共享大量结构数据与类似 inductive bias。

因此应该按“证据族”聚合，而不是按 feature 数量投票。

---

# 5. 当前 V5 中最值得警惕的几个陷阱

## 5.1 陷阱一：pseudo-replication，重复证据被多次计票

推荐把 feature 分成真正不同的 family。

例如：

### Family A：AF3 evidence

包括：

- ipTM
- ipSAE
- interface PAE
- pDockQ2
- interface pLDDT

这些先在 family 内聚合。

不要让它们五个分别拥有很高权重。

### Family B：alternative model evidence

例如：

- Boltz
- Chai

这组主要回答：

> 其他模型是否也支持类似判断？

### Family C：physical / interface evidence

例如：

- Rosetta interface energy
- shape complementarity
- packing
- hydrogen bond / salt bridge pattern

### Family D：epitope evidence

例如：

- hotspot overlap
- intended epitope contact
- pose consistency

这样 reward 才真正是几类不同来源的证据。

---

## 5.2 陷阱二：多工具一致也可能一起回答错问题

即使 AF3、Boltz、Chai、Rosetta 全部说“好”，它们也可能共同证明的是：

> 这是一个看起来很合理的蛋白复合物结构。

这仍然不等于：

> 它一定是一个现实中高质量 binder。

因此推荐保持语义克制：

### 更推荐的命名

- `binding_evidence`
- `computational_binding_score`
- `computational_triage`

### 暂时不推荐的强表述

- `true binding probability`
- `validated binder probability`

除非未来有足够大规模、前瞻性湿实验校准。

---

## 5.3 陷阱三：把不同目标全部压成一个分数

一个 candidate 可能：

- binding evidence 很高；
- 但结合位置不是目标 epitope。

另一个 candidate 可能：

- binding evidence 略低；
- 但 epitope 非常正确。

如果所有东西简单加权，一个维度可能补偿另一个维度。

这在某些任务上会产生错误。

因此推荐保留至少以下逻辑维度：

- Binding
- Epitope
- Developability
- Confidence / uncertainty

不要过早压成一个绝对总分。

---

## 5.4 陷阱四：measurement noise

Reward 即使定义正确，measurement 如果不稳定，agent 仍可能优化到“幸运噪声”。

例如同一个 candidate：

```text
AF3 seed 1: 0.82
AF3 seed 2: 0.45
AF3 seed 3: 0.79
AF3 seed 4: 0.41
```

那么它的高分可能很大程度来自随机性。

相比之下：

```text
candidate B:
0.72
0.74
0.71
0.73
```

B 反而更加可信。

因此：

> **Top candidate 的稳定性确认非常重要。**

但不需要所有候选都重复跑多次。

推荐分层：

- 普通 search candidate：单次测量；
- 进入 top set / pass set：3–5 seeds 重测；
- 若 seed variance 大：降低 confidence，必要时进入 unknown。

这是一个成本与科学可靠性之间比较合适的折中。

---

## 5.5 陷阱五：Decoy 的能力被高估

Decoy 很有用，但它主要能回答：

> 系统会不会把明显垃圾也判断成好东西？

例如：

- random sequence；
- unrelated VHH；
- scrambled CDR；
- wrong pose。

这些是 sanity check。

真正困难的是：

> 一个结构非常漂亮但实际上不结合的 candidate，能不能和真实 binder 区分？

因此 decoy 不应该独自承担：

> “真实 non-binder FPR = 1%”

这样的统计语义。

推荐用途：

- normalization；
- sanity check；
- canary；
- obvious-failure detection。

---

# 6. 推荐的 V5.1 Reward 架构

这里给出一个比原 V5 更简单、更符合当前项目阶段的结构。

---

## 6.1 L0：Validity

目标：

> 判断 candidate 是否存在明显技术性错误。

只有非常客观、低争议的问题才进入硬门。

建议包括：

- 非法氨基酸；
- 长度超出 spec；
- PDB sequence 与 candidate sequence 不一致；
- 极端结构碰撞；
- 数据 / artifact 损坏；
- ANARCI 等关键预处理失败。

注意：

### 不建议无条件放进 L0 的内容

- glycosylation motif；
- surface hydrophobicity；
- developability warning；
- cdr interface fraction；
- hotspot contact；
- AF3 confidence。

因为这些更多是风险 / evidence，而不是“candidate 本身非法”。

---

## 6.2 主优化目标：Binding Evidence Reward

这是 agent 应该主要优化的 reward。

定义：

> 当前计算证据对“该 candidate 形成可信 target-specific binding interface”的支持程度。

推荐结构：

```text
BindingReward =
    w_A * AF3_family
  + w_B * AltModel_family
  + w_C * Physical_family
```

其中：

### A. AF3 family

聚合：

- ipTM
- ipSAE
- interface PAE
- pDockQ2
- interface pLDDT

先内部归一化，再形成一个 family score。

例如：

```text
AF3_family = weighted_mean(normalized_AF3_features)
```

这里的权重先简单，避免在小样本上过拟合。

---

### B. Alternative-model family

可以包含：

- Boltz score
- Chai score
- 其他结构模型 agreement

作用：

> 检查 AF3 的判断是否得到其他结构模型支持。

建议初期权重不要过大，因为这些模型并非真正独立。

---

### C. Physical / interface family

可以包括：

- Rosetta interface dG / BSA
- shape complementarity
- packing
- H-bond / salt bridge density

这类信号与 AF3 的信息来源更不同，因此通常比“再加一个结构 predictor”更有价值。

---

## 6.3 Epitope Evidence 单独处理

Epitope 不是永远都应该并入 binding reward。

应该根据 task spec 决定。

### 情况 A：epitope 是硬需求

例如：

> 必须结合给定 hotspot。

则：

```text
BindingReward high
AND EpitopeEvidence >= threshold
```

candidate 才能进入 final high-confidence set。

### 情况 B：epitope 只是偏好

则：

```text
FinalSearchReward = BindingReward + λ * EpitopeEvidence
```

其中 λ 较小。

---

## 6.4 Developability 默认 report-only

建议继续保留：

- surface hydrophobicity
- aggregation propensity
- net charge
- glycosylation motif
- unusual sequence liabilities

但当前阶段默认：

```text
report_only = true
```

原因：

当前主要目标是 discovery / computational binder search。

还没有进入真正药物开发阶段。

如果 developability 过早成为强 reward，agent 可能牺牲 binding evidence 去换取“更像一个好药物”的序列。

未来如果客户或任务明确要求：

> 低聚集、特定表达体系、特定生产约束

再将部分 developability feature 升级为约束。

---

## 6.5 Uncertainty / Confidence 不作为主 reward，而作为解释层

推荐输出：

```json
{
  "binding_evidence": 0.78,
  "epitope_evidence": 0.64,
  "developability": "warning",
  "confidence": "medium"
}
```

Confidence 可以综合：

- multi-seed variance；
- AF3 vs Boltz / Chai disagreement；
- feature missing；
- target 是否超出 calibration distribution。

它主要回答：

> “这个分数值得信多少？”

---

# 7. `pass / unknown / fail` 应该如何定义

建议保留三态，但改变语义。

## 7.1 fail

表示：

> 当前计算证据明显不足，继续沿当前 candidate 本身优化价值较低。

注意：

这不是“实验中一定不结合”。

---

## 7.2 unknown

表示：

- 模型之间冲突；
- measurement 不稳定；
- top candidate 多 seed 翻转明显；
- 缺关键 feature；
- target 属于未覆盖的类型。

unknown 的意义应该是：

> “目前的工具不足以给出稳定结论。”

而不是简单“离阈值比较近”。

---

## 7.3 pass

表示：

> 当前多类计算证据一致支持该 candidate 值得保留。

仍然不要把 pass 翻译成：

> “实验里肯定结合。”

---

# 8. Reward 是否应该隐藏？

我们最终倾向：**不必把隐藏 reward 作为当前 V5.1 的核心要求。**

理由：

1. 这是 agent 的搜索系统；
2. reward 本来就应该指导 agent；
3. 如果 reward 设计正确，agent 优化 reward 正是目标；
4. reward 筛选之后也不会直接进入湿实验；
5. 过强的信息隐藏会降低 agent 的学习效率，还会增加工程复杂度。

因此当前推荐：

### Search 阶段

agent 可以看到：

- 当前 decision；
- family-level feedback；
- 主要缺陷；
- 是否有进展。

例如：

```text
binding: medium
main weakness: physical interface
 epitope: good
confidence: high
```

### Top candidate 阶段

增加更严格的 repeatability check。

这已经足够。

---

# 9. 当前可以砍掉或延后的 anti-gaming 设计

原 V5 中包含：

- threshold jitter；
- held-out feature groups；
- 文件级信息隔离；
- 隐藏完整 score；
- 多种复杂 canary；
- adversarial FPR audit。

这些并非完全错误。

但当前阶段没有必要全部上线。

推荐：

## V5.1 必须保留

- diversity audit；
- repeated top-candidate validation；
- target mismatch canary（低成本时）；
- basic decoy sanity check；
- 完整日志与可回放。

## 可以延后到 V5.2+

- threshold jitter；
- hidden feature rotation；
- 复杂 adversarial audit；
- 严格的信息安全隔离；
- online multiple-testing framework。

优先把 binding signal 做好。

---

# 10. Agent Stop Policy

这是 reward 之外第二个关键设计。

当前系统主要依赖：

> 约 120 分钟 watchdog 到点结束。

这个 hard cap 应继续保留。

但成熟系统不能长期主要依赖时间到期停止。

应增加：

- local patience；
- strategy reset；
- global patience。

---

# 11. Stop Policy 的第一性原理

Agent 是否应该继续，只取决于：

> 下一次尝试还有没有足够大的预期信息价值 / candidate 改善价值。

实际中无法精确计算 expected value，因此用简单 proxy：

> 最近一段时间是否发生 meaningful progress。

---

# 12. 什么叫 Meaningful Progress

这是 stop policy 中最关键的定义。

不要定义为：

> score 从 0.741 变成 0.744。

否则 agent 会无限磨分。

推荐：发生以下任意一项，才记为 meaningful progress。

## P1. Reward band 改善

例如：

```text
fail -> unknown
unknown -> pass
medium binding -> high binding
```

小数点级别的小提升不算。

---

## P2. 新独立 family / route

例如：

- 新 scaffold；
- 新 CDR3 family；
- 新 pose；
- 新 parent；
- 新 generator 找到独立候选。

这可以防止：

> 35 个 candidate 都是同一个 seed 附近的 2–5 个 mutation。

---

## P3. 解决了明确 weakness

例如：

上一次：

```text
binding = medium
physical_interface = weak
```

下一次：

```text
binding = high
physical_interface = good
```

这种属于有意义改善。

---

## P4. 降低 uncertainty

例如：

```text
unknown
=> 补了 Chai / multi-seed
=> high-confidence pass
```

这种也算 progress。

---

# 13. 推荐的停止状态机

推荐极简三层：

```text
Hard Budget
    |
    v
Local Search
    |
    | 连续 K_local 次无 meaningful progress
    v
Strategy Reset
    |
    | reset 后连续 K_global 次无 meaningful progress
    v
STOP
```

---

## 13.1 Hard budget

推荐默认：

```text
max_wall_time = 120 min
```

作用：

- 防止异常 loop；
- 保证任务吞吐；
- 便于 campaign 对比。

---

## 13.2 Minimum exploration

不要刚开始几次 fail 就停止。

推荐：

```text
min_valid_evaluations = 15~20
```

在此之前，除非发生严重错误，否则不允许 global stop。

---

## 13.3 Local patience

同一条路线连续：

```text
K_local = 8
```

次没有 meaningful progress：

> 触发 strategy reset。

这里与原 V5 “同 parent / pose K=8”思路一致。

---

## 13.4 Strategy reset

reset 不是简单再生成一次。

应该要求 agent 至少改变一个高层变量：

- parent；
- scaffold；
- pose；
- generator；
- design objective；
- generation strategy。

并在 journal 中写明：

```json
{
  "event": "strategy_reset",
  "reason": "no_progress",
  "old_route": "...",
  "new_route": "..."
}
```

---

## 13.5 Global patience

reset 后继续探索。

如果再连续：

```text
K_global = 8
```

次无 meaningful progress：

> campaign 主动停止。

推荐 stop reason：

```text
stop:no_meaningful_progress_after_reset
```

---

# 14. 第一次出现 pass 后是否立刻停止？

不建议。

原因：

如果：

```text
first pass => stop
```

agent 会学到：

> 找到第一个能过 reward 的候选即可。

这样容易产生：

- 单一 local optimum；
- seed-neighbor collapse；
- 没有 candidate diversity。

推荐：

```text
first_pass -> extra budget 5~8 evaluations
```

目标：

- 寻找第二个独立 candidate；
- 找更高 confidence candidate；
- 判断当前 pass 是否只是单点幸运。

推荐默认：

```text
post_first_pass_budget = 8
```

如果出现第二个独立高质量 candidate，可以提前结束。

---

# 15. Stop Policy 推荐默认参数

第一版建议直接使用：

```yaml
max_wall_time_minutes: 120
min_valid_evaluations: 20
local_patience: 8
global_patience_after_reset: 8
max_same_parent_pose_attempts: 8
post_first_pass_budget: 8
max_strategy_resets_without_progress: 1
```

这些不是理论最优值。

它们的价值在于：

- 简单；
- 可解释；
- 容易审计；
- 可以用历史 journal 回放调参。

---

# 16. Agent 每轮应该得到什么反馈

不需要把完整 feature vector 全塞进 prompt。

建议提供 family-level feedback。

例如：

```json
{
  "decision": "unknown",
  "binding_band": "medium",
  "epitope": "good",
  "confidence": "medium",
  "strengths": [
    "AF3_family_good",
    "epitope_on_target"
  ],
  "weaknesses": [
    "physical_interface_weak",
    "model_disagreement"
  ],
  "progress": false
}
```

这样既能指导搜索，也不会让 prompt 被几十个数字淹没。

详细数值继续写 audit artifact。

---

# 17. 推荐的 Verification 输出

建议 V5.1 不只返回一个 `score`。

可以使用：

```json
{
  "validity": "pass",

  "binding": {
    "score": 0.78,
    "band": "high"
  },

  "epitope": {
    "score": 0.64,
    "required": true,
    "status": "pass"
  },

  "developability": {
    "status": "warning",
    "reasons": ["surface_hydrophobicity"]
  },

  "confidence": {
    "level": "medium",
    "reason": "predictor_disagreement"
  },

  "decision": "unknown"
}
```

Decision 由任务 spec 决定。

例如：

```text
binding high
AND epitope required and pass
AND confidence not low
=> pass
```

---

# 18. 如何处理多 seed

为了控制成本，不建议每个 candidate 多 seed。

推荐：

## Search 阶段

```text
1 seed / candidate
```

## Candidate 进入 high band

```text
3 seeds total
```

## 如果结果方差大

再补到：

```text
5 seeds total
```

定义稳定性指标，例如：

```text
seed_stability = std(binding_family_score)
```

或更简单：

```text
3 个 seed 中至少 2 个维持 high band
```

才能升级为 high confidence。

这比盲目把 AF3 采样量全部提高更节省成本。

---

# 19. V5.1 如何校准

当前公开标签较少，因此不要追求复杂模型。

推荐继续：

- regularized logistic baseline；
- target-level holdout；
- CDR3 cluster leakage control；
- feature family ablation；
- single-feature baseline。

重点不在于模型有多复杂。

重点是回答：

> V5.1 是否真的比 ipSAE alone / AF3 family alone 更有 binding signal？

---

# 20. 必须增加的 Ablation

至少做以下比较：

```text
A. ipSAE only
B. AF3 family only
C. AF3 + Rosetta
D. AF3 + alternative model
E. AF3 + Rosetta + alternative model
F. full V5.1
```

报告：

- target-level AUC；
- sensitivity at fixed FPR；
- top-k precision；
- rank stability；
- confidence interval。

如果 full V5.1 和简单 baseline 差不多：

> 不要因为模型更复杂就默认 full model 更好。

---

# 21. 特征相关性检查

实现前必须先输出：

- feature correlation matrix；
- family correlation matrix；
- per-target correlation；
- feature missingness。

目的：

确认 V5 是否只是：

> ipSAE + 一堆重复包装。

如果 G1 内部极度相关，就进一步降维。

---

# 22. 推荐的 V5.1 开发顺序

我们不建议一上来完成整个原 V5。

推荐以下顺序。

## Phase 0：Replay

不改 agent。

对历史 metrics 离线计算：

- AF3 family；
- physical family；
- epitope family；
- V5.1 binding score。

检查：

- V4 pass 翻转；
- known binder 表现；
- known negative 表现；
- seed-neighbor bias。

---

## Phase 1：补 Adaptyv 全量特征

优先级很高。

因为 reward 是否正确，最终还是要回到真实标签。

需要补齐：

- Rosetta；
- interface features；
- alternative predictor；
- family score。

---

## Phase 2：Shadow Mode

V4 继续驱动 agent。

V5.1 同时打分，但不控制行为。

观察：

- V5.1 是否更早识别真正有潜力的候选；
- 是否减少 seed-neighbor concentration；
- unknown 是否合理；
- feature 是否稳定。

---

## Phase 3：Active V5.1

V5.1 驱动 agent。

同时启用：

- local patience；
- strategy reset；
- global patience；
- top-candidate multi-seed validation。

V4 保留只读对照。

---

# 23. 实现优先级

如果工程资源有限，按下面顺序做。

## P0 必须做

1. feature family 聚合；
2. binding / epitope / developability 拆开；
3. top candidate multi-seed；
4. meaningful progress；
5. local + global patience；
6. 历史 replay；
7. Adaptyv 全量特征。

## P1 推荐做

1. Chai / Boltz disagreement；
2. diversity / family audit；
3. basic decoy canary；
4. feature correlation / ablation；
5. structured verification JSON。

## P2 后续再做

1. threshold jitter；
2. hidden features；
3. strict audit verifier；
4. sequential multiple-testing；
5. complex hierarchical Bayesian model；
6. learned stopping policy。

---

# 24. 一个建议的 V5.1 配置草案

```yaml
reward_version: v5.1

validity:
  hard_gates:
    - sequence_canonical
    - sequence_length_valid
    - structure_sequence_consistency
    - severe_clash
    - numbering_success

binding:
  families:
    af3:
      weight: 0.45
      features:
        - ipsae
        - external_iptm
        - interface_pae
        - pdockq2
        - plddt_interface

    alternative_models:
      weight: 0.20
      features:
        - chai_iptm
        - boltz_iptm

    physical_interface:
      weight: 0.35
      features:
        - rosetta_dg_per_bsa
        - interface_shape_comp
        - packing
        - hbond_density

  output:
    - score
    - band

epitope:
  mode: task_dependent
  features:
    - hotspot_overlap
    - pose_rmsd_to_intended
    - interface_location_consistency

developability:
  mode: report_only
  features:
    - surface_hydrophobicity
    - aggregation
    - net_charge
    - glycosylation_motif

confidence:
  use_predictor_disagreement: true
  top_candidate_multiseed: true
  initial_seeds: 1
  confirm_seeds: 3
  max_confirm_seeds: 5

stopping:
  max_wall_time_minutes: 120
  min_valid_evaluations: 20
  local_patience: 8
  global_patience_after_reset: 8
  max_same_parent_pose_attempts: 8
  post_first_pass_budget: 8
  max_strategy_resets_without_progress: 1
```

其中权重仅为**初始工程默认值**，必须由 replay / Adaptyv 验证后再冻结。

---

# 25. Agent Loop 伪代码

```python
start_campaign()

best_state = None
local_no_progress = 0
global_no_progress = 0
strategy_reset_done = False
first_pass_seen = False
post_pass_remaining = None

while wall_time < 120_minutes:

    candidate = agent.propose()

    validity = check_validity(candidate)
    if validity.fail:
        journal(candidate, validity)
        continue

    measurement = evaluate(candidate)
    verification = verify_v5_1(measurement)

    progress = assess_meaningful_progress(
        verification=verification,
        history=journal
    )

    if progress:
        local_no_progress = 0
        global_no_progress = 0
    else:
        local_no_progress += 1
        if strategy_reset_done:
            global_no_progress += 1

    if verification.decision == "pass" and not first_pass_seen:
        first_pass_seen = True
        post_pass_remaining = 8

    if first_pass_seen:
        post_pass_remaining -= 1

    # local stagnation
    if local_no_progress >= 8 and not strategy_reset_done:
        agent.force_strategy_reset()
        strategy_reset_done = True
        local_no_progress = 0
        continue

    # global stagnation
    if strategy_reset_done and global_no_progress >= 8:
        stop("no_meaningful_progress_after_reset")
        break

    # after first pass, small extra exploration
    if first_pass_seen and post_pass_remaining <= 0:
        if has_independent_high_quality_candidate():
            stop("sufficient_high_quality_diversity")
            break

stop("wall_time")
```

真实实现时应允许：

- meaningful progress 后重新允许新的 strategy reset budget；
- 不同 target 使用不同上限；
- 工具错误不计入 patience；
- duplicate / cached evaluation 不计入 patience。

---

# 26. Meaningful Progress 的建议实现

可以直接定义成一个布尔函数。

```python
def meaningful_progress(new, history):
    return any([
        band_improved(new, history),
        independent_family_found(new, history),
        major_weakness_resolved(new, history),
        uncertainty_reduced(new, history),
    ])
```

其中：

### `band_improved`

只认：

```text
low -> medium
medium -> high
fail -> unknown
unknown -> pass
```

不认 0.001 的小数提升。

### `independent_family_found`

可以基于：

- CDR3 cluster；
- sequence identity；
- scaffold identity；
- pose cluster。

### `major_weakness_resolved`

例如：

```text
physical_interface: weak -> good
```

### `uncertainty_reduced`

例如：

```text
confidence low -> medium/high
```

---

# 27. 如何判断 Agent 是否真的更好

不要看：

> pass 数是否增加。

至少看下面几组指标。

## Reward quality

- known binder recall；
- known negative specificity；
- target-level AUC；
- top-k precision。

## Search quality

- unique candidate families；
- unique CDR3 families；
- effective independence；
- seed distance；
- cross-scaffold success。

## Agent efficiency

- evaluations per campaign；
- time to first high candidate；
- redundant attempts；
- number of strategy resets；
- stop reason distribution。

## Stability

- multi-seed variance；
- predictor disagreement；
- replay consistency。

---

# 28. Stop 策略如何验收

可以先用历史 journal 离线模拟。

对每个过去 campaign：

1. 逐条按真实时间顺序 replay；
2. 根据新的 meaningful progress 定义更新 patience；
3. 查看新 stop policy 会在什么时候停止；
4. 比较它是否错过了后面真正有价值的 candidate。

核心指标：

```text
saved_time
vs
lost_best_candidate_rate
```

我们希望：

> 大量节省无效后半程搜索，同时几乎不损失最终最优 / 高质量 candidate。

如果 replay 显示：

```text
节省 35% 时间
但 20% campaign 错过最终最佳候选
```

说明 patience 太激进。

如果：

```text
只节省 3% 时间
```

说明 stop policy 太保守。

---

# 29. 为什么暂时不建议 learned stopping

可以未来考虑训练一个：

```text
P(next N steps will find meaningful progress)
```

然后自动决定 stop。

但当前不推荐。

原因：

- campaign 数据有限；
- stop 本身会改变数据分布；
- reward 还在迭代；
- 可解释性差；
- 很容易把历史 agent 的行为偏差学进去。

当前 patience-based rule 更合适。

---

# 30. 对原 V5 十个问题的简版回答

## Q1. V5 把 validity / binding / developability 分开是否正确？

是。

建议继续拆 epitope 和 uncertainty。

---

## Q2. 单一分数是否比 15-AND 好？

总体是。

但建议只对 `Binding Evidence` 做主分数，不要把所有目标都强行压成一个分数。

---

## Q3. per-target decoy 是否比 2-decoy anchor 更合理？

更合理。

但 decoy 更适合作为 normalization / sanity control，而不是强行解释为真实 non-binder FPR。

---

## Q4. 37 positives 上 logistic 是否可以？

可以作为 baseline。

重点是 strong regularization、target holdout、family-level feature reduction。

暂时没必要先上复杂 Bayesian hierarchy。

---

## Q5. unknown 会不会被 agent 利用？

有可能，但当前不是最高优先级问题。

更重要的是 unknown 是否有真实语义。

建议基于 disagreement / instability / missing evidence，而不是只看 threshold 距离。

---

## Q6. 只有 L0 无条件早拒是否合理？

整体合理。

搜索成本真的成为瓶颈后，再训练一个高 recall cheap triage。

---

## Q7. anti-gaming 是否过度？

原稿略过度。

V5.1 推荐砍掉一部分复杂防御。

优先确保 reward correctness。

---

## Q8. Tier 1 AUC 0.65 是否够？

如果只是内部搜索信号，可以接受为弱 baseline。

但不能因此声称“validated binder predictor”。

---

## Q9. Replay 还是补 Adaptyv？

两者都需要。

工程顺序：

1. replay 可以立即做；
2. 真正判断 reward 是否有价值，必须尽快补 Adaptyv 全量特征。

---

## Q10. V5 是否应该放弃？

不应该。

但建议从“复杂 anti-gaming verifier”收敛为：

> **正确的 computational binding reward + task-aware epitope + report-only developability + uncertainty + simple stop policy。**

---

# 31. 最终设计哲学

整个讨论最后可以压缩成五句话。

### 1.

Reward 不需要害怕被 agent 优化。

真正需要害怕的是：

> reward 并不是我们真正想要的目标映射。

### 2.

V4 最大的问题是 AF3 类 proxy 权力过大，并且 15-AND 过于严格。

### 3.

V5 最正确的方向是从“规则”转向“证据”，同时允许 unknown。

### 4.

V5.1 当前阶段不需要做成一个完美、无法被 gaming 的终极 verifier。

更现实的目标是：

> 做一个具有真实 binding signal、稳定、可审计、成本合理的 search reward。

### 5.

Agent 的自主性可以保留，但应该增加简单 stopping logic：

```text
120 min hard cap
+ local patience
+ strategy reset
+ global patience
+ first-pass extra exploration
```

最终整个系统关注的应当是：

> **Reward correctness × measurement stability × search diversity × stopping efficiency**

而不是单独追求某一个更复杂的评分公式。

---

# 32. 建议下一步让其他 AI 重点审的具体问题

如果把本稿继续交给其他 AI，建议让它们集中回答下面这些问题，而不是重新泛泛设计一套 reward。

1. `Binding Evidence` 的三个 family 是否合理？还缺哪一类真正独立的信号？
2. AF3 family 内哪些 feature 信息高度重复，可以删掉？
3. Rosetta / interface physics 中哪些 feature 对 VHH binding 最值得保留？
4. Epitope 应该在什么条件下作为 hard constraint，什么条件下作为 soft reward？
5. Multi-seed top-candidate confirmation 用 3 seeds 是否足够？应该用什么稳定性定义？
6. Meaningful progress 的四类定义是否会漏掉重要搜索进展？
7. `8 + reset + 8` patience 是否适合已有历史 campaign？
8. 如何用现有 journal replay 自动寻找合适 patience 参数？
9. V5.1 full model 能否在 target-level holdout 上稳定超过 `ipSAE only` / `AF3 family only`？
10. 哪些原 V5 anti-gaming 机制应当保留到 V5.1，哪些可以明确延后？

---

# 33. 最小可执行版本

如果团队只想花最少工程量验证方向，建议直接做下面这个 MVP：

### Reward

```text
Validity hard gates
+
AF3 family score
+
Rosetta/interface family score
+
optional Chai/Boltz family
+
separate epitope score
+
report-only developability
```

### Decision

```text
high evidence -> pass
conflicting / unstable -> unknown
low evidence -> fail
```

### Top candidate

```text
3-seed confirmation
```

### Agent stop

```text
max 120 min
min 20 evals
8 no-progress -> reset
reset 后 8 no-progress -> stop
first pass 后再允许最多 8 次
```

### Validation

```text
historical replay
+
Adaptyv full feature evaluation
+
AF3-only baseline comparison
+
family ablation
```

如果这个 MVP 都无法在真实标签上超过 AF3-only baseline，那么应该停止继续堆 reward 复杂度，重新寻找新的 signal source。

---

# 34. 最后一句

V5.1 最重要的变化，不应该是“规则数量更多”或“防 agent 更严”。

真正的变化应该是：

> **从一个由大量 proxy 门槛拼起来的过滤器，变成一个明确承认自身局限、但尽可能忠实反映 binding evidence 的搜索信号；同时让 agent 在搜索不再产生实质进展时主动停止。**

这应该是下一轮实现和审计的中心。

