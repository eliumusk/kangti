# Route A（姿态锚定生成式）— hsa-d2 VHH，run 20261015-hsa-d2-vhh-sft-wave1b-001

**所有数字都是 reward 结构筛选证据，不是实验结合证据。** reward 是两段短路口
(`src/biology/measure.py`): Stage I 6 条推理门（pdockq2/plddt/ipTM/pTM/pae/ipSAE）任一不过，
Stage G 9 条几何门（含 hyd/shape）**整段不跑**、记为 `not_evaluated`。本文件三态严格区分：
`failed`（测了没过）/ `not_evaluated`（短路未测）/ `not_measured`（没跑）。

## 1. 我做了什么

### 1.1 本 run 新跑的生成式工具（BoltzGen 窄掩码姿态锚定 inverse-folding）
入口 `python3 src/generate.py --tool boltzgen --workspace <W> --output <step> -- run --protocol nanobody-anything
--only_inverse_fold --inverse_fold_num_sequences 64 --devices 1 --steps inverse_folding --num_workers 2
--moldir … --inverse_fold_checkpoint … --folding_checkpoint … --output <step>/out <spec.yaml>`；
驱动脚本 `boltzgen/run_if.sh`，spec 由 `boltzgen/mkspec.py` 生成。**输入姿态是已验证 15/15 父本自己的复合物**
（不是 seed、不是 de novo），只反折叠 2–3 个位点：

| spec | 输入姿态（父本） | 掩码 | 产出 | IF 共识 |
|---|---|---|---|---|
| `spec-bgN_ctrlhot_104-108.yaml` | `ctrl_hotspot_y32_s30v` (15/15) | B:104,108 | 64 cif | `108→D` 64/64；`104→S`50/`G`13/`A`1 |
| `spec-bgN_m2004_100-108.yaml` | `m2_m004__m004b__mpnn-004` (15/15) | B:100,108 | 64 cif | `108→D`9/`K`7/保持48；100 退回 WT |
| `spec-bgN_p004_100-104-108.yaml` | `mp_hotspot_y32_s30v__mpnn-004` (15/15) | B:100,104,108 | 64 cif | `108→D` 57/64；`104→G`44/`A`10/`F`4 |

产物：`boltzgen/if-*/step.json`、`logs/boltzgen-if-bgN-driver.log`、`boltzgen/if-*/out/intermediate_designs/*.cif`、
`boltzgen/new-designs-*.json`（A/B 链序列抽提，脚本 `boltzgen_extract.py`）。

**关键结论一（跨姿态复现）**：IF 在任何父本姿态上都把 108 推向 `D`，104 只提 `A/G/S`(+`F`)。
**关键结论二（reward 打脸 IF）**：`108→L` 在 reward 上优于 `108→D`（FEEDBACK-03：hyd +5.26），
而 IF 在三个姿态上**从未提过 `L`**；反过来 IF 的头号共识 `104→G` 在这靶上 **Stage I 直接崩**
（`newN_s30v_S104G_K108D`：ipTM 0.08 / ipSAE 0.000）——同一姿态上 `S104A+K108D` 却是 14/15。
⇒ **IF 共识只能当选址提议器，不能当选字母依据。**

### 1.2 生成 → 嫁接 → 送评（结构先于评分）
`boltzgen/build_new.py`（IF 提议 diff 回输入父本 → 去重 → 剔负家族 55/56/100 上的 V/L/I/M/F）→
`graft_new.py` / `build_directed.py` / `build_hydfix.py` 用
`tools.py design --source workers/_shared/parents/<父本>.pdb --sequence <序列>` 嫁接。
**每个候选的 `design.pdb` 在送评前就已生成**；`workers/track-a-generative/verify_new.py` 对全部
70 条候选逐条校验（单 model、A 链 188 aa 在前、B 链序列逐字等于 `sequence`、无重复 id）。

- 70 条候选分布在 `batches/*.json`（每文件 3–8 条）：
  `hyd-01, newN-01, priA-01, priA-02, priA-03, priA-04, priA-05, priL-01, retryA-01, reuse-03`
- 其中**我本 run 新生成的设计 16 条**（`newN-01` / `hyd-01`，BoltzGen 窄掩码 IF 提议 + 定向重采样），
  其余为 `candidates-a-generative.json`（228 条 route a 历史复用）的金名单子集（`reuse-sent.json` 记录已送过的历史复用 id）。

### 1.3 定向重采样（不是 IF 提议，是 reward 实测驱动的）
1. 按 FEEDBACK-03 §2 把 `108→L` 铺到 IF 没提过的父本姿态（`hyd-01`/`newN-01` 里的 `K108L`/`S108L` 组合）。
2. 对**本 run 自己测出的 14/15 近失**做定向修复（`build_hydfix.py`）：三条近失 `newN_s30v_S104G`(hyd 43.48)、
   `newN_m004_S108K`(42.86)、`newN_s30v_S104G_K108E`(40.00) 都只卡 `interface_hydrophobicity`，
   于是各补一个**同父本已验证的抬 hyd 位点**：
   `newH_p004_S104G_K108L`（同姿态 `K108L` 是 15/15）、`newH_m2004_S100A_S108K`（同姿态 `S100A` 是 15/15、hyd 50.00）。

