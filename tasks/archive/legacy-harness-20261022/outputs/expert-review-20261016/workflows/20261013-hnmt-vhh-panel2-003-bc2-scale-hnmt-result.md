# HNMT VHH — BindCraft2 扩量 + 存量回评（workers/bc2-scale-hnmt）

**口径声明（诚实性）.** 下面所有数字都是**结构筛选**结果，协议为本次 context 冻结的
`germinal-af3-hnmt-target-msa-screening-20261013`（新做 AF3 推理 + PyRosetta 几何 + ipSAE，15 条规则）。
**通过 ≠ 结合 ≠ 亲和力 ≠ 功能证据。** 生成但未送评/未跑完的 = *generated, not evaluated*（≠ failed ≠ passed）。
提交给 reward 的结构一律是生成器自身坐标集（BindCraft2 的 hallucination 轨迹、它自己 pipeline 内的 AF2 refold、
或 3_Ranked 的 accepted design）；除重新格式化坐标外没有改写任何原子坐标，也没有用已有 AF3 预测回填设计结构去迎合 `sc_rmsd`。
评分规则（`src/biology/reward.json` 的 15 项与阈值）本次**未做任何修改**；缺失指标 / 计算失败 / 未过筛一律如实保留。

**最终版**，收口于 2026-10-13 22:00Z（deadline 22:15Z）。所有 reward 流已于 22:00Z 自然跑完，21:55Z 起未再提交新候选，
`monitor.sh` / `harvest_loop.sh` 已停。`scores.tsv` / `scores-history.tsv` / `candidate-ledger.tsv` 与本文件同批生成。

---

## 0. 结论速览

**本 run 新评出的近通过（≥13/15）候选 = 14 条，全部是本次新起 campaign 的 `2_Refolded/Complexes`**
（BindCraft2 pipeline 自己的 AF2 复折复合物）；其中 **2 条满通过 15/15、8 条 14/15、4 条 13/15**：

| n/15 | id（前缀 `bc2-campaign-0X-design_`） | 未过项 | sc_rmsd | ipTM | pTM | pAE | ipSAE | pDockQ2 | iHyd | shape |
|---|---|---|---|---|---|---|---|---|---|---|
| **15/15** | `campaign-00-…l125_1b2bacb25df1873c_candidate9` | — | 1.28 | 0.87 | 0.90 | 5.36 | 0.696 | 0.794 | 45.45 | 0.68 |
| **15/15** | `campaign-02-…l129_959e8594f77a11af_candidate5` | — | 1.45 | 0.81 | 0.86 | 7.06 | 0.610 | 0.573 | 45.45 | 0.66 |
| 14/15 | `campaign-00-…l125_…_candidate1` | interface_hydrophobicity (40.00) | 1.04 | 0.87 | 0.90 | 5.49 | 0.745 | 0.814 | 40.00 | 0.69 |
| 14/15 | `campaign-00-…l125_…_candidate10` | interface_hydrophobicity (41.67) | 1.10 | 0.89 | 0.91 | 5.26 | 0.755 | 0.846 | 41.67 | 0.67 |
| 14/15 | `campaign-00-…l125_…_candidate2` | interface_hydrophobicity (40.00) | 2.64 | 0.84 | 0.89 | 5.67 | 0.657 | 0.720 | 40.00 | 0.60 |
| 14/15 | `campaign-00-…l125_…_candidate3` | interface_hydrophobicity (39.13) | 1.36 | 0.87 | 0.89 | 5.79 | 0.717 | 0.804 | 39.13 | 0.67 |
| 14/15 | `campaign-00-…l125_…_candidate4` | interface_shape_comp (0.59) | 2.36 | 0.87 | 0.89 | 5.81 | 0.748 | 0.810 | 45.45 | 0.59 |
| 14/15 | `campaign-00-…l125_…_candidate5` | interface_hydrophobicity (33.33) | 3.47 | 0.80 | 0.87 | 6.18 | 0.625 | 0.654 | 33.33 | 0.62 |
| 14/15 | `campaign-00-…l125_…_candidate7` | surface_hydrophobicity | 1.64 | 0.86 | 0.89 | 5.56 | 0.725 | 0.802 | 47.62 | 0.65 |
| 14/15 | `campaign-00-…l135_78833add2d73fc98_candidate1` | interface_hydrophobicity (27.78) | 3.29 | 0.78 | 0.82 | 7.55 | 0.679 | 0.512 | 27.78 | 0.63 |
| 13/15 | `campaign-00-…l125_…_candidate6` | interface_shape_comp (0.59) + interface_hydrophobicity (29.17) | 2.74 | 0.80 | 0.87 | 6.00 | 0.623 | 0.631 | 29.17 | 0.59 |
| 13/15 | `campaign-00-…l125_…_candidate8` | interface_shape_comp (0.59) + interface_hydrophobicity (32.00) | 2.54 | 0.84 | 0.88 | 5.94 | 0.671 | 0.719 | 32.00 | 0.59 |
| 13/15 | `campaign-00-…l135_…_candidate3` | external_pae (8.19) + interface_hydrophobicity (25.00) | 5.17 | 0.78 | 0.80 | 8.19 | 0.668 | 0.416 | 25.00 | 0.72 |
| 13/15 | `campaign-02-…l129_…_candidate6` | ipsae (0.592) + interface_hydrophobicity (43.48) | 2.53 | 0.81 | 0.86 | 7.24 | 0.592 | 0.555 | 43.48 | 0.61 |

