# tasks/archive/

已结束的批次、旧驱动脚本与冒烟验证，仅供审计回溯。**脚本内的相对路径已失效，不可重跑**；
各 run 目录（`runs/<run>/`）自带当时的任务书与 prompt 副本，以 run 目录为准。

| 目录 | 内容 |
|---|---|
| `legacy-harness-20261022/` | 2026-10-22 归档：旧 `run.py`/`fleet.py`/子智能体、`loop/`、旧提示词与报告、旧审计工具、已完成 fleet 批次 |
| `launch-20261008-11/` | 10/08–10/11 的 gentools 启动迭代（v4/v5/kimi/claude/env-rerun）及 10/11 一次性脚本（rescore、arc-nl normalize） |
| `gentools-scale-20261012/` | 10/12 的放大批次 |
| `workflow_review-20261011/` | 旧的人工复盘包，已被 `tasks/tools/expert_review.py` 生成的复核包取代 |
| `night-20261013/` | 10/13–10/14 夜批：`night-panel.sh`、`night-rerun.sh` 两个驱动脚本与全部 `fleet-*` 批次目录（panel10/panel2/panel2b/night-n006/night-r1a/night-r1b/modelcheck/fleet-smoke） |
| `germinal-batch-20261012/` | Germinal 首批批量实验（pdl1/il3/il20） |
| `smokes/` | 六个生成式工具固化后的一次性冒烟：`boltzgen`、`bindcraft2`、`rfantibody`、`germinal`、`iggm`、`mber` |