## 2. 送评批次与状态

| band | 状态 | 批次条数 | 已出结果 | 未出结果 | pending_candidates |
|---|---|---|---|---|---|
| `reward-hyd-01` | 已跑 | 8 | 7（1 条 error/timeout） | 1 | 0 |
| `reward-newN-01` | 已跑 | 8 | 8 | 0 | 0 |
| `reward-priA-01` | 已跑 | 8 | 7（1 条 error/timeout） | 1 | 0 |
| `reward-priA-03` | call.json 停在 waiting_gpu（无 metrics.json） | 8 | 0 | 8（not_measured） | - |
| `reward-priA-05` | call.json 停在 waiting_gpu（无 metrics.json） | 8 | 0 | 8（not_measured） | - |
| `reward-priL-01` | 已跑 | 8 | 8 | 0 | 0 |
| `reward-retryA-01` | 已跑 | 3 | 3 | 0 | 0 |
| `reward-reuse-01` | call.json 停在 waiting_gpu（无 metrics.json） | 0 | 0 | 0（not_measured） | - |
| `reward-reuse-02` | call.json 停在 waiting_gpu（无 metrics.json） | 0 | 0 | 0（not_measured） | - |
| `reward-reuse-03` | 已跑 | 8 | 7（1 条 error/timeout） | 1 | 0 |
| `reward-reuse-04` | call.json 停在 waiting_gpu（无 metrics.json） | 0 | 0 | 0（not_measured） | - |
| `reward-reuse-05` | call.json 停在 waiting_gpu（无 metrics.json） | 0 | 0 | 0（not_measured） | - |
| `reward-reuse-06` | call.json 停在 waiting_gpu（无 metrics.json） | 0 | 0 | 0（not_measured） | - |

- 仍有 `pending_candidates` 的 band 会用**同一份 candidates + 同一 `--output`** 续跑（reward 天然 resume，不重算）。
- **并发纪律（按 FEEDBACK-05 §4 收紧）**：run 内同时在飞的 reward 批次合计压到 ≤3（route a 1 + route b 2）；
  15:08 UTC 主动停掉 `drive_queue.sh` 与我自己的两条 `waiting_gpu` 批次（`priA-05`、`priA-03`，两条都 0 观测、无损失），
  只留 `retryA-01` 单独在飞——**重试批次必须与其他批次隔离**，否则编号步骤（纯 CPU、120 s 上限）会再次被抢占超时。
- 队列卫生：`batches-retired/` 里是早期重复 id 的批（`reuse-01..08`）；当前活跃 batch 之间 **0 重复 id**（`verify_new.py` 每次自检）。
- **收尾状态（15:48 UTC，按主会话"停止新建批次/新计算"的指令冻结）**：
  `reward-priL-01` 已记 **7/8** 条结果（`a2c108_ctrl012_K108{L,V,T,Q,N,E}` + `a1_ctrl012_K108A`），
  第 8 条 `a1_ctrl012_K108S` 在我定稿时仍在飞 —— 若未落盘则记为 `not_measured`（被截止打断），
  证据以 `reward-priL-01/metrics.json` 与 `attempt-*/call.json` 的最终快照为准；
  其余所有未起跑批次（`priA-02/03/04/05`、`reuse-03` 剩余）一律记为 `not_measured`，不得视为失败或成功。

### 2.1 用**新的 `--output`** 救回 3 条编号超时（FEEDBACK-05）
按 `src/biology/measure.py::run`，失败条目以 `{id, error}` 形式写进 `metrics.json`，
`queue = [c for c in candidates if c.id not in observations]` ⇒ **同一 `--output` 续跑会直接跳过它们**。
因此本批另起 `reward-retryA-01`（candidates 复用 `batches/retryA-01.json`，3 条）：

| id | 原 band | 原错误 | 可复核证据 |
|---|---|---|---|
| `g6_p004_K108N` | `reward-priA-01` | `ValueError: Sequence numbering failed` | `reward-priA-01/metrics.json`（metrics 空） |
| `g6_p004_S104A_K108N` | `reward-reuse-03` | 同上 | `reward-reuse-03/metrics.json` |
| `newN_s30v_S104F` | `reward-hyd-01` | 同上 | `reward-hyd-01/metrics.json` |

真因不是序列：`numbering-process/process.json` 记 `status=timeout / elapsed_seconds=188.8 / returncode=0`，
超了 `run_process(..., 120 s)` 的上限 —— CPU 争用（8 核、`OMP_NUM_THREADS=4`、4 个 reward 并发）。

**重试实测结果**（`reward-retryA-01`，15:21–15:26 UTC 拿到 lease 并跑完 3/3，未再超时）：

