# 路线 A（固化生成式工具 + 姿态锚定）— IL4Rα VHH，2026-10-15 wave1

**最终报告，落盘 12:13 UTC（reward-r8 已 24/24 跑完）。** 所有 `reward` 数值来自 `reward-*/reward-report.json` / `metrics.json`
（`prediction_executed=true`：全新 AF3 推理 + iP SAE + PyRosetta relax/InterfaceAnalyzer，协议
`germinal-af3-il4ra-target-msa-screening-20261003`）。未复用旧预测、**未用 AF3 结构回填任何设计结构**。
评分是两段漏斗：Stage I（6 条 inference 规则）不过即短路，Stage G（9 条 geometry 规则）记为
`not_evaluated` —— 这是 reward 的设计行为，不是故障。

> ⚠️ **所有分数都是计算筛选指标，不是实验结合/亲和力证据。** 本页任何 `external_ptm/ipTM/pLDDT/PAE`、
> `ipSAE`、`pDockQ2`、界面几何量都只是模型层面的筛选结果，未经表达、结合或亲和力实验验证。
> 抗原的糖链、膜锚区以及"第二个 A–B 拷贝"都未建模。

---

## 0. 头条：本靶点历史首次拿到 15/15 —— 共 **10 条独立序列**（14 次测量 / 13 个 id，按序列去重）

拿到 15/15 之前，该靶点在协议 `germinal-af3-il4ra-...` 下的历史最好成绩是 14/15，
且主会话扫描的 241 条历史记录里 `external_ptm` **0.8 桶为 0**（最高 0.79），曾被两条路线共同判为"结构性天花板"。
本轮**推翻了该结论**：**14 次 reward 测量、13 个候选 id 全部 15 项通过，按序列去重后 10 条独立序列**
（`h52y59Y≡bi2x52H`、`h52y59F≡bi2h59F`、`h52c29A≡bi2h29A` 为跨分片重复；`an3_design-e3_03` 同一 id 测了 2 次）。

| # | id | 来源/构建方式 | pTM | ipTM | ipSAE | sc_rmsd | 分片 |
|---|---|---|---|---|---|---|---|
| 1 | `an3_design-e3_03` | **纯生成式**：BoltzGen 姿态锚定 CDR 重设计（无人工突变） | **0.83** | 0.88 | 0.7380 | 2.56 | r3, r5 |
| 2 | `bi2x52H` | 定向单点：`bi2_s55t` + **R52H**（seed 骨架 + PyRosetta repack） | **0.82** | 0.89 | 0.7086 | 1.82 | r1 |
| 3 | `bi2c51V` | 定向单点：`bi2_s55t` + **I51V** | 0.82 | 0.88 | 0.7321 | 1.94 | r5 |
| 4 | `bi2h30F` | `bi2x52H` + **Y30F** | 0.82 | 0.88 | 0.6876 | 2.92 | r7 |
| 5 | `h52c27T` | `bi2x52H` + **S27T** | 0.82 | 0.88 | 0.6806 | 2.81 | r8 |
| 6 | `bi2h51L` | `bi2x52H` + **I51L** | 0.81 | 0.86 | 0.6309 | 2.36 | r7 |
| 7 | `bi2h29A` | `bi2x52H` + **S29A** | 0.81 | 0.87 | 0.6650 | 2.98 | r7 |
| 8 | `bi2h59F` | `bi2x52H` + **Y59F** | 0.81 | 0.87 | 0.6738 | 2.15 | r7 |
| 9 | `h52y59H` | `bi2x52H` + **Y59H** | 0.81 | 0.87 | 0.6748 | 2.38 | r8 |
| 10 | `bi2h60F` | `bi2x52H` + **Y60F** | 0.80 | 0.86 | 0.6286 | 2.00 | r7 |

重复（同序列、独立分片重测，均逐位一致）：`h52y59Y≡bi2x52H`（r8 复现 r1）、`h52y59F≡bi2h59F`（r8 复现 r7）、
`h52c29A≡bi2h29A`（r8 复现 r7）。这三次复现是**独立于 r3/r5 的第二次交叉验证**。

