# 路线 B（保守优化）— result

**口径声明（必读）**：本文件所有分数都来自 `python3 src/tools.py reward` —— **fresh AF3 推理 + ipSAE + PyRosetta 几何的
15 项结构筛选计算**（`src/biology/reward.json`，`definition_revision=germinal-af3-live-pdl1-v1`）。
它**不是**实验结合 / 亲和力 / 功能证据；**未测量的候选不得当作实验阴性**。
设计坐标一律**先于**评分存在，**没有**用 AF3 输出回填或对齐设计结构去迎合 `sc_rmsd`。

- Run：`/data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-001`
- 本 worker：`workers/routeB-conservative/`
- 方法：以 **15/15 候选的设计坐标**为骨架起点，用官方 `tools.py design`（PyRosetta `mutate_residue` + 6 Å repack，seed 20260929）做**局部保守突变**；
  另用 `tools.py sample`（ProteinMPNN）做过一轮 CDR3 重采样（结论见 §6，负结果）。

---

## 0. 结论摘要

| 项 | 值 |
|---|---|
| 送进 `tools.py reward` 的批次数 | **4**（`reward-01`…`reward-04`），全部真实执行 |
| 实际测完的候选数 | **36**（无 pending、无 incomplete） |
| **15/15** | **5**：1 条历史复用 + **4 条本批新设计** |
| 14/15 | 3（`r8_109T` `r8_109N` `r8_109P`，全部只差 `ipsae`） |
| 13/15 | 1（`r1_102A_109F`，差 `ipsae`+`interface_hydrophobicity`） |
| 唯一主因 | 失败候选 **31/31 全都栽在 `ipsae`**；其中 27 条同时栽在 `external_iptm`+`external_ptm`+`external_pae`+`pdockq2`（同一个根因：**AF3 置信度/界面预测崩解**），不是几何或化学阈值卡边 |
| 最高 ipSAE 的 15/15 | `r1_102A_109V`（ipsae **0.678163**、pLDDT 0.909、sc_rmsd 0.98） |
| 单批次最大收获 | `reward-01`：12 条里 4 条 15/15（含 anchor）；`reward-04`：8 条里 1 条 15/15 + 3 条 14/15 |

**本批核心科学发现**：这个 15/15 折叠是**极窄的"单步甜点"**。
从 15/15 出发，**只有 109 位的小残基替换（A/V/M/G）和被验证过的框架位点 `K76L` 能保住 15/15**；
**任何"第二步"改动（CDR 内的、框架的、以及把两个各自能过门的单点叠起来）都会让 AF3 把界面预测崩掉**。

---

## 1. 起点登记

### 1.1 历史复用（坐标直接复制自旧 run，未重新设计）
| id | 来源结构 | 序列要点 | 本批实测 |
|---|---|---|---|
| `anchor-15-15`（= panel2 `seedcdr3resc2_mG102A_S109A`） | `runs/20261013-ctla4-vhh-panel2-001/workers/gen-rfab/design-mut-02/mG102A_S109A/design.pdb` → 复制为 `sources/fifteen-15.pdb` | mosaic-01 CDR3 背景 + `G102A` + `S109A` | **15/15**（逐项复现历史值，见 §4.1） |
| `sources/mosaic-01.pdb` | panel2 `.../design-cdr3-01/mpnn-001/design.pdb` | seed + CDR3 `A98S R103V W105Y S107P D109S N114S Y115V` | 未重复送评；仅作**设计姿态预筛标定**参照 |

`anchor-15-15` 作为**同批对照**重新送评：既验证本 run evaluator 可复现，也作为"设计姿态 ↔ AF3 relaxed"标定的锚点。

### 1.2 本批新设计（全部以 15/15 设计坐标为骨架，`tools.py design`）
序列索引确认（1-based，125 aa）：`55=G, 76=K, 98=S, 100=P, 102=A, 103=V, 104=A, 105=Y, 109=A, 114=S, 115=V`；
`102`、`109` 都在 CDR3（IMGT 97–115）且都是界面位点。

`anchor-15-15` 与 seed binder 的差异 = `A98S G102A R103V W105Y S107P D109A N114S Y115V`（8 点）。
所有新设计都只在这 8 点或邻近界面/框架点上做 1–3 点改动。设计坐标：`design-r1/`…`design-r8/`，manifest 见 `build-r*.json`。

