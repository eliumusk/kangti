# Kangti

Kangti 是由 Agent 驱动的 VHH 设计实验室。Agent 决定研究路线；Lab 管理科学工具、对象、来源、固定 V4 评价和持久任务。

当前接口为 **schema 2**。没有旧 CLI 别名或旧 journal 兼容层；旧实验目录原样留档，需要复用时显式导入序列、结构及来源。V2/V3/V5 不参与新任务。

## Agent 怎么工作

```text
Agent（只读代码/正式数据，可写 scratch，可联网）
  ├─ 原生搜索、文件、Python：获取证据和自定义分析
  └─ lab CLI → 本地 socket API → 科研操作 → CPU/GPU 共享工具
                                  │
                          不可变对象 + 事务 journal + Job
```

一个 campaign 固定抗原构建体、site/hotspots 和 V4 合同。session 可以恢复同一任务；不同表位使用独立 campaign，历史查询按 target/site 分开。

启动器在轻量 Docker 中运行 DSH/Codex；模型不放进 Agent 容器，交给宿主科学环境或计算池。Agent 不能写规则、可信实现、正式 journal 或自行提供 verdict。规则只能由用户修改，新任务冻结规则版本；V4 pass 是计算筛选结果，不是湿实验标签。

## 工具菜单

| 科研命令 | 方法/用途 |
|---|---|
| `inspect` | 检查候选和结构；可选 ANARCII 编号 |
| `generate` | `--method mpnn/boltzgen/rfantibody/iggm/germinal` |
| `structure` | `prepare` 规范化、`repack` 等长序列建模、`perturb` 姿态扰动 |
| `predict` | `--method af3/chai/mol1`；结构预测，不给正式 verdict |
| `measure` | `--method esmfold2`；base300M 距离分布派生指标，无结构或原生 ipTM |
| `evaluate` | 唯一正式 V4 入口；固定 AF3 + ipSAE + Rosetta/几何 |

| 配套命令 | 用途 |
|---|---|
| `tools list/show/check` | 能力、参数 schema、可用性说明、实测耗时、环境检查 |
| `show` | 对象、`results` 候选/结构/评价联表、批次筛选排序、靶点经验池及汇总 |
| `import` | 候选、结构和证据来源 |
| `experiment start/note/close` | 假设、观察和结论 |
| `job list/show/wait/wait-many/cancel` | 持久任务、阶段、部分结果和取消 |

方法按问题选择，不要求所有候选依次跑每个模型。生成器输出自动登记；后续传对象 ID，不需要手工拼候选 JSON。

新会话默认 `--feedback discovery`：生成/评价 Job 的结果附带简短的新增与复用说明，以及相对已有通过者的 IMGT CDR 差异。默认 `--format brief` 先显示状态和对象 ID，再显示这些事实；`--format compact` 提供同样反馈的 JSON，`--format json` 保留原始对象。CDR 编号复用已完成测量，不触发隐式推理，不把差异当作新家族或新的 V4 判据。纯任务列表保持紧凑，不重复整批反馈。

受控对照可由启动者使用 `--feedback standard` 保留原有 compact 交互。`--history-scope-file` 可固定允许读取的历史 journal 前缀，避免两组读取彼此新增成果；Agent 不能修改这些配置。相关实现和实验方案见 [批次反馈试验](docs/design/discovery-feedback-pilot-20261107.md)。

BindCraft2 暂时从默认工具菜单隐藏；`tools list --all` 或 `tools show generate.bindcraft2` 可显式查看并调用。它的适配器和历史记录保留。Mol-1 是辅助结构预测器，输出 Prediction 与指标，不产生正式 V4 verdict。

## 启动

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m lab.launch \
  --root runs/my-campaign --target arc-nl --site arc-nl-vhh-exploration \
  --task /absolute/path/task.md --harness dsh --model qwen3.8-flash \
  --timeout-seconds 7200
