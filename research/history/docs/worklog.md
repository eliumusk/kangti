# 工作日志

日志记录事实和证据，失败记录不删除。日期使用 Asia/Shanghai，程序时间戳使用 UTC。

## 2026-09-29：初版部署

- 代码部署到 `/data/fenyiliu/kangti`；主 Agent 生成计划，Python 管理并行任务和独立评测。
- 远端 19 项测试通过；GPU 0 完成 CUDA driver 内存自检，未运行生物模型。
- 下载 PD-L1、IL-3、IL-20 的 UniProt 标准全长序列并记录来源；尚未定义正式设计构建体。
- 主 Agent 真实 CLI 调用成功；Luna 被远端现有模型代理以“不支持该模型”拒绝，真实两轮评测没有成功。详见部署记录。
- Codex 原生沙箱受宿主用户命名空间限制，数值测试改用独立 Docker 容器。

## 2026-09-29：工程治理与 Reward 审计

用户要求先整理文档日志、模块责任和独立配置，再确保 Reward 有据可查，最后研究 Kimi Code/K2.8。

本轮验收目标：

1. 文档有入口、模块有负责人接手边界、运行日志和配置能追溯。
2. Reward 的每个指标和阈值对照固定版本的原始配置/实现；存在偏差即修正，无法确认即明确阻断用途。
3. 判定逻辑、输入绑定、缺失处理、边界条件和版本一致性通过测试。
4. 工程工作完成后再检查 Kimi 的安装、模型标识与非交互接口，独立记录可用性。

科学验收另行记录：公开样例复现、独立实验校准均不因代码测试通过而自动完成。

实际完成：

- 新增文档入口、模块职责、配置说明、Reward 审计和 Kimi 接入调研；源码目录建立 Git 管理。
- 配置按 Agent、执行环境、计算器、靶点、Reward 拆分；原 R0 归档。入口支持片段组合，循环/冲突会拒绝。
- 将 Codex 适配、独立评测、输入快照、配置加载和事件日志从调度器分离；主提示也移到 prompts。
- 每次运行保存片段、解析配置、提示、Reward 与抗原快照；追加 events.jsonl，不覆盖失败记录。
- 固定 Germinal commit 1e1c1a5b79884ae45abae030c9df90d9423a990a，核对 15 项阈值与 44 组边界；发现并处理指标定义、两级舍入、默认预测器漂移和旧分数重放问题。
- 真实指标计算器未接通的抗体运行在调用 Agent 前停止。训练准入关闭。
- 本地 29 项测试中 28 项通过、1 项 Docker 测试按环境跳过；服务器 29/29 通过（含真实 Docker 隔离与清理）。日志为 verification/tests-refactor-local.log 和 tests-refactor-remote.log。
- 远端旧平铺 Reward 配置保留到 runs/migrations/20260929-config-layout，迁移清单记录哈希，未删除运行历史。
- 确认远端 Kimi Code 0.28.0 和配置别名 moonshot-cn/kimi-k2.8-preview；仅调查版本、配置白名单和命令接口，未调用模型、未复制凭证、未改默认设置。

剩余事项（未宣称完成）：

1. 真实 AF3/ipSAE/PyRosetta 指标计算器、依赖/权重版本及公开结构样例复现。特别需要确认 PyRosetta RMSDMetric 的实际原子选择默认值。
2. 固定设计构建体/热点及独立实验正负例，评价 Reward 的真实预测能力。
3. Kimi 后端的容器/事件解析适配和最小模型调用，再验证数值两轮流程。当前仅确认配置存在，未证明远端 API 可用。

## 2026-09-29：真实指标局部复现与部署

- 用户确认继续，优先完成真实计算器和样例复现，之后再接 Kimi。
- 检查了系统 Python、已有个人环境和生物工具 Docker 镜像。现有 `openclaw:260426_bio` 已有 NumPy/SciPy/Biopython，可复用；未找到 AF3 或 PyRosetta，不重复下载已有依赖。
- Germinal 的 Zenodo 当前版本是原始 BLI/SPR 等实验资料，不能当作 AF3 原始预测输出。
- 选取 ipSAE 作者发布的 AURKA/TPX2 AF3 原始输出与参考分数，作为真实计算重现样例；它不是抗体设计样例，也不计入抗体成功率。
- Rosetta 源码确认 RMSDMetric 默认 `rmsd_all_heavy` 且 `superimpose=false`，仍需通过实际 PyRosetta 环境复核版本行为。

实际实现与证据：

- 新增独立 `metrics/` 模块：AF3 数组及 mmCIF 解析、可信文件登记、官方 ipSAE、replay、公开例子验收。参数和登记表分别放入 calculators / verification / runtimes 配置，不挤入调度器。
- 固定 ipSAE 工具和参考文件到 commit 6174cf9e71cb1bd660cc805856a18c4871a6dec3；保存许可证、原始文件哈希及修改说明。
- 处理 AURKA 两处 TPO 修饰与 atomized token；序列、目标链、修饰、原始文件和工具哈希均核对。未简化或修改原始结构。
- 实际重算 external_plddt=0.8987513257575758、external_pae=5.273879205688519 Å、ipSAE=0.866498、pDockQ2=0.7120；后两项与公开表一致。
- 公开表 LIS 与当前脚本存在 0.0005 差异，报告保留；缺 summary 导致工具 ipTM_af 打印零，但 Reward 不读取该回退值、不抄参考表补齐。
- 11 项仍不可用，报告保留每项原因，完整通过率 null、训练准入关闭。诊断配置不会替代正式 AF3/best/single-relax 配方。
- 本地 37 项测试通过 36、跳过宿主 Docker 测试；服务器宿主通过 34、跳过 3 项生物库测试；服务器镜像通过 36、跳过 1 项 Docker 测试。两种服务器环境互补覆盖全部 37 项。
- 服务器真实参考验收运行：runs/metric-reference-2026-09-29T063421.788782-0000；完整原始日志在该运行目录，摘要进入 verification/metric-reference-remote.json。
- 本地与服务器使用不同已固定运行库版本，四项数值一致；复用已有镜像、非 root、关闭网络、源文件只读，每次运行独立目录，不下载权重、不调用 Agent。

