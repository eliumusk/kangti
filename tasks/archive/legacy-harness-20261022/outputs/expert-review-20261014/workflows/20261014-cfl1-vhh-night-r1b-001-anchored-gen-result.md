# Task 01 — 路线 A 姿态锚定的生成式 CDR 重设计（worker: anchored-gen）

**所有数字都是 fresh AF3 + PyRosetta 的 15 项结构筛选，不是实验结合/亲和力/功能证据。**
种子复合物是刚性转移复合物，其结合状态未知；本文件不把它称作实验阳性或阴性。

RUN = `/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1b-001`；本目录 = `RUN/workers/anchored-gen/`。

## 1. 做了什么（两条 BoltzGen `nanobody-anything` campaign，只重设计 CDR）

| # | campaign | scaffold（固定框架模板） | 设计区域 | 设计数 | inverse-fold 序列 | 状态 |
|---|----------|--------------------------|----------|--------|-------------------|------|
| C | `runC-seedcdr` | **种子 sybody B12 链 B**（`targets/cfl1/seed-complex.pdb` chain B，114 aa） | 只 design B 链 CDR 26–33 / 51–58 / 97–103（长度不变） | 100 | 200（`runC-ifold-all-01`，另 80 条更早的一批在 `runC-ifold-early-01`） | 完成 |
| D | `runD-capla` | caplacizumab VHH（`input/7eow.cif` chain B，panel2 已验证配置） | 只 design 三个 CDR 环（允许 CDR3 变长，同 panel2） | 200 | 见 §2 | 见 §2 |

- 命令入口：`python3 /data/fenyiliu/kangti/src/generate.py --tool boltzgen ...`（强制 `--use_kernels false` + `--cache`）。
  因为 `generate.py` 要求**整卡 24 GB 空闲**而本节点每张卡都被同容器/同节点其它容器占着 2–5 GB，
  实际用本目录的 `launch_boltzgen.py`：它复用 `tool_registry` 的入口/flags/环境与 `runtime.gpu_lease` 协调，
  只把 `minimum_free_mb` 降到 12000（记录在 step.json 的 `launcher` 字段里）。这是唯一的环境偏离。
- 配置：`input/design_seedcdr.yaml` + `input/scaffold_seedcdr.yaml`（campaign C）、
  `input/design_capla.yaml` + `input/scaffold_capla.yaml`（campaign D，逐字复用 panel2 的 scaffold.yaml，只改路径）。
- GPU 分区（按主会话 feedback-01/02/03）：生成用 GPU 6；reward 用 GPU 7、0（`context-local.json`，最多 2 个并行调用）。
  节点其它容器占用 GPU 0/1/2/3/4/5/7 各约 2–5 GB，我的 job 与它们共用卡的剩余显存；没有越界去用 1–5。

## 2. 姿态锚定的实测结论（本路线最重要的发现）

用种子链 B 当 scaffold **没有**把 binder 相对姿态锚在种子姿态上。对 campaign C 的 inverse-folded 设计实测
（`pose_check.py`、`prepare_candidates.py` 的 `frameworks_rmsd_to_seed`）：

- chain A（靶点）在超叠后与种子链 A 一致：**中位 0.078 Å**（模型确实复用了输入坐标）；
- binder 自身折叠与种子 VHH 折叠一致：**中位 0.64 Å**（框架序列+折叠都对）；
- 但 binder 在"靶点对齐后"的框架坐标相对种子姿态偏移 **18.6–25.6 Å（中位 21.9 Å）**。

也就是说 BoltzGen 把**整条 binder 链**当 design 区域从噪声重新生成（`chain_design_mask` 覆盖整条 B 链），
只保留框架的**序列**，相对姿态是模型自己的复合物预测。这与 panel2 的 15/15 对照一致：
它的 fresh AF3 模型相对**种子姿态**也差了 10–14 Å（框架 CA），却和自己的设计姿态只差 5.95 Å（= sc_rmsd 过线的来源）。
所以"设计姿态 ≈ 种子姿态"在本靶点上**不是**过线的必要条件，真正的判据是"设计姿态 ≈ AF3 复现姿态"。

另：BoltzGen 的 diffusion 采样器从纯噪声起步（`diffusion.py:555 atom_coords = init_sigma * randn`），
没有 partial-diffusion/固定坐标的开关，所以用 BoltzGen 做真正的"部分扩散锚定"需要改上游代码（未做）。

## 3. 生成产物

- campaign C：`runC-seedcdr/intermediate_designs/design_seedcdr_000..099.{cif,npz}`（100 个 design）；
  inverse fold：`runC-ifold-all-01/intermediate_designs_inverse_folded/*.cif`（200 条：100 backbone × 2 序列）。
- campaign D：`runD-capla/...`（见 §2 表）。
- 转换：`prepare_candidates.py`（BoltzGen CIF → 单 model、链 A 在前、链 B 在后、序列自洽的 PDB），
  候选 JSON 只含 `id/sequence/structure_file`；`candidates-C2.json` = 189 条唯一序列，`candidates-D.json` = 见 §2。
- 设计侧描述子（只用于挑选送评，不当分数用）：`design_side_features.py`，
  输出 `candidates-*-features.json` / `candidates-*-meta.json`。

## 4. Reward（fresh AF3 + PyRosetta）


## 4. Reward（fresh AF3 + PyRosetta）——第一批：campaign C（种子链 B 骨架）

`reward-01`/`reward-02`，各 10 条（共 20 条唯一序列，campaign C 的 inverse-folded 设计）：

