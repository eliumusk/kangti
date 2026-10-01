# 自主探索：操作、接口和证据

新默认入口：`configs/pdl1-exploration.json`。当前入口使用 target-only MSA 的 v2 筛选协议；旧的固定小规模 CDR 突变演示和 v1 无 MSA 运行仅作历史参照。

## 2026-09-30 交接状态

最新运行及待部署修正以 [AI 交接](handoff.md) 为准。本页后半为按时间保留的历史记录，早期停止建议不覆盖最新授权。

- 当前 Reward：`configs/rewards/pdl1-target-msa-v2-candidate.json`，锁文件为 `configs/rewards/releases/pdl1-v2-target-msa-screening.lock.json`。v2 保留 v1 的 15 项公式、阈值、AF3 版本和单样本选择规则，只加入 `shared/data/msa/pdl1-domain-uniref-20260930.a3m`；训练准入关闭。
- 证据边界：七个论文阳性的六项置信指标在 target MSA 下改善，但 11 个匹配实验负例仍有 3/11 满足 14 项可计算门槛。v2 是湿实验候选排序/筛选信号，不能写成结合概率；计算通过、完整方法交付和湿实验结果分别记录。
- 主 Agent 的职责是读取历史测量和方法包、提出下一轮假设并生成子 Agent prompt。prompt 会原样进入 native worker；主 Agent 不能修改 Reward、阈值或 MSA。外层 runner 负责并行，planner runtime 关闭内嵌 multi-agent。
- 交接入口：新 AI 先读取服务器 `runs/<run-id>/state.json`、`config.json`、`reward.json`、`events.jsonl`、`round-*/plan.json`，再检查 `control/codex-sessions/`、`control/conversation.jsonl`、`work/tool-events.jsonl`、`pipeline-bundle/` 和 `evaluation/`。历史运行不覆盖；新版本必须新建 run。

## 实际工程流程

1. 固化靶点、工具配置、本次 Reward（当前 v2）、提示、模型和资源预算；检查 Reward 发布清单。
2. 主 Codex 读取本次输入、同靶点/同 Reward 的历史经验、上一轮实测反馈。输出最多 N 个任务，各自有方向、可选父任务、GPU 工具调用额度和时间额度；可少派或提前停止。
3. 每个任务收到同靶点 previous_round 的完整测量与只读方法包（不依赖是否指定 parent），并启动独立原生 Codex CLI 容器。共享环境和权重只读，本任务目录可写；缓存复用。Agent 使用内置 shell 调用 `python3 -m kangti tools ...` 或编写代码。
4. Agent 在同一会话内生成/构建候选、调用完整 Reward、读取失败项、修改方法并再次执行。中间每次评分都保留原始产物。
5. Agent 提交最有根据的一个候选和可执行方法：源码、独立参数、pipeline manifest、研究摘要。不是要求只探索一个候选。
6. 外层复制源码包到新工作区，无网络、无 LLM 凭证地重跑流程，对重跑产生的候选重新计算全部15项。Agent 自报分数不能决定最终通过率。
7. 没有可构建候选或方法重跑失败作为研究反馈交给下一轮主 Agent；模型/评测基础设施运行错误则停止并保留现场，避免围绕工具故障优化。保存最终测量、源码及父版本、成本、失败与原生会话索引至经验库。主 Agent 利用这些信息安排下一轮；另一次运行也会检索这些记录。

## 工具契约

子 Agent 的 `KANGTI_TOOL_CONTEXT` 指向容器只读配置。主机直接调试可用 `python3 -m kangti tools --context /absolute/context.json COMMAND ...`。