保留的开发失败：首轮公开验收因报告字段写成 missing_metrics 而不是 unavailable_rules 失败，修正后新建运行复测；首轮测试发现 macOS /var→/private/var 路径别名断言不一致，改用解析后的绝对路径，原失败日志保留为 tests-metrics-local-initial-failure.log。不存在把失败记录覆盖成成功的情况。

下一阶段仍缺：可用 AF3/权重或完整可追溯预测包、PyRosetta 实机复现、正式抗体构建体/热点及实验正负例。完整生物 Reward 尚未验收，Kimi 调用继续后置。详细交接见 metric-reproduction.md。

## 2026-09-29：转入完整真实管线验收（进行中）

- 用户明确要求完整真实运行；本轮按两轮真实设计与完整独立评测验收，不停留在局部复现。
- 重新查阅最新官方说明，发现 AF3 权重已提供官方直接下载地址，PyRosetta 季度版也能直接获取；已开始实际安装。
- 选择真实 PDB 5JDS 的 PD-L1/KN035 复合物作为首个局部改造任务，通过 RCSB 元数据核对链、序列和原论文。
- 新增设计、实时预测/评分、Kimi 后端和逐候选反馈模块；全部参数仍独立配置。实施细节与验收状态见 real-pilot.md。

## 2026-09-29：真实两轮管线验收完成

- 在 gpu_node_5 的 `/data/fenyiliu/kangti` 完成真实 PD-L1 / KN035 局部改造实验，运行名 `pdl1-real-two-round-2026-09-29T082342.688837-0000`，累计执行 42.4 分钟。
- 2 轮 × 2 并行任务；各任务至少构建 2 个真实 Rosetta 变体，再提交 1 个。正式提交为 S29T、L108V、K27R、A114V，4 次全新 AF3 推理、60 个指标全部可用；每项完整批次通过率均为 0%，没有用缺项冒充失败。
- 主 Agent 的第二轮 rationale 引用了第一轮的真实 RMSD、ipSAE、热点和界面数值，并改变搜索方向；子任务读取了父目录和反馈。证据核验程序确认候选唯一、序列与 PDB 一致、AF3 最佳样本选择和原文件哈希一致、真实 CLI 调用成功。
- 正式运行使用 Codex gpt-6-astra。Kimi K2.8 的请求返回 401；日志保留，未把不可用配置写成成功调用。
- AF3、官方权重、CCD、PyRosetta 和依赖均安装在 shared；官方来源、版本、SHA-256、编译日志和环境清单保存到 verification/environment 与 runs/environment-setup-20260929。子任务复用只读工具与独立工作目录。
- 真实几何对照通过：原复合物界面氢键 11，平移分离后 0；100 Å 平移返回 RMSD=100；只改侧链的 RMSD=0.32。四项公开 AF3/ipSAE 复算的历史证据继续保留。
- 另跑未改造 KN035 的同协议 AF3 对照，15 项齐全但未过线（pLDDT=0.4326、ipTM=0.10、RMSD=16.85 Å）。这证明当前无 MSA 协议及论文阈值尚不能可靠判别该已知结合体，训练准入保持关闭；下一步先改善/校准评测协议，不把追高分当作真实结合提升。
- 末尾终端输出触发 Broken pipe，四项生物评测已完成。resume 复用全部成功任务补齐汇总，未重新调用 Agent 或模型；原失败事件保留。随后修复 stdout 断连影响任务状态的问题，新增真实 OS 管道回归测试。
- 最终本地 42 项测试通过 41、跳过本地 Docker；服务器 42/42 全部通过，无跳过。原执行代码 ab07bb6 的完整快照和 manifest 随 run 归档；断连修复作为后续变更，不覆盖原实验。
- 最终产物入口：docs/pilot-results.md；机器可读证据：verification/pdl1-live-results.json；完整工作目录和原始记录保存在服务器 runs，并已同步本地。

## 2026-09-29：记录与目标差距复核

- 用户要求解释日志是否规范、是否已收集轨迹、Reward 的具体问题及最终目标的主要难点。
- 实际解析完整运行副本的 6 份 CLI JSONL，并核查提示、最终回答、进程记录、设计说明、提交与评分的关联：2 次主 Agent、4 次子 Agent、221 条公开事件、78 次完成的命令执行、8 份变体构建记录，4 个提交对应 60 项指标。统计及必需日志文件哈希保存为 verification/trajectory-audit.json。
- 12 条 CLI item.error 均为 preferred_auth_method 配置项被忽略的提示；真实调用均完成，警告与原失败/恢复记录继续保留。
- 新增 records-and-gaps.md，明确现有日志是可观察执行轨迹，尚未标准化为训练数据集，也没有每步完整文件系统快照或自动异机备份/恢复演练。
- 修正 reward-audit.md 中仍将完整计算器写为待接入的过时状态，更新部署文档中的执行提交与后续部署区别；未修改历史实验或科学结果。
- 明确已跑通的是固定工具下的局部候选改造及反馈；Reward 校准循环、跨靶点流程比较和可复用管线优化尚未完成。已知阳性未过线的原因未定位，不将问题直接归结于无 MSA，也不调整门槛制造通过。

