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
| `lab/operations.py` | 科研动作编排、模型产物自动登记、批量 V4 评价 |
| `lab/jobs.py` | 持久 Job、幂等、独立 runner、阶段/心跳、取消与失联恢复 |
| `lab/views.py` | 只读紧凑/表格投影，候选与结构/评价/来源关联；完整 JSON 仍可查询 |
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
| `biology/model_metrics.py` | 模型原生置信度的链映射与尺度校验 |
| `compute/controller.py` | 计算队列、持久 lease、worker 心跳与重启恢复 |
| `compute/client.py` | 可信进程的计算池客户端；重连、取消与阶段反馈 |
| `compute/worker.py` / `resident.py` | 通用进程和常驻预测器执行 |

Agent 的可写目录是 scratch 和 harness 自己的会话数据。项目实现、正式合同和 journal 只读；用户凭证与 compute 凭证不混用。CLI 从只读 client descriptor 取得服务地址及 token 路径，避免依赖被 harness 清理的环境变量。

新事务按整笔验证后写入。Candidate 身份只取决于序列；每次结构/预测有来源与独立身份。CandidateSet 保存父代与来源，避免同一序列再次产生时覆盖旧来源。Evaluation 必须带提交 Structure 和 contract hash。正式评价按候选/结构加锁并复用完成结果；AF3 合批仍保留，最多六条不同序列进入一批。

控制器状态文件与事件日志只用于计算调度，不是科学结果的第二事实源。失联 Job 不自动重新生成，重试需显式 new-attempt；同输入 Reward 已保存的测量在严格哈希匹配时可继续。

测试：`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests`。

Store 的进程内缓存只保存可重建视图：未变日志直接复用；追加时验证旧字节前缀及新事务链，只重放新增事件；替换/截断回到完整重放。缓存没有磁盘写入口，journal 仍是唯一事实源。