| 命令 | 输入 | 输出/限制 |
|---|---|---|
| list | 无 | 可用工具清单及未安装能力 |
| budget | 无 | 剩余秒数、提交预留和剩余GPU调用数 |
| sample | --positions、可选--source/--count/--temperature/--seed | ProteinMPNN固定抗原A生成B链序列，另行构建结构和评测 |
| doctor | --output 新目录 | 共享路径、AF3 GPU 检查；禁止悄悄回退 CPU |
| inspect | --structure 相对PDB路径 | A/B 两链序列及完整骨架/连续编号检查 |
| number | --sequence | ANARCII IMGT CDR映射，要求完整单VHH重链结构域 |
| design | --sequence、可选--source/--seed | 真实 Rosetta 等长突变/6Å重打包结构及局部能量；只是可选构建工具，不限制整套搜索算法 |
| predict | --sequence | 新官方AF3预测及原生输出，使用本次配置锁定的协议，单独预测不等于Reward |
| reward | --candidates 数组JSON | 新AF3+ipSAE+Rosetta、全部15项指标及判定 |

除list/budget外都需 `--output`，且必须是任务工作目录内的新目录。候选字段：`id`、`sequence`、`structure_file`。结构要求抗原A、VHH B；链内从1连续编号、标准残基、完整骨架、与序列一致。不限制1–3个位点或只改CDR；对每个新序列独立编号，支持其他程序产生的真实骨架/长度。repack和ProteinMPNN仅在给定骨架长度上操作。

Reward、calculator配置与15项公式均未变。`metrics/live.py` 额外校验 v2 的 target MSA；`metrics/exploration.py` 是任务适配器。当前发布清单 `configs/rewards/releases/pdl1-v2-target-msa-screening.lock.json` 继承 v1 的科学实现哈希并锁定 MSA 和工具配置；v1 清单保留。扩大搜索属于探索性使用，不能声称已完成实验校准。

增加新工具：在 `toolbox.py` 注册命令和输入输出，在独立共享环境安装实现，在 `configs/tools/biology-v1.json` 声明路径/环境；无需把算法写进调度器。后续如工具数变多可拆出独立适配器文件，目前不增加常驻服务。

## 日志和复用

每个 Agent attempt 的主要位置：

- `control/stdout.jsonl`：Codex CLI公开事件；`stdin.txt`：实际提示；`final.json`：最终结构化回复。
- `control/codex-sessions/`：Codex 自己生成的原始 rollout JSONL。
- `control/conversation.jsonl`：从真实 response_item 导出的 user/assistant/tool 消息和调用/返回，带原始文件/行号。
- `control/trajectory-manifest.json`：thread ID、原始文件哈希、角色计数、损坏行与压缩记录。不是Agent自写思维日志；不保证保存模型未对外提供的内部思考。
- `work/tool-events.jsonl` 和每次工具 output：参数/冻结上下文、耗时、进程日志、结构、metrics、Reward报告。该工作区由Agent拥有，标记为探索产物；最终独立复核另存。
- `pipeline-bundle/`：源码/参数文件、哈希和父版本。
- `pipeline-execution/`：全新工作区重跑记录，不挂载模型凭证。
- `evaluation/`：对重跑候选作外部独立评分的权威结果。

经验条目由主机写入 `shared/experience/<id>.json`，包含上述证据索引。检索按靶点和Reward哈希隔离，校验评分、轨迹清单与源码哈希，兼顾较好结果和近期失败。`round-*/retrieved-experiences.json` 固化主 Agent 实际收到的检索结果。方法摘要仍是 Agent 的判断，不能替代测量。记忆复用不会自动更新 GPT 权重。

## 预算与限制

主 Agent 可调每任务GPU调用数、运行时间、任务数量/方向及父方法。GPU文件锁协调本项目；目前为简化生命周期，一个子任务全程占一个GPU租约，后续可改为按工具调用排队。容器限制CPU/内存/可见GPU、主进程限制运行时长。工作区的工具次数计数是协作预算，不是对恶意Agent的不可绕过计费隔离；没有金额硬上限。

当前输入是真实PD-L1/KN035 5JDS复合物和靶区，AF3 使用独立挂载的 target-only MSA；参考抗体可作起点。工具包含Rosetta、ANARCII、AF3及ProteinMPNN；RFdiffusion/AbMPNN/BoltzGen未安装。支持代码组合不等于已经具备所有从零生成能力。

