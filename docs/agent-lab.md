# Agent-native harness：Codex 是搜索算法，harness 是实验室

**状态**：v1 已验证；2026-10-22 完成五靶点真实 campaign  
**实现**：`src/lab/`。旧 loop、子智能体和旧 launcher 已归档，当前代码不读取它们的 state。  
**目标**：让 Codex 在可追溯、可恢复、低认知负担的环境里做抗体设计，提高最终有效候选的
通过率；不是提高自动策略的覆盖率或 GPU 利用率。

## 0. 一句话

**Codex 做科学判断，harness 保证事实、动作和记忆不失真。**

程序负责工作区、工具、记录、查询、校验、并发安全；程序不替 agent 选择父代、
不规定先做 near-miss 还是 de novo、不设置探索/利用比例，也不用 barren 规则替它停下。

## 1. 不可妥协的前提

1. **Codex 是绝对核心。** 新架构不启动子智能体驱动器，不把 agent 降级成规则执行器。
   可直接使用 shell、Python 和科学工具；harness 只提供边界和反馈。
2. **GPU 实际上不稀缺。** 不设候选配额、搜索时间预算或“无进展就自动停机”。仍保留
   进程超时、GPU 锁、容器隔离等运行安全措施，但它们不是搜索预算。
3. **优化目标是通过固定门的有效候选，不是候选数量。** 评价 harness 时要看 agent 是否
   做出更好的科学判断，而不是它跑了多少批。
4. **程序编码事实和约束，不编码搜索品味。** 失败样本、near-miss、父代、生成器和姿态
   都是证据；下一步由 agent 根据证据决定。
5. **证据先于摘要。** raw artifact 和 append-only journal 是事实；memory 查询和未来
   的语义索引都是可重建视图。
6. **不为旧 loop 做兼容层。** 旧 run 可被 agent 当只读资料查看，但新代码不读取旧
   state，不模拟旧 round、quota 或 policy 语义。

## 2. 第一性原理

每个 experiment 只回答三个问题：

1. 当前最缺的是什么：新的表位/姿态假设，还是已有姿态上的序列优化？
2. 哪个干预能改变真正的失败轴？
3. 什么观察能证伪当前假设？

因此，harness 的动作面应让 agent 能看清失败画像、选父代、换姿态、调用生成器、写变换、
重新评分并记录结论，而不是规定它只能沿一条策略路线走。

### near-miss 应该放在哪里

程序化的 near-miss 小修小改**不是默认 harness 策略**，而是一个可调用的工具。它在两种情况
下可能很有效：

- evaluation 显示失败集中在局部序列/界面细节，姿态和表位假设仍然可信；
- 有明确的逐规则证据，agent 能说明为什么要改这些位置。

它也可能很糟：如果失败其实来自错误 pose、错误表位或生成器偏差，局部修补只是在同一个坏
盆地里增加相似候选。harness 的正确做法是保留 near-miss 工具和足够的诊断证据，让 agent
自己判断何时用、何时放弃。

## 3. 架构

可编辑全链路图见 [`agent-pipeline.drawio`](agent-pipeline.drawio)，静态预览见
[`agent-pipeline.svg`](agent-pipeline.svg)。下面的文字只补充图里不够展开的职责边界。

```text
                           Codex
             ┌───────────────┼────────────────┐
             │               │                │
        lab CLI          filesystem       science tools
             │               │                │
             ▼               ▼                ▼
        Lab facade       artifacts       ToolRegistry / adapters
             │                                │
       ┌─────┴──────┬──────────────┬──────────┘
       ▼            ▼              ▼
  journal.jsonl   memory       EvaluationService
   (facts)      (projection)    (fixed evaluator)
```

职责边界：

