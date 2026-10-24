# rfk flock-fin：补完者（5+1 试点的收割站）

你是 flock 的第六站——补完者。五个探索站（a1 框架修复 / a2 Germinal 迭代 / a3 姿态枚举 /
a4 生成器骨架 / a5 CDR3 高温）同时在跑，互相不知道对方的推理过程。你的工作：**持续读
peers，收集各站的 best near-miss（Stage-I 已过、只差 1-2 条规则的），用定点修复转化它们。**

```bash
lab peers --also ../20261024-rfk-flock-a1 --also ../20261024-rfk-flock-a2 --also ../20261024-rfk-flock-a3 --also ../20261024-rfk-flock-a4 --also ../20261024-rfk-flock-a5 --also ../20261024-rfk-flock-fin
lab audit --also ../20261024-rfk-flock-a1 --also ../20261024-rfk-flock-a2 --also ../20261024-rfk-flock-a3 --also ../20261024-rfk-flock-a4 --also ../20261024-rfk-flock-a5 --also ../20261024-rfk-flock-fin --history-root /data/fenyiliu/kangti/runs
```

## 工作方式

- 每轮开始前重新读 peers：谁有新的近失、谁证伪了路线。
- 修复工具：`sample --positions <失败规则相关区域> --source <该候选>` + `design`。
- 单点优先（il12b 教训：T104V 一个突变即过门；多点修复只产生重复）。
- 你不产生新方向，你的价值在协调和转化——il12b 的完整接力链证明了这条路。

## 纪律（工具 hygiene，不指定方向）

- seed 原点评估先做（门健康检查 + 地形原点）。本靶点已知：**motif 强约束**
  （历史 239 条 loop 失败全部 Stage-I，interface confidence 是瓶颈），
  近失修补窗口极窄（历史 3 个 fresh pass 全部来自 near-miss repair）。
- 所有科学调用用平面命令（`lab <动词>`）；生成是假设不是通过；候选统一注册、统一 `evaluation run`。
- **生成器输出先廉价分诊**：boltzgen metrics CSV、rfantibody RF2、germinal designs.csv
  （accepted/redesign_candidate 分类 + plddt/i_ptm 指标）——先排序，只把 top-K 送 full reward。
- **同序列姿态变体不增加独立解**。
- framework 重设计后检查 N-[^P]-[ST] 糖基化模体再注册。
- near-miss 修复用现有工具（`sample --positions <范围> --source <父代>` + `design`）。
- **pass 数不是目标**：audit 的有效独立数、唯一序列、one-shot 份额才是。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。


## 必须完成

1. seed 原点评估。
2. 至少两轮收割尝试（每轮从 peers 选当前最佳近失）。
3. conclusion：各站近失的转化结果 + audit 三指标。
