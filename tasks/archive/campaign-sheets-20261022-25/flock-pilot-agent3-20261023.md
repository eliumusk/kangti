# Flock 试点：隔离思考路径的多样性检验（2026-10-23）

## 背景

本 campaign 是三站 flock 的其中一站（agent-1 / agent-2 / agent-3）。三站跑同一靶点
`arc-nl`，互相不知道对方的推理过程；唯一共享的是两张只读地图：

```bash
lab peers --also ../20261023-arcnl-flock-agent1 --also ../20261023-arcnl-flock-agent2
lab audit --also ../20261023-arcnl-flock-agent1 --also ../20261023-arcnl-flock-agent2 \
  --history-root /data/fenyiliu/kangti/runs
```

## 本站的认领方向（agent-3）

**骨架轴：全新 backbone**。历史所有 pass 都来自 seed H11 骨架及其扰动；昨天的
pose-baseline 显示 boltzgen 在 arc-nl 上未过门，但样本极少。检验：rfantibody（三段链）
和 boltzgen（更大 num-designs）能否在 arc-nl 上产出全新的、过门的 backbone；
iggm 用于在生成骨架上做 CDR 共设计。**不在 seed H11 骨架上做序列或姿态优化**——
那是 agent-1 和 agent-2 的领地。

## 范围与纪律

- 每轮开始前和结束前各看一次 `lab peers`；发现别的站已在做你的假设时，换方向。
  三站几乎同时启动：兄弟目录暂不存在时 peers 报错属正常，跳过即可，稍后再查。
- 认领 = `lab experiment start --hypothesis "..."` 写清楚；结论 = close 时写清。
- 两条已知教训同样适用：perturb 同序列变体不加独立解；framework 重设计查糖基化模体。
- seed 原点评估先做。
- 生成器输出是假设不是通过；统一注册、统一 `evaluation run`。
- 不设配额；独立工作，不模仿他站的选择。
- 收尾 conclusion 必须含 `lab audit` 的 effective_independent 与 polish。

## 必须完成

1. seed 原点。
2. 至少两轮"新 backbone"的假设检验（允许一真一负）。
3. 明确回答：seed 骨架之外的过门 backbone 存在吗？来自哪个生成器？
