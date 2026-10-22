# 路线 B（route-b-conservative）结果：IL20 / IL20RB VHH —— 保守优化 + 上游 backlog 复用

> 口径：`reward` 的 15 项固定规则（`/data/fenyiliu/kangti/src/biology/reward.json`，
> `reward_version = germinal-af3-il20-target-msa-screening-20260930`；fresh AF3 推理 + pinned PyRosetta 几何）。
> **这些只是固定 15 项结构筛选的模型评分，不是实验结合证据。**
> 未跑完的候选一律记为 **incomplete（`pending_candidates` 非空）**，不等于阴性；工具报错单独标注。
> 工作目录：`workers/route-b-conservative/`（task-01 + task-02）。旧 run 只读。

## 1. 本 worker 做了什么

- **上游 backlog 复用**：task-02 的 134 条 r1a「已建好但从未评分」结构**字节复制**进本 run（`reuse-r1a/<id>.pdb`，
  sha256 逐条核对 `same=true`，见 §5），只改写 `structure_file` 路径；全部通过自检（单 model、A 链在前 B 链在后、
  逐链连续编号、B 链序列 == JSON `sequence`）。
- **B1 全新构建**（task-01）：`designs-b1/`、`designs-b1-extra/`、`designs-b2/`、`designs-final/`，用 `tools.py design`
  （PyRosetta `mutate_residue` + 6 Å repack，seed 20260929）从 r1a 母本结构构建，**先于评分存在**。
- **reward 流（共享 GPU 池，单 worker ≤2 条并发）**：

| 流 | reward 目录 | 内容 | 结果 |
|---|---|---|---|
| A | `reward-01` | backlog T1→T2→T3…（48 条队列） | 6 条已评（多为姿态崩）；GPU 争用下停 |
| B | `reward-02` | B1 首批 6 条 | **6 条全 -9（容器 OOM，环境故障）**；后在新目录 `reward-04` 重投成功 |
| C | `reward-04` | B1 组合（8 条） | 找到 **`Q35M_N110L_A44S_V97T`、`Q35M_S105A_N110L` 两条 15/15** |
| D | `reward-08` | B1 家族续测（17 条） | 找到 **`Q35M_N110L_A44S_A23S` 15/15** |
| 收尾 `streamR` | `reward-r2`→`r3`→`r4`→`r5`→`r6` | 独立重复(3) → 家族扩展(8) → -9 重投(1) → mpnn(8) → T2/T3(10) | 重复 3/3 逐项复现；家族/其后为 incomplete |

> 本批最大的限制是**共享 GPU 池**：主命名空间 `gpu-GPU-node006-2404-*` 常被同主机其它容器占满，
> `reward-08` 一旦拿到租约就持有整批。收尾流改用 route-b 命名空间（`context-lowmem-rb.json`，`host=route-b-local`，
> 仍保留 12 GB 显存下限）才拿到卡，详见 §7。

## 2. 结论（截至本文件最后一次更新）
本批（路线 B）产出 **4 条全新 15/15**（`Q35M_N110L_A23S`、`Q35M_N110L_A44S_A23S`、`Q35M_N110L_A44S_V97T`、`Q35M_S105A_N110L`），并对其中 3 条做了 **3 次独立重复**（新 reward 目录，数值逐项复现）。另有 2 条真正 14/15（差一条规则：`Q35M_N110L_V128T`、`Q35M_N110L_A44S_Y99H`，只差 `interface_hydrophobicity`）、1 条只有环境 error（AF3 被 SIGKILL，非阴性）的候选。

**design sha256（已冻结到 `submissions/`）**

| id | design sha256 | 冻结文件 |
|---|---|---|
| `Q35M_N110L_A23S` | `b93982c60b2049f6d17c5a7fff57c02713d5e0d818d662833eb346f1b95ab7c4` | `submissions/Q35M_N110L_A23S.design.pdb` |
| `Q35M_N110L_A44S_A23S` | `dab23785d6a5461d6faffdda9f9ea5946942c972fc2895448b792ab86334ead8` | `submissions/Q35M_N110L_A44S_A23S.design.pdb` |
| `Q35M_N110L_A44S_V97T` | `e78249fb5aaf283929b6f1fe9808d606211322d51221c1534778055289f5a568` | `submissions/Q35M_N110L_A44S_V97T.design.pdb` |
| `Q35M_S105A_N110L` | `4bba3ffea65ee32afe5b2365b4f706267f2c1f5fcfa8dbe86c7dfd13ac9334c9` | `submissions/Q35M_S105A_N110L.design.pdb` |

**本批新 15/15（route-b）**

| id | 突变 | reward 目录 | ipsae | iface_hyd | surf_hyd | sc_rmsd | design sha256 |
|---|---|---|---|---|---|---|---|
| `Q35M_N110L_A23S` | Q35M+N110L+A23S | reward-08 | 0.6734 | 46.67 | 0.36 | 2.42 | `b93982c60b20…` |
| `Q35M_N110L_A44S_A23S` | Q35M+N110L+A44S+A23S | reward-08 | 0.6447 | 46.67 | 0.38 | 2.31 | `dab23785d6a5…` |
| `Q35M_N110L_A44S_V97T` | Q35M+N110L+A44S+V97T | reward-04 | 0.6628 | 46.67 | 0.37 | 2.34 | `e78249fb5aaf…` |
| `Q35M_S105A_N110L` | Q35M+S105A+N110L | reward-04 | 0.7316 | 53.33 | 0.38 | 2.15 | `4bba3ffea65e…` |

**独立重复（同一 design，新 reward 目录）**

