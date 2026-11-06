# assets/ 布局约定

六台机器共享同一 NFS 挂载，路径在全部机器上完全一致。除 `sources/`、`manifests/` 与本文件外，
本目录不进 Git（见根 `.gitignore`）——环境和权重按下面的约定重建。

| 子目录 | 内容 | 约定 |
|---|---|---|
| `envs/` | 各工具独立 venv（af3、biology、numbering、bindcraft2、germinal、chai、protenix、boltz、mol1 等） | 一工具一 venv；`biology` 是 reward/几何的公共 env。容器内注意 venv python 软链指向的宿主解释器版本：只能指镜像里的 `/usr/bin/python*` 或 venv 自带的 `_pythonNNN/`（uv standalone 拷入，如 `envs/rfantibody/_python310`、`envs/iggm/_python310`、`envs/mber/_python312`），指向 `$HOME` 的 symlink 在容器里是断的（AGENTS.md 禁区 7，`test_tool_registry.py` 会拦） |
| `sources/` | 固定 commit 的上游源码或固定发行包说明；克隆/快照可不纳入本仓库，由 manifest 固定 | 每个工具必须有 `README.kangti.md`（环境/权重/运行方式/已知坑）并进 Git；文件完整性由 `manifests/<tool>.json` 的 sha256 钉住——**本地 patch 必须同步更新 manifest 并在条目里加 `patch` 记录**（2026-10-12 germinal 教训：patch 未 bless 会把 live reward 全部判 incomplete） |
| `tools/` | 被 config.toml 按 sha256 钉住的"脚本级"工具（alphafold3 运行脚本、numbering、proteinmpnn、boltzgen example） | 与 `sources/` 的区别：这里是直接被管道调用的单脚本/小目录；config 或 manifest 改哈希前不许动 |
| `models/` | 模型权重（af3、boltzgen、bindcraft2、germinal/chai、protenix、boltz、mol1 等） | 大文件不进 Git；下载必须完整（`*.part` 残留一律删除）。proteinmpnn 与 rfantibody 的 MPNN 权重为同源重复，暂保留各自路径 |
| `cache/` | jax（AF3 编译缓存，config 引用）与 huggingface / torch / uv / xdg / triton / cuda 共享缓存；除 jax 外都是可再生的下载或编译缓存，空间紧张时可删 | 容器内强制 `HF_HUB_OFFLINE=1`；新权重先在宿主下载（hf-mirror.com）再软链进 `cache/huggingface/hub/`；Triton/CUDA 缓存也必须指向可写目录 |
| `locks/` | GPU flock：`gpu-<主机名>-<N>.lock` | 锁名必须带主机名（容器内 `socket.gethostname()` 是容器 ID，用 `KANGTI_HOST` 或 context 的 host 字段）。**在持有的锁文件不可删除**（删除会让后续请求拿到同名新文件，互斥失效）；清理前用非阻塞 flock 验证无人持有 |
| `data/` | CCD 组分库、MSA 数据 | af3 的 `LIBCIFPP_DATA_DIR` 指向这里 |
| `manifests/` | 各工具固化清单（版本/commit/文件 sha256） | 进 Git；与 sources/ 同步维护 |
| `codex/` | agent CLI 的容器内家目录模板 | 凭证只在宿主 `~/.codex`，运行时只读挂载；`codex-code-mode-host` 是二进制依赖，别删 |

计算 worker 的镜像由 `envs/compute/Dockerfile` 和 `manifests/compute-worker.json` 固定，
以现有 `kangti-tools` 镜像为底，只补 Python/CUDA 编译工具；NVIDIA 驱动库由运行时从宿主机注入。
节点先通过真实 `cuInit` 和显存检查，不能用 `nvidia-smi` 有空卡代替可用性判断。

## 新工具固化 checklist

1. `envs/<tool>/` 建 venv并钉版本；2. `sources/<tool>/` 放源码 + 写 `README.kangti.md`；
3. `models/<tool>/` 备齐权重；4. `manifests/<tool>.json` 记录 commit 与关键文件 sha256；
5. `runs/archive/studies/smokes/<tool>-smoke/` 跑最小冒烟并留证据；6. 可复用任务输入放 `docs/prompts/tasks/`，实际输入由 launch 冻结在 run 内。

## schema-2 执行环境补充（2026-11-06）

Agent 容器只运行 harness 和 Lab 客户端，科学 venv/模型留在可信执行层。ESMFold2 专用环境必须自己安装 safetensors，不能依赖用户 HOME 的 site-packages；已验证使用 `assets/envs/compute/wheels/safetensors-0.8.0-cp310-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`。计算池仍可使用固定 r5 镜像内的依赖。
