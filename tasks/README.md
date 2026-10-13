# tasks/ 是什么

任务书、启动脚本、批次目录和冒烟验证。**代码不在这里**——代理入口在 `src/`（见 `src/README.md`）。

## 命名约定

| 形态 | 含义 |
|---|---|
| `<工具>-smoke/` | 该工具在固化后的一次性验证：跑法、日志、产物 |
| `<批次>-<日期>/` | 一次批量实验的配置、脚本、日志、结果 |
| `fleet-<批次>-<日期>/` | `src/fleet.py` 起的批次：`queue.log`、逐次尝试日志、`summary.tsv` |
| `launch-<用途>-<日期>.sh` | 早期手写的启动脚本，已被 `src/fleet.py` 取代 |
| `handover-<日期>.md` | 某天的交接快照，**不是当前状态** |
| `archive/<批次>/` | 已结束的批次整体移入，脚本内路径随之失效（属预期） |

起新批次用 `src/fleet.py --label <批次> [--only ...] [--limit N]`，它读 `targets/` 的 site 面板、
按机器的 GPU 锁派发、失败退避重试，收尾打印并按 site 落 `summary.tsv`。

进行中的批次不动；`runs/` 里的探索轨迹只追加，不整理。

## 当前该看哪份

- 代码地图与约定：`src/README.md`
- 项目入口、运行方式、目录责任：`README.md`、`AGENTS.md`
- 抗原面板与输入来源：`targets/README.md`
- 环境、权重、模型布局：`assets/README.md`
- 给生物专家的复核包：`workflow_review/README.md`
- 全舰队 GPU/容器巡检：`tasks/fleet-status.sh`
- 远程开 run、容器内跑 venv 工具：`tasks/multi-node-gpu-20261012.md`

`handover-20261012.md` 是 2026-10-12 傍晚的快照，里面的后端选择、测试数量和待办
已不反映现状（Kimi/Claude 后端已退役，见 `src/agent.py`），只用于回顾当时的上下文。

## 固化工具

工具清单、必带参数、显存需求和工作目录约定的**唯一事实源是 `src/tool_registry.py`**；
每个工具的安装来源与局限见 `assets/sources/<工具>/README.kangti.md`。
`generate.py --list` 会直接打印这份清单，不要在任务书里再抄一遍。