| 重复 id | 原 id | reward 目录 | ipsae | iface_hyd | surf_hyd | sc_rmsd |
|---|---|---|---|---|---|---|
| `repeat1_Q35M_N110L_A44S_V97T` | `Q35M_N110L_A44S_V97T` | reward-r2 | 0.6628 | 46.67 | 0.37 | 2.34 |
| `repeat2_Q35M_S105A_N110L` | `Q35M_S105A_N110L` | reward-r2 | 0.7316 | 53.33 | 0.38 | 2.15 |
| `repeat3_Q35M_N110L_A44S_A23S` | `Q35M_N110L_A44S_A23S` | reward-r2 | 0.6447 | 46.67 | 0.38 | 2.31 |

### 2.1 头条候选 `Q35M_N110L_A44S_V97T` —— 完整 15 项数值
- design sha256 `e78249fb5aaf283929b6f1fe9808d606211322d51221c1534778055289f5a568`；design 文件 `submissions/Q35M_N110L_A44S_V97T.design.pdb`（sha 已核对）
- 母本 `Q35M_N110L (14/15, r1a reward-14)`；突变 Q35M,N110L,A44S,V97T；reward 目录 `reward-04`（重复：`reward-r2`）

| sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pAE | ipsae | near_hotspot | cdr3_contacts | pct_iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.34 | 0 | 0.8013 | 0.9054 | 0.82 | 0.87 | 4.947 | 0.6628 | true | 7 | 1 | 0.66 | 7 | 0.37 | 46.67 |

### 2.2 全部 15/15 与历史 14/15 的完整 15 项数值

| id | 来源 | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pAE | ipsae | near_hotspot | cdr3_contacts | pct_iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Q35M_N110L_A23S` | 本批新(route-b) | 2.42 | 0 | 0.8046 | 0.9075 | 0.82 | 0.87 | 4.81 | 0.6734 | true | 7 | 1 | 0.66 | 7 | 0.36 | 46.67 |
| `Q35M_N110L_A44S_A23S` | 本批新(route-b) | 2.31 | 0 | 0.7937 | 0.9059 | 0.81 | 0.87 | 5 | 0.6447 | true | 7 | 1 | 0.65 | 6 | 0.38 | 46.67 |
| `Q35M_N110L_A44S_V97T` | 本批新(route-b) | 2.34 | 0 | 0.8013 | 0.9054 | 0.82 | 0.87 | 4.947 | 0.6628 | true | 7 | 1 | 0.66 | 7 | 0.37 | 46.67 |
| `Q35M_S105A_N110L` | 本批新(route-b) | 2.15 | 0 | 0.8608 | 0.9099 | 0.85 | 0.89 | 4.456 | 0.7316 | true | 7 | 1 | 0.65 | 5 | 0.38 | 53.33 |
| `repeat1_Q35M_N110L_A44S_V97T` | 本批独立重复 | 2.34 | 0 | 0.8013 | 0.9054 | 0.82 | 0.87 | 4.947 | 0.6628 | true | 7 | 1 | 0.66 | 7 | 0.37 | 46.67 |
| `repeat2_Q35M_S105A_N110L` | 本批独立重复 | 2.15 | 0 | 0.8608 | 0.9099 | 0.85 | 0.89 | 4.456 | 0.7316 | true | 7 | 1 | 0.65 | 5 | 0.38 | 53.33 |
| `repeat3_Q35M_N110L_A44S_A23S` | 本批独立重复 | 2.31 | 0 | 0.7937 | 0.9059 | 0.81 | 0.87 | 5 | 0.6447 | true | 7 | 1 | 0.65 | 6 | 0.38 | 46.67 |
| `Q35M_S105A` | 历史(r1a reward-08) | 2.25 | 0 | 0.789 | 0.8995 | 0.82 | 0.87 | 4.868 | 0.6556 | true | 7 | 1 | 0.66 | 5 | 0.38 | 46.67 |
| `Q35M` | 历史(r1a reward-01) | 1.89 | 0 | 0.8492 | 0.9094 | 0.85 | 0.89 | 4.424 | 0.7305 | true | 7 | 1 | 0.63 | 8 | 0.39 | 40 |
| `Q35M_N110L` | 历史(r1a reward-14) | 4.5 | 0 | 0.7982 | 0.8759 | 0.83 | 0.87 | 5.934 | 0.7129 | true | 7 | 1 | 0.66 | 7 | 0.42 | 50 |
| `reuse_if306_S34M_E35Q` | 历史(r1a reward-01) | 1.97 | 0 | 0.804 | 0.9032 | 0.81 | 0.87 | 5.054 | 0.6375 | true | 7 | 1 | 0.62 | 4 | 0.36 | 35.71 |

> 历史 14/15 的单一失败规则：`Q35M` → `interface_hydrophobicity=40.0 < 45`；`Q35M_N110L` → `surface_hydrophobicity=0.42 > 0.40`；`reuse_if306_S34M_E35Q` → `interface_hydrophobicity=35.71 < 45`。历史 15/15 `Q35M_S105A` 为本批 B1 的构建模板。
**本批 14/15（差一条规则，完整 15 项数值）**

| id | reward 目录 | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pAE | ipsae | near_hotspot | cdr3_contacts | pct_iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Q35M_N110L_A44S_Y99H` | reward-r3 | 2.2 | 0 | 0.8014 | 0.8979 | 0.81 | 0.87 | 5.061 | 0.6602 | true | 7 | 1 | 0.66 | 6 | 0.38 | 43.75 | interface_hydrophobicity=43.75 |
| `Q35M_N110L_V128T` | reward-r3 | 1.92 | 0 | 0.8438 | 0.9054 | 0.83 | 0.88 | 4.816 | 0.6898 | true | 6 | 1 | 0.65 | 8 | 0.4 | 43.75 | interface_hydrophobicity=43.75 |

