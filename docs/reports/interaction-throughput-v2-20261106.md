# 工具交互第二轮改进

根据三模型实际探索的调用记录，保留 Agent 的科学自由，系统承担固定机械工作。本轮不增加自动挑父代、自动选择生成器或强制多模型筛选。

## 实现与验证

- 新会话默认 compact JSON；完整记录 `--format json`，任务表 `--format table`。来源、指标、正式状态仍可查询，不截断 ID。
- Candidate 紧凑视图关联已有结构、父代/源骨架、最新评价；新任务初始化即登记 seed，summary/target 返回可调用的 ID。
- `job wait-many` 支持 any/all、游标去重，客户端封装最长 1 小时的等待，服务每次最多 60 秒。取消、失败、未完成不会被隐藏。
- Germinal 解析固定 wrapper 的 caught-exception 标记与运行汇总，退出码 0 但轨迹崩溃且零产出时记为失败；有可用产物同时存在错误则明确 partial 并保存证据。CUDA 警告本身不直接判失败。
- journal 仍是唯一事实源。进程内只读缓存验证文件身份和旧前缀，追加时只重放新事件；外部写入/修改测试覆盖，返回值与缓存对象隔离。
- 新 20 靶点 supervisor 固定 manifest、模型、任务、代码版本及输入合同；记录起止快照，结束后取消未完成 Job 并清理 session 服务。

独立 worktree 全量回归：**187 项通过，21.015 秒**。从真实旧 campaign 做只读查询测量：

| campaign | 完整 job list | 紧凑 job list | 首次读取 | 缓存后读取 |
|---|---:|---:|---:|---:|
| Qwen | 131,334 bytes | 24,505 bytes | 0.317 s | 0.069 s |
| GLM | 111,336 bytes | 11,886 bytes | 0.442 s | 0.087 s |
| DeepSeek | 176,881 bytes | 32,702 bytes | 0.339 s | 0.049 s |

这是查询实测，不直接代表研究质量提升。两个 DeepSeek Germinal 原始日志分别识别出 8/8 条 design crash；不再将其解释为正常科学筛除。

## 常驻资源决策

此前三模型的 307 个池请求全部是 process，没有 Mol-1/ESMFold2 调用；专用 worker 没有任务并非漏调度。下一轮使用通用 worker，取消提前占卡加载，不实现动态卸载/抢占常驻模型的复杂策略。存在重复调用与足够加载开销证据时再启用已有常驻能力。

Germinal 当前实际日志提示 CUDA/cuDNN 与驱动兼容问题。本轮修复的是错误语义，并没有伪称已修复环境或换了科学实现。失败信息足以让 Agent 放弃不可用方法，环境升级另行验证。

## 旧三模型停机

用户明确要求停止旧 session。三条 cold 均完整结束；warm1 在用户停止边界中断，warm2 未开始。已取消未完成科学 Job，停止 Agent 容器、15 个 worker、controller 和采样进程。两节点共 16 卡恢复约 1 MiB 显存占用。保留已完成对象和不可变评价，不将中断 warm 计为完整一轮。

停止边界与结果：`runs/20261106-three-model-cold-warm-001/user-stop-before.json`、`user-stop-after.json`、`user-stop-jobs.json`、`workers-at-user-stop.json`。累计唯一通过数为 Qwen 73、GLM 19、DeepSeek 74，包含 cold 和部分 warm，不作完整轮次排名。

## 新实验

`runs/20261106-qwen20-open-001/manifest.json` 指定 20 个不同抗原/site，Qwen3.8-Flash，同一工具版本，每会话最多 7,200 秒。输入全部初始化校验通过；15 张通用卡通过重新健康检查，node006 GPU7 本次探针异常，排除，不计可用容量。GPU/CPU/队列采样分别记录；不能把 worker 占用率等同于 GPU 运算利用率，也不保证只靠增加会话就会持续 100%。
