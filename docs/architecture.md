# 架构与模块职责

## 主链路

`CLI → campaign.engine → Planner / TaskExecutor → agents + tools → methods 重跑 → scoring.measure → records.evidence`

`engine.py` 只协调 campaign 生命周期、轮次、并发、取消与总体预算。`planning.py` 负责计划及格式验证；`tasks.py` 负责单任务状态、提交收尾、独立重跑和证据落盘；`methods.py` 冻结并重跑提交的方法；`experience.py` 检索和保存历史经验。任务结果的解释集中在 `records/evidence.py`，避免报告模块反向依赖调度器。

| 模块 | 负责 | 不应包含 |
|---|---|---|
| campaign | 策略执行、轮次、任务与经验 | 具体科学指标公式、工具参数解析 |
| agents | 模型后端、容器会话及原始轨迹 | Reward 判断、探索策略 |
| tools | 工具发现、参数、调用记录、昂贵调用预算、适配器 | Planner 轮次逻辑 |
| scoring | 科学测量、规则判断、协议锁 | Agent 提示词、生产启动逻辑 |
| records | 快照、事件、轨迹、状态、报告 | 启动新探索或科学计算 |
| runtime | 进程树、容器隔离、GPU 租约、时间预算、发布 | 抗体策略和指标定义 |

依赖原则：生产包不能导入 `research`、`tests`、`scripts`；工具和评分不反向导入 campaign；records 不反向导入 campaign。`tests/test_engineering_boundaries.py` 保护这些边界。基础 JSON/路径/原子写入工具留在 `kangti/io.py`，避免为了目录整齐制造额外抽象。

## 配置和版本

运行配置只有三个需要理解的层次：

- `configs/campaigns/*.json`：本次做什么。共享模型、预算、轮次和工具评估入口在 `exploration-base.json`；PD-L1、IL-3、IL-20 的具体 campaign 选择靶点、固定 Reward、GPU 和覆盖要求。
- `configs/environments/biology.json`：在哪里、用什么执行。容器、GPU、安装的工具与环境路径、AF3 计算器在这里。
- `configs/targets/*.json` 和 `configs/rewards/*.json`：独立复用的科学对象与评价协议。同一抗原可有多个表位 target；容器按本次协议挂载相应 MSA，环境 profile 不绑定某个抗原。

`configs/releases` 记录评分实现锁，`configs/series` 表达重复采集批次。配置合并拒绝片段冲突；运行保存每个源文件的哈希及最终配置。环境 profile 中新加探索工具不会自动使科学锁失效；计算器、编号版本、测量实现或 Reward 变化会被科学锁检查。

版本分为两层：

1. 科学协议：Reward JSON、计算器与编号环境、相关实现与目标 MSA 的接口锁。调整工具或编排不应迫使科学 Reward 改版本；科学含义变化应另立 Reward/锁。
2. 工程部署：Git commit 和全部文件哈希。正式 launch 校验版本，归档源码，并在 `execution.json` 固定源码路径。

## 运行证据

`runs/<campaign>/` 保存配置、Reward、源码、输入与原始会话。每轮独立目录；任务保留状态和每次 attempt。工具产物留在工作区，提交的方法冻结后在独立目录重跑。原提交与重跑候选的 ID、序列必须一致；agent 自报指标不能代替独立评分。

`state.json` 的截止时间在启动时持久化；进程崩溃或恢复不会重新获得整段预算，停机时间也计入墙钟预算。`status` 动态读取任务记录，分别展示方法交付、独立评估和计算过筛。

## 保留的现实边界

当前仍是文件系统编排器，没有引入数据库、队列或服务平台。单任务执行器同时串联若干步骤，后续出现第二种真实执行流程再抽象；科学工具适配器仍依赖现有环境和目标配置。普通取消/超时会清理嵌套子进程与容器，直接 SIGKILL 或机器掉电仍需运维核查。历史方法若直接导入旧 Python 模块，需要按迁移说明更新，公共 `kangti tools` 接口保持一致。

## 开发时从哪里进入

| 需求 | 入口与修改范围 |
|---|---|
| 调整模型、轮次、探索预算 | campaign JSON；无需查找模型和预算片段 |
| 增加一个科学工具 | tools 适配器 + registry；新环境依赖写入环境 profile |
| 理解一个候选怎样被测量 | scoring/measure.py：结构检查 → 编号 → AF3 → 指标聚合 |
| 修改一个数值指标 | scoring/metrics 中对应实现；由 measure 调用 |
| 查看实时状态或最终摘要 | records/evidence.py，共用任务遍历和工具证据读取 |
| 验收方法、原始会话和独立重跑 | records/report.py，消费公共证据并验证哈希 |
| 重算公开参考数据 | research/reference.py；不属于生产 CLI |

Planner 只接收计划输入、提示词、模型调用和事件/时间接口；历史检索由 campaign 提供。TaskExecutor 保留任务完整生命周期，它确实需要输入、资源、工作流和评估能力，不能仅为减少构造参数把它藏进一个全局上下文对象。

本次合并的依据是共同生命周期和共同证据来源。EventLog、RunBudget、工具注册表、进程和容器仍独立：它们有清晰契约和单独失败行为，文件小不构成合并理由。