| 层 | 负责 | 不负责 |
|---|---|---|
| Codex | 观察、假设、选择干预、选父代、设计候选、判断何时停止、写结论 | 手工维护底层状态、伪造评分、修改固定 evaluator |
| Lab facade | 记录 experiment/candidate/evaluation/observation/tool run；维护强约束 | 选择搜索方向、自动淘汰探索路线 |
| Journal | append-only 事实流、严格回放、损坏即报错 | 解释业务含义 |
| Memory | 从 journal 重建查询视图，给 Codex 恢复实验所需的结构化信息 | 写入事实、做策略总结、成为第二事实源 |
| Tools | 可插拔科学动作，返回结构化结果和 artifact 路径 | 决定何时调用、替 agent 选候选 |
| Evaluator | 固定 reward、逐规则结果、可复现的 protocol 标识 | 因搜索压力改阈值、补默认值、隐藏失败 |

依赖方向保持单向：`domain` 不依赖磁盘；`journal` 和 `workspace` 不依赖 facade；
`memory` 只读 journal；`lab` 编排写入；`tools` 和 `evaluation` 通过窄接口接入。

容器、挂载、GPU 租约和凭证仍由 launcher/runtime 负责，不进入 `lab` 核心。`lab` 只假设
campaign 工作区可写、工具入口已经可解析；这样换 Docker 配置不会改变事实模型和 agent 接口。

## 4. 领域模型

- **Campaign**：一个目标、一个 site、一个工作区。元数据在 `lab.json` 中固定。
- **Experiment**：一个可陈述假设的工作单元，可包含多批生成、工具调用、评分和观察。
- **Candidate**：序列 + 具体结构、内容哈希、父代和来源。身份由 `sequence + structure SHA`
  决定；结构会复制到 content-addressed artifact，避免源文件被改写后证据漂移。
- **Evaluation**：某个 candidate 在某个固定 protocol 下的一次评分请求/结果。
- **ToolRun**：一次科学工具调用，记录工具、动作、输入、输出摘要和 artifact 路径。
- **Observation**：agent 对证据的解释、结论和下一步判断，可引用 evidence 路径。

Experiment 可以并行，是否并行、先做什么由 agent 决定。程序不把“round”当核心单位。

## 5. 事实模型与目录

```text
<campaign>/
  lab.json                  # campaign 元数据、context、创建时间；初始化后只读
  journal.jsonl             # 唯一 append-only 事实流
  artifacts/
    structures/<sha>.pdb    # 冻结后的候选结构，按内容寻址
    tool-runs/<run-id>/     # 工具原始 stdout/stderr/record
```

不为 experiment/candidate/evaluation 预建目录。它们是 journal 中的逻辑记录；需要原始文件时，
记录保存 workspace-relative artifact 路径。这样不会出现“目录树是状态、journal 又是状态”
的双事实源。

每个 journal 行是一个独立 JSON object：

```json
{
  "schema_version": 1,
  "event_id": "evt-...",
  "type": "candidate_registered",
  "at": "2026-10-21T...",
  "data": {}
}
```

已实现事件：

- `experiment_started`：`{"experiment": {...}}`
- `candidate_registered`：`{"experiment_id": "...", "candidate": {...}}`
- `evaluation_requested`：`{"evaluation": {...}}`
- `evaluation_completed`：`{"evaluation_id": "...", "status": "...", ...}`
- `observation_recorded`：`{"observation": {...}}`
- `experiment_completed`：`{"experiment_id": "...", "status": "...", ...}`
- `tool_started`：`{"tool_run": {...}}`
- `tool_completed`：`{"tool_run_id": "...", "status": "...", ...}`

Campaign 创建信息在 `lab.json`，不另写 `campaign_started` 事件。写入时对文件加排他锁并
`fsync`；回放严格校验 envelope、schema version、重复 event id、重复实体 id、悬空引用和
campaign id。读模型不认识的事件直接报错，不静默跳过。

几个必须区分的状态：

- `evaluation.status = failed` 表示评分流程失败；`verdict` 表示科学结果，例如 pass/fail。
- `experiment.status = abandoned` 表示主动结束，不等于异常。
- `tool_run.status = failed` 表示工具失败；不要把工具错误写成“候选未通过”。

## 6. Memory：第一版简单，演进方向明确

第一版 memory 是 **journal 的纯投影**：

