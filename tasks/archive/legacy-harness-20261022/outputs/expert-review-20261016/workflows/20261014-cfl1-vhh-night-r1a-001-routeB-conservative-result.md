# Route B（保守优化）— result.md

**Worker**: `routeB-conservative`（B 路线子智能体，本 run `20261014-cfl1-vhh-night-r1a-001`）  
**任务**: 以 seed binder B12 / 历史近通过候选为起点做保守序列+局部骨架优化，把 14/15 顶到 15/15。  
**口径**: 唯一指标来自本 run `tools.py reward` = 新的 AF3 推理 + PyRosetta 几何 + 15 条规则
（`reward_version = germinal-af3-cfl1-target-msa-screening-20261003`，与 panel50 一致）。

> **证据性质声明（必须）**：下面的 15/15 是**模型结构筛选**结果（AF3 结构预测 + 固定几何/规则阈值），
> **不是实验结合证据，也不能当作 binding classifier 的输出**。所有数字直接来自 `reward` 产物；
> 本报告不把筛选分数写成实验亲和力。

---

## 0. TL;DR

- 本路线共送评 **37** 条独立候选，产出 **5 条 15/15 全过候选**（fresh AF3 + 15 规则），其余最高 14/15。
- 起点复核：`rB05_E57L_V99I_E102Q`、`rB06_E57L+A75S+V99I+E102Q`、`rB07_E57L+A75S+V99L+E102Q` 三条历史 14/15
  在本 run fresh reward 下逐项复现（§2），协议与 panel50 可比。
- **核心机制（本路线发现）**：在 `E57L+A75S+V99I+E102Q`（ifH 42.86=9/21 / surfH 0.38）上做一个**埋在界面、不被
  LayerSelector 判为表面**的极性→疏水替换（K43L 或 K43M）→ ifH 顶到 50.0/45.0、surfH 仅 0.38→0.39，其余 13 项不动 → 15/15。
- 同一位点化学扫描：**K43L、K43M 过线**；`K43I`(surfH 0.41)、`K43W`(ifH 41.67)、`K43V`(ipsae 0.529) 各差一项；`K43Y`/`K43F` 破坏姿态。
  → 杠杆**对侧链身份高度敏感**，不是任意疏水都行。
- 另一条独立结果：在 `E57L+A75S+V99L+E102Q`（V99L 背景）上 `E102L` 也 15/15；同一个 102→L 在 **V99I** 背景上直接毁姿态
  (sc_rmsd 57.5)。单一位点差异翻转结果。

---

## 1. 方法与口径

1. `tools.py design`（PyRosetta `mutate_residue`, 6 Å repack）在 **seed 晶体骨架 `targets/cfl1/seed-complex.pdb`** 上装配突变序列 →
   `designs/<id>/design.pdb` **先生成再送评**；没有用 AF3 预测结构回填成设计。
2. `tools.py reward` 做新 AF3 推理 + PyRosetta relax/InterfaceAnalyzer + ipSAE + 15 规则；逐候选产物在 `reward-0N/candidates/<id>/`。

### 1.1 本地代理打分（严格标定）
代理 `proxy/` 用与官方**完全相同的 pinned Germinal 函数**复现两个疏水门：
- `interface_hydrophobicity = 100 × |界面 B 残基 ∈ ACFILMPVWY| / |界面 B 残基|`，界面 = B 链任一重原子距 A <4.0 Å 的残基
  (`germinal.utils.utils.hotspot_residues`; `src/biology/geometry.py:76,89`)。
- `surface_hydrophobicity = |LayerSelector 表面残基中 is_apolar() 或 PHE/TRP/TYR| / |表面残基|`。
  **口径差异**：表面判据用 `is_apolar()`（含 GLY），界面判据用字符串集合 `ACFILMPVWY`（不含 GLY）。

在 panel50 的 25 个历史 `geometry/relaxed.pdb` 上**逐位精确复现**官方值：`E102Q 36.36/0.40`、`S53N 39.13/0.40`、
`V99I 45.45/0.40`、`E57L+V99I+E102Q 45.0/0.41`、`E57L+A75S+V99I+E102Q 42.86/0.38`
（证据 `proxy/calib-relaxed.json`、`proxy/breakdown-r2leu2.json`）。标定通过后才用它排序（`proxy/screen1.json`、`screen2.json`）。
**代理只是排序工具，结论一律用 `reward` 的数字。**

