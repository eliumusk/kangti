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
| `predict` | `--model af3/chai/mol1`；结构预测，不给正式 verdict |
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
.bin/lab import --kind history --campaign <campaign-id> --object <structure-id> --experiment <exp>
```

`show results` 联合展示序列、来源/父代、等长序列的实际替换位置、结构、V4 指标、辅助预测和缺失测量的根因。工具只整理事实；选择父代、解释结果和设计下一步由 Agent 决定。经验池导入只复用输入与来源，必须在当前 campaign 重新评价，不复制旧 verdict。

参数中 `<exp>`、`<job>`、`<set>` 替换为返回的实际 ID。长任务默认立即返回 Job；重复同请求复用任务，明确新算用 `--new-attempt`。`wait` 最长等待 60 秒并返回当前状态；session 结束不抹掉任务。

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
