# Agent 工具调查（2026-11-06）

**用户补充的现行决策（2026-11-06）：V4 是唯一现行 Reward。V5 已放弃，原因是每个抗体约需 40 分钟，增益不明显；V4 在分钟级耗时下已有较好效果。V2/V3 已完全弃用。** 下文的旧 ruleset 数量、V5 入口和历史实测属于代码/历史遗留调查，不代表仍在使用，也不代表新工具体系应该继续支持这些版本。

调查对象是 Kangti 启动的科研 Agent，依据当前工作树，而非仅依据 Git 已提交版本。时间按北京时间。核对了 CLI、启动器、提示词、工具实现、计算池实现、环境路径、历史 journal 和选定的原始产物；未启动新的模型推理或实验。

**结论：当前有 26 个 `lab` 顶层命令，展开子命令后有 33 个操作入口。其中 16 个是科学工具，4 个是只读证据投影，6 个顶层命令管理实验。** DSH/Codex 底座还提供执行命令、文件操作等通用能力，不能将 Agent 的全部权限理解为这 26 个命令。

## 1. 实际调用路径

`Agent → 底座执行命令工具 → campaign/.bin/lab → lab.cli → ToolService / EvaluationService → 科学计算 → journal + artifacts`。

- 启动器生成 `campaign/.bin/lab`，固定使用 biology 环境和当前 campaign 的 `--root`。这是命令行接口，并非给每个科学模型注册一个独立的 LLM function。
- 工具参数和列表可通过 `lab --help`、`lab <命令> --help` 查询。代码里的 `ToolRegistry.describe()` 没有对应的公开 `lab tools list` 命令。
- 普通科学工具通过 `ToolService` 记录 `tool_started` / `tool_completed`。正式评估通过 `EvaluationService` 写评估记录。V5 评估直接调用多模型面板，不一定为每个内部模型生成独立 ToolRun。
- 科学工具通常返回 JSON 状态、摘要和产物路径。需要读取对应 `result.json`、`designs.json`、预测结构、metrics CSV 和日志才能解释完整结果。
- 候选生成不自动注册，不自动成为正式 pass。应继续 `candidate register`，再 `evaluation run`。

依据：[启动器](/data/fenyiliu/kangti/src/lab/launch.py)、[CLI](/data/fenyiliu/kangti/src/lab/cli.py)、[工具执行记录](/data/fenyiliu/kangti/src/lab/tools/service.py)、[评估编排](/data/fenyiliu/kangti/src/lab/evaluation.py)。

## 2. 八个基础科学工具

下列命令均可附加 `--experiment <id>` 关联实验。路径通常要求位于当前 campaign 内。

| 命令 | 实际能力与主要输入 | 输出、边界与资源 |
|---|---|---|
| `inspect` | `--structure <PDB>`，提取各链序列 | 返回 `chain_sequences`；CPU；不等于完整结构有效性检查 |
| `number` | `--sequence <VHH>`，ANARCII 编号检查 | 详细结果在 `result.json`；CPU，独立 numbering 环境 |
| `sample` | 固定骨架上的 ProteinMPNN 序列采样；`--source` 可选，默认靶点 seed；`--positions` 默认 `all`；`--count` 默认 8，范围 1–64；`--temperature` 默认 0.2，实际要求 `(0,1]`；支持随机种子 | 固定 A 链，设计 B 链选定位置；输出 `sequences.json`、序列、突变、负对数似然和去重数；**当前实现使用 CPU**；不直接输出完成注册的候选 |
| `design` | 将给定序列放到骨架上，用 PyRosetta 做突变及 6 Å 邻域侧链 repack；`--sequence` 或批量 `--input` 二选一；可给 `--source` | 输出 PDB、突变及局部能量；CPU；**新序列必须与源 B 链等长**，不能用来增删 CDR 长度；不是从头设计器 |
| `predict` | `--sequence` 可重复，调用 fresh AF3；靶点及预测协议来自当前 campaign 的 target 配置 | 预测结构、原生置信度、ranking、原始文件；需要 GPU；批量入口按配置 GPU 数分片；不运行完整 Reward、不写正式 verdict |
| `perturb` | `--source <A/B PDB>`；`--mode twist\|tilt`；`--count` 默认 16，范围 1–256；`--angle-max` 默认 30°，范围 `(0,180]` | 刚体旋转 B 链生成姿态变体，返回 PDB 和位移信息；CPU；**序列不变**，不能增加独立序列数 |
| `reward` | `--candidates <JSON>` 运行固定 AF3 + Rosetta 测量；`--output` 可指定旧输出目录续跑 | 输出逐候选 verdict、失败规则、pending 等；AF3 阶段用 GPU，编号和几何等用 CPU；这是科学 ToolRun，**不会自动创建正式 Evaluation**；V5 自动路由在 `evaluation run`，不在这里 |
| `doctor` | 检查固定环境：ProteinMPNN 安装、PyRosetta 版本、ANARCII 模型、AF3/JAX GPU 可用性 | 返回 ready 或报错及日志；会进行环境初始化，但不设计候选；**不覆盖全部生成器及 V5 五模型** |