---

## 2. 便宜的设计姿态预筛（**不是**评分）

`scripts/prescreen.py`：与 reward **同定义**的界面函数（pinned Germinal `hotspot_residues`，binder=B / target=A / 重原子 4.0 Å）
+ `interface_cdrs`，在**设计姿态**上算界面集合、`hyd`、`pct_cdr`。全部结果：`prescreen-r{1,2,3,4,5,6,7}*.txt`。

**标定（重要）**：`REF_mosaic-01` 设计姿态 hyd = 40.0，与它 AF3 relaxed 实测 40.0 一致；
但 `anchor-15-15` 设计姿态 hyd = 45.0，AF3 relaxed 实测 **50.0**（AF3 把 109 位并进界面）。
→ 设计姿态只是**弱代理**，AF3 会重排界面（本批见到 ±5 偏移），所以预筛只用来**筛掉明显低疏水的序列**，不作为通过依据。

---

## 3. 方法：每一轮怎么做的

统一流程：`脚本生成序列 → tools.py design 造坐标 → prescreen.py 预筛 → 组装 batch JSON → validate 预检 → tools.py reward → 读 failed_rules 改下一批`。
`reward` 前对每条候选跑过与 `validate_reward_inputs` 等价的本地校验（链 A/B 顺序、B 链序列 == 提交序列、A 链 == 目标抗原）。

---

## 4. Round 1（`reward-01`，batch-01，12 条）

**假设 H1**：15/15 = `G102A+S109A`，说明 CDR3 里 102/109 两个疏水点同时存在可同时抬 `hyd` 与 `ipSAE`；
把 109 换成更强的疏水（W/F/Y/M/I/V/L）应保住 hyd≥45 并把 ipSAE 顶高。
**假设 H2**：可在 CDR 别处（55/57/105）加第三个小疏水补 hyd。
**假设 H3**：唯一保住置信度的框架单点 `K76L` 与 `Y105W` 叠加到 15/15 上的效果未知。

### 4.1 `anchor-15-15` 复现对照（15/15）

| 指标 | 本批实测 | panel2 历史值 |
|---|---|---|
| sc_rmsd | 2.91 | 2.91 |
| pdockq2 | 0.6416 | 0.6416 |
| external_plddt | 0.8916 | 0.8916 |
| external_iptm / plddt_ptm | 0.79 / 0.85 | 0.79 / 0.85 |
| external_pae | 5.112 | 5.112 |
| ipsae | **0.608746** | 0.6087 |
| cdr3_hotspot_contacts | 8 | ok |
| percent_interface_cdr | 0.8 | 0.8 |
| interface_shape_comp | 0.69 | 0.69 |
| interface_hbonds | 15 | 15 |
| surface_hydrophobicity | 0.37 | 0.37 |
| interface_hydrophobicity | 50.0 | 50.0 |

→ **逐项完全一致**。说明本 run 的 fresh AF3 在本协议下可复现（固定 seed 20260929、2 diffusion samples、best），
因此后续 13/14/15 的差异是**真实的序列效应**，不是随机噪声。这是后面所有结论的前提。

### 4.2 Round 1 完整结果