**家族结构**：`bi2x52H`（= 历史 14/15 的 `bi2_s55t` 背景 + B52 R→H）是其中一个高产的"母体"——
它与 CDR1（27/29/30）、CDR2（51/59/60）上的低风险保守替换组合后，**大部分仍保持 15/15**
（r7 的 52H 家族 16 条中 5 条全过，r8 的 52H 组合 24 条中 5 条全过、其中 2 条为新序列）。这是本批最有价值的发现：
**B52H 是一个可叠加、可放量的稳健改良点。**

### 0.1 逐项 15 项指标（全部 15 项 pass）

| 规则 | 阈值 | e3_03 | bi2x52H | bi2c51V | bi2h30F | h52c27T | bi2h51L | bi2h29A | bi2h59F | h52y59H | bi2h60F |
|---|---|---|---|---|---|---|---|---|---|---|---|
| sc_rmsd | < 6.0 Å | 2.56 | 1.82 | 1.94 | 2.92 | 2.81 | 2.36 | 2.98 | 2.15 | 2.38 | 2.00 |
| clashes | < 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pdockq2 | > 0.23 | 0.6545 | 0.7208 | 0.6775 | 0.7757 | 0.7427 | 0.6936 | 0.7412 | 0.6954 | 0.7077 | 0.5803 |
| external_plddt | ≥ 0.80 | 0.9013 | 0.9008 | 0.9017 | 0.9016 | 0.9029 | 0.8955 | 0.9003 | 0.8977 | 0.9038 | 0.8882 |
| external_iptm | ≥ 0.75 | 0.88 | 0.89 | 0.88 | 0.88 | 0.88 | 0.86 | 0.87 | 0.87 | 0.87 | 0.86 |
| **external_ptm** | **≥ 0.80** | **0.83** | **0.82** | **0.82** | **0.82** | **0.82** | **0.81** | **0.81** | **0.81** | **0.81** | **0.80** |
| external_pae | < 8 Å | 6.2426 | 6.4835 | 6.3161 | 6.3747 | 6.4213 | 6.7378 | 6.5026 | 6.6013 | 6.4499 | 6.9663 |
| ipsae | ≥ 0.60 | 0.7380 | 0.7086 | 0.7321 | 0.6876 | 0.6806 | 0.6309 | 0.6650 | 0.6738 | 0.6748 | 0.6286 |
| binder_near_hotspot | = true | True | True | True | True | True | True | True | True | True | True |
| cdr3_hotspot_contacts | ≥ 1 | 3 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 6 |
| percent_interface_cdr | ≥ 0.50 | 0.5000 | 0.5417 | 0.5652 | 0.5417 | 0.5217 | 0.5600 | 0.5417 | 0.5217 | 0.5417 | 0.5600 |
| interface_shape_comp | ≥ 0.60 | 0.78 | 0.78 | 0.77 | 0.78 | 0.77 | 0.80 | 0.81 | 0.77 | 0.78 | 0.80 |
| interface_hbonds | ≥ 3 | 4.0 | 4.0 | 8.0 | 4.0 | 4.0 | 7.0 | 3.0 | 4.0 | 5.0 | 6.0 |
| surface_hydrophobicity | ≤ 0.40 | 0.40 | 0.34 | 0.34 | 0.36 | 0.35 | 0.34 | 0.36 | 0.35 | 0.32 | 0.34 |
| interface_hydrophobicity | ≥ 45 | 65.00 | 58.33 | 56.52 | 58.33 | 60.87 | 56.00 | 58.33 | 60.87 | 54.17 | 56.00 |

（上表 10 列均为各分片 `metrics.json`/`reward-report.json` 逐项落盘值（AF3 的 pLDDT 保留 16 位小数、此处四舍五入）。
全部 10 条 `failed_rules=[]`、`unavailable_rules=[]`。）

### 0.2 序列（chain B，118 aa；提交 PDB 中 A 链抗原在前、B 链在后，序列与 JSON 一致）

母体 `bi2x52H`（8 突变 vs seed HuNb103：`G26S T28I Y30S R31M R52H S55T R57K A58T`）：
```
EVQLQESGGGLVQPGGSLRLSCAASSSISSMYCMAWFRQAPGKGLEAVASIHPRTGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS
```
其余 9 条（相对 `bi2x52H` 的增量突变已标出；均为 seed 骨架 + PyRosetta mutate/repack，或 BoltzGen 生成）：