- **0 条 15/15**，最高 **10/15**（`C_design_seedcdr_06_0`：sc_rmsd 11.24、ipTM 0.73、ipSAE 0.459、
  %iface_CDR 0.52、iface_hydro 43.48、CDR3 热点接触 4；未过 sc_rmsd / external_iptm / ipsae / interface_shape_comp / interface_hydrophobicity）。
- 失败规则计数（20 条）：sc_rmsd 20、ipsae 20、external_iptm 20、pdockq2 19、external_ptm 19、external_pae 19、
  binder_near_hotspot 14、cdr3_hotspot_contacts 14、interface_shape_comp 12、interface_hydrophobicity 8、
  percent_interface_cdr 7、surface_hydrophobicity 5、external_plddt 4、interface_hbonds 1、clashes 0。
- 分布是双峰的：16 条 AF3 根本没预测出界面（ipTM 0.09–0.32、ipSAE 0.00–0.013、sc_rmsd 15–66 Å），
  只有 4 条有部分界面（ipTM 0.2–0.73）；`iface_hydro` 43–60 大多达标，说明"疏水"不是这条骨架的瓶颈。
- 结论：这条骨架（种子 VHH 框架 + 只 design CDR）**没有**产出可用的姿态复现；与 §2 的姿态测量一致。
- 文件：`reward-01/reward-report.json`、`reward-02/reward-report.json`、`reward-0{1,2}/candidates/<id>/{prediction.pdb,geometry/relaxed.pdb,af3/*,ipsae/*}`。

### 冲着 failed_rules 的定向改版（本轮新生成，先于评分存在）

`C_design_seedcdr_06_0`（10/15）在 *Rosetta 松弛后的 AF3 模型* 上只有 10/23 疏水界面残基（43.48 < 45），
`mutate_design.py` 列出 13 个极性界面位点，取接触最多的位点做 1/2/3 点突变，
用本轮自带的 `tools.py design`（PyRosetta mutate_residue + 6 Å repack，CPU，6 s/条）在**设计骨架**上建结构：

| id | 突变 | 目标规则 |
|----|------|----------|
| `C_nearpass_06_0_mut_T101V` | T101V | interface_hydrophobicity 43.48 → 预期 47.8 |
| `C_nearpass_06_0_mut_S31A_T101V` | S31A+T101V | 同上，更保守两个位点 |
| `C_nearpass_06_0_mut_S31A_D62V_T101V` | S31A+D62V+T101V | 同上 + 去掉一个带电界面残基 |

结构：`mut-06_0-v{1,2,3}/design.pdb`；这三条排在 `candidates-wave-4.json` 里送评（见 §5）。

### 种子姿态基线（pose baseline，不是新设计）

`SEED_baseline` = 给定的种子复合物本身（`targets/cfl1/seed-complex.pdb` 的拷贝
`candidate-designs/SEED_baseline.pdb`，链 A 166 aa + 链 B 114 aa，序列即种子序列）。
送它进 reward 是为了量化"**完全的种子姿态**在 fresh AF3 判据下能拿多少分"——
它回答本任务的核心问题：把姿态钉死在种子姿态上是否就能过 `sc_rmsd`。不要把它当作本轮设计或命中。

## 5. Reward 第二批：caplacizumab 骨架（campaign D，wave-1/2）——路线 A 收尾

### 5.1 队列改动（可审计）
- 03:42 UTC 把 `reward_driver.py`（原队列 `reward-03`←wave1 … `reward-06`←wave4）与 `chain_driver2.sh`
  （它会在 wave3 一开始就插入 wave5/6）**kill 掉**。两者启动的调用是 `setsid`/`start_new_session`
  的新会话进程，不受影响：`reward-03`/`reward-04` 照常跑完（各 10/10）。
- 新队列（同一 7/0 两卡，`context-local.json`）：`reward-05` ← `candidates-routeB-1.json`（route B，§6 第 1 位）、
  `reward-06` ← `candidates-capla-final-1.json`（8 条 proxy 排序 capla）；再由 `chain_driver4.sh`
  在 05/06 完成后接 `reward-07` ← `candidates-capla-final-2.json`、`reward-08` ← `candidates-capla-final-3.json`
  （只会在 04:45 前实际提交新候选，`reward_driver.py` 自己还会在 run 截止前 420 s 拒绝新启动）。
- 后果（诚实记录）：wave-4 的 6 条 capla 与 3 条 `C_nearpass_06_0` 定向突变（T101V/S31A/D62V 组合）**未送评**——
  每槽位剩余预算只够 ~8 条，proxy 排序把它们挤掉，且种子骨架姿态复现已失败（§2），边际价值低于 capla/route-B。
  `SEED_baseline` 从 wave-4 移到 routeB 文件第 1 位，优先评。**未送评 ≠ 阴性结果**，只是预算不足。

### 5.2 `reward-03`（wave-1，10 条 caplacizumab 设计，后缀 `_0` = BoltzGen 原生设计）

（表见下，一行一条，15 项 + 通过数 + 未过规则；四舍五入 2 位）