| id | 分 | hyd | ipsae | ipTM | pTM | pLDDT | PAE | sc_rmsd | pdockq2 | shape | hbonds | surf_hyd | pct_cdr | 未过项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anchor-15-15 | 15/15 | 50.0 | 0.6087 | 0.79 | 0.85 | 0.8916 | 5.112 | 2.91 | 0.6416 | 0.69 | 15.0 | 0.37 | 0.8 | — |
| r1_102A_109W | 5/15 | 45.45 | 0.0 | 0.12 | 0.52 | 0.7843 | 14.877 | 25.37 | 0.011 | 0.49 | 4.0 | 0.39 | 0.8182 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r1_102A_109F | 13/15 | 42.86 | 0.4942 | 0.78 | 0.82 | 0.8906 | 5.944 | 2.08 | 0.5446 | 0.77 | 15.0 | 0.37 | 0.8095 | ['ipsae', 'interface_hydrophobicity'] |
| r1_102A_109Y | 8/15 | 53.33 | 0.0 | 0.14 | 0.52 | 0.7956 | 14.363 | 30.96 | 0.0123 | 0.65 | 8.0 | 0.39 | 0.8667 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'sc_rmsd'] |
| r1_102A_109M | 15/15 | 47.62 | 0.6359 | 0.8 | 0.86 | 0.8982 | 4.953 | 2.09 | 0.7008 | 0.71 | 12.0 | 0.37 | 0.8095 | — |
| r1_102A_109I | 7/15 | 50.0 | 0.0 | 0.16 | 0.5 | 0.7526 | 14.413 | 29.12 | 0.0113 | 0.74 | 9.0 | 0.36 | 0.7143 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r1_102A_109V | 15/15 | 45.0 | 0.6782 | 0.84 | 0.87 | 0.9088 | 4.874 | 0.98 | 0.785 | 0.74 | 16.0 | 0.38 | 0.8 | — |
| r1_102A_109L | 10/15 | 55.56 | 0.0 | 0.19 | 0.53 | 0.802 | 13.568 | 3.99 | 0.0134 | 0.6 | 11.0 | 0.37 | 0.8889 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r1_102V_109A | 10/15 | 50.0 | 0.0 | 0.16 | 0.52 | 0.801 | 14.193 | 3.69 | 0.013 | 0.69 | 10.0 | 0.35 | 0.8333 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r1_55A_102A_109A | 7/15 | 61.11 | 0.0 | 0.16 | 0.51 | 0.7516 | 14.544 | 16.38 | 0.0119 | 0.54 | 6.0 | 0.35 | 0.5556 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'sc_rmsd'] |
| r1_76L_102A_109A | 15/15 | 55.56 | 0.6463 | 0.83 | 0.86 | 0.8998 | 5.191 | 1.38 | 0.7205 | 0.78 | 12.0 | 0.37 | 0.8889 | — |
| r1_105W_102A_109A | 5/15 | 61.11 | 0.0 | 0.14 | 0.51 | 0.7576 | 14.771 | 26.28 | 0.0105 | 0.56 | 6.0 | 0.38 | 0.5 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
### 4.3 Round 1 的"假设 → 结果"

- **H1 部分成立、部分证伪**。109 位不是"越疏水越好"，而是**侧链形状敏感**：
  `A / V / M` → **15/15**；`F` → 保折叠但掉 hyd+ipsae（13/15）；`I / L / W / Y` → **AF3 界面崩解**（ipTM 0.12–0.19、PAE 13–15 Å）。
- **H2 证伪**。`G55A`（在 mosaic 背景上单独是 14/15）叠到 15/15 → 崩（7/15）；`Y105W` 叠加 → 崩（5/15）。
  即 **CDR 里再加东西会重排界面**。
- **H3 成立且是最大惊喜**。`K76L`（FR3，非 CDR）叠加 → **15/15，hyd 55.56、ipsae 0.6463**。
  → **"在框架位点补小疏水"可以过，在 CDR 位点补则不行。**

> 注：我中途（只看到 3 条结果时）曾把 H1 过度推广为"109 只能是 A"。第 6、7 条结果（V、M 均 15/15）已推翻该结论，
> 后续批次都建立在修正后的认识上。

---

## 5. Round 2（`reward-03`）：验证"叠加/跨位点补疏水" → **全负**

读到 Round 1 的 `failed_rules` 后（大量候选因 `external_iptm/external_pae/ipsae/pdockq2` 同时失败 = 置信度崩解），
本轮的假设是 **H4：把两个各自能过门的改动叠起来**（`K76L`+`109M` / `K76L`+`109V`），并试 `K76L+109A` 与其它单点叠加。