## 2026-09-29：固定 V1，推进流程迭代与原生轨迹

- 用户明确将科学校准/湿实验后置，先固定计算 Reward v1 并完成设计流程迭代。此决定替代上一节的校准优先建议。
- 用 sjtu 身份重新读取晓骏 Wiki，定位真实 docx Jm9Bd4cTJoSzoFxBCKKcgdWynUe、revision_id=1，核对 Germinal 的全部 15 项硬门槛。lm_ll/binder_score 为后排序项，当前不纳入 V1；证据写入 verification/xiaojun-reward-v1.json。
- 增加 Reward 发布锁，保留指标、阈值与预测协议；新增流程源码/参数包、内容哈希/父流程关系、干净无网络容器重跑，再独立评分与跨轮反馈。
- 明确旧轨迹是 Codex CLI 自动事件而不是 Agent 自述；旧容器 tmpfs 的原生 rollout 没有保留。新增原生 sessions 独立挂载、原始文件哈希索引和按角色导出。首次探测失败因嵌套挂载父目录所有权；修复后真实 CLI 及工具调用验证通过，user/assistant/tool 记录在容器退出后保留。原失败未覆盖。
- 新运行保持真实结构生成与冻结 V1，首批仍限定已知 PD-L1/KN035 的局部改造；不扩大为从零设计或生物学成功的宣称。正式流程搜索验收结果另行追加。
- 服务器 48/48 工程测试通过，包括原生会话在容器退出后保留、工作流包不可只改说明冒充升级、Reward 锁定漂移检测、实际评测使用隔离重跑产物，以及父流程/反馈传入下一轮。测试夹具结果与真实抗体验收分开保存。

## 2026-09-29：用户纠正自主探索边界

- 用户指出：应以 Codex 原生 harness + GPT + 额外生物工具为核心；子 Agent 应在任务内部自主选择工具、构建流程、调用 Reward 并迭代，主 Agent 调度并行探索和经验复用。不能以人指定的局部替换方法作为优化动力。
- 停止受限配置的新试跑 `pdl1-pipeline-search-v1-2026-09-29T101408.232586-0000`，向确认属于该运行的 PID 46086 发送 SIGTERM。随后状态为 cancelled、completed_rounds=0，无遗留 kangti 容器。输入、计划、部分原生会话及执行记录保留，scope-change.json 记录原因；未把取消运行记为成功。
- 用户再次要求用已知结果检查 Reward。已有 KN035 对照失败仍是待定位问题，需区分固定预测产物的算分复现与已知结合体的重新预测；不通过不能仅归因于候选或靠扩大搜索掩盖，也不直接推导为每个公式均错误。
- 在 architecture.md 明确四个边界、内外循环、跨运行经验、已知结果基准与实际实现缺口；pipeline-iteration.md 标明历史受限配置，原生会话采集继续保留。尚未宣称完成自主工具接口或经验系统。

## 2026-09-29 自主工具架构实施

用户确认开始按“原生 Codex CLI + 科学工具 + 固定 Reward + 内外两层探索”重构。已新增工具 CLI（inspect/number/design/predict/reward/doctor）、独立 IMGT 编号适配器、任务内评分接口、主 Agent 动态任务与预算、跨运行经验检索；最终方法在新容器断网重跑再独立评分。旧局部1–3位点限制只保留在历史入口，不施加于新探索入口。

容器 AF3 的 CUDA 库冲突已定位为旧 nvJitLink 优先加载；指定共享 AF3 环境的库路径后 JAX 正确识别 GPU。编号使用单独共享 CPU 环境，避免每个 Agent 安装。

服务器53项工程测试通过，含真实Docker隔离/超时测试和新记忆/编号/预算测试；本机系统Python缺Bio，初次全量测试两项依赖错误，正式结果以已安装生物依赖的服务器测试为准。KN035归档产物15项全部重算一致（1e-6容差），报告 verification/reward-regression-tools-v1.json。该对照仍失败：抗体链平均pLDDT30.97/100，不能将回归一致宣称为科学有效性。

接口修订新清单 pdl1-v1-tools.lock.json 保持Reward和calculator对象哈希不变，记录新增适配器/CLI与live.run验证挂钩。真实容器全流程、Agent内外循环、跨运行复用尚待本次运行验证，结果后续追加。

补充：主 Agent 已真实生成两个探索方向的计划并留存原生会话。控制器进一步允许 worker_blocked/workflow_failed 进入下一轮规划；基础设施错误仍停止。对应5项探索测试在服务器通过，防止受限试跑“每任务必须交付候选”的规则阻止自主转向。

完整工具链验收：共享 CPU 编号环境固定 ANARCII 2.0.8 / Torch 2.6.0+cpu。Torch 下载包完整但 pip 后续卡住，校验 zip 并保留 SHA256 `59e78aa0c690f70734e42670036d6b541930b8eabbaa18d94e090abf14cc4d91`；改用缓存安装，复用已有镜像依赖和既有 ANARCII 模型，pip check 通过。依赖和模型清单见 verification/environment/numbering-*。

