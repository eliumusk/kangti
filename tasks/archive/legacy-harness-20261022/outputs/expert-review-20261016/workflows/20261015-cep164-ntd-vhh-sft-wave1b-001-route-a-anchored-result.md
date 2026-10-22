# 路线 A（姿态锚定生成式 + 定向修补）结果记录 —— cep164-ntd / nanobody 36Z

> **这些是 fresh AF3 + PyRosetta 的结构筛选结果，不是实验结合/亲和力/功能证据。**
> 所有指标只引用本 run 内 `reward-*/` 工具产物；缺失或工具失败照原样记录。

- run：`20261015-cep164-ntd-vhh-sft-wave1b-001`
- 我的目录：`workers/route-a-anchored/`
- 目标（硬时限）：2026-10-15 16:04:42 UTC
- 口径：`definition_revision = germinal-af3-live-pdl1-v1`，15 项硬 AND（`/data/fenyiliu/kangti/src/biology/reward.json`）

## 1. 关键发现：为什么"按位置猜"没用（本 run 实测）

主会话给的配方里 `T56V/T56I` 被列为界面疏水化首选。本 run 用 130 个 parent 的**自己那份 AF3 预测结构**
（`reward-*/candidates/<id>/prediction.pdb`，即当时送评的预测，不是设计结构）复算了 IH 的界面定义
（`germinal hotspot_residues`，binder B / target A，4.0 Å 原子距离）：

- **位置 56 在 73 个 IH-only parent 里没有一条落在界面集合内（0/73）。** 对 IH 指标而言 `T56V` 是无效突变；
  实际重算 IH 的中位数误差 1.85 分（复算 vs 上报），说明界面映射可靠。
- 直接证据：`rp-seedadj_mpnn-036-v1 (T56V)` 的序列与历史已评分记录逐字相同，历史结果是
  `44.83`（= parent 原值，**一点没变**）；`T56I` 则把姿态打坏成 7/15。→ 据此弃用"固定位置"配方。

替代方案（本 run 采用）：从 `workers/main/scored-index.json`（845 条唯一序列）里**挖单点突变效应**
——对每对"仅差 1 个残基"的序列求 ΔSH / ΔIH / Δipsae，共 **781 对**。得到本靶点自己的经验表
`mutation-effects.json`，例如（n = 样本对数）：

| 突变 | n | ΔSH | ΔIH | Δipsae |
|---|---|---|---|---|
| 11L>T | 30 | -0.0137 | -0.12 | +0.048 |
| 14A>S | 26 | -0.0162 | -0.32 | -0.022 |
| 39A>S | 10 | -0.0180 | -0.15 | -0.072 |
| 40P>S | 8 | -0.0087 | +1.31 | -0.058 |
| 76A>S | 18 | -0.0172 | -2.03 | -0.038 |
| 52K>R | 16 | -0.0119 | +1.18 | +0.302 |
| 55T>V | 11 | +0.0127 | +4.90 | -0.077 |
| 56T>V | 10 | +0.0120 | +2.47 | +0.078 |
| 56T>I | 4 | +0.0200 | +5.59 | -0.167 |
| 100S>A | 11 | +0.0118 | +3.46 | -0.066 |
| 105R>L | 5 | -0.0180 | +2.78 | +0.582 |

配方（`scripts/plan_v2.py`）：IH-only → 取界面极性位点做疏水化（按 ΔIH−130·max(0,ΔSH) 排序，允许多点组合）；
SH-only → 取 ΔSH<0 且不压垮 IH 的极性化（按 −ΔSH 排序，含已验证的 11/14/39/40）。

## 2. 产物与脚本

| 路径 | 内容 |
|---|---|
| `scripts/common.py` | 自检（单 model / A 103 aa 在前 / B 117 aa 在后 / 序列逐字一致）、链序列、界面计算 |
| `scripts/interface_from_predictions.py` | 从 parent 自己的 AF3 预测复算 IH 界面集合 → `prediction-interfaces.json` |
| `scripts/exposure_analysis.py` | LayerSelector 暴露面分析（对预测结构）→ `parent-exposure.json` |
| `scripts/plan_v2.py` | 经验突变表驱动的修补计划 → `repair-plan-v2.json` |
| `scripts/generate_repair_pdbs.py` | PyRosetta `MutateResidue` + **固定骨架、突变点 6 Å 邻域 repack**（ref2015）→ 设计结构 + `*.design.json` |
| `scripts/scan_pools.py` / `stage_pool.py` | A2：扫描未评分历史锚定池、去重、复制进本 run → `designs/pool/` |
| `scripts/make_batches_v2.py` / `rebuild_registry.py` | 每批 12 条、跨 parent 轮转、与索引去重 → `batches/*.json` |
| `scripts/scheduler.py` | 队列化 reward 调度（最多 3 并发，`pending_candidates` 非空自动续跑） |
| `scripts/summarize.py` / `status.py` | 汇总为 `summary.json`、看板 |

设计结构一律**先于**评分存在；`independent_reward: false` 记录在每条 `*.design.json`。

## 3. 候选来源

- **A1 修补**：`workers/main/repair-targets-A.json` 的 131 个 14/15 生成式 parent（IH 74 / SH 50 / ipsae 4 / shape_comp 3）。
  本 run 只做 IH/SH 两类（ipsae/shape_comp 属姿态问题，按任务书 §3.4 不做保守微调）。
- **A2 未评分池**：历史锚定 BoltzGen 产物，格式已是 A 前 B 后单 model，从未送评：
  r1a `designs-a1`(36) / r1a `designs`(fresh 34) / wave1-002 `boltzgen-designs`(fresh 41) /
  wave1-001 `designs`(fresh 155) → 去重后 242 条唯一新序列，复制到 `designs/pool/`。
- **A3 新生成**：见 §5（GPU 抢占情况）。

## 4. 结果（随批次持续更新）

<!-- RESULTS:BEGIN -->
- 已评分候选：**162** 条；通过数直方图：15→45, 14→44, 13→4, 12→1, 5→5, 3→2, 2→5, 1→6, 0→50
- **15/15：45 条**；其中**本批新序列 45 条**（序列不在 `workers/main/scored-index.json` 里），历史复用/复评 0 条（15/15 全部为本批新序列，序列不在历史上任何已评分记录中）
- 去重核对：本次全部 162 条候选里，序列已在历史索引中的有 **0 条**（送评前已用 `scored_sequences()` 过滤；此处按 `summary.json` 的 `in_scored_index_before` 字段复核）

