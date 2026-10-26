# V5.1 补充设计：多 Agent 探索与 Pose 稳定性

> **2026-10-26 最终决策**：pose confidence 经双样本回放后**不进 reward、不做门、
> 不写生产代码**；本文件 §2–§9 是设计历史，§10 是修正。决策记录见
> [`docs/reward-rejected-indicators.md`](docs/reward-rejected-indicators.md)。

## 1. 多 Agent 下的探索目标

当前系统采用 5 个子 Agent 并行探索，且不同 Agent 从不同起点出发、搜索路线尽量不重叠，并共享彼此的成功与失败经验。

在这种架构下，`seed-neighbor collapse` 不必优先通过修改 Binding Reward 解决。

更合理的做法是：

- 保持 `Binding Reward` 只表示“该候选的结合证据有多强”。
- 多样性、创新性、seed 距离等内容放在多 Agent 的任务分配和搜索约束中处理。
- 不建议直接把 `seed_distance` 加入 Binding Reward，因为“离 seed 更远”并不代表“更可能结合”，会破坏 reward 的科学语义。
- 对不同 Agent 显式规定不同搜索空间、parent、scaffold 或生成策略即可。
- 如果任务包含 seed optimization 与 de novo discovery，报告时应分别标注，不混为同一类结果。

核心原则：

> Reward 负责评价候选质量，Agent 调度负责保证探索多样性。

---

## 2. Pose uncertainty 是 V5.1 需要补上的关键层

目前 AF3、Rosetta、hotspot overlap 等证据往往都基于同一个 AF3 预测 pose。

因此存在一个共同前提：

> 如果 AF3 给出的 pose 本身不可靠，后续多个指标可能一起建立在错误结构上。

Rosetta 的评分方法虽然和 AF3 不同，但它评价的是 AF3 提供的结构，因此两者并非完全独立。

V5.1 应新增：

`Pose Confidence`

它回答的不是“这个 pose 一定正确吗”，而是：

> 同一个 candidate 重复预测时，AF3 是否反复给出相似的 binding mode？

---

## 3. 推荐的最简实现：固定 3 个 AF3 seeds

为了避免过度复杂化，建议第一版直接采用：

```text
每个 candidate 固定运行 AF3 × 3 seeds
```

3 个 seed 尽量并行执行。

原因：

- 1 个 seed 无法判断预测稳定性。
- 2 个 seed 不一致时没有多数意见。
- 3 个 seed 已经可以区分“稳定主 pose”和“pose 明显不确定”。
- 方案简单、可复现、易审计。
- 如果未来 AF3 成为主要成本瓶颈，再改为自适应策略。

不需要枚举所有可能 pose，也不需要复杂 Bayesian pose model。

---

## 4. 三个 pose 如何处理

对三个 AF3 输出进行简单 pose clustering。

优先比较：

1. interface contact similarity
2. epitope / hotspot contact similarity
3. interface RMSD 作为辅助

不要只依赖一个固定 RMSD 阈值。

### 情况 A：3/3 一致

```text
seed1 → pose A
seed2 → pose A
seed3 → pose A
```

判定：

```text
pose_confidence = high
```

Binding Reward 使用三个一致结果的稳健统计量，推荐 median。

---

### 情况 B：2/3 一致

```text
seed1 → pose A
seed2 → pose A
seed3 → pose B
```

判定：

```text
pose_confidence = medium
```

Binding Reward 主要根据 dominant cluster，也就是两个 pose A 的结果计算。

不要选择单次最高分，否则容易把一次偶然的高分当成真实信号。

---

### 情况 C：三个都不同

```text
seed1 → pose A
seed2 → pose B
seed3 → pose C
```

判定：

```text
pose_confidence = low
```

此时不应简单认为 candidate 很差。

更准确的解释是：

> 当前结构预测无法稳定确定它的 binding mode。

这类 candidate 可以继续保留在搜索过程中，但不应直接作为 strong pass。

---

## 5. Rosetta 不需要跑 3 次

为了控制成本，推荐：

```text
AF3 × 3
   ↓
pose clustering
   ↓
选 dominant cluster
   ↓
选 representative pose
   ↓
Rosetta × 1
```

representative pose 可以选：

- dominant cluster 中 AF3 confidence 较高的 pose；
- 或距离 cluster center 最近的 pose。