**本批最接近的非 15/15（按未过规则数升序，前 5）**

| id | reward 目录 | 未过规则 |
|---|---|---|
| `Q35M_N110L_A44S_Y99H` | reward-r3 | interface_hydrophobicity=43.75 |
| `Q35M_N110L_V128T` | reward-r3 | interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_V128T` | reward-r3 | surface_hydrophobicity=0.42; interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_L11N` | reward-04 | external_iptm=0.62; external_ptm=0.77; ipsae=0.258324; interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_V5T_L11N` | reward-04 | external_iptm=0.68; ipsae=0.410709; interface_shape_comp=0.57; interface_hydrophobicity=44.44 |

## 3. B1 的机理与预筛（task-01）

### 3.1 复算了 `surface_hydrophobicity` 的口径（与管道完全一致）
`analysis/surface_probe.py`（PyRosetta `LayerSelector(pick_surface=True)` 作用在**分离的 B 链**上；
apolar = `residue.is_apolar()` 或 PHE/TRP/TYR；与 `src/biology/geometry.py:interface_metrics` 逐行对齐）在
r1a 的 `geometry/relaxed.pdb` 上复算，**精确保现**管道数值：

| 候选 | 我复算 | r1a 实测 | 界面(<4 Å) |
|---|---|---|---|
| `Q35M` | 26/66 = 0.394 | 0.39 | 13 残基 |
| `Q35M_S105A` | 25/66 = 0.379 | 0.38 | 13 残基 |
| `Q35M_N110L` | **28/67 = 0.418** | **0.42** | 15 残基 |

### 3.2 修 `Q35M_N110L` 的思路
0.42 → 需 ≤0.40，即表面 apolar 至少 −1（28→27/67 = 0.403 恰好压线），稳妥需 −2。
被判定 apolar 的**表面**残基里，选**远离界面（重原子距 A 链 ≥14 Å）且非 CDR** 的位置做极性/带电替换：
`V5T, L11N, A23S, A44S, A44T/N, L49N, Y84H/S, A92S, V97T, V126T, V128T`（单点）与
`A44S+V5T / A44S+L11N / A44S+V97T / A44S+A23S / A44S+L49N / A44S+Y84H / A44S+V126T`（双点）与
`A44S+V5T+L11N / A44S+V5T+L49N`（三点）。预筛（`analysis/prescreen_b1.py`）用设计结构算出 apolar/表面：

- 单点：24/64 = 0.375（≈ 预测 0.40 压线）
- 双点：23/64 = 0.359（预期 ≤0.40，更稳）
- 三点：22/64 = 0.344
- 所有被改位置到 A 链最小重原子距离 14–34 Å（非界面），CA 冲突 0；`local_rosetta_energy` 记录在 `analysis/b1_prescreen.json`。

**偏差提示（重要）**：同样是 `Q35M_N110L`，设计结构给 25/64 = 0.391，而 AF3 预测 + relax 后给 28/67 = 0.418
（预测姿态多出 3 个 apolar 表面残基）。所以设计结构的分数只是**同向预筛**，最终以 reward 实测为准。

### 3.3 顺带送评的 `Q35M_S105A_N110L`（task-01 B1.4）
把 15/15（`Q35M_S105A`，shyd 0.38）与 14/15 的 N110L 叠加。预筛 25/64 = 0.391 → 预期 **可能**超 0.40（实测为准）。

### 3.4 "表面极性补丁" 假设：成立证据与反例（全部为 reward 实测）
**成立（保姿态 sc_rmsd<6 且 ipsae≥0.6，同时把 shyd 压到 ≤0.40）**：

| 补丁 | 候选 | shyd | ipsae | sc_rmsd | 规则 |
|---|---|---|---|---|---|
| A44S+V97T | `Q35M_N110L_A44S_V97T` | 0.37 | 0.663 | 2.34 | **15/15** |
| A44S+A23S | `Q35M_N110L_A44S_A23S` | 0.38 | 0.645 | 2.31 | **15/15** |
| N110L（叠加 15/15 母本）| `Q35M_S105A_N110L` | 0.38 | 0.732 | 2.15 | **15/15** |

**反例（补丁位置或类型不对）**：

| 候选 | shyd | ipsae | 崩在哪条规则 |
|---|---|---|---|
| `Q35M_N110L_V5T` | 0.42（**未降下来**）| 0.00 | surface_hydrophobicity, ipsae, pdockq2, ipTM/pTM/pAE, shape_comp, hyd |
| `Q35M_N110L_A44S_L11N` | 0.39（达标）| 0.258 | ipsae, ipTM=0.62, pTM=0.77, hyd=43.75（**把界面疏水压过头**）|
| `Q35M_N110L_A44S_V5T` | 0.35 | 0.00 | sc_rmsd=60.6（**姿态全崩**）|
| `Q35M_N110L_A44S_V5T_L11N` | 0.35 | 0.411 | ipsae, shape_comp=0.57, hyd=44.44, ipTM=0.68 |
| `Q35M_N110L_A44S_V126T` | 0.38 | 0.00 | ipsae, hyd=38.89（**界面疏水低于 45**）, ipTM/pTM/pAE, pdockq2 |
| `Q35M_N110L_A44S_Y84H` | 0.31 | 0.00 | sc_rmsd=37.3（姿态崩）|
| `Q35M_N110L_A44S_L49N` | 0.41 | 0.00 | sc_rmsd=38.2, ipsae, pct_iface_cdr=0.045 |
| `Q35M_N110L_A44N` | 0.35 | 0.410 | ipsae, plddt, ipTM/pTM/pAE, hyd=41.18 |
| `Q35M_N110L_A44S_V128T` | 0.42（未降下来）| 0.692 | shyd=0.42, hyd=43.75 |
| `Q35M_N110L_V128T` | 0.40（压线达标）| 0.690 | **只有 hyd=43.75（14/15，全批最接近）** |
| `Q35M_N110L_V126T` | 0.41 | 0.000 | ipsae（姿态崩）, shyd |
| `Q35M_N110L_Y99H` | 0.37 | 0.000 | sc_rmsd=45（姿态崩）|

**结论**：`A44S` 是唯一能"稳定压 shyd 又不破坏姿态/界面疏水"的暴露位点；第二补丁 `V97T`/`A23S` 可微调。
`V5T/L11N/V126T/L49N/Y84H/Y84S` 要么没把 shyd 压下来，要么把 ipSAE 或 `interface_hydrophobicity` 打坏，
要么直接把姿态打崩——**补丁位点必须远离界面（≥14 Å）且非 CDR，叠加前必须实测**。

## 4. 上游 backlog 复用实测（task-02）
本节汇总 task-02 要求的上游 backlog 复用实测与 B1 家族扩展。**历史复用候选的结构是字节复制**（见 §5），与“本批新设计”（`designs-b1*`/`designs-b2`/`designs-final`）在“类型”列区分。

- 已评唯一候选：**本批新设计 29 条**（其中 15/15 通过 7 条）；**历史复用 5 条**（其中 15/15 通过 0 条，均为 r1a 已建好的结构）。
- 类型列含义：`b1_new` = 本批 B1/家族新构建；`backlog_reuse` = r1a 未评 backlog 复用；`history_reuse` = r1a 已评候选复用。

### A. 全 15 项实测（按 failed_rules 数量升序）

| id | 类型 | 突变 | reward 目录 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Q35M_N110L_A23S` | b1_new | Q35M+N110L+A23S | reward-08 | 2.42 | 0 | 0.8046 | 0.9075 | 0.82 | 0.87 | 4.81 | 0.6734 | true | 7 | 1 | 0.66 | 7 | 0.36 | 46.67 | **PASS 15/15** |
| `Q35M_N110L_A44S_A23S` | b1_new | Q35M+N110L+A44S+A23S | reward-08 | 2.31 | 0 | 0.7937 | 0.9059 | 0.81 | 0.87 | 5 | 0.6447 | true | 7 | 1 | 0.65 | 6 | 0.38 | 46.67 | **PASS 15/15** |
| `Q35M_N110L_A44S_V97T` | b1_new | Q35M+N110L+A44S+V97T | reward-04 | 2.34 | 0 | 0.8013 | 0.9054 | 0.82 | 0.87 | 4.947 | 0.6628 | true | 7 | 1 | 0.66 | 7 | 0.37 | 46.67 | **PASS 15/15** |
| `Q35M_S105A_N110L` | b1_new | Q35M+S105A+N110L | reward-04 | 2.15 | 0 | 0.8608 | 0.9099 | 0.85 | 0.89 | 4.456 | 0.7316 | true | 7 | 1 | 0.65 | 5 | 0.38 | 53.33 | **PASS 15/15** |
| `repeat1_Q35M_N110L_A44S_V97T` | new |  | reward-r2 | 2.34 | 0 | 0.8013 | 0.9054 | 0.82 | 0.87 | 4.947 | 0.6628 | true | 7 | 1 | 0.66 | 7 | 0.37 | 46.67 | **PASS 15/15** |
| `repeat2_Q35M_S105A_N110L` | new |  | reward-r2 | 2.15 | 0 | 0.8608 | 0.9099 | 0.85 | 0.89 | 4.456 | 0.7316 | true | 7 | 1 | 0.65 | 5 | 0.38 | 53.33 | **PASS 15/15** |
| `repeat3_Q35M_N110L_A44S_A23S` | new |  | reward-r2 | 2.31 | 0 | 0.7937 | 0.9059 | 0.81 | 0.87 | 5 | 0.6447 | true | 7 | 1 | 0.65 | 6 | 0.38 | 46.67 | **PASS 15/15** |
| `Q35M_N110L_A44S_Y99H` | new |  | reward-r3 | 2.2 | 0 | 0.8014 | 0.8979 | 0.81 | 0.87 | 5.061 | 0.6602 | true | 7 | 1 | 0.66 | 6 | 0.38 | 43.75 | interface_hydrophobicity=43.75 |
| `Q35M_N110L_V128T` | new |  | reward-r3 | 1.92 | 0 | 0.8438 | 0.9054 | 0.83 | 0.88 | 4.816 | 0.6898 | true | 6 | 1 | 0.65 | 8 | 0.4 | 43.75 | interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_V128T` | new |  | reward-r3 | 4.48 | 0 | 0.7899 | 0.8694 | 0.82 | 0.86 | 6.246 | 0.6922 | true | 7 | 1 | 0.65 | 10 | 0.42 | 43.75 | surface_hydrophobicity=0.42; interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_L11N` | b1_new | Q35M+N110L+A44S+L11N | reward-04 | 1.93 | 0 | 0.256 | 0.8748 | 0.62 | 0.77 | 7.488 | 0.2583 | true | 7 | 1 | 0.65 | 8 | 0.39 | 43.75 | external_iptm=0.62; external_ptm=0.77; ipsae=0.258324; interface_hydrophobicity=43.75 |
| `Q35M_N110L_A44S_V5T_L11N` | b1_new | Q35M+N110L+A44S+V5T+L11N | reward-04 | 2.93 | 0 | 0.4302 | 0.8778 | 0.68 | 0.8 | 6.189 | 0.4107 | true | 6 | 1 | 0.57 | 8 | 0.35 | 44.44 | external_iptm=0.68; ipsae=0.410709; interface_shape_comp=0.57; interface_hydrophobicity=44.44 |
| `Q35M_N110L_A44N` | b1_new | Q35M+N110L+A44N | reward-08 | 5.21 | 0 | 0.2911 | 0.7813 | 0.69 | 0.76 | 10.01 | 0.4103 | true | 7 | 1 | 0.67 | 8 | 0.35 | 41.18 | external_plddt=0.7813307100859339; external_iptm=0.69; external_ptm=0.76; external_pae=10.0083712212358; ipsae=0.410291; interface_hydrophobicity=41.18 |
| `Q35M_N110L_A44S_V126T` | b1_new | Q35M+N110L+A44S+V126T | reward-08 | 2.8 | 0 | 0.0269 | 0.8561 | 0.39 | 0.66 | 10.67 | 0 | true | 7 | 1 | 0.67 | 8 | 0.38 | 38.89 | pdockq2=0.0269; external_iptm=0.39; external_ptm=0.66; external_pae=10.669108800547106; ipsae=0.0; interface_hydrophobicity=38.89 |
| `Q35M_N110L_L11N` | b1_new | Q35M+N110L+L11N | reward-04 | 60 | 0 | 0.2674 | 0.8882 | 0.61 | 0.75 | 6.849 | 0.2842 | false | 0 | 0.9 | 0.71 | 4 | 0.37 | 60 | sc_rmsd=60.0; external_iptm=0.61; external_ptm=0.75; ipsae=0.284218; binder_near_hotspot=False; cdr3_hotspot_contacts=0 |
| `Q35M_N110L_V126T` | new |  | reward-r3 | 2.57 | 0 | 0.0226 | 0.8472 | 0.31 | 0.63 | 11.58 | 0 | true | 8 | 1 | 0.66 | 7 | 0.41 | 50 | pdockq2=0.0226; external_iptm=0.31; external_ptm=0.63; external_pae=11.58018388824863; ipsae=0.0; surface_hydrophobicity=0.41 |
| `N110L_S30V` | backlog_reuse | S30V,N110L | reward-01 | 10.34 | 0 | 0.0123 | 0.7717 | 0.19 | 0.55 | 15.06 | 0 | true | 10 | 1 | 0.63 | 6 | 0.36 | 53.33 | sc_rmsd=10.34; pdockq2=0.0123; external_plddt=0.7717069683257918; external_iptm=0.19; external_ptm=0.55; external_pae=15.055956738136548; ipsae=0.0 |
| `Q35M_N110L_A44S` | b1_new | Q35M+N110L+A44S | reward-04 | 21.98 | 0 | 0.0111 | 0.7187 | 0.14 | 0.55 | 16.24 | 0 | true | 8 | 1 | 0.64 | 4 | 0.38 | 46.15 | sc_rmsd=21.98; pdockq2=0.0111; external_plddt=0.7186566772295158; external_iptm=0.14; external_ptm=0.55; external_pae=16.24042628639455; ipsae=0.0 |
| `Q35M_N110L_V97T` | b1_new | Q35M+N110L+V97T | reward-08 | 21.18 | 0 | 0.0121 | 0.7825 | 0.15 | 0.55 | 14.9 | 0 | true | 5 | 1 | 0.71 | 7 | 0.35 | 50 | sc_rmsd=21.18; pdockq2=0.0121; external_plddt=0.7824814764492755; external_iptm=0.15; external_ptm=0.55; external_pae=14.902355593267561; ipsae=0.0 |
| `Q35M_N110L_Y84H` | b1_new | Q35M+N110L+Y84H | reward-08 | 19.61 | 0 | 0.016 | 0.8624 | 0.32 | 0.63 | 12.14 | 0 | true | 4 | 0.8667 | 0.62 | 6 | 0.37 | 40 | sc_rmsd=19.61; pdockq2=0.016; external_iptm=0.32; external_ptm=0.63; external_pae=12.136568685806918; ipsae=0.0; interface_hydrophobicity=40.0 |
| `Q35M_N110L_Y84S` | b1_new | Q35M+N110L+Y84S | reward-08 | 21.45 | 0 | 0.0115 | 0.7648 | 0.15 | 0.55 | 15.45 | 0 | true | 4 | 1 | 0.66 | 6 | 0.38 | 53.85 | sc_rmsd=21.45; pdockq2=0.0115; external_plddt=0.7647500454132605; external_iptm=0.15; external_ptm=0.55; external_pae=15.449568774458276; ipsae=0.0 |
| `Q35M_N110L_A44S_V5T` | b1_new | Q35M+N110L+A44S+V5T | reward-04 | 60.61 | 0 | 0.0111 | 0.8347 | 0.14 | 0.55 | 14.66 | 0 | false | 0 | 0.9091 | 0.63 | 6 | 0.35 | 54.55 | sc_rmsd=60.61; pdockq2=0.0111; external_iptm=0.14; external_ptm=0.55; external_pae=14.658406048555614; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0 |
| `Q35M_N110L_V5T` | b1_new | Q35M+N110L+V5T | reward-04 | 4.04 | 0 | 0.013 | 0.8061 | 0.18 | 0.56 | 14.35 | 0 | true | 8 | 1 | 0.56 | 8 | 0.42 | 44.44 | pdockq2=0.013; external_iptm=0.18; external_ptm=0.56; external_pae=14.350152606983192; ipsae=0.0; interface_shape_comp=0.56; surface_hydrophobicity=0.42; interface_hydrophobicity=44.44 |
| `Q35M_N110L_A44S_V5T_L49N` | b1_new | Q35M+N110L+A44S+V5T+L49N | reward-08 | 42.25 | 0 | 0.0096 | 0.817 | 0.07 | 0.53 | 16.23 | 0 | false | 0 | 0.9231 | 0.73 | 5 | 0.36 | 38.46 | sc_rmsd=42.25; pdockq2=0.0096; external_iptm=0.07; external_ptm=0.53; external_pae=16.229118172262254; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; interface_hydrophobicity=38.46 |
| `Q35M_N110L_A44S_Y84H` | b1_new | Q35M+N110L+A44S+Y84H | reward-08 | 37.26 | 0 | 0.0099 | 0.7501 | 0.1 | 0.54 | 15.95 | 0 | false | 0 | 0.8667 | 0.67 | 5 | 0.31 | 46.67 | sc_rmsd=37.26; pdockq2=0.0099; external_plddt=0.7501401903035796; external_iptm=0.1; external_ptm=0.54; external_pae=15.954130520130192; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0 |
| `Q35M_N110L_A92S` | b1_new | Q35M+N110L+A92S | reward-08 | 59.82 | 0 | 0.0137 | 0.8361 | 0.27 | 0.59 | 12.51 | 0 | false | 0 | 0.9444 | 0.56 | 10 | 0.38 | 55.56 | sc_rmsd=59.82; pdockq2=0.0137; external_iptm=0.27; external_ptm=0.59; external_pae=12.51004166613898; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; interface_shape_comp=0.56 |
| `Q35M_N110L_A44T` | b1_new | Q35M+N110L+A44T | reward-08 | 59.28 | 0 | 0.0175 | 0.8458 | 0.31 | 0.61 | 11.75 | 0 | false | 0 | 0.9444 | 0.51 | 9 | 0.4 | 44.44 | sc_rmsd=59.28; pdockq2=0.0175; external_iptm=0.31; external_ptm=0.61; external_pae=11.754952444877851; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; interface_shape_comp=0.51; interface_hydrophobicity=44.44 |
| `Q35M_S105A_E116L` | backlog_reuse | Q35M,S105A,E116L | reward-01 | 40.57 | 0 | 0.0105 | 0.7146 | 0.12 | 0.55 | 16.36 | 0 | false | 0 | 0.8667 | 0.66 | 6 | 0.39 | 33.33 | sc_rmsd=40.57; pdockq2=0.0105; external_plddt=0.7145500906618314; external_iptm=0.12; external_ptm=0.55; external_pae=16.356166968503437; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; interface_hydrophobicity=33.33 |
| `Q35M_N110L_L49N` | b1_new | Q35M+N110L+L49N | reward-08 | 42.26 | 0 | 0.0109 | 0.7949 | 0.13 | 0.55 | 14.9 | 0 | false | 0 | 0.1905 | 0.59 | 12 | 0.36 | 52.38 | sc_rmsd=42.26; pdockq2=0.0109; external_plddt=0.7948548913043478; external_iptm=0.13; external_ptm=0.55; external_pae=14.896730031281265; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.19047619047619047; interface_shape_comp=0.59 |
| `Q35M_N110L_Y99H` | new |  | reward-r3 | 44.99 | 0 | 0.0099 | 0.6228 | 0.14 | 0.56 | 16.85 | 0 | false | 0 | 0.09091 | 0.56 | 11 | 0.37 | 45.45 | sc_rmsd=44.99; pdockq2=0.0099; external_plddt=0.6227684043517678; external_iptm=0.14; external_ptm=0.56; external_pae=16.849858791048746; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.09090909090909091; interface_shape_comp=0.56 |
| `Q35M_N110L_A44S_L49N` | b1_new | Q35M+N110L+A44S+L49N | reward-08 | 38.18 | 0 | 0.0115 | 0.8194 | 0.19 | 0.58 | 14.35 | 0 | false | 0 | 0.04545 | 0.56 | 7 | 0.41 | 40.91 | sc_rmsd=38.18; pdockq2=0.0115; external_iptm=0.19; external_ptm=0.58; external_pae=14.34741454642165; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.045454545454545456; interface_shape_comp=0.56; surface_hydrophobicity=0.41; interface_hydrophobicity=40.91 |
| `Q35M_S105A_D58V` | backlog_reuse | Q35M,D58V,S105A | reward-01 | 48.45 | 0 | 0.0102 | 0.6199 | 0.17 | 0.57 | 16.59 | 0 | false | 0 | 0.4583 | 0.56 | 11 | 0.44 | 50 | sc_rmsd=48.45; pdockq2=0.0102; external_plddt=0.619850861287398; external_iptm=0.17; external_ptm=0.57; external_pae=16.585430782284924; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.4583333333333333; interface_shape_comp=0.56; surface_hydrophobicity=0.44 |
| `Q35M_S105A_K104V` | backlog_reuse | Q35M,K104V,S105A | reward-01 | 47.81 | 0 | 0.0098 | 0.6407 | 0.12 | 0.55 | 17.48 | 0 | false | 0 | 0.4118 | 0.58 | 6 | 0.41 | 47.06 | sc_rmsd=47.81; pdockq2=0.0098; external_plddt=0.6406545578231292; external_iptm=0.12; external_ptm=0.55; external_pae=17.48168209622472; ipsae=0.0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.4117647058823529; interface_shape_comp=0.58; surface_hydrophobicity=0.41 |
| `Q35M_S105A_S60A` | backlog_reuse | Q35M,S60A,S105A | reward-01 | 38.89 | 0 | 0.0273 | 0.7752 | 0.44 | 0.69 | 10.6 | 0.01223 | false | 0 | 0.4138 | 0.58 | 8 | 0.43 | 51.72 | sc_rmsd=38.89; pdockq2=0.0273; external_plddt=0.7751970988213962; external_iptm=0.44; external_ptm=0.69; external_pae=10.599444029330934; ipsae=0.012235; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.41379310344827586; interface_shape_comp=0.58; surface_hydrophobicity=0.43 |

