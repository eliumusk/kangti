# 10 靶点舰队 · gsn · pose（20261026）

## 靶点地形

T2；只有一个 AF3 支持的 pose，ipSAE 0.45–0.42 是真实墙；iphob 26.67 曾是唯一 fail。框架局部修补已证伪；优先新 pose/CDR2 构象。

## 本舰方向

本舰方向：**姿态枚举轴**。用 `lab perturb` / `lab sample` / 导入
历史结构，寻找第二个 AF3 可重建的 binding mode；同序列换姿态不算独立解。
目标：找一个新 pose basin，并给出该 pose 下的序列。
如果历史已经证明"单一姿态簇"（先验卡写"唯一姿态"），先记录证伪，再转向
不同抗原构象或不同表位。

## 纪律（与全局 prompt 一致，不重复展开）

- 先读先验卡；seed 原点评估先做；不要重复先验卡已标 ✗ 的路线。
- `pass` 数不是目标：有效独立数、唯一 CDR3、厚度才是。
- 生成器输出先廉价分诊，只把 top-K 送 `evaluation run`；同序列姿态变体不算独立解。
- 工具自己管 GPU 租约；不要设 `CUDA_VISIBLE_DEVICES`。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。