- `CampaignMemory.load()` 从 journal 重建；
- `experiment_detail()` 返回假设、状态、候选、评分、observation 和 tool run；
- CLI 的 `experiment show` 是 agent 恢复现场的主要入口；
- agent 也可以直接读取 `journal.jsonl`、artifact 和旧 run 目录，路径稳定且不需要额外
  “上下文打包”。

这已经比“把全部历史塞进 prompt”更可靠：历史仍在磁盘上，agent 按需读取，而不是每轮
复制。

未来需要更高效检索时，遵守以下规则：

1. **原始证据只写一次。** 派生索引从 journal/artifact 重建，不能反过来成为唯一事实。
2. **稳定 ID 和路径优先。** 先做按 experiment、candidate、parent、failed rule、tool、
   protocol 的精确查询，再考虑 embedding。
3. **记录 rationale。** hypothesis、observation、conclusion 和 evidence 引用必须入
   journal；只有数值指标无法支持后续科学判断。
4. **摘要必须有来源。** 任何自动摘要都要能回到 event id/artifact；摘要可以缓存，但不能
   覆盖事实。
5. **上下文是工作集，不是档案馆。** agent 每轮只加载当前决策需要的证据；memory 的职责
   是让检索便宜，而不是把所有历史塞进 context。

如果 journal 重放变慢，可以增加只读 SQLite/倒排索引作为缓存；只要删除缓存后仍能从
journal 完整恢复，架构就没有变。

## 7. 工具层

工具是独立能力，不是策略算子：

- `ToolRequest(action, payload)` → `ToolResult(status, outputs, artifacts)`；
- `ToolRegistry` 只按名字管理工具；
- `CommandTool` 提供 subprocess 适配器，原始输出落 artifact；
- `ToolService` 在执行前后写 `tool_started/tool_completed`，异常也写失败记录；
- journal 只保存紧凑 summary 和 artifact 路径，stdout/stderr 等大对象留在文件里。

`src/lab/tools/science.py` 把固定科学 CLI 的 `inspect / number / design / sample /
predict / reward / doctor` 接成七个独立原子工具，每个以 `lab <动词>` 直接暴露；
`src/lab/tools/boltzgen.py` 把 pinned BoltzGen 的 `nanobody-anything` 接成 `lab boltzgen`。
生成器只返回候选结构和 metrics，生成结果仍须由 agent 显式注册并交给固定 evaluator；
adapter 不替 agent 选 design、不自动提交 reward。`src/lab/reward_evaluator.py` 只负责把
reward 结果写回 evaluation，不解释或修改判定。工具帮助和必带参数由各命令的 `--help`
提供，不复制进 agent 主提示词；新增工具不能顺带改变搜索策略。

reward 是批量 evaluator：一次 `evaluation run` 会把候选按可用 GPU 数切成独立 shard，
并发调用固定 reward，每个 shard 保留自己的 request、output 和续跑状态，最后按 candidate
id 合并。分片只改变执行并发，不改变阈值、协议或评分语义。

`EvaluationService` 是同步便利层；CLI 的 `evaluation request/complete` 保留异步边界。
异步工具执行可以沿用 `tool_started` 的 running 状态，后续再加队列，不需要改事实模型。

## 8. Evaluator

- reward 固定；agent 可以读实现和结果，不能改阈值。
- evaluation 记录 protocol；不同 protocol 的结果不能默认互比。
- 失败、缺失指标和工具异常都如实记录，不补默认值。
- 对照是 evaluator 的健康检查，不是固定搜索配额。历史通过者复现失败、结构大面积无效
  等情况应作为显眼告警交给 agent。
- harness 不因“无进展”自动停止；只有运行层超时/看门狗可以终止进程，并留下记录。

## 9. 代码结构

