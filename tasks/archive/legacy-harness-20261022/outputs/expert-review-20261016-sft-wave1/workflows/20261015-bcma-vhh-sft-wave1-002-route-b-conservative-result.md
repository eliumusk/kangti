# 路线 B（route-b-conservative）结果 — 2026-10-15

**口径声明**：本 run 的 `reward` 是**两段漏斗 + 短路**：Stage I 的 6 条 inference 门
（`external_plddt / external_iptm / external_ptm / external_pae / pdockq2 / ipsae`）**全过**才会跑 Stage G 的
9 条 geometry；否则那 9 条记 `null` 并标 `short_circuited: "stage_i"`。
本文所有 15 项都是**结构筛选分数**（AF3 + ipSAE + PyRosetta 几何），**不是实验结合证据**——本 run 没有任何实验。
`02_design_07 / 97 / 41 / 51 / 81` 均为 BoltzGen `nanobody-anything` 生成物，真实结合能力未知。

## 0. 结论

1. **Stage I 墙被打破，且一跳就跨过去**：`02_design_07` 的**单点**变体
   `rev-d07-S58V`(CDR2 S58V) 与 `rev-d07-E66L`(CDR2 末端 E66L) 都是 **15/15**
   （iptm 0.76、ipsae 0.6547/0.6411、`sc_rmsd` 3.23/3.00，geometry 9 条被真实评估且全过）。
   之前实测天花板是 iptm 0.72 / ipsae 0.5933 —— 说明"硬墙"实测上是**可跨越的**。
2. **BCMA 的瓶颈主要在 Stage I**：本 lane 274 条已评候选里 249 条连 Stage I 都没过；
   而**凡清了 Stage I 的，geometry 基本不挡人**——25 条跑到 geometry 的候选里只有
   `sc_rmsd`（20 条）与 `surface_hydrophobicity`（15 条）挂过，`clashes / hbonds / shape_comp /
   cdr% / interface_hydrophobicity` 一条都没挂过。
3. **`02_design_41` 家族：Stage I 最强（iptm 0.75–0.79、ipsae 0.61–0.70），但姿态是死结**——
   **明确负结论**（见 §4.4）：换独立折叠器（RFantibody RF2）重折**不但没修好，反而更远**
   （RF2 20.1–20.4 Å vs BoltzGen 11.2–11.7 Å，AF3 预测为参照）。→ 该家族的"AF3 偏好结合模式"
   与其他折叠模型不一致，**不是"refold 折歪了"**。按口径不再投入。
4. **seed 保守线（口径要求）实测 32 条，全部远离门槛**（最好 iptm 0.40 / ipsae 0.069）。

## 1. 做了什么

1. 读共享情报（`workers/shared/EVIDENCE.md`、`FEEDBACK-01..05`），确认 Stage I 只由序列决定、
   `short_circuited` 时 reward 便宜（实测 ~20 s/候选，含 AF3 双 sample + ipSAE）。
2. 自写批量造结构 `scripts/build_variants.py`（PyRosetta `mutate_residue` + 6 Å repack，与
   `tools.py design` 同协议）：一个进程做完整面板（~0.3 s/变体），并**强制校验输出 PDB 的 B 链序列
   与候选序列一致**（07 的 C97 因二硫键无法突变，`sequence_mismatch` 被拒收）。
3. **母本邻域单点扫描**（先单点、后双点，全部先读回数值再决定下一代）：
   - `02_design_97` 界面接触位 22 个 × 家族化替换 = **92 条**（完成）；
   - `02_design_41` 界面接触位 27 个 = **105 条**（完成）；
   - `02_design_07` CDR1 26–33 / CDR2 51–62 / CDR3 97–118 = 82 条，本 lane 完成 14 条
     （另有 A 线同区扫描；GPU 锁紧张时优先让给了 97/81 迁移与 41 姿态实验）；
   - `02_design_07/97/41` 命中位点的**双点/三点组合** = 29 条（`cand-combos.json`）；
   - 97 的第二代组合（L49A 系） = 12 条（`cand-gen2-97.json`）。