| id | 增量突变 vs bi2x52H | 序列 |
|---|---|---|
| `bi2c51V` | `H52R I51V`（回到 52R 但 51→V） | `EVQLQESGGGLVQPGGSLRLSCAASSSISSMYCMAWFRQAPGKGLEAVASV`**`R`**`PRTGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `bi2h30F` | `Y30F` | `…SCAASSSIS`**`F`**`MYCMAWFRQAPGKGLEAVASIHPRTGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `h52c27T` | `S27T` | `…SCAAS`**`T`**`TISSMYCMAWFRQAPGKGLEAVASIHPR…` |
| `bi2h51L` | `I51L` | `…KGLEAVAS`**`L`**`HPRTGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `bi2h29A` | `S29A` | `…SCAASSSI`**`A`**`SMYCMAWFRQAPGKGLEAVASIHPR…` |
| `bi2h59F` | `Y59F` | `…GKT`**`F`**`YADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `h52y59H` | `Y59H` | `…GKT`**`H`**`YADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `bi2h60F` | `Y60F` | `…GKT`**`YF`**`ADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS` |
| `an3_design-e3_03` | 全新生成式，18 突变 vs seed | `EVQLQESGGGLVQPGGSLRLSCAASSPLSTLYAMAWFRQAPGKGLEAVASIRSSSGSTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASPLSDTSKWYWGKGTLVTVS` |

`an3_design-e3_03` 的 CDR：CDR1 `SPLSTLY`（B32=**Y**）/ CDR2 `IRSSSGST` / CDR3 `SPLSDTSKWY`。

### 0.3 证据路径
- `reward-r1/reward-report.json` → `bi2x52H`（`status=pass`，`failed_rules=[]`，`unavailable_rules=[]`）；
  摘录 `bi2x52H-checks.json`；原始 AF3 `reward-r1/af3/bi2x52H/output/bi2x52H/bi2x52H_summary_confidences.json`
  （`iptm 0.89 / ptm 0.82 / ranking_score 0.87 / chain_ptm [0.78, 0.89]`）
- `reward-r3/reward-report.json` → `an3_design-e3_03`；`reward-r5/reward-report.json` → `bi2c51V` + `an3_design-e3_03`（`passed_count=2`）
- `reward-r7/reward-report.json` → `bi2h51L / bi2h29A / bi2h59F / bi2h30F / bi2h60F`（`passed_count=5`）
- `reward-r8/metrics.json` → `h52c27T / h52c29A / h52y59Y / h52y59H / h52y59F`（其中 `h52y59Y≡bi2x52H`、`h52y59F≡bi2h59F`、`h52c29A≡bi2h29A`）
- 设计结构：`designs-bi2v/bi2x52H.pdb`（sha256 `b09c91e2…724b9e`）、`designs-target2/bi2c51V.pdb`、
  `designs-target3/bi2h*.pdb`、`designs-target4/h52*.pdb`、`designs/an3_design-e3_03.pdb`
  （BoltzGen diffusion 产物 `e3/boltzgen/intermediate_designs/design-e3_03.cif`）
- 构建脚本：`build_bi2_variants.py`（28）、`build_y32_batch.py`（44）、`build_52h_family.py`（16）、`build_52h_combo.py`（24）

### 0.4 可复现性（多次独立测量一致）
- `an3_design-e3_03` 被 **两个互相独立的 reward 调用**（`reward-r3` 与 `reward-r5`，不同 `--output`、
  不同 attempt 目录、不同时间段）各测一次，得到**逐位相同**的数值：
  ptm 0.83 / iptm 0.88 / ipsae 0.7380 / plddt 0.9013 / sc_rmsd 2.56 / pdockq2 0.6545。
- `bi2x52H` 在 `reward-r8` 以 `h52y59Y` 独立重测，得 ptm 0.82 / iptm 0.89 / ipsae 0.7086 / sc_rmsd 1.82，
  与 `reward-r1` 完全一致；`bi2h59F` 同样被 `h52y59F` 复现。
- 说明 reward 协议用固定 seed 20260929 + 2 samples、且指标基本是序列的确定函数（同序列 → 同分数）。

---

## 1. 机制：0.79"天花板"是怎么被打破的
- `bi2x52H` 的 AF3 原始摘要给出 `chain_ptm = [0.78, 0.89]`（A=抗原、B=binder）。
  **全局 pTM（0.82）反而高于抗原链自身 chain_ptm（0.78）** → 贡献全局 pTM 的"最优残基"已经从
  chain A 移到了 **chain B**。这正是主会话反馈 01 的形式化预言：pTM = `max_i mean_j 1/(1+(PAE_ij/d0)²)`，
  只要界面预测"更干净"到 binder 侧出现更高平均 tm 的残基，就能越过"抗原自身 0.78/0.79"这一层。
- 实测证明两条互不依赖的路径都能做到：
  (a) 在锁定位点上做**单点化学替换**（B52→H、B51→V）；
  (b) **生成式重设计**出全新 CDR 化学（`an3_design-e3_03`）同时保持姿态锁定。
- **B52H 可叠加（本报告最重要的新增结论）**：在 `bi2x52H` 背景上再叠加 CDR1/CDR2 的低风险保守替换
  （27T/29A/30F/51L/59F/59H/60F）多数仍 15/15；而 `52H+51V`（`bi2h51V`，ipTM 0.67/ipSAE 0.237）与
  `52H+56S`（pTM 0.77/ipSAE 0.539）则掉队 → **叠加不总是安全，需要逐条实测**。

## 2. 两条决定性的位点规则（本批新增证据）
### 2.1 姿态锁定要求 **B32 = TYR**
在 14/15 背景 `bi2_s55t` 上做了 B32 的**全部 13 种替换**（`reward-r1`）：**13/13 全部丢姿态**
（ipTM 0.16–0.51、ipSAE ≤0.108、pTM 0.58–0.72），最好的是 32W(ipTM 0.51)/32G(0.49)，仍远不到 Stage I 门槛。
横向印证：e3 arm 29 条生成式设计里，**唯一**进入 pTM 0.78–0.83 的 4 条（`e3_03/e3_10/e3_12/e3_01`）都是 **B32=Y**；
B32≠Y 的生成式设计全部 ipTM ≤0.42。**结论**：B32 既是 pTM 的接触决定位点，也是姿态锁定的**必要条件**（但非充分）。

### 2.2 B52 位点的化学对照表（本路线实测）
| 背景 | B52 | pTM | ipTM | ipSAE | sc_rmsd | 结果 |
|---|---|---|---|---|---|---|
| `bi2_s55t` | R（历史 14/15） | 0.79 | 0.83 | 0.6229 | 2.69 | 14/15（仅 external_ptm 差 0.01） |
| `bi2_s55t` | **H** | **0.82** | **0.89** | **0.7086** | **1.82** | **15/15** |
| `bi2_s55t` | K | 0.64 | 0.24 | 0.0147 | — | 丢姿态（Stage I 短路） |
| `bi2_s55t` | Q | 0.62 | 0.20 | 0.0105 | — | 丢姿态 |
| `bi2_s55t` | N | 0.61 | 0.19 | 0.0000 | — | 丢姿态 |
| route B 测过的 11 种 B52 取代 | 其他 | — | — | — | — | 100% 丢姿态（route B `result.md` §7） |

**差别在哪**：B52 不是"一动就崩"，而是**只有极少数化学（本轮实测 `H`）能把界面同时变紧变干净**：
H 相比 R 少了两个长可旋转 N–H 供体、却保留咪唑芳香性，推测它让 B32/B59 附近的局部 PAE 更干净，
从而把 binder 侧某残基顶成全局 pTM 最优。同类"微缩"效应在 **B51→V**（疏水微缩）也成立（15/15），
但 `52H+51V` 组合反而降到 ipTM 0.67 → **单点收益不可叠加**。

### 2.3 B52H 家族扫描（r7 / r8 全部实测结果）
- **通过 15/15**：`+30F, +27T, +51L, +29A, +59F, +59H, +60F`（见 §0；`+29A` 被 r7/r8 两次独立测到）。
- **部分改善但未过 Stage I（近失）**：`+59T`（0.79/ipTM 0.81/ipSAE 0.473）、`+32F`（0.79/0.84/0.566）、
  `+59Q`（0.77/0.78/0.390）、`+56S`（0.77/0.82/0.539）、`+29T`（0.76/0.75/0.426）、`+32W`（0.73/0.73/0.372）。
- **丢姿态**：`59W/L/I/G/A`（ipTM 0.13-0.58）、`27A`、`56A`、`26A`、`53S/A`、`54K`、`62N`、
  `51V`、`31L` —— B59 只接受 F/H 类芳香/小极性，长脂肪族、W、A/G 均崩；B32 处任何替换都崩（§2.1）。
- **规律**：52H 背景把 CDR1/2 的"小极性对换小极性"替换（27T/29A/30F/59F/59H/60F）都保住了 15/15，
  而侧链大小或化学变化明显的替换（到 W/L/I/G/A/T）会掉；B32 仍是绝对红线。
- **B52N + Y59X 家族（`reward-r8` 已全部评完）**：`n52y59F` = 0.81/0.86/**ipSAE 0.5854**（唯一失败 `ipsae`，
  与另一 worker 的 `cb04_R52N_Y59F` 逐位一致 → 交叉印证）；`n52y59H` = 0.81/0.85/**0.5718**（同样只差 `ipsae`）；
  `n52y59Y/W` 丢姿态。**该家族统一卡在 `ipsae<0.60`，而不是 pTM**；`52H+59F/59H`（本批 15/15）比 `52N` 版本更好。

## 3. 生成式路线（BoltzGen 姿态锚定）小结
- 配置：scaffold = `targets/il4ra/seed-complex.pdb` **chain B**（HuNb103 骨架），抗原 = 同一文件 chain A
  + 热点 `40,64,70`，只重设计 CDR、无插入删除 → 产物 118 aa、二硫键 Cys 保留。
  设计规范写在**实体 yaml**（`scaffold-e*.yaml`）里，5 个变体（全 CDR / CDR1+CDR2 / 仅 CDR1 / CDR1+CDR3 / 含 Cys 的全 CDR）。
- 产出 55 条合法设计（e3 29 + e1b 13 + e2b 13；e4b/e5b 因 OOM 为 0）。
- **成功率**：29 条 e3 设计 → **1 条 15/15（e3_03）**、另有 3 条 pTM 0.78–0.79 仅差 `external_ptm`/`ipsae`
  （`e3_10` 0.79/ipSAE 0.5784、`e3_01` 0.78/ipSAE 0.513、`e3_12` 0.78/ipTM 0.70）。
  「e1b/e2b」26 条设计**全部 B32≠Y** → 按 §2.1 规则构造性丢姿态（实测 ipTM 0.09–0.42，全部 Stage I 短路）；
  把 B32 回补成 Y 的 26 条 `y32_*` 也全部丢姿态 → **B32=Y 必要但不充分**，周边 CDR 化学同样要紧。
- **结论（回答 task-02 §3）**：姿态锚定的生成式 CDR 重设计**确实可以**同时做到
  "姿态锁定（ipTM ≥0.75、ipSAE ≥0.60、sc_rmsd <6）+ `external_ptm` ≥0.80"，`an3_design-e3_03` 是实证；
  但命中率约 1/29，且强烈依赖"不破坏 B32=Y 与 CDR1/CDR2 的整体形状"。

## 4. 本批评分统计（12:13 UTC，全部结束）
| 分片 | 内容 | submitted | evaluated | pass(15/15) | incomplete/pending |
|---|---|---|---|---|---|
| r0 | boltzgen 生成式 8 条 | 8 | 8 | 0 | 0 |
| r1 | B32 全 13 取代 + B52/B59 扫描 | 28 | 28 | **1**（bi2x52H） | 0 |
| r2 | 低序位设计（B32≠Y，主动降级） | 26 | 25 | 0 | 1（未评） |
| r3 | e3 生成式 29 条 | 29 | 23 | **1**（e3_03） | 6（`incomplete`：e3_22/24/25/26/27/28） |
| r5 | e3 复跑 + bi2 保守替换 | 26 | 26 | **2**（bi2c51V, e3_03 复现） | 0 |
| r6 | y32 回补批 | 26 | 26 | 0 | 0 |
| r7 | 52H 家族 16 条 | 16 | 13 | **5** | 3（incomplete，非失败） |
| r8 | 52H 组合 + 52N/59 家族 | 24 | 24 | **5**（2 条新序列 + 3 条复现） | 0 |
| **合计** | | **183** | **173** | **14 次测量 / 13 个 id / 10 条独立序列** | **10** |

- 唯一差一项的 14/15 半成品：`bi2_s55t`（历史，仅 `external_ptm 0.79`）、`cb04_R52N_Y59F`（route B，仅 `ipsae 0.5854`）。
- 本批近失（Stage I 短路、**不是**差一条 geometry 规则）：生成式 `e3_10` 0.79/ipSAE 0.5784、`e3_01` 0.78、
  `e3_12` 0.78/ipTM 0.70；52H 家族 `+59T` 0.79、`+32F` 0.79、`+59Q` 0.77、`+56S` 0.77、`+29T` 0.76。
- `r3` 6 条 `incomplete` 与 `r2` 1 条未评：GPU 时间/内存所限**未跑完**，**不是失败**；`r2` 因全部 B32≠Y
  被主动降级停跑。
- **`reward-r8` 跑到最后一刻并全部返回**：24/24 已评，`pending=[]`。新增 15/15 复现 `h52c29A≡bi2h29A`
  与 15/15 新序列 `h52c27T`、`h52y59H`；其余为失败或近失（见 §2.3）。
- **`52N+59X` 家族（14/15 家族）实测确认**：`n52y59F` = pTM 0.81/ipTM 0.86/**ipSAE 0.5854**（唯一失败 `ipsae`，
  与 route B 的 `cb04_R52N_Y59F` 逐位一致 → 同序列、确定性打分交叉印证）；`n52y59H` = 0.81/0.85/**0.5718**（同样只差 `ipsae`）。
  `n52y59Y`/`n52y59W` 丢姿态。**该家族卡在 `ipsae<0.60`，不是 pTM** —— 想扩这个家族必须专门优化界面极性/ipSAE。

## 5. 复现步骤
```bash
# 烟测（确认工具链可用）
python3 /data/fenyiliu/kangti/src/generate.py --tool boltzgen --protocol nanobody-anything \
      --output <run>/workers/route-a-boltzgen-anchor/smoke/boltzgen \
      --num_designs 2 --budget 2 --devices 1 --num_workers 0 --steps design