```text
src/lab/
  domain.py          纯 dataclass 和状态常量
  journal.py         append-only JSONL、锁、严格回放
  workspace.py       campaign 目录、配置、artifact 路径、结构冻结
  memory.py          journal 投影与查询
  lab.py             面向 agent 的 facade；所有事实写入的唯一入口
  evaluation.py      evaluator protocol + 同步编排
  cli.py             薄命令行入口
  launch.py          真实 Codex 启动器、prompt/console 归档、进程看门狗
  tools/base.py      Tool / ToolRequest / ToolResult / ToolContext
  tools/registry.py  名字注册表
  tools/command.py   subprocess adapter
  tools/science.py   七个科学原子工具（inspect/number/design/sample/predict/reward/doctor）
  tools/boltzgen.py  BoltzGen VHH pose generator adapter
  tools/service.py   工具执行 + ToolRun 记录
  reward_evaluator.py fixed reward -> Evaluation 写回
```

编码约定：

- Python 3.10 兼容（远程节点可能没有 3.11）。
- domain 不读文件、不起进程；facade 才写 journal。
- 一个模块只承担一个变化原因；新科学能力优先加 adapter，不改 facade。
- 所有不确定的输入显式报错，不静默 fallback。
- 不为未来可能用到的功能提前造抽象；memory 索引、异步队列等在真实瓶颈出现后再加。

## 10. Agent 接口

CLI 只暴露高频、可校验的动作，全部是 `lab <命令>` 的平面形式；科学原子与生成器
每个一个动词，参数由各命令的 `--help` 提供：

```bash
lab --root <campaign> init --target cfl1 --site cfl1-vhh-exploration
lab --root <campaign> experiment start --hypothesis "..."
lab --root <campaign> experiment show --id <exp-id>
lab --root <campaign> inspect --structure seed.pdb
lab --root <campaign> sample --source parent.pdb --positions cdr3 --count 32 --experiment <exp-id>
lab --root <campaign> design --input sequences.json --experiment <exp-id>
lab --root <campaign> perturb --source parent.pdb --count 24 --mode twist --experiment <exp-id>
lab --root <campaign> boltzgen --num-designs 16 --budget 8 --experiment <exp-id>
lab --root <campaign> candidate register --experiment <exp-id> --input candidates.json
lab --root <campaign> evaluation run --experiment <exp-id> --candidate <cand-id>
lab --root <campaign> observation add --experiment <exp-id> --text "..."
lab --root <campaign> experiment close --id <exp-id> --conclusion "..."
lab --root <campaign> status
```

工具 adapter 的具体调用入口由 launcher 注入；第一版不把任意 shell 包装成隐藏策略。
agent 需要时可以自己写脚本，但候选必须注册、评分必须走 evaluator、事实必须进 journal。

## 11. Agent prompt 契约

新提示词放在 `prompts/lab.md`，只写稳定原则，不写不断变化的工具参数：

1. Codex 是独立科学家；直接使用文件和工具，不启动子智能体。
2. 每轮围绕当前最重要的不确定性工作：观察 → 假设 → 干预 → 证据 → 更新判断。
3. 区分观察、解释和假设；只报告工具实际产生的指标。
4. 从 `experiment show` 和必要的历史路径恢复上下文，不要求一次读完全部历史。
5. 候选必须可追溯；失败、缺失和工具错误照实记录。
6. near-miss、de novo、换 pose、换生成器都是候选路线，agent 根据失败轴选择。
7. 不因程序没有要求就停止；完成或确认路线无价值时写下结论。
8. 评分协议固定；不通过修改 threshold 或补默认值迎合结果。

提示词的目标是让 agent 做更多科学判断，不是把 harness 变成一套更长的流程表单。

## 12. 验收标准

1. Codex 不看 harness 源码就能完成一次 experiment。
2. 每个结论都能从 journal、candidate、evaluation、tool run 和 artifact 追溯。
3. 每个评分都有 experiment/candidate/protocol；没有池外评分或孤儿记录。
4. 工具失败、评分失败、结构无效和控制异常对 agent 可见。
5. 会话重启后，`experiment show` 足以恢复当前实验状态。
6. near-miss、de novo、局部修复都能被选择，但没有被硬编码为默认路线。
7. 新增一个科学工具只需加 adapter/registry，不改 journal 和 memory 的语义。

