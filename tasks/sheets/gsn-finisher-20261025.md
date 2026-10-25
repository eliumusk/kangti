# gsn 补完者：把 batch 的 14/15 转成 15/15（界面疏水重组）

50-target batch 的 gsn campaign 拿到 14/15 候选 `cand-20e90b98414c4e37`，唯一失败是
`interface_hydrophobicity 26.67 < 45`。注意：差距 18.3 个百分点，比 il12b 补完者当年
的 1.25 大一个数量级——这不是单点修补能解决的，是界面化学重组。

## 已过线指标（要保住的）

ipTM 0.87 / ipSAE 0.71 / pDockQ2 0.86（厚候选）/ surface_hydrophobicity 0.27
（距 0.4 上限还有 0.13 余量——这是你加界面疏水的预算）。

## 任务

在 `cand-20e90b98414c4e37` 基础上把界面疏水占比推过 45，同时保住全部已过线指标。

- 差距大：单点 A→V/L/I/F 类增量大概率不够。候选策略按代价升序：
  1. 界面邻近 CDR 位点批量疏水替换（1-3 位点/轮，`sample --positions <CDR范围> --source <候选>`）；
  2. 若增量路线饱和在 ~35 以下，转整段 CDR3 重采样（保留已过线的界面几何，向
     疏水偏好偏置的采样温度）；
  3. 每轮盯 surface_hydrophobicity：界面加疏水会推高表面，预算 0.13，必要时远端
     补偿突变（tnf 的 V3T 配方）。
- 参照 tnf 冷启动获胜配方的思路：脂肪族增量 + 表面补偿成对使用。

## 起点

- 源 campaign：`/data/fenyiliu/kangti/runs/20261025-batch-gsn/`——journal 的
  `candidate_registered` 事件里有 `cand-20e90b98414c4e37` 的结构路径
  （artifacts/structures/ 内容寻址文件）。
- 源 campaign 的 summary.md 有全部路线证据。

## 纪律

- 候选统一注册、统一 `evaluation run`；不动阈值；失败照实记录。
- pass 数不是目标：过门后立即把 audit 三指标写进 conclusion 并停止。
- 2h 看门狗。

## 必须完成

1. 至少三轮界面疏水尝试（允许全部证伪）。
2. conclusion：过门与否 + 三指标 + 若未过门，剩余差距的精确画像（增量路线饱和点在哪）。
