# 抗体 workflow 轨迹合成项目 review

审查日期：2026-10-01。当前代码：`releases/13320222056e`（commit `13320222056e3c7281235f8820f41b79633a7094`）。本次审查代码、配置和现存运行证据；没有修改实现，没有启动新探索或 AF3 推理。

项目已经实现了探索、原始日志归档、方法冻结、干净环境重跑和宿主评分。对于“将探索历史用于 workflow SFT”的目标，主要缺口是如何把这些证据变成上下文正确、行为值得模仿、来源可隔离的训练样本。无需等到所有科学问题解决才开始小规模采集，但不宜直接把 `conversation.jsonl` 或最终 Reward 通过的整条轨迹送去训练。

## 检查范围与观测

- 阅读了 agents、campaign、records、runtime、scoring 和 tools 的主链路及生产配置。
- 使用 biology 环境执行现有 unittest：103 项，102 项通过、1 项 Docker 测试跳过；日志在 `/tmp/kangti-review-unittest-20261001.log`。这不包含新 GPU 计算或新的 Docker 集成实测。
- 在顶层 `kind=antibody` campaign 中统计到 57 个任务的最新 status：48 个 evaluated、4 个 workflow_failed、4 个 runtime_failed、1 个 worker_blocked。该数字混合不同历史协议，仅说明运行覆盖，不能合并解释科学成功率。
- 48 个 evaluated 任务中有 6 次最终过筛；按 target 和序列去重后只有 1 个：PD-L1 的 frame-045。
- 扫描到 83 份 planner/worker 原生轨迹 manifest，均标记 captured；其中 6 份含 compaction，1 份存在未配对的可见工具调用。未配对样本来自被取消的历史任务，不据此声称正常完成任务也存在同类损坏。

## 1. P1：历史独立评分报告有索引，但在容器内不可读（已确认 bug）

代码位置：[planning.py:88](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/planning.py:88)、[tasks.py:58](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/tasks.py:58)、[evidence.py:125](/data/fenyiliu/kangti/releases/13320222056e/kangti/records/evidence.py:125)。

`summarize_task()` 给出 `attempt/evaluation/reward-report.json`、任务 status 和 trajectory 的指针，但 planner 的挂载列表主要包含历史 `attempt/work/`；worker 的列表增加了方法 bundle 和 replay workspace，仍未包含历史独立评分目录。兄弟目录不会因挂载 work 而可见。

最近四个抗原的 feedback campaign 第二轮，都存在读取独立报告时报 `FileNotFoundError` 或 `No such file or directory` 的真实日志。例如：

`runs/il4-feedback-exploration-20261001-2026-10-01T095831.179608-0000/round-001/planner/attempt-01/control/conversation.jsonl`

该 planner 读取的两份上一轮独立报告在宿主确实存在，但不在其记录的 mount 覆盖范围内。当前摘要只保留通过率和失败规则计数，不能替代完整数值反馈。

影响：下一轮只能依赖内部报告、摘要或 agent 自己的解释，难以核对独立复核；还会采集大量由环境错误导致的无效查找和修复行为。

建议：统一由证据索引生成最小只读挂载集合，将需要读取的宿主报告、status 和相关方法文件明确纳入；补一个真实容器中的“按索引读取独立报告”测试。

## 2. P1：当前 conversation 导出不是上下文忠实的 SFT 样本（已确认缺口）

代码位置：[trajectories.py:42](/data/fenyiliu/kangti/releases/13320222056e/kangti/records/trajectories.py:42)、[report.py:35](/data/fenyiliu/kangti/releases/13320222056e/kangti/records/report.py:35)。

`collect_native()` 只提取 response_item 中的 message 和工具调用/返回。它统计 compaction 次数，却丢弃压缩时的 `message`、`replacement_history` 和窗口信息，并把压缩前后消息直接连接。6 个真实会话已经触发该路径；原始日志仍保留这些信息，可以离线重新构建。

此外，captured 条件仅是“匹配到文件且 JSON 可解析”，没有检查调用/返回配对或对话结束状态。用临时合成输入复现了：只有一个未返回工具调用并包含 compaction，仍得到 captured，导出中也没有压缩摘要。当前 acceptance 主要验证哈希和索引，不能证明样本适合训练。

抽查原始记录还发现：基础指令在 session_meta 中；reasoning 条目含 encrypted_content 且 summary 为空。不能把当前导出解释为完整、可读的推理链。

建议：保留原始证据层，单独实现 SFT 构建层；按实际上下文窗口切分并恢复窗口起点的可见上下文，恢复必要的基础指令，记录工具契约/版本，并校验调用顺序、配对及中断尾部。区分 captured、conversation_valid、sft_eligible。目标是训练可观察的操作和解释，不伪造缺失的推理文本。