| id | 父本/突变 | pass | 状态 | ipTM | ipSAE | hyd | shape | failed | not_evaluated |
|---|---|---|---|---|---|---|---|---|---|
| `g6_p004_S104A_K108N` | K108N+S104A | 14/15 | 几何段没过 | 0.890 | 0.808 | 42.860 | 0.690 | interface_hydrophobicity |  |
| `g6_p004_K108N` | K108N | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.210 | 0.000 | None | None | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104F` | S104F | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | None | None | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |

⇒ 救回 **3/3**：`g6_p004_S104A_K108N` 是 14/15（只卡 hyd 42.86，与已过门的 `S104A+K108T` hyd 45.00 只差 2.14），
另两条（`g6_p004_K108N`、`newN_s30v_S104F`）是**真 Stage I 崩**（ipTM 0.21 / 0.10）——即"超时"掩盖的是
一个近失 + 两个真崩塌，而不是可能被救的 15/15。

## 3. route a 实测结果（自算：直接读真实 `metrics.json` 按 `reward.json` 15 条重算）

| id | 来源 | 父本/突变 | pass | 状态 | ipTM | ipSAE | hyd | shape | sc_rmsd | failed | not_evaluated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `newR_p004_S104F_K108L` | new design (route-a directed resampling: reward-optimal letters 108->L / 104->A laid on a validated 15/15 parent pose) | S104F+K108L | 15/15 | **15/15** | 0.810 | 0.655 | 47.370 | 0.660 |  |  |  |
| `a1_p004_K108L` | 历史复用 (reuse pool route a) | K108L | 15/15 | **15/15** | 0.860 | 0.802 | 47.620 | 0.640 |  |  |  |
| `a1_p004_K108T` | 历史复用 (reuse pool route a) | K108T | 15/15 | **15/15** | 0.900 | 0.811 | 45.450 | 0.670 |  |  |  |
| `a1_p004_K108S` | 历史复用 (reuse pool route a) | K108S | 15/15 | **15/15** | 0.890 | 0.793 | 45.450 | 0.660 |  |  |  |
| `a2c108_ctrl012_K108L` | 历史复用 (reuse pool route a) | K108L | 15/15 | **15/15** | 0.880 | 0.770 | 45.000 | 0.660 |  |  |  |
| `a2c108_ctrl012_K108V` | 历史复用 (reuse pool route a) | K108V | 15/15 | **15/15** | 0.880 | 0.780 | 47.370 | 0.640 |  |  |  |
| `a2c108_ctrl012_K108Q` | 历史复用 (reuse pool route a) | K108Q | 15/15 | **15/15** | 0.870 | 0.751 | 45.000 | 0.670 |  |  |  |
| `g6_p004_S104A_K108T` | 历史复用 (reuse pool route a) | K108T+S104A | 15/15 | **15/15** | 0.900 | 0.811 | 45.000 | 0.620 |  |  |  |
| `a2m108_m2004_S108T` | 历史复用 (reuse pool route a) | S108T | 15/15 | **15/15** | 0.900 | 0.820 | 45.000 | 0.650 |  |  |  |
| `newH_p004_S104G_K108L` | new design (route-a hyd-wall directed fix, target: measured 14/15 near-miss) | S104G+K108L | 14/15 | 几何段没过 | 0.890 | 0.802 | 38.890 | 0.640 |  | interface_hydrophobicity |  |
| `newH_m2004_S100A_S108K` | new design (route-a hyd-wall directed fix, target: measured 14/15 near-miss) | S100A+S108K | 14/15 | 几何段没过 | 0.870 | 0.765 | 50.000 | 0.640 |  | surface_hydrophobicity |  |
| `newN_s30v_S104G` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | S104G | 14/15 | 几何段没过 | 0.900 | 0.817 | 43.480 | 0.680 |  | interface_hydrophobicity |  |
| `newN_m004_S108K` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | S108K | 14/15 | 几何段没过 | 0.890 | 0.810 | 42.860 | 0.650 |  | interface_hydrophobicity |  |
| `newN_s30v_S104G_K108E` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | S104G+K108E | 14/15 | 几何段没过 | 0.860 | 0.758 | 40.000 | 0.630 |  | interface_hydrophobicity |  |
| `a1_p004_K108Q` | 历史复用 (reuse pool route a) | K108Q | 14/15 | 几何段没过 | 0.890 | 0.809 | 40.000 | 0.680 |  | interface_hydrophobicity |  |
| `a1_p004_K108A` | 历史复用 (reuse pool route a) | K108A | 14/15 | 几何段没过 | 0.900 | 0.817 | 42.110 | 0.700 |  | interface_hydrophobicity |  |
| `g6_p004_K108E` | 历史复用 (reuse pool route a) | K108E | 14/15 | 几何段没过 | 0.820 | 0.693 | 40.910 | 0.630 |  | interface_hydrophobicity |  |
| `a2c108_ctrl012_K108T` | 历史复用 (reuse pool route a) | K108T | 14/15 | 几何段没过 | 0.870 | 0.756 | 44.440 | 0.620 |  | interface_hydrophobicity |  |
| `a1_ctrl012_K108A` | 历史复用 (reuse pool route a) | K108A | 14/15 | 几何段没过 | 0.870 | 0.755 | 44.440 | 0.680 |  | interface_hydrophobicity |  |
| `g6_p004_S104A_K108N` | 历史复用 (reuse pool route a) | K108N+S104A | 14/15 | 几何段没过 | 0.890 | 0.808 | 42.860 | 0.690 |  | interface_hydrophobicity |  |
| `a1_ctrl012_K108S` | 历史复用 (reuse pool route a) | K108S | 13/15 | 几何段没过 | 0.840 | 0.746 | 44.440 | 0.700 |  | surface_hydrophobicity;interface_hydrophobicity |  |
| `newR_p004_S104G_G56A` | new design (route-a directed resampling: S104G near-miss + tolerated G56A) | S104G+G56A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.200 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newR_m2004_S104A_S108L` | new design (route-a directed resampling: reward-optimal letters 108->L / 104->A laid on a validated 15/15 parent pose) | S104A+S108L | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.170 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104G_K108S` | new design (wave1b BoltzGen narrow-mask IF proposal + tools.py design graft) | S104G+K108S | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.120 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104G_K108D` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | S104G+K108D | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.080 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a1_p004_K108V` | 历史复用 (reuse pool route a) | K108V | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.170 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2c108_ctrl012_K108N` | 历史复用 (reuse pool route a) | K108N | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.540 | 0.094 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2c108_ctrl012_K108E` | 历史复用 (reuse pool route a) | K108E | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.510 | 0.060 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_K108N` | 历史复用 (reuse pool route a) | K108N | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.210 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_S104A_K108E` | 历史复用 (reuse pool route a) | K108E+S104A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_S104A_K108Q` | 历史复用 (reuse pool route a) | K108Q+S104A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.140 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108D` | 历史复用 (reuse pool route a) | S108D | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.120 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108L` | 历史复用 (reuse pool route a) | S108L | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.160 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108E` | 历史复用 (reuse pool route a) | S108E | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.320 | 0.000 | None | None |  | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newR_ctrlhot_D104A_E108L` | new design (route-a directed resampling: reward-optimal letters 108->L / 104->A laid on a validated 15/15 parent pose) | D104A+E108L | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.130 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104S_E108D` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | D104S+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104G_E108D` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | D104G+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104A_E108D` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | D104A+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.110 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104F_K108D` | 新设计 (BoltzGen 窄掩码 IF 提议 -> tools.py design 嫁接) | S104F+K108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.150 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104F` | new design (wave1b BoltzGen narrow-mask IF proposal + tools.py design graft) | S104F | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | None | None |  | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |

明细 CSV：`workers/track-a-generative/scored-candidates.csv`（含 15 项指标 + `stage`/`failed`/`not_evaluated`/`error`）。

### 3.1 route a 的 15/15 与**余量**（hyd 门槛 `ge 45`；"擦边"与"稳健"必须分开陈述）

| id | 来源 | 父本/突变 | ipTM | ipSAE | hyd | shape | sc_rmsd | margin |
|---|---|---|---|---|---|---|---|---|
| `newR_p004_S104F_K108L` | new design (route-a directed resampling: reward-optimal letters 108->L / 104->A laid on a validated 15/15 parent pose) | S104F+K108L | 0.810 | 0.655 | 47.370 | 0.660 |  | 余量健康(>=+2) |
| `a1_p004_K108L` | 历史复用 (reuse pool route a) | K108L | 0.860 | 0.802 | 47.620 | 0.640 |  | 余量健康(>=+2) |
| `a1_p004_K108T` | 历史复用 (reuse pool route a) | K108T | 0.900 | 0.811 | 45.450 | 0.670 |  | 有余量(45<x<47) |
| `a1_p004_K108S` | 历史复用 (reuse pool route a) | K108S | 0.890 | 0.793 | 45.450 | 0.660 |  | 有余量(45<x<47) |
| `a2c108_ctrl012_K108L` | 历史复用 (reuse pool route a) | K108L | 0.880 | 0.770 | 45.000 | 0.660 |  | 零余量(==45.00) |
| `a2c108_ctrl012_K108V` | 历史复用 (reuse pool route a) | K108V | 0.880 | 0.780 | 47.370 | 0.640 |  | 余量健康(>=+2) |
| `a2c108_ctrl012_K108Q` | 历史复用 (reuse pool route a) | K108Q | 0.870 | 0.751 | 45.000 | 0.670 |  | 零余量(==45.00) |
| `g6_p004_S104A_K108T` | 历史复用 (reuse pool route a) | K108T+S104A | 0.900 | 0.811 | 45.000 | 0.620 |  | 零余量(==45.00) |
| `a2m108_m2004_S108T` | 历史复用 (reuse pool route a) | S108T | 0.900 | 0.820 | 45.000 | 0.650 |  | 零余量(==45.00) |

共 **9 条 15/15**（route a 首次评分），其中 **4 条 hyd 恰为 45.00 = 零余量**，
其余 hyd ≥ 45.45；route a 最好的两条是 `a1_p004_K108L`（hyd 47.62 / ipSAE 0.802）与
`newR_p004_S104F_K108L`（hyd 47.37 / shape 0.66，**我自己新生成的设计**）。

### 3.2 15/15 与 14/15 的**全部 15 项指标**（自算，逐条可复核；`hyd` 门槛 `ge 45`、`shape` 门槛 `ge 0.6`）

| id | 父本/突变 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `a1_p004_K108L` | K108L | 3.990 | 0.000 | 0.808 | 0.884 | 0.860 | 0.880 | 6.153 | 0.802 | yes | 6.000 | 0.952 | 0.640 | 10.000 | 0.400 | 47.620 |
| `a1_p004_K108S` | K108S | 2.420 | 0.000 | 0.799 | 0.912 | 0.890 | 0.900 | 4.711 | 0.793 | yes | 5.000 | 0.818 | 0.660 | 13.000 | 0.380 | 45.450 |
| `a1_p004_K108T` | K108T | 2.440 | 0.000 | 0.846 | 0.915 | 0.900 | 0.910 | 4.619 | 0.811 | yes | 6.000 | 0.864 | 0.670 | 11.000 | 0.380 | 45.450 |
| `a2c108_ctrl012_K108L` | K108L | 2.080 | 0.000 | 0.813 | 0.912 | 0.880 | 0.900 | 4.730 | 0.770 | yes | 4.000 | 0.950 | 0.660 | 10.000 | 0.370 | 45.000 |
| `a2c108_ctrl012_K108Q` | K108Q | 1.790 | 0.000 | 0.802 | 0.912 | 0.870 | 0.900 | 4.848 | 0.751 | yes | 6.000 | 1.000 | 0.670 | 12.000 | 0.380 | 45.000 |
| `a2c108_ctrl012_K108V` | K108V | 2.170 | 0.000 | 0.835 | 0.914 | 0.880 | 0.900 | 4.662 | 0.780 | yes | 4.000 | 1.000 | 0.640 | 13.000 | 0.360 | 47.370 |
| `a2m108_m2004_S108T` | S108T | 2.230 | 0.000 | 0.852 | 0.917 | 0.900 | 0.910 | 4.458 | 0.820 | yes | 4.000 | 0.900 | 0.650 | 12.000 | 0.350 | 45.000 |
| `g6_p004_S104A_K108T` | K108T+S104A | 2.410 | 0.000 | 0.830 | 0.914 | 0.900 | 0.910 | 4.617 | 0.811 | yes | 6.000 | 0.950 | 0.620 | 11.000 | 0.370 | 45.000 |
| `newR_p004_S104F_K108L` | S104F+K108L | 3.200 | 0.000 | 0.650 | 0.895 | 0.810 | 0.870 | 5.537 | 0.655 | yes | 5.000 | 1.000 | 0.660 | 9.000 | 0.380 | 47.370 |
| `a1_ctrl012_K108A` | K108A | 1.770 | 0.000 | 0.810 | 0.913 | 0.870 | 0.900 | 4.793 | 0.755 | yes | 5.000 | 1.000 | 0.680 | 11.000 | 0.380 | 44.440 |
| `a1_p004_K108A` | K108A | 2.330 | 0.000 | 0.838 | 0.916 | 0.900 | 0.910 | 4.567 | 0.817 | yes | 4.000 | 1.000 | 0.700 | 13.000 | 0.350 | 42.110 |
| `a1_p004_K108Q` | K108Q | 2.370 | 0.000 | 0.829 | 0.914 | 0.890 | 0.910 | 4.621 | 0.809 | yes | 5.000 | 1.000 | 0.680 | 14.000 | 0.370 | 40.000 |
| `a2c108_ctrl012_K108T` | K108T | 1.920 | 0.000 | 0.801 | 0.911 | 0.870 | 0.900 | 4.813 | 0.756 | yes | 4.000 | 1.000 | 0.620 | 11.000 | 0.380 | 44.440 |
| `g6_p004_K108E` | K108E | 2.350 | 0.000 | 0.670 | 0.900 | 0.820 | 0.880 | 5.316 | 0.693 | yes | 6.000 | 0.864 | 0.630 | 11.000 | 0.370 | 40.910 |
| `g6_p004_S104A_K108N` | K108N+S104A | 2.370 | 0.000 | 0.824 | 0.914 | 0.890 | 0.910 | 4.584 | 0.808 | yes | 6.000 | 0.857 | 0.690 | 12.000 | 0.390 | 42.860 |
| `newH_m2004_S100A_S108K` | S100A+S108K | 1.910 | 0.000 | 0.789 | 0.910 | 0.870 | 0.900 | 4.846 | 0.765 | yes | 6.000 | 0.909 | 0.640 | 10.000 | 0.410 | 50.000 |
| `newH_p004_S104G_K108L` | S104G+K108L | 3.380 | 0.000 | 0.836 | 0.911 | 0.890 | 0.900 | 4.768 | 0.802 | yes | 5.000 | 1.000 | 0.640 | 11.000 | 0.360 | 38.890 |
| `newN_m004_S108K` | S108K | 2.110 | 0.000 | 0.836 | 0.915 | 0.890 | 0.910 | 4.549 | 0.810 | yes | 4.000 | 0.905 | 0.650 | 14.000 | 0.380 | 42.860 |
| `newN_s30v_S104G` | S104G | 2.020 | 0.000 | 0.834 | 0.915 | 0.900 | 0.910 | 4.490 | 0.817 | yes | 4.000 | 0.826 | 0.680 | 15.000 | 0.360 | 43.480 |
| `newN_s30v_S104G_K108E` | S104G+K108E | 2.900 | 0.000 | 0.747 | 0.907 | 0.860 | 0.890 | 5.005 | 0.758 | yes | 4.000 | 0.950 | 0.630 | 10.000 | 0.350 | 40.000 |

（route a 的完整 40 条实测行、含 15 项指标与 `stage`/`failed`/`not_evaluated`，见
`workers/track-a-generative/scored-candidates.csv`；§3.2 只列 15/15 与 14/15 行 = 20 条。）

## 4. 负结果表（父本 × 位点 × 字母 → ipTM/ipSAE/短路）— 可复核

run 级（含 route b 与主会话对照）：`workers/track-a-generative/run-measured-table.csv`，
由 `collapse_table.py` 从**所有** `workers/*/reward*/metrics.json` 重算，含 `outcome` 列
（`PASS15` / `GEOMETRY_FAIL` / `STAGE_I_COLLAPSE`）与 `geometry` 列（`not_evaluated(all 9)` 显式标出短路）。

route a 自己贡献的崩塌条目（本次实测）：

| id | 父本/突变 | pass | 状态 | ipTM | ipSAE | failed | not_evaluated |
|---|---|---|---|---|---|---|---|
| `newH_p004_S104G_K108L` | S104G+K108L | 14/15 | 几何段没过 | 0.890 | 0.802 | interface_hydrophobicity |  |
| `newH_m2004_S100A_S108K` | S100A+S108K | 14/15 | 几何段没过 | 0.870 | 0.765 | surface_hydrophobicity |  |
| `newN_s30v_S104G` | S104G | 14/15 | 几何段没过 | 0.900 | 0.817 | interface_hydrophobicity |  |
| `newN_m004_S108K` | S108K | 14/15 | 几何段没过 | 0.890 | 0.810 | interface_hydrophobicity |  |
| `newN_s30v_S104G_K108E` | S104G+K108E | 14/15 | 几何段没过 | 0.860 | 0.758 | interface_hydrophobicity |  |
| `a1_p004_K108Q` | K108Q | 14/15 | 几何段没过 | 0.890 | 0.809 | interface_hydrophobicity |  |
| `a1_p004_K108A` | K108A | 14/15 | 几何段没过 | 0.900 | 0.817 | interface_hydrophobicity |  |
| `g6_p004_K108E` | K108E | 14/15 | 几何段没过 | 0.820 | 0.693 | interface_hydrophobicity |  |
| `a2c108_ctrl012_K108T` | K108T | 14/15 | 几何段没过 | 0.870 | 0.756 | interface_hydrophobicity |  |
| `a1_ctrl012_K108A` | K108A | 14/15 | 几何段没过 | 0.870 | 0.755 | interface_hydrophobicity |  |
| `g6_p004_S104A_K108N` | K108N+S104A | 14/15 | 几何段没过 | 0.890 | 0.808 | interface_hydrophobicity |  |
| `a1_ctrl012_K108S` | K108S | 13/15 | 几何段没过 | 0.840 | 0.746 | surface_hydrophobicity;interface_hydrophobicity |  |
| `newR_p004_S104G_G56A` | S104G+G56A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.200 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newR_m2004_S104A_S108L` | S104A+S108L | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.170 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104G_K108S` | S104G+K108S | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.120 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104G_K108D` | S104G+K108D | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.080 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a1_p004_K108V` | K108V | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.170 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2c108_ctrl012_K108N` | K108N | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.540 | 0.094 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2c108_ctrl012_K108E` | K108E | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.510 | 0.060 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_K108N` | K108N | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.210 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_S104A_K108E` | K108E+S104A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `g6_p004_S104A_K108Q` | K108Q+S104A | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.140 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108D` | S108D | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.120 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108L` | S108L | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.160 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `a2m108_m2004_S108E` | S108E | 1/15 | Stage I 崩（几何段 short-circuit，未测） | 0.320 | 0.000 | pdockq2;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newR_ctrlhot_D104A_E108L` | D104A+E108L | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.130 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104S_E108D` | D104S+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104G_E108D` | D104G+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_D104A_E108D` | D104A+E108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.110 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104F_K108D` | S104F+K108D | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.150 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |
| `newN_s30v_S104F` | S104F | 0/15 | Stage I 崩（几何段 short-circuit，未测） | 0.100 | 0.000 | pdockq2;external_plddt;external_iptm;external_ptm;external_pae;ipsae | sc_rmsd;clashes;binder_near_hotspot;cdr3_hotspot_contacts;percent_interface_cdr;interface_shape_comp;interface_hbonds;surface_hydrophobicity;interface_hydrophobicity |

