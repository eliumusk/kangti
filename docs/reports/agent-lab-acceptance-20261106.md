# Agent / Lab schema-2 重构验收

日期：2026-11-06（北京时间）。基线为 `89d4246`，实现分支 `codex/lab-refactor`。本次采用直接切换，不保留旧 journal/CLI 兼容代码；旧 runs 原样留档，历史输入经显式 import 复用。

**五项约定场景通过。** 这是接口、执行和权限验收，不是抗体科学性能提升结论。真实验收的 6 个 V4 候选结果均为 fail，未制造 pass。

## 交付内容

- 六个科研入口：inspect、generate、structure、predict、measure、evaluate；五个配套入口：tools、show、import、experiment、job。
- Candidate 只表示序列；Structure、Prediction、Measurement、Evaluation 与 CandidateSet 有独立 ID。生成器输出自动登记，按 ID 传递；来源、父代、坐标 hash、模型适配代码/manifest hash 和合同 hash 保留。
- 一笔事务校验整批关联后 append/fsync，不留下半批科学对象；不可变对象不能原地覆盖。一个序列的多个姿态不增加独立序列数。
- Execution 和 production 分开；正式科学 verdict 只存在 Evaluation 中。零候选、输入错误、工程错误、取消、未完成、科学 fail 不混写。
- Job 持久化、幂等请求、独立 runner、阶段/心跳、取消、失联识别和部分结果保留。正式评价对候选/结构加锁避免不同请求重复测量；不同序列保留 AF3 原生合批。
- 计算池持久保存排队任务与活动租约，控制器重启后 worker 可完成原任务；取消传播到实际子进程。
- Agent 通过 campaign 专属 Unix socket 调用受限 Lab API；Docker 只读挂载规则、代码和正式状态，scratch 可写。没有任意 argv、阈值覆盖、手动 verdict API，也不向 Agent 提供计算池凭证。
- V5 活动评价/面板代码删除；Mol-1 独立适配从 V5 文件中提取。活动科学上下文统一 V4，V5 shadow target 拒绝启动；规则数值和测量算法不改动。

## 五项验收

| 场景 | 结果 | 证据 |
|---|---|---|
| 1. 生成到评价无需胶水脚本 | PASS：RFantibody → 自动 CandidateSet → V4；MPNN → sequence-only set → repack → V4；还跑通 3 条不同序列的合批评价 | `acceptance-tracking.json`、`acceptance-summary.json` 和 campaign journal；生成/结构/评价都通过相同 API，调用者只接收与传递 ID |
| 2. 公开起点可追溯 | PASS：导入准备好的公开 PDB 8QF4 ARC/H11，保存来源；真实 DSH 搜索 RCSB/PDBj 成功，并登记 Evidence | imported set `set-72c692069cf541a9`；Evidence `evidence-d562d1f2b21343a1`；网络验证文件和原始 DSH 会话 |
| 3. 状态语义准确 | PASS：真实 BindCraft2 正常结束但零 accepted，记 succeeded+empty；无效 MPNN 位点记 invalid_input；ESMFold2 依赖缺失记工程失败；V4 fail 仍为 succeeded；取消记 cancelled | `job-e33a2abf03384d7a`、`job-6df2ca8e89bd4856`、`job-06fb8d3e69b74d58`、`job-4e13e2b5cf16419c` 及正式 Evaluation |
| 4. 跨 session 恢复与运行控制 | PASS：不同进程读取/等待相同 Job，同幂等键并发提交只产生一个任务；真实计算池执行中重启 controller，保留同一 lease 并完成；真实运行任务取消后子 PID 消失 | 新 Job/API 测试，`pool-restart/report.json`；多次 DSH session 均查询到同一批历史 Job |
| 5. V4 不变与规则权限 | PASS：真实 Docker 拒绝写规则、代码、合同、journal；API 拒绝伪造 verdict、任意 argv 和 threshold；原始 V4 测量重放与旧判定逐项一致 | `test_lab_isolation.py`、最终测试日志、`scratch/v4-parity.json`；6 个真实评价重放一致 |

## 真实执行规模与时间

验收 campaign：`runs/20261106-lab-refactor-acceptance-001`，`kind=test`，ARC N-lobe/H11 单 site。

| 操作 | 结果 | 约耗时 |
|---|---|---:|
| MPNN 小批序列生成 | 2 个输出、1 条唯一序列，随后按候选 ID 去重使用 | 6.5 秒 |
| RFantibody 1 backbone × 1 sequence | 1 个可登记候选及结构 | 59 秒 |
| seed / repack / RFantibody 的单候选 V4 | 三次正常完成，均 fail | 每次 46–47 秒 |
| BindCraft2 1 trajectory | 正常完成、0 accepted，succeeded+empty | 273 秒 |
| ESMFold2 修复后 | Measurement：距离分布派生指标，无结构/正式 verdict | 37 秒 |
| Mol-1 | Prediction + 结构 + 原生/界面指标 | 105 秒 |
| Chai | Prediction + 结构 + 原生指标 | 77 秒 |
| AF3 独立预测 | Prediction + 结构，无正式 verdict | 40 秒 |
| MPNN 较高温度 4 条输出 | 3 条唯一序列，自动去重后 repack | 8 秒生成 + 16 秒 repack |
| 三条新序列 V4 合批 | 一批 3 条，全数完成，均 fail | 103 秒 |
| 运行中 MPNN 取消 | cancelled，无科学 verdict | 约 2 秒收尾 |