源码：[科学适配器](/data/fenyiliu/kangti/src/lab/tools/science.py)、[具体操作](/data/fenyiliu/kangti/src/biology/operations.py)、[ProteinMPNN](/data/fenyiliu/kangti/src/biology/mpnn.py)、[repack](/data/fenyiliu/kangti/src/biology/repack.py)。

## 3. 五个候选生成器

这些工具均需要 GPU。正常产物包括候选序列、规范化 A/B PDB、生成器自身的分数和来源信息。生成器内部 accepted 与项目 Reward pass 是不同结果。

| 命令 | 方法与输入 | 可控参数及关键限制 |
|---|---|---|
| `boltzgen` | BoltzGen 从固定抗原和 VHH scaffold 生成骨架及结合姿态 | `--num-designs` 默认 16，1–256；`--budget` 默认 8，1–num-designs；`--scaffold` 默认 `7eow`。当前可选 `7eow`、`7xl0`、`8coh`、`8z8v`、`gontivimab`、`isecarosmab`、`sonelokimab`。有 metrics CSV；此封装没有 `--hotspots` 参数，生成 YAML 只显式选择 target A 链与 scaffold |
| `rfantibody` | RFdiffusion 骨架 → ProteinMPNN CDR 序列 → RF2 refold；使用固定纳米抗体 framework | `--num-designs` 默认 16，1–128；`--seqs-per-struct` 默认 4，1–8；`--loops` 默认 `H1:7,H2:6,H3:5-13`；热点来自当前 site |
| `iggm` | 将 target 配置里的 seed binder CDR 掩码，联合生成结构和序列 | `--num-samples` 默认 8，1–32；`--temperature` 默认 1.0，0.1–1.5；`--region cdr3\|cdr-all`，默认 cdr3；依赖 seed sequence、对应 CDR 位点及热点；没有直接传任意父代序列的 CLI 参数 |
| `germinal` | AF2 风格梯度设计、AbLang 引导、AbMPNN 重设计、Chai 评分 | `--trajectories` 默认 8，1–64；`--passing-designs` 默认 2；返回内部接受设计及部分 near-miss 重设计候选；近期有“无可用候选”记录 |
| `bindcraft2` | VHH 模式的梯度设计，AF2 complex + ProteinMPNN + annealing；固定开启 forced targeting | `--final-designs` 默认 2，1–20；`--max-trajectories` 默认 40，1–200；`--hotspots` 可覆盖；只将 ACCEPTED 设计转成正式候选格式，另留 CSV；**零 accepted 仍可返回 completed** |

BoltzGen、RFantibody、IgGM、Germinal 的适配器在无可用候选时会返回 failed；BindCraft2 明确允许正常完成但零候选。因此不同工具的 completed/failed 不能直接拿来比较科学产出。

生成器默认超时大多为 7,200 秒；BindCraft2 为 7,500 秒。这是执行上限，不是耗时预测；外层 Agent 任务可以更早超时。并行设置由计算环境管理，BindCraft2 还支持 `KANGTI_BINDCRAFT_PROCESSES` 和 `KANGTI_BINDCRAFT_WORKERS_PER_GPU`。

这些封装直接依赖 `targets/<target>/target.pdb` 等资源。当前 207 个 target 配置中，`pdl1` 目录没有这个固定名称的文件；不能仅凭有 target.json 就推断所有生成器能用于该 target。此处只核对路径，不将其他文件是否可替代视为已经解决。