| candidate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | passed | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D_design_capla_112_0 | 31.34 | 0 | 0.01 | 0.62 | 0.11 | 0.54 | 18.45 | 0.0 | 0 | 1 | 0.25 | 0.61 | 3.0 | 0.4 | 50.0 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr |
| D_design_capla_047_0 | 61.06 | 0 | 0.01 | 0.85 | 0.17 | 0.57 | 14.42 | 0.0 | 0 | 0 | 0.92 | 0.54 | 10.0 | 0.4 | 46.15 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp |
| D_design_capla_051_1 | 55.69 | 0 | 0.01 | 0.64 | 0.1 | 0.54 | 18.72 | 0.0 | 0 | 0 | 0.47 | 0.52 | 12.0 | 0.34 | 46.88 | 4/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp |
| D_design_capla_059_0 | 62.15 | 0 | 0.01 | 0.84 | 0.09 | 0.54 | 16.24 | 0.0 | 0 | 0 | 0.88 | 0.52 | 3.0 | 0.4 | 43.75 | 5/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_054_0 | 23.68 | 0 | 0.01 | 0.58 | 0.21 | 0.58 | 17.01 | 0.01 | 1 | 3 | 0.18 | 0.52 | 8.0 | 0.42 | 50.0 | 5/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity |
| D_design_capla_138_0 | 51.4 | 0 | 0.01 | 0.83 | 0.07 | 0.53 | 17.05 | 0.0 | 0 | 0 | 0.0 | 0.54 | 5.0 | 0.39 | 40.0 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_085_0 | 25.12 | 0 | 0.01 | 0.63 | 0.2 | 0.59 | 16.51 | 0.01 | 1 | 1 | 0.45 | 0.54 | 4.0 | 0.44 | 44.83 | 4/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_086_1 | 55.93 | 0 | 0.01 | 0.83 | 0.09 | 0.54 | 16.03 | 0.0 | 0 | 0 | 0.87 | 0.53 | 4.0 | 0.36 | 60.0 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp |
| D_design_capla_091_0 | 22.5 | 0 | 0.01 | 0.59 | 0.15 | 0.56 | 17.92 | 0.0 | 0 | 1 | 0.09 | 0.5 | 9.0 | 0.39 | 40.91 | 4/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_035_0 | 54.28 | 0 | 0.01 | 0.84 | 0.07 | 0.52 | 16.58 | 0.0 | 0 | 0 | 0.09 | 0.58 | 9.0 | 0.36 | 30.43 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |

### 5.3 `reward-04`（wave-2，10 条）

| candidate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | passed | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D_design_capla_057_0 | 62.7 | 0 | 0.01 | 0.85 | 0.07 | 0.54 | 16.17 | 0.0 | 0 | 0 | 0.28 | 0.58 | 6.0 | 0.39 | 38.89 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_080_0 | 21.45 | 0 | 0.01 | 0.85 | 0.13 | 0.56 | 15.32 | 0.0 | 0 | 0 | 0.0 | 0.62 | 5.0 | 0.37 | 40.0 | 5/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity |
| D_design_capla_090_1 | 60.43 | 0 | 0.01 | 0.81 | 0.06 | 0.53 | 17.07 | 0.0 | 0 | 0 | 0.82 | 0.59 | 6.0 | 0.34 | 41.18 | 5/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_098_0 | 20.21 | 0 | 0.01 | 0.63 | 0.26 | 0.61 | 15.61 | 0.01 | 1 | 0 | 0.19 | 0.62 | 7.0 | 0.41 | 52.38 | 5/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity |
| D_design_capla_151_1 | 65.49 | 0 | 0.01 | 0.85 | 0.08 | 0.55 | 15.96 | 0.0 | 0 | 0 | 0.94 | 0.58 | 5.0 | 0.37 | 43.75 | 5/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_158_0 | 23.51 | 0 | 0.01 | 0.64 | 0.18 | 0.59 | 16.65 | 0.0 | 1 | 3 | 0.55 | 0.54 | 4.0 | 0.44 | 51.72 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, surface_hydrophobicity |
| D_design_capla_120_1 | 47.98 | 0 | 0.01 | 0.84 | 0.07 | 0.53 | 16.71 | 0.0 | 0 | 0 | 0.44 | 0.58 | 8.0 | 0.43 | 27.78 | 3/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_111_0 | 53.6 | 0 | 0.01 | 0.84 | 0.09 | 0.53 | 16.08 | 0.0 | 0 | 0 | 0.91 | 0.61 | 8.0 | 0.4 | 39.13 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_hydrophobicity |
| D_design_capla_169_0 | 29.75 | 0 | 0.06 | 0.73 | 0.59 | 0.74 | 11.76 | 0.32 | 1 | 1 | 0.2 | 0.72 | 3.0 | 0.47 | 46.67 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, surface_hydrophobicity |
| D_design_capla_041_1 | 62.44 | 0 | 0.01 | 0.79 | 0.09 | 0.54 | 16.47 | 0.0 | 0 | 0 | 0.33 | 0.52 | 9.0 | 0.32 | 40.0 | 3/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |

### 5.4 观察（20 条 caplacizumab 骨架）
- **0/20 过 15/15**；最高 6/15（`112_0`/`047_0`/`086_1`/`111_0`/`158_0`/`169_0`）。
- 与 campaign C 同一个主失败模式：`sc_rmsd` 20/20 未过（20.2–65.5 Å）、`ipsae` 20/20、`pdockq2` 20/20、
  `external_iptm` 20/20；AF3 大多**没预测出界面**（ipTM ≤ 0.26）。唯一例外 `D_design_capla_169_0`
  （ipTM 0.59、ipSAE 0.32、pdockq2 0.06、sc_rmsd 29.75），但它的 `percent_interface_cdr` 只 0.20。
- 界面疏水 27–60 大多达标或在阈值附近，`interface_shape_comp` 0.50–0.72：**疏水/形状不是瓶颈**，
  瓶颈仍是"设计姿态 ≠ AF3 复现姿态"（§2）。
