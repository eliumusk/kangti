# 配置与运行记录

自主探索入口为 `configs/pdl1-exploration.json`，在服务器项目根目录运行。当前入口固定 target-only MSA 的 v2 湿实验筛选协议；v1 仅用于历史结果复现。正式验收用 `python3 -m scripts.launch_campaign configs/pdl1-exploration.json --deployment-manifest verification/deployments/<commit>.json` 校验部署并保存源码快照；开发时可直接 `python3 -m kangti run configs/pdl1-exploration.json`。`pdl1-live.json`保留供 v1 指标回归使用，`smoke.json`是工程测试。旧pipeline_search分支已移除，历史运行用其源码快照复现。

| 位置 | 内容 |
|---|---|
| `configs/pdl1-exploration.json` | campaign 入口及配置组合 |
| `configs/experiments/` | 连续运行次数、campaign入口、历史基线和停止条件 |
| `configs/agents/` | 主/子 Agent 后端、模型和 CLI 路径 |
| `configs/runtimes/` | 执行环境、资源限制、GPU 和缓存策略 |
| `configs/evaluators/` | 独立指标计算命令；空数组表示未接入 |
| `configs/tools/` | 可调用科学工具、共享环境与模型路径 |
| `configs/calculators/` | 指标工具、参数和受信任原始预测登记表 |
| `configs/verification/` | 公开样例来源、分数容差及预期缺失项 |
| `configs/targets/` | 抗原、输入文件、构建体/表位状态 |
| `configs/rewards/` | 版本化规则与科学核验状态 |
| `configs/rewards/archive/` | 原始草案，仅供追溯 |
| `prompts/` | Agent 提示模板 |

`includes` 路径相对项目根目录。多个片段出现同名键会报错；入口可显式覆盖片段值。循环引用、越出根目录的路径被拒绝。配置不保存 API key，复用机器已有认证。

每个 run 保存解析后的 `config.json`，以及 `config-sources.json`、`config-sources/` 中的原片段和哈希。Reward、提示、抗原输入均保存快照；输入使用前验证 SHA-256。

`pdl1-exploration.json` 将 Agent、GPU、靶标、工具、评测命令、计算器参数和 Reward 分开。`calculator_config`、`toolbox_config` 和 `reward_lock_file` 均解析到本次快照。`require_complete_evaluation=true` 要求已提交候选的全部指标可用；指标缺失不能按 0% 生物学失败继续优化。探索模式下 `worker_blocked` / `workflow_failed` 可以作为研究反馈进入下一轮，基础设施错误仍停止。

`configs/agents/codex-astra-pilot.json` 是此次可用模型配置；`codex-kimi-pilot.json` 保留 K2.8 适配，但现有凭证调用返回 401。切换后端应改新的 campaign 配置并新建运行，不修改已启动快照。

AF3、PyRosetta、ANARCII 分别使用 `shared/envs/af3`、`shared/envs/biology`、`shared/envs/numbering`。环境和权重只安装一次，子 Agent 只读挂载，缓存共享。子 Agent 获得 GPU 租约后可直接调用完整 Reward；当前租约覆盖整个任务、方法重跑及独立评测。Ubuntu 24.04 工具镜像与共享 AF3 的系统 ABI 对齐，路径在 runtime/toolbox 配置中声明。

时间与调用预算集中在 `configs/experiments/exploration-budget.json`：子任务上限10800秒（3小时），建议7200秒（2小时），主Agent可按复杂度分配1～3小时；主规划上限900秒、外部评测1800秒、源码重跑1800秒，campaign总上限28800秒（8小时），每子任务最多8次AF3/Reward调用。轮数、并行数仍在campaign入口。主Agent可以少派、少用或提前停止。工具次数为协作计数，不是不可绕过的金额控制。

取得GPU租约后，宿主写入真实deadline及600秒提交预留。`tools budget`返回剩余时间/调用数；到达预留时间不再启动新预测/Reward。工具启动立即写call.json；异常退出也收集已完成测量、未完成调用、原生成本与可验证的中间方法包。中间方法标记pipeline_unsubmitted，不冒充独立重跑成功；真实基础设施故障仍停止。

ProteinMPNN参数位于biology-v1.json的proteinmpnn字段，commit与文件哈希见verification/environment/proteinmpnn.json。复用numbering环境已有Torch CPU，模型与代码只读共享；序列生成不改变固定Reward或AF3协议。

当前 v2 的 MSA 是独立输入，不属于 Agent 可修改的工作区文件：`shared/data/msa/pdl1-domain-uniref-20260930.a3m` 以只读方式挂载，配置记录文件路径和 SHA-256，运行时校验 query 序列与对齐长度。缺失、错哈希、错 query 或错长度都会使预测请求失败，不会静默退回 v1。v2 保留 v1 的 15 项公式、阈值和 `training_admission_allowed=false`；它用于筛选候选进入湿实验，不能作为“结合/不结合”标签生成器。

主 Agent 可以在下一轮生成新的子 Agent `task.prompt`，runner 会把该 prompt 原样写入 native worker 输入；它只能依据已归档的 Reward 结果和方法包调整研究假设，不能修改 Reward 配置、阈值或 MSA。外层 runner 负责并行，规划 runtime 关闭内嵌 `multi_agent`，避免 planner 自行启动没有工具挂载的嵌套会话。

`events.jsonl` 按 UTC 追加 campaign/round/task 事件；每次调用的 `control/` 保存 prompt、公开事件、Codex 原生 sessions、user/assistant/tool 导出、哈希索引、最后结果与进程记录；`evaluation/` 保存提交快照、独立计算请求/结果及判定报告。日志不覆盖历史。

更换模型或 Reward 应新建运行。旧运行使用原快照。没有真实计算器的抗体 campaign 在调用 Agent 前停止，仍可用 `--prepare-only` 固化配置和输入。

`verify-reference` 是独立诊断入口，不启动 campaign。它按 SHA-256 读取 calculator、reward、target、candidate、参考表，再生成统一 request 快照；读取原始预测时继续核对 catalog、结构/置信度文件与工具哈希。参考例子使用专门 Reward 配置，不替换生产抗体规则。容器入口和产物见 [指标复现](metric-reproduction.md)。

原生CLI功能边界在runtime的codex_disabled_features中配置。自主探索关闭multi_agent，由外层runner负责并行，防止规划会话自行启动缺少任务挂载的嵌套Agent。该修复未应用到603c1d9历史运行，当前2cf6295已启用；见工作日志的2026-09-30异常记录。
