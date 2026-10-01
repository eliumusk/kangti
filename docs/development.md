# 开发与扩展

## 添加工具

1. 在 `kangti/tools/operations.py` 或独立适配器模块实现 `handler(context, args, directory)`。
2. 在 `kangti/tools/registry.py` 注册 `Tool(name, description, arguments, expensive, handler)`。handler 使用 `包.模块:函数`，省略时默认 operations 中同名函数。
3. 有额外只读资源或环境需求时，修改 `configs/environments/biology.json` 的 toolbox 配置 和安装记录。
4. 验证输入输出、失败行为与资源预算。工具目录、CLI 参数和昂贵调用分类都由注册项生成，campaign 不需要增加分支。

适配器必须把产物写入传入的输出目录。参数及输入由适配器检查；注册表不是任意代码的安全沙箱。GPU 资源仍由任务租约约束。`predict`/`reward` 消耗内部昂贵调用预算，提交后的独立重跑和最终评分另计。

需要在扣昂贵调用额度前检查本地输入的工具，可注册 `validator="包.模块:函数"`，函数接收 `(context, args)`。这是同一次工具调用的一部分；校验失败沿用原调用日志，不生成额外摘要或校验产物。

## 迭代 Reward

先在 `research/` 分析样本和指标，再新增 `configs/rewards/<version>.json`。若指标实现变化，在 scoring/metrics 中修改并提供针对性回归；scoring/measure.py 是唯一生产测量入口。发布一个新接口锁：

```bash
python3 -m scripts.lock_protocol --campaign configs/campaigns/pdl1.json --output configs/releases/<new>.lock.json
```

更新 campaign 指向新锁。旧锁不能覆盖，历史运行仍按自己的快照解释。本次收敛保留 v2 Reward 和 calculator 的语义与哈希，只发布迁移后的实现锁。环境 profile 中非评分工具、GPU 或容器参数的修改不改变科学规则；编号环境仍需锁定。

## 模型、实验和测试

模型后端位于 `agents/`，使用已有 `call` 契约接入。模型选择在 agents 配置中，当前 dispatch 在 `Campaign.agent_call`；这里只保留两个明确后端，不预先引入插件框架。提示词在 `prompts/`。

生产入口仅有 `bin/kangti` / `python -m kangti`。一次性试验放 `research/scripts`，旧配置与旧文档放 `research/configs`、`research/history`；历史配置是证据，不保证用新版本直接运行。合成测试工具和输入只放 `tests/fixtures`。

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
KANGTI_TEST_DOCKER=1 PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
python -m research.scripts.verify_reward_regression --output runs/<validation>/regression
python -m research.scripts.verify_toolbox --gpu 2 --generator --output runs/<validation>/toolbox
```

前两项分别为本地和服务器容器测试；应使用已安装 Bio/numpy 的环境。后两项需服务器 biology 环境，回归复用固定历史输出，工具链验证会实际调用一次 AF3。测试覆盖编排、证据、预算恢复、超时清理、候选一致性、工具注册、模块边界及发布归档；通过工程测试不等于候选具有实验活性。

## Python 路径迁移

- `kangti.runner/config/pipelines/experience` → `kangti.campaign.engine/config/methods/experience`
- `kangti.toolbox` → `kangti.tools.cli`、`registry`、`operations`
- `kangti.metrics.live/exploration`、`kangti.scoring.metrics.live/exploration` → `kangti.scoring.measure`
- 数值指标仍在 `kangti.scoring.metrics`；编号入口为 `kangti.scoring.metrics.numbering`
- `kangti.reward/evaluation` → `kangti.scoring.rules/evaluator`
- `kangti.design` → `kangti.tools.design`
- `kangti.process/container` → `kangti.runtime.process/container`
- `kangti.inputs/events/trajectories` → `kangti.records.inputs/events/trajectories`

`records/tasks.py` 和 `records/status.py` 已收敛到 `records/evidence.py`。公开参考复现使用 `python -m research.reference --run-dir runs/<reference>`，不再从生产 CLI 调用。

历史源码已完整保留。现有任务快照不能仅换 import 后作为原轨迹续跑；需要使用原版本，或以新配置发起新任务。
