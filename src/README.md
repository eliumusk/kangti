# src/ 地图

一次探索由 `run.py` 起一个容器跑 Codex 主智能体；容器里主智能体和子智能体只能通过
`tools.py` 和 `generate.py` 两个入口干活；`biology/` 只做科学计算；其余是资源控制与记录。

| 文件 | 职责 |
|---|---|
| `run.py` | 一次 run 的启动与收尾：命名、写 context、起容器、索引会话、清理 |
| `agent.py` | 唯一的 agent 运行时：Codex argv、容器挂载、凭证、run.json 字段 |
| `tools.py` | 内置科学命令 CLI：inspect / number / design / sample / predict / reward / doctor，负责 GPU 租约与调用记录 |
| `generate.py` | 已固化生成式工具的入口：套用 `tool_registry` 的必带参数与准备工作，`--dry-run` 先看命令 |
| `tool_registry.py` | 工具调用细节的唯一事实源：入口、必带参数、环境、显存、工作目录约定、坑位说明 |
| `runtime.py` | 进程、GPU 租约、docker 命令行、取消与信号、缓存环境 |
| `recording.py` | 原生 Codex 会话索引；只读原始文件，不做修补 |
| `settings.py` | 读 `config.toml` 与 `targets/<靶点>/target.json`，拼出本次 context |
| `utils.py` | JSON 原子写、哈希、路径越界检查、序列差异、jsonl 迭代 |
| `biology/` | 科学计算，不含任何 agent 决策 |
| `tests/` | 单元测试，改 `src/` 后必跑 |

## biology/

| 文件 | 职责 |
|---|---|
| `operations.py` | 内置命令的实现：把参数翻译成一次实际计算，结果落 `result.json` |
| `measure.py` | 生产测量链：校验候选 → ANARCII 编号 → fresh AF3 → ipSAE → 接口几何 |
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
- **记录一处生成**：工具调用写 `step.json`/`call.json`，评分写 `reward-report.json`；
  下游统计只读这些记录，不解析目录名。

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```