源码：[生成器目录](/data/fenyiliu/kangti/src/lab/tools)。

## 4. 三个显式第二意见工具

AF3 单独预测已包含在前面的 `predict` 中。以下三个入口均接受 `--structure <campaign 内 A/B PDB>`，各自记录 ToolRun，不修改正式评估 verdict。

| 命令 | 实际执行与输出 | 限制 |
|---|---|---|
| `chai` | 从 A/B 序列重新运行 Chai-1，选择最高 aggregate score；输出 PDB、aggregate score、整体/各链 pLDDT、PAE、跨链接触等 | 可给 `--seed`，默认 0；此独立入口使用 3 次 trunk recycle、200 diffusion steps；不能与 V5 内部 Chai 协议直接混同 |
| `mol1` | 从序列与冻结的 target MSA 重新预测 Mol-1；输出 PDB、原生置信度、ipSAE、pDockQ2、模型/权重/产物来源 | `--seed` 默认 0；明确要求已登记的 target MSA；当前所有 207 个 target 配置均有 `target_msa` 条目，但本调查未逐个核验内容与哈希 |
| `esmfold2` | **实际加载 `ESMFold2-base300M`，从 distogram 推导跨链接触概率和距离指标**；返回 `interface_contacts_p50`、界面残基数、跨链最小/平均距离、`contact_tm_inter`、链内对应指标 | 当前实现不输出新结构，适配器返回的 `prediction` 为 null；**不返回原生 pTM、ipTM、pLDDT 或 PAE**。`contact_tm_inter` 是代码自行定义的距离函数，不能当 ipTM 使用 |

**ESMFold2 的说明明显滞后。** `src/lab/tools/esmfold2.py` 仍有 Fast/6B、ESMscore、pTM/ipTM/pLDDT/PAE 的描述，但当前 `src/compute/esmfold2_resident.py` 的执行路径和实际产物均为 base300M distogram-derived 输出。调查已同时核对源代码与最新成功运行的 result.json。

源码：[Chai](/data/fenyiliu/kangti/src/compute/chai_resident.py)、[Mol-1](/data/fenyiliu/kangti/src/compute/mol1_resident.py)、[ESMFold2 当前实现](/data/fenyiliu/kangti/src/compute/esmfold2_resident.py)。

## 5. 正式评估及内部模型

正式入口是 `lab evaluation run --experiment <id> --candidate <id> [--candidate ...]`。默认复用已有完成/待处理评估；`--reevaluate` 请求新一轮评估。V2/V4 批量按 GPU 数分片，旧 Reward 产物支持自动续跑；输出不完整时保留相应状态。

| target 的 ruleset | 执行路径 | 当前配置数量 |
|---|---|---:|
| `v2` | 固定 AF3 + ipSAE + Rosetta/几何 + V2 规则 | 195 |
| `v4` | 同一主测量链，使用 V4 规则，并按配置应用靶点锚定卡 | 11 |
| `v5` | 多模型 ensemble：AF3、Protenix、Boltz-2、Chai-1、Mol-1；每模型 5 seed，每候选 25 份代表结构 | 1：`isg15-v5` |

V4 target 为 `arc-nl`、`bcma`、`cfl1`、`her2-d4-fragment`、`isg15`、`gsn`、`klrk1`、`hla-e`、`cep164-ntd`、`dcx`、`cxcl13`。代码对缺失 `reward_ruleset` 的配置默认使用 V2；“V4 是所有任务默认版本”不符合当前配置。

V5 明确标记为 experimental shadow，可返回 pass/fail/review/incomplete。它已在固定小面板完成 4 候选 × 5 模型 × 5 seed = 100 份测量，errors 为空，4 个候选全部 fail；这证明链路有真实执行证据，不证明阈值已经校准或优于 V4。

**Protenix 和 Boltz-2 没有直接的 `lab protenix` / `lab boltz2` 命令。** 它们通过 V5 evaluator 内部调用。`boltzgen` 与 `boltz2` 也不是同一个入口。`scripts/reward_v5_panel.py`、`scripts/reward_v5_screen.py`、`src/biology/v5_prefilter.py` 属于面板/辅助脚本，没有注册为独立 lab 科学命令。`reward_v4_zcx.json` 是专家配置来源，不是 `load_context` 可直接选择的第四个 ruleset。