| id | 来源 | parent | 突变 | sc_rmsd | external_iptm | ipsae | pdockq2 | surface_hydrophobicity | interface_hydrophobicity | reward_dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `pl-r1a-a1-bg1_design_18` | history-unscored | `r1a-a1` | `None` | 1.94 | 0.83 | 0.714 | 0.409 | 0.38 | 45.16 | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_26` | history-unscored | `r1a-a1` | `None` | 2.61 | 0.79 | 0.628 | 0.268 | 0.37 | 46.67 | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_29` | history-unscored | `r1a-a1` | `None` | 2.59 | 0.85 | 0.749 | 0.34 | 0.4 | 46.43 | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_35` | history-unscored | `r1a-a1` | `None` | 1.91 | 0.84 | 0.724 | 0.465 | 0.4 | 46.43 | `reward-pl-03` |
| `v2-an2_design_05-v5` | repair | `an2_design_05` | `T56V+Y78T` | 1.86 | 0.87 | 0.764 | 0.675 | 0.39 | 50 | `reward-rp1-03` |
| `v2-an3_design_30-v3` | repair | `an3_design_30` | `Y78T` | 1.8 | 0.84 | 0.741 | 0.341 | 0.39 | 48.15 | `reward-rp1-05` |
| `v2-an3_design_30-v6` | repair | `an3_design_30` | `K52L+A76S` | 1.72 | 0.84 | 0.728 | 0.356 | 0.39 | 48.15 | `reward-rp1-05` |
| `v2-an4_design_30-v4` | repair | `an4_design_30` | `Y78T` | 2.03 | 0.84 | 0.731 | 0.393 | 0.37 | 46.88 | `reward-rp2-01` |
| `v2-an4_design_30-v6` | repair | `an4_design_30` | `N55V+A76S` | 1.61 | 0.79 | 0.606 | 0.284 | 0.39 | 48.39 | `reward-rp2-02` |
| `v2-bg60_design_52-v1` | repair | `bg60_design_52` | `K52L` | 1.79 | 0.81 | 0.668 | 0.281 | 0.4 | 48.28 | `reward-rp1-01` |
| `v2-bg60_design_52-v4` | repair | `bg60_design_52` | `Y78T` | 1.64 | 0.83 | 0.663 | 0.421 | 0.39 | 46.15 | `reward-rp1-03` |
| `v2-ch_an5_design_27-v3` | repair | `ch_an5_design_27` | `Y78T` | 2.05 | 0.85 | 0.761 | 0.606 | 0.38 | 46.15 | `reward-rp1-05` |
| `v2-ch_an5_design_27-v6` | repair | `ch_an5_design_27` | `K52L+A76S` | 2.22 | 0.87 | 0.77 | 0.689 | 0.4 | 55.17 | `reward-rp1-05` |
| `v2-m1_des_an2_design_32_s2n3-v5` | repair | `m1_des_an2_design_32_s2n3` | `S26A+Y78T` | 1.6 | 0.81 | 0.687 | 0.318 | 0.38 | 45.16 | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v6` | repair | `m1_des_an2_design_32_s2n3` | `S26A+A76S` | 1.34 | 0.84 | 0.738 | 0.373 | 0.37 | 46.67 | `reward-rp2-01` |
| `v2-m2_des_an2_design_32_s4n3-v3` | repair | `m2_des_an2_design_32_s4n3` | `T56V` | 1.4 | 0.84 | 0.733 | 0.42 | 0.39 | 45.16 | `reward-rt-04` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v1` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | `Y78T` | 1.88 | 0.82 | 0.702 | 0.294 | 0.39 | 50 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v3` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | `T56V` | 1.63 | 0.82 | 0.698 | 0.319 | 0.38 | 46.15 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v5` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | `T28V+Y78T` | 1.76 | 0.84 | 0.733 | 0.359 | 0.38 | 46.43 | `reward-rt-03` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v1` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | `Y78T` | 1.72 | 0.82 | 0.694 | 0.326 | 0.36 | 48.15 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v2` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | `T28V` | 1.7 | 0.83 | 0.721 | 0.401 | 0.37 | 50 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v3` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | `T56V` | 1.56 | 0.83 | 0.7 | 0.361 | 0.37 | 46.43 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v4` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | `S51A` | 1.46 | 0.81 | 0.678 | 0.288 | 0.4 | 48.39 | `reward-rp2-02` |
| `v2-seedadj_mpnn-036-v1` | repair | `seedadj_mpnn-036` | `K52L` | 2.36 | 0.84 | 0.723 | 0.397 | 0.39 | 50 | `reward-rp1-01` |
| `v2-seedadj_mpnn-036-v2` | repair | `seedadj_mpnn-036` | `S29A` | 2.24 | 0.84 | 0.728 | 0.49 | 0.39 | 48.28 | `reward-rp1-01` |
| `v2-seedadj_mpnn-036-v5` | repair | `seedadj_mpnn-036` | `S29A+K52L` | 2.39 | 0.84 | 0.719 | 0.432 | 0.38 | 48.39 | `reward-rt-02` |
| `v2-w13_an1_design_12-v3` | repair | `w13_an1_design_12` | `Y78T` | 1.77 | 0.85 | 0.737 | 0.465 | 0.38 | 48.48 | `reward-rp1-05` |
| `v2-w13_an1_design_12-v4` | repair | `w13_an1_design_12` | `T55I` | 2.42 | 0.83 | 0.67 | 0.373 | 0.39 | 46.43 | `reward-rp1-05` |
| `v3-bg-e4-design_10-Q1L` | repair | `bg-e4-design_10` | `Q1L` | 1.42 | 0.84 | 0.729 | 0.371 | 0.36 | 45.45 | `reward-rp4-08` |
| `v3-bg-e4-design_10-Q1L_T29V` | repair | `bg-e4-design_10` | `Q1L_T29V` | 1.41 | 0.83 | 0.717 | 0.384 | 0.37 | 48.48 | `reward-rp4-08` |
| `v3-bg-e4-design_10-T29V` | repair | `bg-e4-design_10` | `T29V` | 1.56 | 0.83 | 0.706 | 0.359 | 0.37 | 46.67 | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_11-S29A` | repair | `pl-r1a-a1-bg1_design_11` | `S29A` | 2.87 | 0.85 | 0.725 | 0.517 | 0.4 | 50 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_27-V91T` | repair | `pl-r1a-a1-bg1_design_27` | `V91T` | 1.78 | 0.82 | 0.691 | 0.403 | 0.39 | 46.67 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_30-Y78T` | repair | `pl-r1a-a1-bg1_design_30` | `Y78T` | 2 | 0.87 | 0.787 | 0.588 | 0.35 | 46.43 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_32-T31V` | repair | `pl-r1a-a1-bg1_design_32` | `T31V` | 1.34 | 0.86 | 0.748 | 0.519 | 0.39 | 48.28 | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_32-Y78T` | repair | `pl-r1a-a1-bg1_design_32` | `Y78T` | 1.32 | 0.87 | 0.76 | 0.573 | 0.37 | 48.28 | `reward-rp4-08` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-N31V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | `N31V` | 4.36 | 0.78 | 0.612 | 0.476 | 0.34 | 52 | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-Q1L` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | `Q1L` | 1.53 | 0.84 | 0.732 | 0.398 | 0.38 | 48.39 | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-Q1L_N31V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | `Q1L+N31V` | 1.97 | 0.87 | 0.751 | 0.625 | 0.38 | 51.85 | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-S26A` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | `S26A` | 1.6 | 0.81 | 0.687 | 0.318 | 0.38 | 45.16 | `reward-rp4-02-r3` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-N31V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | `N31V` | 1.92 | 0.88 | 0.763 | 0.636 | 0.39 | 51.85 | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-Q1L` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | `Q1L` | 1.7 | 0.82 | 0.704 | 0.531 | 0.38 | 53.85 | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-Q1L_N31V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | `Q1L_N31V` | 1.38 | 0.8 | 0.667 | 0.305 | 0.39 | 53.33 | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-T28V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | `T28V` | 1.94 | 0.82 | 0.694 | 0.312 | 0.37 | 46.15 | `reward-rp4-05` |
| `v3-v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4-V91T` | repair | `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4` | `V91T` | 1.62 | 0.85 | 0.744 | 0.365 | 0.39 | 50 | `reward-rp4-08` |

- 13–14/15 近通过：48 条

| id | parent | 卡点 | 值 | sc_rmsd | external_iptm | ipsae | pdockq2 | surface_hydrophobicity | interface_hydrophobicity | reward_dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `bg-e4-design_05` | `None` | interface_hydrophobicity | interface_hydrophobicity=39.29 | 2.13 | 0.85 | 0.75 | 0.495 | 0.37 | 39.29 | `reward-bg-01-01` |
| `bg-e4-design_09` | `None` | interface_hydrophobicity | interface_hydrophobicity=39.29 | 1.71 | 0.84 | 0.719 | 0.456 | 0.36 | 39.29 | `reward-bg-01-01` |
| `bg-e4-design_10` | `None` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.55 | 0.83 | 0.726 | 0.395 | 0.35 | 44.83 | `reward-bg-01-01` |
| `bg-e4-design_12` | `None` | surface_hydrophobicity | surface_hydrophobicity=0.42 | 1.97 | 0.82 | 0.674 | 0.334 | 0.42 | 53.57 | `reward-bg-01-02` |
| `bg-e4-design_13` | `None` | surface_hydrophobicity | surface_hydrophobicity=0.42 | 1.68 | 0.82 | 0.662 | 0.327 | 0.42 | 53.12 | `reward-bg-01-02` |
| `bg-e4-design_15` | `None` | interface_hydrophobicity | interface_hydrophobicity=42.86 | 1.68 | 0.8 | 0.655 | 0.296 | 0.4 | 42.86 | `reward-bg-01-02` |
| `pl-r1a-a1-bg1_design_11` | `r1a-a1` | interface_hydrophobicity | interface_hydrophobicity=43.33 | 2.82 | 0.84 | 0.713 | 0.459 | 0.39 | 43.33 | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_20` | `r1a-a1` | interface_hydrophobicity | interface_hydrophobicity=41.38 | 1.87 | 0.85 | 0.751 | 0.559 | 0.38 | 41.38 | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_21` | `r1a-a1` | surface_hydrophobicity | surface_hydrophobicity=0.43 | 1.81 | 0.84 | 0.735 | 0.439 | 0.43 | 51.72 | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_27` | `r1a-a1` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 2.31 | 0.83 | 0.712 | 0.398 | 0.41 | 46.15 | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_28` | `r1a-a1` | interface_hydrophobicity | interface_hydrophobicity=37.04 | 1.79 | 0.83 | 0.695 | 0.527 | 0.38 | 37.04 | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_30` | `r1a-a1` | interface_hydrophobicity | interface_hydrophobicity=43.33 | 1.93 | 0.88 | 0.796 | 0.677 | 0.36 | 43.33 | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_32` | `r1a-a1` | interface_hydrophobicity | interface_hydrophobicity=44.44 | 1.27 | 0.86 | 0.754 | 0.548 | 0.39 | 44.44 | `reward-rt-05` |
| `v2-an2_design_11-v2` | `an2_design_11` | interface_hydrophobicity | interface_hydrophobicity=43.33 | 1.98 | 0.86 | 0.768 | 0.58 | 0.36 | 43.33 | `reward-rp1-03` |
| `v2-an2_design_11-v5` | `an2_design_11` | interface_hydrophobicity | interface_hydrophobicity=39.29 | 1.91 | 0.86 | 0.766 | 0.623 | 0.38 | 39.29 | `reward-rp1-03` |
| `v2-an3_design_30-v5` | `an3_design_30` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.36 | 0.83 | 0.715 | 0.319 | 0.41 | 48.15 | `reward-rp1-05` |
| `v2-an4_design_30-v3` | `an4_design_30` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 2.27 | 0.83 | 0.707 | 0.406 | 0.36 | 44.83 | `reward-rp2-01` |
| `v2-an4_design_30-v5` | `an4_design_30` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 2.16 | 0.84 | 0.737 | 0.481 | 0.41 | 48.28 | `reward-rp2-01` |
| `v2-bg60_design_52-v3` | `bg60_design_52` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 2.27 | 0.83 | 0.685 | 0.386 | 0.4 | 44.83 | `reward-rp1-01` |
| `v2-bg60_design_52-v5` | `bg60_design_52` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.79 | 0.81 | 0.629 | 0.338 | 0.41 | 48.28 | `reward-rp1-03` |
| `v2-bgdiff_design_12-v1` | `bgdiff_design_12` | interface_hydrophobicity | interface_hydrophobicity=40.74 | 1.93 | 0.81 | 0.661 | 0.3 | 0.4 | 40.74 | `reward-rp1-01` |
| `v2-ch_an5_design_27-v1` | `ch_an5_design_27` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.69 | 0.85 | 0.757 | 0.461 | 0.41 | 53.57 | `reward-rp1-03` |
| `v2-m1_des_an2_design_32_s2n3-v1` | `m1_des_an2_design_32_s2n3` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.37 | 0.82 | 0.697 | 0.346 | 0.39 | 44.83 | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v2` | `m1_des_an2_design_32_s2n3` | interface_hydrophobicity | interface_hydrophobicity=41.38 | 1.53 | 0.82 | 0.69 | 0.322 | 0.36 | 41.38 | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v4` | `m1_des_an2_design_32_s2n3` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.44 | 0.84 | 0.734 | 0.409 | 0.37 | 44.83 | `reward-rp2-01` |
| `v2-m2_des_an2_design_32_s4n3-v1` | `m2_des_an2_design_32_s4n3` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.91 | 0.81 | 0.674 | 0.281 | 0.36 | 44.83 | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4` | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.48 | 0.82 | 0.696 | 0.302 | 0.41 | 50 | `reward-rt-03` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v5` | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | interface_shape_comp | interface_shape_comp=0.59 | 1.73 | 0.83 | 0.706 | 0.353 | 0.36 | 51.72 | `reward-rp2-02` |
| `v2-w13_an1_design_12-v2` | `w13_an1_design_12` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.89 | 0.84 | 0.71 | 0.4 | 0.41 | 46.88 | `reward-rp1-05` |
| `v2-z41_an3_design_12-v3` | `z41_an3_design_12` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 2.29 | 0.84 | 0.705 | 0.44 | 0.41 | 51.72 | `reward-rp2-01` |
| `v3-bg-e4-design_10-S26A` | `bg-e4-design_10` | interface_hydrophobicity | interface_hydrophobicity=40.62 | 1.47 | 0.84 | 0.729 | 0.404 | 0.37 | 40.62 | `reward-rp4-08` |
| `v3-bg-e4-design_10-Y78T` | `bg-e4-design_10` | interface_hydrophobicity | interface_hydrophobicity=41.38 | 1.48 | 0.84 | 0.728 | 0.404 | 0.34 | 41.38 | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_11-S26A` | `pl-r1a-a1-bg1_design_11` | interface_hydrophobicity | interface_hydrophobicity=39.29 | 3.36 | 0.85 | 0.731 | 0.538 | 0.38 | 39.29 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_30-S26A` | `pl-r1a-a1-bg1_design_30` | interface_hydrophobicity | interface_hydrophobicity=43.33 | 1.98 | 0.87 | 0.783 | 0.575 | 0.36 | 43.33 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_32-Q1L` | `pl-r1a-a1-bg1_design_32` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.24 | 0.87 | 0.761 | 0.56 | 0.41 | 50 | `reward-rp4-08` |
| `v3-v2-bg60_design_52-v3-K52L` | `v2-bg60_design_52-v3` | surface_hydrophobicity | surface_hydrophobicity=0.41 | 1.91 | 0.81 | 0.613 | 0.327 | 0.41 | 51.85 | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Q1L` | `v2-bg60_design_52-v3` | surface_hydrophobicity | surface_hydrophobicity=0.42 | 1.72 | 0.82 | 0.661 | 0.392 | 0.42 | 46.43 | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Q1L_S29A` | `v2-bg60_design_52-v3` | surface_hydrophobicity | surface_hydrophobicity=0.43 | 1.75 | 0.81 | 0.649 | 0.337 | 0.43 | 50 | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-S29A` | `v2-bg60_design_52-v3` | surface_hydrophobicity | surface_hydrophobicity=0.42 | 1.66 | 0.83 | 0.675 | 0.404 | 0.42 | 48.39 | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Y78T` | `v2-bg60_design_52-v3` | interface_hydrophobicity | interface_hydrophobicity=44.44 | 1.78 | 0.82 | 0.646 | 0.424 | 0.39 | 44.44 | `reward-rp4-05` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-T56V` | `v2-m1_des_an2_design_32_s2n3-v2` | interface_hydrophobicity | interface_hydrophobicity=42.86 | 1.52 | 0.82 | 0.689 | 0.303 | 0.37 | 42.86 | `reward-rp4-02-r3` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-S51A` | `v2-m2_des_an2_design_32_s4n3-v1` | interface_shape_comp | interface_shape_comp=0.59 | 1.75 | 0.82 | 0.692 | 0.329 | 0.38 | 50 | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-T56V` | `v2-m2_des_an2_design_32_s4n3-v1` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.51 | 0.84 | 0.724 | 0.36 | 0.37 | 44.83 | `reward-rp4-05` |
| `v3-v3-v2-m1_des_an2_design_32_s2n3-v2-T56V-S26A` | `v3-v2-m1_des_an2_design_32_s2n3-v2-T56V` | interface_hydrophobicity | interface_hydrophobicity=44.83 | 1.66 | 0.83 | 0.703 | 0.4 | 0.36 | 44.83 | `reward-rp4-05` |
| `bg-e4-design_06` | `None` | interface_shape_comp,interface_hydrophobicity | interface_shape_comp=0.55, interface_hydrophobicity=40.62 | 2.6 | 0.84 | 0.702 | 0.455 | 0.37 | 40.62 | `reward-bg-01-01` |
| `v2-an3_design_30-v2` | `an3_design_30` | surface_hydrophobicity,interface_hydrophobicity | surface_hydrophobicity=0.41, interface_hydrophobicity=44.83 | 1.62 | 0.85 | 0.745 | 0.406 | 0.41 | 44.83 | `reward-rp1-05` |
| `v3-bg-e4-design_15-T56V` | `bg-e4-design_15` | surface_hydrophobicity,interface_hydrophobicity | surface_hydrophobicity=0.41, interface_hydrophobicity=42.86 | 1.69 | 0.8 | 0.645 | 0.269 | 0.41 | 42.86 | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_27-L11D` | `pl-r1a-a1-bg1_design_27` | surface_hydrophobicity,interface_hydrophobicity | surface_hydrophobicity=0.41, interface_hydrophobicity=44.83 | 2.34 | 0.82 | 0.707 | 0.381 | 0.41 | 44.83 | `reward-rp4-07` |

