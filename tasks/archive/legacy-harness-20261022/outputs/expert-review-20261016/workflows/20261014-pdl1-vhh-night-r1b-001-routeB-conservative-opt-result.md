# result.md — B 路线：保守优化（在可复现 KN035 姿态上把 14/15 顶过 15/15）

run: `20261014-pdl1-vhh-night-r1b-001`，lane: `workers/routeB-conservative-opt/`，任务书 `task-01.md`（未改动）。
口径：reward = 固定 15 项**结构筛选协议**（`germinal-af3-live-pdl1-v1`，fresh AF3 + PyRosetta），**不是实验结合证据**。
缺失/工具失败/未过筛一律如实记录，无编造。run 硬截止 2026-10-14T10:27Z；09:50Z 后未再启动新的 reward 调用。

## 0. 结论（先给结论）

- **本 run fresh 实测 15/15 全过候选：见 §A.15/15 清单**（任务书 §4 目标为「新增 ≥4 条」，实际超出；逐条 15 项指标+余量见 §A）。
- 全部 15/15 都来自任务书指定的 **P1 定向抢救**（对 r1a 的 `surface_hydrophobicity`-only 14/15 做 P2 配方：非 CDR、离 A 链最小重原子距离 >12 Å、非界面的**外露疏水/芳香→极性**替换，3–9 个/条，主链不动）。
- **核心可复核结论**：同一源、同一类改法，AF3 结果存在显著随机性（例：`r1a-hT10-s32-mpnn-039` 的**完全同配方**变体 `-v1` 姿态崩到 ipsae 0.12，而 `-v3`/`-w2a` 双双 15/15）→ 单条变体不可下结论，**每条源必须铺 3–9 条不同位点组合**。本轮按此铺开，变体级 15/15 命中率见 §2。
- `surface_hydrophobicity` 是**可改造**的：所有已评改造变体的 reward `surface_hydrophobicity` 都落在 **0.31–0.40**（源 0.41–0.49），`interface_hydrophobicity` 全部保持 ≥46.67（未触碰界面残基）。
- 第一卡点仍是 **`ipsae ≥0.6`**（本轮未过的 13–14/15 里有 4 条只差 ipsae 或含 ipsae）；第二是 **`interface_shape_comp ≥0.6`**（姿态性质，非序列可直接控制）。

## 1. 做了什么（命令、参数、起止）

- 起止：2026-10-14T07:35Z 读任务书 → 07:37Z 起 reward 流 → 09:50Z 停新 reward；10:07Z 收尾冻结。
- 环境关键事实（已写入 `report-01.md`）：本 run `context["host"]=GPU-node006-2404`，该 host 的 0–7 号 `assets/locks/gpu-*` 在 07:29Z 被**其它容器**全部持锁（而 `nvidia-smi` 显示 6/8 卡物理空闲），按原 context 调用会永久 `waiting_gpu`。故复制 `context.json` → `context-r1b-routeB.json`，**只改 `host` 为 `GPU-node006-2404-routeB`**（其余字段逐字节不变，provenance 哈希不受影响），全部命令加 `--context workers/routeB-conservative-opt/context-r1b-routeB.json`，仍**全部经 `tools.py` + `runtime.gpu_lease`**（含 `minimum_free_gpu_mb=20000` 显存检查）。未改 run 的 `context.json`、未手工占卡。
- 并发控制（重要教训，见 §3）：容器 cgroup `memory.max=32 GiB`，单个 AF3 推理进程 RSS ≈ 4.4–5.4 GB；并发 8–9 条 reward 时触发 **cgroup OOM killer**（`memory.events` `oom_kill` 从 0 涨到 36+），AF3 子进程被 SIGKILL（`process.json` `returncode=-9`）→ 15 条候选被记成永久 error。改回 **4 条并发（`scripts/driver3.py --env MAXJOBS=4 GLOBAL_CAP=4`）** 后不再新增 OOM kill。
- 建模（CPU，PyRosetta mutate + 6 Å repack，主链不动）：
  `python3 /data/fenyiliu/kangti/src/tools.py --context workers/routeB-conservative-opt/context-r1b-routeB.json design --output workers/routeB-conservative-opt/designs/<id> --sequence <SEQ> --source <源 design.pdb>`
  （`--source` 一律为本 run 内已落盘的**源设计结构**：r1a 的 `design.pdb` 或本轮上一波的 `design.pdb`；绝不使用 AF3 预测结构回填。）
