# Flock 试点：隔离思考路径的多样性检验（2026-10-23）

## 背景

本 campaign 是三站 flock 的其中一站（agent-1 / agent-2 / agent-3）。三站跑同一靶点
`arc-nl`，互相不知道对方的推理过程；唯一共享的是两张只读地图：

```bash
lab peers --also ../20261023-arcnl-flock-agent2 --also ../20261023-arcnl-flock-agent3
lab audit --also ../20261023-arcnl-flock-agent2 --also ../20261023-arcnl-flock-agent3 \
  --history-root /data/fenyiliu/kangti/runs
```

## 本站的认领方向（agent-1）

**主盆地内的 CDR3 多样性扩展**：历史与昨天的实测显示 arc-nl 的 pass 集中在一个强势
CDR3 motif（最大 parent 67.7%）。检验：在 Stage-I 已成立的骨架上，用
`lab sample --positions cdr3 --temperature 0.5` 及以上 + iggm CDR 重设计，
能否产生与该 motif 距离 ≥5 Hamming 的新 pass。**不碰 pose/骨架假设**——那是
agent-2 和 agent-3 的领地，避免撞车。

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
2. 至少两轮"扩展 CDR3 距离"的假设检验（允许一真一负）。
3. 明确回答：与主 motif 距离 ≥5 的新 pass 存在吗？代价（评估次数）是多少？