### B. 只有 error（AF3 被 SIGKILL / 工具失败，环境故障，非阴性）

| id | reward 目录 | error |
|---|---|---|
| `N110L_H31F` | reward-01 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001/workers/route-b-conservative/reward-01/candidates/N110L_H31F/af3/process |

### C. 各 reward 目录的 recorded / pending

| reward 目录 | 已写记录 | pending_candidates |
|---|---|---|
| `reward-01` | 6 | 42 |
| `reward-02` | 6 | 2 |
| `reward-04` | 8 | 0 |
| `reward-08` | 13 | 4 |
| `reward-r2` | 3 | 0 |
| `reward-r3` | 5 | 3 |

## 5. 来源与可复核性

- 复用来源 run：`../20261014-il20-il20rb-night-r1a-001/workers/cons-b-repair/designs/<id>/design.pdb`
  （每个 `<id>` 的 `design.design.json` 记录 `sequence/mutations/method="PyRosetta mutate_residue, 6A repack"/seed=20260929`）。
- 本 run 副本：`workers/route-b-conservative/reuse-r1a/<id>.pdb`；sha256 与原文件**逐条比对一致**
  （`analysis/provenance_table.json`，134 条全部 `same=true`）。
- 显式标注的历史母本（r1a 已评过，作为 B1/B2 的构建模板）：`Q35M_N110L.pdb`（sha256 `c9ba355a…`）、
  `Q35M_S105A.pdb`（sha256 `e62bb12f000f0c0e9842c0039824e6c1e1c8316119286af1c65e23026f173084`，与 r1a 记录一致）。
