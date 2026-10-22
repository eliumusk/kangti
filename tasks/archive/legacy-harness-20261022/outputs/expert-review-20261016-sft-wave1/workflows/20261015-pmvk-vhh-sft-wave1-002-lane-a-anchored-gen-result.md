# Lane A 结果（姿态锚定生成式：BoltzGen `nanobody-anything`，热点 A164/A171/A174）

- 工作目录：`workers/lane-a-anchored-gen/`（本 lane 只写这里 + `workers/coordinator/` 的交接文件）
- 工具：`python3 src/tools.py {design,reward,...}`、`src/generate.py --tool boltzgen`、自写 `shard.py`（`gpu_lease`）
- 评分口径：`reward`（阶段 I = AF3 + ANARCII + ipSAE 6 项；任一不过 → 短路；阶段 G = PyRosetta 9 项）
- 所有数值均为 `reward` 工具实际输出；未用设计侧代理值冒充工具值。

---

## 1. 15/15 候选清单（本 lane **4 条**，全部 `failed_rules=[]`、`not_evaluated_rules=[]`）

共同母本 = `lana_d2_design-d025-cdr3_072`（d2 臂 BoltzGen 设计：以 `design_025` 复合物为骨架、
只重设计 CDR3(26 aa)），母本自身 14/15（只挂 `interface_hydrophobicity 40.91 < 45`）。
三条 15/15 都是母本的**单点 PyRosetta repack 变体**，坐标先于评分存在、绝不来自 AF3 输出。

### 1.1 `d2fix-S102A`（全 run 最好的一条：iptm 0.90 / ipsae 0.777）

