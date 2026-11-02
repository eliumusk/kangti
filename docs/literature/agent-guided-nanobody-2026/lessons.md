# 这篇论文对我们的具体启发（第一性原理讨论）

> 2026-10-27 注：本文有三处结论在 `validity-audit-20261027.md` 里被降级——
> ①"Framework B 45/46 是全文最强信号"应为"最强假设"（过滤本身 framework
> 偏置）；②"加 hotspot agent"对我们当前面板不是 0/48 的解药（靶点已有
> hotspot）；③"先验记忆是决定性变量"目前只有混杂证据。读本文时请以审计
> 文档为准。

> 对象：`docs/literature/agent-guided-nanobody-2026/`（AWS × MSKCC，ICML 2026 GenBio
> workshop spotlight）。以下不是照搬，而是把它的成功拆成可迁移的因果链，再对照我们的
> 5+1 舰队、工具面和 reward 现状。

## 0. 先纠正一个理解：他们没有“设计前真标签”

论文的漏斗是：

```text
288K 设计 → in-silico Pareto → 100K YSD → 116 SPR → 46/116 (39.7%)
```

“真标签”是 **YSD/SPR 的读出**，不是设计前的输入。设计阶段用的是：

- 通用先验（RFantibody / IgGM / mBER 在 PDB 上训练）；
- 5 个预测抗原构象；
- 一个 sequence-only 亲和力预测器（MochiBind，在未见抗体-抗原对上验证）；
- Pareto 多目标选择，不是“用真标签初筛”。

所以：**我们的 reward 可以学他们做“288K→100K 的优先级排序”，但不可能凭它复制
39.7% 的 SPR 命中率；那个数字是湿筛漏斗的产物。** 我们自己的 0/48 冷启动也是
同一逻辑：不是“生成器造不出”，是“V4 看不见”。

## 1. 他们真正做对的四件事

1. **表位约束**：hotspot agent 用 7 个确定性工具 + IEDB/PFAM，提出 8 个表位；
   SAbDab holdout n=76 上 top-5 ~80%。每个推荐都有可核对证据（SASA、二级结构、
   疏水、结构域、数据库），不是 LLM 空想。
2. **解空间宽度**：3 个生成器 × 8 表位 × 3 框架 × 5 抗原构象 × CDR3 长度 × 多种子。
   三个生成器的序列集**非重叠**——方法差异确实带来了序列空间差异。
3. **Pareto 选择**：5 个目标（CDR 距离、MochiBind、ipTM、ipLDDT、pLDDT）做
   非支配排序，不用加权和；取前 9 个 rank + rank 10 采样到 100K。这样保留
   trade-off 和多样性，而不是被一个分数拖到单一盆地。
4. **高通量湿筛**：100K YSD（90.6% 表达）→ 116 SPR；这是整个漏斗的引擎。

## 2. 对我们 5+1 结构：方法多样性 ≠ 解多样性

我们的 5+1 是 **framework / cdr3 / pose / generator / convert + fin**，按“干预方式”
分；但五个角色大多在**同一个 seed、同一个表位**上工作。方法不同，解空间可能重叠。

我们的舰队数据：

| 靶点 | pass | fresh | CDR3 eff | 观察 |
|---|---:|---:|---:|---|
| cfl1 | 32 | 32 | 5.05 | 多 CDR3 家族，最好 |
| cep164 | 47 | 39 | 2.50 | 大量近邻，锚定偏松 |
| dcx | 28 | 28 | 不可评估* | 同一 128 aa 家族 |
| gsn | 10 | **1** | 1.23 | 单姿态窄盆地 |

\* dcx 是跨 scaffold，seed 相对 CDR3 窗口不可用；full-seq eff 1.08 说明一个家族。

结构优化方向：

1. **把“表位/抗原构象”作为第一维**：对无 seed 的冷启动靶点（我们 48/50），
   framework/convert 两个角色天然无效；应换成“2 表位/构象 + 2 生成器 + 1 局部
   优化 + 1 selector”。
2. **加 selector 角色**：不是再生成，而是读 5 舰产出，做 Pareto/多样性选择，
   决定下一轮预算给谁。我们的 `fin` 是“转化 near-miss”，不是“组合选择”。
