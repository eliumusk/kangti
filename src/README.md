# src/ 地图

当前生产路径只有 **agent-native lab**：`src/lab/` 负责事实与动作边界，
`src/tools.py`/`src/biology/` 负责固定科学计算。旧 `run.py`、子智能体、`loop/` 和 `env/`
已归档到 `tasks/archive/legacy-harness-20261022/`，不再是可运行入口。

```text
src/lab/launch.py
   │  campaign + prompt + Codex process
   ▼
src/lab/cli.py ──► src/lab/lab.py ──► journal.py / workspace.py / memory.py
   │                    │
   │                    ├── tools/service.py ──► tools/science.py
   │                    │                            │
   │                    │                            ▼
   │                    │                       src/tools.py
   │                    │                            │
   │                    │                            ▼
   │                    │                       src/biology/
   │                    │
   │                    └── evaluation.py ──► reward_evaluator.py
   │                                             │
   │                                             ▼
   │                                        src/tools.py reward
   ▼
Codex reads experiment/journal/artifacts and decides the next experiment
```

## lab/

| 文件 | 职责 |
|---|---|
| `domain.py` | 纯 dataclass 与状态常量；不读文件、不起进程 |
| `journal.py` | append-only JSONL、文件锁、严格回放 |
| `workspace.py` | campaign 目录、配置、artifact 路径与 target seed 快照 |
| `memory.py` | 从 journal 重建查询视图；只读，不是第二事实源 |
| `lab.py` | 面向 agent 的 facade；所有事实写入的唯一入口 |
| `evaluation.py` | evaluator protocol 与幂等评估编排 |
| `reward_evaluator.py` | 固定 reward、GPU shard、Evaluation 写回 |
| `cli.py` | 薄命令行入口；agent 的机器接口。科学原子与生成器每个一个 `lab <动词>` |
| `launch.py` | campaign 初始化、prompt/console 归档、真实 Codex 启动 |
| `tools/` | Tool 接口、registry、command adapter、科学原子 + boltzgen、ToolRun 记录 |

## 共享科学层

| 文件 | 职责 |
|---|---|
| `tools.py` | 内置科学 CLI：inspect / number / design / sample / predict / reward / doctor |
| `step.py` | 一次计算步骤：目录、GPU 租约、超时、记录 |
| `runtime.py` | 子进程、GPU 锁、取消与信号、缓存环境 |
| `biology/operations.py` | 把 CLI 参数翻译成科学计算并写 `result.json` |
| `biology/measure.py` | 固定 reward 测量链：编号、fresh AF3、ipSAE、几何、规则 |
| `biology/reward.json` | 冻结的 15 规则阈值；不得由 agent 修改 |
| `biology/` 其余 | AF3、ipSAE、Rosetta、ProteinMPNN、结构、编号等单纯科学实现 |
| `settings.py`、`utils.py` | 配置、路径、JSON、哈希、序列与 journal 基础函数 |

## 约定

- `domain` 不依赖磁盘；只有 facade/workspace 写事实。
- `memory` 只读 journal；不要写回，也不要成为缓存事实源。
- 新科学能力优先加 `tools/` adapter，不把策略塞进 facade。
- 所有不确定输入显式报错，不静默 fallback；缺失指标不补默认值。
- 不为旧 loop/run state 做兼容层。

## 验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```
