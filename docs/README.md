# docs/ 文档地图

跨目录的活文档与文献调研。**每份文档只有一个归属**：规范类就地维护，一次性结论带日期归档。

## 活文档（就地更新，不带日期）

| 文档 | 内容 |
|---|---|
| `../README.md` | 项目是什么、怎么跑、目录责任 |
| `../AGENTS.md` | 约定与禁区 |
| `../tasks/handoff.md` | 当前进度、正在跑什么、下一步 |
| `../src/README.md` | 代码地图与模块职责 |
| `../targets/README.md` | 抗原面板与输入来源 |
| `../calibration/README.md` | 评估校准这条研究线 |
| `../assets/README.md` | 环境、权重、模型布局 |
| `../prompts/README.md` | 提示词设计与演进 |
| `../tasks/README.md` | 任务书、报告、分析工具与归档约定 |
| `../runs/README.md` | 轨迹目录怎么读 |
| `agent-lab.md` | Agent-native harness 规范：Codex 作为科学家，journal/memory、工具、提示词与验收标准 |
| `agent-pipeline.drawio` | 当前 agent pipeline 的可编辑 Draw.io 流程图 |
| `agent-pipeline.svg` | 同一流程图的静态预览 |

旧驱动层架构已归档到 `../tasks/archive/legacy-harness-20261022/docs/harness.md`；当前文档只描述
`src/lab/` 这一条生产路径。

## 文献与调研

| 文档 | 内容 |
|---|---|
| `literature/nanobody-design-survey.md` | 近两年 VHH/纳米抗体设计的论文、方法、靶点、指标与开放实验资源（2026-09 检索窗） |
| `../calibration/dataset-survey.md` | 可用于阈值校准的公开数据集清单与适配判断 |

## 规范

- `reward-pipeline.md`：判分链路的性能改造规范——只改"算得多快"，不改"算出来的数"（短路漏斗 / 流水线 / AF3 批量）。
- **活文档不带日期**，就地更新；历史看 Git，不堆积快照。
- **快照带日期**（`report-YYYYMMDD.md`、`threshold-evidence-YYYYMMDD.md`），写完不改，落在 `../tasks/reports/`。
- **生成物不手写**：审计与复核包由脚本写进 `../tasks/outputs/`，随时可重新生成。
- 新增文档先定归属：规范 → 所在目录 `README.md`；一次性结论 → `../tasks/reports/`；外部调研 → 这里。
