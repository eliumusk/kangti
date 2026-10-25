# V4 校准后首轮 10 靶点探索（2026-10-25）

V4 reward 首战：50-target batch 后的靶点分级 + reward 校准（iphob 降级 advisory、
isg15/cep164-ntd 锚定阈值、其余全局 V4）下的重攻。对比基线是各靶点的 batch
campaign（V2 下 2/50 靶点通过）。

## 工作方式（与 batch 相同，只列差异）

- reward 已升级为 V4（本 campaign 自动生效，不要手工干预阈值）：
  `interface_hydrophobicity` 是 **advisory**——照测照报，不再挡门。它不再是
  不可逾越的墙；若你的最佳候选只差这一条，它会以 advisory_fail 报告，verdict
  仍为 pass。
- isg15 的置信阈值已按种子锚定（ipTM/ipSAE/pDockQ2 = 0.23/0.05/0.044）：
  这个靶点上种子姿态盆地是可达的，参考 batch 里被全局阈值错杀的历史。
- 评估语义：置信层回答"AF3 是否看见界面"，不是亲和力。收尾 audit 时注意
  fresh pass 的 pDockQ2 厚度（>0.5 = 厚，湿实验优先）。

## 必须完成

1. seed 原点评估（V4 口径下重新看一眼——有些靶点的种子现在可能过 Stage-I）。
2. 至少两轮「生成 → 分诊 → 评估 → 归因」闭环（生成器选择自由）。
3. conclusion 含 V4 三指标 + 与该靶点 batch campaign（V2）的对比：通过数、
   卡点变化（哪堵墙消失了、哪堵还在）。

## 时间与纪律

- 2h 看门狗；生成路线按 2h 规划批量。
- 负结果照实写。pass 数不是目标：有效独立数、唯一 CDR3、厚度才是。
