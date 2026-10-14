# tasks/ 是什么

任务书、启动脚本、批次目录和冒烟验证。**代码不在这里**——代理入口在 `src/`（见 `src/README.md`）。

## 命名约定

| 形态 | 含义 |
|---|---|
| `<工具>-smoke/` | 该工具在固化后的一次性验证：跑法、日志、产物 |
| `<批次>-<日期>/` | 一次批量实验的配置、脚本、日志、结果 |
| `fleet-<批次>-<日期>/` | `src/fleet.py` 起的批次：`queue.log`、逐次尝试日志、`summary.tsv` |
| `launch-<用途>-<日期>.sh` | 早期手写的启动脚本，已被 `src/fleet.py` 取代 |
| `handoff.md` | 当前状态与下一步，就地更新（不是历史快照的堆积） |
| `archive/<批次>/` | 已结束的批次整体移入，脚本内路径随之失效（属预期） |

起新批次用 `src/fleet.py --label <批次> [--only ...] [--limit N]`，它读 `targets/` 的 site 面板、
按机器的 GPU 锁派发、失败退避重试，收尾打印并按 site 落 `summary.tsv`。

进行中的批次不动；`runs/` 里的探索轨迹只追加，不整理。

## 当前该看哪份

- 代码地图与约定：`src/README.md`
- 项目入口、运行方式、目录责任：`README.md`、`AGENTS.md`
- 当前进度、正在跑的批次、待办：`tasks/handoff.md`
- 抗原面板与输入来源：`targets/README.md`
- 环境、权重、模型布局：`assets/README.md`
- 给生物专家的复核包：`tasks/expert_review.py` 生成 `tasks/expert-review-<日期>/`
- 全舰队 GPU/容器巡检：`tasks/fleet-status.sh`
- 全库重扫与逐规则审计：`python3 tasks/reward_audit.py` → `tasks/reward-audit/`（`--cached` 秒级）
- 候选出自哪个工具：`python3 tasks/tool_attribution.py`
- 阈值本身准不准（拿真实抗体当尺子）：`python3 tasks/control_check.py` → `tasks/threshold-evidence-*.md`
- 夜批跑完自动刷新：`tasks/morning_refresh.sh`（审计 → 复核包 → 夜批对比）
- 远程开 run、容器内跑 venv 工具：`tasks/multi-node-gpu-20261012.md`

`handoff.md` 是唯一一份当前状态文档，改进度时就地更新它，不要再写带日期的快照。

## 固化工具

工具清单、必带参数、显存需求和工作目录约定的**唯一事实源是 `src/tool_registry.py`**；
每个工具的安装来源与局限见 `assets/sources/<工具>/README.kangti.md`。
`generate.py --list` 会直接打印这份清单，不要在任务书里再抄一遍。