依据：[评估路由](/data/fenyiliu/kangti/src/lab/v5_reward_evaluator.py)、[五模型适配](/data/fenyiliu/kangti/src/biology/v5_predict.py)、[配置选择](/data/fenyiliu/kangti/src/settings.py)、[V5 面板原始汇总](/data/fenyiliu/kangti/runs/20261103-reward-v5-pilot-isg15-001/summary.json)。

## 6. 四个只读证据工具

| 命令 | 用途 | 主要参数/边界 |
|---|---|---|
| `audit` | 重建 freshness、多样性、有效独立数和打磨度等审计视图 | `--also`、`--history-root`、`--portfolio`；读取已有 journal，不跑新预测 |
| `peers` | 读取其他 campaign 的认领与结论 | `--also`；是文件投影，不会向其他 Agent 发消息 |
| `priors` | 汇总某个靶点的历史经验、成功路线和失败路线 | `--target` 必填；`--history-root`、`--render`；正常启动可自动注入，cold-start 不注入 |
| `verify` | 将既有评估中的 AF3、physical、epitope 三类指标合成为 binding evidence 和 strong/medium/weak/insufficient | `--candidate`；不调用另一模型、不更改 verdict；**目前不能正确消费 V5 ensemble checks** |

已对一个真实完成的 V5 评估只读调用 `verify_candidate`：返回 `binding_evidence=null`、`band=insufficient`，三个 family 分数均为空。原因是它只读取 `checks[*].value`，而 V5 写的是 ensemble/model 汇总。这是接口不兼容，不能把该输出解释为补充预测否定了候选。

依据：[verify](/data/fenyiliu/kangti/src/lab/verify.py)、[audit](/data/fenyiliu/kangti/src/lab/audit.py)、[priors](/data/fenyiliu/kangti/src/lab/priors.py)。

## 7. 六个实验管理命令

| 顶层命令 | 子操作 | 实际作用 |
|---|---|---|
| `init` | 无 | 初始化 target/site、metadata/context 和 experiment/test 类型 |
| `status` | 无 | 从 journal 重放 campaign 状态 |
| `experiment` | `start` / `show` / `list` / `close` | 登记假设、恢复现场、查询、记录结论或 abandoned |
| `candidate` | `register` / `list` | 输入 JSON 数组；字段包括 sequence、structure_file、可选 id/parent_ids/origin；冻结结构及哈希 |
| `evaluation` | `request` / `complete` / `list` / `run` | 请求、手动回填、查询或真正执行评估 |
| `observation` | `add` | 记录决策、解释及证据路径 |

两个真实边界值得注意：

1. `candidate register` 负责记录和冻结文件，接受 PDB/CIF/mmCIF 后缀；不等于所有下游工具都接受这些格式，也不等于已经通过完整结构合同检查。科学调用仍应遵守 A 为 target、B 为 binder、序列匹配及完整骨架等要求。
2. **`evaluation complete` 仍直接暴露，可由调用者提供 verdict/checks/artifacts。** 提示词要求正式评分只走 `evaluation run`，但当前 CLI 没有把手动回填入口从 Agent 可调用命令中移除。其存在与“只有固定 evaluator 能写 verdict”的强隔离是两回事。

依据：[CLI](/data/fenyiliu/kangti/src/lab/cli.py)、[登记与回填实现](/data/fenyiliu/kangti/src/lab/lab.py)、[结构冻结](/data/fenyiliu/kangti/src/lab/workspace.py)。

## 8. Agent 底座的通用工具

项目近期真实启动记录使用 DSH。`kangti-dsh` profile 加载 `@deepseek-ai/dsh-base` 和 `@deepseek-ai/dsh-headless`，配置为 `danger-full-access`。从底座插件及注册源码确认以下能力：

