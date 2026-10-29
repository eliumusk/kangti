# 10 靶点舰队 · gsn · fin（20261026）

## 靶点地形

T2；只有一个 AF3 支持的 pose，ipSAE 0.45–0.42 是真实墙；iphob 26.67 曾是唯一 fail。框架局部修补已证伪；优先新 pose/CDR2 构象。

## 本舰方向

本舰角色：**finisher（补完者）**。先读同靶点其他 5 舰的
`lab peers --also ../20261026-fleet-gsn-framework --also ../20261026-fleet-gsn-cdr3 --also ../20261026-fleet-gsn-pose --also ../20261026-fleet-gsn-generator --also ../20261026-fleet-gsn-convert` 和 `lab audit --also ../20261026-fleet-gsn-framework --also ../20261026-fleet-gsn-cdr3 --also ../20261026-fleet-gsn-pose --also ../20261026-fleet-gsn-generator --also ../20261026-fleet-gsn-convert --history-root /data/fenyiliu/kangti/runs`；
只做两件事：
1) 收割别人留下的 near-miss（14/15、差 1 条、贴着阈值），做最小修补；
2) 如果所有近失都不可转化，写"证伪报告"（哪条规则在哪个姿态下不可满足）。
不做新的大范围生成；目标是转化率，不是评估量。

## 纪律（与全局 prompt 一致，不重复展开）

- 先读先验卡；seed 原点评估先做；不要重复先验卡已标 ✗ 的路线。
- `pass` 数不是目标：有效独立数、唯一 CDR3、厚度才是。
- 生成器输出先廉价分诊，只把 top-K 送 `evaluation run`；同序列姿态变体不算独立解。
- 工具自己管 GPU 租约；不要设 `CUDA_VISIBLE_DEVICES`。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。