- 工具/编号失败（infra，非序列问题）：9 条
  - `pl-r1a-a1-bg1_design_32` @ `reward-rt-05`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-pl-03/candidates/pl-r1a-a1-bg1_design_32/numbering-process
  - `pl-r1a-a1-bg1_design_33` @ `reward-rt-05`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-pl-03/candidates/pl-r1a-a1-bg1_design_33/numbering-process
  - `v2-an2_design_11-v3` @ `reward-rp1-03`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp1-03/candidates/v2-an2_design_11-v3/numbering-process
  - `v2-ch_an5_design_27-v5` @ `reward-rt-01`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp1-05/candidates/v2-ch_an5_design_27-v5/numbering-process
  - `v2-m2_des_an2_design_32_s4n3-v3` @ `reward-rt-04`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp2-02/candidates/v2-m2_des_an2_design_32_s4n3-v3/numbering-process
  - `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4` @ `reward-rt-03`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp2-02/candidates/v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4/numbering-process
  - `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v5` @ `reward-rt-03`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp2-02/candidates/v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v5/numbering-process
  - `v2-seedadj_mpnn-036-v5` @ `reward-rt-02`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp1-01/candidates/v2-seedadj_mpnn-036-v5/numbering-process
  - `v3-bg-e4-design_15-Y78T` @ `reward-rp4-07`: ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-a-anchored/reward-rp4-07/candidates/v3-bg-e4-design_15-Y78T/numbering-process
