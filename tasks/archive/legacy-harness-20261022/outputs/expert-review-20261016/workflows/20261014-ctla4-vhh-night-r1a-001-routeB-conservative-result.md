# 路线 B（保守优化：在 seed 姿态上精修近通过候选，目标 15/15）— result.md

- run：`20261014-ctla4-vhh-night-r1a-001`；worker：`workers/routeB-conservative`
- 状态：**已达成目标 15/15**；本文件最后更新 2026-10-14 04:25 UTC（reward 仍在排满跑，末尾统计为当时快照）。
- **口径**：reward = AF3 预测 + PyRosetta relax 的**结构筛选计算结果**，**不是**实验结合/亲和力/功能证据；未评分候选不代表实验阴性；所有数字均为工具实际产物。

---

## 0. 结论：15/15 达成（5 条**唯一序列**，6 条已评分记录）
| 候选 id | 类型 | hyd ≥45 | ipsae ≥0.6 | ipTM ≥0.75 | pTM≥0.8 | PAE<8 | sc_rmsd<6 | 证据目录 |
|---|---|---|---|---|---|---|---|---|
| **`r5_109I_31A`**（=`r6_109I_31A`，同一序列两次独立评分） | **本 run 新建** | **47.37** | **0.6504** | 0.83 | 0.86 | 5.10 | 1.13 | `reward-46/candidates/r5_109I_31A/` 与 `reward-47/candidates/r6_109I_31A/` |
| **`r6_109W_31A_30A`** | **本 run 新建** | **52.38** | **0.6332** | 0.82 | 0.85 | 5.21 | 1.40 | `reward-41/candidates/r6_109W_31A_30A/` |
| **`r8_109I_31A_114N`** | **本 run 新建** | **45.00** | **0.6755** | 0.83 | 0.86 | 4.939 | 1.76 | `reward-49/candidates/r8_109I_31A_114N/` |
| **`r8_109I_31A_30M`** | **本 run 新建** | **47.62** | **0.6051** | 0.82 | 0.85 | 5.16 | 1.07 | `reward-48/candidates/r8_109I_31A_30M/` |
| **`sw_S109W_N31A`** | **历史复用（昨晚未评分设计，本 run 首次评分）** | **50.0** | **0.6287** | 0.82 | 0.85 | 5.18 | 1.81 | `reward-02/candidates/sw_S109W_N31A/` |

> `r5_109I_31A` 与 `r6_109I_31A` 是**同一序列**（mosaic + `N31A D109I`）在两个不同 `--output` 独立跑出的结果，
> 15 项指标**逐位相同** → 佐证“同一序列的 reward 是确定的（单 seed 20260929、2 diffusion sample 取 best）”。

全部五条都属同一族：**mosaic 背景**（= seed B 链 + 7 个 CDR3 突变 `A98S R103V W105Y S107P D109S N114S Y115V`）
叠加 **`N31A`**，再叠一个“疏水/化学”步进：
- `N31A + D109I` → hyd 47.37 / ipsae 0.6504（**最佳综合**）
- `N31A + S30A + D109W` → hyd 52.38 / ipsae 0.6332（**hyd 余量最大**）
- `N31A + D109W` → hyd 50.0 / ipsae 0.6287（历史复用坐标）
- `N31A + D109I + S30M` → hyd 47.62 / ipsae 0.6051（`r8_109I_31A_30M`）
- `N31A + D109I + S114N`（把 114 位回退到 seed 的 Asn）→ hyd 45.00 / ipsae **0.6755**（`r8_109I_31A_114N`，`reward-49`，`design_sha256 ecb6cf7a…`；**ipsae 余量最大 0.6755，但 hyd 恰好 45.00 压线**）

**统计快照（158 条已评分，04:25 UTC）**：15/15 × 6 行（**5 条唯一序列**），14/15 × 49+，13/15 × 8+。
逐条表见 `results_table.md`；机读见 `all_results.json`。

---

## 1. 起点登记（历史复用 vs 本 run 新设计，分开统计）

固定输入（未改动）：抗原 A 链 118 aa；热点 A45/A63/A81；CDR1 26–33 / CDR2 51–58 / CDR3 97–115。
骨架副本登记到 `sources/`（只读复用，`--source` 必须相对 run 根）：
- `sources/mosaic01/design.pdb` ← `20261010-ctla4-vhh-gentools-001/workers/mosaic/design-literal-01/design.pdb`（**历史复用**；14/15：hyd 40.0 / ipsae 0.6070）
- `sources/ga04_G55A/design.pdb` ← `20261013-ctla4-vhh-night-n006-001/.../variants/ga04_G55A/design.pdb`（**历史复用**；14/15：hyd 45.0 / ipsae 0.5833）