## 历史多次运行接口与比较

该 series 配置是 v1 历史入口，现已停止；它引用的默认 campaign 已升级，不能按旧名称重新启动。目前只授权交接文档中的一轮 v2 campaign。历史 `configs/experiments/pdl1-v1-repeat.json` 定义最多3次连续探索，每次2轮×最多2个并行任务。时间/调用额度统一在exploration-budget.json：子任务建议2小时、上限3小时、最多8次GPU调用，campaign上限8小时；此前30分钟配置留在历史run快照。连续运行共享经验，不能当作独立统计重复。使用series意味着显式选择该次数上限，单次启动不会自动追加其他campaign。

```bash
python3 -m scripts.launch_campaign --series configs/experiments/pdl1-v1-repeat.json --deployment-manifest verification/deployments/<commit>.json
python3 -m scripts.report_autonomous runs/<series-id> --series
```

series目录保存独立配置、源码快照、console.log、launcher.json和state.json；各campaign仍有自己的完整目录。每次启动前检查同一部署清单。运行期间不改服务器源码/配置；有代码升级需要结束当前批次后新开记录。基础设施失败、预算耗尽或主Agent主动停止会阻止后续启动，保留现场；不会自动反复重试产生额外模型开销。已经结束的series再次执行不重复调用模型。

比较表记录完整通过数、全部可用指标、最终候选新序列数、方法包版本、内部评测数、耗时、token使用和检索经验数量。各项最高值可能来自不同候选，不能拼接成一个不存在的成功方案。原生轨迹和方法改动仍须人工或后续审阅核实，不能只数文件/调用。

研究解释通过 `research_notes.text` 随经验提供，并标注为Agent撰写、保存来源哈希及截断状态。完整工具记录留在status与原始目录，给主Agent的内循环摘要保留测量和路径，避免重复传递冗长判定对象。旧记录不重写，读取时补齐可用研究摘要。

验收统计也读取中断任务已完成的工具报告。中断的原生会话可能没有CLI最终usage，此时使用最后一个原生累计token_count，并将 `agent_token_usage_complete` 标为false；该成本是已记录下限，不是零成本或最终账单。重复的累计计数不能相加，缓存输入属于input_tokens的子集。

## Reward回归与科学边界

`python -m scripts.verify_reward_regression --output runs/<new-dir>`：不调用Agent/预测器，对归档的真实 KN035 预测产物重新计算全部15项，核对旧值。已通过，所有差异小于1e-6。

`python -m scripts.verify_toolbox --gpu 2 --output runs/<new-dir>`：在实际子Agent同款容器内调用doctor、结构检查和完整Reward，从KN035序列重新预测。这个对照检查完整运行协议，不能用归档预测冒充。

此前 v1 无 MSA 的 KN035 新预测：抗体链 pLDDT 约30.97/100、抗原链56.04/100、ipTM0.10、ipSAE0。v2 target MSA 的 KN035 工程验收也仍为0/1，说明加入 MSA 不是保证通过的修复。数值回归可排除接口改写引入算分漂移，但不能判定 AF3 输入配置、采样或方法适用性哪个是主要原因。已知实验结合也不必满足每个设计过滤门槛：实验结构本身的界面疏水性38.89%，低于45%门槛。

因此可以完成自主探索工程，但尚不能把v1通过/失败等同于真实结合有效/无效。v1 保留作历史基线，当前 v2 纳入已核对的 target MSA 并作为湿实验前计算反馈；不能悄悄调门槛、混用不同版本分数或保证“一晚上必有通过者”。

Ubuntu 24.04 子 Agent 镜像内的一键 Reward 已实际验收：新 AF3 推理所得 15 项与旧 KN035 对照一致，仍未通过筛选，见 `verification/toolbox-known-control-v1.json`。

## 2026-09-29 真实自主验收