| id | 分 | hyd | ipsae | ipTM | pTM | pLDDT | PAE | sc_rmsd | pdockq2 | shape | hbonds | surf_hyd | pct_cdr | 未过项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r7_76L_109M | 10/15 | 58.82 | 0.0 | 0.16 | 0.53 | 0.8024 | 14.062 | 2.89 | 0.0121 | 0.71 | 11.0 | 0.36 | 0.8235 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r7_76L_109V | 10/15 | 47.06 | 0.0107 | 0.26 | 0.57 | 0.8186 | 12.579 | 2.67 | 0.0167 | 0.68 | 12.0 | 0.37 | 0.8235 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r7_76L_109A_105F | 7/15 | 53.33 | 0.0 | 0.13 | 0.51 | 0.7873 | 14.697 | 25.04 | 0.0111 | 0.58 | 4.0 | 0.38 | 0.9333 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'sc_rmsd'] |
| r7_76L_109A_98A | 6/15 | 41.18 | 0.0 | 0.11 | 0.51 | 0.7907 | 15.037 | 17.04 | 0.0108 | 0.52 | 6.0 | 0.37 | 0.8824 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'interface_hydrophobicity', 'sc_rmsd'] |
| r7_76L_109A_114N_115Y | 10/15 | 52.94 | 0.0 | 0.2 | 0.54 | 0.8078 | 13.499 | 3.09 | 0.0137 | 0.67 | 10.0 | 0.35 | 0.8824 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r7_76L_109A_104V | 7/15 | 58.82 | 0.0 | 0.16 | 0.53 | 0.7939 | 14.285 | 47.01 | 0.0127 | 0.69 | 11.0 | 0.35 | 0.9412 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'binder_near_hotspot', 'sc_rmsd'] |
| r6_100A | 7/15 | 45.0 | 0.0 | 0.16 | 0.53 | 0.796 | 14.011 | 33.62 | 0.0128 | 0.7 | 14.0 | 0.38 | 0.9 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r6_109M_100A | 6/15 | 57.89 | 0.0 | 0.16 | 0.52 | 0.7589 | 14.121 | 28.7 | 0.0116 | 0.58 | 9.0 | 0.37 | 0.6842 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
**结论（H4 证伪，强负结果）**：**6 条"两步叠加"全部崩解**（ipTM 0.11–0.26、PAE 12.6–15.0、ipsae ≤0.011），
连"框架单点 + 框架外残基回补"（`K76L+109A+98A`）也崩。
**唯一有价值的观察**：`r7_76L_109V`（10/15）与 `r7_76L_109A_114N_115Y`（10/15）**保住了折叠**（sc_rmsd 2.67 / 3.09、pLDDT 0.82/0.81），
只是 ipTM 掉到 0.26/0.20 —— 属于"半崩"，可作为"界面已被扰动但未解体"的中间态记录。
本轮的独立价值：证明 15/15 是**负上位的单步甜点**，而不是可加和的性状。

---

## 6. Round 3（`reward-02`）：单点/回补邻域 → 1 条 12/15

假设 **H5**：既然"叠加"必崩，改回**一次只动一个点**，且优先选"更保守"的点
（`105 Y→F`、`104 A→V`、`103 V→I`）+ CDR3 尾部/界面外的 **seed 回补**（`98S→A`、`114S→N`、`115V→Y`）。

| id | 分 | hyd | ipsae | ipTM | pTM | pLDDT | PAE | sc_rmsd | pdockq2 | shape | hbonds | surf_hyd | pct_cdr | 未过项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r6_105F | 7/15 | 56.25 | 0.0 | 0.13 | 0.52 | 0.7906 | 14.695 | 25.89 | 0.0113 | 0.58 | 4.0 | 0.35 | 0.875 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'sc_rmsd'] |
| r6_104V | 12/15 | 52.63 | 0.423 | 0.73 | 0.78 | 0.876 | 6.626 | 1.29 | 0.3838 | 0.75 | 16.0 | 0.36 | 0.8947 | ['external_iptm', 'external_ptm', 'ipsae'] |
| r6_103I | 5/15 | 46.67 | 0.0 | 0.15 | 0.51 | 0.7587 | 14.39 | 25.61 | 0.0117 | 0.62 | 10.0 | 0.36 | 0.4667 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'percent_interface_cdr', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r6_109M_105F | 7/15 | 55.0 | 0.0 | 0.15 | 0.51 | 0.7529 | 14.477 | 20.22 | 0.0122 | 0.56 | 7.0 | 0.37 | 0.5 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'sc_rmsd'] |
| r6_109V_105F | 10/15 | 45.0 | 0.0107 | 0.19 | 0.54 | 0.8053 | 13.428 | 2.73 | 0.0146 | 0.71 | 12.0 | 0.37 | 0.8 | ['external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2'] |
| r4_102A_109M_98A | 5/15 | 50.0 | 0.0 | 0.16 | 0.52 | 0.7591 | 14.167 | 29.83 | 0.0117 | 0.55 | 11.0 | 0.36 | 0.5 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r4_102A_109M_114N_115Y | 4/15 | 50.0 | 0.0 | 0.18 | 0.55 | 0.7796 | 13.435 | 26.27 | 0.0127 | 0.58 | 11.0 | 0.38 | 0.45 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'percent_interface_cdr', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
- **`r6_104V`（104 A→V）= 12/15**，是本轮最好：折叠完好（ipTM 0.73、pLDDT 0.876、sc_rmsd 1.29、hyd 52.63），
  只差 **`external_iptm`（0.73<0.75）、`external_ptm`（0.78<0.8）、`ipsae`（0.423<0.6）** —— 典型"差一口气"的界面弱化。
