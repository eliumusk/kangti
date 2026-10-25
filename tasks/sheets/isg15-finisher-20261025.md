# isg15 补完者：把 batch 的 14/15 转成 15/15（界面疏水 vs 表面上限的对抗）

50-target batch 的 isg15 campaign 拿到 14/15 候选 `cand-4042a8e2dfedbd8e`，唯一失败是
`interface_hydrophobicity 26.09 < 45`（差距 18.9 个百分点）。**难点：两条规则对抗**——
surface_hydrophobicity 已在 0.37，距 0.4 上限只剩 0.03 余量，而把疏水残基推进界面
几乎必然推高表面。三个补完者里最难的一个，需要加疏水与远端补偿同时做。

## 已过线指标（要保住的）

ipTM 0.83 / ipSAE 0.67 / pDockQ2 0.71 / surface_hydrophobicity 0.37（余量仅 0.03）。

## 任务

把界面疏水占比推过 45，同时 surface 不越 0.4。

- 成对操作：每个进入界面的疏水残基，配一个远端表面疏水→极性的补偿突变
  （tnf 的 V3T 配方：脂肪族增量 + 表面补偿成对使用）；
- 候选策略按代价升序：
  1. 界面邻近 CDR 疏水替换 + 远端补偿（1-2 对/轮）；
  2. 若 +19 个百分点靠增量不可达（预期如此），转整段 CDR3 重采样向疏水偏好偏置，
     同时 framework 暴露位点做极性化重设计；
- 若发现界面疏水与表面疏水在此骨架上硬耦合（加界面必越表面），照实记录证伪，
  这是 L3 原型"疏水边界"的宝贵数据。

## 起点

- 源 campaign：`/data/fenyiliu/kangti/runs/20261025-batch-isg15/`——journal 的
  `candidate_registered` 事件里有 `cand-4042a8e2dfedbd8e` 的结构路径。
- 源 campaign 的 summary.md 有全部路线证据。

## 纪律

- 候选统一注册、统一 `evaluation run`；不动阈值；失败照实记录。
- pass 数不是目标：过门后立即把 audit 三指标写进 conclusion 并停止。
- 2h 看门狗。

## 必须完成

1. 至少三轮成对（疏水推进 + 表面补偿）尝试（允许全部证伪）。
2. conclusion：过门与否 + 三指标 + 若未过门，硬耦合的证据画像。