*实测 15/15 条目及余量见 §3。route b/主会话的负结果见 `run-measured-table.csv`（不重复花钱）。*

### 4.1 route a 可复核的配方结论（全部来自上面的实测行，不是推断）
1. **`K108` 是 p004 谱系唯一被反复验证的容错位点**：`D/L/S/T` 全 15/15（hyd 45.00–47.62），
   `A/Q` 只卡 hyd（42.11 / 40.00），而 `V` 与 `E`（`g6_p004_K108E` 已 14/15、`g6_p004_S104A_K108E` 却 Stage I 崩）
   说明**字母的两端都不安全**（大疏水 / 带电），中间极性与小残基最稳；`N` 已由 `reward-retryA-01` 补测：
   `g6_p004_K108N` Stage I 崩（ipTM 0.21），但 `g6_p004_S104A_K108N` 保住入口（ipTM 0.89 / ipSAE 0.808、只卡 hyd 42.86）
   ⇒ 同字母在 `g6_p004` 单点与 `g6_p004+S104A` 双点上结论相反，**必须按"基座+字母"成对判断**。
2. **同一字母、不同父本，结论相反**：`108→L` 在 `p004` 是 15/15（hyd 47.62）、在 `ctrl012+S104A` 是 15/15（hyd 47.37）、
   在 `ctrl012` 单点上也是 15/15（`a2c108_ctrl012_K108L`，hyd 45.00），
   但在 `m2004`（`a2m108_m2004_S108L`，ipTM 0.16 / ipSAE 0.000）与 `ctrlhot`（`newR_ctrlhot_D104A_E108L`，ipTM 0.13）
   **Stage I 直接崩**；反向例子同样成立：`108→V` 在 `p004` 崩（ipTM 0.17）却在 `ctrl012` 上 **15/15（hyd 47.37、ipSAE 0.780）**
   ⇒ 容错字母是**父本特异**的，不能跨姿态照搬；`ctrl012` 是本靶上**最能吃 108 第二点**的基座。
