# 实现地图

schema-2 Lab 采用单一对象合同，没有旧 journal 或 CLI 兼容层。V4 是唯一现行正式评价；原 V5 面板执行路径已移除，Mol-1 独立适配代码在 `biology/mol1.py`。

| 文件 | 职责 |
|---|---|
| `lab/domain.py` | Candidate、Structure、CandidateSet、Prediction、Measurement、Evaluation、Job 等纯记录 |
| `lab/store.py` | 带校验链的 append-only 事务；跨进程锁、原子验证、不可变科学对象 |
| `lab/contract.py` | 用户控制的 V4/target/site 合同冻结及哈希验证 |
| `lab/workspace.py` | schema-2 工作区和内容寻址文件存储 |
| `lab/lab.py` | 实验、导入、批次登记、对象解析、摘要；不含搜索策略 |
| `lab/registry.py` | 统一操作目录、参数校验、JSON schema、能力说明和实测成本 |
| `lab/operations.py` | 统一入口：规范化请求、校验实验、选择动作处理器 |
| `lab/actions/` | 按科学动作组织的纵向工作流：generate、structure、predict、evaluate、inspect |
| `lab/runtime/` | 动作共享的执行上下文、工具调用边界、错误和产出合同 |
| `lab/jobs.py` | 持久 Job、幂等、独立 runner、阶段/心跳、取消与失联恢复 |
| `lab/views.py` | 只读紧凑/表格投影，候选与结构/评价/来源关联；完整 JSON 仍可查询 |
| `lab/facts.py` | 候选、结构、评价、预测及父代变化联表；硬门/参考属性和缺失测量根因 |
| `lab/transparency.py` | 物理机制说明、缓存复用归因、历史解释标签 |
| `lab/interaction.py` | 按会话记录连续重复调用；忽略心跳与缓存访问，不写科学结论 |
| `lab/discovery.py` | 批次新增/复用反馈；验证已有 IMGT 编号，描述相对通过参考的 CDR 编辑距离，不改变 V4 |
| `lab/history.py` | 同靶点经验来源、启动时 journal 边界、授权 campaign 读取与显式输入导入 |
| `lab/queries/` | 事实经验查询与研究日志查询；启动摘要单独选取少量事实示例 |
| `lab/provenance.py` | 预测坐标身份与同序列派生关系检查；转换不能清除来源，新序列设计保留父代 |
| `lab/api.py` | 受限操作 API；拒绝任意 argv、阈值覆盖和手工 verdict |
| `lab/server.py` | campaign 专属 socket 服务，持有正式写权限 |
| `lab/cli.py` | 与服务共用 API 的命令行客户端 |
| `lab/launch.py` | 创建 campaign，启动可信服务和只读 Agent 容器 |
| `lab/harness.py` | DSH 模型配置生成 |
| `lab/cancellation.py` | 跨嵌套进程的取消信号 |
| `lab/diversity.py` | 描述性序列多样性；不改科学判据 |
| `lab/tools/` | 现有固定模型适配器，内部调用，不是第二套 Agent CLI |
| `tools.py` / `biology/operations.py` | 固定科学计算进程边界 |
| `biology/measure.py` / `rules.py` | V4 测量与判定，科学算法保持原样 |
| `biology/prediction_cache.py` | 按真实序列与预测条件缓存 AF3 原始产物，跨进程锁与内容校验 |
| `biology/model_metrics.py` | 模型原生置信度的链映射与尺度校验 |
| `compute/controller.py` | 计算队列、持久 lease、worker 心跳与重启恢复 |
| `compute/client.py` | 可信进程的计算池客户端；重连、取消与阶段反馈 |
| `compute/worker.py` / `resident.py` | 通用进程和常驻预测器执行 |

Agent 的可写目录是 scratch 和 harness 自己的会话数据。项目实现、正式合同和 journal 只读；用户凭证与 compute 凭证不混用。CLI 从只读 client descriptor 取得服务地址及 token 路径，避免依赖被 harness 清理的环境变量。

新事务按整笔验证后写入。Candidate 身份只取决于序列；每次结构/预测有来源与独立身份。CandidateSet 保存父代与来源，避免同一序列再次产生时覆盖旧来源。Evaluation 必须带提交 Structure 和 contract hash。正式评价按候选/结构加锁并复用完成结果；不同姿态共享序列级 AF3 Prediction，缺失预测仍最多六条合批。缓存位于 campaign 的 `artifacts/prediction-cache/`，覆盖 AF3、编号、ipSAE 和预测几何；`sc_rmsd` 按设计分别计算。预测缓存键包含实际序列/MSA、种子及 AF3 配置，预测几何键还包含靶点/hotspots、完整协议和实现哈希。

`lab/operations.py` 只做路由。每个 `lab/actions/<action>.py` 负责一个科学动作的完整工作流，包括输入解析、工具调用和对象发布；`lab/runtime/` 提供 `ActionContext`、`ToolRunner` 和统一的 `ToolFailure`/`outcome`。新增动作时先放入 `actions/`，只有跨动作的执行语义才进入 `runtime/`，不要把科学分支重新堆回入口。

EvaluationUse 是请求归因记录，保存本次返回的评价是否复用，不增加科学评价或候选计数。Job 幂等重放和评价命中都输出复用标记；JSON、compact、brief、table 均保留关键提示。`show results` 使用单一 `{summary, matching_rows, rows}` 合同，没有旧列表格式投影。历史记录未保存 Prediction ID 时明确标为未记录，不猜测其共享关系；旧运行不改写，不自动迁移旧预测缓存。

控制器状态文件与事件日志只用于计算调度，不是科学结果的第二事实源。失联 Job 不自动重新生成，重试需显式 new-attempt；同输入 Reward 已保存的测量在严格哈希匹配时可继续。

测试：`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests`。

Store 的进程内缓存只保存可重建视图：未变日志直接复用；追加时验证旧字节前缀及新事务链，只重放新增事件；替换/截断回到完整重放。缓存没有磁盘写入口，journal 仍是唯一事实源。

`Store.boundary/read_at` 为靶点经验池提供带校验链的历史前缀。启动器写入只读 `inputs/history.json` 并在 session 保存副本；Agent API 不能扩展来源目录。默认共享同靶点此前记录，受控 cold 对照显式隔离。经验查询只读取事实，原始科学记录不改写；历史输入复用通过 `import --kind history` 重新登记来源，正式评价不跨 campaign 冒领。

事实与解释各有固定读取语义：`show history` 查询事实，`show journal <campaign-id>` 按记录创建时间分页读取 Experiment/Note。分页后才投影日志正文，不向事实查询附加解释。两者共用授权来源与冻结边界。启动摘要直接按每个结构的最新评价选择少量示例，不调用完整 history 查询再截取第一页。journal 查询是研究记录视图，不是原始 `journal.jsonl` 事务导出。