---

## 2. 历史基线本 run 复核（batch 01）

| id | 相对 seed 突变 | sc_rmsd | ipTM | ipsae | %cdr | surfH | ifH | 通过 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `rB01_seed` | — | 18.4 | 0.31 | 0.014206 | 0.429 | 0.42 | 61.9 | 6/15 |
| `rB02_E102Q` | E102Q | 1.32 | 0.88 | 0.749154 | 0.591 | 0.4 | 36.36 | 14/15 |
| `rB03_S53N` | S53N | 1.57 | 0.89 | 0.770679 | 0.609 | 0.4 | 39.13 | 14/15 |
| `rB04_V99I_E102Q` | V99I+E102Q | 1.37 | 0.87 | 0.724535 | 0.571 | 0.4 | 38.1 | 14/15 |
| `rB05_E57L_V99I_E102Q` | E57L+V99I+E102Q | 1.3 | 0.87 | 0.730544 | 0.55 | 0.41 | 45.0 | 14/15 |
| `rB06_E57L_A75S_V99I_E102Q` | E57L+A75S+V99I+E102Q | 1.52 | 0.86 | 0.706546 | 0.619 | 0.38 | 42.86 | 14/15 |
| `rB07_E57L_A75S_V99L_E102Q` | E57L+A75S+V99L+E102Q | 1.66 | 0.87 | 0.716865 | 0.667 | 0.37 | 42.86 | 14/15 |
| `rB08_E57Q_V99I_A101S_E102Q` | E57Q+V99I+A101S+E102Q | 1.74 | 0.87 | 0.711899 | 0.609 | 0.39 | 30.43 | 14/15 |
| `rB09_S53N_E57L_A75S_V99I` | S53N+E57L+A75S+V99I | 2.38 | 0.85 | 0.69756 | 0.579 | 0.42 | 47.37 | 13/15 |

`rB05/rB06/rB07` 与 panel50 历史值一致（如 rB06 历史 sc_rmsd 2.92 / ifH 42.86 / surfH 0.38，本 run 1.52 / 42.86 / 0.38）
→ 协议与历史可比。三条都是 14/15，缺口分别为 surfH 0.41（rB05）与 ifH 42.86（rB06/rB07）。

---

## 3. 15/15 候选（完整证据）

按序列去重后本路线 **5 条 15/15**：