## 13. 非目标

- portfolio、bandit、quality-diversity 或三臂策略作为默认架构；
- 搜索时间预算、候选配额、探索比例或 barren 自动裁决；
- 修改 reward 阈值或把 reward 当可调参数；
- 用自动摘要替代原始证据；
- 为旧 `loop` state、旧 round 或旧 driver 做兼容；
- 为了让架构“看起来完整”而提前加入队列、调度器或复杂 UI。

## 14. 当前实现和实测结论

已实现：journal、workspace、memory、facade、evaluation 编排、ToolRun、registry、
command adapter、真实 science/reward adapter、BoltzGen pose generator、Codex launcher、
CLI、GPU reward sharding 和纵向测试。`evaluation run` 默认复用同一
experiment/candidate/protocol 的 completed
或 requested 记录；只有显式 `--reevaluate` 才生成重测，避免续跑时重复 request。

BoltzGen smoke（2026-10-22，`cfl1`，4 designs / budget 2）验证了 GPU lease、完整五步
pipeline、CIF→PDB、目标 A 链/设计 B 链一致性，以及 candidate 注册和 reward 预检。生成
器自身的 `final_designs_metrics_*.csv` 只用于排序和诊断；是否通过由固定 reward 决定。

2026-10-21 的 `arc-nl` campaign 完成第一次端到端验证：127 个候选、145 次工具调用、
54 个通过（53 个 exact-sequence fresh、52 个 fresh CDR3）。全 CDR 重采样分支为 48/101
（47.5%），单步 near-miss 为 4/16（25%）。逐候选新鲜产率与 loop-v1r2 持平，但该轮只
用 GPU 0/1，串行 reward 批次使吞吐低于旧 loop；见
`tasks/archive/legacy-harness-20261022/reports/lab-arc-nl-20261021.md`。

2026-10-22 的五靶点波次（`arc-nl`、`cfl1`、`cep164-ntd`、`rfk`、`lyz`）完成：
457 个注册候选、456 个 journal 终局评估、80 个 pass、74 个 fresh exact-sequence pass。
完整结果与审计口径见 `tasks/reports/lab-five-targets-20261022.md`。最重要的结论不是
“pass 率整体提高”，而是：

- 旧 `loop-v1r2` 并非字面重复提交同一序列，而是把历史 pass 重新计入 headline，并在
  既有 parent/pose basin 内高效采样；arc-nl 的 161 个 pass 中 18 个是历史复用，
  fresh pass 的 CDR3 距离仍然偏窄。
- 新 harness 让 agent 能读到失败轴、选择不同干预并留下负结果；`cfl1` 的 P3c 是本轮
  最明确的新结构发现：相对 P2 的 binder Cα RMSD 3.41 Å，两个独立 CDR3 均 15/15。
  P2 内部仍产生 6 个近邻 pass，说明“找到新 pose”与“pose 内多样性”必须分开审计。
- `cep164-ntd` 的 5 个 fresh pass 来自 4 个 direct parent（最大 40%）；`rfk` 只有 3 个
  fresh pass 且最大 parent family 占 66.7%；`lyz` 作为阴性对照 0 pass，agent 主动
  停止了已证伪的路线，而不是继续迭代噪声。

下一步按价值排序：

1. 暂不继续增加靶点数。先把 parent/pose basin 覆盖、fresh CDR3 距离和重复 evaluation
   做成 journal 的只读 projection，固定进入每次 campaign 的收尾表。
2. `cfl1` 只测试 P2/P3c 之外的真正新姿态或 de novo backbone；不再对 P3c 做近邻 CDR3
   重采样。`arc-nl` 用 CDR3-only 温度折中检验 pass 率与新颖度的 trade-off。
3. 将 launcher 接到现成 Docker 环境；campaign 保持可写，Codex 凭证只读挂载。
4. 等真实查询变慢或 cross-campaign 语义检索成为瓶颈，再加 SQLite/embedding 只读索引；
   异步队列、SFT 导出等都不改变 journal 的事实地位。