- 其余单点（`105F`、`103I`、`109M+105F`、`109V+105F`）与**seed 回补**（`98A`、`114N+115Y`）**都崩**。
  → 反直觉但重要：**"回补成 seed 残基"不能救置信度**；`98/114/115` 虽在界面外，仍会把 AF3 界面推到崩。
- `scripts/...ProteinMPNN sample`（`sample-cdr3-01`，CDR3 97–115，T=0.1，count 24）：**24 条提案全部把 102→G、109→A/S/D**，
  即把 15/15 赖以过门的两点疏水改回极性/小残基；高似然提案（NLL 0.70–0.80）正是 40% hyd 那一类。
  → **ProteinMPNN 在本目标（要"暴露疏水界面"）上系统性反向**，本批因此不用它送评（负结果，已留档）。

---

## 7. Round 4（`reward-04`）：109 位"小残基"全扫描 → **再拿 1 条 15/15 + 3 条 14/15**

假设 **H6**：Round 1 显示 109 位是唯一"可调"的位置且偏好**小/线状**残基；那就把小残基谱一次扫完
（`G/T/N/H/P`，另外把 `100 P→A/V`、`105 Y→I` 作 CDR 内对照）。

| id | 分 | hyd | ipsae | ipTM | pTM | pLDDT | PAE | sc_rmsd | pdockq2 | shape | hbonds | surf_hyd | pct_cdr | 未过项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r6_100A | 7/15 | 45.0 | 0.0 | 0.16 | 0.53 | 0.796 | 14.011 | 33.62 | 0.0128 | 0.7 | 14.0 | 0.38 | 0.9 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r6_100V | 8/15 | 46.15 | 0.0 | 0.12 | 0.51 | 0.7958 | 14.946 | 31.88 | 0.0114 | 0.67 | 10.0 | 0.36 | 0.8462 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'sc_rmsd'] |
| r6_105I | 4/15 | 40.0 | 0.0 | 0.16 | 0.52 | 0.7841 | 14.806 | 55.02 | 0.0116 | 0.58 | 8.0 | 0.35 | 0.8 | ['external_plddt', 'external_pae', 'external_iptm', 'external_ptm', 'ipsae', 'pdockq2', 'interface_shape_comp', 'interface_hydrophobicity', 'binder_near_hotspot', 'cdr3_hotspot_contacts', 'sc_rmsd'] |
| r8_109G | 15/15 | 45.0 | 0.6221 | 0.83 | 0.86 | 0.9115 | 5.056 | 0.88 | 0.7638 | 0.75 | 17.0 | 0.37 | 0.8 | — |
| r8_109T | 14/15 | 47.37 | 0.5925 | 0.82 | 0.86 | 0.9104 | 5.175 | 0.87 | 0.7352 | 0.74 | 16.0 | 0.34 | 0.7895 | ['ipsae'] |
- ⭐ **`r8_109G` = 15/15**：hyd **45.0**、ipsae **0.622145**、ipTM **0.83**、pTM **0.86**、pLDDT **0.9115**（本批最高）、PAE 5.056、sc_rmsd **0.88**。
  出乎意料：**Gly 不是疏水残基**（不在 `ACFILMPVWY` 里），但 AF3 把这个界面缩到刚好 45% —— 又一次证明 **AF3 界面会重排**、
  `hyd` 不是简单按设计序列算出来的。
- **3 条 14/15，全部只差 `ipsae`**：`r8_109T`（0.5925）、`r8_109N`（0.5787）、`r8_109P`（0.5620）；
  它们的 ipTM 0.81–0.82、pLDDT 0.902–0.910、sc_rmsd 0.87–2.04，**其余 14 项全过、hyd 45–50**。
  → 这三条就是"**只差 ipsae 阈值一条**"的可复核样本，卡点明确。
