# Flat-CLI 流程实测：批量入口、perturb、audit 的第一次真实战役（2026-10-23）

这是一轮 harness 评测：扁平化工具面（`lab <动词>`）、`design --input` 批量入口、`perturb`
结构枚举和 `lab audit` 投影第一次在真实搜索里运行。目标不是刷通过数，而是检验新流程在
真实战役里的效果与稳定性；负结果照实写。

## 站点

| target | site | 本轮问题 |
|---|---|---|
| `arc-nl` | `arc-nl-vhh-exploration` | 对照站：在已知富饶靶点上，批量入口 + perturb 能否提高**有效独立解**（lab audit 的 participation ratio），而不只是增加同一盆地的 pass 数？ |
| `tnf` | `tnf-vhh-exploration` | 冷启动站：无任何历史。seed 原点 + 生成器/perturb 广撒网能否画出第一版地形，并产生至少一个通过固定门的候选？ |

## 范围与纪律

- 所有科学调用一律用平面命令（`lab design / sample / perturb / boltzgen / reward ...`）；
  参数用 `--help` 查，不猜接口。
- 成批生产优先用批量入口：`design --input`（JSON 数组文件）、`sample`、`perturb`、
  `boltzgen`；不要把批量活拆成逐条 design 调用。
- 新 pose 假设的可用路径（不强制，按失败轴选）：
  1. `perturb --source <parent.pdb> --count N --mode twist|tilt --angle-max D` 枚举刚体族，
     评分看哪些旋转能活过 Stage-I；
  2. 幸存姿态上用 `design --input` 批量做 CDR 变体再评估；
  3. 或 `boltzgen` 直接生成新 backbone。
- 第一步先评估 seed（门健康检查 + 地形原点）。
- 候选必须注册，评分必须走 `evaluation run`；不改阈值；工具失败照实记录。
- 结束前运行 `lab audit --history-root /data/fenyiliu/kangti/runs`，把
  pass / fresh / fresh CDR3 / 有效独立数（effective_independent）/ 打磨度（polish）
  写进最终 conclusion。
- 不设配额、不设时间预算外的目标；科学信息枯竭即停。

## 必须完成

1. seed 原点评估（注册为候选后走 `evaluation run`）。
2. 至少一轮「生成 → 批量 design → 批量 evaluation → 逐规则失败归因」闭环。
3. conclusion 里包含 `lab audit` 的关键数字（effective_independent 和 polish 必须有）。
