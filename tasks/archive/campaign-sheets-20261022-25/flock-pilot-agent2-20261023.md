# Flock 试点：隔离思考路径的多样性检验（2026-10-23）

## 背景

本 campaign 是三站 flock 的其中一站（agent-1 / agent-2 / agent-3）。三站跑同一靶点
`arc-nl`，互相不知道对方的推理过程；唯一共享的是两张只读地图：

```bash
lab peers --also ../20261023-arcnl-flock-agent1 --also ../20261023-arcnl-flock-agent3
lab audit --also ../20261023-arcnl-flock-agent1 --also ../20261023-arcnl-flock-agent3 \
  --history-root /data/fenyiliu/kangti/runs
```

## 本站的认领方向（agent-2）

**姿态轴：结构枚举扩展**。昨天实测显示 perturb 家族里 pose 003/006/008 三个新姿态
贡献了 9 个 pass，且与 seed 批次形成分离盆地。检验：更大的刚体枚举空间（twist+tilt
不同角度/数量）能否在主盆地之外建立第二个 AF3-stable 姿态族，并在幸存姿态上做
CDR3 变体（每姿态限 2-3 条，避免同序列姿态变体刷分）。**不做序列轴的大范围探索和
全新 backbone 生成**——那是 agent-1 和 agent-3 的领地。

## 范围与纪律

- 每轮开始前和结束前各看一次 `lab peers`；发现别的站已在做你的假设时，换方向。
  三站几乎同时启动：兄弟目录暂不存在时 peers 报错属正常，跳过即可，稍后再查。
- 认领 = `lab experiment start --hypothesis "..."` 写清楚；结论 = close 时写清。
- 两条已知教训同样适用：perturb 同序列变体不加独立解；framework 重设计查糖基化模体。
- seed 原点评估先做。
- 不设配额；独立工作，不模仿他站的选择。
- 收尾 conclusion 必须含 `lab audit` 的 effective_independent 与 polish。

## 必须完成

1. seed 原点。
2. 至少两轮"新姿态族"的假设检验（允许一真一负）。
3. 明确回答：主盆地之外的独立姿态族存在吗？几个？各自支撑几条独立 CDR3？
