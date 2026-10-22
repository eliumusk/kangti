# tasks/ 是什么

任务书、报告、分析工具、现场日志与历史归档。**运行代码不在这里**：当前代码在
`src/lab/` 与 `src/biology/`，见 `src/README.md`。

## 布局

| 路径 | 内容 |
|---|---|
| `handoff.md` | 当前状态、正在跑什么、下一步；只保留当前信息 |
| `sheets/` | 当前任务书：一次 campaign 给 Codex 的指令与科学目标 |
| `reports/` | 带日期的结论快照；当前结果与校准证据 |
| `tools/` | 从 run 重建指标或做科学校准的脚本；当前核心是 `lab_campaign_audit.py` |
| `logs/` | 现场日志与一次性命令输出，不进 Git |
| `outputs/` | 可重建的分析产物，不进 Git |
| `archive/` | 已结束的 harness、批次、旧任务书与旧脚本，只读回溯 |

## 命名约定

| 形态 | 含义 |
|---|---|
| `sheets/<主题>-<日期>.md` | 一轮 campaign 的任务书 |
| `reports/<主题>-<日期>.md` | 带日期的结论快照，写完不改 |
| `archive/<名称>-<日期>/` | 一个已结束 harness/批次整体归档；内部路径不保证可运行 |

## 当前分析工具

| 脚本 | 作用 |
|---|---|
| `lab_campaign_audit.py` | 只读审计 agent-native lab campaign：pass、fresh、parent/pose 集中度、CDR3/完整序列距离、Stage-I 存活与 GPU 小时 |
| `control_check.py`、`stage1_*`、`adaptyv_*` 等 | reward 校准与外部数据验证；不是搜索策略 |

`lab_campaign_audit.py` 会同时扫描 `runs/` 顶层和 `runs/archive/` 中的历史 run，因此归档不会
把旧序列误判成 fresh。

## 当前该看哪份

- 项目入口与启动方式：`../README.md`
- 架构与职责边界：`../docs/agent-lab.md`
- 流程图：`../docs/agent-pipeline.drawio` / `../docs/agent-pipeline.svg`
- 当前进度：`handoff.md`
- 最新实测：`reports/lab-five-targets-20261022.md`
- 旧 harness：`archive/legacy-harness-20261022/README.md`