（完整 33 行、含全部指标与 `reward_dir` 见 `scores.tsv`；历史对照见 `scores-history.tsv`，只读、未重算。）

**两个高分家族（均为本 run 新建 campaign 的 refold）**：
- `campaign-00` / `design_l125_1b2bacb25df1873c`：**10 个 refold 全部 ≥13/15**（1×15/15、7×14/15、2×13/15）。
- `campaign-02` / `design_l129_959e8594f77a11af`：8 个 refold 中 2 条 ≥13/15（1×15/15、1×13/15），其余 4–8/15。

---

## 1. 做了什么

两条腿，按 `task-01.md`：

**(A) 存量回评（`reused`）**：从 run 001 / run 002 磁盘核对出**从未送过 reward** 的 BindCraft2 结构
（`candidates/backlog-*.json`），与两轮所有 `reward*/metrics.json` 按 **id 和 binder 序列**双重去重，
复制进 `designs/reuse/`（只复制、未改坐标）后送 reward → `reward/backlog-{a,b,c}-01`。
共 **6 条**成功评出（其余为 id/序列重复，按要求跳过）；这 6 条即 §3 的 `reused: <run>/<path>`。

**(B) 新生成（`new (this run)`）**：用**新的、互不相同的 campaign_seed** 跑 BindCraft2
（`generate.py` 入口 + GPU 租约），harvest `1_Trajectories` / `2_Refolded/Complexes` / `3_Ranked` **全部**产物
（不只 3_Ranked），CIF→PDB 只重排坐标并用 `biology.structures.pdb_sequences` 校验 A 链 = 固定 286 aa 抗原。
共评出 **27 条**新结构。

**候选计数（最终）**：本 run 共送评 **33 条并全部得到 reward 结果**（**27 new + 6 reused**），
即 `scores.tsv` 的 33 行；另有若干 harvested/已排队但未跑完的结构，按诚实口径单列于 §5「generated, not evaluated」，
**不计入**近通过计数。

---

## 2. 关键发现（本批最有价值的结论）

**新 campaign 的 `2_Refolded`（AF2 复折复合物）才是高产田，历史 backlog 不是。**

- `campaign-00`（`campaign_seed=101`）轨迹 `design_l125_1b2bacb25df1873c` 的 **10 个 refold 全部 ≥13/15**，
  `sc_rmsd` 1.0–3.5 Å、`ipTM` 0.80–0.89、`ipSAE` 0.62–0.76。
- 对照：**历史 backlog 的其它轨迹普遍只有 4–8/15**，`sc_rmsd` 4.7–68 Å、`ipTM` 0.08–0.30
  （如 `l129_02d0a367fbc6c576_candidate4` 8/15、`sc_rmsd` 12.66；`l114_26d2ebbd68c21176_candidate7` 6/15、`sc_rmsd` 61.6）。
