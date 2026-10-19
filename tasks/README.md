# tasks/ 是什么

任务书、批次、报告、工具脚本与生成产物。**代码不在这里**——代理入口在 `src/`（见 `src/README.md`）。

## 布局

| 路径 | 内容 |
|---|---|
| `handoff.md` | 当前状态与下一步，就地更新（不是历史快照的堆积） |
| `sheets/` | 任务书：一轮实验给 agent 的指令与路线定义 |
| `reports/` | 带日期的结论快照：给专家的报告、阈值证据、多机说明 |
| `tools/` | 从 `runs/` 与 `outputs/` 重新生成报告的脚本（见下） |
| `logs/` | 现场日志：`nohup-*.out`、夜间驱动的站点清单与哨兵文件 |
| `outputs/` | 生成产物：全库审计缓存与专家复核包（随时可重新生成，不进 Git） |
| `batches/` | **进行中**的批次目录（`src/fleet.py` 默认落这里） |
| `archive/` | 已结束批次、旧任务书、旧驱动脚本、冒烟验证（只读回溯） |
| `boltzgen-paper-targets/` | BoltzGen 论文公开数据的本地固化：`targets/*/provenance.json` 按路径引用，**不要移动** |

## 命名约定

| 形态 | 含义 |
|---|---|
| `sheets/<主题>-<日期>.md` | 一轮实验的任务书 |
| `reports/<主题>-<日期>.md` | 带日期的结论快照，写完不改 |
| `batches/fleet-<批次>-<日期>/` | `src/fleet.py` 起的批次：`queue.log`、逐次尝试日志、`summary.tsv` |
| `archive/<批次>/` | 已结束的批次整体移入，脚本内路径随之失效（属预期） |
| `archive/smokes/<工具>-smoke/` | 工具固化后的一次性验证：跑法、日志、产物 |

起新批次：`python3 src/fleet.py --label <批次> [--only ...] [--limit N]`。它读 `targets/` 的 site 面板、
按机器的 GPU 锁派发、失败退避重试，收尾按 site 落 `summary.tsv`；日志默认落
`tasks/batches/fleet-<label>-<日期>`。跑完把整个批次目录移进 `tasks/archive/<批次>/`。

## 工具脚本（`tools/`）

| 脚本 | 作用 |
|---|---|
| `reward_audit.py` | 重扫 `runs/` 出全库审计 → `outputs/reward-audit/`（`--cached` 秒级） |
| `expert_review.py` | 从审计缓存出专家复核包：全量 15/15 表、逐 site 通过率、工具链索引、候选卡片与提示词快照；`--labels a,b` 可限定批次 → `outputs/expert-review-<日期>/` |
| `tool_attribution.py` | 每个通过候选出自哪个工具 |
| `control_check.py` | 拿真实抗体当尺子校验阈值 → `reports/threshold-evidence-*.md` |
| `short_circuit_check.py` | 只读回放：短路不改变任何 verdict（需 `PYTHONPATH=src` + biology 解释器） |
| `af3_batch_check.py` | 只读校验：真实 AF3 读回批量输入目录的 job 名与序列（不跑 GPU；需 `PYTHONPATH=src` + biology 解释器） |
| `night_summary.py` | 夜批两口径对比 → `reports/report-*-night.md` |
| `morning_refresh.sh` | 上面三个串成一条龙 |
| `fleet-status.sh` | 全舰队 GPU / 容器巡检 |

## 当前该看哪份

- 代码地图与约定：`src/README.md`
- 项目入口、运行方式、目录责任：`README.md`、`AGENTS.md`
- 当前进度、正在跑的批次、待办：`tasks/handoff.md`
- 文档地图：`docs/README.md`
- 抗原面板与输入来源：`targets/README.md`
- 环境、权重、模型布局：`assets/README.md`
- 评估校准：`calibration/README.md`
- 轨迹怎么读：`runs/README.md`
- 远程开 run、容器内跑 venv 工具：`reports/multi-node-gpu-20261012.md`

`handoff.md` 是唯一一份当前状态文档，改进度时就地更新它，不要再写带日期的快照。
任务书与批次跑完即移入 `archive/`，`reports/` 只留结论快照。
