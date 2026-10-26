# AGENTS.md

Kangti 是一个 agent-native VHH 设计系统：Codex 是搜索算法，`src/lab/` 是提供事实、动作、
记忆和运行边界的实验室。候选统一走固定的 15 规则结构 reward（fresh AF3 + Rosetta），
所有实验事实进入 append-only journal。入口见 `README.md`，当前状态见 `tasks/handoff.md`。

## 测试与验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```

改 `src/` 任何代码后必跑全量测试。活跃 campaign 会从磁盘调用 `src/tools.py` 和
`src/biology/`；改坏共享科学层会直接污染在跑的评分。

## 当前目录责任

- `src/lab/`：campaign、journal、memory、facade、tool service、evaluation、launcher。
- `src/biology/`：固定科学计算与 reward rules；不含 agent 决策。
- `src/tools.py`、`step.py`、`runtime.py`：科学 CLI、GPU 租约、进程与超时；当前 lab 的
  各科学原子工具（`design`/`sample`/`reward` 等）直接调用它们。
- `src/settings.py`、`utils.py`：配置、路径、哈希、JSON 与 journal 基础设施。
- `targets/`：每个抗原/site 的输入与证据；不改证据等级。
- `prompts/lab.md`：当前 agent 提示词。
- `docs/agent-lab.md`：架构、职责边界与验收标准；`docs/agent-pipeline.drawio` 是流程图。
- `tasks/`：任务书、报告、分析工具、日志与归档；约定见 `tasks/README.md`。
- `runs/`：当前 campaign 与只读历史。run 目录内部只追加；归档在 `runs/archive/`。
- `assets/`：环境、权重、源码、缓存和 GPU 锁；布局见 `assets/README.md`。

## 不可破坏的约束

1. **Codex 是唯一搜索算法。** 不启动子智能体，不加 bandit、三臂、自动策略层、探索比例、
   候选配额或搜索时间预算。进程超时和 watchdog 只用于运行安全。
2. **Journal 是事实源。** 候选、评分、观察必须经 `src/lab/` 写入；memory 只能是 journal
   的只读 projection。不要让第二份状态、缓存摘要或索引成为事实。
3. **Reward 版本化固定。** V2 原文件 `src/biology/reward.json` 不动（历史逐位不变）；
   V4 通过 spec 字段 `reward_ruleset: "v4"` 选择（iphob advisory + per-target 锚定卡），
   见 `src/biology/reward_v4.json` 与 `calibration/anchors/`。不自行修改 AF3/Rosetta 参数或
   evaluator protocol。校准结论见 `calibration/`。
4. **GPU 锁。** 锁名 `gpu-<主机名>-<N>.lock`；删锁前必须用非阻塞 flock 确认无人持有。
5. **HF 离线。** 容器强制 `HF_HUB_OFFLINE=1`；下载只在宿主经 hf-mirror.com。
6. **Manifest 钉住的文件。** 改 `assets/sources/` 中被 sha256 钉住的文件，必须同步更新
   `assets/manifests/*.json` 和 patch 记录；`src/tests/test_germinal_manifest.py` 会拦。
7. **凭证。** Codex 凭证只读挂载或符号链接，不复制进 journal、artifact 或 Git。
8. **Python 3.10 兼容。** 远程节点可能没有 3.11+；`tomli` 已 vendored。

## 归档

旧 `run.py`/`fleet.py`/子智能体、`loop/`、旧提示词与旧报告在
`tasks/archive/legacy-harness-20261022/`；旧 run 在 `runs/archive/20261022-pre-lab/`。
归档**只读**：当前代码不得 import 归档模块，也不得为了兼容旧 state 增加 shim。若需要旧机制，
把最小想法重新实现到当前模块并配测试。
