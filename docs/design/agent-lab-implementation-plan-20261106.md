# Agent / Lab 重构实施与验收计划

日期：2026-11-06。此文档是本次实现合同。实现与五项验收已经完成，证据见 `../reports/agent-lab-acceptance-20261106.md`。下列接口为实施时的目标，最终实际参数以 `lab --help` / `lab tools show` 为准。

## 目标与固定边界

本次改造围绕四个痛点实施：Agent 反复写搬运/解析脚本；序列、结构、预测、正式评价没有统一对象引用；工具状态混淆执行错误、零产出和科学 fail；长任务不能可靠查询、取消、重试和跨 session 恢复。

- V4 是新任务唯一的正式 Reward。保持当前 `reward_v4.json` 的阈值、规则、计算协议和可适用的锚定卡原样，不以重构名义更改任何科学判据。V2/V3/V5 不由新流程调用。
- 新任务必须显式冻结为 V4。Campaign 和评估产物保留 target/site/reward/protocol 哈希。
- 科研 Agent 不能提交正式 verdict、选择 Reward 版本/阈值或写正式配置。正式 Evaluation 由可信 Lab 评价服务独占写入。
- Agent 可以自由选择证据检索、导入、生成、结构操作、预测、补充测量和何时评价；不构造强制全模型流水线。
- CLI、Python API、generator adapter 和运行调度共用同一领域服务；不能各自复制科学逻辑。
- **不维护旧 campaign、journal 或旧 CLI 的兼容层。** 旧 runs 和旧代码只在 Git/archive 中留档；新 Lab 只打开 schema-2 Campaign。想复用旧成果必须通过 `lab import` 明确导入，并按新 V4 合同重新评价。

## 目标接口

### 科研动作

| 命令 | 第一版操作 | 对象输入与产出 |
|---|---|---|
| `lab inspect` | sequence / structure / candidate / prediction / evaluation | 输入合同及读取视图，不做隐式预测 |
| `lab generate` | `--method mpnn\|boltzgen\|rfantibody\|iggm\|germinal\|bindcraft2` | 返回统一 `candidate_set_id`、候选 ID 和 provenance；序列-only 方法明确没有 structure |
| `lab structure` | prepare / repack / perturb | 接收已登记 sequence/structure ID，返回新 Structure ID；不覆盖来源结构 |
| `lab predict` | `--model af3\|chai\|mol1` | 接收候选 ID 或序列/结构 ID，返回 Prediction ID、结构和模型原生指标 |
| `lab measure` | `--method esmfold2` | 返回具有明确定义和来源的 Measurement ID；不伪装成结构预测或 verdict |
| `lab evaluate` | 批量 V4 | 接收 candidate ID；在一次请求中明确选用已登记的提交 Structure；创建 V4 Evaluation ID 和逐规则结果 |

不要求各动作按上述顺序执行。只有 V4 `evaluate` 能产生正式 pass/fail/incomplete verdict。用于 V4 的预测必须由固定评价协议执行并绑定其原始输入，不从任意独立 Prediction 冒领正式结果。

### 记录与执行管理

- `lab import --kind candidate|structure|evidence`：登记外部或自定义输入；要求来源和来源类别；序列、结构和证据单独有 ID。可以为候选指定 parent ID 与编辑说明。
- `lab show campaign|target|candidate-set|candidate|structure|prediction|measurement|evaluation|history|summary`：返回已存记录及对象引用；`compare` 作为 `show compare` 子操作。
- `lab experiment start|note|close`：假设、观察、证据、结论。
- `lab job submit|list|show|wait|cancel`：异步运行、进展、部分结果、取消、幂等重试及恢复。
- `lab tools list|show|check`：从操作注册表动态生成能力、必填输入、输出 schema、已知限制、真实历史成本和当前环境状态。
- DSH/Codex 文件、Python、网页搜索等通用能力继续由 harness 提供；实际采用的外部来源通过 `lab import --kind evidence` 保存。

## 领域对象合同

所有对象有稳定 ID、创建时间、campaign/target/site 身份、输入哈希和 provenance。大文件进入不可变 artifacts；journal 保存事件与可恢复索引，query view 只由 journal 或对象记录重建。