3. **生成器轴独立成多舰**：我们的一个 `generator` agent 选 1–2 个生成器，
   实际数据里 cfl1 65/0、cep164 25/1、dcx 31/0、gsn 20/0；他们的做法是
   3 个生成器并行、每个跨 8 个表位。**宽度不是“一个 agent 试一下”。**

## 3. 工具面：我们缺的不是更多打分器

| 缺口 | 他们的做法 | 我们的现状 |
|---|---|---|
| 表位/热点推荐 | 7 个确定性工具 + IEDB/PFAM + holdout n=76 | hotspot 来自 seed/target spec；冷启动无表位假设 |
| 抗原构象集合 | 5 个预测结构 | 多为一 seed/一结构 |
| framework 库 | 3 个 VHH framework；**Framework B 占 45/46 高信号** | 多为一 seed/scaffold 家族 |
| Pareto/多样性选择 | 5 目标、非支配排序 | 15 条 AND 或单分数 |
| 序列亲和力预测 | MochiBind（ESM-2，sequence-only） | 无；只有 AF3/Rosetta/Chai |
| developability/liability | LAP 风格 17 项检查 | 只有 surface_hydrophobicity |
| 湿筛 | 100K YSD + 116 SPR | **没有** |

**Framework B 占 45/46** 是全文最强的单点信号：框架选择可能比序列优化更决定
“能不能翻译成真 binder”。这直接对应我们舰队里“cdr3/convert 在 seed 框架上出 pass、
generator/pose 经常 0”的偏置——我们缺的是**框架/构象宽度**，不是再调 reward。

## 4. 关于“真标签”和我们的 reward

- 他们的真标签是 YSD/SPR，设计前没有；所以“用真标签初筛”这个理解不成立。
- 他们的 in-silico 分数（pLDDT/ipTM/MochiBind）只是**优先级排序**；论文自己说
  folding metrics 与 binding 弱相关。
- 我们的 Phase 1（10 靶 / 37 正例）：AF3 0.557、physical 0.579、epitope 0.557，
  全 ambiguous；这与他们的“弱相关”一致。
- **但有一个重要修正**：他们明确说“median designs vs top percentile 可能给出不同
  结论”；RFantibody 的中位分数低，但 top designs 仍然 balanced。**全局 AUC 弱，
  不等于 top-k/Pareto 一定无效。** 我们的 Phase 1 主要看 AUC；top-k 富集还没有
  按 target 聚合地评估。结论应写成“全局排序弱、不能做 universal gate”，而不是
  “任何 top-k 选择都没用”。

## 5. 第一性原理：他们的成功是漏斗，不是分数

```text
成功 = 表位约束 × 生成器多样性 × 框架/构象多样性 × Pareto 选择 × 高通量湿筛
```

不是：

```text
成功 = 一个更好的 universal binding score
```

我们的系统在“表位/构象/框架多样性”和“湿筛”两端都缺；在“打分器”上已经过度投入
（V4 15 条、V5 family score、pilot 都指向弱信号）。所以优先级：

1. **改舰队的坐标轴**（表位 × 构象 × 生成器 + selector）——纯计算、便宜、
   直接对应冷启动 0/48 的上游问题。
2. **加一个窄而可验证的表位推荐 agent**（像他们的 hotspot agent：7 工具 +
   数据库 + n=76 holdout），给 agent 一个可审计的子任务基准。
3. **湿筛合作/外包**（YSD 或至少单浓度结合）——唯一能真正验证“100K 里有没有
   binder”的办法；没有它，reward 永远只是分诊。

## 6. 不要照搬的部分

- 他们的 4 阶段是**湿实验室重**的漏斗；我们没有 YSD/SPR，不可能照搬。
- 他们的 288K 设计 + 100K 筛选是 AWS 级算力/实验资源；我们的优势是
  **agent-native journal / memory / 多舰**，不是把漏斗做得更大。
- MochiBind 是自研、在审的模型；我们可以借鉴“sequence-only 正交信号”的思路，
  但不能假设它可复现或可迁移。

## 7. 一句话结论

**这篇文章证明的是“弱 in-silico 分数 + 宽解空间 + Pareto + 高通量湿筛”能出
nM binder，而不是“universal binding reward 存在”。** 对我们的启发不是再调
reward，而是：把 5+1 的坐标轴从“方法”改成“表位 × 构象 × 框架 + selector”，
补一个可验证的 hotspot agent，然后想办法接上湿筛。