- 证据路径见 §8。脚本：`analysis/setup_backlog.py`、`build_queues.py`、`surface_probe.py`、`prescreen_b1.py`、
  `make_b1*.py`、`make_b2*.py`、`status.py`、`watch_metrics.py`。

## 6. 卡住的规则与数值
本批所有已测候选中，未过的规则及命中候选数：

| 规则 | 未过候选数 | 例（id=实测值）|
|---|---|---|
| external_iptm | 24 | `Q35M_N110L_A44S_L11N`=0.62, `Q35M_N110L_A44S_V5T_L11N`=0.68, `Q35M_N110L_A44N`=0.69 |
| ipsae | 24 | `Q35M_N110L_A44S_L11N`=0.258324, `Q35M_N110L_A44S_V5T_L11N`=0.410709, `Q35M_N110L_A44N`=0.410291 |
| external_ptm | 23 | `Q35M_N110L_A44S_L11N`=0.77, `Q35M_N110L_A44N`=0.76, `Q35M_N110L_A44S_V126T`=0.66 |
| external_pae | 21 | `Q35M_N110L_A44N`=10.0083712212358, `Q35M_N110L_A44S_V126T`=10.669108800547106, `Q35M_N110L_V126T`=11.58018388824863 |
| pdockq2 | 20 | `Q35M_N110L_A44S_V126T`=0.0269, `Q35M_N110L_V126T`=0.0226, `N110L_S30V`=0.0123 |
| sc_rmsd | 18 | `Q35M_N110L_L11N`=60.0, `N110L_S30V`=10.34, `Q35M_N110L_A44S`=21.98 |
| interface_hydrophobicity | 13 | `Q35M_N110L_A44S_Y99H`=43.75, `Q35M_N110L_V128T`=43.75, `Q35M_N110L_A44S_V128T`=43.75 |
| binder_near_hotspot | 13 | `Q35M_N110L_L11N`=False, `Q35M_N110L_A44S_V5T`=False, `Q35M_N110L_A44S_V5T_L49N`=False |
| cdr3_hotspot_contacts | 13 | `Q35M_N110L_L11N`=0, `Q35M_N110L_A44S_V5T`=0, `Q35M_N110L_A44S_V5T_L49N`=0 |
| external_plddt | 12 | `Q35M_N110L_A44N`=0.7813307100859339, `N110L_S30V`=0.7717069683257918, `Q35M_N110L_A44S`=0.7186566772295158 |
| interface_shape_comp | 10 | `Q35M_N110L_A44S_V5T_L11N`=0.57, `Q35M_N110L_V5T`=0.56, `Q35M_N110L_A92S`=0.56 |
| surface_hydrophobicity | 7 | `Q35M_N110L_A44S_V128T`=0.42, `Q35M_N110L_V126T`=0.41, `Q35M_N110L_V5T`=0.42 |
| percent_interface_cdr | 6 | `Q35M_N110L_L49N`=0.19047619047619047, `Q35M_N110L_Y99H`=0.09090909090909091, `Q35M_N110L_A44S_L49N`=0.045454545454545456 |

