# 执行文档：收敛经验传递与 workspace 入口

> 保存时间：2026-10-01。该文件是本次本地审查的执行凭据；未发布到 gpu_node5。

## 目标

减少 planner/worker 启动输入和人类查看路径的冗余，同时保留完整原始证据。经验记录只保存少量状态、workspace 与证据/方法路径及完整性校验；详细 inner calls、Reward 逐项结果、研究笔记、源码和 Codex 原生轨迹留在原 run/workspace 中按需读取。run 根目录增加清晰的人类索引，链接到 planner、子任务 workspace、候选、独立评分和原生轨迹。

## 基线与范围

- 源码工作副本：`/Users/musk/.lody/chats/5b1e79b4-25f1-45f3-8677-e9098821f1b7/refactor`
- 基线：`refactor/cohesive-workflow`，`1eec01f771ae38d560b226e541d58aa8b2d64b28`
- 服务器发布指针：`/data/fenyiliu/kangti/current -> /data/fenyiliu/kangti/releases/1eec01f771ae`
- 过夜入口：`/data/fenyiliu/kangti/runs/overnight-multi-antigen-20260930/cohort.json`

不得修改 Reward 规则、阈值、AF3 协议、科学输入或正在运行的 campaign；不得删除 runs、experience、workspace、轨迹或失败 attempt；未审查前不得发布服务器。

## 必须交付

1. 数据流说明：经验由谁产生、保存在哪里、planner/worker 实际拿到什么。
2. 启动输入明显变短，详细内容仍可通过 workspace/证据路径按需访问。
3. run 级人类入口，保留并链接底层 `control/codex-sessions` 原始审计记录。
4. 原始 workspace、工具证据、Reward 报告、Codex rollout 和哈希检查可用。
5. 科学、重放、独立评分、预算、容器边界测试通过。
6. 提供 `git diff --stat`、测试结果、fixture 前后 prompt 大小、实际 run 路径索引示例和迁移说明。

## 实施约束

先检查 git status/完整 diff，基于干净基线工作；不沿用未经审查的 `briefing.py`/`browse.py` 复制方案。workspace 是黑盒，路径是接口；经验是索引而非任务副本；prompt 只给入口；原始轨迹保留在现有控制目录，入口只做浅层索引。测试覆盖历史不进入启动 prompt、经验路径可读、父任务继承、工具/Reward 结果、重放/独立评分、轨迹哈希和索引幂等性。
