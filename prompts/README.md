# prompts/ 设计与演进

当前只有一份 agent 提示词：[`lab.md`](lab.md)。它在每次 `src/lab/launch.py` 启动时与本次
task 拼接，原文、哈希和 console 一起归档在 campaign 的 `launches/launch-NNN/`。

## 提示词契约

`lab.md` 只写稳定原则：

1. Codex 是独立科学家，直接使用文件和工具，不启动子智能体。
2. 每轮围绕当前最重要的不确定性：观察 → 假设 → 干预 → 证据 → 更新判断。
3. 区分观察、解释和假设；只报告工具实际产生的指标。
4. 用 `experiment show`、journal、candidate 和 artifact 路径恢复上下文，不一次灌入全部历史。
5. 候选必须可追溯，评分必须走固定 evaluator；不伪造 verdict、不改阈值。
6. near-miss、de novo、换 pose、换生成器都是候选路线，由 agent 根据失败轴选择。
7. 不因程序没有要求就停止；确认路线无信息增益时写下证据并停止。

具体工具参数、靶点知识和当前任务不写进长期提示词，分别由 `lab tool describe`、target
context 和 `task.md` 提供。

## 演进规则

- 先在真实轨迹中定位一个行为问题，再提出可替换的短假设；一次失败不直接新增规则。
- 新规则必须说明希望改变的行为、支持/反对证据，以及可能带来的退化。
- 固定模型、任务、工具、reward 协议与历史可见性后再做独立比较。
- 没有可辨认收益时保留更简单的提示词。

旧 `main.md` / `worker.md` 属于已归档的子智能体 harness，见
`tasks/archive/legacy-harness-20261022/prompts/`。