运行 `pdl1-autonomous-tools-v1-2026-09-29T115847.984767-0000` 已完成：2轮、每轮2个并行原生 Codex，耗时3127.331秒（52.1分钟）。主/子模型均为 gpt-6-astra。执行源码 `3a84934707386548c4a4cb75eec0cd6c7ae6ec43`，198个文件的源码快照和哈希完整。

| 方向 | 内部完整 Reward | 最终候选 | 通过项/15 | 复合物 pLDDT | ipTM |
|---|---:|---|---:|---:|---:|
| 首轮：框架表面兼容性 | 2 | framework_surface_l11s | 4 | 0.4344 | 0.11 |
| 首轮：环区构象预组织 | 2 | loop-turn-lock | 7 | 0.5191 | 0.11 |
| 次轮：界面重建与二硫键假设 | 3 | disulfide_simplified_rebuild | 6 | 0.6698 | 0.08 |
| 次轮：替代框架与环区兼容性 | 4 | enhancer-framework-cdr2-graft | 7 | 0.7951 | 0.15 |

**最终完整 Reward 为0/4通过，全部候选的15项均可用，ipSAE均为0。** 通过项数仅用于解释失败，不替代固定AND规则。11次任务内完整评测加4次外部独立复核，共15次完整新预测/评分；另有独立的KN035已知对照，未计入此表。没有更改门槛或推理协议。

实际迭代包括：环区方向在第一次反馈后重建另一种CDR3构象；主 Agent 根据首轮测量转向姿态/折叠两个假设；第二轮框架 Agent 从公开实验结构3K1K取得替代VHH框架，检查接触和环区支撑关系，并在发现自身构建的侧链冲突后补入重打包/最小化代码；另一方向先CPU筛选再挑方案做真实Reward，并在3/4次额度时停止。方向、生成代码、筛选和停止依据由Agent给出，保存在 hypotheses.md 及原生会话中。它们是被执行的研究假设，不是已证实的生物学机制。

4个源码/独立参数包全部在无网络、无模型凭证的新容器重跑；外部评分使用重跑候选，哈希核对通过，15项数值与各自入选的内部实测一致。6份原生Codex会话（2主+4子）及角色导出完整，含12条user、207条assistant、168条tool记录，无损坏JSONL行。工具返回来自原生rollout，hypotheses.md另作Agent研究摘要。

跨运行另测 `pdl1-experience-retrieval-probe-2026-09-29T123915.565372-0000`：新的主 Agent 实际收到首轮两条经验，引用失败数值和评测耗时，改变方向并分配不同GPU额度。99.887秒完成，只生成计划，未执行新子任务；它证明经验进入了新会话和规划，不证明命中率提高或跨靶点泛化。

本次核验也发现无parent的新方向缺少完整上轮反馈；后续提交 `6f64ed2` 已补齐同靶点 previous_round 和只读方法包，并通过服务器54项测试。新增提示明确AF3只读序列，避免将姿态变动误当作改变预测输入。本次历史运行保持原源码/提示，修补与原实验分开记录。

证据入口：[`acceptance.md`](../runs/pdl1-autonomous-tools-v1-2026-09-29T115847.984767-0000/acceptance.md)、同目录 `acceptance.json` 和 [`verification/pdl1-autonomous-v1.json`](../verification/pdl1-autonomous-v1.json)。完整 runs 和经验条目已同步本地；服务器原始文件保留。该次运行结束后无遗留kangti容器。

当前能确认的是原生Agent自主调用工具、内外循环、流程代码迭代、独立重跑/评分和经验读取已真实发生。尚未确认：完整Reward通过率提升、已知阳性的可靠判别、实验结合有效性、任意抗原从零设计，以及跨靶点方法迁移。继续扩大科学搜索前应优先补充适合的生成工具与评测适用性证据，而不是单纯延长同类全零搜索。

## 2026-09-29 连续探索的停止与验收