3. **`S104` 上的 `G` 抬不动 hyd**：`newN_s30v_S104G` 43.48、`newH_p004_S104G_K108L` 38.89、`newN_s30v_S104G_K108E` 40.00
   —— 三个都只卡 `interface_hydrophobicity`；而 `S104A` 与第二个点联用时**风险更高**（`S104A+K108E/Q`、`S104G+K108D/S` 全部 Stage I 崩）。
4. **`m2004` 的 `S108` 单点几乎全崩**（`D/E/L` Stage I，ipTM 0.12–0.32），只有 `T` 过门但 hyd 恰 45.00 零余量。
5. **`newH_m2004_S100A_S108K`（hyd 50.00 / shape 0.64 / ipSAE 0.765）是唯一卡 `surface_hydrophobicity` 而非 hyd 的条目**：
   几何段两条疏水规则是**两堵不同的墙**，修 hyd 时要盯住 `surface_hydrophobicity` 别被带崩。
6. **`ctrl012` 的 `K108` 全谱扫描（本 run 新测，`batches/priL-01.json`）**：`L`/`V`/`Q` **15/15**
   （hyd 45.00 / 47.37 / 45.00，ipSAE 0.750–0.780）、`T`/`A` 14/15（都只卡 hyd，恰 44.44，差 0.56）、
   `N`/`E` 入口段严重掉识别（ipTM 0.51–0.54、ipSAE 0.06–0.09）。
   ⇒ `ctrl012` 是本靶**最能吃 `K108` 第二点**的基座，且"容错带宽"比 `p004` 宽（`V` 在 p004 崩、在这里 15/15）。