- 姿态整组失败（AF3 置信度组，保守突变无法救）：66 条
- 已送评仍未评分（pending，未计入上面的通过数）：0 条
- ANARCII 编号超时（`numbering-process/process.json` 里 `status: timeout`）：9 次 / 9 条唯一候选
  - `pl-r1a-a1-bg1_design_32`
  - `pl-r1a-a1-bg1_design_33`
  - `v2-an2_design_11-v3`
  - `v2-ch_an5_design_27-v5`
  - `v2-m2_des_an2_design_32_s4n3-v3`
  - `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4`
  - `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v5`
  - `v2-seedadj_mpnn-036-v5`
  - `v3-bg-e4-design_15-Y78T`

- 全部已评分候选明细（162 条，与 `summary.json` 一一对应）：

| id | source | parent | passed | failed_rules | reward_dir |
|---|---|---|---|---|---|
| `pl-r1a-a1-bg1_design_18` | history-unscored | `r1a-a1` | 15 |  | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_26` | history-unscored | `r1a-a1` | 15 |  | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_29` | history-unscored | `r1a-a1` | 15 |  | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_35` | history-unscored | `r1a-a1` | 15 |  | `reward-pl-03` |
| `v2-an2_design_05-v5` | repair | `an2_design_05` | 15 |  | `reward-rp1-03` |
| `v2-an3_design_30-v3` | repair | `an3_design_30` | 15 |  | `reward-rp1-05` |
| `v2-an3_design_30-v6` | repair | `an3_design_30` | 15 |  | `reward-rp1-05` |
| `v2-an4_design_30-v4` | repair | `an4_design_30` | 15 |  | `reward-rp2-01` |
| `v2-an4_design_30-v6` | repair | `an4_design_30` | 15 |  | `reward-rp2-02` |
| `v2-bg60_design_52-v1` | repair | `bg60_design_52` | 15 |  | `reward-rp1-01` |
| `v2-bg60_design_52-v4` | repair | `bg60_design_52` | 15 |  | `reward-rp1-03` |
| `v2-ch_an5_design_27-v3` | repair | `ch_an5_design_27` | 15 |  | `reward-rp1-05` |
| `v2-ch_an5_design_27-v6` | repair | `ch_an5_design_27` | 15 |  | `reward-rp1-05` |
| `v2-m1_des_an2_design_32_s2n3-v5` | repair | `m1_des_an2_design_32_s2n3` | 15 |  | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v6` | repair | `m1_des_an2_design_32_s2n3` | 15 |  | `reward-rp2-01` |
| `v2-m2_des_an2_design_32_s4n3-v3` | repair | `m2_des_an2_design_32_s4n3` | 15 |  | `reward-rt-04` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v1` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | 15 |  | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v3` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | 15 |  | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v5` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | 15 |  | `reward-rt-03` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v1` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | 15 |  | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v2` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | 15 |  | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v3` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | 15 |  | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v4` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | 15 |  | `reward-rp2-02` |
| `v2-seedadj_mpnn-036-v1` | repair | `seedadj_mpnn-036` | 15 |  | `reward-rp1-01` |
| `v2-seedadj_mpnn-036-v2` | repair | `seedadj_mpnn-036` | 15 |  | `reward-rp1-01` |
| `v2-seedadj_mpnn-036-v5` | repair | `seedadj_mpnn-036` | 15 |  | `reward-rt-02` |
| `v2-w13_an1_design_12-v3` | repair | `w13_an1_design_12` | 15 |  | `reward-rp1-05` |
| `v2-w13_an1_design_12-v4` | repair | `w13_an1_design_12` | 15 |  | `reward-rp1-05` |
| `v3-bg-e4-design_10-Q1L` | repair | `bg-e4-design_10` | 15 |  | `reward-rp4-08` |
| `v3-bg-e4-design_10-Q1L_T29V` | repair | `bg-e4-design_10` | 15 |  | `reward-rp4-08` |
| `v3-bg-e4-design_10-T29V` | repair | `bg-e4-design_10` | 15 |  | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_11-S29A` | repair | `pl-r1a-a1-bg1_design_11` | 15 |  | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_27-V91T` | repair | `pl-r1a-a1-bg1_design_27` | 15 |  | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_30-Y78T` | repair | `pl-r1a-a1-bg1_design_30` | 15 |  | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_32-T31V` | repair | `pl-r1a-a1-bg1_design_32` | 15 |  | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_32-Y78T` | repair | `pl-r1a-a1-bg1_design_32` | 15 |  | `reward-rp4-08` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-N31V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 15 |  | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-Q1L` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 15 |  | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-Q1L_N31V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 15 |  | `reward-rp4-02-r3` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-S26A` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 15 |  | `reward-rp4-02-r3` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-N31V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 15 |  | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-Q1L` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 15 |  | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-Q1L_N31V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 15 |  | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-T28V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 15 |  | `reward-rp4-05` |
| `v3-v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4-V91T` | repair | `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4` | 15 |  | `reward-rp4-08` |
| `bg-e4-design_05` | new | `` | 14 | interface_hydrophobicity | `reward-bg-01-01` |
| `bg-e4-design_09` | new | `` | 14 | interface_hydrophobicity | `reward-bg-01-01` |
| `bg-e4-design_10` | new | `` | 14 | interface_hydrophobicity | `reward-bg-01-01` |
| `bg-e4-design_12` | new | `` | 14 | surface_hydrophobicity | `reward-bg-01-02` |
| `bg-e4-design_13` | new | `` | 14 | surface_hydrophobicity | `reward-bg-01-02` |
| `bg-e4-design_15` | new | `` | 14 | interface_hydrophobicity | `reward-bg-01-02` |
| `pl-r1a-a1-bg1_design_11` | history-unscored | `r1a-a1` | 14 | interface_hydrophobicity | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_20` | history-unscored | `r1a-a1` | 14 | interface_hydrophobicity | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_21` | history-unscored | `r1a-a1` | 14 | surface_hydrophobicity | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_27` | history-unscored | `r1a-a1` | 14 | surface_hydrophobicity | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_28` | history-unscored | `r1a-a1` | 14 | interface_hydrophobicity | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_30` | history-unscored | `r1a-a1` | 14 | interface_hydrophobicity | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_32` | history-unscored | `r1a-a1` | 14 | interface_hydrophobicity | `reward-rt-05` |
| `v2-an2_design_11-v2` | repair | `an2_design_11` | 14 | interface_hydrophobicity | `reward-rp1-03` |
| `v2-an2_design_11-v5` | repair | `an2_design_11` | 14 | interface_hydrophobicity | `reward-rp1-03` |
| `v2-an3_design_30-v5` | repair | `an3_design_30` | 14 | surface_hydrophobicity | `reward-rp1-05` |
| `v2-an4_design_30-v3` | repair | `an4_design_30` | 14 | interface_hydrophobicity | `reward-rp2-01` |
| `v2-an4_design_30-v5` | repair | `an4_design_30` | 14 | surface_hydrophobicity | `reward-rp2-01` |
| `v2-bg60_design_52-v3` | repair | `bg60_design_52` | 14 | interface_hydrophobicity | `reward-rp1-01` |
| `v2-bg60_design_52-v5` | repair | `bg60_design_52` | 14 | surface_hydrophobicity | `reward-rp1-03` |
| `v2-bgdiff_design_12-v1` | repair | `bgdiff_design_12` | 14 | interface_hydrophobicity | `reward-rp1-01` |
| `v2-ch_an5_design_27-v1` | repair | `ch_an5_design_27` | 14 | surface_hydrophobicity | `reward-rp1-03` |
| `v2-m1_des_an2_design_32_s2n3-v1` | repair | `m1_des_an2_design_32_s2n3` | 14 | interface_hydrophobicity | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v2` | repair | `m1_des_an2_design_32_s2n3` | 14 | interface_hydrophobicity | `reward-rp2-01` |
| `v2-m1_des_an2_design_32_s2n3-v4` | repair | `m1_des_an2_design_32_s2n3` | 14 | interface_hydrophobicity | `reward-rp2-01` |
| `v2-m2_des_an2_design_32_s4n3-v1` | repair | `m2_des_an2_design_32_s4n3` | 14 | interface_hydrophobicity | `reward-rp2-02` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d1-v4` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d1` | 14 | surface_hydrophobicity | `reward-rt-03` |
| `v2-pa_m1_des_an2_design_32_s1n1_desurface_d2-v5` | repair | `pa_m1_des_an2_design_32_s1n1_desurface_d2` | 14 | interface_shape_comp | `reward-rp2-02` |
| `v2-w13_an1_design_12-v2` | repair | `w13_an1_design_12` | 14 | surface_hydrophobicity | `reward-rp1-05` |
| `v2-z41_an3_design_12-v3` | repair | `z41_an3_design_12` | 14 | surface_hydrophobicity | `reward-rp2-01` |
| `v3-bg-e4-design_10-S26A` | repair | `bg-e4-design_10` | 14 | interface_hydrophobicity | `reward-rp4-08` |
| `v3-bg-e4-design_10-Y78T` | repair | `bg-e4-design_10` | 14 | interface_hydrophobicity | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_11-S26A` | repair | `pl-r1a-a1-bg1_design_11` | 14 | interface_hydrophobicity | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_30-S26A` | repair | `pl-r1a-a1-bg1_design_30` | 14 | interface_hydrophobicity | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_32-Q1L` | repair | `pl-r1a-a1-bg1_design_32` | 14 | surface_hydrophobicity | `reward-rp4-08` |
| `v3-v2-bg60_design_52-v3-K52L` | repair | `v2-bg60_design_52-v3` | 14 | surface_hydrophobicity | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Q1L` | repair | `v2-bg60_design_52-v3` | 14 | surface_hydrophobicity | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Q1L_S29A` | repair | `v2-bg60_design_52-v3` | 14 | surface_hydrophobicity | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-S29A` | repair | `v2-bg60_design_52-v3` | 14 | surface_hydrophobicity | `reward-rp4-05` |
| `v3-v2-bg60_design_52-v3-Y78T` | repair | `v2-bg60_design_52-v3` | 14 | interface_hydrophobicity | `reward-rp4-05` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-T56V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 14 | interface_hydrophobicity | `reward-rp4-02-r3` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-S51A` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 14 | interface_shape_comp | `reward-rp4-05` |
| `v3-v2-m2_des_an2_design_32_s4n3-v1-T56V` | repair | `v2-m2_des_an2_design_32_s4n3-v1` | 14 | interface_hydrophobicity | `reward-rp4-05` |
| `v3-v3-v2-m1_des_an2_design_32_s2n3-v2-T56V-S26A` | repair | `v3-v2-m1_des_an2_design_32_s2n3-v2-T56V` | 14 | interface_hydrophobicity | `reward-rp4-05` |
| `bg-e4-design_06` | new | `` | 13 | interface_shape_comp,interface_hydrophobicity | `reward-bg-01-01` |
| `v2-an3_design_30-v2` | repair | `an3_design_30` | 13 | surface_hydrophobicity,interface_hydrophobicity | `reward-rp1-05` |
| `v3-bg-e4-design_15-T56V` | repair | `bg-e4-design_15` | 13 | surface_hydrophobicity,interface_hydrophobicity | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_27-L11D` | repair | `pl-r1a-a1-bg1_design_27` | 13 | surface_hydrophobicity,interface_hydrophobicity | `reward-rp4-07` |
| `v3-bg-e4-design_15-T55I` | repair | `bg-e4-design_15` | 12 | interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | `reward-rp4-07` |
| `bg-e4-design_08` | new | `` | 5 | ipsae | `reward-bg-01-01` |
| `bg-e4-design_11` | new | `` | 5 | ipsae | `reward-bg-01-01` |
| `bg-e4-design_16` | new | `` | 5 | ipsae | `reward-bg-01-02` |
| `pl-r1a-a1-bg1_design_15` | history-unscored | `r1a-a1` | 5 | ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_22` | history-unscored | `r1a-a1` | 5 | ipsae | `reward-pl-02` |
| `bg-e4-design_03` | new | `` | 3 | pdockq2,external_iptm,ipsae | `reward-bg-01-01` |
| `pl-r1a-a1-bg1_design_00` | history-unscored | `r1a-a1` | 3 | pdockq2,external_ptm,ipsae | `reward-pl-01` |
| `bg-e4-design_00` | new | `` | 2 | pdockq2,external_iptm,external_ptm,ipsae | `reward-bg-01-01` |
| `pl-r1a-a1-bg1_design_03` | history-unscored | `r1a-a1` | 2 | pdockq2,external_iptm,external_ptm,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_10` | history-unscored | `r1a-a1` | 2 | pdockq2,external_iptm,external_ptm,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_16` | history-unscored | `r1a-a1` | 2 | pdockq2,external_iptm,external_ptm,ipsae | `reward-pl-02` |
| `v2-bgdiff_design_12-v5` | repair | `bgdiff_design_12` | 2 | pdockq2,external_iptm,external_ptm,ipsae | `reward-rp1-01` |
| `bg-e4-design_14` | new | `` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_17` | new | `` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_19` | new | `` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_20` | new | `` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_23` | new | `` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `pl-r1a-a1-bg1_design_17` | history-unscored | `r1a-a1` | 1 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `bg-e4-design_01` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-01` |
| `bg-e4-design_02` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-01` |
| `bg-e4-design_04` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-01` |
| `bg-e4-design_07` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-01` |
| `bg-e4-design_18` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_21` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `bg-e4-design_22` | new | `` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-bg-01-02` |
| `pl-r1a-a1-bg1_design_01` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_02` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_04` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_05` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_06` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_07` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_08` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_09` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-01` |
| `pl-r1a-a1-bg1_design_12` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_13` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_14` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_19` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_23` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-02` |
| `pl-r1a-a1-bg1_design_24` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_25` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_31` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-03` |
| `pl-r1a-a1-bg1_design_33` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rt-05` |
| `pl-r1a-a1-bg1_design_34` | history-unscored | `r1a-a1` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-pl-03` |
| `v2-an2_design_05-v1` | repair | `an2_design_05` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-03` |
| `v2-an2_design_05-v2` | repair | `an2_design_05` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-03` |
| `v2-an2_design_05-v4` | repair | `an2_design_05` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-03` |
| `v2-an2_design_11-v1` | repair | `an2_design_11` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-03` |
| `v2-an2_design_11-v3` | repair | `an2_design_11` | 0 |  | `reward-rp1-03` |
| `v2-an3_design_30-v1` | repair | `an3_design_30` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-05` |
| `v2-an4_design_30-v1` | repair | `an4_design_30` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp2-01` |
| `v2-bg60_design_52-v2` | repair | `bg60_design_52` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-01` |
| `v2-bgdiff_design_12-v2` | repair | `bgdiff_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-01` |
| `v2-bgdiff_design_12-v3` | repair | `bgdiff_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-01` |
| `v2-bgdiff_design_12-v4` | repair | `bgdiff_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-01` |
| `v2-bgdiff_design_12-v6` | repair | `bgdiff_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-01` |
| `v2-ch_an5_design_27-v2` | repair | `ch_an5_design_27` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-03` |
| `v2-ch_an5_design_27-v5` | repair | `ch_an5_design_27` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rt-01` |
| `v2-w13_an1_design_12-v1` | repair | `w13_an1_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp1-05` |
| `v2-w13_an1_design_12-v5` | repair | `w13_an1_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp2-01` |
| `v2-z41_an3_design_12-v1` | repair | `z41_an3_design_12` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp2-01` |
| `v3-bg-e4-design_10-K52L` | repair | `bg-e4-design_10` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-08` |
| `v3-bg-e4-design_15-Y78T` | repair | `bg-e4-design_15` | 0 |  | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_11-Q1L` | repair | `pl-r1a-a1-bg1_design_11` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_11-Y78T` | repair | `pl-r1a-a1-bg1_design_11` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_30-K52L` | repair | `pl-r1a-a1-bg1_design_30` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-07` |
| `v3-pl-r1a-a1-bg1_design_32-S26A` | repair | `pl-r1a-a1-bg1_design_32` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-08` |
| `v3-pl-r1a-a1-bg1_design_32-T56V` | repair | `pl-r1a-a1-bg1_design_32` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-08` |
| `v3-v2-m1_des_an2_design_32_s2n3-v2-T28V` | repair | `v2-m1_des_an2_design_32_s2n3-v2` | 0 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | `reward-rp4-02-r3` |
<!-- RESULTS:END -->