首个容器全流程暴露旧 Ubuntu 22.04 镜像与在 Ubuntu 24.04 编译的 AF3 C++ 扩展不兼容（GLIBC_2.38）。新增 configs/runtimes/Dockerfile.tools，使用已缓存且固定摘要的 Ubuntu 24.04 基础镜像；科学环境和权重仍只读共享。新镜像：sha256:44cbbee6f3037c22f04f81f2724e6f21b6cf99c5943748a766e0c35f445efc48。doctor 现在检查编号模型/版本、AF3 结构解析扩展和 CUDA。

真实对照 runs/toolbox-known-control-ubuntu24-v1-20260929 已通过工具链验收：从序列全新 AF3 推理，完整 15 项与此前 KN035 对照一致（1e-6 容差），通过率仍为 0；ANARCII 实际推理的 CDR 映射也与参考一致。原失败运行 runs/toolbox-known-control-v1-20260929 保留，未修改旧证据或降低门槛。指标见 verification/toolbox-known-control-v1.json。当前源码的 53 项服务器测试再次全部通过。

## 2026-09-29：自主运行核对与反馈交接修补

- 真实自主验收 `pdl1-autonomous-tools-v1-2026-09-29T115847.984767-0000` 使用源码 `3a84934707386548c4a4cb75eec0cd6c7ae6ec43`，独立保存198个文件的哈希及源码快照。各子 Agent 可写自己的方法，不限制固定突变数量。
- 复核发现新方向未指定 parent 时，子 Agent 没有收到同靶点上一轮完整测量，只有主 Agent 的文字指令。`6f64ed2` 增加 previous_round 交接和方法包只读挂载，保留 parent 的明确版本继承语义；未改正在运行实验的代码/提示。
- 更新工具说明：固定 AF3 只读序列，设计 PDB 不作模板，单改坐标不能改变预测置信度；inspect/source 输入要求工作区相对路径。工程流程、配置和架构文档与新入口对齐。
- 在服务器独立目录 `runs/validation-feedback-6f64ed2` 测试修改后的源码，54项全部通过，包括无 parent 的失败反馈传递和只读方法包挂载。日志：`verification/tests-exploration-feedback-remote.log`。
- 跨运行实测 `pdl1-experience-retrieval-probe-2026-09-29T123915.565372-0000`：新原生主 Agent 收到两条既有经验，明确引用各项测量与153–162秒的单次评测成本，调整方向并分配2/1次GPU调用额度。99.887秒完成，原生轨迹和输入中的经验ID已校验。状态为 planned_only，未执行所提计划，不计为第二批抗体成功实验。
- 验收脚本核对每个完成的原生 Agent 会话、源码快照、提交方法包哈希，以及独立评分确实使用了隔离重跑生成的候选。方法是否科学合理和命中率是否改善仍需看真实结果，不能仅用调用次数证明。

最终自主验收于2026-09-29 12:50:56 UTC完成：3127.331秒，2轮4任务，11次内部完整Reward及4次独立复核，4个方法均成功隔离重跑，最终0/4通过；全部15项可用。最终复合物pLDDT最高0.7951，但ipTM低、ipSAE全部为0，不能称为结合改进。每个最终候选的15项数值与其入选内部评测一致（其中首轮表面候选提交时改了ID，数值未变）。

6份原生会话和角色导出哈希全部核对，12条user/207条assistant/168条tool记录，源码快照和方法包哈希完整。来源运行、模型、成本、逐项结果、独立对照及单独的经验探测写入 verification/pdl1-autonomous-v1.json。完整运行和经验已镜像本地，服务器原件保留；结束后无遗留kangti容器。跨运行探测只生成计划，不能记成另一批已执行设计。

## 2026-09-29：继续整理代码并安排连续真实探索

用户授权离开吃饭期间继续重构、增加真实运行并关注结构清晰。收拢配置加载、经验摘要和方法重跑职责，减少runner中的重复逻辑；固定Reward的数值实现、阈值和预测配置未修改。研究记录正文作为带来源哈希的Agent解释交给后续会话，完整原始工具记录保留。

现有启动脚本增加有状态的连续运行：实验配置最多3次，逐次保留源码/配置和完整campaign目录，检索前次经验，遇到部署变化、基础设施故障、预算耗尽或主Agent停止时终止后续启动。新增比较入口统计完整通过率、新序列、方法、调用与成本，明确不作独立统计重复解释。

本地定向测试发现首次创建series时缺少runs父目录；已修正mkdir(parents=True)，保留原失败日志 runs/refactor-local.log。3项连续运行生命周期测试已通过；完整服务器测试和真实运行状态在后续记录中追加。

服务器独立验证目录 `runs/validation-series-refactor-20260929` 的58项测试全部通过，含真实Docker隔离/超时、旧/新流程重跑后独立评分、跨轮和跨运行反馈、研究记录篡改检测、连续运行的次数上限/停止/部署变化阻断。日志：verification/tests-series-refactor-remote.log。比较器用保留的真实基线核对为4个最终候选、0通过、11次内部Reward、4个不同序列；未重写基线文件。准备使用该版本及独立实验配置执行最多3次连续探索。

## 2026-09-29：连续探索停止、完整归档与统计修正

