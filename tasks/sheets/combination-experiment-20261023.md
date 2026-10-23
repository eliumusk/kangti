# 组合实验：结构枚举 × 生成器 backbone（2026-10-23）

## 假设（本轮要检验的科学命题）

单独使用 `perturb` 对有效独立解的改善是温和的（实测 +12.6%）；**结构枚举与生成器
backbone 多样性组合**才能把有效独立解推过新台阶。本轮在 arc-nl 上检验：
perturb × (boltzgen | rfantibody | iggm) 组合能否把 `lab audit` 的
effective_independent(pass_cdr3) 从基线 2.42 推过 4.0。

## 范围与纪律

- 站点：`arc-nl-vhh-exploration`（对照基线见 `--history`）。
- 至少完成两条不同的组合路线，例如：
  1. `perturb` 幸存姿态上再跑生成器 CDR 重设计（iggm --region cdr-all 或 sample）；
  2. 生成器 backbone（rfantibody / boltzgen）直接出结构，再用 `perturb` 在新骨架上
     枚举姿态族。
- 必须遵守的两条经验教训（来自 20261023 流程实测）：
  - **perturb 的同序列姿态变体不增加有效独立解**：一个 pose 变体通过后，不要把其余
    同序列变体全部送评；评分预算优先给不同 CDR3/不同 backbone。
  - **framework 重设计会引入 N-糖基化模体**：注册前检查序列的 N[^P][ST] 模体
    （`lab number` 或自写脚本均可）；含新模体的候选照实标注，不要默默送评。
- seed 原点评估先做（门健康检查）。
- 生成是假设不是通过；所有候选统一注册、统一走 `evaluation run`。
- 不设配额；科学信息枯竭即停。任务书之外的工具组合自由。

## 必须完成

1. seed 原点 + 至少两条组合路线的完整闭环（生成 → 批量 design → 评估 → 归因）。
2. 每条路线记录：pass 数、unique pass sequences、结构姿态簇数。
3. conclusion 必须包含 `lab audit` 的 effective_independent 与 polish 数字，
   并回答假设：组合是否把独立解推过了 4.0？如果没有，卡在哪一层？