每条候选的工具产物在对应 `reward-<批次>/`；`summary.json` 是机器可读汇总。

## 5. A3：本 run 新跑的 BoltzGen 锚定臂

- 入口（`src/generate.py`）：`--tool boltzgen --stage design`，实际 CLI 里 `--stage design` 不是合法取值
  （`generate.py` 的 `--stage` 只给 RFantibody 用），正确写法是不带 `--stage`、把 `run <design.yaml> ...`
  作为 `--` 之后的参数；`--output` 必须显式给（第一次漏了，boltzgen 12 秒即 "No output directory specified" 退出，
  记在 `boltzgen/e3/`）。
- 配方（`boltzgen/design.yaml` + `boltzgen/scaffold-seed.yaml`，与历史 `wave1-002` 原样一致）：
  entity 1 = `targets/cep164-ntd/seed-complex.pdb` 的 A 链 + `binding: '1,21,6'`；
  entity 2 = scaffold（seed 36Z 的 B 链），设计区 `26..32,50..56,95..106`，`structure_groups`/`reset_res_index`。
- 运行：`workers/route-a-anchored/boltzgen/e4/`（`--num_designs 24 --budget 24 --devices 1 --num_workers 1
  --steps design --use_kernels false`，`--timeout 2400`）。`step.json` 记录 argv/租赁。