- 21:19–21:51（UTC 13:19–13:51）执行series `pdl1-v1-repeat-study-2026-09-29T131934.760546-0000`。源码 `1917bf97bd4807a8495ea719df66d8e8f0efaee6`，Reward/15项公式/预测协议未改；运行期间203个部署文件保持一致。最多3次的预算实际只启动1次，驱动已按故障规则停止，没有手动补跑。
- 新campaign耗时1898.024秒。一条子任务完成3次内部Reward、源码包隔离重跑及1次独立评分，最终0/1通过；另一条完成1次内部Reward，第二次中断，并在1800.804秒超时结束。直接原因是任务期限耗尽，临近结束亦出现CLI连接超时；连接问题的因果贡献未确认。容器均已清理，无遗留项目容器。
- 共4个完整内部评测候选，15项数值全部可用，4个序列均未重复基线内部候选。框架/CDR2与拓扑组合候选外部ipTM=0.27、pLDDT=0.7935、ipSAE=0、sc_rmsd=29.70Å，仍有8项失败。不能将置信度或新序列数当作结合改进；基线0/4、本次0/1，不声称3次连续探索已全部跑完。
- 主Agent检索4条历史经验并引用测量与成本，子Agent实际改写构建方法并根据失败反馈换假设。成功方法在无网络/无LLM凭证容器重跑，外部15项与入选内部测量一致。超时分支尚无pipeline manifest/研究摘要，其实际代码和参数仍归档；该分支不是完成的可复用方法。
- 3份原生rollout及角色导出完整，6条user、127条assistant、105条tool；1530个归档文件与服务器清单哈希一致，两条新增经验同步本地。原始基线验收哈希未变。证据：verification/pdl1-repeat-v1.json、series/archive-manifest.json及各自acceptance/comparison报告。
- 修正 `scripts/report_autonomous.py` 的失败任务统计：从工具事件及完整报告恢复已完成调用；从原生累计token_count恢复没有最终usage的会话，并标注不完整。累计计数不重复相加，路径映射限制在归档工作区。旧报告保存在series/initial-reports，失败原始status与经验条目未改写。不是对实验或科学实现的修补。
- 本地3项新报告回归与3项series生命周期测试通过；独立服务器目录 `runs/validation-report-accounting-20260929` 的3项报告回归全部通过，日志 verification/tests-report-accounting-remote.log。原执行版本的58项通过记录保持原样，不把不同版本测试冒充一次完整61项运行。
- 修正后至少记录9,322,546 input tokens（缓存8,946,560）和46,221 output tokens。超时会话无最终账单，因此为下限、不估算金额。仍待改进的是在运行结束收集阶段让失败分支的内部测量直接进入经验摘要，以及在硬预算内保留检查点/最小交付与评测余量。

本轮交接仍按Codex执行、工具CLI、固定Reward、主Agent与经验四个边界组织，未新增运行框架或业务模块。结果文档、验证索引和统计修正提交后暂停本线程自动检查；继续研究需单独记录后续运行版本与预算。

## 2026-09-29：按授权精简与延长探索预算

用户允许1–3小时子Agent以及补充生成工具。移除13个退役配置/提示/重复文档及旧pipeline_search实现，保留历史实验证据和仍有用途的Kimi/对照工具；统一自主方法重跑入口。新增独立预算配置、CLI剩余时间查询、提交预留、失败任务测量/成本/中间源码收集。四模块边界不变，不新增服务。

ProteinMPNN固定commit和v_48_020权重安装到共享只读资源，复用numbering环境的Torch2.6.0+cpu；来源/哈希在verification/environment/proteinmpnn.json。上游公开3HTN例在服务器完成两条采样（约2.59秒）；不作为抗体命中证据。新增真实容器CLI验收模式，下一步执行PD-L1生成→构建→编号→完整Reward。

独立服务器checkout runs/validation-generators-20260929 的63项测试通过（5.308秒），含Docker隔离和超时；日志verification/tests-generators-remote.log。科学Reward哈希、15项实现和AF3协议不变。随后补充主Agent可见的campaign剩余时间及容器生成验收脚本，将另行验证受影响部分。

部署3a9e082：199个文件核对通过；13个退役文件先按上一部署哈希核对并保存retired-files.tar，再移除生产副本。首次无网络生成CLI验收 runs/toolbox-generator-v1-20260929 在ProteinMPNN读取固定位置文件时失败，原因是上游要求单行JSONL而适配器写了多行JSON。未启动AF3评分。修复适配器序列化格式，保留原失败输出，使用新目录重新验收；科学计算和上游代码未改。

修复版本cc0cd3c的63项服务器测试全部通过，5.348秒。真实无网络/无LLM凭证容器验收 runs/toolbox-generator-v1-jsonl-fix-20260929 完成，196.997秒：16条不同序列，相同seed重复一致，保护位点/抗原固定，单条样本通过编号、结构构建并取得全部15项真实评分。完整Reward仍0/1，8项失败，ipTM0.11/ipSAE0；不把生成模型似然或工程成功称为生物学有效。

公开例、失败现场、成功验收共197个文件已镜像本地并核对哈希。verification/toolbox-generators-v1.json记录来源、预算接口、结果与证据；测试日志单独保存。下一步启动一轮长预算自主campaign（最多2轮×2任务、8小时），不恢复此前停止的series。

## 2026-09-29：长预算自主探索启动

执行版本 `603c1d94f7e0a880e7bc09aa87fb653325f4e457` 的201个部署文件核对完成，启动 `runs/pdl1-autonomous-tools-v1-2026-09-29T154526.087417-0000`（UTC15:45:27，北京时间23:45:27）。仅启动这一轮campaign，旧series保持停止。上限2轮×2任务、8小时；单任务最多3小时，建议2小时。

主Agent已根据历史实测反馈自主安排首轮两条方向：实验骨架上的ProteinMPNN联合序列兼容性、替代VHH骨架/环拓扑。两个原生worker已启动，各7200秒，分别最多8/6次昂贵调用，包含600秒提交预留。启动时为running；最终状态和验收结论见后文。原生会话、共享资源、工作目录和独立配置沿用现有四模块设计。