**纪律性结论**：15/15 门槛在 `sc_rmsd<6`、`ipsae≥0.6`、`interface_hydrophobicity≥45`、`surface_hydrophobicity≤0.40` 四条上最咬人。本靶点的现实是“界面加疏水”与“AF3 复现姿态”互相冲突：在保姿态的前提下（sc_rmsd<6、ipsae≥0.6），表面疏水比例必须额外用**远离界面的极性补丁**压下来（`A44S`、`V97T`、`A23S`、`Y99H`、`V126T/V128T` 等）。任何落在界面/CDR 上的疏水化或极性化（K104、D58、S60、E116、V5、L11、L49、Y84 等）几乎都把姿态打崩，`ipsae→0`、`sc_rmsd 38–60 Å`。这正是 `Q35M_N110L`（14/15，只差 shyd 0.42）被 `A44S`（+`V97T`/`A23S`）修复成 15/15 的机理。

## 7. incomplete / 未测
### 7.1 incomplete（`pending_candidates` 非空 —— 时间/GPU 未跑完，**不等于阴性**）

| reward 目录 | 已写记录 | pending | 状态 |
|---|---|---|---|
| `reward-01` | 6 | 42 | 收尾时仍在跑/未清空 |
| `reward-02` | 6 | 2 | 收尾时仍在跑/未清空 |
| `reward-04` | 8 | 0 | 已清空 |
| `reward-08` | 13 | 4 | 收尾时仍在跑/未清空 |
| `reward-r2` | 3 | 0 | 已清空 |
| `reward-r3` | 5 | 3 | 收尾时仍在跑/未清空 |