这样主要增加的是 AF3 计算量，不需要把整个验证 pipeline 扩大 3 倍。

---

## 6. Reward 输出建议

不建议把 Pose Confidence 强行乘进 Binding Reward。

推荐分别输出：

```json
{
  "binding_reward": 0.81,
  "pose_confidence": "high"
}
```

或者：

```json
{
  "binding_reward": 0.79,
  "pose_confidence": "low"
}
```

最终 strong candidate 可要求：

```text
Binding Reward 达标
+
Pose Confidence >= medium
```

Pose Confidence low 的候选进入 `uncertain` 或继续验证。

这样可以保持两个概念的语义清晰：

- Binding Reward：当前计算证据认为结合有多可信
- Pose Confidence：这些证据所依赖的结构假设有多稳定

---

## 7. 推荐的 V5.1 流程

```text
5 个子 Agent 并行探索
        ↓
candidate
        ↓
Validity
        ↓
AF3 × 3 seeds
        ↓
Pose clustering
        ↓
Pose Confidence
        ↓
dominant pose / representative pose
        ↓
Binding Reward
  ├─ AF3 family
  ├─ alternative model evidence
  └─ Rosetta / physical evidence
        ↓
Epitope evidence
        ↓
Developability report
        ↓
pass / uncertain / fail
```

---

## 8. 建议先做一个小型回放实验

在正式把 3-seed 写死之前，可以从历史数据抽约 100 个 candidate，补跑 AF3 × 3。

统计：

- 3/3 pose 一致比例
- 2/3 一致比例
- 1/1/1 比例
- pose 稳定性与现有 reward 的关系
- pose 稳定性与公开湿标签的关系
- 多 seed 后 candidate 排名是否明显变化

如果绝大多数 candidate 都高度稳定，Pose Confidence 可以弱化。

如果大量 candidate 出现 pose 分歧，它就应成为 V5.1 的核心模块。

---

## 9. 当前推荐结论

第一版优先采用简单方案：

```text
所有 candidate：
AF3 × 3 seeds

3/3 → pose confidence high
2/3 → medium
全不同 → low

Binding Reward：
使用 dominant pose cluster 的稳健统计量

Rosetta：
只评 dominant cluster 的 representative pose
```

当前阶段没有必要引入更复杂的自适应 seed 数、隐藏 pose verifier 或概率式 pose model。

核心目标只是补上一个之前缺失的问题：

> 在评价一个 candidate 之前，先确认我们评价的 binding pose 是否足够稳定。

---

## 10. 回放结果与修正（2026-10-26）

在把 3-seed 写死之前，先用已有 artifact 做了双样本回放（决策记录见
`docs/reward-rejected-indicators.md`）：

- **10 个 V4 campaign（275 条双样本候选）**：33/33 个 pass 都是 pose-consistent
  （gsn 0.977/0.70 Å、isg15 0.952/1.55 Å、dcx 0.78–0.88/1.0–1.3 Å）；
  高 ipTM（≥0.75）但不稳定的只有 4/44，且全部已经是 fail。
- **33 个真实 VHH-抗原复合物**：只有 **3/33** pose-consistent，median contact
  Jaccard **0.019**，median iRMSD **20.6 Å**；包括 Kd 10–100 pM 的强 binder。

因此对 §3–§9 做三条修正：

1. **`pose_confidence` 不进 reward，不做 strong pass 的门。**
   若要求 `pose_confidence >= medium`，在真实 binder 上会拒绝 30/33——这是
   V4 "高精度、低召回"错误的重复。
2. **不跑 3 seeds，也不写生产代码。** 两个 diffusion 样本已经在磁盘上；
   如果人工想看，可以离线对比，但该指标不进入 pipeline、不进入审计的自动
   决策。不为它增加任何代码路径。
3. **3 seeds 不能修复召回。** 真实 binder 的失败来自 target-only MSA 下的界面
   承诺，不是采样方差；加 seed 测的是方差，不是信息。

结论：§2–§9 的动机和聚类方法保留为设计历史，但 **pose confidence 不进入 V5.1
的 reward、审计或 stop 逻辑**；它只在本文件与
`docs/reward-rejected-indicators.md` 里作为"考虑过并放弃"的记录存在。