- **"回评存量" 这条腿本批产率远低于预期**：6 条 reused 最高仅 8/15。真正放大近通过数量的是**新 campaign 的 refold 批次**。
- 结论：**姿态可复现性是瓶颈**；新 seed 的新序列族能显著提升可复现性。

**"不是刷某一项"。** 14 条近通过里未过项自然分散：`interface_hydrophobicity`（9 条）、
`interface_shape_comp`（3 条，其中 1 条差 0.01）、`surface_hydrophobicity`（1 条）、`external_pae`（1 条）、`ipsae`（1 条），
且多条 iHyd 是过的（45.45/47.62/43.48）。⇒ 新序列族本身就在各项阈值之间自然分布，
**无需**按 task-01 §2.3 那条已被证伪的"堆疏水"路线改序列（那会把 ipTM/ipSAE 一起打崩）。本批目标（**数量**）正是靠这条自然分布达成。

**重要保留（诚实性）**：14 条近通过里有 **8 条（全部是 l125 的 refold）被 BindCraft2 自身的过滤器判为 `rejected`**，
未过项是 `Off_Paratope_Contact_Fraction`（见 `provenance-bc2.json` 的 `bindcraft_metrics.outcome`）；
另有 6 条是 BindCraft2 自己 `passed` 的。也就是说，**本 run 冻结的 15 项结构筛选口径与 BindCraft2 内部过滤器并不一致**：
前者更看重 AF3 复现的姿态置信（ipTM/ipSAE/pAE）与几何，后者额外惩罚 off-paratope 接触。
本报告一律以**本 run 冻结口径**计数，并如实标出这一分歧——不改变任何 measurements，只是口径注记。

**seed 复现性（用于定位高产轨迹）**：轨迹骨架由 `fold_in(PRNGKey(campaign_seed), trajectory_number)` 决定，
故 `campaign_seed=0` 的 1 号轨迹长度恒为 127（run 001 的 `design_l127_*` 家族）；本批 `campaign-02`（`campaign_seed=0`）
1 号轨迹 = `design_l127_614e26ebd0b4f37a`（长度同为 127）。带随机性的 `campaign_seed=101` 给出了**全新且更可复现**的
`l125` 轨迹——这是本批最大的方法论收获；`campaign_seed=0` 的 2 号轨迹 `l129_959e8594f77a11af` 也产出了 1 条 15/15。

---

## 3. 命令与产物（可复核）

**新生成（BindCraft2）** —— 一律走 `generate.py` 入口（GPU 租约由入口处理）：

```
cd /data/fenyiliu/kangti/runs/20261013-hnmt-vhh-panel2-003
python3 /data/fenyiliu/kangti/src/generate.py --tool bindcraft2 --gpus 0,1,2,3,4,5,6,7 --timeout 9000 \
  --workspace /data/fenyiliu/kangti/runs/20261013-hnmt-vhh-panel2-003 \
  --output workers/bc2-scale-hnmt/run-shard101 -- workers/bc2-scale-hnmt/settings/settings-seed101.json  # → campaign-00 (seed 101)
python3 /data/fenyiliu/kangti/src/generate.py --tool bindcraft2 --gpus ... --output .../run-shard000 \
  -- .../settings/settings-seed000.json    # → campaign-02 (seed 0)
python3 /data/fenyiliu/kangti/src/generate.py --tool bindcraft2 --gpus ... --output .../run-shard202 \
  -- .../settings/settings-seed202-forced.json   # → 被取消（未租到 GPU，见 §4）
```
settings 由 `assets/sources/bindcraft2/settings.vhh.template.json` 复制后只改占位 +
`campaign_seed` / `number_of_final_designs` / `max_trajectories` / `save_*`（见 `settings/`）。
`targets[0] = {name: hnmt, target_path: <run根>/input/target_A.pdb, chains: "A", hotspots: "196,211,213"}`，
`modality: "VHH"`，未加 BindCraft1 风格键。
日志：`logs/shard101.log`、`logs/shard000.log`、`logs/shard202.log`、`run-shard*/logs/stdout.jsonl`、`run-shard*/step.json`。

