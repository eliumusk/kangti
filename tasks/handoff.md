# 交接：当前状态（2026-10-14 02:30 UTC）

项目是什么、怎么跑，见 `README.md`。这份只记**现在在哪、下一步做什么**；历史快照看 Git。

## 正在跑

| 批次 | 内容 | 状态 |
|---|---|---|
| `panel10` | 10 题 × 5 台机器 × 2 lane，每 run 2 个子智能体，`--hours 3` | 已收：9 个 run `completed`，3 个 `incomplete`（见下「已知的坑」第 8 条） |
| `panel2` phase1 | node006 整机 6 lane，6 个 site | 13:17 起，3 小时上限 |
| `panel2` phase2 | node001–005 × 4 lane，40 个 site（含新加的 `hnmt` / `mzb1`） | 14:51 起，log `tasks/fleet-panel2b-20261013` |
| `night-n006` | node006 × 6 lane，6 个最有把握的 site，新任务书 | 15:40 起，3 小时上限 |
| `night-r1a/r1b` | 13 个证据最好的 site，22 lane（node001/003/004/005 + node006），新任务书 | **02:07 起**，`tasks/night-rerun.sh`，循环到 05:30 |

最新数字（05:29 UTC，全库审计）：**11629 条候选 / 513 条 15/15**（其中 161 条来自 10-14 夜批）。
逐 site 见
`tasks/reward-audit/reward-audit-20261014.md`；通过集中在 `arc-nl` 165、`cep164-ntd` 121、
`idi2` 28、`pdl1` 21（其余 8 题合计 17）。

给专家的材料：`tasks/report-20261014.md`（结论 + 阈值决策表 + 索引）、
`tasks/expert-review-20261014/`（513 条 15/15 全量表 + 60 条卡片 + 近通过 + 对照 + 提示词 +
`tool-attribution.md`：这些抗体分别出自哪个工具）、
`tasks/reward-audit/reward-audit-20261013.md`（全库 6204 条候选的逐规则/逐 site 审计）。

阈值校准证据：`tasks/threshold-evidence-20261014.md`，复核脚本 `python3 tasks/control_check.py`。

```bash
python3 tasks/reward_audit.py            # 重扫 runs/ 并出审计（约 10 分钟，NFS 慢）
python3 tasks/reward_audit.py --cached   # 用缓存重出报告（秒级）
python3 tasks/expert_review.py           # 从审计缓存出专家复核包
```

```bash
tail -f tasks/fleet-panel10-20261013/queue.log
python3 src/fleet.py --label panel10 --summary-only
```

同一个 `--label` 只能有一个 fleet 在跑：日志目录默认 `tasks/fleet-<label>-<date>`，第二个进程会撞
`single_writer` 锁（phase2 第一次派发就是这样空转失败的）。要并行再加 `--log-dir`。

## 刚修好的事

**夜批调度空等（2026-10-14 修）**。`tasks/night-panel.sh` 第一轮的门是
`pgrep -f "fleet.py --label panel2"`，但 `panel2` 与 `panel2b` 共用这个 label，且 `panel2b`
卡在最后一个 unit（`idi2`，GPU-node002，attempt-5），于是驱动从 15:53 一直等到早上，
`night-r1/r2/r3` 从未启动。已 kill 该驱动，换成 `tasks/night-rerun.sh`：不共用 label、
跳过 GPU-node002，02:07 起在空出来的 22 条 lane 上跑，仍循环到 05:30 并自动刷新报告。
教训：`wait_for` 这类探针不要用共享 label 当身份。

**iggm / mber 两个工具入口全废（2026-10-14 修）**。两个 venv 的 `bin/python` 都指向
`$HOME`（iggm → `~/.local/share/uv/python/cpython-3.10.20`，mber → `~/.local/bin/python`），
容器只挂项目目录、镜像里也没有 `/home/fenyi`，所以 `generate.py --tool iggm` 直接
`FileNotFoundError: Installed entry missing`，mber 则是 shebang 报
`No such file or directory: .../mber-vhh`。**这两个工具在容器里从来没有真正跑起来过**：
iggm 那 1569 次调用里能出活的都是子智能体自己写 `run_iggm.py` 绕过的，mber 的 501 次调用
全部当场死掉。修法是照 rfantibody 的既定做法把解释器拷进 venv：iggm 用 uv standalone
cpython-3.10.20 → `assets/envs/iggm/_python310/`，mber 用 uv standalone cpython-3.12.13 →
`assets/envs/mber/_python312/`，`pyvenv.cfg` 的 `home` 同步改掉。容器内实测两个解释器都
`sys.prefix` = 自己的 venv、能 import torch。新增
`test_entries_resolve_without_leaving_the_mounted_tree` 拦这类回归，AGENTS.md 禁区第 7 条
记下"解释器只能落镜像 /usr/bin、venv 自带 `_pythonNNN/`、或项目内路径"。
**冒烟结果（06:00 UTC）**：iggm 跑通，`tasks/iggm-smoke/` 用新解释器算出全新 PDB
（8q94 例子，8.79 s/it）；mber 也是**第一次真正跑起来**（此前 501 次调用全在 exec 阶段就死了），
但租到整卡后只有第 1 条 trajectory 跑完（257 s），第 2 条又在 `_setup_models` OOM——
每条 trajectory 都重新加载 ESMFold 等模型，24GB 连第二条都装不下。而且第 1 条的 i_ptm
只有 0.14–0.38，远低于它自己的 0.70 过滤器，accepted 0 条。**结论：mber 现在不值得投算力**
（要整卡独占、一条 trajectory 一个进程，产物方向也不对）。要留就把 capability 写成"环境受限"，
不留就从 `tool_registry` 摘掉——等一句话。