| 类别 | 底座工具/能力 |
|---|---|
| 运行代码及命令 | `bash`、`working_directory`；因此也能写 Python、调用外部程序 |
| 文件读写与搜索 | `read`、`read_image`、`write`、`edit`、`glob`、`grep` |
| 后台任务 | `job_list`、`job_output`、`job_kill` |
| 网络 | `web_search`、`web_fetch` 插件；搜索使用单独的 provider/凭证配置，本调查未验证在线搜索成功 |
| 组织工作 | `todo_write`、`create_goal`、`get_goal`、`update_goal`、skill 与 workflow 插件 |
| 子 Agent | profile 底座加载 `subagent`、`subagent_fork`、子 Agent 列表/控制插件，以及 `interrupt_agent`、`send_message` 等 |

**项目 README 的“不启动子智能体”是架构约定，不是 DSH profile 已移除子 Agent 工具的证据。** 当前 profile 没有相应禁用项。这里报告的是配置与注册能力，未通过新启动 Agent 验证每个底座工具的运行情况，也未在本调查中调用它们。

Codex 分支由启动器开启命令执行，配置 `web_search=live` 和全文件访问。它没有把底座限制为只能执行 lab。项目提示词要求“所有科学调用用 lab”目前主要通过指令约束实现。

依据：[本机 profile](/home/fenyi/.dsh/profiles/kangti-dsh/cordis.patch.yml)、[profile bundle 声明](/home/fenyi/.dsh/profiles/kangti-dsh/package.json)、[DSH base 插件清单](/home/fenyi/.nvm/versions/node/v22.23.2/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-base/cordis.patch.yml)、[项目启动器](/data/fenyiliu/kangti/src/lab/launch.py)。

## 9. 当前运行条件与实测成本

本次只检查资源存在性，没有重新读取全部大权重的哈希或重新推理。八个扩展科学适配器的主要环境/源码/模型路径均存在；AF3、biology、numbering、Mol-1、Protenix、Boltz 的解释器路径也存在。这样的检查不能代替模型真正执行。

本机查询可见 8 张 RTX 4090，每张显存占用约 1 MiB；未发现本机运行中的 `compute.controller`、`compute.worker`、`lab.launch`。最近两个 global 运行记录的计算池地址 `127.0.0.1:47652` 和 `:47653` 均拒绝连接。因此不能假定旧池仍在服务；未配置池时工具走本机 GPU 锁，配置了不可用池则需要处理连接失败。

| 工具 | 已有基准中的普通执行 | 已有基准中的常驻/批处理执行 |
|---|---:|---:|
| Mol-1 | 约 96–104 秒/次 | 完成初始化后约 15 秒/次 |
| ESMFold2 | 后续普通进程约 27 秒/次 | 完成初始化后约 1.7–1.8 秒/次 |
| Chai | 约 69–79 秒/次 | 完成初始化后约 38–42 秒/次 |
| AF3 | 约 34–40 秒/单条调用 | 6 条合批约 74 秒，平均约 12.3 秒/条 |
| BindCraft2 | 小批基准单 worker 约 579 秒 | 两 GPU 约 439 秒；同卡双 worker 约 819 秒 |

这些是固定输入和既有运行条件下的历史数据，不是所有靶点的时延保证，也不是新增推理测得的数据。特别是 BindCraft2 的这些基准完成记录并未产出 accepted 候选。

依据：[基准汇总](/data/fenyiliu/kangti/runs/20261105-gpu-pool-benchmark-001/summary.json)、[工具级调度](/data/fenyiliu/kangti/src/step.py)、[计算池客户端](/data/fenyiliu/kangti/src/compute/client.py)。

## 10. 必须以更新证据修正的现状

- **RFantibody 已有晚于失败交接文档的成功记录。** node006 上的 `rfantibody-smoke-r2` 曾在 ProteinMPNN 阶段报 OSError，随后缺少 `2_proteinmpnn.qv`；但北京时间 11 月 5 日 20:55 左右，node005 上的 global smoke 已完成三阶段流程，生成 32 个候选。已核对 32 个结构文件都存在、A/B 链与 binder 序列全部匹配。可确认该成功环境跑通，不能据此宣布 node006 的故障根因已修复。
- **BindCraft2 工程完成不等于有候选。** 最新完成基准为 4 条 trajectories、0 accepted；其正常返回 completed 符合实现。
- **Germinal 有历史候选产出，但近期没有新成功证据。** 调查样本中最后完成记录产生 5 个设计；最新失败记录为“produced no candidate-ready designs”。
- **ESMFold2 文案与输出不一致；`verify` 对 V5 不兼容。** 应优先纠正对输出的解释，再讨论是否扩大使用。
- **旧 README 的“19 个平面命令”已经不完整。** 当前科学工具加投影为 20 个，再加 6 个实验管理顶层命令，合计 26 个；新增 Mol-1 和 V5 路径需要以代码为准。
- journal 中尚未闭合的 `running` 是记录状态；本次未发现对应本机服务运行，不能把这些历史状态直接理解成仍在计算。