已有自动验收任务已切换到这一轮，每10分钟检查一次，稳定时不反复通知；完成后核对轨迹、方法离线重跑、外部15项评分及成本，再镜像和比较历史。当前启动索引：`verification/pdl1-generators-long-budget-v1.json`。启动后的文档记录仅在本地提交，不在运行中改写服务器源码。

## 2026-09-30：规划会话嵌套Agent异常与审计补录

UTC16:27开始的第二轮规划耗时627.907秒，原生Codex在规划容器内另起两个嵌套Agent；该容器没有worker的输入/工具挂载，导致无效路径查找。主Agent自行中止两者并于16:37返回有效计划，两个正式worker随后按正常runner路径启动，campaign继续。此异常属于调度职责偏离，不能算作两次额外科学探索，也不能据此判断工具不可用。

最终审计更正：原生文件全部保留，旧collector因fork文件嵌入祖先session_meta，把三个文件混入主thread导出；并非原始文件未被收集。CLI最终usage仅包括主thread。两个被中断会话额外记录至少2,255,439 input（其中2,151,424 cached）及2,611 output tokens。逐response去重求和与每thread最后累计计数一致，不能把每条累计事件相加。原先统计缺少这部分，完整成本必须补入并标记下限。

已镜像该planner完整control，未修改原process/manifest/会话文件。首次补录脚本因误判“已索引”而跳过文件，其原件保留。修正后已在supplemental-audit/planner-session-views分别生成主/子共三份user/assistant/tool视图，引用原始文件与行号并校验哈希。fork视图含继承上下文，不能把各视图行数简单相加当作新消息数。证据和额外成本在verification/planner-boundary-20260930.json；不得宣称原始collector已经覆盖它们。

本地后续修复：规划提示明确只输出任务JSON，由runner启动worker；独立runtime配置通过Codex的--disable multi_agent关闭会话内嵌套，正常外层并行保持。服务器CLI只读features检查确认该开关有效，未调用模型。报告现在枚举未被manifest索引的rollout，并将轨迹完整性和成本完整性标为false，避免静默漏报。16项本地相关测试通过（1.903秒），日志verification/tests-planner-boundary-local.log。这些源码/配置修改尚未部署，本轮仍使用603c1d9；最终验收需同时引用原报告与补录证据。


## 2026-09-30：长预算运行结束与修复验收

- 原campaign于UTC17:00:29结束，4501.567秒；两轮实际规划、4个worker/方法隔离重跑、10次内部完整评分、3次完整外部评分0通过，第4次因AF3时间戳比较错误失败。原status/report保留；结果表、方法变化和历史比较集中在docs/autonomous-exploration.md，避免重复维护。
- 3486个原始文件与服务器哈希一致，4份经验同步。本轮10条不同内部序列，9条未在前两次出现，1条8AOK参考序列重复；3条实验来源参考、7条工程改造。不声称结合改进。
- 更正嵌套会话诊断：原始fork文件已经混在主thread导出中，并非未收集。首次补录脚本错误跳过文件的原件保留；现在3份planner会话视图与角色导出/原始哈希核对完整。8个会话成本至少28,763,273输入（缓存27,831,552）和118,813输出tokens，中断部分仅下限。
- 修复仅忽略AF3模型组导出时间，仍核对最高全精度排名样本及所有科学数据；新增export-check锁、旧锁不改。collector按首条session_meta归属，报告支持单独输出并揭示归属遗漏；runtime关闭嵌套multi_agent而保留runner并行。
- runs/validation-final-boundaries-20260930独立快照68项完整服务器测试通过（5.344秒）；真实原AF3产物修正校验通过。尚待部署后对相同失败候选执行一次独立新预测/完整评测，不启动新的探索campaign。


UTC17:20部署20b2db0，206个文件核对通过，部署前无运行中的项目campaign/容器。随后仅对原失败候选执行一次全新独立评分，158.606秒完成：15项全部可用，0/1通过、8项失败，与原内部值一致；52个文件镜像/哈希核对。原campaign、原评分与3486项归档哈希保持不变，补测单列，未新增模型Agent调用。verification/pdl1-generators-long-budget-v1.json已更新为最终审计及补测索引，完成文档同步后暂停自动验收；无新预算不自动启动实验。

## 2026-09-30：Reward 全失败的实际取证

用户质疑 review 链路、主 Agent prompt 和评测本身后，直接检查原始运行：4 个 worker 的 native user 输入均含 planner 生成的 task.prompt，第二轮收到上一轮反馈；15 份评分用不导入 kangti 的旁路脚本核对候选/结构/AF3选样/JSON/ipSAE/关键结构指标，4 条提交→重跑→评测链全部一致。没有发现 review 把好候选弄坏。

官方 AF3 直调用 KN035，AB/BA 两种链顺序和两个 seed，结果相同；最佳样本 pLDDT 0.4326、ipTM 0.10、PAE 20.61 Å。已知阳性在当前无 MSA/无 template 协议下失败，是继续搜索前必须解决的校准问题。

planner/worker prompt 已改为允许有界批量/局部搜索，停止须报告覆盖范围、连续反馈、停滞证据和剩余预算，不得因一两次失败就默认方向耗尽。Reward 公式、阈值、AF3 输入协议和历史证据未改。取证索引 `verification/forensic-review-20260930.json`。

## 2026-09-30：基于实验来源的 Reward 校准起步