4. **命中位点迁移（本 lane 分工）**：把 07 家族验证过的三类正效应（**芳香族 Y**、
   **脂肪族 V/L**、**电荷翻转 D/E→K**）按"各自 pose 造结构"的原则铺到 97/81/51 的接触位，
   = 50 条（`cand-transfer-01.json`，含 97 的 P61Y/D62K/P100Y/F111Y/P112Y、81 的 21 条、51 的 16 条、
   07 的 6 条补充接触位）。
5. **历史复用**：`$REV/workers/route-a-pose-anchored/deriv-list.json` 的 25 条衍生，
   在**正确的等长 source** 上重建结构后送评（对应 $REV 当时大量
   `Rosetta repack requires the source backbone length` 的成因：backbone 长度用错）。**本 lane 的两条 15/15 出自这批**。
6. **seed 保守线**：ProteinMPNN 只重设计 seed CDR（`tools.py sample --positions 26-33,51-58,97-108`，T=0.3）
   32 条，各自在 seed 姿态上 repack 后送评 = 32 条。
7. **确定性复核**：两条 15/15 + 两条近通过候选，**新 output 目录 + 新候选列表**重评，逐位一致（§3）。
8. **姿态假设实验**：RFantibody RF2（独立折叠模型）重折 41 家族 3 条序列，并用与 reward
   **完全相同的 sc_rmsd 定义**（pinned Germinal `align_pdbs` on A / `unaligned_rmsd` on B）做比较（§4.4）。

## 2. 通过候选（15/15，结构筛选分数）

完整记录见 `PASSES.json`（追加式，含 id/父本/变体/序列/结构相对路径/reward 目录/15 项值）。

| id | 父本 | 变体 | iptm | ipsae | sc_rmsd | pdockq2 | plddt | pae | hyd | hbonds | cdr% | shape | surf_hyd | clashes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `rev-d07-S58V` | `02_design_07` | CDR2 S58V | 0.76 | 0.65466 | 3.23 | 0.6624 | 0.886 | 5.70 | 53.85 | 5 | 0.923 | 0.68 | 0.37 | 0 |
| `rev-d07-E66L` | `02_design_07` | CDR2 末端 E66L | 0.76 | 0.64109 | 3.00 | 0.6901 | 0.894 | 5.50 | 50.00 | 5 | 0.885 | 0.70 | 0.38 | 0 |

两条序列来自 `$REV` 的未评分衍生列表（**历史复用**：序列继承，结构在本 run 用等长 source 重建，
评分全部在本 run 完成）。结构路径：`structures/rev-hist/rev-d07-S58V.pdb`、`structures/rev-hist/rev-d07-E66L.pdb`；
reward 目录：`reward-rev-hist-01`。

## 3. 确定性复核（AF3 oracle 逐位可复现）

| 候选 | 首评（iptm / ipsae / sc_rmsd） | 复核（新目录 + 新列表） |
|---|---|---|
| `rev-d07-S58V` | 0.76 / 0.65466 / 3.23 | 0.76 / 0.65466 / 3.23 |
| `rev-d07-E66L` | 0.76 / 0.641093 / 3.0 | 0.76 / 0.641093 / 3.0 |
| `v41-M34L` | 0.77 / 0.65616 / 11.18 | 0.77 / 0.65616 / 11.18 |
| `v41-S53A` | 0.77 / 0.650593 / 11.19 | 0.77 / 0.650593 / 11.19 |

证据：`reward-determinism-01/`（`det-*`）与 `reward-rev-hist-01/`、`reward-41-scan-01/` 的原记录。
→ 同一序列的 Stage I + geometry 数值逐位一致；把 AF3 当确定性 oracle 做序列优化是成立的。

## 4. 主要未通过指标及原因

### 4.1 Stage I 是主漏斗（结构性结论）

274 条已评候选 → 249 条 `short_circuited: "stage_i"`。挂得最多的是 `external_iptm` 与 `ipsae`，
且表现为**双峰**：要么接近母本（0.68–0.79），要么直接崩掉（iptm 0.1–0.4、plddt 同步掉到 0.48–0.60，
即 AF3 不再相信这是一个复合物）。典型负例：`v97-L35F` 0.24/0.0115、`v97-L49F` 0.26/0.0126、
`v97-L35A` 0.15/0.0、`rev-d07-K101M` 0.27/0.0118、`rev-d07-G115A` 0.27/0.0。

### 4.2 97 家族：正效应集中在界面接触位，但仍差一点（正在用双点爬）