- 序列（134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGSFDFSSYTMGWFRQAPGKGRELVAAISGGSGSVTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASSIGIRSRRGAEAAAKAPGMFGYWGQGTQVTVSS`
  （= 母本第 102 位 S→A；S102 在 d025 母本里本来就是 Ala）
- 结构：`workers/lane-a-anchored-gen/repack/d2fix-S102A/design.pdb`
- 候选 JSON：`workers/lane-a-anchored-gen/candidates/candidates-d2fix-01.json`
- 报告：`workers/lane-a-anchored-gen/reward-d2fix-01/reward-report.json`（`passed_count 1/3`）
- 15 项：`sc_rmsd 5.49 / clashes 0 / pdockq2 0.8221 / external_plddt 0.9024 / external_iptm 0.90 /
  external_ptm 0.89 / external_pae 5.3313 / ipsae 0.777020 / binder_near_hotspot true /
  cdr3_hotspot_contacts 3 / percent_interface_cdr 1.0 / interface_shape_comp 0.69 /
  interface_hbonds 11 / surface_hydrophobicity 0.39 / interface_hydrophobicity 47.62`
- ipSAE 行：`ipSAE 0.777020 / ipSAE_d0chn 0.888169 / ipSAE_d0dom 0.882156 / n0res 134 / d0res 4.30 / pDockQ2 0.8221`

### 1.2 `d2fix-S102A-G119A`（iptm 0.89 / ipsae 0.7535 / iface_hyd 52.17，余量最大）

- 序列：母本第 102 位 S→A 且第 119 位 G→A（其余同上）
- 结构：`repack/d2fix-S102A-G119A/design.pdb`；候选 JSON：`candidates/candidates-d2fix-04.json`
- 报告：`reward-d2fix-04/reward-report.json`（`passed_count 1/2`）
- 15 项：`sc_rmsd 5.64 / clashes 0 / pdockq2 0.8135 / plddt 0.8983 / iptm 0.89 / ptm 0.88 / pae 5.5396 /
  ipsae 0.753502 / near_hotspot true / cdr3_hotspot_contacts 6 / %iface_cdr 1.0 / shape_comp 0.72 /
  hbonds 10 / surface_hydrophobicity 0.37 / interface_hydrophobicity 52.17`
- ipSAE 行：`ipSAE 0.753502 / ipSAE_d0chn 0.862334 / ipSAE_d0dom 0.855175 / n0res 186 / d0res 5.08`

### 1.3 `d2fix-S101A`（iptm 0.89 / ipsae 0.7635）

- 序列：母本第 101 位 S→A（其余同上）
- 结构：`repack/d2fix-S101A/design.pdb`；候选 JSON：`candidates/candidates-d2fix-02.json`
- 报告：`reward-d2fix-02/reward-report.json`（`passed_count 1/4`）
- 15 项：`sc_rmsd 5.11 / clashes 0 / pdockq2 0.8192 / plddt 0.8985 / iptm 0.89 / ptm 0.89 / pae 5.5398 /
  ipsae 0.763467 / near_hotspot true / cdr3_hotspot 3 / %iface_cdr 1.0 / shape_comp 0.71 / hbonds 12 /
  surface_hydrophobicity 0.35 / interface_hydrophobicity 45.45`
- ipSAE 行：`ipSAE 0.763467 / ipSAE_d0chn 0.871289 / ipSAE_d0dom 0.864505 / n0res 186 / d0res 5.08`

### 1.4 `d2fix-G119A`（iptm 0.82 / ipsae 0.6250）

- 序列：母本第 119 位 G→A
- 结构：`repack/d2fix-G119A/design.pdb`；候选 JSON：`candidates/candidates-d2fix-00.json`
- 报告：`reward-d2fix-00/reward-report.json`（`passed_count 1/6`）
- 15 项：`sc_rmsd 5.68 / clashes 0 / pdockq2 0.6693 / plddt 0.8898 / iptm 0.82 / ptm 0.85 / pae 6.0738 /
  ipsae 0.624964 / near_hotspot true / cdr3_hotspot 3 / %iface_cdr 1.0 / shape_comp 0.70 / hbonds 13 /
  surface_hydrophobicity 0.39 / interface_hydrophobicity 45.0`

### 1.5 最后一批 `d2fix-04`（14:12:05Z 排队，约 14:35Z 拿到卡，14:40Z 出结果）

`d2fix-S102A-G119A` = **15/15**（见 §1.2）；`d2fix-S102A-S134D` = 14/15（`surface_hydrophobicity` 0.42）。
报告 `reward-d2fix-04/reward-report.json`（`passed_count 1/2`）。

## 2. 14/15 与 13/15 候选（failed_rules）

**14/15（1 项不过）**

| id | failed_rules | iptm | ipsae | 关键值 | 结构 / 报告 |
|---|---|---|---|---|---|
| `lana_d2_design-d025-cdr3_072` | `interface_hydrophobicity` | 0.85 | 0.6768 | iface_hyd 40.91 (≥45) | `designs/lana_d2_design-d025-cdr3_072.pdb` / `reward-d2-h02/reward-report.json` |
| `d2fix-072wt` | `interface_hydrophobicity` | 0.85 | 0.6768 | iface_hyd 40.91 | `repack/d2fix-072wt/design.pdb` / `reward-d2fix-00/reward-report.json` |
| `d2fix-S56A` | `interface_hydrophobicity` | 0.83 | 0.6551 | iface_hyd 44.44 | `repack/d2fix-S56A/design.pdb` / `reward-d2fix-00/reward-report.json` |
| `d2fix-G55A` | `surface_hydrophobicity` | 0.79 | 0.6422 | surf_hyd 0.41 (≤0.4) | `repack/d2fix-G55A/design.pdb` / `reward-d2fix-00/reward-report.json` |
| `d2fix-S102A-S134D` | `surface_hydrophobicity` | 0.81 | 0.6602 | surf_hyd 0.42；iface_hyd 52.63 ✓ | `repack/d2fix-S102A-S134D/design.pdb` / `reward-d2fix-04/reward-report.json` |

**13/15（2 项不过，全部是阶段 I 只差 iptm 与 ipsae）**

| id | failed_rules | iptm | ipsae | 报告 |
|---|---|---|---|---|
| `n025-L106I-S119A` | `external_iptm, ipsae` | 0.74 | 0.4954 | `reward-n025b/reward-report.json` |
| `n025-L106I-K44R-T131S` | `external_iptm, ipsae` | 0.74 | 0.4878 | `reward-n025b/reward-report.json` |
| `n025-L106I-T131S` | `external_iptm, ipsae` | 0.73 | 0.4710 | `reward-n025b/reward-report.json` |

（`n025-*` 是 d025 邻域 repack，12:38Z 后该方向归 Lane B；此处只列出本 lane 已产生的实测。）

其余候选（本 lane 自评 60+ 条，完整表 `ledger.txt` / `ledger.json` / `logs/batch-top.txt`）：
iptm 0.09–0.48、ipsae ≤0.012、阶段 I 短路；`failed_rules` 多为
`pdockq2, external_iptm, external_ptm, external_pae, ipsae`（± `external_plddt`）。

## 3. 生成量、评分量、各臂命中率

**生成（BoltzGen `nanobody-anything`，`--steps design inverse_folding`）**

| 臂 | spec | 骨架 | 生成数 | 备注 |
|---|---|---|---|---|
| d1 | `specs/design-d025.yaml` | `design_025` 自己的复合物 | 150 | CDR1/2/3 按 d025 环长重设计 |
| d2 | `specs/design-d025-cdr3.yaml` | 同上 | **120** | 只重设计 CDR3(26 aa) —— **唯一有产出的臂** |
| g1 | `specs/design-7eow.yaml` | 7EOW nanobody 骨架 | 150 | CDR1/2/3 变长 + 热点 A164/A171/A174 |
| g2 | 同上 | 同上 | 150 | |
| g3 | `specs/design-seed.yaml` | seed-complex B 链 | 120 | |
| h1 | `specs/design-h12.yaml` | RFantibody h12 复合物 | **0（失败）** | BoltzGen 报 `ValueError: 0 in range 0..10`（1-indexed 要求） |
| L1/L3 | `specs/design-7eow-long2.yaml` 等 | 7EOW | 0（放弃） | 生成期 GPU 争用 |

合计成功生成 **690** 条设计（d1 150 + d2 120 + g1 150 + g2 150 + g3 120）。

**评分（reward，本 lane 共 13 个 reward 目录，全部真实提交）**

| 臂 | 生成/池 | 已评分 | 最高 iptm | 最高 ipsae | 命中（15/15） |
|---|---|---|---|---|---|
| **d2**（+ 母本邻域变体） | 108 + 15 变体 | 24 + 15 | **0.90** | **0.7770** | **4** |
| d1 | 144 | 5 | 0.16 | 0 | 0 |
| g2 | 144 | 6 | 0.32 | 0 | 0 |
| g1 / g3 | 150 / 120 | 0 | — | — | 0（未送评） |
| 历史 7EOW `_s2_`（`hist01`） | 6 | 6 | 0.27 | 0 | 0 |
| 历史 RFantibody h12/h16（`rfabhist`） | 101 备好 | **0** | — | — | 0（未送评） |
| d025 邻域 repack（`n025b`，后归 Lane B） | 12 | 6 | 0.74 | 0.4954 | 0 |
| 已评分总数 | — | **约 77** | — | — | **4** |

命中率：d2 臂 108 条原始设计里 1 条进入置信区间（`_072`）≈ 1/23；对该命中者实测 12 个单点 +
3 个双点变体（15 条 reward，含同序列对照）得 **4 条 15/15**、5 条 14/15，6 条阶段 I 崩
→ 两步命中率 ≈ 1/23 × 4/15 ≈ 1/86 条设计；一旦进入置信区间，单点/双点扫过门概率约 1/4。

## 4. 机制结论（可复核）

1. **AF3 置信度 = 序列的确定性函数**：`predict.py::prediction_input` 只喂序列（B 链 `unpairedMsa=""`、
   无模板），实测同序列重测逐位一致（`hist-bgp2D_s2_design_025` 本轮 = 20261013 轮 = 0.74/0.490404；
   `d2fix-072wt` = 母本 `_072` 逐位一致）。→ 阶段 I 只能靠改序列；坐标只影响 `sc_rmsd`。
2. **`ipsae` 的口径与杠杆**：reward 取官方表 `Type=max` 行的 `ipSAE`（`d0res` 变体），
   `d0res = max(1, 1.24·(n0res−15)^(1/3) − 1.8)`；`n0res` 已达抗原全长上限（134–186）。
   唯一杠杆是压低界面平均 PAE。`_072` 三项全过：`ipSAE 0.6768 / d0chn 0.8101 / d0dom 0.8010`。
3. **只有 d025 家族被 AF3 认账**：g1/g2/g3/7EOW 历史/d1 共 30 条候选 `n0res = 0`、`ipSAE_d0chn = 0.000`
   （AF3 根本没形成界面，iptm ≤0.32）。同骨架的 CDR3 重设计也只有极少数序列落进窄峰。
4. **设计侧代理无预测力**：CDR3 疏水比例、设计侧界面疏水比例、极性接触数都选不中 `_072`
   （其设计侧界面疏水比例 26.67%，108 条里排 62；CDR3 疏水比例低于全部死条）→ 只能加大送评量。
5. **`interface_hydrophobicity` 是最后一道门，窗口只有 ±1 个残基**：
   界面 = binder 链上与抗原任一原子 <4.0 Å 的残基（在 AF3 预测 relax 结构上算）；
   `_072` = 9/22 = 40.91%，过门需 ≥45%。
   - `S102A` → 10/21 = **47.62%**（同时 iptm 0.85→0.90、ipsae 0.68→0.78）
   - `S102A+G119A` → **52.17%**（余量最大，且 ipsae 0.7535）
   - `S101A` → 45.45%（surf_hyd 0.35，余量最好）
   - `G119A` → 界面缩到 20（S32 退出）→ **9/20 = 45.0%** 恰好过门
   - `G55A` → 45.45% 但 `surface_hydrophobicity` 顶到 0.41 → 14/15
   - `S56A` → 44.44% → 14/15（差 0.56%）
6. **可改位点集合**（同一母本，12 个单点 + 3 个双点实测）：**可改** `S101, S102, S56, G55, G119`
   （含两点组合 `S102A+G119A`）；**会崩** `S107, S32, G122, G110, G104, R109, S102A+S107A`
   （iptm 0.10–0.48）。→ 这比 d025 单点（大多崩）的"词针"宽，且两点叠加可以同时抬高
   ipsae 与 `interface_hydrophobicity`（52.17%）。注意 `surface_hydrophobicity`（≤0.4）会随
   疏水化上升而变紧：`G55A` 0.41、`S102A-S134D` 0.42 都是因此掉到 14/15。

## 5. 未解决问题 / 失败与浪费（如实记录）

- **`h1` 生成失败**（2 次）：`specs/design-h12.yaml` 的 CDR3 插入区间写成 `0..10`，BoltzGen 要求
  1-indexed → `ValueError: There is a 0 in the specified range(s) 0..10`，0 条设计产出。
- **`rfabhist`（RFantibody h12 家族）未及评分**：`rfab-h12-samples_design_1_dldesign_1` 历史
  iptm 0.70 / ipsae 0.4518（pae 8.45），是除 d025 家族外唯一 iptm ≥0.7 的家族；101 条结构与
  4 个批次（`candidates/candidates-rfabhist-0*.json`）已备好，时间不够。
- **GPU 租约等待严重**：`d2fix-01` 等了约 13 min（13:29→13:42 才拿到卡），
  `d2fix-00` 约 7 min/候选（AF3 4 min + PyRosetta geometry 3 min），是本次吞吐的瓶颈。
- **重复送评**：`d2-lott-00` 的 6 条（`_068/_099/_086/_066/_065/_096`）与 `d2-pq01` 重复
  （批次在 `reward-d2-pq01` 落盘前就从"未评分"池里选出）→ 浪费 1 个批次，已记录。
- **`d2fix-04` 等了约 23 min GPU 租约**（14:12:05 → 约 14:35 拿到卡），全程无新增生成。
- **未送评库存**：`d2-lott-01..16`（88 条 d2）、`d1-lott-00..02`（18 条 d1）、g1/g3 全部、
  `hist04-07`、`candidates-n025-set2/3.json`（已交接 Lane B）。
- **未做的生成计划**：L1/L3（7EOW 长 CDR3 变体）在 GPU 争用中放弃。

## 6. 下一步建议

1. 以 **`d2fix-S102A`** 为新母本继续 1 点邻域（它 iptm 0.90/ipsae 0.777/iface_hyd 47.62 都有余量）：
   优先 `S102A+G119A`（已在 `d2fix-04` 测）、`S102A+末位 Ser→Asp`（复现 d025 家族 C 端酸化）。
2. 把"C 端末位 Ser→Asp"迁移到 **h12 家族**（末位也是 Ser）：d025 家族该动作把 iptm 0.74→0.83、
   ipsae 0.49→0.6255，是否通用是本项目最有价值的机制结论之一。
3. 修复 `specs/design-h12.yaml`（`1..10`）后可重跑 h1，测试"换骨架族 + CDR 重设计"。
4. 不要在 d2/d1 上用设计侧代理预筛（已证伪），整池直接送 reward。

## 7. 证据文件索引

- 结果报告：`reward-*/reward-report.json`（13 个目录）；聚合 `ledger.json`、`ledger.txt`、`logs/batch-top.txt`
- 候选：`candidates/candidates-*.json`；结构：`designs/*.pdb`（BoltzGen 自身坐标）、`repack/*/design.pdb`
- 生成产物与命令：`gen/{d1,d2,g1,g2,g3,h1}/`、`specs/*.yaml`、`shard.py`、`build_new.py`、`prep_pool.py`、`rerank.py`
- 逐批报告：`report-01.md` … `report-10.md`
- 交接：`workers/coordinator/handoff-lane-a-d025-derived.md`、`workers/coordinator/lane-a-15of15.md`