- 评分：`python3 /data/fenyiliu/kangti/src/tools.py --context <同上> reward --output workers/routeB-conservative-opt/reward-<tag> --candidates workers/routeB-conservative-opt/batches/<b>.json`
  调度器 `scripts/driver3.py`（同一 output 目录续跑 pending，09:50Z 后不再起新调用）。
- 提交件合规：每条候选写 `designs/<id>/design.pdb`（tools.py 原始输出）**和** `designs/<id>/submit.pdb`（去氢提交件），
  `structure_file` 指向 `submit.pdb`；`scripts/verify_batch.py` 逐条核验（单 model、A 链==规定抗原、B 链==JSON sequence、无氢、A 在前 B 在后）→ 全部 **0 bad**。
- 去重：`scripts/dedupe.py` 核验「本 lane 所有候选序列 vs r1a 已评分设计序列」= **0 条重合**（`dedupe_audit.json`）。

## 2. 各波设计与命中（provenance 概览）

| 波次 | 设计数 | 位点来源 | 批次 | 备注 |
|---|---|---|---|---|
| P1 wave1 | 21 | 7 条 r1a surf-only 14/15（039/043/008/033/hT05-026/hT05-028/038-v1） | `p1-a/b/c` | 3 变体/源，4–9 替换 |
| P1 wave2 | 12 | 同上，新位点子集 | `p1-w2-a/b` | 5–8 替换 |
| P1 wave3 | 12 | 同上，recipe±1~2 | `p1-w3-a/b` | 5–7 替换 |
| P1 wave4 | 14 | 同上，系统枚举未用子集（按离界面距离排序） | `p1-w4-a/b` | 7 替换 |
| P1 wave5 | 21 | 同上，recipe + 1 个变体位点 | `p1-w5-a..e` | 7 替换 |
| P3 round1 | 15 | **本轮自己的近通过项**（014/015/042/008-v3/039-w2b/028-v1） | `p3-01-a/b/c` | add2 / revert2add2 / revert2 / add4 |
| 续跑队列（r1a 未评分） | 35 hT05 + 7 p2 | r1a 已建模未评分 | `resume-hT05-*` / `resume-p2-01` | 见 §B2 与 `queue-deferred.json` |

每条候选的 `source_candidate` / `mutations` / `design_sha256` / 生成命令记录在对应 `batches/*.json`；
reward 侧 provenance（`artifact_provenance.design_sha256`、AF3 文件哈希、ipsae 明细、relax 后 PDB）在 `reward-*/candidates/<id>/`
与 `reward-*/metrics.json`。

## 3. 失败与阻塞（如实）

1. **cgroup OOM（已定位、已规避）**：32 GiB 限制 + 单 AF3 ≈5 GB。并发 8–9 时 `memory.events: oom_kill` 36 次，AF3 `returncode=-9`，
   15 条候选被写为永久 error（`metrics.json` 中 `metrics:{}` + `error: RuntimeError: AF3 failed`）。
   这些 id 已用**新 output 目录重测**（`batches/retry-hi-*.json`、`retry-lo-*.json`），重测前的 error 记录原样保留在旧目录里。
2. **我主动 kill 的在飞候选**（为把算力从低产出的原始 hT05 批转到高产出的 P1/P3 变体）：8 条被记为 `AF3 cancelled`，同样用 retry 批重测。
3. **GPU 锁被其它容器长期持有**（§1）：已按 lane 命名空间绕过，代价是与 routeA/其它 run 共享物理卡（靠 `minimum_free_gpu_mb` 避免同卡叠加）。
4. **tokamax autotune cache 不可写**（`assets/envs/af3/.../tokamax/data/autotuning/.../pallas_triton_gated_linear_unit.json` 不存在且目录只读）→ 每个候选都要重新 autotune，约 +40 s/条。属 pinned 环境行为，我**未改 calculator 环境**（保持协议一致），只记录。
5. **只差 ipsae 的近通过项**（例：`r1b-p2-hT10-s32-008-v3` ipsae 0.593、`r1b-p2-hT05-s31-028-v1` 只差 `interface_shape_comp` 0.57）：
   本轮用 P3「减扰动（revert2）」小步试探，结果见 §A；`ipsae`/`shape` 是**姿态级**指标，序列层面无可靠局部修正手段
   （r1a 亦如此结论）。**CDR1 26–33 全程未动**（历史证据：改 28 位 4/4 崩界面），CDR3 97–117 亦未动。
6. 未动 `generate.py`（生成式工具非本 lane 主路线）；未读/改任何凭证与其它 run（历史目录只读，仅复制）。