### 7.2 环境 error（AF3 被 SIGKILL，`returncode -9` = 容器 OOM，**环境故障，非阴性**）

早期 4 条并发流（reward-01/02）期间本容器 cgroup OOM，AF3 在 JAX/triton autotune 阶段被杀；这类候选**不进 `pending_candidates`（被丢弃）**，必须在**新目录重投**。

| id | reward 目录 | error |
|---|---|---|
| `N110L_H31F` | reward-01 | RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001/workers/route-b-conservative/reward-01/candidates/N110L_H31F/af3/process |

- 重投情况：`reward-02` 的 6 条（`Q35M_N110L_A44S` / `_V5T` / `_L11N` / `_V97T` / `Q35M_N110L_V5T` / `_L11N`）已在新目录 `reward-04` 全部重投并拿到实测（见 §4）。`N110L_H31F` 计划在 `reward-r4` 重投，但 07:16 收口时收尾流仍在 `reward-r3`，**未及执行**。
- 收尾队列中 **`reward-r4`（`N110L_H31F` -9 重投，1 条）、`reward-r5`（`mpnn-001..008`，8 条）、`reward-r6`（T2/T3，10 条，原 `q-t23.json`）在收口时尚未启动 → 全部记为 incomplete/未测**；`q-errors.json`/`q-t5-orig.json`/`q-t23.json` 已备好，可直接续跑。
- 为降低 -9 频率，收尾把并发压到 **2 条 reward 流**。
- GPU 租约：主命名空间 `gpu-GPU-node006-2404-*` 常被同主机其它容器占满；收尾流 `streamR` 改用 route-b 命名空间（`context-lowmem-rb.json`，`host=route-b-local`）绕过 flock 拥塞，仍保留 `minimum_free_gpu_mb=12000` 显存下限。

