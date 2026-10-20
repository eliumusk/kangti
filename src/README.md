# src/ 地图

一次探索由 `run.py` 起一个容器跑 Codex 主智能体；容器里主智能体和子智能体只能通过
`tools.py` 和 `generate.py` 两个入口干活；`biology/` 只做科学计算；其余是资源控制与记录。

| 文件 | 职责 |
|---|---|
| `run.py` | 一次 run 的启动与收尾：命名、写 context、起容器、索引会话、清理 |
| `fleet.py` | 批量派发：读面板、按机器分 lane（本机或 ssh）、失败重试、汇总每 site 的提交／评分／通过 |
| `agent.py` | 唯一的 agent 运行时：Codex argv、容器挂载、凭证、run.json 字段 |
| `tools.py` | 内置科学命令 CLI：inspect / number / design / sample / predict / reward / doctor，负责 GPU 租约与调用记录；reward 可续跑 |
| `generate.py` | 已固化生成式工具的入口：套用 `tool_registry` 的必带参数与准备工作，`--dry-run` 先看命令 |
| `tool_registry.py` | 工具调用细节的唯一事实源：入口、必带参数、环境、显存、工作目录约定、坑位说明 |
| `step.py` | 一次计算步骤：建目录、租 GPU、跑进程、超时、写记录；两个入口共用 |
| `runtime.py` | 进程、GPU 租约、docker 命令行、取消与信号、缓存环境 |
| `recording.py` | 原生 Codex 会话索引；只读原始文件，不做修补；完整性按"最后一轮是否 `task_complete`"判定 |
| `sft_export.py` | 从子智能体会话导出 SFT 样本（`{id,messages,tools}`），按 site×任务方向去重；只读 `runs/`，产物落 `dataset/` |
| `settings.py` | 读 `config.toml` 与 `targets/<靶点>/target.json`，拼出本次 context |
| `utils.py` | JSON 原子写、哈希、路径越界检查、序列差异、jsonl 迭代 |
| `env/` | 连接层：把一次 `run.py` 启动包成 episode，按 RSI 任务契约给出 `plan(config)` / `results(run_root)`；只读 `runs/`，不碰跑路径 |
| `loop/` | 闭环搜索器：候选池 → 策略 → 算子 → 评分 → 回池的显式循环；策略是纯函数接口（可换成 LLM/MASS 规划器）；与 `env/` 同级，不在在跑 run 的依赖路径上 |
| `biology/` | 科学计算，不含任何 agent 决策 |
| `tests/` | 单元测试，改 `src/` 后必跑 |

## env/

给递归自我改进（RSI）那类驱动层用的连接层。**不在任何在跑 run 的依赖路径上**：它只
spawn `src/run.py`、只读启动器与工具已经写下的东西，永远不写 run 目录（`runs/` 只追加）。

| 文件 | 职责 |
|---|---|
| `env/types.py` | `Stage` / `Plan`（RSI-Anything runner 的契约形状）与 `Observation`（一次 episode 的可比数字） |
| `env/episode.py` | 一次 episode = 一次 `run.py`：argv 渲染、进程执行、从 `run.json` + `reward-report.json` 读回 |
| `env/adapter.py` | 纳米抗体面板作为 RSI 任务：`plan(config)` / `results(run_root)`，site 现读 `targets/*/target.json` |
| `env/__main__.py` | `python -m env plan\|run\|results` |

```bash
# run_root 只放驱动层自己的状态（config.json/state.json/logs），episode 仍然是 runs/ 下的真 run
PYTHONPATH=src python3 -m env plan    --sites pdl1-vhh-exploration --hours 0.5 --workers 1 --gpus 7 --run-root tasks/outputs/rsi/demo
PYTHONPATH=src python3 -m env run     --run-root tasks/outputs/rsi/demo --resume
PYTHONPATH=src python3 -m env results --run-root tasks/outputs/rsi/demo
```

`score` 就是十五关全过、去重后的候选数（`fleet.summarize` 的口径）；`unfinished` /
`truncated` / `failed_rules` 用来区分"没找到"和"跑坏了"。默认 `--history none`：分臂
之间不能互相读到对方的答案。

**磁盘是唯一事实源。** `state.json` 只是缓存：`results` 与 `run --resume` 都会先按
`runs/<episode>/run.json` 重新对账，所以驱动进程被杀掉、机器重启都不会丢结论（episode
本身是 `run.py` 起的，它会自己收尾）。`--resume` 续的是 state 里记下的那份 episode 列表，
不是重新解析配方——重新解析会生成 -002 这样的新名字，把已经做完的工作又跑一遍。
另外驱动要用 `setsid nohup … &` 之类真正脱离终端的方式起：驱动被回收时 episode 照跑，
但 state 会停在 pending，直到下次对账。

## biology/

| 文件 | 职责 |
|---|---|
| `operations.py` | 内置命令的实现：把参数翻译成一次实际计算，结果落 `result.json` |
| `measure.py` | 奖励测量链：校验候选 → ANARCII 编号 → fresh AF3 → ipSAE → 接口几何；每个候选算完就落记录，可断点续跑 |
| `predict.py` | 构造并执行 pinned AF3 任务，并判定哪些原生产物算数（样本选择） |
| `rules.py` | 按 15 条规则判分数；缺数据一律记 `incomplete`，从不当作通过 |
| `geometry.py` | 用 Germinal 钉住的函数算接口几何（PyRosetta） |
| `af3.py` | 读 AF3 原生置信度产物，并核对 mmCIF 与 `full_data` 的原子/残基对应 |
| `ipsae.py` | 执行并解析官方 ipSAE，不采用其缺 summary 时的 ipTM 回退 |
| `mpnn.py` | 固定权重、固定位置的 ProteinMPNN 采样 |
| `numbering.py` | ANARCII 编 IMGT 号，只支持单个 heavy/VHH 域 |
| `structures.py` | PDB/mmCIF 读写、双链序列校验、cif→pdb |
| `repack.py` | 在给定骨架上写回序列（PyRosetta） |

## 约定

- **入口不拉重依赖**：`tools.py`、`generate.py` 的模块顶层不导入 `biology`；torch / PyRosetta /
  Bio 只在真正执行命令时加载，`--help` 和 `--list` 保持秒回。
- **路径不出 run**：所有产物路径相对本次 run，一律经 `utils.inside` 校验。
- **失败照实记**：缺失指标、计算失败、未过筛都保留原样，不补默认值、不当作通过。
- **记录一处生成**：所有计算步骤都走 `step.py`，它先写记录再干活、结束时再写一次，
  所以被杀掉或崩掉的步骤也留得下证据；评分写 `reward-report.json`，下游统计只读记录，不解析目录名。
- **reward 可续跑**：一个面板的测量要跑很久 fresh AF3，所以一次调用只做预算内跑得完的候选，
  返回的部分结果里 `pending_candidates` 就是没做的；用同一个 `--output` 再调一次接着跑，
  已记录的候选不重算。每次调用在 `attempt-NN/` 里留一份自己的记录，累计的 `metrics.json`
  和候选产物留在输出根目录，因此没有哪次调用会覆盖另一次调用的记录。
- **两个入口，两条路**：`tools.py` 是内置科学命令（含 GPU 租约与超时），`generate.py`
  是固化生成式工具；子智能体只需要这两个，不需要知道底层 CLI 的必带参数。

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```