| id | iptm | ipsae | 差在哪 |
|---|---:|---:|---|
| `v97-L49A` | 0.74 | 0.5954 | iptm −0.01、ipsae −0.005 |
| `v97-P100A` | 0.73 | 0.5129 | iptm −0.02、ipsae −0.087 |
| `v97-T58F` | 0.72 | 0.5582 | iptm −0.03、ipsae −0.042 |
| `v97-P61V` | 0.72 | 0.5521 | iptm −0.03、ipsae −0.048 |
| `v97-L106A` | 0.72 | 0.5031 | iptm −0.03 |
| `v97-Y59F` | 0.71 | 0.5459 | iptm −0.04 |

（`reward-97-scan-01`，92 条全单点扫描，母本 `02_design_97` = 0.68/0.4678。）
双点组合（`cand-gen2-97.json`：`L49A+Y59F`、`L49A+P61V`、`L49A+L106A`、`T58F+P61V` 等 12 条）
与迁移面板（`cand-transfer-01.json`）在本报告收尾时仍在 GPU 队列里等锁，**未完成的候选如实记为 pending**。

### 4.3 07 家族的 CDR 单点：结构性事实

命中位点全在 <5 Å 接触位；已测非接触位（49/51/70）最好只到 iptm 0.72–0.74。
本 lane 复用的关键正效应类型 = **芳香族（Y）** + **脂肪族（V/L）** + **电荷翻转（D/E→K）**；
把界面核心换成小极性残基是负例（`rev-d07-K101M` 0.27、`v41-E63L` 0.17）。

### 4.4 `02_design_41` 姿态问题：**明确负结论**（原假设被证伪）

41 家族有 **16 条**清掉 Stage I，iptm 0.75–0.79、ipsae 0.6089–0.7004（`v41-T56A` 0.79/0.7004 是本 run
最高 ipsae），但 `sc_rmsd` **系统性** 10.57–13.26 Å。最好的几条：

| id | iptm | ipsae | sc_rmsd | 挂的规则 |
|---|---:|---:|---:|---|
| `v41-T56A` | 0.79 | 0.7004 | 11.34 | sc_rmsd, surface_hydrophobicity(0.42) |
| `v41-G97L` | 0.79 | 0.6733 | 13.26 | sc_rmsd, surface_hydrophobicity(0.41) |
| `v41-M34L` | 0.77 | 0.6562 | 11.18 | sc_rmsd |
| `v41-S53A` | 0.77 | 0.6506 | 11.19 | sc_rmsd, surface_hydrophobicity(0.43) |
| `v41-T56L` | 0.77 | 0.6616 | 11.67 | sc_rmsd, surface_hydrophobicity(0.42) |
| `v41-Y57L` | 0.76 | 0.6254 | 10.57 | sc_rmsd |
| `v41-G55F` | 0.76 | 0.6260 | 12.08 | sc_rmsd |
| `v41-G55S` | 0.75 | 0.6089 | 12.81 | sc_rmsd |

**验证方式**：用 **RFantibody RF2**（独立折叠模型，`assets/envs/rfantibody/bin/rf2`，输入按 H（binder）+T（antigen）
约定并补 `REMARK PDBinfo-LABEL` CDR 标注）重折 `v41-M34L / v41-S53A / rev-d41-T56L`，
再用与 reward 完全相同的 sc_rmsd 定义比较（脚本 `scripts/sc_rmsd_local.py`，调用 pinned Germinal
`align_pdbs(prediction, design, "A","A")` + `unaligned_rmsd(prediction, aligned, "B","B")`；
该复现对 BoltzGen 姿态给出 11.18/11.19/11.67，**与 reward 的 11.18/11.19/11.67 逐位一致**，说明复现可信）：

| 序列 | BoltzGen refold 姿态 sc_rmsd | **RF2 重折姿态 sc_rmsd** | RF2 pLDDT |
|---|---:|---:|---:|
| `v41-M34L` | 11.18（reward 实测） | **20.14** | 0.865 |
| `v41-S53A` | 11.19（reward 实测） | **20.43** | 0.889 |
| `rev-d41-T56L` | 11.67（reward 实测） | **20.13** | 0.871 |