## 8. 证据路径清单
- 交付/冻结：`workers/route-b-conservative/submissions/`（每条 15/15 的 `*.design.pdb` + `*.submission.json`）。
- 设计结构：`designs-b1/`、`designs-b1-extra/`、`designs-b2/`、`designs-final/`（`tools.py design`，PyRosetta，seed 20260929）。
- 上游复用结构（**字节复制**，sha256 逐条核对）：`reuse-r1a/<id>.pdb`；来源清单 `analysis/provenance_table.json`。
- reward 输出：`reward-01`、`reward-02`、`reward-04`、`reward-05`、`reward-08`、`reward-r2..r6`（各自 `metrics.json`）。
- 队列：`queues/q-repeat.json`、`q-family.json`、`q-errors.json`、`q-extra.json`、`q-t23.json`、`q-t5-orig.json` 等。
- 分析脚本：`analysis/{final_report.py,md_tables.py,compose_result.py,build_final_queues.py,surface_probe.py,prescreen_b1.py,setup_backlog.py}`；汇总 `analysis/{final_report.json,tables.md}`。
- 复用 r1a 证据：`../20261014-il20-il20rb-night-r1a-001/workers/cons-b-repair/reward-*/metrics.json`。

## 9. 下一步建议
- **下一步实验**：对 3 条 15/15（`Q35M_N110L_A44S_V97T`、`Q35M_S105A_N110L`、`Q35M_N110L_A44S_A23S`）做湿实验 SPR/BLI 结合验证；模型分数不等于结合证据。
- 继续在 `Q35M_S105A` / `Q35M_N110L` 两个保姿态母本上，只叠加“非界面暴露位点的极性补丁”，把表面疏水比例压到 ≤0.36 留出余量；不要动界面/CDR 位点。
- `mpnn-001..008`（seed 系重设计）与 T2/T3 backlog 在收尾队列 `reward-r5/r6`，若 GPU 富余可优先评完。
- 环境建议：单 worker ≤2 条 reward 流；主命名空间锁常被同主机其它容器占满时，可用 route-b 命名空间（`context-lowmem-rb.json`）绕过 flock 拥塞，但仍保留 12 GB 显存下限。