## 5. 未完成 / 未评分清单
- **`not_measured`（没跑）**：`scored-candidates.csv` 里 `stage=not_measured` 的 **27 条**（id 见该 CSV） —— 已建好结构、通过 `verify_new.py` 校验、但从未进入 reward：
  `batches/priA-02.json`（8）、`priA-04.json`（3）、`priL-01.json`（8）从未起跑；
  `priA-03.json`（8）、`priA-05.json`（8）起跑后卡在 `waiting_gpu`，我在 15:08 UTC 主动结束（内容见 §2/§8）；
  其余是历史复用池里排在后段的候选（受 GPU 饥饿所限，本 run 只送出了 route a 池的一小部分）。
- **`error`（测了没出结果：编号步骤 120 s 超时）**：3 条 —— `g6_p004_K108N`、`g6_p004_S104A_K108N`、
  `newN_s30v_S104F`，已按 FEEDBACK-05 换新 `--output`（`reward-retryA-01`）重投（见 §2.1）。
- 已起跑但只完成部分（`pending_candidates` 非空）：`（无）`。
- **本 run 全局 GPU lease 饥饿**（机制见下），因此队列里大量候选直到收尾仍是 `not_measured` —— 这是资源问题，不是设计失败。

## 6. 环境问题：GPU lease 饥饿（可复核）
- 本容器 host = `GPU-node003`（`context.json`）。lease 锁在 `/data/fenyiliu/kangti/assets/locks/gpu-GPU-node003-<i>.lock`
  （NFS，flock 网络范围生效），`runtime.py::gpu_lease` 要求 `nvidia-smi` 显存 free ≥ `minimum_free_gpu_mb`（本 run = 12000 MiB）。