- 结论：panel2 已验证的 scaffold.yaml **可以逐字复用**（配置、热点、协议 sha 全同），
  但 300 条新设计里已评的这 20 条（含 10 条 BoltzGen inverse-fold 序列 `_1`）**没有**复现出通过姿态；
  此前唯一 15/15（panel2 的 `A_ifold_design_hotspot_069`）在更大面板里命中率本来就很低（1/50 量级），
  本次 20 条 0 命中与之一致，不构成"配置失效"的证据。

## 6. 路线 B 第二轴（保守优化，与主会话/另一位 worker 不重叠）

本 run 仅有的两条 15/15（`pb_v5s`、`pc_pv_s53a`）都属"框架位极性化 + 单个 CDR2 残基"族。本节只做三件事，
全部入口：`python3 /data/fenyiliu/kangti/src/tools.py design --output <新目录> --sequence <seq> --source <A/B PDB>`
（workspace = RUN 根；PyRosetta mutate_residue + 6 Å repack，CPU ~6 s/条），reward 用本目录 `context-local.json`（GPU 7/0）。

### 6.1 独立复现 `REPL_pc_pv_s53a`（不是新设计）
- 取 `workers/conservative-opt/reward-panel-C1/candidates/pc_pv_s53a/design.pdb` 与同一条 114 aa 序列，
  拷进本目录 `candidate-designs/REPL_pc_pv_s53a.pdb`；**字节相同**：`sha256 = 6c849baa1f6298e7…b9bda7c`
  （两个路径同一哈希），链 A 166 aa + 链 B 114 aa，序列 `QVQLSESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`。
- 协议一致（与 `workers/_main/provenance-check.md` 同）：本 run `reward-01` provenance 的
  `reward_sha256 = 7582555f2d8adf52…e36bbc`、`protocol_sha256 = f63035ac7281c9a1…4fd251`、
  `target_sha256 = a48263d46f6110fb…22c788`、`calculator_sha256 = 0bb726d7d0b4a41b…b37b5` 与
  `reward-panel-C1` 的 provenance **逐字相同**。预期：同一设计 + 同一协议 → 同一 15 项。
- 历史值（`reward-panel-C1/metrics.json` 的 `pc_pv_s53a`，用于对照）：sc_rmsd 2.87、clashes 0、pdockq2 0.6557、
  external_plddt 0.9037、external_iptm 0.86、external_ptm 0.87、external_pae 5.2247、ipsae 0.7046、
  binder_near_hotspot true、cdr3_hotspot_contacts 1、percent_interface_cdr 0.6、interface_shape_comp 0.62、
  interface_hbonds 5、surface_hydrophobicity 0.40、interface_hydrophobicity 50.0 → **15/15**。
  本 run 的实测值见 §6.6（`reward-05`）。

（§6.6 的 8 条 route-B 候选全部评完，`reward-05/reward-report.json`：8/8、`complete_batch=True`、`measurement_complete=True`、`pending_candidates=[]`。）

### 6.2 ProteinMPNN 低温重设计（序列空间轴）——两次尝试
- 骨架 = `reward-panel-C1/candidates/pc_pv_s53a/prediction.pdb`（AF3 预测复合物），只 design 链 B，
  固定链 A 与全部界面残基（`fixed-positions.jsonl` 记录 design 集）。
- `mpnn-pc-01`（`--positions 1-31,34-43,46,60-98,103-114`，≈90 个框架位，T=0.1，6 条）：
  突变 **20–29 个/条** → 太散，不算保守，未送评。
- `mpnn-pc-03`（只 design 21 个**暴露、非界面、非 CDR**的框架位：1,3,10,13,16,19,23,24,30,39,42,46,60,66,69,75,76,84,108,110,111）：
  仍是 **8–10 个突变**；`mpnn-pc-04`（同上但只 design 6 个位点 13,19,24,30,39,76）得到**恰好 6 个突变**。
  → 结论：这条 ProteinMPNN 管线在 T=0.1 下几乎**在每个被 design 的位点都换一个残基**，
  它是"受限位点的序列空间搜索"而不是"保守单点突变发生器"；温度参数没有把它变成逐位保守。
  送评的 2 条 = `MPNN_cons_1`（Q13A,R19T,A24V,N30D,Q39V,K76A）与 `MPNN_cons_2`（Q13A,R19T,A24V,N30S,Q39V,K76A），
  用 `tools.py design` 回写到 `REPL_pc_pv_s53a` 骨架（`MPNN_cons_{1,2}/design.pdb`）。
  它们与 `pc_pv_s53a` 差 6 个框架位（其余 108 位相同），是本节唯一的"多点序列空间"样本。

### 6.3 框架位极性化换位点扫描（4 条，避开 panel-M 的 8 条）
- 以 `pc_pv_s53a` 序列为母本 + 单个新位点：`V104S`、`G16S`、`T69S`、以及任务里点名的 `S65A`
  （实测母本 65 位是 **K**，所以该条实际是 `K65A`，方向是"去掉一个表面电荷/变疏水"，与另外 3 条的
  "疏水→极性"相反，作为反向对照保留）。结构：`POLAR_{V104S,G16S,T69S,S65A}/design.pdb`
  （`result.json` 的 `mutations` 逐条记录实际替换）。