- `r8_109H`（8/15）崩；`r6_100A/100V/105I`（CDR 内单点）崩。

---

## 8. 计数（新设计 vs 历史复用）

| 档 | 合计 | 新设计 | 历史复用 | id |
|---|---|---|---|---|
| **15/15** | **5** | **4** | 1 | `anchor-15-15`(历史) · `r1_102A_109M` · `r1_102A_109V` · `r1_76L_102A_109A` · `r8_109G` |
| 14/15 | 3 | 3 | 0 | `r8_109T` · `r8_109N` · `r8_109P`（全部只差 `ipsae`） |
| 13/15 | 1 | 1 | 0 | `r1_102A_109F`（差 `ipsae`+`interface_hydrophobicity`） |
| 合计实测 | 36 | 35 | 1 | 4 个 reward 批次，0 pending / 0 incomplete |

**5 条 15/15 的完整指标**

| id | 分 | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | PAE | ipsae | near_hotspot | cdr3_contacts | pct_cdr | shape_comp | hbonds | surf_hyd | interface_hyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **anchor-15-15** | **15/15** | 2.91 | 0 | 0.6416 | 0.8916 | 0.79 | 0.85 | 5.112 | **0.608746** | True | 8 | 0.8 | 0.69 | 15.0 | 0.37 | **50.0** |
| **r1_102A_109M** | **15/15** | 2.09 | 0 | 0.7008 | 0.8982 | 0.8 | 0.86 | 4.953 | **0.635932** | True | 8 | 0.8095 | 0.71 | 12.0 | 0.37 | **47.62** |
| **r1_102A_109V** | **15/15** | 0.98 | 0 | 0.785 | 0.9088 | 0.84 | 0.87 | 4.874 | **0.678163** | True | 8 | 0.8 | 0.74 | 16.0 | 0.38 | **45.0** |
| **r1_76L_102A_109A** | **15/15** | 1.38 | 0 | 0.7205 | 0.8998 | 0.83 | 0.86 | 5.191 | **0.646281** | True | 8 | 0.8889 | 0.78 | 12.0 | 0.37 | **55.56** |
| **r8_109G** | **15/15** | 0.88 | 0 | 0.7638 | 0.9115 | 0.83 | 0.86 | 5.056 | **0.622145** | True | 7 | 0.8 | 0.75 | 17.0 | 0.37 | **45.0** |


**4 条新设计 15/15 的完整序列（125 aa）与坐标**

- `r1_102A_109M` — 15/15 背景 + `109 A→M`
  `QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRMPSGYSVWGQGTQVTVS`
- `r1_102A_109V` — 15/15 背景 + `109 A→V`
  `QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRVPSGYSVWGQGTQVTVS`
- `r1_76L_102A_109A` — 15/15 背景 + `K76L`（FR3）
  `QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGLNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRAPSGYSVWGQGTQVTVS`
- `r8_109G` — 15/15 背景 + `109 A→G`
  `QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRGPSGYSVWGQGTQVTVS`

坐标：`design-r1/r1_102A_109M/design.pdb`、`design-r1/r1_102A_109V/design.pdb`、
`design-r1/r1_76L_102A_109A/design.pdb`、`design-r8/r8_109G/design.pdb`
（均由 `tools.py design` 在 `sources/fifteen-15.pdb` 骨架上生成，seed 20260929；`.design.json` 同目录）。

---

## 9. 未通过指标统计

**按候选计数（36 条）**：`ipsae` 31、`external_iptm` 27、`external_ptm` 27、`external_pae` 26、`pdockq2` 26、`external_plddt` 20、`sc_rmsd` 20、`interface_shape_comp` 11、`cdr3_hotspot_contacts` 11、`binder_near_hotspot` 8、`interface_hydrophobicity` 4、`percent_interface_cdr` 2。

**解读**：这是一条很清晰的"**成组崩解**"指纹 —— 崩掉的候选几乎总是 `ipTM+pTM+PAE+pdockq2+ipsae` 五项一起失败
（= AF3 把界面预测成了非界面），而不是单独某条几何/化学阈值卡边。
**真正"卡边"的只有两类**：① `ipsae`（0.56–0.59 差一点点，见 3 条 14/15）；② `interface_hydrophobicity`（仅 1 条，`109F` 42.86）。