连续批次 `pdl1-v1-repeat-study-2026-09-29T131934.760546-0000` 使用源码 `1917bf97bd4807a8495ea719df66d8e8f0efaee6`，最多3次；实际启动1次后按故障规则停止，未补跑余下2次。子运行 `pdl1-autonomous-tools-v1-2026-09-29T131936.406601-0000` 耗时1898.024秒（31.6分钟），第一轮一条任务完成，另一条用满1800秒会话预算，campaign标为failed。不能把它记成完整两轮或3次重复实验。

| 记录 | 完整内部Reward | 外部独立复核 | 完整通过 | 新的最终序列 |
|---|---:|---:|---:|---:|
| 前一批基线 | 11 | 4 | 0/4 | 4 |
| 本次追加探索 | 4 | 1 | 0/1 | 1 |

另外有1次内部Reward在结束前被中断，无完整评分，不计入4次。4个已完整评测的内部序列彼此不同，也未重复基线11次内部评测中的序列。最终选择首个已测候选作独立复核，属于选择与复核，不算又发现一个新序列。比较与成本见series的 `comparison.json` / `comparison.md`，小型验收索引为 [`verification/pdl1-repeat-v1.json`](../verification/pdl1-repeat-v1.json)。

主Agent实际检索了4条历史经验，引用框架/CDR2移植与辅助二硫键实验的测量和耗时，分派两个方向。已完成分支复用相关代码思路，组合框架与拓扑干预；读到失败反馈后，分别测试局部转角变化和恢复原CDR2，并在3/4次调用时停止。它还在CPU构建出现碰撞时改为分阶段局部构建。研究解释与实测分开保留。

| 内部候选 | 通过项/15 | 复合物pLDDT | ipTM | ipSAE | sc_rmsd Å |
|---|---:|---:|---:|---:|---:|
| framework_cdr2_ss（最终入选） | 7 | 0.7935 | 0.27 | 0 | 29.70 |
| framework_cdr2_ss_turn | 7 | 0.7924 | 0.20 | 0 | 28.96 |
| framework_native_cdr2_ss | 6 | 0.7646 | 0.12 | 0 | 26.97 |
| pdl1_vhh6_sequence_prior（超时分支） | 6 | 0.8355 | 0.23 | 0 | 17.18 |

全部完整评测均有15项数值、无缺失项。已交付方法的源码与独立参数在无网络、无模型凭证的新容器重跑成功；外层全新评测的15项数值与入选内部候选一致。ipTM由历史最终候选最高0.15增至本次0.27，但ipSAE仍为0、RMSD仍高，完整通过率没有改善，不能解释为结合效果提升。

另一分支读取8AOK/8AOM公开结构，选择8AOK VHH6序列，使用任务5JDS参考骨架重建并评测，再尝试CDR3适配。其0.8355为整体置信度；它没有独立交付/复核，也没有恢复可信界面。把另一已知VHH序列移植到5JDS骨架的实验，不能当成对8AOK原始实验复合物的阳性复现。最终 `pipeline.json` 和 `hypotheses.md` 未提交，已有代码、参数、工具产物和原生轨迹完整保留。

直接停止原因是宿主执行了1800秒上限，实际1800.804秒后终止并清理容器。CLI同时记录过 `stream disconnected ... Transport error: timeout`；现有证据不能把连接问题确定为全部超时原因。第一份完整Reward直到该分支约24分钟时才开始，第二份评测临近截止启动，未留下完整结果。捕获日志中未见GPU OOM；结束后无遗留kangti容器。该次没有执行第二轮主Agent重新规划，外循环证据仍来自前一批完整基线。

3份原生Codex会话及user/assistant/tool导出均通过哈希核对，共6条user、127条assistant、105条tool。1530个归档文件（约42.4MB，含源码快照、原始/修正报告和验证文件）与服务器逐字节匹配，两个新经验条目也已同步。成本至少为9,322,546 input tokens（其中8,946,560缓存输入）与46,221 output tokens；中断会话缺最终账单，不估算金额。