### 3.1 `w2_K43L_V5T`
- **突变集（相对 seed B12）**: `V5T+K43L+E57L+V99I+E102Q`
- **序列**: `QVQLTESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGLEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- **design PDB**: `workers/routeB-conservative/designs/w2_K43L_V5T/design.pdb`
- **design sha256**: `787fc3c557cf25d86b3957aaa5f9ddd86cffc8c8ae6afbe8badee16446feda26`
- **reward 目录**: `workers/routeB-conservative/reward-04c/metrics.json`（`candidates/w2_K43L_V5T/` 内含 AF3 产物、relaxed 复合物、几何明细）
- **15 项指标**: sc_rmsd=1.95 | clashes=0 | pdockq2=0.5718 | external_plddt=0.8995255642561031 | external_iptm=0.85 | external_ptm=0.87 | external_pae=5.42078443877551 | ipsae=0.676097 | binder_near_hotspot=True | cdr3_hotspot_contacts=4 | percent_interface_cdr=0.6086956521739131 | interface_shape_comp=0.69 | interface_hbonds=9.0 | surface_hydrophobicity=0.4 | interface_hydrophobicity=47.83

### 3.2 `w3L_K43L`
- **突变集（相对 seed B12）**: `K43L+E57L+A75S+V99L+E102Q`
- **序列**: `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGLEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRLGAQYVGQGTQVTVSA`
- **design PDB**: `workers/routeB-conservative/designs/w3L_K43L/design.pdb`
- **design sha256**: `bd83856076f7569110d8e0b54cf4dba74916eb585e151f8500dec4ecbdba15dc`
- **reward 目录**: `workers/routeB-conservative/reward-02c/metrics.json`（`candidates/w3L_K43L/` 内含 AF3 产物、relaxed 复合物、几何明细）
- **15 项指标**: sc_rmsd=1.65 | clashes=0 | pdockq2=0.5522 | external_plddt=0.8947599907918969 | external_iptm=0.86 | external_ptm=0.86 | external_pae=5.605485969387755 | ipsae=0.701131 | binder_near_hotspot=True | cdr3_hotspot_contacts=2 | percent_interface_cdr=0.5909090909090909 | interface_shape_comp=0.72 | interface_hbonds=9.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=50.0

### 3.3 `w3L_Q102L`
- **突变集（相对 seed B12）**: `E57L+A75S+V99L+E102L`
- **序列**: `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRLGALYVGQGTQVTVSA`
- **design PDB**: `workers/routeB-conservative/designs/w3L_Q102L/design.pdb`
- **design sha256**: `4b3552d094ad134df2fbbe5dc5c1bdbe3c8dec4c0dbd1ef1922bb91215280d5c`
- **reward 目录**: `workers/routeB-conservative/reward-02c/metrics.json`（`candidates/w3L_Q102L/` 内含 AF3 产物、relaxed 复合物、几何明细）
- **15 项指标**: sc_rmsd=1.85 | clashes=0 | pdockq2=0.5421 | external_plddt=0.8965380294659301 | external_iptm=0.84 | external_ptm=0.87 | external_pae=5.458140306122449 | ipsae=0.666351 | binder_near_hotspot=True | cdr3_hotspot_contacts=1 | percent_interface_cdr=0.6666666666666666 | interface_shape_comp=0.66 | interface_hbonds=7.0 | surface_hydrophobicity=0.4 | interface_hydrophobicity=47.62

### 3.4 `w3_K43L`
- **突变集（相对 seed B12）**: `K43L+E57L+A75S+V99I+E102Q`
- **序列**: `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGLEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- **design PDB**: `workers/routeB-conservative/designs/w3_K43L/design.pdb`
- **design sha256**: `37c1bd23d1bf30de7be017b2e2f72f3211cb7f01ed5ef7677d8e9f461debdc3f`
- **reward 目录**: `workers/routeB-conservative/reward-02a/metrics.json`（`candidates/w3_K43L/` 内含 AF3 产物、relaxed 复合物、几何明细）
- **15 项指标**: sc_rmsd=1.73 | clashes=0 | pdockq2=0.6151 | external_plddt=0.8983013812154697 | external_iptm=0.86 | external_ptm=0.87 | external_pae=5.519677295918368 | ipsae=0.69855 | binder_near_hotspot=True | cdr3_hotspot_contacts=2 | percent_interface_cdr=0.5 | interface_shape_comp=0.66 | interface_hbonds=6.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=50.0