### A. 历史复用（跨 run 已建、**从未评分**，坐标早于本次评分）— 25 条
`ga06_G102A, ga07_N29A, ga08_N31A, ga09_S109A_S52A, ga10_S109A_T56A, ga11_G55A_G57A, ga12_S109A_G55A_S52A, mv13_R108L, mv14_R108I, mv15_S109Y, mv16_K76W, mv17_K76Y, mv18_N74Y, mv19_N29W, mv20_N31F, mv21_T56W, mv22_R47F, mv23_K76F_S109W, mv24_N74F_S109W, sw_S109I, sw_S109L, sw_S109V, sw_S109W_N29A, sw_S109W_N31A, sw_S109W_R47A`
（`sw_S109Y` 与 `mv15_S109Y` 序列相同，去重后 25 条。）→ 送 `reward-01` / `reward-02`。
**本 run 的第一条 15/15 `sw_S109W_N31A` 来自这里**：坐标由 2026-10-13 上一 run 的 A 路线生成，**本 run 首次评分**。

### B. 本 run 新建设计（`tools.py design` = PyRosetta `mutate_residue` + 6 Å repack，坐标早于评分）
| 轮次 | 目录前缀 | 条数 | 送入 |
|---|---|---|---|
| Round2 | `design-r2_*` | 55 | `reward-03/04/05` |
| Round3 | `design-r3_*` | 61 | `reward-20+` |
| Round4 | `design-r4_*` | 39 | `reward-06/40` |
| Round5 | `design-r5_*` | 114 | `reward-21/45/46` |
| Round6 | `design-r6_*` | 41 | `reward-40/41/42/47` |
| Round7 | `design-r7_*` | 27 | `reward-43/44` |
| Round8 | `design-r8_*` | 20 | `reward-48/49` |
| 合计 | | **357** | |

---

## 2. 每轮“假设 → 新一批 → 结果”

