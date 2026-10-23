# vegfa flock-a9：骨架多样性轴（flock-10 B 臂）

10 个互斥方向的 flock 之一，同靶点 vegfa。互相不知道对方的推理过程，只共享只读地图：

```bash
lab peers --also ../20261023-vegfa-flock-a1 --also ../20261023-vegfa-flock-a2 --also ../20261023-vegfa-flock-a3 --also ../20261023-vegfa-flock-a4 --also ../20261023-vegfa-flock-a5 --also ../20261023-vegfa-flock-a6 --also ../20261023-vegfa-flock-a7 --also ../20261023-vegfa-flock-a8 --also ../20261023-vegfa-flock-a10
lab audit --also ../20261023-vegfa-flock-a1 --also ../20261023-vegfa-flock-a2 --also ../20261023-vegfa-flock-a3 --also ../20261023-vegfa-flock-a4 --also ../20261023-vegfa-flock-a5 --also ../20261023-vegfa-flock-a6 --also ../20261023-vegfa-flock-a7 --also ../20261023-vegfa-flock-a8 --also ../20261023-vegfa-flock-a10 --history-root /data/fenyiliu/kangti/runs
```

## 本站方向（a9：骨架多样性轴）

BoltzGen 非默认 scaffold 扫描：7xl0 / 8coh / 8z8v / sonelokimab / gontivimab / isecarosmab 每个 32-64 设计，metrics CSV 分诊后每 scaffold 只送 top 4-8。假设：不同 VHH scaffold 家族的姿态先验不同，某个 scaffold 对本靶点可能特别合适。与 a5 的区别：a5 是单 scaffold 深挖，你是跨 scaffold 广扫。

## 其他站的方向（避免撞车；开跑前和每轮重大决策前看一次 peers）

- a1：框架修复轴
- a2：CDR3 高温逃逸轴
- a3：全 CDR 重采样轴
- a4：姿态枚举轴
- a5：BoltzGen 主力骨架轴
- a6：RFantibody 骨架轴
- a7：迭代设计轴
- a8：IgGM 共设计轴
- a10：补完者轴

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
2. 本方向内至少两轮假设检验（允许一真一负）。
3. conclusion 含 audit 三指标 + 本方向的明确结论（成立/证伪/部分成立）。
