# Reward 放弃的指标（决策记录）

本文件只记录**考虑过、但决定不进 reward、也不进生产代码**的指标，以及原因。
目的有两个：防止以后重新引入；保持代码简单。

每条指标都过三道准入：

1. **机制性**：它测的是 binder-靶点相互作用/设计本身，还是预测器的自我报告？
2. **非冗余**：在已有 family 条件下，它是否还携带独立信息？
3. **决策有效性**：跨过它是否会改变"值不值得送湿实验"的判断，且在留出靶点上成立？

三条不满足的，只做诊断/报告，不进 reward，也不写进生产代码。

---

## 1. Pose stability / pose confidence（2026-10-26 放弃）

**测什么**：AF3 对同一个 candidate 的多次采样（seed/diffusion sample）是否给出
相似的 binding mode。指标是 contact Jaccard、epitope Jaccard、interface RMSD。

**证据**（`2026-10-26` 双样本回放）：

- 10 个 V4 campaign、275 条双样本候选：**33/33 个 pass 都 pose-consistent**
  （gsn 0.977/0.70 Å、isg15 0.952/1.55 Å、dcx 0.78–0.88/1.0–1.3 Å）；
- 33 个真实 VHH-抗原复合物（全部实验 binder）：**只有 3/33 pose-consistent**，
  median contact Jaccard **0.019**、median iRMSD **20.6 Å**；包括 Kd 10–100 pM
  的强 binder；
- 与 ipTM 的相关性 0.44–0.81（同一置信度的另一种写法）；
- 若把它当 strong pass 的门，会拒绝 **30/33** 真实 binder。

**结论**：它是"AF3 愿不愿意对这个 pose 做承诺"，不是"是否结合"；机制性、
非冗余、决策有效性三条都不满足。

**决定**：

- 不进 reward，不做 pass/fail 门，不乘进 binding score；
- 不为它全量跑 3 seeds；
- 只在人工诊断时使用；两个 diffusion 样本已经在磁盘上，零成本可看，
  但**不写生产代码**。

---

## 2. `interface_hydrophobicity` 硬门（V4 已降级，2026-10-25）

**测什么**：界面残基中疏水残基的百分比。

**证据**：

- 真实 binder isg15 的实验值 26.09，远低于 45；
- gsn 的刚性界面数学上限 28.57，规则不可满足；
- Adaptyv 16 条可测子集：iphob 单独卡死的 3 条里 2 条是真 binder；
- V4 历史重判 29 个翻转全部是 iphob 为唯一失败规则。

**结论**：paratope 组成没有这个下限；把疏水当硬门会系统性错杀极性/亲水界面。

**决定**：保留为 advisory（测了、报了、不挡门）；不进 pass/fail 判定。

---

## 3. 整体 `pLDDT` 当结合证据

**测什么**：AF3 对整个复合物（或 binder）的折叠置信度。

**结论**：它回答"结构是否折得好"，不回答"界面是否成立"；与结合信号无关，
且在 V4 的失败分布里是次级规则（425 次 / 45 靶点，远低于 Stage-I 的 800+）。

**决定**：只做结构有效性/报告字段；不单独作为 binding evidence，也不做门。

---

## 4. 多模型"投票计数"（AF3 / Boltz / Chai / ESMFold2）

**测什么**：多个共折叠模型是否都给出高置信界面。

**结论**：它们共享 PDB 训练数据和类似 inductive bias；"4 个模型都同意"更可能
是"4 个模型都看到了同一种结构合理性"，不是 4 份独立证据。把它们当独立票数会
产生伪证据累积。

**决定**：最多作为 **disagreement / uncertainty** 特征（例如 AF3 与 ESMFold2
分歧时降低 confidence），不按模型数量计票，不进 binding score。

---

## 5. `seed_distance` / novelty 进 binding reward

**测什么**：候选与 seed 的序列/结构距离。

**结论**：离 seed 远不等于更可能结合；把 novelty 放进 binding reward 会破坏
"分数=结合证据"的语义，而且会奖励"为了远而远"的序列。

**决定**：diversity/novelty 交给调度和 prompt（5+1 flock 的方向分配、audit 的
eff_ind），不进 reward；只在报告里作为"是否新 family"的统计。

---

## 6. `top-N` 作为决策规则

**测什么**：按分数取前 N 个候选。

**结论**：top-N 需要一个固定的下游预算。当前没有湿实验、agent 可以无限生成，
不存在固定的 N；用 top-N 会把问题从"在线验证"变成"离线排序"，并且 N 的选择
本身会成为一个隐藏超参数。

**决定**：决策用在线 `pass / unknown / fail`；如果未来有客户预算，再从分数
派生 top-N，不把它写进 reward 本体。

---

## 7. 每靶 2-decoy 的锚定阈值（V4.1）

**测什么**：用 2 个无关 VHH 骨架的零分布 + 1 个 seed 锚点，推导每靶阈值。

