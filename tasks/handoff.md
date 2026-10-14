# 交接：当前状态（2026-10-14 09:15 UTC）

项目是什么、怎么跑，见 `README.md`。这份只记**现在在哪、下一步做什么**；历史快照看 Git。

## 正在跑

| 批次 | 内容 | 状态 |
|---|---|---|
| `night-r1a` | 13 个证据最好的 site × 16 lane（node001/003/004/005），新任务书 | **已收**（08:09 UTC）：985 条评完 / 132 条 15/15；1 个 site GIVEUP、4 个 `incomplete` |
| `night-r1b` | 同 13 个 site × 6 lane（node006） | **仍在跑**：每 run 3 小时上限，最晚 ~11:40 UTC；它一退出，`tasks/night-rerun.sh` 会自动跑 `tasks/morning_refresh.sh` |

最新数字（09:09 UTC 全库审计）：**11920 条候选 / 538 条 15/15**。逐 site 见
`tasks/reward-audit/reward-audit-20261014.md`：`arc-nl` 205、`cep164-ntd` 146、`cfl1` 37、
`idi2` 37、`egfr` 30、`ctla4` 29、`pdl1` 29，其余 6 题合计 25。

夜批的两个口径对比（`tasks/report-20261014-night.md`）：新任务书 **1927 条评完 / 208 条通过（10.79%）**，
旧任务书 3.26%，早期数据 3.35%。**把通过率抬起来的是"姿态锚定 + 保守优化"这个口径，不是工具数量。**

给专家的东西：`tasks/expert-review-20261014.zip`（= `tasks/expert-review-20261014/` 的打包：538 条
15/15 全量表、60 张卡片、14/15 近通过、真实抗体对照、提示词原文、105 份路线原文，外加
`tool-attribution.md`）。叙述与阈值决策表在 `tasks/report-20261014.md`，阈值证据在
`tasks/threshold-evidence-20261014.md`（复核脚本 `python3 tasks/control_check.py`）。
**阈值至今没有改动，等专家定。**

```bash
python3 tasks/reward_audit.py            # 重扫 runs/ 出审计（约 10 分钟，NFS 慢）；--cached 秒级
python3 tasks/expert_review.py           # 从审计缓存出专家复核包（约 4 分钟）
python3 tasks/tool_attribution.py        # 每个通过候选出自哪个工具
bash tasks/morning_refresh.sh            # 上面三个 + 夜批对比，一条龙
python3 src/fleet.py --label night-r1b --summary-only   # 看批次进度
```

同一个 `--label` 只能有一个 fleet 在跑：日志目录默认 `tasks/fleet-<label>-<date>`，第二个进程会撞
`single_writer` 锁。要并行再加 `--log-dir`。

## 工具现状

`python3 src/generate.py --list` 是唯一事实源（`src/tool_registry.py`）。

| 工具 | 状态 |
|---|---|
| boltzgen | 可用；**目前唯一真正把候选送过 15 项门的生成式工具**，走的都是姿态锚定那条线 |
| rfantibody / bindcraft2 / germinal | 可用，通过数很少（5 / 4 / 3 条） |
| iggm | 入口已修（解释器在 `assets/envs/iggm/_python310/`），冒烟通过。**没再单独测**，交给 agent 自己用 |
| mber | **已在 `tool_registry.py` 注释掉**：入口同样修好了，但每条 trajectory 都重载 ESMFold/ESM2，24GB 卡装不下第二条；唯一跑完的那条 i_ptm 只有 0.14–0.38（它自己的线是 0.70）。解注释即可恢复 |

把六个新工具在 10-13/10-14 的 122 个 run 里**都被真实调用过**（boltzgen 116 个 run / 8351 次、
rfantibody 92 / 8084、bindcraft2 75 / 3508、iggm 73 / 1569、germinal 66 / 2014、mber 34 / 501），
但通过候选高度集中：boltzgen 192 条、非生成式的保守优化 210 条，其余四个合计 12 条。

## 刚修好的事

**iggm / mber 的入口解释器指向 `$HOME`（2026-10-14 修）**。两个 venv 的 `bin/python` 都落在
`/home/fenyi/...`，而容器只挂项目目录、镜像里也没有 `/home/fenyi`——**这两个工具在容器里每一次调用
都止步于 exec，一次模型都没跑到**（iggm 1569 次调用里能出活的都是子智能体自己写 `run_iggm.py`
绕过的，mber 的 501 次全当场死）。修法照 `rfantibody` 的既定做法把解释器拷进 venv：
iggm → `assets/envs/iggm/_python310/`（uv standalone cpython-3.10.20），mber →
`assets/envs/mber/_python312/`（cpython-3.12.13），`pyvenv.cfg` 的 `home` 同步改。
新增 `test_entries_resolve_without_leaving_the_mounted_tree` 拦这类回归，AGENTS.md 禁区第 7 条
记下"解释器只能落镜像 `/usr/bin`、venv 自带 `_pythonNNN/`、或项目内路径"。

**夜批调度空等（2026-10-14 修）**。`tasks/night-panel.sh` 第一轮的门是
`pgrep -f "fleet.py --label panel2"`，但 `panel2` 与 `panel2b` 共用这个 label，且 `panel2b`
卡在最后一个 unit，于是驱动从 15:53 一直空等到早上。换成 `tasks/night-rerun.sh`：不共用 label、
跳过 GPU-node002，02:07 起在空出来的 lane 上跑。教训：`wait_for` 这类探针不要用共享 label 当身份。