### 3.5 `w4_K43M`
- **突变集（相对 seed B12）**: `K43M+E57L+A75S+V99I+E102Q`
- **序列**: `QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGMEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- **design PDB**: `workers/routeB-conservative/designs/w4_K43M/design.pdb`
- **design sha256**: `120be9dd3d85fc52d543ee94590253afb95cd954584e8b7729e764bd6b3ab12a`
- **reward 目录**: `workers/routeB-conservative/reward-04a/metrics.json`（`candidates/w4_K43M/` 内含 AF3 产物、relaxed 复合物、几何明细）
- **15 项指标**: sc_rmsd=1.39 | clashes=0 | pdockq2=0.6758 | external_plddt=0.9042773020257827 | external_iptm=0.87 | external_ptm=0.88 | external_pae=5.233919642857143 | ipsae=0.722645 | binder_near_hotspot=True | cdr3_hotspot_contacts=2 | percent_interface_cdr=0.6 | interface_shape_comp=0.66 | interface_hbonds=7.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=45.0

---

## 4. K43 位点化学扫描（机制稳健性）

背景均为 `E57L+A75S+V99I+E102Q`：

| 突变 | sc_rmsd | ipTM | ipsae | surfH | ifH | 结论 |
|---|---:|---:|---:|---:|---:|---|
| K43L | 1.73 | 0.86 | 0.69855 | 0.39 | 50.0 | 15/15 — NONE |
| K43I | 1.45 | 0.86 | 0.714441 | 0.41 | 47.62 | 14/15 — surface_hydrophobicity |
| K43V | 2.92 | 0.79 | 0.529369 | 0.4 | 42.11 | 13/15 — ipsae,interface_hydrophobicity |
| K43M | 1.39 | 0.87 | 0.722645 | 0.38 | 45.0 | 15/15 — NONE |
| K43W | 1.73 | 0.86 | 0.703215 | 0.39 | 41.67 | 14/15 — interface_hydrophobicity |
| K43Y | 55.32 | 0.18 | 0.0 | 0.42 | 42.31 | 2/15 — sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity |
| K43F | 12.21 | 0.35 | 0.012433 | 0.43 | 57.14 | 6/15 — sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity |

小疏水 L/M 过线；I 差 surfH 0.01、W 差 ifH、V 差 ipsae、Y/F 破坏姿态（sc_rmsd 12–55）。
**机制成立但强依赖侧链体积/化学。**

---

## 5. 负结果 / 失败尝试（如实记录）

1. **CDR2/邻近框架的极性→疏水替换几乎全部毁姿态**：`T58I`(63.8) `E52L`(56.3) `E52V`(54.9) `E44L`(57.3) `E44V`(56.1)
   `E44I`(55.9) `R45L`(58.7) `Q102L`(57.5, V99I 背景) `E46L`(23.7)（sc_rmsd Å，ipTM 0.1–0.2）。
   界面极性网络对姿态关键；与 K43L/K43M 的低扰动(1.4–1.7 Å)形成对比。**“埋藏界面极性→疏水”只在少数位点可行。**
2. `w3L_T58I`：ifH 47.37 / surfH 0.39 **两项都过**，但 `ipsae 0.4826 < 0.6`（ipTM 0.77、sc_rmsd 4.08）→ 14/15。位置 58 体积增长破坏界面几何。
3. **背景高度敏感**：同一个 `102→L` 在 `V99L` 背景 15/15（`w3L_Q102L`），在 `V99I` 背景直接崩（`w3_Q102L` 57.5 Å）。
4. `w4_K43L_V5T`（r3surf + K43L + V5T）：ifH 47.37 / surfH 0.38 都过，但 `ipsae 0.475 < 0.6` → 14/15；
   而同样的 V5T 在 `E57L+V99I+E102Q` 背景（`w2_K43L_V5T`）却是 15/15 → 表面降疏水突变**同样受背景影响**。
5. 未改 seed：6/15（sc_rmsd 18.4、ipTM 0.31），与 panel50 一致。

---

## 6. 反例辨析：`E102Q+K43L` 的算术

主会话反馈曾按 `4/11→5/11=45.45` 估计极简版 `E102Q+K43L` 会过线。**本地精确代理实测 `E102Q` 的界面集合大小是 22、疏水 8**
（`%cdr 13/22=0.5909` 亦印证分母 22；证据 `proxy/calib-relaxed.json`），即 `36.36 = 8/22`；
加一个疏水界面残基 → `9/22 = 40.9 < 45`，**算术上不够**。对应候选 `w5_E102Q_K43L` 因截止前排期未跑完（§9），此处以代理证据记录。

---

## 7. 完整候选总表

全部 37 条已评分候选的 15 项明细见 `workers/routeB-conservative/results-all.tsv`。通过分布：
```
15/15 : 5 条
14/15 : 12 条
13/15 : 2 条
 9/15 : 1 条
 8/15 : 1 条
 6/15 : 9 条
 5/15 : 1 条
 4/15 : 3 条
 3/15 : 2 条
 2/15 : 1 条