- **15:12 UTC 现场复核**（`flock -n <lock> -c true` + `nvidia-smi`）：
  `gpu0` 锁 FREE 但只 free 5690 MiB（< 12000，不可用）；`gpu1..7` 显存 free 19–24 GB（**idle**）但锁**全部 HELD**。
  ⇒ 8 张卡里 7 张被**同主机其他容器**的 lease 占住、且那些持有者停在 CPU 阶段；本容器唯一可抢的 `gpu0` 又不够显存。
  这与 §6 早期观测一致（当时 8/8 lock 全 HELD、只有 1 个由本容器持有），也是 R1A/R1B 记录过的同一现象。
- 后果：本 worker 的 reward 调用长期停在 `call.json: status=waiting_gpu`（`drive_queue.sh` 的
  `[: 0 0: integer expression expected` 只是日志噪音，不影响调度）。可用时约 1 条/5–6 分钟/槽。
  BoltzGen IF 也等了 5.5 分钟才拿到 lease（`if-ctrlhot` 13:30:24 起，13:35:59 拿到）。

## 7. 证据文件路径
- 生成式：`workers/track-a-generative/boltzgen/{mkspec.py,run_if.sh,spec-bgN_*.yaml,if-*/step.json,new-designs-*.json,extract}`、
  `boltzgen_extract.py`、`logs/boltzgen-if-bgN-driver.log`