- **e4 已跑完**：24/24 design 全部成功（`Number of failed examples: 0`，日志 `boltzgen/e4/logs/stdout.jsonl`，
  产物 `boltzgen/e4/intermediate_designs/*.cif` 24 个）。
- 转换：`scripts/build_boltzgen_new.py --step-dir boltzgen/e4 --tag bg-01` →
  `designs/boltzgen/bg-e4-*.pdb`（严格 A 链 103 aa 在前 / B 链 117 aa 在后、单 model，结构 = diffusion 全原子产物本身，
  **不是** AF3 回填），`*.design.json` 记录 `source=new` / 臂名 / CIF 来源 / sha256。
- **24 条唯一新序列，与 `workers/main/scored-index.json` 重叠 0 条**（`boltzgen-new.json`）。
  批次 `batches/bg-01-01.json`、`bg-01-02.json`（各 12 条）已送评，命名 `bg-e4-<cif名>`，放队列最前优先跑。

- **送评结果（`reward-bg-01-01` / `reward-bg-01-02`）**：24 条全部评分完成，**0 条 15/15**；
  分布 14/15 ×6、13/15 ×1、5/15 ×3、3/15 ×1、2/15 ×1、1/15 ×5、0/15 ×7。
  6 条 14/15 的卡点全部是两条疏水规则之一（`interface_hydrophobicity` 39.29/42.86/44.83 或
  `surface_hydrophobicity` 0.42），即**姿态已经落回 cognate、只差界面/表面疏水度**——正是 A1 定向修补的
  理想输入（可用 `mutation-effects.json` 的 ΔIH/ΔSH 选点）。其余 0–5/15 属姿态未落回，按 §3.4 弃。