这些时间是单靶点本次调用的 wall time，不是所有输入的性能保证。V4 已在 Stage-I 失败的候选没有强制支付全部后续几何成本；完整几何链仍由现有科学测试覆盖，本次不是正例/湿实验有效性验证。

## V4 一致性证据

`reward_v4.json` 与 `89d4246` 完全相同，SHA256：

`690a1f8bf92bb5b5d3d822b1f26133de5c414f30e92897825687ffcc10bf517d`

`measure.py`、`rules.py`、`geometry.py`、`biology/operations.py`、锚定卡没有科学修改。将六个真实 Evaluation 的原始 `request.json` / `metrics.json` 同时交给基线与当前判定代码，完整报告相等。对已完成结果只在 candidate + submitted structure + frozen contract 匹配时复用；不拿独立预测替代正式测量。

## 实际发现并修复的工程问题

1. Docker bridge 无法访问宿主服务端口：Lab 客户端改用只读挂载的 campaign 专属 Unix socket，不依赖宿主端口连接。
2. DSH 原生扩展需要可执行的临时缓存：容器 `/tmp` 允许 exec，仍为独立 tmpfs，代码/规则/正式数据继续只读。
3. DSH 过滤 TOKEN 名称的环境变量：客户端改读只读 `inputs/client.json` 中的 socket/token 路径。最后一轮真实 DSH 不需手动补变量。
4. DSH 凭证文件需要 `version: 1` 格式：仅复制本次聊天/搜索所需凭证，结束后移除临时凭证副本，不复制运维/worker 凭证。
5. ESMFold2 原来从用户 home 借用 safetensors；工具使用隔离 HOME 后无法导入：将仓库已有固定 0.8.0 wheel 安装到专用 venv，重跑 Measurement 成功。失败记录保留。
6. 多 site 的 BindCraft2 默认热点此前取第一个 site：现在读冻结合同。IL20 两个 site 测试分别得到 `36,39,43` 与 `83,86,90`。

## 验证范围与限制

- 全套单测/集成测试覆盖数据事务、对象合同、V4 科学计算、API/CLI、模型适配、计算池、跨进程 Job 和真实 Docker 权限测试。最终 **173 项通过（20.792 秒）**，输出见 `scratch/final-tests.log`。
- 新 DSH/Qwen 会话完成五次原生工具调用，其中一次 web_search 成功，来源已入库。没有通过 Agent 口头总结代替验证：已解析原始 DSH tool/result，`is_error=false`。
- 当前真实生成测试覆盖 RFantibody、MPNN、BindCraft2；BoltzGen、IgGM、Germinal 保留适配器合同测试，本次未重新执行全部大型生成任务。当前独立预测 AF3/Chai/Mol-1 及 ESMFold2 均真实执行成功。
- 新隔离 launcher 的真实 Agent 测试使用 DSH；Codex 分支使用同一容器/API 边界，但本次没有另起付费 Codex 推理验收。
- 本次实际计算池重启探针在本机真实 worker 上执行。跨节点 transport 的既有测试继续通过，本次没有为每个远端节点重新进行 GPU 健康认证。
- 旧 schema 数据未迁移、未重写；原始历史文件可由维护人员阅读并显式导入。新 Lab 拒绝旧 campaign，不保留 aliases。

## 证据文件

- [验收汇总](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/scratch/acceptance-summary.json)
- [Job 与对象索引](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/scratch/acceptance-tracking.json)
- [原始事务 journal](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/journal.jsonl)
- [V4 一致性重放](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/scratch/v4-parity.json)
- [计算池重启与取消](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/pool-restart/report.json)
- [原始网络工具核验](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/scratch/network-verification.json)
- [最终 DSH 会话输出](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/launches/launch-8d330043b396/console.log)
- [最终测试日志](/data/fenyiliu/kangti/runs/20261106-lab-refactor-acceptance-001/scratch/final-tests.log)

## 收尾

本次测试已无 queued/running 科学任务；临时 Lab 服务停止，测试复制的聊天/搜索凭证和 token 已删除；8 张本机 GPU 恢复约 1 MiB 显存占用。保留正式验收产物和日志。实现提交包括 `c2bf327`（实施合同）、`7bfe021`（取消兼容）、`2efa4bd`（schema-2 核心）、`7fbfb90`（执行与隔离加固）；最后的边界修补和本报告另行提交。