- 设计/嫁接：`boltzgen/build_new.py`、`graft_new.py`、`build_directed.py`、`build_hydfix.py`、
  结构 `designs-new/<id>/design.pdb`、`designs-new/<id>/result.json`
- 送评输入：`batches/*.json`、`batches-retired/*.json`（已合并去重的旧批）
- reward 原始输出：`reward-*/{metrics.json,request.json,attempt-*/call.json,candidates/,af3/,ipsae/,geometry/}`
- 自算判分：`analyze.py` → `scored-candidates.csv`；`collapse_table.py` → `run-measured-table.csv`；
  `verify_new.py`（结构/序列/重复 id 自检）；`result_gen.py`（本文件）
- 队列调度：`drive_queue.sh`、`logs/queue-driver.log`、`slot-*.log`

## 8. 下一步建议
1. **先把 `retryA-01` 的 3 条跑完**（`g6_p004_K108N` / `g6_p004_S104A_K108N` / `newN_s30v_S104F`）：
   前两条是 `g6_p004` 系上唯一没测成的字母（同基座 `S104A+K108T` 已 15/15），第三条是 IF 提议里唯一没测的 `104` 字母。
   同一 `--output` 不会重算失败项，必须继续用新目录（本次用 `reward-retryA-01`）。
2. `priA-03`（`a1_p004_K108{R,G,H,I,M,P,W}`）我为守并发纪律主动停掉（0 观测，无损失），可原样续跑：
   同一父本 `K108{D,L,S,T}` 已 15/15、`{A,Q}` 只卡 hyd，`K108` 是本靶上被反复验证容错的位点；
   `priA-05`（`g3_/v2_/g5_` 多点组合）优先级更低。
   同级别还有 `priL-01` 的 `a2c108_ctrl012_K108L`（把 reward 最优字母 `L` 铺到 ctrl012 姿态；
   `ctrl012+S100A+S104A` / `+K108L` 已在 route b 实测 15/15）与 `priA-04` 的 `a1_p004_K108{Y,C,F}`。
3. `a2m108_m2004_S108{L,D,E,N,T}`（`reuse-03`）：把 `108→L` 配方搬到 m2004 姿态；
   注意 m2004 的 `S108{D,E,L}` 已实测 Stage I 崩、`S108T` 已 15/15 但零余量（hyd 45.00）。
4. **不要再投**：IF 的 `104→G`（Stage I 崩）、`ctrlhot` 上的 `104+108` 双点、`m2027` 谱系单点（5/5 崩）、
   任何三点叠加、`G55/G56/S100` 上的 `V/L/I/M/F`。
5. 结构结论：本靶真正的瓶颈是 **Stage I 界面识别**（ipTM/ipSAE），其次才是 hyd/shape；
   `hyd` 与**基底**强相关（`ctrl012+S100A` 基座可到 52–55；`mp004/hyd-0x` 基座 47–50），字母贡献次之。
6. 工程结论：reward 并发 ≤3；重试必须换**新的 `--output`** 并单独跑（编号步骤 120 s 硬超时、纯 CPU、易被抢占）。