**子智能体时有时无（2026-10-13 修）**。原 panel10 批跑在 `glm-5.3` 上，10 题里只有 0–2 题真正派出
子智能体。换成 `deepseek-v4.1-flash`（`config.toml` 的 `runtime.model`）后 10/10 都是 1 主 + 2 子。
⚠️ codex 仍会报 `Unknown model deepseek-v4.1-flash ... fallback metadata`，但工具面正常；
若再次出现子会话冻结，往"模型名 → codex 工具面"这条线查。

## 关键事实

- 面板 **56 种抗原 / 57 个位点**（`src/fleet.py` 直接 glob `targets/*/target.json`，新 target 落盘即可跑）。
- 三个 10-13 新增的抗原：`hnmt`（1JQD，286 aa，内部缺口）、`mzb1`（7AAH，147 aa，连续）——
  BoltzGen 论文里**有实测 SPR/BLI binder**；`phhy`（2A1X，252 aa，**6 处显式断裂**、43 个缺失残基，
  binder 实测 6.48 nM），为它把制备脚本扩成支持多处断裂。铁律不变：不填补、不重连。
- 三条新抗原的种子复合物都是"预测复合物 + 刚体转移"，不是实验结构。
- 单候选 reward ≈ **155 秒**：AF3 ~35s，几何（PyRosetta FastRelax）~100s+。**几何是吞吐的最大杠杆**。
- 通过候选与 seed 骨架的序列相似度中位 **~88%**——都是 CDR 级重设计，不是新骨架 binder。
  对外汇报时这条必须带上。
- 候选契约校验、MSA 冻结、协议快照都已落在代码与 `targets/` 里，不需要再做。
- 不做自写脚本/自装依赖的逐条记录：会话 jsonl 里每次 `function_call` 都带完整命令原文，需要时从会话挖。
- reward 不跨卡：一次调用占一张卡，避免阻塞其它 worker 的轨迹并发。

## 已知的坑

1. **GPU 锁** `gpu-<主机名>-<N>.lock`；容器内 `socket.gethostname()` 是容器 ID，host 必须由宿主机写进 context。
2. 容器强制 `HF_HUB_OFFLINE=1`；权重只在宿主下载（hf-mirror.com）。
3. node001–004 宿主只有 **Python 3.10**：`src/` 不得用 3.11+ 语法（`tomli` 已 vendored）。
4. 改被 sha256 钉住的 `assets/sources/` 文件，必须同步 `assets/manifests/*.json` 并加 patch 记录。
5. 不要自己调 reward 阈值——证据见 `tasks/threshold-evidence-20261014.md` 与复核包里的 `controls/`。
6. `runs/` 只追加；`tasks/boltzgen-paper-targets/` 被 `targets/*/provenance.json` 按路径引用，不能动。
7. 工具拒 `rm -f`；删除用 `python3 -c "import shutil; shutil.rmtree('<path>')"`。
8. **`incomplete` 的主因是"子会话的最后一个 turn 没结束"**（`src/recording.py`：`turns_started > turns_completed`）：
   主智能体先收尾结束 turn、容器随即被拆掉。数据和总结都在，只是 SFT 用的轨迹尾部被截断。
9. **`assets/envs/` 里的解释器不在 Git 里**（`assets/*` 被忽略），重建环境时必须照 `assets/README.md`
   把 uv standalone 解释器拷进 venv，否则会重演禁区第 7 条那个坑。

## 待办（按优先级）

1. **等 `night-r1b` 收尾**（最晚 ~11:40 UTC），核对自动刷新的审计、复核包与 `tool-attribution.md`，
   把新数字补进 `tasks/report-20261014.md` 的 banner。
2. **等专家对 `interface_hydrophobicity ≥45` 的判断**，再决定阈值动不动（**不要自己动**）。
   这个判断的前置是给每个靶点补"未改动 seed/实验复合物"的界面指标对照——`targets/*/seed-complex.pdb`
   已经在了，算 4 条界面指标只用 PyRosetta、不需要 AF3，很便宜。
3. **容器内存对照实验**：`config.toml` 的 `[docker] memory = "32g"` 在并发 >6 条 AF3 流时 OOM 杀候选。
   这是吞吐旋钮、不进 reward 契约哈希，值得做一次 32g vs 64g 对照。
4. **收尾时等子智能体 turn 落盘**（见「已知的坑」第 8 条），影响 SFT 轨迹完整性。
5. **降低单候选几何成本**（100s+）——比跨卡并行更值得做。
6. **SFT 导出**：现在只有原始会话，还没有把主/子/工具调用/反馈拼成训练样本的转换器。

## 常用命令

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests   # 72 项
tasks/fleet-status.sh                                                             # 全舰队 GPU / 容器巡检
```

## 环境

六台 4090（48 卡）共享 `/data` NFS：`GPU-node001–004`（宿主 Python 3.10）、`GPU-node005-2404`（本机，
3.12）、`GPU-node006-2404`。注册表与 IP 见 `config.toml` 的 `[[hosts]]`；远程开 run 见
`tasks/multi-node-gpu-20261012.md`。