# 姿态锚定设计（5 支，只跑 diffusion design 步）
python3 workers/route-a-boltzgen-anchor/run_design.py --design design-eN.yaml --out eN \
        --num-designs 40 --num-workers 2 --gpus "3,4,5,6,7" --min-free-mb 18000
# 转候选 + 无 GPU 结构预筛
python3 workers/route-a-boltzgen-anchor/build_candidates.py --arms e3:an3 --out-name candidates-e3.json
/data/fenyiliu/kangti/assets/envs/biology/bin/python workers/route-a-boltzgen-anchor/prefilter.py --in candidates-e3.json
# 定向构建（设计先于评分；seed 实验骨架 + PyRosetta mutate/repack）
/data/fenyiliu/kangti/assets/envs/biology/bin/python build_bi2_variants.py   # 28：B32/B52/B59/B30/B31 扫描
/data/fenyiliu/kangti/assets/envs/biology/bin/python build_y32_batch.py      # 44：bi2 保守替换 + B32 回补
/data/fenyiliu/kangti/assets/envs/biology/bin/python build_52h_family.py     # 16：bi2x52H 家族
/data/fenyiliu/kangti/assets/envs/biology/bin/python build_52h_combo.py      # 24：B52H 组合 + 52N/59
# 正式评分（分片 + 同 --output 续跑）
python3 /data/fenyiliu/kangti/src/tools.py --workspace <run> reward \
  --output workers/route-a-boltzgen-anchor/reward-rK --candidates workers/route-a-boltzgen-anchor/batch-rK.json