验收发现旧汇总只从成功返回的status取内部调用和最终usage，漏掉超时分支已有的1次评测与部分token。现在报告直接核对原始工具证据并读取原生累计计数，3项新增服务器回归测试通过；原执行源码、失败status和经验条目未改写，首次报告保存在series的 `initial-reports/`。超时经验原摘要仍缺这些内部测量，后续改进应在任务结束收集阶段保留部分成果，使主Agent检索时也能直接收到，不能仅依赖事后验收恢复。

接下来的工程重点是让复杂研究在预算内先形成可重跑的最小交付，再预留评测与提交时间，配合中断检查点和失败分支的证据摘要。科学上仍需在单独版本/实验中检查已知阳性与预测协议的适用性，并补充候选生成能力；本次没有改变固定v1。当前批次已经停止，不以额外模型调用填满次数上限。

## 2026-09-29：精简入口、长预算与序列生成

移除13个已退役的占位配置、旧pipeline_search入口/提示及重复文档。方法提交统一走自主探索的源码包与隔离重跑；四个业务边界保持不变。服务器删除前逐文件核对上一部署哈希并归档，历史runs、评分、轨迹和源码快照不删除。

`configs/experiments/exploration-budget.json` 独立管理预算：子任务建议2小时、最多3小时；主Agent规划15分钟；外部评分30分钟；campaign最多8小时、2轮×最多2任务；子任务最多8次昂贵工具调用，并预留10分钟提交。GPU排队不消耗子任务实际可用时间，但计入campaign总预算；主Agent收到当前campaign剩余时间。Agent应在第一份可用结果后保存源码/参数/manifest，之后迭代更新。

任务退出时，无论成功还是超时，主机收集真实已完成工具评分、未完成调用、原生token计数和可解析的中间方法包。未提交方法明确标记，不能计为隔离重跑或外部评分成功。工具调用一开始就写call.json，方便保留中断现场。

新增 `tools sample` 是上游ProteinMPNN的薄CLI适配器，使用固定commit `8907e6671bfbfc92303b5f79c4b5e6ce47cdef57` 和v_48_020权重；复用现有CPU Torch环境。固定抗原A，仅允许指定的B链位置变化，校验长度/标准残基/保护位置，记录原始FASTA、参数、模型来源及哈希。输出的是序列提案，MPNN负对数似然不是亲和力，也不能替代VHH编号或完整Reward。

上游3HTN公开示例已真实运行（seed37、2条采样，native报告约2.59秒）；该例有缺失残基，仅作为工具功能证据，不计为抗体结果。`scripts.verify_toolbox --generator` 在无网络、无LLM凭证的同款worker容器中验证固定seed重复采样、保护位点、构建、编号、抗原一致性和全部15项Reward，实际验收结果如下。


修复JSONL接口后，`runs/toolbox-generator-v1-jsonl-fix-20260929` 在执行版本 `cc0cd3c` 上通过真实工具链验收，耗时196.997秒。两次seed42分别产生16条互不重复序列，序列与模型分数一致；所有保护位点及抗原序列保持不变。选择第一条不同于参考的序列用于接口验收（不是人工替Agent制定搜索策略），完成ANARCII编号、Rosetta构建、新AF3预测及15项评分。完整Reward为0/1通过、8项失败：pLDDT0.7194、ipTM0.11、ipSAE0、sc_rmsd22.91Å；不声称结合改进。

63项服务器测试在修复后的版本全部通过（5.348秒）。首次JSONL失败、公开3HTN示例和修复后验收的197个产物文件均镜像本地并核对SHA256。小型报告 `verification/toolbox-generators-v1.json`，工程测试日志 `verification/tests-generators-final-remote.log`。Reward哈希、全部科学实现与AF3协议均保持上一tools发布版本。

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

UTC15:45:27–17:00:29（北京时间23:45–次日01:00），本轮耗时4501.567秒。实际执行两轮规划、4个worker，4份源码/独立参数包均由宿主在无网络、无LLM凭证的新容器重跑。10次内部完整Reward、3次完整外部评分均未通过；第4次外部评分因AF3导出校验报错，原campaign保持failed，completed_rounds=1。不能记为成功完成两轮。

