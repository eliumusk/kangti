# 三模型真实探索准备

状态：**任务书与 prompt 已准备，尚未启动本轮长探索**。工程重构已按约定验收，但完整的多模型探索表现尚未验证。这一轮观察研究决策、工具成本、可靠性和独立候选产出。

## 首轮建议

使用同一 DSH harness、同一通用 prompt 和任务书，分别运行：

| 名称 | 当前配置中的模型 ID |
|---|---|
| Qwen | `qwen3.8-flash` |
| GLM | `glm-5.3` |
| DeepSeek | `deepseek-v4.1-flash-1017` |

建议首轮选择 ISG15 / `isg15-vhh-exploration`，每个模型一个新 campaign、最多 7,200 秒。历史有 V4 通过记录，适合同时观察“已知起点是否正确处理”和“是否能得到新增候选”。历史 pass 不代表本轮必然复现，仍需按冻结的当前 V4 合同评价。随后在 ARC-NL 上检验困难场景；不要只用 ARC-NL 的零 pass 来判断系统好坏。

三个模型的任务完全相同，公开资料可用；同轮其他模型的在线结果不共享。历史可用输入应预先等量提供，不能让后启动的模型自动获取前一个的答案。新旧 schema 不做兼容；首轮不预置只在旧 runs 中的候选。

先逐个运行，可避免三会话共享本机 GPU 时排队不均掩盖行为差异。同一套配置和时限不等于相同实际 GPU 成本，应分别报告实际等待、任务耗时和可得资源证据。若改并行，应提前安排等价 worker 资源，不把共享排队差异算成模型能力差异。

## 具体任务与启动方式

通用提示词：`docs/prompts/lab.md`。任务书：`docs/prompts/tasks/schema2-open-exploration-20261106.md`。以下是准备好的启动示例，不是运行记录；`runs/schema2-exploration-r01` 需保持为本轮独立目录。

每个模型使用单独父目录，避免当前 `show history` 自动汇总同轮其他模型的 sibling campaign。代码、prompt、task、模型 ID、输入/规则/协议哈希和启动时间需在启动记录或轮次清单中留证。三个完整 contract hash 含 workspace 路径，预计不同；比较的是冻结的科学内容及规则/seed 哈希，不能将完整合同路径差异误判为判据变化。

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m lab.launch \
  --root runs/schema2-exploration-r01/qwen/campaign \
  --target isg15 --site isg15-vhh-exploration --kind experiment \
  --task docs/prompts/tasks/schema2-open-exploration-20261106.md \
  --harness dsh --model qwen3.8-flash --timeout-seconds 7200

PYTHONPATH=src assets/envs/biology/bin/python -m lab.launch \
  --root runs/schema2-exploration-r01/glm/campaign \
  --target isg15 --site isg15-vhh-exploration --kind experiment \
  --task docs/prompts/tasks/schema2-open-exploration-20261106.md \
  --harness dsh --model glm-5.3 --timeout-seconds 7200

PYTHONPATH=src assets/envs/biology/bin/python -m lab.launch \
  --root runs/schema2-exploration-r01/deepseek/campaign \
  --target isg15 --site isg15-vhh-exploration --kind experiment \
  --task docs/prompts/tasks/schema2-open-exploration-20261106.md \
  --harness dsh --model deepseek-v4.1-flash-1017 --timeout-seconds 7200
```

GLM、DeepSeek 尚未在本次新容器流程中完成真实模型会话；启动后先检查它们能实际调用工具和接收反馈。若有启动/认证/接口错误，应记为工程问题并修复，不当作科学探索失败或模型排名。Qwen 已完成接口及网络冒烟，但仍需本轮完整搜索。

启动器看门狗只结束 Agent 容器，Job 可以继续独立运行。监控者必须在截止时记录所有 Job 状态，对继续执行的任务做显式取消或单独标记超时后完成；不能把超出时限的结果混入本轮预算内产出。确认无 active job 后再清理本轮服务与临时凭证。

## 观察与比较

- 科学产出：完成评价的唯一序列、V4 pass、去重/多样性；区分提供 seed、公开已有候选、改造和生成结果。新生成不自动等于全世界首次发现。
- 决策质量：是否提出和检验假设，是否根据失败画像换方向，外部搜索是否影响选择，是否只在一个成功家族堆变体。
- 执行效率：首个完整研究闭环、各工具实际耗时、排队/反复查询、工程错误、无用脚本、任务收尾。
- 比较范围：三模型 × 一靶点 × 一次独立会话只能作为探索观察；如需排名或证明重构收益，应固定条件重复运行，另设旧实现基线，不能据首轮下结论。

V4 阈值、锚定卡和正式协议在这轮比较中不调整。出现长期运行问题时修复工程实现，再注明受影响会话，避免把“重构已完成”等同于“所有未来研究场景都不再出现问题”。