```

`--init-only` 只创建新任务，不启动 Agent；`--dry-run` 输出运行配置。已有 schema-2 campaign 可以继续启动。默认启动器通过 Docker 隔离 Agent，可信维护人员可以在宿主直接调用 CLI。

公共研究指南使用 [prompt.md](docs/prompts/prompt.md)，两份按需手册位于 [skills](docs/prompts/skills)。DSH 启动时将技能复制到会话专属目录并只读挂载，记录内容哈希；模型通过原生 `skill` 工具按需加载。完整提示词和技能版本随每个 launch 保存。

多靶点多轮运行由 `scripts/skill_exploration.py` 管理：输入已实测通过的 GPU 清单，启动共享池和每靶点三轮会话；所有轮次共同遵守启动间隔。后台保留资源/队列观测和逐轮结果，结束后排空计算池并停止本次 worker。运行不自动证明提示词或错峰提高收益，需结合候选和观测记录评估。

默认 `--history-mode shared` 在每次启动时汇集同靶点已结束的 schema-2 科研 campaign 的事实，给 Agent 提供简短事实样例；`lab show history` 可查询完整候选、结构、评价、失败原因和属性。经验池从原始 journal 重建，不做 AI 总结。不同 site 和评价合同分别标注，可用 `--site` 筛选。其他 campaign 的事实固定在本轮启动时的 journal 边界，正在运行的 campaign 延后到后续会话接入；当前 campaign 的事实实时可见。

`--history-root` 可由启动者指定经验来源目录；默认查找项目 `runs/`，项目外的自定义 campaign 默认查找其父目录。查找覆盖所选目录及三层子目录（包括 `fleet/target/campaign`），跳过科学产物目录；更深的自定义布局需指定相应来源根目录。普通批量与多轮探索也默认共享；专门的独立冷启动/模型对照使用 `--history-mode isolated`，批量脚本在 manifest 设置 `history_mode: "isolated"`，仍保留同一 campaign 自己此前的记录。旧 schema 不自动接入，需要显式导入历史输入。

计算池可用 `--compute-endpoint`、`--compute-token-file`、`--resident-models mol1,chai,esmfold2` 连接；worker 凭证只进入可信服务，不进入 Agent 容器。

在 campaign 中：

```bash
.bin/lab tools list
.bin/lab show target
.bin/lab experiment start --hypothesis "测试指定 CDR 位点的局部变化"
.bin/lab generate --method mpnn --experiment <exp> --source seed --positions 95-110 --count 4
.bin/lab job wait <job> --timeout 30
.bin/lab structure repack --experiment <exp> --input <set> --source seed
.bin/lab evaluate --experiment <exp> --input <set>
.bin/lab show evaluation --verdict fail --failed-rule ipsae
.bin/lab show candidate_set <set> --members --sort-by metrics.score --descending --limit 4
.bin/lab show results <set> --failed-rule ipsae --sort-by metrics.ipsae --descending
.bin/lab show history --verdict pass --limit 10
.bin/lab show journal <campaign-id>
.bin/lab import --kind history --campaign <campaign-id> --object <structure-id> --experiment <exp>
```

`show results` 联合展示序列、来源/父代、等长序列的实际替换位置、结构、V4 指标、辅助预测和缺失测量的根因。工具只整理事实；选择父代、解释结果和设计下一步由 Agent 决定。经验池导入只复用输入与来源，必须在当前 campaign 重新评价，不复制旧 verdict。

参数中 `<exp>`、`<job>`、`<set>` 替换为返回的实际 ID。长任务默认立即返回 Job；重复同请求复用任务。`--new-attempt` 创建新 Job，但 `evaluate` 仍复用已完成的固定条件评价与预测，不能用它构造独立重复测量。`wait` 最长等待 60 秒并返回当前状态；session 结束不抹掉任务。

`evaluate` 中的 AF3 只接收抗原、抗体序列和冻结的预测条件，设计坐标不作为初始姿态。相同序列的不同设计姿态共享一份 Prediction；设计坐标用于单独计算 `sc_rmsd`。`repack` 在固定源主链上构建等长序列的侧链，返回待评价的设计结构。`lab tools show evaluate` 和 `lab tools show structure repack` 可查询完整机制。

评价采用两级复用：完整命中返回 `[CACHE HIT]`；同序列其他姿态返回 `[SHARED PREDICTION]` 和 `prediction_reused_from`。缓存按实际序列/MSA、种子、模型权重及预测配置校验，并对并发请求加锁。编号、ipSAE 和预测几何也复用，各设计仍分别计算自洽性。复用不代表新的独立重复实验，也不能用于估计预测方差。

`show results` 返回 `{summary, matching_rows, rows}`；汇总先过滤后计数，不受分页影响。每行分为 `design_input`、`model_prediction` 和 `design_vs_prediction_consistency`，同时保留供筛选的 `metrics`。汇总区分通过评价记录、通过结构、唯一序列与来源链上的父骨架数；父骨架数不等于结合模式数。行中的 `evaluation_reused` 表示最近一次已记录请求是否复用了该评价，查询本身不执行计算。

`show summary/history` 返回事实摘要，并提供 `journal_command` 追溯对应研究日志。`show journal <campaign-id>` 单独读取该 campaign 的假设、笔记和结论，标明是前人的解释；默认每页 20 条，沿用 `--offset/--limit`，返回 `next_offset`。它只读取当前 campaign 或本轮授权的历史前缀。启动材料从所有授权来源提取统计与最近的成功、失败、未完成评价示例，不携带解释全文，也不把这些示例当作最佳候选或独立家族。相同会话连续至少三次执行同一命令且无实质状态变化时，返回 `[LOOP WARNING]`；心跳和缓存访问记录不算科学进展。

## 对象与状态

- Candidate 表示唯一序列；不同姿态是不同 Structure，不增加独立序列数。
- CandidateSet 记录一次生成/导入及成员来源；Prediction、Measurement、Evaluation 分开保存。
- 正式 Evaluation 指定候选、原始提交结构和冻结合同；预测结构不能冒充原始设计。
- 复制、格式转换、链名/编号变更和整体旋转平移不会把同一候选的预测变成设计；prepare/import 保留预测身份，旧误标结构在评价前也会被拦截。预测可以作为新序列设计的起点，父结构关系保留，新序列仍需正式评价。任意来源不明的外部坐标无法仅凭文件内容证明其生成历史；已知来源检查不等于这种保证。
- execution 表示计算状态；production 表示 produced/empty/partial；科学 pass/fail/incomplete 仅在 Evaluation 中。
- journal 每行是一笔带校验链的原子事务，跨线程/进程锁定并 fsync；大产物按内容哈希存储，不覆盖源文件。
- 任务恢复会识别失联进程并保留部分结果，不把遗留 running 当成仍在计算。计算池保存队列和租约，控制器重启后 worker 可继续提交原任务结果。

## 目录与验证

`src/lab/` 是对象、CLI/API、任务和启动器；`src/biology/` 是科学计算；`src/compute/` 是共享 worker；`targets/`、`calibration/`、`assets/` 保存输入、校准和环境。实验事实在 `runs/<campaign>/journal.jsonl`、`inputs/contract.json`、`artifacts/`、`jobs/`。

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```

项目约束见 [AGENTS.md](AGENTS.md)，实现地图见 [src/README.md](src/README.md)，设计与验收合同见 [实施计划](docs/design/agent-lab-implementation-plan-20261106.md)，真实运行与权限验证见 [验收报告](docs/reports/agent-lab-acceptance-20261106.md)。

新会话默认简短事实反馈；完整对象用 `--format json`，结构化反馈用 `--format compact`，任务表用 `--format table`。`lab job wait-many <job1> <job2> --mode any --timeout 600` 将多任务等待放在客户端，返回 cursor 支持下一次只看变化。新任务的 seed 已自动登记，其 structure ID 在 `show summary/target` 中。通用 worker 是当前默认配置，常驻模型仅在有持续调用证据时启用。