```
```
15/15  w2_K43L_V5T                ifH= 47.83 surfH=  0.4 ipTM=0.85 ipsae=0.676097 rmsd=1.95 fail=-
15/15  w3L_K43L                   ifH=  50.0 surfH= 0.39 ipTM=0.86 ipsae=0.701131 rmsd=1.65 fail=-
15/15  w3L_Q102L                  ifH= 47.62 surfH=  0.4 ipTM=0.84 ipsae=0.666351 rmsd=1.85 fail=-
15/15  w3_K43L                    ifH=  50.0 surfH= 0.39 ipTM=0.86 ipsae=0.69855 rmsd=1.73 fail=-
15/15  w4_K43M                    ifH=  45.0 surfH= 0.38 ipTM=0.87 ipsae=0.722645 rmsd=1.39 fail=-
14/15  rB02_E102Q                 ifH= 36.36 surfH=  0.4 ipTM=0.88 ipsae=0.749154 rmsd=1.32 fail=interface_hydrophobicity
14/15  rB03_S53N                  ifH= 39.13 surfH=  0.4 ipTM=0.89 ipsae=0.770679 rmsd=1.57 fail=interface_hydrophobicity
14/15  rB04_V99I_E102Q            ifH=  38.1 surfH=  0.4 ipTM=0.87 ipsae=0.724535 rmsd=1.37 fail=interface_hydrophobicity
14/15  rB05_E57L_V99I_E102Q       ifH=  45.0 surfH= 0.41 ipTM=0.87 ipsae=0.730544 rmsd=1.3 fail=surface_hydrophobicity
14/15  rB06_E57L_A75S_V99I_E102Q  ifH= 42.86 surfH= 0.38 ipTM=0.86 ipsae=0.706546 rmsd=1.52 fail=interface_hydrophobicity
14/15  rB07_E57L_A75S_V99L_E102Q  ifH= 42.86 surfH= 0.37 ipTM=0.87 ipsae=0.716865 rmsd=1.66 fail=interface_hydrophobicity
14/15  rB08_E57Q_V99I_A101S_E102Q ifH= 30.43 surfH= 0.39 ipTM=0.87 ipsae=0.711899 rmsd=1.74 fail=interface_hydrophobicity
14/15  w2_T58I_V5T                ifH=  50.0 surfH= 0.43 ipTM=0.82 ipsae=0.614486 rmsd=2.24 fail=surface_hydrophobicity
14/15  w3L_T58I                   ifH= 47.37 surfH= 0.39 ipTM=0.77 ipsae=0.48259 rmsd=4.08 fail=ipsae
14/15  w4_K43I                    ifH= 47.62 surfH= 0.41 ipTM=0.86 ipsae=0.714441 rmsd=1.45 fail=surface_hydrophobicity
14/15  w4_K43L_V5T                ifH= 47.37 surfH= 0.38 ipTM=0.76 ipsae=0.475201 rmsd=3.6 fail=ipsae
14/15  w4_K43W                    ifH= 41.67 surfH= 0.39 ipTM=0.86 ipsae=0.703215 rmsd=1.73 fail=interface_hydrophobicity
13/15  rB09_S53N_E57L_A75S_V99I   ifH= 47.37 surfH= 0.42 ipTM=0.85 ipsae=0.69756 rmsd=2.38 fail=interface_shape_comp,surface_hydrophobicity
13/15  w4_K43V                    ifH= 42.11 surfH=  0.4 ipTM=0.79 ipsae=0.529369 rmsd=2.92 fail=ipsae,interface_hydrophobicity
 9/15  w3_E46L                    ifH= 53.85 surfH= 0.42 ipTM=0.69 ipsae=0.408931 rmsd=23.68 fail=sc_rmsd,pdockq2,external_iptm,external_pae,ipsae,surface_hydrophobicity
 8/15  w3L_E52L                   ifH= 43.75 surfH= 0.42 ipTM=0.57 ipsae=0.068261 rmsd=5.78 fail=pdockq2,external_iptm,external_ptm,external_pae,ipsae,surface_hydrophobicity,interface_hydrophobicity
 6/15  rB01_seed                  ifH=  61.9 surfH= 0.42 ipTM=0.31 ipsae=0.014206 rmsd=18.4 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity
 6/15  w2_K43L_T58I               ifH= 58.33 surfH= 0.48 ipTM=0.23 ipsae=0.011191 rmsd=12.5 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity
 6/15  w3L_R45L                   ifH=  50.0 surfH= 0.36 ipTM=0.09 ipsae=0.0 rmsd=59.11 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp
 6/15  w3_E44L                    ifH=  45.0 surfH=  0.4 ipTM=0.12 ipsae=0.0 rmsd=57.34 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp
 6/15  w3_E44V                    ifH= 59.09 surfH= 0.38 ipTM=0.12 ipsae=0.0 rmsd=56.08 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr
 6/15  w3_E52V                    ifH= 57.14 surfH= 0.42 ipTM=0.1 ipsae=0.0 rmsd=54.86 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,surface_hydrophobicity
 6/15  w3_K43F                    ifH= 57.14 surfH= 0.43 ipTM=0.35 ipsae=0.012433 rmsd=12.21 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity
 6/15  w3_Q102L                   ifH= 52.38 surfH= 0.39 ipTM=0.13 ipsae=0.0 rmsd=57.53 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp
 6/15  w3_T58I                    ifH= 52.94 surfH=  0.4 ipTM=0.17 ipsae=0.0 rmsd=63.79 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts
 5/15  w3_E52L                    ifH= 53.85 surfH= 0.42 ipTM=0.1 ipsae=0.0 rmsd=56.33 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity
 4/15  w3L_E44L                   ifH= 47.37 surfH= 0.43 ipTM=0.11 ipsae=0.0 rmsd=53.82 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity
 4/15  w3_R45L                    ifH= 37.04 surfH= 0.44 ipTM=0.1 ipsae=0.0 rmsd=58.67 fail=sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity
 4/15  w3_T33I                    ifH= 45.45 surfH= 0.42 ipTM=0.11 ipsae=0.0 rmsd=51.99 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity
 3/15  w3_E44I                    ifH= 57.14 surfH= 0.41 ipTM=0.16 ipsae=0.0 rmsd=55.87 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity
 3/15  w3_E44I                    ifH= 57.14 surfH= 0.41 ipTM=0.16 ipsae=0.0 rmsd=55.87 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity
 2/15  w4_K43Y                    ifH= 42.31 surfH= 0.42 ipTM=0.18 ipsae=0.0 rmsd=55.32 fail=sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity
```

---

## 8. 证据文件路径

- 候选定义: `workers/routeB-conservative/candidates-batch-*.json`
- 设计结构: `workers/routeB-conservative/designs/<id>/design.pdb`（+ `design.design.json` 记录突变/能量）
- 评分产物: `workers/routeB-conservative/reward-0N/{metrics.json,reward-report.json,candidates/<id>/...}`
- 汇总: `workers/routeB-conservative/{results-all.tsv,passing-15.json,aggregate.py,export_table.py,gen_result.py}`
- 代理打分: `workers/routeB-conservative/proxy/*`；运行日志: `workers/routeB-conservative/logs/*`

---

## 9. Pending / 未完成 / 环境问题（如实）

- `reward-04b` 6 条仅完成 1 条（`w4_K43L_V5T`），其余 5 条在截止前**仍 pending**：宿主 load average ≈1000（A 路线 + 其他作业共同所致），
  Rosetta `pr_relax` 被严重拖慢。`reward-04c` 6 条完成 2 条，其余 pending。
- `reward-05a/05b/05c`、`reward-06a/06b/06c` 已生成候选定义但**未开跑**（04:20Z 停止新评分队列以守住 04:30Z 停止开新计算的约束）。
- pending 的候选可按任务规定用**同一候选文件 + 同一 `--output`** 再调 `reward` 续跑（已算过的不重算）。
- GPU 协调：本 run 默认 context 的 `host=GPU-node005-2404` 锁命名空间被占用、只剩 4/6 号卡且空闲显存 <20 GB，
  三个 reward 一度 `waiting_gpu` >10 min；按任务许可改用 `workers/routeB-conservative/context-local.json`（仅把 host 改为 `socket.gethostname()`），
  与 A 路线同一命名空间后恢复并发。**未修改 `context.json` 与任何旧 run。**

---

## 10. 结论与下一步建议

- **15/15 是结构筛选结论，不是实验结合证据。** 本路线最有价值的产出是一条可复现的**保守**改造路径：
  在已有 14/15（缺 ifH）的背景上，选一个**埋在界面、不被判为表面**的极性位点换成**小疏水**（K43→L/M），
  把 ifH 顶过线而 surfH 留在 ≤0.40。
- 该杠杆**位点/侧链高度特异**：CDR2/邻近框架几乎全部毁姿态；K43 仅 L/M 过线；表面降疏水突变（V5T 等）也受背景影响。
- 下一步建议：
  1. 用 §1.1 代理系统扫描**同族 VHH 的 CDR 邻近框架“埋藏界面极性位点”**，建全可行位点表后再送 fresh reward；
  2. 对已过 15/15 的候选做**正交可开发性/稳定性**检查与实验表达-结合验证（本路线未做）；
  3. 用更长 relax 或多次采样复核 `w3L_T58I`、`w4_K43L_V5T` 的 ipsae 损失是姿态问题还是采样噪声。