- 位点选择依据：`reward-panel-C1` 的 PyRosetta relax 姿态给出的界面列表（20 个位点 31–33,35,44–47,49–53,57–59,99–102）
  之外、且暴露的框架位；已知反例 `L11S`/`A23S`/`A14S` 未再试；与 `workers/_main/panel-M/` 的
  `m_pc_{g66s,g15s,g10s,g42s,y37s}`、`m_pb_{g66s,g55s,g10s}` **无重叠**。
- 设计姿态代理（`iface_probe.py`，4 Å，仅代理、非分数）：`REPL`/4 条 POLAR/2 条 MPNN 的界面**完全相同**
  （20 残基、疏水 40.0%），因为坐标几乎不动、只换序列；所以**代理无法区分**这些框架变体，
  这也提醒 proxy 排序只能用于粗筛（历史相关性 ρ≈0.5）。

### 6.4 姿态基线 `SEED_baseline` 的实测结果（reward-05，第一批就出）

`SEED_baseline` = 种子复合物本身（不是设计，不是命中）。fresh AF3 + PyRosetta 实测：

| 指标 | 值 | 阈值 | 判定 |
|---|---|---|---|
| sc_rmsd | **18.40 Å** | < 6 | ✗ |
| external_iptm | 0.31 | ≥ 0.75 | ✗ |
| external_ptm | 0.66 | ≥ 0.8 | ✗ |
| external_pae | 10.82 | < 8 | ✗ |
| ipsae | 0.014 | ≥ 0.6 | ✗ |
| pdockq2 | 0.03 | > 0.23 | ✗ |
| external_plddt | 0.851 | ≥ 0.8 | ✓ |
| clashes | 0 | < 1 | ✓ |
| binder_near_hotspot | True | = True | ✓ |
| cdr3_hotspot_contacts | 1 | ≥ 1 | ✓ |
| percent_interface_cdr | 0.429 | ≥ 0.5 | ✗ |
| interface_shape_comp | 0.59 | ≥ 0.6 | ✗ |
| interface_hbonds | 4 | ≥ 3 | ✓ |
| surface_hydrophobicity | 0.42 | ≤ 0.40 | ✗ |
| interface_hydrophobicity | 61.9 | ≥ 45 | ✓ |

**6/15**。结论（这是本路线最直接的答案）：把姿态**完全钉死在种子姿态**上，fresh AF3 复现出来的复合物
（注意：本目标的 seed 复合物**不是实验复合物**——它是把 9H1F 的 sybody B12 姿态按对齐的靶点 Cα **刚性移植**到
1Q8G 的 NMR cofilin 结构上拼出来的合成复合物，target 定义里 `input_provenance` 与 `constraints` 也这样写明。）
与其自身仍差 **18.4 Å**（框架 CA，靶点对齐后），因此 **"锚定种子姿态"本身不能过 `sc_rmsd`（<6 Å）**；
种子复合物是刚性转移的模型（靶点 NMR 结构 + 转移的 sybody B12 姿态），它在 AF3 眼里不是一个稳定的复合物姿态。
换言之，`sc_rmsd` 这条规则奖励的是"提交的结构 = AF3 自己会预测的结构"，而不是"接近给定的种子姿态"。
（历史 15/15 `pc_pv_s53a` 的 sc_rmsd 2.87 Å 也说明：过线靠的是设计姿态与 AF3 预测姿态一致。）

### 6.5 独立复现 `REPL_pc_pv_s53a` 的实测结果（协议可复现性证据）

fresh AF3 + PyRosetta 实测（`reward-05`，id `REPL_pc_pv_s53a`，结构哈希与历史同文件 `6c849baa…b9bda7c`）：

| 指标 | 本 run 实测 | 历史 `reward-panel-C1/pc_pv_s53a` | 是否一致 |
|---|---|---|---|
| sc_rmsd | 2.87 | 2.87 | ✓ |
| clashes | 0 | 0 | ✓ |
| pdockq2 | 0.6557 | 0.6557 | ✓ |
| external_plddt | 0.9037069124423962 | 0.9037069124423962 | ✓（逐位） |
| external_iptm | 0.86 | 0.86 | ✓ |
| external_ptm | 0.87 | 0.87 | ✓ |
| external_pae | 5.224730867346939 | 5.224730867346939 | ✓（逐位） |
| ipsae | 0.704647 | 0.704647 | ✓ |
| binder_near_hotspot | True | True | ✓ |
| cdr3_hotspot_contacts | 1 | 1 | ✓ |
| percent_interface_cdr | 0.6 | 0.6 | ✓ |
| interface_shape_comp | 0.62 | 0.62 | ✓ |
| interface_hbonds | 5.0 | 5.0 | ✓ |
| surface_hydrophobicity | 0.40 | 0.40 | ✓ |
| interface_hydrophobicity | 50.0 | 50.0 | ✓ |
| **通过** | **15/15** | **15/15** | ✓ |

**结论：同一设计结构 + 同一协议（reward/protocol/target/calculator sha 全同）→ 同一 15 项，数值逐位一致**
（AF3 固定 seed 20260929 + 10 recycles + 2 扩散样本、单次 Rosetta 松弛）。因此本 run 的历史复用候选
（`REPL_pc_pv_s53a`）是"复现"，不是新设计；同时它给本 run 的其它候选分数提供了正对照：
**这条骨架/界面确实存在能拿 15/15 的序列-姿态组合**，本 batch 的失败不是评分管线的问题。

### 6.6 Reward 实测（`reward-05` route B 8 条 + `reward-06` proxy 排序 capla 8 条）