**harvest**：`harvest_bc2.py`（CIF→PDB 用 `cif_no_occupancy_to_pdb.py`，只重排坐标；A 链用
`PYTHONPATH=/data/fenyiliu/kangti/src` + `/data/fenyiliu/kangti/assets/envs/biology/bin/python` 的
`biology.structures.pdb_sequences` 校验为固定 286 aa 抗原）→ `designs/bc2/` + `candidates-bc2.json` +
`provenance-bc2.json`（含 `structure_origin`、`source`、`source_sha256`、`pdb_sha256`、BindCraft2 内部指标）。
循环 harvest 日志：`logs/harvest.log`（最后一轮 `new(unseen): 1`，refold 已收尽）。

**reward**：`scripts/reward_driver.py <batch> <outdir>`，内部对**同一份候选文件 + 同一个 `--output`** 反复调用
```
python3 /data/fenyiliu/kangti/src/tools.py --context \
  /data/fenyiliu/kangti/runs/20261013-hnmt-vhh-panel2-003/workers/context-local-ns.json \
  reward --output workers/bc2-scale-hnmt/<outdir> --candidates workers/bc2-scale-hnmt/<batch>.json
```
直到 `pending_candidates` 为空（靠 `metrics.json` 续跑，已算过的不重算）。日志：`logs/reward-*.log`。

**本 run 的 reward 输出目录（最终状态）**：

| 目录 | 内容 | 状态 |
|---|---|---|
| `reward/backlog-a-01` | 存量回评 | 4 已评 + 3 未跑完（见 §5） |
| `reward/backlog-b-01` | 存量回评 | 1 已评 + 7 未跑完 |
| `reward/backlog-c-01` | 存量回评 | 1 已评 + 10 未跑完 |
| `reward/new-01` | `campaign-00` l125 refold ×10 + trajectory | **drained（11/11，含 1×15/15、7×14/15、2×13/15）** |
| `reward/new-02` | `campaign-00` l135 refold ×3 + trajectory | drained（4/4） |
| `reward/new-03a-01`、`new-03b-01` | `campaign-02` l127 refold ×4 + trajectory | 3 已评；trajectory 未跑完 |
| `reward/new-05-01` | 曾用于 l129 的旧目录（被 05a/05b 取代） | 1 已评（重复项），其余由 05a/05b 完成 |
| `reward/new-05a-01`、`new-05b-01` | `campaign-02` l129 refold ×7 | **drained（7/7，含 1×15/15、1×13/15）** |

每个目录含 `metrics.json`（逐候选原始测量）、`request.json`、`candidates/<id>/{af3,geometry,ipsae,numbering-*}`；
批次跑满时另生成 `reward-report.json`（权威批量报告）。汇总产物：`scores.tsv`、`scores-history.tsv`、
`candidate-ledger.tsv`（每行含 `pdb_sha256`，可核对坐标来源）。

---

## 4. 环境偏差、调度与失败（如实记录）

- 容器 cgroup：4 CPU / 32 GiB（`nproc=4`，`memory.max=34359738368`）；宿主 8×RTX4090，与其它租户共用。
- **锁命名空间偏差（沿用上一轮结论）**：`context.json` 的 `host` 是宿主名 `GPU-node002`，而 `generate.py`
  实际用容器 hostname 做 GPU 锁命名空间。因此 reward 用 `workers/context-local-ns.json`
  （= `context.json` 逐字节副本，仅 `host` 改为容器 hostname `e4c241758812`），与 `generate.py` 共用同一把锁；
  **≥20 GB 空闲检查仍然生效**（`minimum_free_gpu_mb=20000`），没有绕过任何安全约束。评分路径本身完全未改。
- **BindCraft2 的显存门槛很硬**：`generate.py` 给 bindcraft2 传 `minimum_free_mb = 24000`，
  即需要一张**几乎全空**的卡（24564 MiB 总量）。本容器同时有 `altgen-hnmt` worker 和宿主其它租户，
  多数时间没有卡满足 24000；这是本批吞吐的主要瓶颈。
- **`run-shard202`（forced_targeting）被取消**：`step.json` → `status=cancelled`，
  `error="RuntimeError: GPU wait cancelled"`，起 19:26:06、止 19:41:07，**从未租到 GPU**，无任何产物。