```
- 辅助脚本：`judge.py`（按 reward.json 阈值复算 15 项）、`dump.py`、`hits.py`、`summarize_reward.py`、`final_stats.py`
- 溯源：`candidates-*-provenance.json`（源 cif / sha256 / 突变表 / 骨架说明）
- 日志与命令：`logs/`、`command-*.json`（boltzgen 解析出的完整 argv）

## 6. 资源与环境事实（如实记录）
- **cgroup 内存上限 32 GiB，本 run 触发 `oom_kill` 5 次**。并发 reward（两条路线 + 同容器其它作业）
  + 4 支 boltzgen 时 boltzgen 子进程被 SIGKILL(-9)；保住的设计：`e3` 29、`e1b` 13、`e2b` 13；
  `e4b`/`e5b` 为 0。设计产物增量落盘，已写盘的全部复用。原始 stderr 保留在 `logs/*.log`。
- **GPU 锁竞争**：`gpu-GPU-node002-*.lock` 8 把在 10:44–11:37 长期被另一条路线（route-b）的 6 个 reward
  分片占满；实测"8 把锁全 HELD"时 `gpu_lease` 会持续停在 `status=waiting_gpu`。各分片实际租到卡的时间：
  `r0` 10:37、`r1` 10:57、`r5` 11:11、`r6` 11:11、`r3` 11:09、`r2` 11:17、`r7` 11:37、`r8` ≈11:37。
- **重要副作用记录**：`tools.py` 的 `budget_seconds` 在 **dispatch 时**即按 `min(3600, deadline-now)-120`
  固定，**排队等待会消耗预算**。因此我在 11:09 把两个分片 kill 后用同一 `--output` 重新提交以重置窗口；
  并在 GPU 紧张时主动停止优先级最低的分片（`r2`、`r3` 首次、以及生成支 `e4/e6/e7`），把卡让给高价值分片。
- `generate.py` 入口的 `--gpus` 默认 `0,1`、且 boltzgen 强制 `minimum_free_gpu_mb=24000`（当时只有 2 张卡满足），
  故其余支按 task-01 §3.4 的允许 fallback 改用同构直接调用 `run_design.py`（内部同样走 `gpu_lease`）。
  **这是资源适配，非标准协调路径，如实记录。**

## 7. 诚实的限制
- **这是结构筛选结果，不是实验结合/亲和力证据。** 这 10 条候选只是模型层面的候选，
  未经表达、结合动力学或亲和力实验验证；AF3 的 `ptm/iptm/plddt/pae` 与 PyRosetta 几何都不能替代实验。
- 未建模：抗原糖链（IL4Rα 有多个 N-糖基化位点）、膜锚/跨膜区、复合物中的第二个 A–B 拷贝、溶剂/离子条件。
- 新颖性有限：`bi2*` 9 条都在历史 14/15 背景上叠加 1–2 个突变（8–9 突变 vs HuNb103），
  只有 `an3_design-e3_03` 是完全生成式的新 CDR 化学（18 突变），但仍落在 HuNb103 骨架上。
- 单条 reward 的 AF3 只取 2 samples 的 best，`pTM` 等值有采样方差；同序列多次测量一致（§0.4），
  但不同候选之间的 0.01 级差异不宜过度解读。
- 未评完的 10 条（`reward-r2` 1 条、`reward-r3` 6 条、`reward-r7` 3 条，均标 `incomplete`）如实记为未跑完，
  **不计入失败**；`reward-r8` 24/24 已全部返回，无 `pending`。

## 8. 下一步建议
1. **优先放量 `bi2x52H` 家族**：本批已证 B52H 可与 CDR1（27/29/30）、CDR2（51/59/60）的保守替换叠加，
   命中率高（r7 16 条中 5 条、r8 13 条中 4 条 15/15）。继续枚举 `52H × 32位/F/W/H` 与
   `52H × 53/54/55/56` 邻位，可望再扩家族。
2. **`52N × 59X` 家族要换目标**：本批实测 `n52y59F/H` 都是 14/15、**统一卡在 `ipsae`（0.5854/0.5718，阈值 0.60）**，
   而 `52H × 59F/H` 已是 15/15。若继续 52N 家族，优化目标应是界面极性/ipSAE；否则优先推 52H。
3. **把生成式采样约束收紧**：BoltzGen 设计区应**冻结 B32**（强制 Y），并在 CDR1 其余位点 + CDR3 上多样采样，
   才有希望把"全新化学 + 锁定姿态"的命中率从 1/29 提上去；补全 `all_designs_metrics.csv` 用模型自身置信度排序。
4. **两条余量很小的规则要盯**：`interface_hbonds`（bi2x52H=4.0，余量仅 1）与
   `percent_interface_cdr`（bi2x52H=0.5417，余量仅 0.04）。后续组合若把这两条压下去，
   就不是 pTM 的问题，要单独记录。