用户转述专家意见并要求学习《Automating eval design and hillclimbing with Claude》。已通读文章，将评分器审查、生产目标对齐、窄范围可归因优化和独立测试落实到校准方案，见 docs/reward-calibration.md。更正前次“无 MSA 是主因”“仪器失灵”的过强断言；已知阳性在不同构建体/协议下失败不能直接证明整个 Reward 错误。

获取 Germinal 公开 43 页补充材料及两份 Excel、FLAb 固定版本的 PD-L1 SPR/EC50 数据。论文正文仍是订阅预览，Zenodo 原始曲线请求返回 403。发现论文 S2/S4 与当前 GitHub 十五项过滤配置有边界和选择阶段差异；不改历史 v1，记录来源差异。首次准备了 183 个带来源行号、原值、单位、父设计的记录：101 VHH、48 原表标记 scFv、34 配对 VH/VL。94 个 VHH 空白 Kd 不当阴性，5 个 FLAb SPR Fail 也不当阴性；同一设计 SPR/BLI 冲突保留两条观测。SPR fitness 是 pKD，EC50 fitness 是原始 nM，分别验证方向。

新增 scripts/prepare_reward_calibration.py、独立 configs/verification/reward-calibration-v1.json 和 6 项数据解释测试，全部通过。使用已有 bundled Python/openpyxl，不建新服务、不改四模块边界。全部已检查数据只作开发集，未声称已有盲测集，也未写入 Agent 共享经验或工具挂载。

在原服务器空闲 GPU 2/3 上执行独立诊断 run：全部 7 个论文 BLI 阳性加 KN035，3 seeds × 2 samples，48 份真实官方 AF3 预测，222.653 秒完成；八个进程预算、无重试、无新 Agent 搜索。按每 seed 原生最高排名选样，检查序列及六项置信指标。七个论文阳性的六项通过数分别 0/7、0/7、1/7；E11 ipTM 为 0.29/0.19/0.85，H9 为 0.78/0.18/0.17，提示明显随机性。没有原 AF-M 模型，未计算其余九项，不算完整 Reward 或新抗体命中。独立旁路重算/选样核对 48 个原始样本与 24 个入选评分记录。

本阶段产物放在 runs/reward-calibration-research-20260930，核验索引 verification/reward-calibration-20260930.json；后续需要匹配构建体、明确实验阴性、逐条件比较协议和分组盲测，尚未完成科学校准。另核对服务器旧测试日志：d9987db 是运行 68 项、67 通过、1 Docker 跳过，已修正文档/索引；此前 20b2db0 的完整 68 项通过记录不变。

该独立 run 共 520 个文件（约 82.4 MiB）已同步服务器并逐项核对 SHA-256，无不一致或多余文件。论文原件、预处理面板、独立诊断源码/配置、全部预测和审计均保留；服务器生产部署及自动化保持原状态。

## 2026-09-30：target MSA 对照、实验负例及评分边界

按用户“先解决 Reward 再推进”的授权，继续有界校准，未启动新 Agent 搜索。取得 bioRxiv v1 全文、最终论文审稿回复、作者固定 PD-L1 PDB 和 Zenodo BLI 导出曲线；正式正文未取得。作者计算靶点与 pilot 的 115 aa 完全一致，全文要求 target-only MSA。ColabFold 只查询公开靶点一次，缓存 4370 行 A3M，数据库发行日期未公开；所有原件、请求/哈希和下载失败记录保存。

新增 `runs/reward-calibration-protocol-20260930`：固定八候选、三 seed、两 sample，只改变 target MSA，48 个 AF3 样本，221.55 秒。七个 Germinal WT 的六项置信通过从无 MSA 的 0/7、0/7、1/7 改善为 7/7、6/7、6/7；KN035 仍全失败。临时诊断脚本错误地用取整 summary 排名处理并列，旧无 MSA/新 MSA 各四个 seed 选样纠正；补算正确 ipSAE，保存新目录的全精度 CSV 审计，未覆盖原始报告。首次旁路脚本也漏检，不能继续声称它独立验证了选样。原生产 CSV 校验逻辑已正确；两批通过数量未改变。

正式补图 S21 逐图核对，得到七个 WT、11 个明确星号负例、8 个无星号且 R²≥0.95 的突变测量、2 个不确定低质量拟合；来自四个父设计，全部作为开发数据。21 个突变曲线首组与对应 WT 逐点相同；F11-I 的低浓度尾段缺值和 E4-E41A/F10-E41A 的孤立峰值超过图注阈值均保留。标签采用作者星号，不以空 Kd 或不可靠 pM 拟合值赋真值。原始构建体标签/范围仍不完整，不声称完整论文复现。

新增 `runs/reward-calibration-mutants-20260930`：预测前冻结标签和预算，所有 21 对抗原突变、三 seed、两 sample，共126个 AF3 原生样本，604.25秒；MSA 只改变 query 残基，共用同源序列。11 个负例的六项通过为 4/11、7/11、5/11。固定首个 seed 再补算28例八项几何量，816.87秒：七个 WT 有6个、11个负例有3个满足全部14项可计算条件。误放的 E11-I37A/F11-I37A/H9-E41A 不涉及两个原始尖峰争议；换成 ipSAE 双向最小值也不能排除这三例。原 AF-M 参照缺失，sc_rmsd 保持缺项，完整十五项通过率为 null。CDR 范围与独立 ANARCII 一致，131 aa 序列尾部 RGR 未被编号，未擅自裁剪。

