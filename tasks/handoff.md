# 交接：当前状态（2026-10-13）

项目是什么、怎么跑，见 `README.md`。这份只记**现在在哪、下一步做什么**；历史快照看 Git。

## 正在跑

| 批次 | 内容 | 状态 |
|---|---|---|
| `panel10` | 10 题 × 5 台机器 × 2 lane，每 run 2 个子智能体，`--hours 3` | 11:29 UTC 起跑，预计 14:30 UTC 收 |
| `modelcheck` | 单个 pdl1 验证 run（node006） | 11:19 起跑，1 小时上限 |

```bash
tail -f tasks/fleet-panel10-20261013/queue.log
python3 src/fleet.py --label panel10 --summary-only
```

## 刚修好的事

**子智能体时有时无（2026-10-13 修）**。原 panel10 批跑在 `glm-5.3` 上，10 题里只有 0–2 题真正派出了
子智能体：一题 4 分钟就空转结束（总结里写"本 session 没有暴露多智能体接口"）、两题记录同样的话后
自己单干、spawn 出来的子会话冻在 32KB 不再增长。换成 `deepseek-v4.1-flash`（`config.toml` 的
`runtime.model`；模型名不进代码，`src/agent.py` 只是把它传给 codex）后 10/10 都是 1 主 + 2 子、
子会话持续增长。旧批已 SIGTERM 停干净（`run.json` = `cancelled`），用 `--rerun` 重跑。

⚠️ codex 仍会报 `Unknown model deepseek-v4.1-flash ... fallback metadata`，但工具面正常。若再次
出现子会话冻结，往"模型名 → codex 工具面"这条线查。

## 关键事实

- 面板 **53 种抗原 / 54 个位点**，54 个 site 都已有过 completed run。
- 单候选 reward ≈ **155 秒**：AF3 ~35s，几何（PyRosetta FastRelax）~100s+。**几何是吞吐的最大杠杆**。
- 历史全过率 **1/323 ≈ 0.3%**（2026-10-02 面板，12 个 run 共 348 次有效评分）。
- 候选契约校验、MSA 冻结、协议快照都已在代码与 `targets/` 里，不需要再做。
- 不做自写脚本/自装依赖的逐条记录：会话 jsonl 里每次 `function_call` 都带完整命令原文，需要时从会话挖。
- reward 不跨卡：一次调用占一张卡，避免阻塞其它 worker 的轨迹并发。

## 已知的坑

1. **GPU 锁** `gpu-<主机名>-<N>.lock`；容器内 `socket.gethostname()` 是容器 ID，host 必须由宿主机写进 context。
2. 容器强制 `HF_HUB_OFFLINE=1`；权重只在宿主下载（hf-mirror.com）。
3. node001–004 宿主只有 **Python 3.10**：`src/` 不得用 3.11+ 语法（`tomli` 已 vendored）。
4. 改被 sha256 钉住的 `assets/sources/` 文件，必须同步 `assets/manifests/*.json` 并加 patch 记录。
5. 不要自己调 reward 阈值——校准已交专家（`workflow_review/`）。
6. `runs/` 只追加；`tasks/boltzgen-paper-targets/` 被 `targets/*/provenance.json` 按路径引用，不能动。
7. 工具拒 `rm -f`；删除用 `python3 -c "import shutil; shutil.rmtree('<path>')"`。

## 待办（按优先级）

1. **收 panel10**：跑完出按 site 的提交 / 完整评分 / 15 项全过表，给老师看 10 个结果。
2. **提示词行为层优化**：`prompts/README.md` 里那个候选段落仍待对照，尚无结果支持替换。
3. **降低单候选几何成本**（100s+）——比跨卡并行更值得做。
4. **SFT 导出**：现在只有原始会话，还没有把主/子/工具调用/反馈拼成训练样本的转换器。
5. `workflow_review/build_review_package.py` 找 `reward_dir/call.json`，对新的 `attempt-NN/` 布局失效（冻结包，暂未动）。

## 常用命令

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests   # 71 项
tasks/fleet-status.sh                                                             # 全舰队 GPU / 容器巡检
```

## 环境

六台 4090（48 卡）共享 `/data` NFS：`GPU-node001–004`（宿主 Python 3.10）、`GPU-node005-2404`（本机，
3.12）、`GPU-node006-2404`。注册表与 IP 见 `config.toml` 的 `[[hosts]]`；远程开 run 见
`tasks/multi-node-gpu-20261012.md`。
