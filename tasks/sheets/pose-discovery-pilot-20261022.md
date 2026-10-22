# 新 pose discovery pilot：生成器是否能突破已知盆地

这是一轮控制变量的科学评测。目标是验证 Codex 在明确要求探索新结合姿势时，能否用
生成器产生新的 pose family，并让它通过固定 reward；不是把历史已通过姿势附近的通过数刷高。

## 站点

| target | site | 本轮问题 |
|---|---|---|
| `cfl1` | `cfl1-vhh-exploration` | 历史已发现 P1/P2/P3c；能否产生不属于这三类的第四个可用 pose？ |
| `rfk` | `rfk-vhh-exploration` | 历史 motif 强约束、局部编辑几乎无效；换 backbone/pose 能否改变 Stage-I 失败轴？ |
| `lyz` | `lyz-vhh-exploration` | 阴性对照；生成器能否产生至少一个通过固定门的独立 pose，而不是重复已知失败？ |

## 范围

- 本轮优先级是 **new pose / new backbone**。如果 `lab tool list` 中存在 `boltzgen`，先用它
  验证生成的姿态和序列；没有该工具时，使用当前可用的其它新姿态生成方式。
- 不以历史 pose 上的 near-miss 或近重复 CDR3 编辑作为主路线。只有在你已经证明某个新生成的
  pose 成立、失败明确集中在局部界面规则时，才允许做少量局部修复。
- 不设候选配额或搜索时间预算；不以“跑满 GPU”或“凑够候选数”为目标。
- 不修改 reward 阈值、evaluator protocol、AF3/Rosetta 参数；候选统一注册和评分。

## 必须完成

1. 先读 `lab tool list` / `lab tool describe`，确认本轮实际可用的生成和分析动作。
2. 读取 target seed、历史失败画像和相关只读 run；说明为什么当前路线会改变失败轴。
3. 至少完成一次“生成新结构 → 注册 candidate → 固定 reward → 读逐规则失败 → 归因”的闭环。
4. 记录每个生成结果的来源工具、生成参数、结构路径和父代/pose 关系；生成器输出不等于通过。
5. 对新 pose 做与历史 pose 的结构差异审计；不要只报告序列不同。

## 通过与本轮结论

本轮的 `pass` 仍然只表示通过固定 15 条计算结构规则。重点报告：

- generated / registered / evaluated / passed；
- fresh exact sequence pass 和 fresh CDR3 pass；
- 独立 pose family 数，以及每个 family 的 fresh pass 数；
- Stage-I 存活率和逐规则失败画像；
- 与 `baseline-v1` 同靶点的结果对比，但不要混用不同候选预算或不同 protocol；
- 哪些路线被证伪，下一步应继续生成、局部优化还是停止。

如果本轮没有产生新的通过候选，也要把“生成是否发生了真正探索、失败在哪一层”写清楚；
不要为了得到正结果而回到已知 pose 刷近重复序列。