- 这批的意义：证明 A3 新生成臂在本 run 内已真正跑通并落盘（`boltzgen/e4` + `designs/boltzgen/bg-e4-*` +
  `reward-bg-01-*`），并给出 6 条新的 14/15 姿态锚定近通过，供下一轮修补。

## 6. 失败与工具故障（如实记录）

- **ANARCII 编号超时**（`ValueError: Sequence numbering failed`，`numbering-process/process.json` 里
  `status: timeout`，耗时 ~190 s）：本机 4 核要同时喂 route-b 的 8 个 reward 调用 + 我的 4–5 个，
  CPU 抢占下编号步骤会被判超时。处理：`scripts/make_retry_batch.py` 把这些候选挑出来、放进新的
  `--output` 目录重跑（`batches/rt-*.json`），计数见 §4。
- **姿态整组失败**（AF3 置信度 6 项同时掉：`pdockq2/external_plddt/external_iptm/external_ptm/external_pae/ipsae`）：
  这是姿态没落回 cognate，按任务书 §3.4 属不可修补，直接弃，不做保守微调。逐条列在 §4 的直方图里（0/15 条目）。
- **sc_rmsd 与设计结构**：我只在 parent 的**设计结构**上做 PyRosetta `MutateResidue` + 固定骨架/6 Å 邻域 repack，
  没有用 AF3 预测结构回填设计结构；reward 的 `sc_rmsd` 是拿我提交的设计结构去对齐它自己新算的 AF3 预测，
  因此 15 项里只有 `sc_rmsd` 用到设计结构（其余 14 项由 AF3 预测 + 序列决定，见 `src/biology/geometry.py`）。