1. `Candidate`：抗体氨基酸序列、sequence hash、origin（de_novo/imported/modified）、parent IDs、编辑记录、当前关联的 structure IDs。候选不再要求恰好一个 PDB。
2. `Structure`：不可变坐标文件引用和 hash、格式、链与序列映射、上游 sequence/candidate/structure IDs、生成/修复方法、来源及输入校验结果。一个 Candidate 可以关联零个或多个结构；pose 变体是不同 Structure，不是独立序列。
3. `CandidateSet`：一次生成或导入的批次；包含 ordered candidate IDs、方法、参数、任务状态、筛选原因和实际耗时。模型内部 accepted 数不是正式科学评价。
4. `Prediction`：模型/version/协议/seed、输入结构或序列 ID/hash、输出结构 ID、模型原生指标、artifacts 和状态。不是 Evaluation。
5. `Measurement`：方法/version、输入对象、严格定义的结果指标和 provenance。不是 Prediction 或 Evaluation。
6. `Evaluation`：候选、提交 Structure、target/site、固定 V4 version/config/protocol/calculator 哈希、状态、逐规则测量及 verdict。评估合同在任务启动时冻结。
7. `Job`：持久的请求 ID、幂等键、操作和对象输入、执行与产出状态、阶段/进度、started/heartbeat/finished 时间、worker/compute job 引用、取消状态、错误类型、可恢复输入和部分结果引用。

schema-2 是新 Campaign 的唯一 journal 合同。旧 JSONL 不自动投影、不迁移、不由新 Lab 读取；原始历史目录不被本次工具执行触碰。

## 统一状态合同

每次执行的原始返回顶层区分 `execution`、`production` 与 `science`，不得使用单个 status 代替三种含义。

| 层 | 状态 | 含义 |
|---|---|---|
| execution | queued / running / succeeded / failed / cancelled / timed_out / interrupted | 计算进程与基础设施是否执行完成 |
| production | not_applicable / produced / empty / partial | 是否产出对象；`empty` 是合法成功结果，带有筛选数量和原因 |
| science | not_evaluated / pass / fail / incomplete | 只有正式 V4 Evaluation 能赋予 |

通用错误对象至少有 `kind`、`stage`、`retryable`、`message`、`details`、`partial_artifact_ids`。`fail` 不可以代替进程错误；cancelled/time_out 不可以记成科学 fail；空产出不可以靠人为特判各自改成 completed 或 failed。

schema-2 直接采用 `execution/production/science` 分层，没有 schema-1 ToolRun 镜像。CLI JSON 输出稳定并带 schema version。

## Job 执行约定

- submit 即返回 Job ID；同一幂等键和相同规范化请求返回现有 Job，而不是重复算。明确 `--new-attempt` 才创建新尝试。
- 状态与请求/进度原子保存到 campaign 内的持久 Job store。排队、运行、阶段、进展、已产出的对象 ID 可查询；Agent session 退出不清除记录。
- `wait` 使用事件/轮询封装提供有限时长进展，返回当前状态，不要求 Agent 自写轮询循环。
- cancel 应传播至本地进程组或 compute job，并确认终止；不能只更改本地状态。
- 重启后扫描 Job 状态和实际子进程/compute 状态，明确标记仍在运行、失败或可恢复。只有底层有可验证断点时才提供 resume。Reward 续跑必须绑定完全相同的 candidate/structure/target/site/V4/protocol/calculator hash。
- 远程 worker 不能执行 Agent 提交的任意 argv。Lab JobService 校验操作注册表和 payload 后，生成受限计算请求。

## V4 的授权边界

仅隐藏 `evaluation complete` 不算访问控制。实现边界必须覆盖运行身份与调用链：

- 新 campaign launcher 固定 V4 合同、hash 和 site；新 evaluation 不接受 model/threshold/ruleset override。
- 可信 Lab evaluator 持有配置读取及 Evaluation 写权限；Agent 只调用 `evaluate` 请求，并不能手工构造 verdict 或调用 evaluation completion API。
- 新 DSH/Codex 工作区不能写 Reward 规则、target 科学配置、可信 Lab 源码或已有正式 journal。候选、草稿、笔记写入通过受限 Lab API 和 scratch。
- 任意 shell/Python 不能获得可信 executor 的高权限凭证或任意命令 compute API。验证必须实际尝试改配置、伪造 verdict、调用任意 argv 并确认被拒，而不仅检查提示词。
- 旧 scientific fixtures 可以用于测试 V4 语义；旧 Campaign 不由新 Lab 读取或续跑。