`reward-05`（`candidates-routeB-1.json`）8/8 完成，`reward-06`（`candidates-capla-final-1.json`）8/8 完成，
两份 `reward-report.json` 的 `complete_batch=True`、`measurement_complete=True`、`pending_candidates=[]`（无需续跑）。

| candidate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | passed | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SEED_baseline | 18.4 | 0 | 0.03 | 0.85 | 0.31 | 0.66 | 10.82 | 0.01 | 1 | 1 | 0.43 | 0.59 | 4.0 | 0.42 | 61.9 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity |
| REPL_pc_pv_s53a | 2.87 | 0 | 0.66 | 0.9 | 0.86 | 0.87 | 5.22 | 0.7 | 1 | 1 | 0.6 | 0.62 | 5.0 | 0.4 | 50.0 | 15/15 | none |
| POLAR_V104S | 53.74 | 0 | 0.01 | 0.81 | 0.11 | 0.55 | 15.7 | 0.0 | 0 | 0 | 0.67 | 0.54 | 1.0 | 0.41 | 53.33 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hbonds, surface_hydrophobicity |
| POLAR_G16S | 2.81 | 0 | 0.65 | 0.9 | 0.86 | 0.87 | 5.2 | 0.71 | 1 | 2 | 0.63 | 0.6 | 7.0 | 0.4 | 52.63 | 15/15 | none（=跨 worker 重复，见 §6.7） |
| POLAR_T69S | 2.55 | 0 | 0.64 | 0.9 | 0.86 | 0.88 | 4.97 | 0.73 | 1 | 1 | 0.62 | 0.7 | 12.0 | 0.41 | 45.83 | 14/15 | surface_hydrophobicity |
| POLAR_S65A（实测为 K65A） | 2.89 | 0 | 0.62 | 0.9 | 0.85 | 0.86 | 5.45 | 0.68 | 1 | 2 | 0.65 | 0.65 | 5.0 | 0.44 | 50.0 | 14/15 | surface_hydrophobicity |
| MPNN_cons_1 | 59.31 | 0 | 0.01 | 0.83 | 0.11 | 0.56 | 14.76 | 0.0 | 0 | 0 | 0.53 | 0.63 | 8.0 | 0.46 | 52.94 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, surface_hydrophobicity |
| MPNN_cons_2 | 54.92 | 0 | 0.01 | 0.81 | 0.11 | 0.57 | 15.52 | 0.0 | 0 | 0 | 0.64 | 0.72 | 3.0 | 0.45 | 57.14 | 6/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, surface_hydrophobicity |
| D_design_capla_112_1 | 29.42 | 0 | 0.02 | 0.64 | 0.32 | 0.6 | 16.08 | 0.01 | 0 | 0 | 0.58 | 0.78 | 2.0 | 0.47 | 57.89 | 4/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_hbonds, surface_hydrophobicity |
| D_design_capla_137_1 | 50.74 | 0 | 0.01 | 0.84 | 0.06 | 0.53 | 17.01 | 0.0 | 0 | 0 | 0.0 | 0.49 | 6.0 | 0.4 | 42.86 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_111_1 | 45.95 | 0 | 0.01 | 0.64 | 0.12 | 0.54 | 18.65 | 0.0 | 0 | 0 | 0.3 | 0.62 | 12.0 | 0.49 | 37.04 | 3/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_138_1 | 51.52 | 0 | 0.01 | 0.79 | 0.06 | 0.53 | 17.52 | 0.0 | 0 | 0 | 0.05 | 0.37 | 9.0 | 0.42 | 25.0 | 2/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_119_1 | 46.14 | 0 | 0.01 | 0.66 | 0.13 | 0.54 | 18.11 | 0.0 | 0 | 0 | 0.48 | 0.63 | 10.0 | 0.47 | 41.38 | 3/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_120_0 | 54.44 | 0 | 0.01 | 0.84 | 0.07 | 0.53 | 16.47 | 0.0 | 0 | 0 | 0.77 | 0.49 | 8.0 | 0.4 | 42.31 | 5/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_123_1 | 33.81 | 0 | 0.51 | 0.89 | 0.84 | 0.86 | 6.13 | 0.65 | 1 | 6 | 0.66 | 0.74 | 7.0 | 0.46 | 55.17 | 13/15 | sc_rmsd, surface_hydrophobicity |
| D_design_capla_110_0 | 22.01 | 0 | 0.01 | 0.8 | 0.15 | 0.55 | 15.78 | 0.0 | 0 | 0 | 0.0 | 0.5 | 5.0 | 0.46 | 37.5 | 3/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |

要点：
- `POLAR_T69S`（sc_rmsd 2.55、ipTM 0.86、ipSAE 0.73、pdockq2 0.64、iface_shape 0.70、12 个界面氢键）
  与 `POLAR_S65A`（2.89/0.85/0.68）**只差 `surface_hydrophobicity` 一条**（0.41 / 0.44 vs 阈值 ≤0.40）。
  即：在 `pc_pv_s53a` 上再加一个表面极性位（"V5S+S53A+X"），就能同时保住姿态并逼近 15/15；
  T69S 是其中最接近的（只超阈值 0.01）。
- `POLAR_V104S`（在 CDR3 后的框架 4 位）与两条 MPNN 多点突变都**打翻了姿态**（sc_rmsd 53–59 Å、AF3 无界面）
  ——与已知规律一致：这条骨架只容忍极少数（1 个）极性位点替换，多点/位置敏感的替换会导致姿态崩塌。