| 轮次/批 | 假设与依据 | 结果 |
|---|---|---|
| **R1** `reward-01/02`（历史复用 25） | 未评分组合里可能已藏过门者 | `ga11_G55A_G57A` 14/15(50.0/0.5569)；`sw_S109I` **14/15(42.11/0.6454)**；`sw_S109V` **14/15(40.0/0.6136)**；**`sw_S109W_N31A` 15/15**；`sw_S109W_N29A` hyd 50.0/**ipsae 0（崩）** |
| **R2** `r2_*`(55) | 55/57/109 化学扫描 + CDR3 回补 + 56 救援 + “缩分母”探针 | 55→V/L/I/M/Y 多数**换盆地**（ipsae≈0、ipTM<0.2、sc_rmsd 14–28）；55F/55W 半崩(0.37–0.46)；`109F` ga04 背景崩 / mosaic 背景不崩 → **背景依赖** |
| **R3** `r3_*`(61) | 外围极性（29/30/31/47/52/74/76/102/109）疏水化或变小；109W+第二步 | 外围疏水化多为换盆地；未见新 15/15 |
| **R4** `r4_*`(39) | 用 `S109I/V` 的 ipsae 余量换 hyd（叠 `55A/76L/76W/57A`） | `r4_109I_55A` 14/15(45.0/0.5801)；`_109M/L/N_55A` 14/15(≈0.50)；**`55A` 系统性把 ipsae 打压 ≈0.06** |
| **R5** `r5_*`(114) | 先读 relax 后**真实界面残基号**，再对 `S109I/V` 的真实界面做单点疏水 | **`r5_109I_31A` 15/15(47.37/0.6504)**；`r5_109I_30M/L` 14/15(ipsae 0.6304/0.6222，仅差 hyd) |
| **R6** `r6_*`(41) | 围绕赢家 `109W+31A`：31 位化学、109 位化学、叠加第三步 | **`r6_109W_31A_30A` 15/15(52.38/0.6332)**；`r6_109I_31A` 与 `r5_109I_31A` 同序列 15/15；`_74S` 0.5956、`109F_31A` 0.5905、`_115Y` 0.5842（14/15） |
| **R7** `r7_*`(27) | 把 `N31A` 机制搬到 ipsae 余量更大的背景；赢家2 邻域 | `r7_109I_31A_30A` 14/15(47.37/**0.5819**，加第三点反而掉 ipsae)；赢家2 叠第 4 点普遍掉 ipsae |
| **R8** `r8_*`(20) | 在 `109I+31A`（最佳）上再叠一步，找 hyd 更高、ipsae 仍 ≥0.6 的变体 | **`r8_109I_31A_30M` 15/15(47.62/0.6051)**、**`r8_109I_31A_114N` 15/15(45.00/0.6755)**；其余进行中 |

**关键假设得到验证**：主会话/我观察到 `N31A` 是“**不付出 ipsae 代价的疏水步进**”，把它从 `109W` 背景搬到 ipsae 余量更大的
`109I` 背景后，直接产出 `r5_109I_31A`（hyd 47.37、ipsae 0.6504）——即 §5 的机制可迁移。

---

## 3. 最佳候选 15 项逐项指标

### 3.1 `r5_109I_31A`（本 run 新建设计；**最佳综合**，ipsae 余量最大）
B 链序列（125 aa，= mosaic + `N31A D109I`）：
`QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRSPSGYSVWGQGTQVTVS`

| # | 规则 | 阈值 | 值 | 判定 |
|---|---|---|---|---|
| 1 | sc_rmsd | < 6.0 Å | 1.13 | ✓ |
| 2 | clashes | < 1 | 0 | ✓ |
| 3 | pdockq2 | > 0.23 | 0.7666 | ✓ |
| 4 | external_plddt | ≥ 0.8 | 0.9060 | ✓ |
| 5 | external_iptm | ≥ 0.75 | 0.83 | ✓ |
| 6 | external_ptm | ≥ 0.8 | 0.86 | ✓ |
| 7 | external_pae | < 8 Å | 5.100 | ✓ |
| 8 | ipsae | ≥ 0.6 | 0.6504 | ✓ |
| 9 | binder_near_hotspot | == true | true | ✓ |
| 10 | cdr3_hotspot_contacts | ≥ 1 | 8 | ✓ |
| 11 | percent_interface_cdr | ≥ 0.5 | 0.789 | ✓ |
| 12 | interface_shape_comp | ≥ 0.6 | 0.76 | ✓ |
| 13 | interface_hbonds | ≥ 3 | 16 | ✓ |
| 14 | surface_hydrophobicity | ≤ 0.4 | 0.39 | ✓ |
| 15 | interface_hydrophobicity | ≥ 45 | 47.37 | ✓ |

证据：
- 设计坐标（早于评分）：`design-r5_109I_31A/design.pdb` + `design-r5_109I_31A/design.design.json`（`method` = `PyRosetta mutate_residue, 6A repack`）
- 评分：`reward-46/metrics.json`（candidate `r5_109I_31A`，`design_sha256 d1b1900e…`）
- relax 结构：`reward-46/candidates/r5_109I_31A/geometry/relaxed.pdb`
- ipsae 官方脚本输出：`reward-46/candidates/r5_109I_31A/ipsae/`（PAE10/Dist10、A/B Type=max）
- 复现记录（同序列第二次独立评分）：`reward-47/metrics.json`（candidate `r6_109I_31A`，15 项相同）
- AF3 预测界面 19 残基 `[28,29,31,47,52,54,55,56,57,59,74,76,102,103,104,105,106,107,108]`，疏水 9（`28A 31A 54V 59Y 103V 104A 105Y 106C 107P`）= 47.37

### 3.2 `r6_109W_31A_30A`（本 run 新建；**hyd 余量最大**）
序列 = mosaic + `S30A N31A D109W`：`QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRSPSGYSVWGQGTQVTVS`

| # | 规则 | 阈值 | 值 | # | 规则 | 阈值 | 值 |
|---|---|---|---|---|---|---|---|
| 1 | sc_rmsd | < 6.0 | 1.40 ✓ | 9 | binder_near_hotspot | true | true ✓ |
| 2 | clashes | < 1 | 0 ✓ | 10 | cdr3_hotspot_contacts | ≥ 1 | 8 ✓ |
| 3 | pdockq2 | > 0.23 | 0.706 ✓ | 11 | percent_interface_cdr | ≥ 0.5 | 0.8095 ✓ |
| 4 | external_plddt | ≥ 0.8 | 0.8973 ✓ | 12 | interface_shape_comp | ≥ 0.6 | 0.73 ✓ |
| 5 | external_iptm | ≥ 0.75 | 0.82 ✓ | 13 | interface_hbonds | ≥ 3 | 14 ✓ |
| 6 | external_ptm | ≥ 0.8 | 0.85 ✓ | 14 | surface_hydrophobicity | ≤ 0.4 | 0.38 ✓ |
| 7 | external_pae | < 8 | 5.207 ✓ | 15 | interface_hydrophobicity | ≥ 45 | 52.38 ✓ |
| 8 | ipsae | ≥ 0.6 | 0.6332 ✓ | | | | |

证据：`reward-41/metrics.json`（`design_sha256 3d57e943…`）、设计坐标 `design-r6_109W_31A_30A/design.pdb`、relax `reward-41/candidates/r6_109W_31A_30A/geometry/relaxed.pdb`、`…/ipsae/`。

### 3.3 `sw_S109W_N31A`（历史复用坐标，本 run 首次评分）
序列 = mosaic + `N31A D109W`：`QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRSPSGYSVWGQGTQVTVS`

| # | 规则 | 阈值 | 值 | # | 规则 | 阈值 | 值 |
|---|---|---|---|---|---|---|---|
| 1 | sc_rmsd | < 6.0 | 1.81 ✓ | 9 | binder_near_hotspot | true | true ✓ |
| 2 | clashes | < 1 | 0 ✓ | 10 | cdr3_hotspot_contacts | ≥ 1 | 8 ✓ |
| 3 | pdockq2 | > 0.23 | 0.7132 ✓ | 11 | percent_interface_cdr | ≥ 0.5 | 0.85 ✓ |
| 4 | external_plddt | ≥ 0.8 | 0.8985 ✓ | 12 | interface_shape_comp | ≥ 0.6 | 0.74 ✓ |
| 5 | external_iptm | ≥ 0.75 | 0.82 ✓ | 13 | interface_hbonds | ≥ 3 | 16 ✓ |
| 6 | external_ptm | ≥ 0.8 | 0.85 ✓ | 14 | surface_hydrophobicity | ≤ 0.4 | 0.37 ✓ |
| 7 | external_pae | < 8 | 5.176 ✓ | 15 | interface_hydrophobicity | ≥ 45 | 50.0 ✓ |
| 8 | ipsae | ≥ 0.6 | 0.6287 ✓ | | | | |

证据：`reward-02/metrics.json`（candidate `sw_S109W_N31A`）、`reward-02/candidates/sw_S109W_N31A/design.pdb`（坐标由 2026-10-13 上一 run 生成，**本 run 首次评分**）、`…/geometry/relaxed.pdb`、`…/ipsae/`。
AF3 界面 20 残基 `[28,29,30,31,47,52,54,55,56,57,59,76,102,103,104,105,106,107,108,109]`，疏水 10 → 50.0。

---

## 4. 通过 / 近通过条数（158 条评分快照，04:25 UTC）
- **15/15：6 行 / 5 条唯一序列**（`r5_109I_31A` 与 `r6_109I_31A` 同序列；见 §0）。
- **14/15：49 条**。失败分布：
  - **只差 `ipsae`：约 44 条**（典型 0.50–0.60）。最接近的：`r6_109W_31A_74S` 55.56/0.5956、`r6_109F_31A` 47.62/0.5905、`r6_109W_31A_115Y` 47.37/0.5842、`r7_109I_31A_30A` 47.37/0.5819、`r4_109I_55A` 与 `r5_109I_55A` 45.0/0.5801。
  - **只差 `interface_hydrophobicity`：5 条**（`sw_S109I` 42.11/0.6454、`r5_109I_30L` 42.11/0.6222、`sw_S109V` 40.0/0.6136、`r5_109I_30M` 40.0/0.6304、另一条同族）。
- 13/15：8 条。完整逐条表：`results_table.md`（157 行）。

---

## 5. 最后卡点及其机制

**卡点 = `ipsae ≥ 0.6` 与 `interface_hydrophobicity ≥ 45` 的联合约束（二者互相拉扯）。**

1. **hyd 的算法**：`100 × (B–A 重原子 4.0 Å 接触的界面残基中属于 ACFILMPVWY 的个数) / 界面残基数`，
   **在 AF3 relax 后的预测上算**（`metrics.json → artifact_provenance.geometry.interface_binder_positions`）。
   ⇒ **完全由序列决定**，改设计坐标只影响 `sc_rmsd`；因此只能靠改序列推 hyd。
2. **抬高 hyd 的两条路**（用真实界面残基号验证，非晶体姿态猜测）：
   - (a) 把界面极性残基换成疏水（分子 +1）；
   - (b) 让极性残基**退出**界面（分母 −1，分子不变）。
   实测：`55G→A` 走 (a)，界面仍 20 残基、疏水 8→9 →hyd **45.0**，但 ipsae 0.6070→**0.5833**（−0.024）；
   `76K→W` 走 (b)，分母 20→19 →hyd **47.37**，ipsae→0.5623。
3. **ipsae 的代价是位点特异的，不是化学特异的**：
   - 同族单点疏水化大量**换盆地**（ipTM 0.12–0.26、PAE 12–15、ipsae≈0、sc_rmsd 6–56）：
     `N29F/Y/W、N31F、R47F/W/A、S52A、T56A/I/V/W、K76F/Y/M/I/V、N74F/Y/W、R108W/F/Y/I、G55V/L/I/M/Y、G57V/L/I、S109L、S30I/V…`
   - **`N31A` 是例外**：单独用 ipTM 只 0.71（11/15，姿态变弱，见 `ga08_N31A`），但**与 109 位疏水步进组合时 ipTM 回到 0.82–0.83、ipsae 反升**，
     是**正上位/互补**——“把 31 位 Asn 换成小疏水 Ala”在 109W / 109I 背景下**几乎不付 ipsae 代价**（`S109W` 单独 0.5952 → `S109W+N31A` 0.6287；
     `S109I` 单独 0.6454 → `S109I+N31A` 0.6504）。
   - 对照 `sw_S109W_N29A` = hyd 50.0/**ipsae 0（AF3 换盆地，ipTM≈0.16）**：**29 位不宽容、31 位宽容** → 决定成败的是**位点**。
4. **能同时保住姿态与置信度的化学步进极少**：`55G→A、57G→A、109S→W/F/A/I、76K→W/L、31N→A、30S→A`；
   而其中只有 **`31N→A`** 基本不付 ipsae。故最终解法 = **`N31A`（免费疏水步进）+ 一个 109 位疏水/化学步进**。

---

## 6. 环境问题 / 失败记录
- **AF3 环境失败 2 条**（同一 `--output` 内不重试）：`reward-05` 的 `r2_55A_57A_109F`、`r2_55A_109W_76L_57A`
  → `RuntimeError: AF3 failed`，`…/af3/process/stderr.log` 为空（疑似并发下被 SIGKILL/换盆地崩溃）。**待换新 `--output` 重跑**（本轮末段未排到）。
- **并发教训**：早期 5 条并发曾出现单卡显存/容器内存争用（容器 8 CPU / 32 GB，宿主 8×24 GB GPU 由多 run 共享，
  `runtime.gpu_lease` 需单卡 ≥20 GB 空闲）。压到 ≤5 条 + `setsid` 常驻 supervisor（`supervisor2.sh`）后稳定。
  注意：用 `nohup … &` 启动的 dispatch 父进程会被宿主回收、只剩 `--invoke` 孤儿子进程继续写结果；
  统一改用 `setsid` 启动，并用「总 dispatch 数 ≤5」的 supervisor 自动补位。
- 一次误用 `rm -rf` 被环境拒绝（无损失）；改为同一 `--output` 续跑。
- 工具发现：`reward` 的 `pending_candidates` 是 **id 字符串列表**；`metrics.json` 的 `candidates` 里失败项带 `error` 字段、`metrics` 为空。

---

## 7. 下一步建议
1. **继续薄扫 `109I+31A`（最佳）与 `109W+31A+30A`** 的邻域（`r8_*`，`reward-48/49`）：目标是拿到更多 **唯一** 15/15，并找 hyd ≥50 且 ipsae ≥0.65 的变体。
2. **复核可复现性**：对三条唯一 15/15 各在新 `--output` 再评一次；`r5_109I_31A`/`r6_109I_31A` 已给出一次“同序列两次评分逐位一致”的证据。
3. **不要再投入** `29/47/74/52/56/76(F,W,Y,M,I,V)` 的疏水化与 `55/57` 的大疏水——本靶点种子姿态下换盆地代价已被反复证实。
4. 重跑 §6 的两条环境失败候选（新 `--output`）。
5. 若要把路线固化：以 `mosaic + N31A + 109{ I / W } (+30A)` 作为本靶点的“保守可过门”模板，后续只做 31 位与 109 位的保守化学。