## 3. P1：最终候选通过不能给整条搜索过程贴正例标签（已观察到数据集中）

代码位置：[evaluator.py:33](/data/fenyiliu/kangti/releases/13320222056e/kangti/scoring/evaluator.py:33)、[experience.py:85](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/experience.py:85)。

现有 6 次最终过筛都对应同一个 frame-045 序列。最近 PD-L1 feedback campaign 的 3 个过筛任务，answer 明确写了“新候选未通过，最终复用历史通过候选”。这属于诚实的保底交付，不能解释为三条成功发现新抗体的方法。

例如：

`runs/pdl1-feedback-exploration-20261001-2026-10-01T100511.747124-0000/round-000/tasks/r0_pdl1_cdr3_interface_feedback/status.json`

当前 training_admission_allowed=false，尚未自动发生错误训练准入。风险在于将来直接启用以 final pass_rate 为核心的过滤：大量失败搜索可因为回退到旧答案而整体成为正例，模型会过度学习复用固定候选或冗长试错。反过来，最终未过筛也不能说明所有中间决策都不值得学习。

建议：分开记录科学结果、方法可执行性和过程质量；增加“新候选发现/历史候选复核/失败诊断”来源标签。按反馈后的决策片段选择示范，保留必要失败上下文，对重复候选及共同祖先轨迹限制权重。cohort 已有序列去重统计，应把相应来源信息带入训练样本，而非只在报告端去重。

## 4. P1：共享经验库没有训练/评测隔离（训练前的设计缺口）

代码位置：[experience.py:67](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/experience.py:67)、[engine.py:92](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/engine.py:92)。

检索过滤 target_id、Reward hash、当前 run 和证据完整性，但没有 split、评测隔离或数据截止时间。这样做适合持续探索，但不同 run 并不独立：后发任务可以看到已有答案、完整 workspace 和生成代码。更换 task_id 或清空 parent_task_id 也不会消除通过经验检索引入的依赖。

目前没有看到实际训练集/测试集导出，因此这是需要提前解决的泄漏风险，不是已发生的测试集污染结论。

建议：先明确要评测同靶点继续优化还是新抗原泛化，再决定划分单位。按任务/方法祖先和检索依赖分组；新抗原泛化还需考虑抗原家族及 binder 相似性。评测运行使用隔离经验库或允许列表和固定截止时间，不能仅在采集结束后随机拆分 JSONL。

## 5. P2：交付契约错误到探索结束才暴露，缺少廉价预检和修复机会（已观察到损耗）

代码位置：[tasks.py:187](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/tasks.py:187)、[methods.py:44](/data/fenyiliu/kangti/releases/13320222056e/kangti/campaign/methods.py:44)、[registry.py:33](/data/fenyiliu/kangti/releases/13320222056e/kangti/tools/registry.py:33)。

最近四个已完成 feedback campaign 共 16 个任务，其中 3 个 workflow_failed：两个 parent_sha256 不匹配，一个把保留的 bundle 元数据文件列入 files。检查本身是正确的；问题是它们在 worker 完成昂贵探索并退出后才执行，worker 无法根据验收错误修复交付。

证据分别位于最新 IL-20 的 `r1-il20rb-fold-preserving-specificity`、PD-L1 的 `r1_pdl1_support052_context_rescue` 和 IL-3 的 `il3-r0-scaffold-architecture` status.json。

建议：提供不消耗 GPU 的提交预检，提前检查 manifest、父 hash、文件清单及候选基本格式；正式验收后允许一次有界交付修复。科学上的失败与打包失败应分别记录。

## 对 Reward 和独立复核的解释边界

内部探索与最终评分采用相同锁定协议和固定 AF3/Rosetta seed。干净环境独立重跑可验证方法交付及排除 agent 自报分数，但不是未见条件下的泛化评估或实验结合证据。项目文档已经明确这一点，不应把它误报为现有实现 bug。

对于 workflow SFT，可以继续用当前计算筛选反馈，同时用单独的过程质量标准选择训练片段。未来若要宣称设计能力提升，需要设置独立的任务/经验隔离评测；若要宣称抗体具有生物活性，需要相应实验支持。

## 建议执行顺序

1. 修复历史证据访问，并提供廉价提交预检，减少继续采集时的工程噪声。
2. 从现有日志构建少量人工可逐条核对的 SFT 样本，覆盖正常、compaction、中断、候选复用与失败恢复；验证可见上下文、工具接口和监督位置。
3. 冻结第一版样本质量准则、来源/去重规则及评测隔离策略，再扩大采集规模。

无需推倒现有编排架构。已有版本快照、原生日志、固定输入和独立方法重跑，为补全上述数据层提供了可用基础。