**结论**：2 个 decoy 估不出 σ；项目自己的 5 折实验显示靶点特异阈值在测试折的
特异度是 0.04/0.00；10 靶点实战中这些锚定阈值没有改变任何判定。

**决定**：取消 2-decoy 锚定卡；只有某靶点有 **≥10 独立正对照 + ≥10 独立负对照**
时才允许靶点特异校准，否则用全局阈值 + `uncalibrated` 标记。

---

## 8. 全量 3-seed 确认（成本项，与 1 合并）

**结论**：两个 diffusion 样本已经在磁盘上，零成本给出 pose 一致性；3 seeds
只测方差，不补信息，对真实 binder 的召回没有帮助。

**决定**：不做全量 3 seeds；如未来需要，只对 borderline/top 候选补测，
且只作为诊断，不改 verdict。

---

## 9. V5.1 综合 `binding_evidence` 当 binding gate（2026-10-27 放弃）

**测什么**：把 15 项指标按 AF3 / physical / epitope 三个 family 聚合成一个分数
（`src/biology/reward_v5.json`，AF3 0.50 / physical 0.35 / epitope 0.15），
看它能否比 ipSAE 单指标更好地判断湿标签结合。

**测试**：Adaptyv 39 条设计（20 正 / 19 负，8 靶点；1 条 tnf CIF 异常未纳入），
Stage-I + 几何特征；原始分析结果保存在 `runs/archive/studies/`，一次性分析脚本已删除。

**结果**：

| 分数 | AUC | sens@FPR5% |
|---|---:|---:|
| `ipsae` | 0.586 | 0.10 |
| AF3 family | 0.580 | 0.15 |
| `binding_evidence` | **0.618** | 0.20 |

- top-5 precision 0.80（prevalence 0.51，n=5，CI 很宽）；top-10 0.60。
- **band 几乎不分离**：strong 6 条里 4 正 2 负；weak 31 条里 15 正 16 负。
- **靶点特异**：pdl1 正例中位 0.610 vs 负例 0.387（方向对）；
  **pmvk 正例 0.340 vs 负例 0.506（方向反）**，top-6 里 2 个强负例都是 pmvk。

**结论**：它只比 ipSAE 好 0.03 AUC，且在一个靶点上反向；不是可用的 binding
classifier。问题不是样本量，是 target-specific 信号，所以**不扩到 110 条**、
**不在 39 条上拟合权重**（必然过拟合）。

**决定**：

- 不替换 V4 门；不参与 pass/fail；
- `lab verify` 保留为只读第二意见（binding_evidence + band + missing）；
- 不在当前阶段继续调权重/加特征。

---

## 10. V5.1 各项想法的测试矩阵（回答“都试过了么”）

**已测试并否决**：

| 想法 | 证据 | 结论 |
|---|---|---|
| pose stability / pose confidence 当门 | 33/33 V4 pass 稳定，但 3/33 真实 binder 稳定；当门会拒 30/33 | 不进 reward/不做门 |
| 3 seeds 全量确认 | 两 diffusion 样本已足够；3 seeds 只测方差 | 不做全量 |
| 多模型投票计数 | 共享 PDB 训练数据，伪独立 | 只做 disagreement |
| iphob 硬门 | isg15 26.09、gsn 28.57、Adaptyv 2:1 | advisory |
| seed_distance / novelty 进 binding reward | 不是结合属性 | 交给调度/audit |
| top-N 决策 | 无固定下游预算/无限生成 | 用 pass/unknown/fail |
| 2-decoy 锚定阈值 | σ 估不出；5 折测试折特异度 0.04/0.00 | 取消 |
| V5.1 family score 当门 | AUC 0.618 vs 0.586，pmvk 反向 | advisory only |
| 在 39 条 pilot 上拟合权重 | n=39，且 target-specific | 不做 |

**已实现但未当门**：

| 想法 | 状态 |
|---|---|
| family 聚合（AF3/physical/epitope） | `lab verify` 只读输出 |
| unknown/band | 输出 band，不改 verdict；未校准 |
| developability report-only | 在 metrics 里报告，不进分数 |
| epitope 独立成 family | 已实现；未做 hard constraint |

**未测试 / 延后（不等于否决）**：

| 想法 | 为什么没做 |
|---|---|
| 每靶阈值校准 | 当前每靶正/负标签远少于 ≥10/≥10 的门槛 |
| 扩到 110/195 条 | pilot 显示问题不是样本量，是 target-specific；扩了也大概率同结论 |
| 序列先验 / 亲和力模型 / 湿实验标签 | 需要新数据/新模型；当前资源不够 |
| patience-based stop policy | 舰队仍用 2h watchdog + prompt；未实现状态机 |
| learned stopping / 隐藏 reward | 当前阶段优先级低，且会伤害 agent 学习 |

> 本文件只记“已否决/已放弃”；第 10 节的 deferred 项是“还没测”，不要当成
> “已经证明不行”。下次重新引入前，先看对应证据是否已经补上。
