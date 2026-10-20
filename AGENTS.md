# AGENTS.md

VHH 纳米抗体设计 agent 探索系统：主智能体在 Docker 容器里驱动专业工具
（BoltzGen/BindCraft2/RFantibody/Germinal/IgGM）生成候选，统一走 15 规则
reward（fresh AF3 + Rosetta）评分，收轨迹做 SFT。详细运行方式见 `README.md`，
当前进度与下一步看 `tasks/handoff.md`。

## 测试与验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```

改 `src/` 任何代码后必跑（当前 96 项）。行为保持的重构也要跑——在跑的 run 会从
磁盘 spawn `src/tools.py`，改坏了会直接打断正在进行的实验。

## 目录责任

- `src/` 启动器、工具 CLI、闭环搜索器（`loop/`）、科学计算、测试；模块职责见 `src/README.md`。公共逻辑收
  `utils.py`（JSON/哈希/路径/序列差异/jsonl 迭代）与 `runtime.py`（子进程/GPU 租约/
  docker/信号/缓存环境），不要在模块里再写第三份。工具调用细节（必带参数、显存、
  工作目录约定）只写在 `tool_registry.py`，不要回到提示词或文档里。
- `assets/` 环境、权重、源码、缓存、GPU 锁——布局与固化 checklist 见 `assets/README.md`。
- `targets/` 每个抗原一个目录（输入与证据，不改证据等级）；制备脚本 `_prep/`、MSA 归档
  `_msa/`、验证记录 `_validation/`、面板说明 `_notes/`，根下只留靶点目录与 `README.md`。
- `calibration/` 评估校准研究线：面板方案、数据集调研、外部数据与制备证据；见其 `README.md`。
- `tasks/` 任务书 `sheets/`、报告与阈值证据 `reports/`、工具脚本 `tools/`、现场日志 `logs/`、
  生成产物 `outputs/`、在跑批次 `batches/`、已结束批次 `archive/`；约定见 `tasks/README.md`。
  起新批次用 `src/fleet.py`（日志默认落 `tasks/batches/fleet-<label>-<日期>`），手写的 launch
  脚本已归档。批次跑完整体移入 `tasks/archive/<批次>/`（脚本内路径随之失效，属预期）。
  `tasks/boltzgen-paper-targets/` 被 `targets/*/provenance.json` 按路径引用，**不要移动**。
- `runs/` 全部探索轨迹与 agent 工作区。**run 目录内部只追加，不整理、不移动、不清理**——
  它是审计证据，run 目录里的临时脚本也是轨迹的一部分。不属于 run 的散件与空壳目录收进
  `runs/archive/`（约定见 `runs/archive/README.md`）；注意 reward 审计只扫 `runs/` 顶层，
  移进 archive 即移出全库统计。
- `docs/` 跨目录活文档与文献综述，地图见 `docs/README.md`。
- 给生物专家的复核包由 `tasks/tools/expert_review.py` 现生成到 `tasks/outputs/expert-review-<日期>/`。

## 禁区

1. **GPU 锁**：锁名 `gpu-<主机名>-<N>.lock`；删锁文件前必须用非阻塞 flock 确认无人持有。
2. **HF 离线**：容器强制 `HF_HUB_OFFLINE=1`；下载只在宿主经 hf-mirror.com。
3. **reward 阈值不许自行调整**——校准问题已交专家，证据见 `tasks/reports/threshold-evidence-*.md`。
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
`tasks/reports/multi-node-gpu-20261012.md`。node001–004 宿主只有 Python 3.10（node005/006 为
3.12）：src 不得引入 3.11+ 语法/API（tomli 已 vendored 在 `src/vendor/`，
`file_hash` 有 3.10 回退）。