实现只在 Reward 模块增加固定 target MSA 输入与八项预测几何的复用入口；配置独立为 `pdl1-target-msa-v2-candidate.json`，不降门槛，训练准入关闭。MSA 缺失/错哈希/错 query/错对齐失败而不回退。服务器独立源码快照真实 CLI 完成 KN035 全十五项评分，164.189秒，仍0/1通过；另对旧 v1 归档重算十五项，差异全部≤1e−6。默认仍为无 MSA v1，新增实现清单引用旧科学定义，历史锁文件不改；生产 d9987db 和 Agent 容器配置未切换。

4项新 MSA 回归加入后，本地78项运行77通过、1 Docker跳过；服务器独立快照首次因漏复制 prompts 导致7项fixture错误，原日志保留，补齐后78项全部通过（含Docker隔离，5.292秒）。新增 `scripts/report_reward_calibration.py` 对原生文件哈希、成对输入单因素和几何选样进行核验，真实归档生成比较报告成功。旧520个基线文件哈希全部保持。索引为 `verification/reward-protocol-calibration-20260930.json`，实验结论统一在 `docs/reward-calibration.md`。

结论：target MSA 的局部改进有证据，结合判别仍未校准。自动化保持暂停，不追加设计 campaign。下一步应检验独立结合变化/ΔΔG信号和新来源的实验对照，不能在这11个相关负例上调门槛自证有效。

两批新 run 分别896和1408个非缓存文件已双向镜像并逐项核对 SHA-256，零差异、零额外非缓存文件；总计2304个证据文件。末次检查生产 live/germinal/探索配置/v1 Reward 均保持旧部署哈希，自动化状态为 PAUSED。review-notes 快照早于这条最终归档确认，原预测和测试记录未改变。

## 2026-09-30：target-MSA v2 部署与新探索启动

- Reward v2 发布为 `germinal-af3-pdl1-target-msa-v2-screening-20260930`。它保留 v1 的 15 项公式、阈值、AF3 版本和训练禁用，只增加哈希锁定的 PD-L1 target-only MSA；7 个开发集阳性的置信指标改善，但 11 个匹配突变负例仍有误放，因此定位为湿实验候选筛选信号，不能解释为结合概率。
- `configs/tools/biology-v1.json` 增加 MSA 只读挂载，v2 lock 同时锁定 Reward 规范摘要、计算器、工具配置和 MSA SHA-256。部署清单 `verification/deployments/2cf62953bfb40f3a0becc24c508d3948a966e5db.json` 包含219个源码/配置/文档/验证文件；服务器逐项哈希一致。
- 服务器根目录的 `direct_summary.py`、`kcompare_foo.py` 移入 `runs/manual-debug-archive-20260930/`，保留原文件并增加来源说明；没有删除或覆盖历史 runs、共享环境、模型和工具缓存。
- 服务器 biology 环境运行全量测试：78/78通过（含Docker边界、target-MSA失败闭环、轨迹/报告和ProteinMPNN测试）。
- 新真实 campaign 已启动：`runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000`，源码快照 `2cf62953bfb40f3a0becc24c508d3948a966e5db`，2轮×最多2任务、单任务建议2小时/上限3小时、总上限8小时。规划器已生成折叠相容性与界面联合采样两条方向；两个 worker 的真实工具事件均带 v2 Reward SHA-256，Docker 已只读挂载 MSA，原生 Codex 轨迹正在保存。运行结束后按 `state.json`、`events.jsonl`、`control/codex-sessions/`、`control/conversation.jsonl`、`work/tool-events.jsonl`、`pipeline-bundle/` 和 `evaluation/` 完整审计，不能把当前中间失败结果当作最终结论。

## 2026-09-30：v2 进行中交接与状态语义修正

08:59 UTC 只读核查当前 campaign：第一轮两任务各8次内部完整Reward，全部未过线；折叠分支完成一次离线方法重跑和独立15项评分（0/1）。界面分支实际有候选/方法，却将GPU额度耗尽写为blocked，被原runner跳过独立复核；记录为worker_blocked、pipeline_unsubmitted，不能计为外部通过或失败。第二轮主Agent引用具体反馈，已启动两个新worker。6份原生raw中4份已结束会话的角色导出/哈希全部核对，2份活动会话尚待结束；219文件源码快照与原部署一致；16份实际AF3 input均含同一正确target MSA、空binder MSA、无模板和固定seed。小型审计verification/handoff-v2-20260930.json。

后续提交9126788修正交付状态语义：blocked但明确提交候选/方法时走正常验证、隔离重跑和独立评分，保留原始回答；真正无交付仍blocked，坏方法仍workflow_failed。提示与schema区分交付完成和Reward通过，并明确当前输入协议以task.json为准；没有改科学公式/阈值/MSA。首次新增测试fixture缺Docker/frozen配置已修正。机器默认Python和bundled Python缺Bio，不作为全量验收环境；使用既有shared/envs/metrics-local后79项运行78通过、1 Docker跳过。服务器runs/validation-handoff-status-v2-20260930独立源码79/79通过，5.781秒，日志verification/tests-handoff-remote.log。修正未生产部署，不热改当前run。

本次文档整理增加docs/handoff.md统一入口，消除当前说明中仍要求暂停或默认无MSA的冲突。仅部署文档/核验记录的独立覆盖清单，生产源码/配置/提示保持2cf6295；原部署manifest和run快照不改。服务器根目录两个调试脚本已归档，标准源码/配置/输入目录无额外非缓存文件。旧自动化保持PAUSED；本轮后台runner自行推进，由新AI继续末次验收与证据镜像，不重复启动或恢复旧series。