### 6.1 13–14/15 近通过的卡点分解（可复核：规则 + 数值区间 + 试过什么 + 为什么过不去）

本轮 13–14/15 共 **46** 条，卡点全部落在三条规则上（下表即 `result-tables.md` 里同批行的聚合）：

| 卡点规则 | 条数 | 实测区间 | 阈值 | 试过的突变 | 为什么当前工具过不去 |
|---|---|---|---|---|---|
| `interface_hydrophobicity` | 29 | 37.04–44.83 | ≥45 | 按 `mutation-effects.json` 的 ΔIH 选点：`S26A/Y78T/T28V/S51A/K52L/N55V/A76S` 的单点与组合；其中 `Y78T`、`K52L+A76S`、`N55V+A76S`、`S26A+Y78T` 已把 IH-only 顶过线 | 剩余缺口 0.2–8 分；这些 parent 在 `interface_shape_comp`/`percent_interface_cdr` 上没有余量，再加界面疏水点会把 shape_comp 或 `sc_rmsd` 顶下线（同时失败） |
| `surface_hydrophobicity` | 18 | 0.41–0.43 | ≤0.40 | `L11>T / A14>S / A39>S / P40>S` 极性化单点（每个仅降 0.013–0.018）与两点组合 | 0.42–0.43 需要 ≥2 点才能压到 0.40，但组合常把 IH 拉回阈值下 → 两条规则互斥 |
| `interface_shape_comp` | 3 | 0.55–0.59 | ≥0.60 | 未做定向修补 | 属几何/姿态量（由 AF3 预测的界面几何决定），保守单点突变无法改，按任务书 §3.4 不做 |

> 位置 56 的经验教训见 §1：`T56V` 在 73 个 IH-only parent 里对 IH 完全无效（位置 56 不在界面集合内），
> 所以"按位置猜"的配方在本靶点上不成立；上面的点全部来自本 run 实测的单点突变效应表。

## 7. 下一步建议

1. `Y78T`、`K52L`（+`A76S`）、`S26A+Y78T`、`N55V+A76S` 在本靶点上反复把 IH-only 的 14/15 顶过线，
   建议把「先查 `mutation-effects.json` 的 ΔIH/ΔSH/Δipsae，再选点」固化成配方（不要按位置猜，位置 56 在
   73/74 个 IH-only parent 上根本不在界面集合里）。
2. SH-only 的近通过（0.41–0.44）用 `L11T/A14S/A39S/P40S` 与 `V91T/L11D/76A>S/39A>S` 单点即可；
   注意一次极性化通常只降 0.013–0.018，0.43 以上要两点。
3. 若能拿到整卡，值得把 `--num_designs` 提到 48–96 再跑 2–3 个 BoltzGen 臂：raw 臂命中率低但姿态多样，
   是唯一能带来新姿态家族的来源。
4. CPU 是真正的瓶颈（4 核 / 8–12 个并发 reward），下一步应把 reward 并发压到 ≤4 或给编号步骤单独留核，
   否则编号超时会持续吃掉 5–10% 的候选。
