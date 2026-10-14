# AGENTS.md

VHH 纳米抗体设计 agent 探索系统：主智能体在 Docker 容器里驱动专业工具
（BoltzGen/BindCraft2/RFantibody/Germinal/mBER/IgGM）生成候选，统一走 15 规则
reward（fresh AF3 + Rosetta）评分，收轨迹做 SFT。详细运行方式见 `README.md`，
当前进度与下一步看 `tasks/handoff.md`。

## 测试与验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```

改 `src/` 任何代码后必跑（当前 55 项）。行为保持的重构也要跑——在跑的 run 会从
磁盘 spawn `src/tools.py`，改坏了会直接打断正在进行的实验。

## 目录责任

- `src/` 启动器、工具 CLI、科学计算、测试；模块职责见 `src/README.md`。公共逻辑收
  `utils.py`（JSON/哈希/路径/序列差异/jsonl 迭代）与 `runtime.py`（子进程/GPU 租约/
  docker/信号/缓存环境），不要在模块里再写第三份。工具调用细节（必带参数、显存、
  工作目录约定）只写在 `tool_registry.py`，不要回到提示词或文档里。
- `assets/` 环境、权重、源码、缓存、GPU 锁——布局与固化 checklist 见 `assets/README.md`。
- `targets/` 每个抗原的输入与证据（结构来源、热点依据、provenance），不改证据等级。
- `tasks/` 任务书、批次与 smoke 目录，命名约定见 `tasks/README.md`；起新批次用
  `src/fleet.py`，手写的 launch 脚本已归档。
  已结束批次整体移入 `tasks/archive/<批次>/`（脚本内路径随之失效，属预期）；进行中的批次不动。
- `runs/` 全部探索轨迹与 agent 工作区。**只追加，不整理、不移动、不清理**——
  它是审计证据，run 目录里的临时脚本也是轨迹的一部分。
- 给生物专家的复核包由 `tasks/expert_review.py` 现生成到 `tasks/expert-review-<日期>/`；
  旧的 `workflow_review/` 已移入 `tasks/archive/`。

## 禁区

1. **GPU 锁**：锁名 `gpu-<主机名>-<N>.lock`；删锁文件前必须用非阻塞 flock 确认无人持有。
2. **HF 离线**：容器强制 `HF_HUB_OFFLINE=1`；下载只在宿主经 hf-mirror.com。
3. **reward 阈值不许自行调整**——校准问题已交专家，证据见 `tasks/threshold-evidence-*.md`。
4. **manifest 钉住的文件**：改 `assets/sources/` 里被 sha256 钉住的文件，必须同步
   更新 `assets/manifests/*.json` 并加 patch 记录（`src/tests/test_germinal_manifest.py`
   会拦）。live reward 的候选级 try/except 会把 checksum 错误吞成全员 incomplete，
   不炸但全是废数据。
5. **在跑 run 的依赖**：`src/`、`assets/envs/`、`assets/sources/germinal/`、活跃锁。
   重构 src 只做行为保持修改并立刻跑测试。
6. 凭证（`~/.codex`）只读挂载进容器，不复制进 artifacts。
7. **venv 解释器必须落在这三处之一**：镜像里的 `/usr/bin/python*`、venv 自带的
   `assets/envs/<工具>/_pythonNNN/`（uv standalone 拷入）、或项目内的路径。容器只挂
   项目目录，任何经 `$HOME`（`~/.local/bin`、`~/.local/share/uv`）解析的解释器在宿主机
   能跑、进容器就 `FileNotFoundError`——iggm 与 mber 就这样白跑了一天。
   `src/tests/test_tool_registry.py::test_entries_resolve_without_leaving_the_mounted_tree`
   会拦。

## 多机

六台 4090（48 卡）共享 `/data` NFS，全部 ssh 免密、镜像与 codex 凭证齐备；
注册表见 `config.toml` 的 `[[hosts]]`，远程开 run 与容器内跑 venv 工具的方式见
`tasks/multi-node-gpu-20261012.md`。node001–004 宿主只有 Python 3.10（node005/006 为
3.12）：src 不得引入 3.11+ 语法/API（tomli 已 vendored 在 `src/vendor/`，
`file_hash` 有 3.10 回退）。