- **`run-shard000` 崩溃**：20:20:07 租到 GPU 6，21:09:11 以 returncode 1 失败，报
  `jax.errors.JaxRuntimeError: INTERNAL: CUDA error: Failed to launch CUDA graph: CUDA_ERROR_UNKNOWN`
  （`jit_predict_complex_arrays`；bindcraft 侧在 MPNN/几何阶段触发）。原始栈见 `run-shard000/logs/stderr.log`。
  崩溃前已产出 `campaign-02` 的 `l127`/`l129` 共 12 个 refold。
- **`run-shard101` 为主动 SIGTERM 收尾**：`step.json` → `status=cancelled`、`returncode=-15`、`elapsed 5729 s`，
  在 harvest 完 `campaign-00` 后于 21:01:33 终止以让出 GPU 7。产物完整。
- **GPU 租约等待时长**：`run-shard101` 19:26:04 即时租到（GPU 7）；`run-shard000` 等约 **39 min**
  （19:41:10 起 → 20:20:07 租到 GPU 6）；`run-shard202` 等待 15 min 后取消。
- **SIGTERM 续跑机制**：reward 流曾被系统 SIGTERM 打断（`attempt-01` → `attempt-02`），
  `reward_driver.py` 用**同一 `--output`** 续跑成功，已算过的不重算；`reward/*/attempt-NN/` 保留每轮原始输出。
- reward 吞吐实测约 **10–14 min/候选/流**（4 CPU 被多流 + altgen 共享；AF3 只占 1–2 min，PyRosetta/ipSAE 是瓶颈）。
  全程保持 **≤3 条 reward 流**，从未把同一批拆到多个 `--output`。
- **21:55Z 停新提交，22:00Z 全部 reward 流自然跑完**（`new-05a-01`、`new-05b-01` pending=0）；`monitor.sh`/`harvest_loop.sh` 已停。

---

## 5. 最终计数（n/15 分子分母写清）

**分母 = 本 run 送评并拿到 reward 结果的候选数 = 33**（`scores.tsv` 行数）。
其中 **27 条 `new (this run)`**、**6 条 `reused: <run>/<path>`**（`reward/backlog-{a,b,c}-01`；
逐条见 `candidate-ledger.tsv` 第 2 列 `evidence` 与第 4 列 `source`）。

| n/15 | 条数 | 备注 |
|---|---|---|
| **15** | **2** | `l125_1b2bacb25df1873c_candidate9`、`l129_959e8594f77a11af_candidate5` |
| **14** | **8** | 7×l125 + 1×l135（未过项见 §0） |
| **13** | **4** | 2×l125 + 1×l135 + 1×l129 |
| 12 | 1 | |
| 9 | 2 | |
| 8 | 6 | |
| 7 | 3 | |
| 6 | 2 | |
| 5 | 1 | |
| 4 | 2 | |
| 3 | 2 | |

**近通过（≥13/15）合计 = 14 条**，全部来自新 campaign 的 `2_Refolded/Complexes`；
**满分（15/15）= 2 条**。历史 backlog 复用条目的最高分仅 8/15。

> 注：主会话 21:44Z 的只读统计为 1×15/15 / 8×14/15 / 3×13/15；本表多出的 1×15/15 与 1×13/15
> 来自 `campaign-02` 的 `l129_959e8594f77a11af` refold 批次——它们在 21:55–22:00Z 才跑完（`reward/new-05a-01`、`new-05b-01`）。

### `generated, not evaluated`（已 harvest / 已排队，但未跑完；≠ failed ≠ passed）

21:55Z 停新提交时，以下结构尚未得到 reward 结果（多为低优先的 trajectory/seq0 或历史 backlog）：

- **已排队未跑完（`pending_candidates` 非空）**：
  - `backlog-a-01` 3 条：`l125_3bf5d96be8a93e05_candidate1/2`、`l129_c9a4a7882d40349e_trajectory`
  - `backlog-b-01` 7 条：`l125_3bf5d96be8a93e05_candidate3/4/5/7/9/10`、`l129_02d0a367fbc6c576_candidate2`
  - `backlog-c-01` 10 条：`l114_26d2ebbd68c21176_candidate1..6` + trajectory、`l127_adc6da5ffb4e5cc6_trajectory`、
    `l114_5d6e2bfc4237be67_trajectory`、`l119_65133cf535990a5b_trajectory`
  - `new-03-01` / `new-03b-01` 共 3 条：`l133_d9ea69ead731399d_trajectory`、`l118_f1543ce13cf09aa0_trajectory`、
    `l127_614e26ebd0b4f37a_trajectory`