| 方法 | 内部评测次数 | 入选候选 | pLDDT | ipTM | ipSAE | sc_rmsd Å | 外部评分 |
|---|---:|---|---:|---:|---:|---:|---|
| 广域ProteinMPNN联合设计 | 4 | mpnn_joint_native_links | 0.8695 | 0.25 | 0 | 20.82 | 完整，9项失败 |
| 替代实验VHH骨架 | 3 | 8AOM VHH1 | 0.6839 | 0.21 | 0.0110 | 14.87 | 完整，7项失败 |
| 分层界面MPNN | 1 | mpnn_native_framework_rim | 0.5862 | 0.09 | 0 | 20.53 | 原外部失败；此行是内部值 |
| 独立短CDR3骨架 | 2 | 7CZD K105W | 0.8438 | 0.29 | 0.0136 | 16.97 | 完整，8项失败 |

所有完整评分均含全部15项。3份成功外部复核的逐项值与各自入选内部候选完全一致。方法包/独立重跑候选哈希均已核对，3486个原始归档文件和4份经验记录完整镜像。入口为verification/pdl1-generators-long-budget-v1.json；完整比较保存在当前run的supplemental-audit/final-audit.json，原acceptance与修正报告分开保存。

实际搜索不只是更换提示词：首轮MPNN生成多个批次，经编号/结构筛选和4次真实反馈选择方案；替代骨架方向使用8AOM/8AOK实验结构并尝试MPNN。次轮主Agent根据失败反馈提出界面分层和新的短环骨架方向；前者复用父方法、筛64条提案、实测后主动停止，后者阅读前轮方法并采用7CZD，比较原序列与IMGT118芳香支撑突变。后者选择K105W是局部构象偏好，ipSAE/部分界面指标并未改善，不能称为结合提升。四个worker实际耗时16.8–36.6分钟，按研究记录在1–4次实测后停止，预算是上限，不强迫用满。

本轮10次内部评测对应10条不同序列，9条未在前两次运行出现；8AOK VHH6序列曾出现，但此轮换用了自身实验骨架。3条为公开实验来源参考序列，7条为工程改造序列；“本项目首次出现”不是抗体发现或全球新颖性。前两次分别为0/4、0/1，本次原始外部为0/3；没有完整通过率提升证据，且共享历史自适应搜索不属于独立统计重复。参考基线11次内部评测实际为10条唯一序列。

轨迹共6个正式会话及2个误起的嵌套会话。最终审计按每个文件第一条session_meta认定归属，原混合导出保留，补充独立视图。总计至少28,763,273 input tokens（含27,831,552缓存输入）和118,813 output tokens；缓存是输入子集，不相加为总输入。两个中断会话只能提供已记录下限，不估算金额。原报告无法发现归属错误；修正版明确标出覆盖/成本不完整，不把补录冒充原collector输出。

AF3故障为顶层mmCIF与所选样本仅导出时间相差1秒，全精度排名确实选择sample0，两个JSON逐字节一致。修复仅忽略该行时间字段，坐标、残基、模型版本、置信度JSON仍严格匹配；15项公式、阈值与预测协议未变，新export-check锁记录live.py哈希差异，旧锁保持不动。规划会话关闭multi_agent，collector按首条metadata归属，报告支持独立--output，仍沿用原四模块，没有新增服务。

服务器独立目录runs/validation-final-boundaries-20260930通过68项完整测试（5.344秒，含Docker隔离/超时及3项新回归）。真实失败AF3原件也通过修正校验，证据在runs/validation-af3-export-20260930/real-artifact-check.json。修复提交20b2db0随后部署，206个文件逐项核对；测试快照与提交的可执行代码/配置逐字节一致。


修复后仅补测原先失败的同一候选：runs/validation-af3-export-recheck-20260930，执行20b2db0，158.606秒。从同一独立重跑PDB和候选JSON出发，全新AF3推理及完整15项评分完成，仍0/1通过、8项失败，全部数值与原内部评分一致。52个补测文件完整镜像并核对哈希。候选、设计PDB、Reward/计算器/协议哈希均未改变；没有启动新Agent搜索或恢复原campaign。