RFantibody 成功证据：[designs.json](/data/fenyiliu/kangti/runs/20261105-agent-global-smoke-001/pooled/artifacts/rfantibody/run-069caef41e56/designs.json)、[step.json](/data/fenyiliu/kangti/runs/20261105-agent-global-smoke-001/pooled/artifacts/rfantibody/run-069caef41e56/step.json)。

ESMFold2 真实输出：[result.json](/data/fenyiliu/kangti/runs/20261105-agent-global-concurrent4-001/agents/agent-003/artifacts/esmfold2/run-8943f3551b6b/result.json)。

## 11. 验证范围

运行 `lab --help` 并从 argparse 检查得到 26 个顶层/33 个叶操作。读取 `runs/` 下非 archive、目录深度至三层的 205 个 campaign 的 journal，无 JSON 解析错误；包含正式实验和测试，也包含旧版本记录，因此不将工具完成比例解释为科学通过率。

运行现有六组测试：`test_lab_cli`、`test_lab_tools`、`test_lab_mol1`、`test_esmfold2_tool`、`test_v5_lab`、`test_lab_launch`，**47 项通过**。这些测试验证接口、封装与路由，不代表本次逐一执行了模型推理。

本次只新增调查报告，没有修改科学实现、阈值、实验记录或现有配置。以下历史计数来自调查时的 journal 快照。

## 12. 历史调用证据

| 当前工具 | completed | failed | 未闭合 running | 最近完成记录（北京时间） |
|---|---:|---:|---:|---|
| `inspect` | 261 | 17 | 0 | 11-05 22:03 |
| `number` | 183 | 36 | 0 | 11-05 17:43 |
| `sample` | 366 | 25 | 0 | 11-05 22:27 |
| `design` | 344 | 119 | 1 | 11-05 22:29 |
| `predict` | 284 | 0 | 0 | 11-05 22:21 |
| `perturb` | 87 | 5 | 0 | 11-05 22:19 |
| `reward` | 3041 | 423 | 37 | 11-05 22:28 |
| `doctor` | 86 | 5 | 0 | 11-05 18:35 |
| `boltzgen` | 103 | 5 | 9 | 11-05 22:27 |
| `rfantibody` | 55 | 6 | 20 | 11-05 20:55 |
| `iggm` | 33 | 2 | 0 | 11-05 22:27 |
| `germinal` | 2 | 6 | 8 | 10-25 05:39 |
| `bindcraft2` | 4 | 3 | 6 | 11-05 15:08 |
| `chai` | 37 | 10 | 2 | 11-05 14:10 |
| `mol1` | 35 | 3 | 2 | 11-05 15:17 |
| `esmfold2` | 449 | 58 | 2 | 11-05 22:29 |

completed 表示工具调用完成；reward 的 completed 可能包含 fail/incomplete 候选；BindCraft2 的 completed 可能没有任何 accepted。未闭合 running 可能来自外层超时或中断。计数包含测试及不同代码时期，不能用于直接计算当前可靠性或科学通过率。旧版 `builtin-science` 另有 946 completed、2 failed、9 running，未合并进当前平面工具计数。

