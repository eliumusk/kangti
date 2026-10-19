# Kangti

VHH 纳米抗体设计的 agent 探索系统。主智能体在 Docker 容器里按 `prompts/main.md` 启动子智能体，
子智能体用固化的生成式工具产出候选，候选统一走 15 规则 reward（fresh AF3 推理 + PyRosetta 几何）
评分。Python 只负责启动、科学工具、资源控制和记录，探索决策全在智能体手里。

## 目录

| 路径 | 内容 | 相关文档 |
|---|---|---|
| `src/` | 启动器、工具 CLI、科学计算、测试 | `src/README.md` |
| `prompts/` | `main.md`（主智能体）、`worker.md`（子智能体） | `prompts/README.md` |
| `targets/` | 抗原面板：每个靶点一个目录；制备脚本、MSA 归档、验证记录在 `_prep/`、`_msa/`、`_validation/`、`_notes/` | `targets/README.md` |
| `calibration/` | 评估校准研究线：面板方案、数据集调研、外部数据与制备证据 | `calibration/README.md` |
| `docs/` | 跨目录活文档与文献综述（含文档地图） | `docs/README.md` |
| `assets/` | 环境、模型、上游源码、缓存、GPU 锁 | `assets/README.md` |
| `tasks/` | 任务书 `sheets/`、报告 `reports/`、工具 `tools/`、日志 `logs/`、生成产物 `outputs/`、批次 `batches/`、归档 `archive/` | `tasks/README.md`、`tasks/handoff.md` |
| `runs/` | 全部探索轨迹与 agent 工作区（只追加，不进 Git） | `runs/README.md` |

改代码前先看 `AGENTS.md`（约定与禁区）。当前进度与下一步看 `tasks/handoff.md`。

## 跑一次

需要 Python 3.12、Docker、NVIDIA Container Toolkit 和可用 GPU。依赖环境与模型不进 Git，
按 `config.toml` 与 `assets/manifests/` 重建。

```bash
python src/run.py --target pdl1 --site pdl1-vhh-exploration --workers 4 --gpus 0,1
python src/run.py --target il20 --site il20-il20rb-site --workers 4 --gpus 2,3
```

`--task path.md` 追加任务书，`--label` 写进目录名，`--hours N` 设总时长上限（默认不限；fleet 批次用 3），
`--name` 覆盖整个名字，`--gpus ''` 跑纯 CPU。位点 id 不都是 `<target>-vhh-exploration`，一律以各目录
`target.json` 为准。后端只有 Codex 原生多智能体（`config.toml` 的 `runtime.backend`），模型由
`runtime.model` 指定；Kimi/Claude 后端已退役，历史 run 的原始会话仍完整保留。

批量派发用 `src/fleet.py`：读 `targets/` 面板，按机器分 lane（本机直跑或 ssh），失败退避重试，
收尾按 site 汇总。同一个 `--label` 会跳过已完成的 site，要连已完成的一起重跑加 `--rerun`。

```bash
python3 src/fleet.py --label panel10 --limit 10 --task tasks/sheets/panel-tools-20261013.md
python3 src/fleet.py --label panel10 --summary-only
```

## 智能体怎么工作

- 子智能体在容器里只有两个入口：`tools.py`（inspect/number/design/sample/predict/reward/doctor）与
  `generate.py`（已固化的生成式工具）。必带参数、权重路径、显存需求都写在 `src/tool_registry.py`
  并由入口自动套用——不要在提示词或任务书里再抄一遍。
- 主智能体每次分派前先把自包含任务写成 `workers/<任务>/task-01.md`，写完不改；派发消息只给路径，
  后续任务用 `task-02.md` 等新文件。
- 独立对照提示词可用 `--main-prompt path/to/main.md --history none`：模板复制进本次 run，容器只挂本次 run，
  读不到其他实验组。默认 `--history all`。

## 评分

候选契约是 `[{"id","sequence","structure_file"}]`，`structure_file` 必须存在且与序列逐字匹配：

```json
[{"id":"candidate-01","sequence":"完整VHH氨基酸序列","structure_file":"workers/001/design.pdb"}]
```

`reward` 对候选做新的 AF3 推理与几何计算，按 `src/biology/reward.json` 的 15 条规则打分，每个指标的
值、阈值、通过状态都留记录。两点必须记住：

- **一次只跑预算内跑得完的候选**：结果里 `pending_candidates` 非空，就用同一份候选文件、同一个
  `--output` 再调一次接着跑，已算过的不重算。单候选约 155 秒（AF3 ~35s，几何 ~100s+），不要指望
  一次调用跑完整个面板。
- **分数是结构筛选，不是实验结合证据**：阈值未逐靶点实验校准，适用范围见 `calibration/plan-20261002.md`。

## 轨迹与记录

```text
runs/<YYYYMMDD>-<目标>-<用途>-<序号>/
  README.md            本次 run 的阅读入口
  run.json             参数、模型、主机、状态、线程索引
  summary.md           主智能体结束时的总结
  context.json         输入、评分规则与工具配置快照
  prompts/             本次提示词快照
  logs/console.jsonl   启动器日志（只有消息与工具调用，不能替代子会话记录）
  sessions/            原生主/子会话完整文件（唯一事实源）
  workers/<任务>/        task-0N.md、result.md、工具产物
```

`sessions/` 每线程一个文件，用 `session_meta.id` 与 `parent_thread_id` 关联。端点当前不返回推理正文，
保存的是运行时实际提供的可观察记录。所有计算步骤都经 `step.py` 留下 invocation、stdout/stderr、
返回结果与失败原因；缺失、失败、未过筛一律照实保留。管线不自动提炼 workflow；SFT 样本由
`src/sft_export.py` 在 run 结束后另行导出到 `dataset/sft-<日期>/`，默认丢弃截断会话并按
site×任务方向去重。

`runs/` 不进 Git，需要单独备份。主机崩溃后先确认容器已停，再运行 `python src/run.py --index runs/<name>` 重建索引。

## 验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests   # 96 项
```

改 `src/` 后必跑，包括行为保持的重构——在跑的 run 会从磁盘 spawn `src/tools.py`，改坏了会直接打断实验。