原统计保留为failed、3次完整外部评分0通过；另外1次独立修复验证0通过。合并证据可说明4份提交方法均已有完整计算评分，但不能将原实验改写成成功完成。本次工程整理、受控真实运行、轨迹/成本审计与修复验收已完成；固定v1仍未获得通过候选，已知阳性与无MSA/无模板协议的适用性仍是科学限制。下一步若继续科学搜索，应单独决定预测协议校准或新增设计能力的版本与预算，不能默认无限续跑。

## 2026-09-30：对“Reward 全部不通过”的实际取证

针对“可能是提交 review 出错、主 Agent 没有真正改提示词”的疑问，直接检查本轮原始产物，没有只依赖汇总代码。

- 4 个任务的 native user 输入都包含对应 `plan.json` 中主 Agent 生成的 `task.prompt`；第二轮确实收到上一轮的逐项结果和方法包。主 Agent 可以改写下一轮子 Agent 的 prompt，runner 会将它原样放进 native worker 输入。
- 对 15 份 Reward 报告，旁路脚本不导入 kangti 评分实现，直接检查 candidates、设计 PDB、AF3 input、最高 full precision 样本、confidence JSON、ipSAE 表和结构链序列。4 条提交→隔离重跑→独立评分链均序列/结构一致，15 项门槛判定全部复核一致。没有发现“候选本来好、提交 review 时被换坏”的证据。
- 直接调用官方 AF3，不经过 Reward 包装器，对未改造的已知结合体 KN035 运行 AB/BA 两种链顺序、两个 seed、每 seed 两个 sample。两种链顺序结果一致；最佳样本的全复合物 pLDDT=0.4326、ipTM=0.10、PAE=20.61 Å，其他 seed 也只有 pLDDT 0.440–0.446、ipTM 0.09。原 KN035 同协议报告与该直接调用一致。因此低分不是 review 汇总读反，也不是链顺序错误。
- 这说明当前输入/预测协议未恢复 KN035 的已知复合物。它不能证明整个评分器失效，也不能确定 MSA、模板、构建体或采样哪项是原因。Reward v1 可作为明确标注的计算反馈；十五项 AND 包含设计约束，不能直接等同于结合判定。后续实验校准见[校准记录](reward-calibration.md)。

这次取证也暴露了流程弱点：原提示词鼓励“没有新机制就停止”，可能使子 Agent 在少量失败后过早收尾。已修改 planner/worker 提示：允许同一假设下的有界批量采样和局部搜索；停止必须写明已覆盖范围、连续反馈、停滞证据和剩余预算；不能只因 1–2 次失败就宣布方向耗尽。修改未改变 Reward 公式、阈值、AF3 输入协议或历史实验记录。d9987db 已在服务器部署，207 个文件核对；68 项测试中 67 通过、1 项 Docker 测试跳过（更正此前“68 项通过”的表述）。完整取证索引：`verification/forensic-review-20260930.json`。

后续先做输入和实验标签对齐，再固定候选比较预测协议。已知结构是结构对照，不能替代有匹配 assay 的正负标签；带已知结合答案的模板也不能算盲测。此前“失灵仪器”的说法超出证据，予以更正。校准数据、论文/代码差异与首批诊断见[Reward 校准](reward-calibration.md)。

2026-09-30 的 Reward 协议校准已给出明确结果：target MSA 提高七个论文阳性的置信条件保留，但在 11 个有明确实验标签的匹配负例中，固定第一个 seed 仍有 3 个满足全部 14 项可计算条件（原设计 RMSD 不可用）。当时因此暂停搜索。随后用户明确采用湿实验最终验证，现已部署 v2 并恢复单轮有界 campaign；阈值未放宽。[校准记录](reward-calibration.md) 保存结果和下一步。