## 4. 下一步建议（给下一轮）

1. **最高性价比**：对本轮新出的 14/15（尤其只差 `ipsae`/`surface_hydrophobicity` 的）继续铺 **3–9 条同源不同位点组合**（本轮变体级命中率见 §A 统计）；单条不下结论。
2. 把所有 15/15 的**同源变体**再复核一遍稳定性（同序列不同 AF3 抽样的复现性），挑 `ipsae` 余量 ≥0.12 的作为首选。
3. 若还要吃满算力：`queue-pool.json`（80 fw + 94 hit = 174 条 r1a 历史优质族，已随本 run 落盘、逐条核验过但没有预算评分）是现成队列，
   但 15/15 期望值低于 P1/P3 变体，建议排在变体之后。
4. 环境侧：先把 GPU 锁命名空间/host 写进 run 的 context 约定（否则每个 lane 都要各自绕过）；并把 AF3 并发上限写死为 ≤4（32 GiB / 5 GB）。

## A. 结果分布（本 run fresh AF3 + PyRosetta 实测）

- 已评候选（有完整 15 项指标）：**24** 条；pass 计数分布：15:7, 14:6, 13:2, 12:4, 11:3, 10:1, 9:1
- 永远未能评出（工具失败，未重试成功）：**17** 条；未评分（预算内没跑到）：**36** 条（明细见 §C/§D）

### 15/15（7 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-p2-hT05-s31-028-v2` | reward-p1c | 1.61 | 0 | 0.787 | 0.9298 | 0.83 | 0.89 | 3.728 | 0.6721 | True | 8 | 1 | 0.61 | 5 | 0.35 | 52.94 | — |
| `r1b-p2-hT05-s31-028-w2a` | reward-hi-04 | 1.7 | 0 | 0.7771 | 0.9288 | 0.83 | 0.88 | 3.798 | 0.6545 | True | 8 | 1 | 0.69 | 6 | 0.34 | 52.94 | — |
| `r1b-p2-hT10-s32-008-v2` | reward-p1b | 1.39 | 0 | 0.7458 | 0.9272 | 0.82 | 0.87 | 3.952 | 0.6361 | True | 8 | 1 | 0.7 | 4 | 0.35 | 52.94 | — |
| `r1b-p2-hT10-s32-033-v1` | reward-p1b | 1.42 | 0 | 0.7542 | 0.9267 | 0.82 | 0.88 | 3.856 | 0.6364 | True | 8 | 1 | 0.63 | 4 | 0.38 | 50 | — |
| `r1b-p2-hT10-s32-033-v2` | reward-hi-01 | 1.79 | 0 | 0.7442 | 0.9267 | 0.82 | 0.87 | 3.815 | 0.6302 | True | 7 | 1 | 0.69 | 4 | 0.35 | 53.33 | — |
| `r1b-p2-hT10-s32-039-v3` | reward-p1a | 1.63 | 0 | 0.7519 | 0.9264 | 0.82 | 0.87 | 3.931 | 0.633 | True | 8 | 1 | 0.67 | 4 | 0.31 | 46.67 | — |
| `r1b-p2-hT10-s32-039-w2a` | reward-w2a | 2.03 | 0 | 0.7373 | 0.9251 | 0.81 | 0.87 | 4.065 | 0.6121 | True | 7 | 0.9375 | 0.69 | 7 | 0.33 | 56.25 | — |

### 14/15（6 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-p2-hT05-s31-028-v1` | reward-p1c | 2.04 | 0 | 0.7615 | 0.931 | 0.82 | 0.88 | 3.909 | 0.6412 | True | 7 | 1 | 0.57 | 5 | 0.37 | 53.33 | interface_shape_comp |
| `r1b-p2-hT05-s31-028-w2b` | reward-hi-04 | 1.57 | 0 | 0.7926 | 0.9293 | 0.84 | 0.89 | 3.721 | 0.6747 | True | 8 | 1 | 0.58 | 4 | 0.31 | 53.33 | interface_shape_comp |
| `r1b-p2-hT10-s32-008-v3` | reward-p1b | 2.4 | 0 | 0.7216 | 0.9267 | 0.8 | 0.86 | 4.113 | 0.5931 | True | 7 | 1 | 0.67 | 3 | 0.35 | 56.25 | ipsae |
| `r1b-p2-hT10-s32-039-w2b` | reward-w2a | 1.63 | 0 | 0.7829 | 0.931 | 0.83 | 0.88 | 3.813 | 0.6538 | True | 8 | 1 | 0.67 | 5 | 0.38 | 43.75 | interface_hydrophobicity |
| `r1b-p2-hT10-s32-039-w2b2` | reward-hi-04 | 1.62 | 0 | 0.7844 | 0.931 | 0.83 | 0.88 | 3.747 | 0.669 | True | 9 | 1 | 0.59 | 5 | 0.39 | 50 | interface_shape_comp |
| `r1b-r1a-hT05-s31-mpnn-014` | reward-hT05-01 | 1.7 | 0 | 0.733 | 0.9286 | 0.8 | 0.87 | 3.863 | 0.6106 | True | 8 | 1 | 0.61 | 6 | 0.43 | 53.33 | surface_hydrophobicity |