- **已 harvest、从未送评（结构路径见 `provenance-bc2.json` / `designs/bc2/`）**：
  - 3 个 `3_Ranked` accepted design（`*_seq0`）：`l125_1b2bacb25df1873c_seq0`、`l135_78833add2d73fc98_seq0`、
    `l127_614e26ebd0b4f37a_seq0`（仅缺 reward）
  - 1 个 trajectory：`l129_959e8594f77a11af_trajectory`（仅缺 reward）

> 这些结构均可在下一批直接用 `--output` 续跑/复用，无需重新生成；它们**既不算通过也不算失败**。

### 新候选 vs 历史复用

- **新候选（`new (this run)`，27 条）**：来自 `campaign-00`（seed 101，run-shard101）与 `campaign-02`（seed 0，run-shard000）
  的 `2_Refolded/Complexes`、`1_Trajectories`、`3_Ranked`，与 `provenance-bc2.json` 一一对应。
- **历史复用（`reused`，6 条）**：`designs/reuse/` 中从 run 001 / run 002 复制（未改坐标）的
  `l129_02d0a367fbc6c576_candidate3/4/6/8`、`l114_26d2ebbd68c21176_candidate7`、`l125_3bf5d96be8a93e05_candidate8`；
  逐条 `source` 见 `candidate-ledger.tsv`。

---

## 6. 下一步建议

1. **优先续跑 §5 的两条最有价值线索**：`campaign-02` 的 l129 refold 已出 1 条 15/15 + 1 条 13/15（8 个 refold 只跑完 8 个），
   而 l125 家族 10/10 ≥13/15 已经收尽。建议**换新的 `campaign_seed`（非 0/101）再跑 3–5 个 campaign**，
   每个 harvest 后只评前 2–3 个 refold 判断轨迹优劣（<13/15 即弃），复制本批的高产模式。
2. **卡资源是主要瓶颈**：`minimum_free_mb=24000` 使多数时间无卡可用。建议在调度层为 bindcraft2 预约一张专用卡，
   或在 `altgen-hnmt` 空闲窗口集中起 campaign。
3. **不要重跑"堆疏水救 iHyd"路线**：本批判定 iHyd 与姿态置信共存于自然分布中（多条 iHyd≥45 且 14–15/15），
   定向改序列只会打崩 ipTM/ipSAE。
4. **注意口径分歧**：8/14 条近通过被 BindCraft2 自有过滤器判 `rejected`（off-paratope）。若下游更信 BindCraft2 内部过滤，
   应复核这 8 条；若以本 run 冻结的 15 项为准，则按本报告计数。
5. 2 条 15/15 只做了结构筛选；**若要谈结合力，须独立的实验/正交证据**，结构分数不能替代。

---

## 7. 产出文件索引

- `scores.tsv`（本 run 33 行）、`scores-history.tsv`（历史对照，只读）、`candidate-ledger.tsv`（含 sha256）
- `candidates/`（各批候选 JSON + `backlog-selected.json`）、`provenance-bc2.json`、`candidates-bc2.json`
- `designs/bc2/`（本 run harvest）、`designs/reuse/`（历史结构副本，未改坐标）
- `reward/`（12 个输出目录，含 `metrics.json` / `reward-report.json` / `attempt-NN/`）
- `logs/`（`shard101.log`、`shard000.log`、`shard202.log`、`reward-*.log`、`harvest.log`、`monitor.log`）
- `settings/`（`settings-seed101.json`、`settings-seed000.json`、`settings-seed202-forced.json`）
- `run-shard101/`、`run-shard000/`、`run-shard202/`（BindCraft2 运行目录与 `step.json`）
- `scripts/`（`reward_driver.py`、`scoreboard.py`、`make_ledger.py`、`queue_new.py`、`harvest_bc2.py`、
  `cif_no_occupancy_to_pdb.py`、`status.py`、`monitor.sh`、`harvest_loop.sh`、`validate.py`、`killmatch.py`）