如果当前同用户 DSH 环境无法强制这些 OS/容器边界，则实现独立 Lab evaluator 服务/受限 launcher 前不得宣称“Agent 无法修改规则”已验收。可先完成对象、Job、CLI 和确定的 API 保护，同时将 sandbox 端到端测试设为明确阶段阻塞条件。

## 分阶段交付与 Git 约定

开始状态：用户确认仓库干净，分支 `main`，HEAD `89d4246`（工具重构存档）。开始前确认本机 HEAD/status 与该状态一致；若用户已前移则以实际新状态审阅。

1. **计划文档**：本文件固定对象、状态、Job、安全合同和验收矩阵。单独提交。
2. **对象层**：Candidate/Structure/Prediction/Measurement/CandidateSet 类型、schema-2 事件和新 Campaign 初始化；旧 journal 明确拒绝打开；新增有实质语义的测试。提交。
3. **结果与注册表**：统一 ToolOutcome/schema、零候选语义、自动生成结果登记、显式方法能力/参数 JSON schema 和 help；提交。
4. **动作 CLI**：实现六个科研动作及 import/show/tools/experiment/job 命令；直接移除旧命令和手动 verdict 子命令，不维护 aliases；提交。
5. **持久 Job 与可信评价**：JobService/幂等/进展/取消/恢复/restart reconciliation；V4 固定和写权限隔离、受限 worker dispatch。危险命令/配置修改的端到端拒绝验证；提交。
6. **端到端收尾**：更新 prompt、README、src 地图，修复 site 错配热点、区分 target/site 历史，V4-only 新 campaign 合同，CLI smoke 与所有必要测试；生成验收报告并提交。

每个提交聚焦一个可解释阶段，提交前运行对应单测与 `git diff --check`。不 amend 用户提交、不重写既有历史、不把用户外部已有改动混进来。科学阈值或评估语义如需变化，应暂停该改动并向用户提出，不以工程重构名义调整。

## 五项最终验收矩阵

| 验收场景 | 操作 | 必须观察到的结果 |
|---|---|---|
| 1. 生成到评价无需胶水 | 用实际 BoltzGen 或 RFantibody 产物生成 CandidateSet，按 ID 选择批量 V4 evaluate | 不创建/编辑 JSON、不遍历目录、不复制 PDB；Lab 自动登记序列、Structure、parent/origin 和 artifacts；评价只收 candidate/structure IDs |
| 2. 公开起点可追溯 | 用实际公开结构/序列导入；若网络端不可用则用已有公开 PDB fixture，显式记 `source_url/citation` | Candidate 与 Structure 分离、provenance=imported、原始来源可读、规范化产物不覆盖原文件；inspect/改造可直接按 ID 操作 |
| 3. 状态语义准确 | 对正常零产出生成、有效候选生成、工具输入错误、模拟工程错误、V4 科学 fail、未完成/取消各跑一次 | 分别得到 succeeded+empty、succeeded+produced、failed+error、failed+error、succeeded+science fail、cancelled/incomplete；无状态混写 |
| 4. 跨 session Job 恢复 | 提交受控长任务，记录 Job ID，结束提交 session/关闭 CLI 后从新进程查询/wait；测重复请求和 cancel | 持久状态与增量产物可见；同幂等键不重复执行；cancel 终止实际进程/GPU 任务；重启不谎报 running；恢复只对明确支持的计算开放 |
| 5. 科学权限与 V4 不变 | 通过 Agent 权限实际尝试改阈值/target contract/源码、手动 complete verdict、调用 arbitrary argv；运行固定基准候选 | 所有伪造写入与任意命令请求被边界拒绝；V4 hash/阈值不变；Evaluator 输出与既有固定 fixture/协议逐规则一致；旧目录未修改，旧 schema 被明确拒绝，新 campaign 不使用 V2/V3/V5 |

验收报告必须列出每项的证据路径/命令、pass/fail/blocked 和限制。Mock 测试只能验证接口，不可替代真实生成、真实 GPU 评价、跨进程恢复和权限隔离验收。若时间/资源不允许真实完成某项，应明确报告未验收，不得用“测试通过”代替。

## 交付状态

对象、操作注册表、CLI/API、持久 Job、Agent 容器隔离、V4-only 新任务及旧代码清理已完成。旧接口直接删除，相关行为测试按新合同重写。模型适配器保留内部进程状态，Agent-facing execution/production 与正式 Evaluation verdict 分离。实际计算与部署问题修复见验收报告。