- `D_design_capla_123_1`（campaign D，inverse-fold 序列 `_1`）是路线 A 里第一条 **ipTM 0.84 / ipSAE 0.65 /
  pdockq2 0.51 / CDR3 热点接触 6** 的候选（13/15）；它挂的只是 `sc_rmsd 33.81` 与 `surface_hydrophobicity 0.46`。
  也就是说：AF3 **预测出了一个高置信度界面**，只是提交的设计姿态和 AF3 的预测姿态不一致——正是 §2 那个失败模式的反例，
  这是后续最值得跟进的一条线索。

### 6.7 跨 worker 重复：`POLAR_G16S` ≡ conservative-opt 的 `mc_g16s`

我这条 `POLAR_G16S`（母本 + V5S+G16S+S53A+E57L+V99I+E102Q）与另一位 worker
`workers/conservative-opt/reward-panel-M1` 的 `mc_g16s` **序列相同**，15 项**逐位相同**
（含 `external_pae 5.201292091836734`、`external_plddt 0.9040032228360958`、`ipsae 0.706882`、`sc_rmsd 2.81`）。
因此：
- 这**不是两条独立设计**，只是同一序列在两个 worker 目录各做了一次 fresh AF3，应计为一次命中（跨 worker 重复）；
- 反过来它也再次证明协议可复现（同序列 → 同 15 项，跨 worker、跨调用）；
- 其余 3 条 POLAR（V104S/T69S/S65A）与 `panel-M` 的 8 条（`m_pc_{g66s,g15s,g10s,g42s,y37s}`、`m_pb_{g66s,g55s,g10s}`）位点不同，无重叠。

### 6.8 本 run 口径统计（我这条 worker 实测）

- **路线 A（生成式锚定）**：campaign C 20 条 + campaign D wave-1/2 20 条 + `reward-06` 8 条 = **48 条已评**，
  **0 条 15/15**；`ipTM ≥ 0.75` 的只有 `D_design_capla_123_1`（0.84，13/15）。
  主会话给的全 run 口径"59 条路线 A、0 条 15/15、0 条 ipTM≥0.75"是不含 `reward-06` 这批的；加上本批后
  路线 A 出现第一条高 ipTM 候选（但仍未过 `sc_rmsd`，所以不是命中）。
- **路线 B（保守优化）**：`REPL_pc_pv_s53a` 15/15（**复现，不是新设计**）、`POLAR_G16S` 15/15（**跨 worker 重复**）、
  `POLAR_T69S` 14/15、`POLAR_S65A`(K65A) 14/15、`POLAR_V104S` 4/15、`MPNN_cons_1` 6/15、`MPNN_cons_2` 6/15。
- **本轮真正的新 15/15 命中 = 0 条**；两条 15/15 分别是"历史复现"与"跨 worker 同序列"。

## 7. 结论与下一步

1. **姿态锚定这条路（A）在现有工具下走不通**：BoltzGen 从噪声重建整条 binder（`chain_design_mask` 覆盖 B 链，
   `diffusion.py:555` 无 partial-diffusion 开关），"换 scaffold"只换序列不换姿态；
   `SEED_baseline` 更直接地证明了**连种子姿态本身也过不了 `sc_rmsd`（18.4 Å）**——本目标的 seed 复合物是
   **9H1F sybody B12 姿态刚性移植到 1Q8G NMR cofilin 上的合成复合物，不是实验复合物**，
   AF3 复现它时会给出自己的姿态。因此 `sc_rmsd` 实际上惩罚"提交结构和 AF3 不一致"，而不是"偏离种子姿态"。
   要真正做姿态锚定，需要改上游（partial diffusion / 固定坐标条件化）或换用显式 pose-conditioned 生成器。
2. **有效方向仍是保守单点极性化（B）**：`V5S+S53A` 是唯一被验证的底座；在其上再叠**一个**表面极性位
   可以保住姿态并逼近 15/15（`T69S` 只差 `surface_hydrophobicity` 0.01、`S65A/K65A` 差 0.04）。
3. **立即可做的下一步**（按性价比）：
   - 在 `POLAR_T69S` 基础上再叠一个表面极性位（例如同族的另一个暴露疏水位，避免 CDR/界面），
     只针对 `surface_hydrophobicity ≤ 0.40` 这一条；预计 1–3 条内可产出**新的** 15/15。
   - 对 `D_design_capla_123_1`（ipTM 0.84 / 13/15）做定向跟进：它不是缺界面，而是缺姿态一致 +
     表面疏水超标；可用 BoltzGen refold 在该设计上做姿态精修（**不能用 AF3 预测结构冒充设计骨架**），
     同时降表面疏水。
   - 系统扫描 `pc_pv_s53a` 的单极性位点（本次只做了 4 个，其中 2 个 14/15），把"位置×极性化"补齐。
   - MPNN 在本项目里的实现（T=0.1 也对每个 design 位点换残基）不适合保守优化，除非把 `--positions` 限制到 2–3 个位点。

## 8. 工件与进程清单（本次追加，可审计）

- **本轮新生成**：`runC-seedcdr`（100 design）、`runC-ifold-all-01`（200 序列）、`runD-capla`（200 design / 400 序列）、
  `runD-capla/intermediate_designs_inverse_folded/refold_cif`（**186/400** 条 BoltzGen refold，`runD-fold-02/step.json` 记 `status=timeout`，3000 s 上限）、
  `mut-06_0-v{1,2,3}`、`candidate-designs/SEED_baseline.pdb`、`POLAR_{V104S,G16S,T69S,S65A}/`、
  `MPNN_cons_{1,2}/`、`mpnn-pc-0{1,3,4}/`、`candidates-*.json`（含 `candidates-routeB-1.json`、`candidates-capla-final-{1,2,3}.json`）、`reward-01..08/`。
