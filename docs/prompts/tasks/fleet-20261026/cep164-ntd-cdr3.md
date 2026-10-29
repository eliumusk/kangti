# 10 靶点舰队 · cep164-ntd · cdr3（20261026）

## 靶点地形

T1；V4 35 pass 但 eff_ind 1.83，锚定 ipSAE 0.3153；最大风险是同质化。本舰必须优先新 family/新 scaffold，不做第 36 个近邻。

## 本舰方向

本舰方向：**CDR3 重采样/逃逸轴**。对 CDR3（及邻近接触位点）做
ProteinMPNN 采样（`lab sample --positions <cdr3> --temperature 0.5-0.8`），
或在历史 near-miss 上做定点修复。目标：产生新的 CDR3 family，或把 14/15 的
near-miss 转过门。不要只做同 family 的单点抛光；连续 8 次无新 family 就换父代。

## 纪律（与全局 prompt 一致，不重复展开）

- 先读先验卡；seed 原点评估先做；不要重复先验卡已标 ✗ 的路线。
- `pass` 数不是目标：有效独立数、唯一 CDR3、厚度才是。
- 生成器输出先廉价分诊，只把 top-K 送 `evaluation run`；同序列姿态变体不算独立解。
- 工具自己管 GPU 租约；不要设 `CUDA_VISIBLE_DEVICES`。
- 2h 看门狗；科学信息枯竭即停，负结果照实写。
- 收尾：`lab audit --history-root /data/fenyiliu/kangti/runs`，三指标写进 conclusion。

