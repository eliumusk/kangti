# 10 靶点舰队 · gsn · convert（20261026）

## 靶点地形

T2；只有一个 AF3 支持的 pose，ipSAE 0.45–0.42 是真实墙；iphob 26.67 曾是唯一 fail。框架局部修补已证伪；优先新 pose/CDR2 构象。

## 本舰方向

本舰方向：**近失转化轴**。从先验卡/历史 journal 找出 14/15 或
只差 1 条规则的候选，做定向化学修补（单点/双点、疏水/氢键/形状），
`lab sample --positions` + `design` + `evaluation run`。
目标：至少转化 1 个 14/15；转化不了就写清楚"为什么这条规则在这个姿态下不可满足"。
不要碰 seed 原点；不要重复已知失败的替换。

## 纪律（与全局 prompt 一致，不重复展开）

- 先读先验卡；seed 原点评估先做；不要重复先验卡已标 ✗ 的路线。
- `pass` 数不是目标：有效独立数、唯一 CDR3、厚度才是。
- 生成器输出先廉价分诊，只把 top-K 送 `evaluation run`；同序列姿态变体不算独立解。
- 工具自己管 GPU 租约；不要设 `CUDA_VISIBLE_DEVICES`。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。