**子智能体时有时无（2026-10-13 修）**。原 panel10 批跑在 `glm-5.3` 上，10 题里只有 0–2 题真正派出了
子智能体：一题 4 分钟就空转结束（总结里写"本 session 没有暴露多智能体接口"）、两题记录同样的话后
自己单干、spawn 出来的子会话冻在 32KB 不再增长。换成 `deepseek-v4.1-flash`（`config.toml` 的
`runtime.model`；模型名不进代码，`src/agent.py` 只是把它传给 codex）后 10/10 都是 1 主 + 2 子、
子会话持续增长。旧批已 SIGTERM 停干净（`run.json` = `cancelled`），用 `--rerun` 重跑。

⚠️ codex 仍会报 `Unknown model deepseek-v4.1-flash ... fallback metadata`，但工具面正常。若再次
出现子会话冻结，往"模型名 → codex 工具面"这条线查。

## 关键事实

- 面板 **56 种抗原 / 57 个位点**（`src/fleet.py` 直接 glob `targets/*/target.json`，新 target 落盘即可跑）。
- 2026-10-13 又加 `phhy`（2A1X，252 aa，**6 处显式断裂**、43 个缺失残基、N 端 1 个残基缺骨架 N 被声明剔除）；
  binder 实测 6.48 nM。`construct_continuity()` 已支持"声明多处断裂"，铁律不变：不填补、不重连。
- 2026-10-13 新增 `hnmt`（1JQD，286 aa，内部缺口 9→12）与 `mzb1`（7AAH，147 aa，连续）：都是
  BoltzGen 论文里**有实测 SPR/BLI binder** 的靶点，种子复合物仍是"预测复合物 + 刚体转移"，不是实验结构。
  入口：`targets/prepare_boltzgen_paper.py`（wave 2，独立 MSA 批次 `targets/msa-boltzgen-paper-2-20261013.*`）。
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
5. 不要自己调 reward 阈值——校准已交专家，证据见 `tasks/threshold-evidence-20261014.md`
   与复核包里的 `controls/`。
6. `runs/` 只追加；`tasks/boltzgen-paper-targets/` 被 `targets/*/provenance.json` 按路径引用，不能动。
7. 工具拒 `rm -f`；删除用 `python3 -c "import shutil; shutil.rmtree('<path>')"`。
8. **`incomplete` 的主因是"子会话的最后一个 turn 没结束"**（`src/recording.py`：`turns_started > turns_completed`）。
   panel10 的 3 个 run 里主会话抓取完整、两个 worker 各差最后一个 turn——主智能体先收尾结束 turn，
  容器随即被拆掉。数据和总结都在，只是轨迹尾部被截断。要不要在 run 收尾时等 worker turn 落盘，待定。

## 待办（按优先级）

1. **iggm 的定向实验**（冒烟已通过，见「刚修好的事」）。别再用 `--run_task design`——它出的是
   de novo 姿态（实测 sc_rmsd 44 Å、ipTM 0.15、ipSAE 0），和我们已经证死的路线同一类。值得试的是
   `inverse_design` / `fr_design` / `affinity_maturation`：给定结构只改序列，正对上"姿态锚定"的
   过门条件。**mber 待你一句话定去留**（冒烟证据见上）。
2. **收夜批 + 更新 `tasks/report-20261014.md` 的数字**（报告里的数字是 15:50 的快照），
   然后按专家对 `interface_hydrophobicity ≥45` 的判断决定要不要动阈值（**不要自己动**）。
2. **口径结论**：今天证实"姿态锚定 + CDR 重设计"才稳定过门（arc-nl 106/246），de novo 姿态全灭；
   夜批任务书 `tasks/panel-routes-20261013.md` 已按此改写，明早对比两个口径的通过数即可固化。
3. **容器内存对照实验**：`config.toml` 的 `[docker] memory = "32g"` 在并发 >6 条 AF3 流时 OOM 杀候选
   （证据 `runs/20261013-arc-nl-vhh-panel10-002/summary.md`）。这是吞吐旋钮、不进 reward 契约哈希，
   值得做一次 32g vs 64g 对照。
4. **收尾时等子智能体 turn 落盘**：现在主智能体先结束 turn 会把 worker 的最后一个 turn 截断
   （今天 3/10 个 run 因此 `incomplete`），影响 SFT 轨迹完整性。
5. **降低单候选几何成本**（100s+）——比跨卡并行更值得做。
6. **SFT 导出**：现在只有原始会话，还没有把主/子/工具调用/反馈拼成训练样本的转换器。
7. 旧复核包 `workflow_review/` 已移入 `tasks/archive/workflow_review-20261011/`，由
   `tasks/expert_review.py` 取代（新脚本兼容 `call.json` 与 `attempt-NN/` 两种布局）；
   新包改由 `tasks/reward_audit.py` + `tasks/expert_review.py` 生成。

## 常用命令

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests   # 71 项
tasks/fleet-status.sh                                                             # 全舰队 GPU / 容器巡检
```

## 环境

六台 4090（48 卡）共享 `/data` NFS：`GPU-node001–004`（宿主 Python 3.10）、`GPU-node005-2404`（本机，
3.12）、`GPU-node006-2404`。注册表与 IP 见 `config.toml` 的 `[[hosts]]`；远程开 run 见
`tasks/multi-node-gpu-20261012.md`。
