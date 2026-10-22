# 多机 GPU 收拢（2026-10-12；2026-10-13 扩到六台）

三台机器挂同一个 NAS（`nas-shenshi.shenshi:/shenshikeji-nas2026` → `/data`），
项目路径三台完全一致，因此不需要任何文件同步。

| 机器 | IP | SSH | GPU | 备注 |
|---|---|---|---|---|
| GPU-node005-2404 | 60.165.238.191 | 本机 | 8×RTX4090 | 主控；python 3.12 |
| GPU-node001 | 60.165.239.113 | `fenyi@` 免密 | 8×RTX4090 | 0/1 号卡偶有别人的作业；python 3.10 |
| GPU-node002 | 60.165.239.114 | `fenyi@` 免密 | 8×RTX4090 | 2026-10-13 收编；python 3.10 |
| GPU-node003 | 60.165.239.31 | `fenyi@` 免密 | 8×RTX4090 | 2026-10-13 收编；有非本项目容器；python 3.10 |
| GPU-node004 | 60.165.239.35 | `fenyi@` 免密 | 8×RTX4090 | python 3.10 |
| GPU-node006-2404 | 60.165.238.152 | `fenyi@` 免密 | 8×RTX4090 | 2026-10-13 收编；python 3.12 |

机器注册表同时固化在 `config.toml` 的 `[[hosts]]`（启动脚本可编程读取）。
2026-10-13 收编动作：ssh-copy-id 免密、`docker load` 镜像（sha256 44cbbee6… 与
config.toml 一致）、`~/.codex/` 凭证 scp、`src/run.py --help` 链路验证通过。

## 一次性配置（已完成）

1. `docker save kangti-tools:ubuntu24-v1 | ssh <host> docker load`（镜像按 sha256 引用，ID 不变）
2. `scp ~/.codex/auth.json ~/.codex/config.toml <host>:~/.codex/`（codex 后端凭证）
3. 代码适配（已入库）：
   - `src/runtime.py` gpu_lease 锁名 = `gpu-<宿主机名>-<编号>.lock`，host 由 run.py
     写入 context.json（容器内 `socket.gethostname()` 是容器 ID，不能直接用），
     并有 `KANGTI_HOST` 环境变量兜底（docker_command 注入）。NFS `local_lock=none`
     保证 flock 跨机生效。
   - `src/settings.py` / `src/utils.py`：python 3.10 兼容（远程节点只有 3.10：
     vendored tomli 于 `src/vendor/tomli/`，`hashlib.file_digest` 有回退）。

## 在远程节点开 run（标准做法）

```bash
ssh fenyi@60.165.239.35 'cd /data/fenyiliu/kangti && \
  setsid nohup python3 src/run.py --target <T> --site <T>-vhh-exploration \
  --backend codex --workers 2 --gpus 0,1,2,3,4,5,6,7 \
  --label <label> --task <任务书.md> \
  > tasks/<logs>/remote-node004-<T>.log 2>&1 < /dev/null &'
```

- run 目录、锁、日志全部落 NFS，本机直接看，无需回传。
- 远程 run 的 `run.json.gpus` 是该远程机的物理编号；锁按宿主机名隔离，互不干扰。
- 容器内工具调用的显存探测走远程机本机 nvidia-smi，无需改造。

## 注意

- 远程无 sudo；不要装系统包。venv 的 `bin/python` 是指向 `/usr/bin/python3`
  的软链（远程=3.10），所以 venv 只能在容器内用（镜像 ubuntu24 = python 3.12），
  宿主层只跑 stdlib 的 run.py。
- node001 的 0/1 号卡有别人的进程（~5GB），lease 的 12GB 显存检查会自动避开。
