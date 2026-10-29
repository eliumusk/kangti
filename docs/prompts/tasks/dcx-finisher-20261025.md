# dcx 补完者：把 batch 的 14/15 转成 15/15（表面去疏水，方向与 gsn/isg15 相反）

50-target batch 的 dcx campaign 拿到 14/15 候选 `cand-a4a885664294492b`，唯一失败是
`surface_hydrophobicity 0.49 > 0.4`（超 0.09）。这是三个补完者里唯一做**减法**的：
表面太疏水，而界面疏水极其富余（67.74 ≫ 45）——有大量界面疏水可以牺牲换表面达标。

## 已过线指标（要保住的）

ipTM 0.81 / ipSAE 0.60（贴线 0.60，注意余量最小）/ pDockQ2 0.70 /
interface_hydrophobicity 67.74（富余 22.7，随便动）。

## 任务

把表面疏水降到 ≤ 0.4，同时保住全部已过线指标。

- 策略：非界面的暴露疏水残基 → 极性（V/I/L→T/S/N/Q 类，参照 tnf 的 V3T 配方）；
- 界面疏水富余大：如果表面位点不够减，可以把个别界面边缘疏水残基换成极性，
  interface_hydrophobicity 从 67.74 往下走 20 个百分点仍安全；
- **每次改完先查 ipSAE**：它只贴线 0.60，极性化若扰动界面几何会先掉这条；
- 1-2 位点/轮，`sample --positions <framework暴露范围> --source <候选>` 批量。

## 起点

- 源 campaign：`/data/fenyiliu/kangti/runs/20261025-batch-dcx/`——journal 的
  `candidate_registered` 事件里有 `cand-a4a885664294492b` 的结构路径。
- 源 campaign 的 summary.md 有全部路线证据。

## 纪律

- 候选统一注册、统一 `evaluation run`；不动阈值；失败照实记录。
- pass 数不是目标：过门后立即把 audit 三指标写进 conclusion 并停止。
- 2h 看门狗。

## 必须完成

1. 至少三轮表面极性化尝试（允许全部证伪）。
2. conclusion：过门与否 + 三指标 + 若未过门，ipSAE/表面耦合的精确画像。