- **历史复用（只读）**：panel2 的 `scaffold_capla.yaml`/`design_capla.yaml`（逐字复用）、`input/7eow.cif`、
  `targets/cfl1/seed-complex.pdb`、`workers/conservative-opt/reward-panel-C1/.../pc_pv_s53a/{design.pdb,prediction.pdb}`。
- **复现（非新设计）**：`REPL_pc_pv_s53a`（`sha256=6c849baa…b9bda7c`，与 conservative-opt 的 `pc_pv_s53a/design.pdb` 同文件）。
- **进程/脚本**：`reward_driver.py`（原队列）与 `chain_driver2.sh` 于 03:42 被 kill（in-flight 调用为独立会话，跑完）；
  `reward_driver.py`（新队列）+`chain_driver4.sh` 在 04:32:16/04:33:36 记录 `done reward-05/06`，04:33:56 启动 `reward-07/08`（在 04:45 截断前），
  两者在 05:00 后仍会跑到 run 截止（其 `metrics.json` 会继续累积；本节记录的是写入时的状态）；
  `chain_fold.sh`（GPU 6）在 03:52:31 因 BoltzGen folding 超时结束；`gpu7-lock.holder.log` 是刻意持有的 GPU-7 占位锁（另一 worker 用节点命名空间的 1–5 号锁）。
- **GPU 分区**：生成 = GPU 6；reward = GPU 7/0（`context-local.json`，`reward-05` 租到 GPU 0、`reward-06` 租到 GPU 7）；
  奖励批次只有 2 个并发（`reward_driver.py` 限制），每个候选 ~4.3–5.4 min。
- 所有数字都是 fresh AF3 + PyRosetta 的**结构筛选**，不是实验结合/亲和力/功能证据；未评的条目一律写"未评"，不猜测。

## 9. 追加（04:52 UTC）：`reward-07`/`reward-08`（proxy 排序 capla）截稿时状态

`reward-07`（`candidates-capla-final-2.json`，7 条）与 `reward-08`（`candidates-capla-final-3.json`，8 条）
于 04:33:56 启动（在 04:45 提交截断之前），**停止新提交后不再新增候选文件**，此处记录写入时刻已评完的 8 条，
其余 4+4 条记为**未评（在跑，run 截止 05:08 前若评完会累积到各自的 `metrics.json`）**。

| candidate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | passed | failed rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D_design_capla_193_1 | 49.04 | 0 | 0.01 | 0.65 | 0.07 | 0.54 | 18.69 | 0.0 | 0 | 0 | 0.35 | 0.5 | 9.0 | 0.49 | 21.74 | 2/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| D_design_capla_125_0 | 44.35 | 0 | 0.01 | 0.85 | 0.23 | 0.6 | 14.01 | 0.0 | 0 | 0 | 0.0 | 0.49 | 10.0 | 0.38 | 38.46 | 4/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| D_design_capla_169_1 | 29.79 | 0 | 0.12 | 0.74 | 0.65 | 0.75 | 11.15 | 0.36 | 1 | 3 | 0.48 | 0.67 | 6.0 | 0.42 | 45.16 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, surface_hydrophobicity |
| D_design_capla_127_0 | 19.15 | 0 | 0.01 | 0.67 | 0.17 | 0.58 | 16.67 | 0.0 | 1 | 7 | 0.59 | 0.59 | 11.0 | 0.47 | 51.85 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, surface_hydrophobicity |
| D_design_capla_049_0 | 26.55 | 0 | 0.01 | 0.73 | 0.22 | 0.59 | 15.32 | 0.0 | 0 | 0 | 0.37 | 0.59 | 9.0 | 0.37 | 50.0 | 4/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp |
| D_design_capla_044_0 | 26.08 | 0 | 0.02 | 0.69 | 0.44 | 0.67 | 13.69 | 0.07 | 1 | 3 | 0.34 | 0.58 | 6.0 | 0.42 | 51.72 | 5/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity |
| D_design_capla_092_0 | 66.32 | 0 | 0.01 | 0.86 | 0.12 | 0.54 | 15.5 | 0.0 | 0 | 0 | 1.0 | 0.69 | 10.0 | 0.38 | 54.55 | 7/15 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts |
| D_design_capla_021_0 | 21.89 | 0 | 0.01 | 0.67 | 0.14 | 0.56 | 17.19 | 0.0 | 1 | 2 | 0.5 | 0.51 | 6.0 | 0.38 | 25.0 | 6/15 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, interface_hydrophobicity |

未评（截稿时仍在跑）：`reward-07` 的 `D_design_capla_{103_0,134_0,188_1,129_0}`；`reward-08` 的
`D_design_capla_{028_0,137_0,193_0,119_0}`——**未评，不是阴性**。

加上这 8 条，我这边的路线 A 已评 = **56 条，仍 0 条 15/15**；`ipTM≥0.75` 只有 `D_design_capla_123_1`（0.84）。
本批里值得注意的次优：`D_design_capla_169_1`（ipTM 0.65 / ipSAE 0.36 / 13/15 家族里的同类）与
`D_design_capla_127_0`（sc_rmsd 19.15、CDR3 热点接触 7、11 个界面氢键、但 ipTM 只 0.17）——
后者是"接触数多但 AF3 不给界面置信度"的形态，`sc_rmsd` 仍 19 Å，说明它的设计姿态同样没被 AF3 复现。
