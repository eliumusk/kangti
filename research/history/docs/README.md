# 项目文档入口

接手先读 [AI 交接](handoff.md)，其中记录当前 run、实际执行版本、待部署修正和下一步；操作接口见 [自主探索：工具、内外循环与证据](autonomous-exploration.md)。历史受限演示的文档不作为新系统运行说明。

当前目标与范围以 [架构](architecture.md) 顶部“原生 Codex + 工具，内外两层自主探索”为准。固定局部变体的试跑是历史工程证据，不能当作自主设计系统已经完成。

本目录是交接入口。代码、配置、实验产物和研究证据分别管理，正式运行的配置快照不得事后修改。

| 文档 | 用途 |
|---|---|
| [handoff.md](handoff.md) | 当前运行、版本区别、验收步骤、目录分工 |
| [reward-calibration.md](reward-calibration.md) | target-MSA 校准证据和计算筛选边界 |
| [autonomous-exploration.md](autonomous-exploration.md) | 当前工具接口、内外循环、原生轨迹、真实验收与限制 |
| [worklog.md](worklog.md) | 按日期记录工作、验证、失败和待办 |
| [pilot-results.md](pilot-results.md) | 历史两轮局部变体实验：4 个候选、60 个实算指标 |
| [architecture.md](architecture.md) | 模块责任、接口、目录和交接规则 |
| [configuration.md](configuration.md) | 独立配置、组合方式与运行快照 |
| [reward-contract.md](reward-contract.md) | 指标计算器与判定层的数据协议 |
| [reward-audit.md](reward-audit.md) | 原论文、上游配置/代码和本地实现的逐项核对 |
| [metric-reproduction.md](metric-reproduction.md) | 真实 AF3 文件重算、公开参考分数、运行命令与剩余缺口 |
| [deployment-status.md](deployment-status.md) | 部署证据和已知限制 |
| [kimi-backend.md](kimi-backend.md) | Kimi Code/K2.8 实机检查与适配边界 |

`pilot-results.md` 中 0/4 的实验来自旧局部变体配置，不能替代当前自主工具验收。当前结果及其源码版本、原生会话、独立方法重跑和经验复用证据统一收在 [自主探索](autonomous-exploration.md)。