| 工具 | 最近成功证据所在 campaign | 候选产出/说明 |
|---|---|---|
| `boltzgen` | [20261105-agent-global-concurrent4-001/agents/agent-003](/data/fenyiliu/kangti/runs/20261105-agent-global-concurrent4-001/agents/agent-003/journal.jsonl) | 16 个生成候选 |
| `rfantibody` | [20261105-agent-global-smoke-001/pooled](/data/fenyiliu/kangti/runs/20261105-agent-global-smoke-001/pooled/journal.jsonl) | 32 个生成候选，结构与序列已核对 |
| `iggm` | [20261105-agent-global-concurrent4-001/agents/agent-002](/data/fenyiliu/kangti/runs/20261105-agent-global-concurrent4-001/agents/agent-002/journal.jsonl) | 16 个生成候选 |
| `germinal` | [20261025-batch-dcx](/data/fenyiliu/kangti/runs/20261025-batch-dcx/journal.jsonl) | 5 个生成候选，较旧记录 |
| `bindcraft2` | [20261105-gpu-pool-benchmark-001/bindcraft2-two-gpu/campaign](/data/fenyiliu/kangti/runs/20261105-gpu-pool-benchmark-001/bindcraft2-two-gpu/campaign/journal.jsonl) | 4 trajectories、0 accepted |
| `chai` | [20261105-gpu-pool-benchmark-001/chai-resident/campaign](/data/fenyiliu/kangti/runs/20261105-gpu-pool-benchmark-001/chai-resident/campaign/journal.jsonl) | 完整预测完成 |
| `mol1` | [20261105-gpu-pool-benchmark-001/mol1-pooled-remote-r5/campaign](/data/fenyiliu/kangti/runs/20261105-gpu-pool-benchmark-001/mol1-pooled-remote-r5/campaign/journal.jsonl) | 完整预测和界面指标完成 |
| `esmfold2` | [20261105-agent-global-concurrent4-001/agents/agent-003](/data/fenyiliu/kangti/runs/20261105-agent-global-concurrent4-001/agents/agent-003/journal.jsonl) | base300M 距离分布派生指标完成 |

## 13. 后续补查：DSH 网络工具是否真的用过

在讨论新工具体系时，进一步读取了本机 DSH 中工作目录匹配 Kangti `runs/` 的 178 个不同会话日志，共 18,200 条原生工具调用，无解析错误。发现 3 次 `web_search`、1 次 `web_fetch`；这项统计针对原生工具事件，不排除 bash 内直接请求网络，不代表已穷尽所有时期/底座的记录。

| Campaign | 调用目的 | 原始结果 |
|---|---|---|
| `20261025-batch-dcx` | 查询 DCX 结构域和抗体表位资料 | HTTP 401，搜索服务认证失败 |
| `20261025-batch-rbp4` | 查询 RBP4 VHH、抗体表位和相关结构 | HTTP 401，搜索服务认证失败 |
| `20261026-fleet-isg15-generator` | 查询 BoltzGen scaffold 与 ISG15 纳米抗体结构 | 搜索成功，返回 PDB/scaffold 等来源链接 |
| `20261025-batch-cdkn2a` | 抓取 RCSB 7OZT 的 FASTA | HTTP 200，取得抗原及纳米抗体序列 |

11 月 2–5 日检查到的近期会话均没有原生 web_search/web_fetch 调用，但请求 header 中有 web_search 定义。DSH 的工具实现也明确说明：即使 provider 不可用，启用的工具仍会暴露，执行时才报错。

搜索配置独立于聊天模型配置；搜索 provider 默认使用 `DEEPSEEK_API_KEY` 及 DeepSeek Messages API，项目聊天模型使用另一个 provider 配置。当前凭证存储含两种用途的凭证，但未重新发出在线请求验证其当前有效性；存有凭证不等于认证一定有效。

因此，“从未用过搜索”不准确；“仅仅因为 prompt 没提”也没有证据支持。已确认部分旧尝试遭遇认证故障；近期未尝试与缺少任务层面的搜索触发场景一致，但后者是解释假设，不能仅凭日志断言因果。项目提示词聚焦本地先验、生成、分诊与 Reward，没有给出外部知识何时能改变设计决策的明确指引。

原始会话目录：[DCX](/home/fenyi/.dsh/sessions/--data-fenyiliu-kangti-runs-20261025-batch-dcx--)、[RBP4](/home/fenyi/.dsh/sessions/--data-fenyiliu-kangti-runs-20261025-batch-rbp4--)、[ISG15](/home/fenyi/.dsh/sessions/--data-fenyiliu-kangti-runs-20261026-fleet-isg15-generator--)、[CDKN2A](/home/fenyi/.dsh/sessions/--data-fenyiliu-kangti-runs-20261025-batch-cdkn2a--)。