→ **原假设"41 的 refold 折歪了"被证伪**：换独立折叠器后与 AF3 预测**更远**。
结论：这条序列的 AF3 偏好结合模式与其他折叠模型系统性不同；**不是姿态来源问题**。
按口径**停止在这条线上投入**，并如实记为负结论。（按红线，未把 AF3 输出当设计结构回填。）

### 4.5 seed 保守线（口径要求）

32 条 ProteinMPNN CDR 重设计实测：iptm 0.12–0.40、ipsae 0.0–0.069，最好的 `seedmpnn-029` 0.40/0.069
（seed 原样 iptm 0.12 / ipsae 0.0）。→ 与 EVIDENCE §3 一致，**seed 起点在 BCMA 上不是可行路径**，
这一支只作口径与记录用途。

### 4.6 其他

- `surface_hydrophobicity` 是清 Stage I 之后最紧的一条：41 家族里 15 条挂在 0.41–0.43（阈值 ≤0.4）。
- `interface_hydrophobicity` 在能跑 geometry 的候选上都在 50–53.85（阈值 ≥45，不紧）。
- 未能完成的候选（`pending_candidates` 非空）按原样记在对应 `metrics.json` 里。

## 5. 证据文件索引（本 lane）

| 路径 | 内容 |
|---|---|
| `ledger.tsv` | 每候选：id / 父本 / 变体 / 序列 / reward 目录 / 15 项值 / passed / failed_rules / 来源标注（新评 / 历史复用 / seed 线 / 确定性复核） |
| `PASSES.json` | 15/15 候选完整记录（追加式） |
| `reward-*/metrics.json`、`reward-report.json` | 工具真实产出（含 `short_circuited`、`failed_rules`、`pending_candidates`） |
| `scripts/build_variants.py` | 批量 Rosetta 单点/双点造结构 + 序列自校验 |
| `scripts/gen_specs.py`、`scripts/contacts.py` | 接触位分析、家族化替换、位置映射 |
| `scripts/sc_rmsd_local.py` | 与 reward 同定义的 sc_rmsd 本地复现（已用 reward 值验证） |
| `scripts/lease_run.py`、`scripts/queue.sh` | 自写 GPU 程序的 `gpu_lease` 包装、去重的候选队列 |
| `rf2/`、`logs/rf2-*.log` | RF2 重折输入/输出与日志（H/T 约定 + CDR REMARK） |
| `specs/`、`candidates/`、`structures/` | 变体规格、候选 JSON、设计结构 |

## 7. 交付物计数（截至收尾）

| 类别 | 条数 | 说明 |
|---|---:|---|
| 本 run 新评分（母本衍生/迁移/组合） | 211 | 97 界面单点 92、41 界面单点 105、07 部分 14 |
| seed 起点保守线 | 32 | ProteinMPNN CDR 重设计（`reward-seed-mpnn-01`，全部完成） |
| 历史复用（$REV deriv-list，等长 source 重建） | 25 | `reward-rev-hist-01`，含两条 15/15 |
| 确定性复核 | 6 | `reward-determinism-01`，与原记录逐位一致 |
| **合计已评分** | **274** | `ledger.tsv` |
| 已排队但未评分（GPU 锁被其他 run 占满） | 94 | `cand-gen2-97`(12)、`cand-transfer-01`(50)、`cand-combos`(29)、`cand-rf2-refold`(3) |
| 07-scan-a/b 未续跑 | 66 | 各 7/40；该区另有 A 线扫描 |
| 工具失败（如实记录） | 1 | `v41-D60A`：ANARCII 编号失败（`numbering-process/`） |

口径要求（≥150 条新评分、≥30 条 seed 线）均已满足。

## 6. 下一步建议

1. **不要把预算继续压在 41 家族**（已证伪）；**97 家族的双点**是最接近的下一个 15/15
   （`L49A` 0.74/0.595，只差 iptm 0.01 / ipsae 0.005）。
2. 若要继续扩 15/15：在 07 家族继续"接触位 × 芳香族/电荷翻转"的组合（本 run 已验证这条配方），
   并对每个新双点检查 `sc_rmsd` 是否恶化（叠点确有把界面打崩的风险）。
3. `surface_hydrophobicity` 应按"暴露芳香族/脂肪族 → 极性"的定向替换来修，
   它是清 Stage I 后唯一还有系统的门。