---

## 10. 环境 / 失败 / 阻塞记录（如实）

- **GPU 严重争用（本轮最大外部约束）**。`context.json` 的 `deadline_unix` 距开工约 2.9 h；本机 8 张卡被**本容器之外**的进程长期占满：
  `src/runtime.gpu_lease([0..7], min_free=20000)` 多次直接返回 `TimeoutError: No GPU lease available`；
  实测多张卡"**显存全空但仍被 flock 锁住**"（说明持有者处于长 CPU 阶段，如 AF3 装载 / BoltzGen design / PyRosetta relax）。
  本容器 PID namespace 内最多只看到 2 个锁持有者（同 run 的路线 A BoltzGen + 本 worker 自己的 reward）。
  按任务书要求 **不 kill、不抢、只记录并等待**。结果：`reward-01` 等了约 13 min 才拿到 GPU；
  `reward-02/03/04` 合计等了 1h+ 才陆续拿到。
- **两个"零测量即被替换"的输出目录（保留在库内，非证据）**：
  `reward-02-aborted-superseded/`、`reward-03-aborted-superseded/` —— 它们停在 `waiting_gpu`、**一个候选都没测**，
  在读到 Round 1 的失败原因后被我替换成更有信息量的批次（说明见 §5/§6）。两目录里的 `metrics.json` 全是 pending，
  据此**没有得出任何结论**；重排后的批次用了新目录 `reward-02`/`reward-03`（已全部测完，见上）。
- **没有** AF3 `SIGKILL`/OOM，**没有** incomplete 候选，36 条全部拿到完整 15 项指标。
- 依赖：未安装新依赖；全部用 `assets/envs/biology/bin/python`（PyRosetta 2026.29）与官方 `src/tools.py`。

---

## 11. 下一步建议

1. **继续扫 109 位的"小残基"谱**（这是唯一稳定产出 15/15 的方向）：`109S`（未测）、`109C`、`109D`、`109E`、
   以及非天然但小的 `109` 组合。注意 `109T/N/P` 已经"只差 ipsae"，值得围绕它们做**同族替换**（如 `109S`、`109A`+`109` 邻近位点补偿）。
2. **把 `r8_109T/N/P` 这三条"只差 ipsae"的候选做定向微调**：它们在其余 14 项全过的前提下 ipsae 0.56–0.59。
   可试在**框架**（非 CDR）位点做小改（`K76L` 已验证可行方向），因为 CDR 内改动一律崩。
3. **不要在 15/15 上做"第二步"**：本批 8/8 的两步叠加都失败（§5）。若要提升 15/15 数量，应做**单步邻域穷举**而不是组合。
4. 若允许更长时间，值得标定"**为什么 109 只容忍小残基**"：对 `109G/V/M`（通过）与 `109I/L`（崩）对比设计姿态与 AF3 relaxed 的
   CDR3 主链形状，看是否是主链塌陷阈值。
5. 建议主会话把本 worker 的 `task-01-result.json` 与路线 A 的结果一起汇总；**`reward` 只是结构筛选计算，不能当作结合证据**。

---

## 12. 证据清单

| 内容 | 路径 |
|---|---|
| 候选序列 JSON | `batch-01.json` … `batch-04.json` |
| 设计坐标 + `.design.json` | `design-r1/` … `design-r8*/`，manifest `build-r*.json` / `build-spec-r*.json` |
| 预筛 | `scripts/prescreen.py`，`prescreen-r1.json`、`prescreen-r{2,3,4,5,6,7}*.txt`，`prescreen-r1-input.json` 等 |
| reward 输入/输出 | `reward-01/`…`reward-04/`（`metrics.json`、`reward-report.json`、`request.json`、`candidates/<id>/af3`、`.../geometry`、`.../ipsae`、`attempt-*/call.json`） |
| 每轮汇总表 | `summary-r1.txt`、`scripts/summarize.py` |
| 机读汇总 | `task-01-result.json`（脚本 `scripts/make_result_json.py`） |
| 零测量即替换的目录 | `reward-02-aborted-superseded/`、`reward-03-aborted-superseded/` |
| 日志 | `logs-reward-01.out` … `logs-reward-04.out`、`watch.log` |
