# arc-nl 单 agent 开放探索（solo 臂，flock-10 对照实验 A 臂）

这是 10-agent 对照实验的单 agent 基线臂。目标：以你自己的科学判断，在 arc-nl 上找到通过
固定门的有效候选。**方向、路线、工具全部自选**——这是你的唯一约束：独立决定探索什么。

## 纪律（工具 hygiene，不指定方向）

- seed 原点评估先做（门健康检查 + 地形原点）。本靶点 seed 已知折叠好（pLDDT 0.85）但界面弱
  （ipTM 0.18、pDockQ2 0.017、ipSAE 0）——"序列驱动界面"型。
- 所有科学调用用平面命令（`lab <动词>`）；生成是假设不是通过；候选统一注册、统一 `evaluation run`。
- **生成器输出先廉价分诊**：boltzgen 的 metrics CSV（design_to_target_iptm、num_filters_passed）、
  rfantibody 的 RF2 结果都有排序指标——先排序，只把 top-K 送 full reward，不要全量送评。
- **同序列姿态变体不增加独立解**：一个 pose 变体过了，不要把其余同序列全送评。
- framework 重设计后检查 N-[^P]-[ST] 糖基化模体再注册。
- near-miss 修复用现有工具（`sample --positions <范围> --source <父代>` + `design`），不需要新工具。
- **pass 数不是目标**：`lab audit` 的有效独立数、唯一序列、one-shot 份额才是。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，把通过率/有效独立数/打磨度写进 conclusion。


## 必须完成

1. seed 原点评估。
2. 你自己选择的方向上至少两轮假设检验（允许一真一负）。
3. conclusion 含 audit 三指标（通过率/有效独立数/打磨度）。
