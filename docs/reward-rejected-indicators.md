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