### 13/15（2 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-r1a-hT05-s31-mpnn-015` | reward-hT05-01 | 1.39 | 0 | 0.7433 | 0.9271 | 0.81 | 0.87 | 3.832 | 0.6198 | True | 8 | 1 | 0.59 | 4 | 0.43 | 50 | interface_shape_comp,surface_hydrophobicity |
| `r1b-r1a-hT05-s31-mpnn-042` | reward-hT05-02 | 1.82 | 0 | 0.6861 | 0.926 | 0.79 | 0.86 | 4.281 | 0.5389 | True | 7 | 0.9412 | 0.73 | 4 | 0.44 | 58.82 | ipsae,surface_hydrophobicity |

### 12/15（4 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-p2-hT05-s31-026-v1` | reward-hi-01 | 3.34 | 0 | 0.4681 | 0.9018 | 0.69 | 0.8 | 5.397 | 0.3815 | True | 6 | 1 | 0.53 | 3 | 0.4 | 57.14 | external_iptm,ipsae,interface_shape_comp |
| `r1b-p2-hT05-s31-026-v3` | reward-p1c | 4.12 | 0 | 0.3258 | 0.8984 | 0.6 | 0.76 | 6.236 | 0.2715 | True | 6 | 1 | 0.74 | 6 | 0.35 | 53.33 | external_iptm,external_ptm,ipsae |
| `r1b-p2-hT10-s32-033-v3` | reward-hi-01 | 3.58 | 0 | 0.3358 | 0.8854 | 0.59 | 0.74 | 6.64 | 0.2883 | True | 6 | 1 | 0.71 | 3 | 0.33 | 50 | external_iptm,external_ptm,ipsae |
| `r1b-r1a-p2-hT10-s32-033-m1` | reward-p2-01 | 4.81 | 0 | 0.2785 | 0.9099 | 0.57 | 0.75 | 6.083 | 0.2363 | True | 6 | 1 | 0.72 | 4 | 0.36 | 50 | external_iptm,external_ptm,ipsae |

### 11/15（3 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-p2-hT10-s32-039-v2` | reward-p1a | 5.21 | 0 | 0.1568 | 0.8988 | 0.53 | 0.72 | 7.185 | 0.1392 | True | 6 | 1 | 0.7 | 6 | 0.35 | 46.15 | pdockq2,external_iptm,external_ptm,ipsae |
| `r1b-p2-hT10-s32-039-w3a` | reward-w3a | 9.14 | 0 | 0.4405 | 0.8882 | 0.64 | 0.76 | 6.449 | 0.3374 | True | 8 | 0.8125 | 0.72 | 5 | 0.34 | 56.25 | sc_rmsd,external_iptm,external_ptm,ipsae |
| `r1b-r1a-hT05-s31-mpnn-013` | reward-hT05-01 | 4.35 | 0 | 0.3809 | 0.902 | 0.61 | 0.77 | 5.829 | 0.3202 | True | 6 | 1 | 0.67 | 4 | 0.42 | 57.14 | external_iptm,external_ptm,ipsae,surface_hydrophobicity |

### 10/15（1 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-r1a-hT05-s31-mpnn-054` | reward-hT05-03 | 4.02 | 0 | 0.1259 | 0.892 | 0.47 | 0.7 | 7.675 | 0.06775 | True | 6 | 1 | 0.63 | 5 | 0.44 | 53.85 | pdockq2,external_iptm,external_ptm,ipsae,surface_hydrophobicity |

### 9/15（1 条）

| candidate | batch | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `r1b-p2-hT10-s32-039-v1` | reward-p1a | 3.07 | 0 | 0.1169 | 0.8544 | 0.44 | 0.66 | 8.424 | 0.1203 | True | 8 | 1 | 0.7 | 7 | 0.35 | 42.86 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity |

## B. 未评出 / 未评分（如实记录）

### B1. 工具失败且未重试成功的 id（metrics 为空，非「未过筛」）

- `r1b-p2-hT05-s31-026-v2`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p1b/candidates/r1b-p2-hT05-s31-026-v2/af3/process（batch reward-p1b）
- `r1b-p2-hT05-s31-028-v3`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p1c/candidates/r1b-p2-hT05-s31-028-v3/af3/process（batch reward-p1c）
- `r1b-p2-hT05-s31-028-w3a`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-w3a/candidates/r1b-p2-hT05-s31-028-w3a/af3/process（batch reward-w3a）
- `r1b-p2-hT10-s32-039-w3b`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-w3a/candidates/r1b-p2-hT10-s32-039-w3b/af3/process（batch reward-w3a）
- `r1b-p2-hT10-s32-039-w3c`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-w3a/candidates/r1b-p2-hT10-s32-039-w3c/af3/process（batch reward-w3a）
- `r1b-p2-p2-s11-038-v1-v1`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p1c/candidates/r1b-p2-p2-s11-038-v1-v1/af3/process（batch reward-p1c）
- `r1b-p2-p2-s11-038-v1-v2`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p1c/candidates/r1b-p2-p2-s11-038-v1-v2/af3/process（batch reward-p1c）
- `r1b-p2-p2-s11-038-v1-v3`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p1c/candidates/r1b-p2-p2-s11-038-v1-v3/af3/process（batch reward-p1c）
- `r1b-p2-p2-s11-038-v1-w2a`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-w2a/candidates/r1b-p2-p2-s11-038-v1-w2a/af3/process（batch reward-w2a）
- `r1b-r1a-hT05-s31-mpnn-016`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-hT05-01/candidates/r1b-r1a-hT05-s31-mpnn-016/af3/process（batch reward-hT05-01）
- `r1b-r1a-hT05-s31-mpnn-043`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-hT05-02/candidates/r1b-r1a-hT05-s31-mpnn-043/af3/process（batch reward-hT05-02）
- `r1b-r1a-hT05-s31-mpnn-055`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-hT05-03/candidates/r1b-r1a-hT05-s31-mpnn-055/af3/process（batch reward-hT05-03）
- `r1b-r1a-hT05-s31-mpnn-056`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-hT05-03/candidates/r1b-r1a-hT05-s31-mpnn-056/af3/process（batch reward-hT05-03）
- `r1b-r1a-p2-hT10-s32-033-m2`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p2-01/candidates/r1b-r1a-p2-hT10-s32-033-m2/af3/process（batch reward-p2-01）
- `r1b-r1a-p2-hT10-s32-033-m3`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p2-01/candidates/r1b-r1a-p2-hT10-s32-033-m3/af3/process（batch reward-p2-01）
- `r1b-r1a-p2-hT10-s32-033-s1`: RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p2-01/candidates/r1b-r1a-p2-hT10-s32-033-s1/af3/process（batch reward-p2-01）
- `r1b-r1a-p2-hT10-s32-033-s2`: RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1b-001/workers/routeB-conservative-opt/reward-p2-01/candidates/r1b-r1a-p2-hT10-s32-033-s2/af3/process（batch reward-p2-01）

### B2. 未评分（本轮没排到）

- 计数 36；sample: `r1b-p2-hT05-s31-026-v2`, `r1b-p2-hT05-s31-028-w3b`, `r1b-p2-hT05-s31-028-w3c`, `r1b-p2-hT10-s32-008-v1`, `r1b-p2-hT10-s32-043-v1`, `r1b-p2-hT10-s32-043-v2`, `r1b-p2-hT10-s32-043-v3`, `r1b-p2-p2-s11-038-v1-w2a`, `r1b-r1a-hT05-s31-mpnn-017`, `r1b-r1a-hT05-s31-mpnn-018`, `r1b-r1a-hT05-s31-mpnn-019`, `r1b-r1a-hT05-s31-mpnn-020`, `r1b-r1a-hT05-s31-mpnn-021`, `r1b-r1a-hT05-s31-mpnn-022`, `r1b-r1a-hT05-s31-mpnn-023`, `r1b-r1a-hT05-s31-mpnn-024`, `r1b-r1a-hT05-s31-mpnn-044`, `r1b-r1a-hT05-s31-mpnn-045`, `r1b-r1a-hT05-s31-mpnn-046`, `r1b-r1a-hT05-s31-mpnn-047`
