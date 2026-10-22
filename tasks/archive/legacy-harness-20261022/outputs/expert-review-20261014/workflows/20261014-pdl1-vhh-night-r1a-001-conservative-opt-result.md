# result.md — B 路线 conservative-opt（保守优化：可复现姿态上的序列/局部骨架优化）

run: `20261014-pdl1-vhh-night-r1a-001`  任务书: `workers/conservative-opt/task-01.md`（未修改）
子智能体: B 路线（不能再分派下级）。run 硬截止 `2026-10-14T05:08:01Z`。
口径：reward = 固定 15 项**结构筛选**（`germinal-af3-live-pdl1-v1`），**不是实验结合证据**；缺失/失败/未过筛一律如实记录。

---

## 0. 结论（先给结论）

- **保守路线本轮把「15/15 通过」的候选数量做到 8 条**（本 run fresh AF3 实测，15 项全过）：
  1. `r1a-hT10-s32-mpnn-023`（P1：T=0.10 框架 only 直接采样命中）
  1b. `r1a-hT10-s32-mpnn-044`（P1：同臂第二命中；b4 批）
  2. `r1a-p2-s9a-mpnn-006-v1`（P2：历史 14/15 定向改造）
  3. `r1a-p2-s9a-mpnn-029-v2`（P2：历史 14/15 定向改造）
  4. `r1a-p2-hT10-s32-026-m3`（P2：改造**本 run 自己的** 14/15，余量最宽 ipsae 0.721）
  5. `r1a-p2-hT10-s32-027-m3`（P2）
  6. `r1a-p2-hT10-s32-031-m1`（P2）
  7. `r1a-p2-hT10-s32-031-m2`（P2）
- 另有 **25 条 14/15、32 条 13/15**（逐条见 §4）。**8 条 15/15 中 6 条来自 P2 定向改造、2 条来自 P1 直接采样** —— 直接证明「在已复现姿态上，把框架外露疏水/芳香位点保守换成极性」是把 14/15 顶到 15/15 的高效手段。
- **仍卡的主规则 = `ipsae`（≥0.6）**：116 条已评中 95 条未过（P1 随机采样臂尤其明显，P2 变体则常卡在 0.50–0.60）；第二卡点 = `surface_hydrophobicity`（≤0.40，77 条）。
- 下一个可检验改进：把 P2 的做法（3–6 个**非 CDR、离界面 >12 Å** 的外露疏水→极性替换）**系统叠加到每一条 P1 的 14/15 上**（本轮已验证可行、变体级 15/15 命中率 ≈28%）；并对「只差 ipsae」的 14/15 用小批 CDR3 尾部（B114/B115 邻域）保守换位验证（历史警告 CDR1 26–33 禁碰，CDR3 须小批先试）。

---

## 1. 复用的锚点与材料（复制来源 + sha256；历史/兄弟 run 只读）

| 本 run 路径 | 来源（只读） | sha256 |
|---|---|---|
| `anchors/mpnn-008.pdb` | n006-001 `workers/conservative/anchors/mpnn-008.pdb` | `6637009733e3e1c2789ba56794b3531f298c393e28f416732e1ce2e3c8d9c18e` |
| `anchors/seed-complex.pdb` | n006-001 同目录 | `fd14d66ef1168cb571f4fdd8a239c565f27263a1a040c55112cdfaa6e2b1a6df` |
| `sets/hT10-s32.result.json` | n006-002 `workers/mpnn-scale/sets/hT10-s32/result.json`（T=0.10、seed 20261032、64 条、未建模未评分） | `b3c6b27319f84c4d4adf06a7197c6505ffdcbe72de5935286c876f5d51f0089d` |
| `sets/hT05-s31.result.json` | n006-002 `.../sets/hT05-s31/result.json`（T=0.05、seed 20261031、64 条） | `3ce7c358c125b23ca5071444b5630db53519f045e130ac70ab7e0980caf3bf26` |
| `inputs/pool-n006-002.json` | n006-002 `.../batches/pool.json`（174 条已建模未评分） | `8e586178e041c6ef9fb6c0bb0b2aa637285fbfee4aca93909f9b92d828f7b88a` |
| `p2/src-<id>/design.pdb` ×7 | n006-001 `workers/conservative/designs/<id>/design.pdb` | 见 `p2/SHA256.txt` |

锚点核对（`scripts/verify_pdb.py`）：A=PD-L1 115aa、B=VHH 127aa、单 model、A 在前 B 在后。所有送评 PDB 单 model、A 链 == 规定抗原、B 链序列与候选 JSON 逐字符一致。
历史复用声明：§3.1 的 6 条历史 14/15 及其 `design.pdb` 为**历史设计**（n006-001）；本 run 对它们只做**新的改造设计**并**首次评分**（scored fresh in this run）。P3 pool 的 174 条为 n006-002 已建模但**本轮未评分**（§5）。

---

## 2. P1（复刻 s9a 区间：低 T + 新 seed，框架 only）

### 2.1 建模（`tools.py design`，CPU，~7 s/条；`scripts/build_set.py` 4 线程）
命令：`python3 /data/fenyiliu/kangti/src/tools.py design --output workers/conservative-opt/designs/<id> --sequence <seq> --source workers/conservative-opt/anchors/mpnn-008.pdb`
- id：`r1a-hT10-s32-mpnn-001..064`、`r1a-hT05-s31-mpnn-001..064`（不与历史重名）。
- hT10 64/64、hT05 64/64 全部建成；**128 条逐条核验合规（0 bad）**。
- 候选清单 `candidates-hT10-s32.json` / `candidates-hT05-s31.json`；批次 `batches/b1..b5-hT10.json`(12/12/12/12/16)、`batches/b1..b5-hT05.json` 同。

### 2.2 送评状态（逐批）
`python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/conservative-opt/reward-<tag> --candidates workers/conservative-opt/batches/<b>.json`

| 输出 dir | 候选 | 条数 | 状态 |
|---|---|---|---|
| reward-A-hT10-b1 | b1-hT10(001-012) | 12 | 12/12 完成 |
| reward-B-hT10-b2 | b2-hT10(013-024) | 12 | 12/12 完成 |
| reward-E-hT10-b3 | b3-hT10(025-036) | 12 | 12/12 完成 |
| reward-D-hT05-b1 | b1-hT05(001-012) | 12 | 12/12 完成 |
| reward-G-hT10-b5 | b5-hT10(049-064) | 16 | 16/16 完成 |
| reward-F-hT10-b4 | b4-hT10(037-048) | 12 | 12/12 完成（含 15/15 `-044`） |
| reward-I-hT05-b3 | b3-hT05(025-036) | 12 | 12/12 完成 |
| reward-J-hT05-b4 | b4-hT05(037-048) | 12 | 5/12（收尾时 kill，7 条未评分） |
| reward-H-hT05-b2 | b2-hT05(013-024) | 12 | **未评分**（全程 waiting_gpu，收尾时 kill） |
| reward-K-hT05-b5 | b5-hT05 | 16 | **未启动**（04:20Z 停止新作业） |
| reward-L-p2-b1 | P2 变体 | 8 | 7/8 |
| reward-M-p2-b2 | P2 变体 | 6 | 6/6 完成 |
| reward-S-p2-fresh026 | 026 变体 | 4 | 4/4 完成 |
| reward-U-p2-fresh031 | 031 变体 | 3 | 3/3 完成 |
| reward-T-p2-fresh027 | 027 变体 | 2 | 2/2 完成 |
| reward-W-p2-safe | 008/033 变体 | 4 | 2/4（收尾时 kill，2 条未评分） |
| reward-V-p2-fresh033 | 033 变体 | 3 | **未启动** |

每批 `attempt-01/{call.json,invocation.json,logs}` + 累积 `metrics.json`；`pending_candidates` 非空时用同一 `--output` + 同一候选文件续跑（已算过的不重算）。

---

## 3. P2（把「只差 surface_hydrophobicity」的 14/15 顶过线）

### 3.1 两个来源（都是 14/15，唯一未过项 = surf_hyd）
- **历史 6 条**（panel2-002 实测）：`fw-s9a-mpnn-006`(0.42)、`-024`(0.46)、`-029`(0.46)、`fw-s9b-mpnn-022`(0.51)、`fw-s9b-mpnn-051`(0.44)、`fw-s11-mpnn-038`(0.48)。
- **本 run P1 新出 5 条**：`r1a-hT10-s32-mpnn-008`(0.45)、`-026`(0.47)、`-027`(0.44)、`-031`(0.48)、`-033`(0.47)。

### 3.2 改造口径与设计
- 指标（`src/biology/geometry.py:88-89`）：`surface_hydrophobicity` = binder 表面层(LayerSelector)残基中 `is_apolar() or ∈{PHE,TRP,TYR}` 的比例；`interface_hydrophobicity` = 界面残基中 `∈ACFILMPVWY` 的百分比。
- `scripts/analyze_surface.py` 复刻同一 LayerSelector + `hotspot_residues`，逐条列出**外露疏水位点**及到 A 链最小重原子距离。
- 改造规则：只改**框架、外露、离界面 >12 Å、非 CDR(26–33/51–58/97–117)、非界面残基**的疏水/芳香位点 → 极性（G/A→S、V→T、Y/L→N）；**不碰 CDR、不碰界面核心**；主链不动（`tools.py design --source <源 design.pdb>`，PyRosetta 侧链 repack）。
- 共造 27 条改造设计（`batches/p2-variants.json`(12)、`p2-v3.json`(2)、`p2-fresh-026/027/031/033.json`、`p2-safe.json`）。全部**先于评分存在**、全部核验合规。

### 3.3 改造前后对照（design 侧 local + reward 侧实测）
| 源 14/15 | 源 surf_hyd(rew) | 变体 | 突变 | design侧 surf_hyd(前→后) | rew surf_hyd | ipsae | shape | iface_hyd | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| fw-s9a-mpnn-006 | 0.42 | **006-v1** | G10S A40S P41S G121S | 0.400→0.338 | **0.35** | 0.610 | 0.70 | 46.67 | **15/15** |
| fw-s9a-mpnn-006 | 0.42 | 006-v2 | P14S A23S P62S G66S | 0.400→0.338 | 0.35 | 0.318 | 0.63 | 52.94 | 12/15(锚崩) |
| fw-s9a-mpnn-024 | 0.46 | 024-v1 | G10S A40S P62S G121S | 0.431→0.369 | 0.37 | 0.012 | 0.73 | 53.85 | 9/15(sc 12.97 崩) |
| fw-s9a-mpnn-024 | 0.46 | 024-v2 | A23S G66S A89N A127S | 0.431→0.369 | 0.39 | 0.670 | **0.58** | 53.33 | 14/15(差 shape) |
| fw-s9a-mpnn-029 | 0.46 | 029-v1 | G10S A40S G121S A127S | 0.446→0.385 | 0.40 | 0.558 | 0.68 | 56.25 | 14/15(差 ipsae) |
| fw-s9a-mpnn-029 | 0.46 | **029-v2** | A23S P62S G66S Y80N | 0.446→0.385 | **0.40** | 0.671 | 0.68 | 50.0 | **15/15** |
| fw-s9b-mpnn-022 | 0.51 | 022-v1 | G10S A40S A89N G121S | 0.477→0.415 | 0.40 | 0.481 | 0.58 | 52.94 | 11/15(sc 9.12 崩) |
| fw-s9b-mpnn-022 | 0.51 | 022-v3 | +A23S +P41S +G66S +A127S | 0.477→0.354 | 0.36 | 0.522 | 0.69 | 55.0 | 14/15(差 ipsae) |
| fw-s9b-mpnn-051 | 0.44 | 051-v1 | G10S A40S P62S G121S | 0.431→0.369 | 0.37 | 0.128 | 0.73 | 52.94 | 11/15 |
| fw-s9b-mpnn-051 | 0.44 | 051-v2 | A23S G66S Y80N A89N | 0.431→0.369 | 0.38 | 0.594 | 0.68 | 53.33 | 14/15(差 ipsae) |
| fw-s11-mpnn-038 | 0.48 | 038-v1 | — | — | — | — | — | — | 未评分 |
| fw-s11-mpnn-038 | 0.48 | 038-v3 | 8 点 | 0.446→0.323 | 0.37 | 0.504 | 0.64 | 53.33 | 14/15(差 ipsae) |
| r1a-hT10-026 | 0.47 | 026-m1 | G10S A40S P41S P62S P88S G121S | 0.446→0.354 | 0.38 | 0.359 | 0.58 | 50.0 | 12/15 |
| r1a-hT10-026 | 0.47 | 026-m2 | A13S P14S A23S G66S A89S A127S | 0.446→0.354 | 0.36 | 0.573 | 0.70 | 55.56 | 14/15(差 ipsae) |
| r1a-hT10-026 | 0.47 | **026-m3** | G10S A23S A40S G66S G121S A127S | 0.446→0.354 | **0.35** | **0.721** | 0.71 | 46.67 | **15/15(余量最宽)** |
| r1a-hT10-026 | 0.47 | 026-m4 | G10S A23S A40S A74S A84S A89S | 0.446→0.354 | 0.39 | 0.024 | 0.70 | 53.33 | 10/15(崩) |
| r1a-hT10-031 | 0.48 | **031-m1** | A13S A127S A89S V78T G121S G42S | 0.462→0.369 | **0.39** | 0.656 | 0.67 | 53.33 | **15/15** |
| r1a-hT10-031 | 0.48 | **031-m2** | G15S G10S G66S V93T P41S P62S | 0.462→0.369 | **0.38** | 0.665 | 0.60 | 47.06 | **15/15** |
| r1a-hT10-027 | 0.44 | **027-m3** | G10S A13S A23S A40S G66S G121S | 0.415→0.292 | **0.32** | 0.641 | 0.65 | 55.0 | **15/15** |
| r1a-hT10-027 | 0.44 | 027-m4 | G10S A23S A40S A65S G66S G121S | 0.415→0.292 | 0.32 | 0.379 | 0.65 | 52.94 | 13/15(iptm+ipsae 崩) |
| r1a-hT10-031 | 0.48 | 031-m3 | P14S P88S Y80N A65S A40S | 0.462→0.385 | 0.39 | 0.113 | 0.69 | 50.0 | 11/15(sc 4.79 崩) |

**结论（成败都写清）**
1. **surf_hyd 改造方向正确**：全部已评改造变体的 reward `surface_hydrophobicity` 都落到 **0.35–0.40**（源 0.42–0.51），且 `interface_hydrophobicity` 全部保住 **46.7–56.3（≥45）**，界面残基未被触碰。
2. **6 处成功顶过线**：006-v1、029-v2、026-m3、027-m3、031-m1、031-m2 → 15/15。
3. **失败模式**：改造后最常见次生失败 = `ipsae` 落到 0.50–0.60（022-v3、038-v3、051-v2、026-m2、029-v1）与 `interface_shape_comp` 落到 0.58（024-v2）；另有 4 条整体姿态崩（024-v1 9/15、022-v1 11/15、031-m3 11/15、026-m4 10/15）→ **同一位点集合上 AF3 预测存在随机性，不能靠单条变体下结论**。
4. 对策：**同一条 14/15 造 2–4 个位点组合变体**。本批 **20 条已评变体中 13 条 ≥14/15、6 条 = 15/15**（变体级 15/15 命中率 = 30%）。

### 3.4 本轮新发现、尚未改造的 14/15（唯一未过项 = surf_hyd，ipsae 余量很宽 → 下一轮首选）
| 候选 | ipsae | surf_hyd | 备注 |
|---|---|---|---|
| `r1a-hT10-s32-mpnn-039` | **0.7305** | 0.47 | sc 1.46、pdockq2 0.845、shape 0.63（未过项余量最好） |
| `r1a-hT10-s32-mpnn-043` | 0.6052 | 0.48 | 未改造 |
| `r1a-hT10-s32-mpnn-008` | 0.6226 | 0.45 | 变体 `008-s1/s2` 已建但**未评分** |
| `r1a-hT10-s32-mpnn-033` | 0.6115 | 0.47 | `033-s1/s2/m1..m3` 已建，仅部分已评 |
| `r1a-hT05-s31-mpnn-026` | 0.607 | 0.49 | 未改造 |
| `r1a-hT05-s31-mpnn-028` | 0.6816 | 0.43 | sc 2.26、iface_hyd 58.82 |
| `r1a-p2-s11-mpnn-038-v1` | 0.6289 | 0.42 | 改造后仍 14/15，再降一档 surf_hyd 即可 |

→ 下一轮直接对这些跑 P2 配方（预计最省算力的 15/15 来源）。

### 3.5 「只差 ipsae」一类（本轮未定向改造，仅记录）
`r1a-hT10-s32-mpnn-002`(ipsae 0.5411)、`-035`(0.5418)、`r1a-hT05-s31-mpnn-007`(0.5460)；P2 变体里 `026-m2`(0.5734)、`038-v3`(0.5042)、`022-v3`(0.5219)、`051-v2`(0.5938)、`029-v1`(0.5576)。未对 ipsae 单独做定向改造：历史证据显示 ipsae argmax 多在 CDR3 尾 B115/B114，动 CDR 风险高、需小批先验证，本轮预算不足 → **明确遗留方向**。

---

## 4. reward 实测结果（本 run，fresh AF3，逐条 15 项）

统计（源 `workers/conservative-opt/reward-*/metrics.json`；脚本 `scripts/summarize.py`）：

```
TOTAL 116
DIST {15: 8, 14: 25, 13: 32, 12: 19, 11: 13, 10: 8, 9: 5, 8: 6}
FAILS {'ipsae': 95, 'surface_hydrophobicity': 77, 'external_iptm': 49, 'external_ptm': 33, 'pdockq2': 18, 'external_pae': 14, 'interface_shape_comp': 12, 'sc_rmsd': 7, 'interface_hbonds': 3, 'interface_hydrophobicity': 2}
```

逐条（`failed=` 为未过规则；其后为该候选 15 项全部数值）：

```
15/15 | r1a-hT10-s32-mpnn-023 | conservative-opt | failed=[]
      {"sc_rmsd": 2.11, "clashes": 0, "pdockq2": 0.7554, "external_plddt": 0.9357, "external_iptm": 0.81, "external_ptm": 0.88, "external_pae": 3.7556, "ipsae": 0.619, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 55.56}
15/15 | r1a-hT10-s32-mpnn-044 | conservative-opt | failed=[]
      {"sc_rmsd": 2.05, "clashes": 0, "pdockq2": 0.7489, "external_plddt": 0.9321, "external_iptm": 0.8, "external_ptm": 0.88, "external_pae": 3.7715, "ipsae": 0.6046, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 52.94}
15/15 | r1a-p2-hT10-s32-026-m3 | conservative-opt | failed=[]
      {"sc_rmsd": 1.53, "clashes": 0, "pdockq2": 0.8326, "external_plddt": 0.9359, "external_iptm": 0.85, "external_ptm": 0.89, "external_pae": 3.5015, "ipsae": 0.7211, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.35, "interface_hydrophobicity": 46.67}
15/15 | r1a-p2-hT10-s32-027-m3 | conservative-opt | failed=[]
      {"sc_rmsd": 1.92, "clashes": 0, "pdockq2": 0.7606, "external_plddt": 0.929, "external_iptm": 0.82, "external_ptm": 0.88, "external_pae": 3.8759, "ipsae": 0.6409, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 0.95, "interface_shape_comp": 0.65, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.32, "interface_hydrophobicity": 55.0}
15/15 | r1a-p2-hT10-s32-031-m1 | conservative-opt | failed=[]
      {"sc_rmsd": 1.29, "clashes": 0, "pdockq2": 0.7633, "external_plddt": 0.9302, "external_iptm": 0.83, "external_ptm": 0.88, "external_pae": 3.81, "ipsae": 0.656, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.67, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
15/15 | r1a-p2-hT10-s32-031-m2 | conservative-opt | failed=[]
      {"sc_rmsd": 1.7, "clashes": 0, "pdockq2": 0.7718, "external_plddt": 0.9327, "external_iptm": 0.83, "external_ptm": 0.89, "external_pae": 3.7552, "ipsae": 0.6646, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.6, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 47.06}
15/15 | r1a-p2-s9a-mpnn-006-v1 | conservative-opt | failed=[]
      {"sc_rmsd": 1.36, "clashes": 0, "pdockq2": 0.7212, "external_plddt": 0.9248, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 3.9862, "ipsae": 0.61, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.35, "interface_hydrophobicity": 46.67}
15/15 | r1a-p2-s9a-mpnn-029-v2 | conservative-opt | failed=[]
      {"sc_rmsd": 1.85, "clashes": 0, "pdockq2": 0.7852, "external_plddt": 0.9338, "external_iptm": 0.83, "external_ptm": 0.89, "external_pae": 3.6169, "ipsae": 0.6711, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 50.0}
14/15 | r1a-hT05-s31-mpnn-007 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.7, "clashes": 0, "pdockq2": 0.6895, "external_plddt": 0.9174, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.2662, "ipsae": 0.546, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT05-s31-mpnn-026 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 2.1, "clashes": 0, "pdockq2": 0.7344, "external_plddt": 0.9318, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 3.8469, "ipsae": 0.607, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.49, "interface_hydrophobicity": 56.25}
14/15 | r1a-hT05-s31-mpnn-028 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 2.26, "clashes": 0, "pdockq2": 0.7942, "external_plddt": 0.9346, "external_iptm": 0.83, "external_ptm": 0.89, "external_pae": 3.5807, "ipsae": 0.6816, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 58.82}
14/15 | r1a-hT05-s31-mpnn-030 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.53, "clashes": 0, "pdockq2": 0.715, "external_plddt": 0.9255, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.0916, "ipsae": 0.5631, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.34, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT05-s31-mpnn-032 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.74, "clashes": 0, "pdockq2": 0.6519, "external_plddt": 0.9234, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.1924, "ipsae": 0.537, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.37, "interface_hydrophobicity": 50.0}
14/15 | r1a-hT05-s31-mpnn-038 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.99, "clashes": 0, "pdockq2": 0.7926, "external_plddt": 0.9317, "external_iptm": 0.84, "external_ptm": 0.89, "external_pae": 3.6855, "ipsae": 0.6851, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.72, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 50.0}
14/15 | r1a-hT05-s31-mpnn-040 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.68, "clashes": 0, "pdockq2": 0.6885, "external_plddt": 0.9261, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.2524, "ipsae": 0.5503, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 47.06}
14/15 | r1a-hT10-s32-mpnn-002 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.75, "clashes": 0, "pdockq2": 0.685, "external_plddt": 0.9232, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.2777, "ipsae": 0.5411, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.72, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 52.63}
14/15 | r1a-hT10-s32-mpnn-008 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.38, "clashes": 0, "pdockq2": 0.7194, "external_plddt": 0.9296, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 3.9211, "ipsae": 0.6226, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.67, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.45, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT10-s32-mpnn-026 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.72, "clashes": 0, "pdockq2": 0.7664, "external_plddt": 0.9311, "external_iptm": 0.81, "external_ptm": 0.87, "external_pae": 3.8826, "ipsae": 0.6048, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT10-s32-mpnn-027 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.8, "clashes": 0, "pdockq2": 0.7085, "external_plddt": 0.9268, "external_iptm": 0.79, "external_ptm": 0.87, "external_pae": 3.9634, "ipsae": 0.6027, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
14/15 | r1a-hT10-s32-mpnn-031 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.29, "clashes": 0, "pdockq2": 0.7859, "external_plddt": 0.934, "external_iptm": 0.84, "external_ptm": 0.89, "external_pae": 3.6742, "ipsae": 0.6853, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 50.0}
14/15 | r1a-hT10-s32-mpnn-033 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.44, "clashes": 0, "pdockq2": 0.7451, "external_plddt": 0.9295, "external_iptm": 0.81, "external_ptm": 0.87, "external_pae": 3.9151, "ipsae": 0.6115, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT10-s32-mpnn-035 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.28, "clashes": 0, "pdockq2": 0.6542, "external_plddt": 0.9267, "external_iptm": 0.77, "external_ptm": 0.85, "external_pae": 4.1572, "ipsae": 0.5418, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 47.06}
14/15 | r1a-hT10-s32-mpnn-039 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.46, "clashes": 0, "pdockq2": 0.8451, "external_plddt": 0.9392, "external_iptm": 0.86, "external_ptm": 0.9, "external_pae": 3.4338, "ipsae": 0.7305, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 53.33}
14/15 | r1a-hT10-s32-mpnn-043 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.61, "clashes": 0, "pdockq2": 0.7473, "external_plddt": 0.9283, "external_iptm": 0.81, "external_ptm": 0.87, "external_pae": 4.0005, "ipsae": 0.6052, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 56.25}
14/15 | r1a-hT10-s32-mpnn-054 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.7, "clashes": 0, "pdockq2": 0.7246, "external_plddt": 0.9239, "external_iptm": 0.8, "external_ptm": 0.86, "external_pae": 4.1359, "ipsae": 0.5969, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
14/15 | r1a-p2-hT10-s32-008-s2 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 1.5, "clashes": 0, "pdockq2": 0.6753, "external_plddt": 0.924, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.2167, "ipsae": 0.556, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 50.0}
14/15 | r1a-p2-hT10-s32-026-m2 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.11, "clashes": 0, "pdockq2": 0.7226, "external_plddt": 0.9247, "external_iptm": 0.79, "external_ptm": 0.86, "external_pae": 4.1014, "ipsae": 0.5734, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.36, "interface_hydrophobicity": 55.56}
14/15 | r1a-p2-s11-mpnn-038-v1 | conservative-opt | failed=['surface_hydrophobicity']
      {"sc_rmsd": 1.86, "clashes": 0, "pdockq2": 0.7418, "external_plddt": 0.9235, "external_iptm": 0.82, "external_ptm": 0.87, "external_pae": 4.0626, "ipsae": 0.6289, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 53.33}
14/15 | r1a-p2-s11-mpnn-038-v3 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.29, "clashes": 0, "pdockq2": 0.6509, "external_plddt": 0.9129, "external_iptm": 0.77, "external_ptm": 0.85, "external_pae": 4.6888, "ipsae": 0.5042, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.37, "interface_hydrophobicity": 53.33}
14/15 | r1a-p2-s9a-mpnn-024-v2 | conservative-opt | failed=['interface_shape_comp']
      {"sc_rmsd": 1.26, "clashes": 0, "pdockq2": 0.7835, "external_plddt": 0.9326, "external_iptm": 0.83, "external_ptm": 0.89, "external_pae": 3.6363, "ipsae": 0.6697, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.58, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
14/15 | r1a-p2-s9a-mpnn-029-v1 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.15, "clashes": 0, "pdockq2": 0.6949, "external_plddt": 0.9265, "external_iptm": 0.79, "external_ptm": 0.86, "external_pae": 4.1692, "ipsae": 0.5576, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 0.9375, "interface_shape_comp": 0.68, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 56.25}
14/15 | r1a-p2-s9b-mpnn-022-v3 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.6, "clashes": 0, "pdockq2": 0.6633, "external_plddt": 0.926, "external_iptm": 0.77, "external_ptm": 0.85, "external_pae": 4.3528, "ipsae": 0.5219, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 0.95, "interface_shape_comp": 0.69, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.36, "interface_hydrophobicity": 55.0}
14/15 | r1a-p2-s9b-mpnn-051-v2 | conservative-opt | failed=['ipsae']
      {"sc_rmsd": 2.1, "clashes": 0, "pdockq2": 0.7191, "external_plddt": 0.9289, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 3.9818, "ipsae": 0.5938, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT05-s31-mpnn-001 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.84, "clashes": 0, "pdockq2": 0.651, "external_plddt": 0.9233, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.3857, "ipsae": 0.4912, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT05-s31-mpnn-033 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.85, "clashes": 0, "pdockq2": 0.6424, "external_plddt": 0.9227, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.3344, "ipsae": 0.5157, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT05-s31-mpnn-034 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.68, "clashes": 0, "pdockq2": 0.7179, "external_plddt": 0.9282, "external_iptm": 0.79, "external_ptm": 0.87, "external_pae": 4.0816, "ipsae": 0.5788, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT05-s31-mpnn-037 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.93, "clashes": 0, "pdockq2": 0.689, "external_plddt": 0.9277, "external_iptm": 0.77, "external_ptm": 0.86, "external_pae": 4.1748, "ipsae": 0.5223, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 52.94}
13/15 | r1a-hT05-s31-mpnn-041 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.09, "clashes": 0, "pdockq2": 0.6998, "external_plddt": 0.926, "external_iptm": 0.79, "external_ptm": 0.86, "external_pae": 4.2377, "ipsae": 0.5658, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 58.82}
13/15 | r1a-hT10-s32-mpnn-001 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.52, "clashes": 0, "pdockq2": 0.6626, "external_plddt": 0.9219, "external_iptm": 0.77, "external_ptm": 0.85, "external_pae": 4.2168, "ipsae": 0.5473, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.67, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT10-s32-mpnn-003 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.33, "clashes": 0, "pdockq2": 0.6837, "external_plddt": 0.9221, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.2534, "ipsae": 0.5623, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 52.63}
13/15 | r1a-hT10-s32-mpnn-004 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.84, "clashes": 0, "pdockq2": 0.623, "external_plddt": 0.9159, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.5034, "ipsae": 0.5486, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.45, "interface_hydrophobicity": 52.94}
13/15 | r1a-hT10-s32-mpnn-005 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.71, "clashes": 0, "pdockq2": 0.6311, "external_plddt": 0.9191, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.4056, "ipsae": 0.5084, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-009 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.6, "clashes": 0, "pdockq2": 0.6805, "external_plddt": 0.926, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.3683, "ipsae": 0.5083, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 8.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT10-s32-mpnn-012 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.73, "clashes": 0, "pdockq2": 0.7086, "external_plddt": 0.9255, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.1104, "ipsae": 0.5501, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-013 | conservative-opt | failed=['ipsae', 'interface_shape_comp']
      {"sc_rmsd": 1.7, "clashes": 0, "pdockq2": 0.7214, "external_plddt": 0.9267, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 4.038, "ipsae": 0.5959, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.57, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-018 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.54, "clashes": 0, "pdockq2": 0.598, "external_plddt": 0.9174, "external_iptm": 0.75, "external_ptm": 0.84, "external_pae": 4.5215, "ipsae": 0.4762, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 55.56}
13/15 | r1a-hT10-s32-mpnn-019 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.68, "clashes": 0, "pdockq2": 0.7335, "external_plddt": 0.9274, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 4.0544, "ipsae": 0.5875, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 52.63}
13/15 | r1a-hT10-s32-mpnn-021 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.31, "clashes": 0, "pdockq2": 0.7127, "external_plddt": 0.9277, "external_iptm": 0.8, "external_ptm": 0.86, "external_pae": 4.0932, "ipsae": 0.5569, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-024 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.74, "clashes": 0, "pdockq2": 0.7019, "external_plddt": 0.9289, "external_iptm": 0.79, "external_ptm": 0.86, "external_pae": 4.1645, "ipsae": 0.5508, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 58.82}
13/15 | r1a-hT10-s32-mpnn-028 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.57, "clashes": 0, "pdockq2": 0.6847, "external_plddt": 0.9269, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.3073, "ipsae": 0.5256, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT10-s32-mpnn-032 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.07, "clashes": 0, "pdockq2": 0.7322, "external_plddt": 0.9291, "external_iptm": 0.81, "external_ptm": 0.87, "external_pae": 4.0392, "ipsae": 0.5995, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 0.9412, "interface_shape_comp": 0.62, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 52.94}
13/15 | r1a-hT10-s32-mpnn-036 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.6, "clashes": 0, "pdockq2": 0.7371, "external_plddt": 0.933, "external_iptm": 0.79, "external_ptm": 0.87, "external_pae": 3.9629, "ipsae": 0.5802, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 56.25}
13/15 | r1a-hT10-s32-mpnn-040 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.95, "clashes": 0, "pdockq2": 0.6186, "external_plddt": 0.9178, "external_iptm": 0.75, "external_ptm": 0.84, "external_pae": 4.4893, "ipsae": 0.4907, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT10-s32-mpnn-046 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.43, "clashes": 0, "pdockq2": 0.7184, "external_plddt": 0.9314, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 4.0249, "ipsae": 0.5962, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.73, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 55.56}
13/15 | r1a-hT10-s32-mpnn-047 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.83, "clashes": 0, "pdockq2": 0.7254, "external_plddt": 0.9292, "external_iptm": 0.81, "external_ptm": 0.87, "external_pae": 4.0179, "ipsae": 0.5951, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 53.33}
13/15 | r1a-hT10-s32-mpnn-050 | conservative-opt | failed=['external_iptm', 'ipsae']
      {"sc_rmsd": 2.66, "clashes": 0, "pdockq2": 0.4924, "external_plddt": 0.9129, "external_iptm": 0.71, "external_ptm": 0.82, "external_pae": 5.0373, "ipsae": 0.397, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 55.56}
13/15 | r1a-hT10-s32-mpnn-052 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.71, "clashes": 0, "pdockq2": 0.675, "external_plddt": 0.9224, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.2944, "ipsae": 0.5448, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-053 | conservative-opt | failed=['ipsae', 'interface_shape_comp']
      {"sc_rmsd": 1.71, "clashes": 0, "pdockq2": 0.7096, "external_plddt": 0.9297, "external_iptm": 0.78, "external_ptm": 0.86, "external_pae": 4.0177, "ipsae": 0.5628, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.59, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-055 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.41, "clashes": 0, "pdockq2": 0.6541, "external_plddt": 0.9174, "external_iptm": 0.75, "external_ptm": 0.84, "external_pae": 4.7039, "ipsae": 0.5094, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.77, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 57.14}
13/15 | r1a-hT10-s32-mpnn-057 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.71, "clashes": 0, "pdockq2": 0.6707, "external_plddt": 0.9238, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.279, "ipsae": 0.5268, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 56.25}
13/15 | r1a-hT10-s32-mpnn-058 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.24, "clashes": 0, "pdockq2": 0.6284, "external_plddt": 0.9269, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.5903, "ipsae": 0.4772, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 52.94}
13/15 | r1a-hT10-s32-mpnn-059 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.0, "clashes": 0, "pdockq2": 0.6461, "external_plddt": 0.9241, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.4525, "ipsae": 0.4955, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
13/15 | r1a-hT10-s32-mpnn-060 | conservative-opt | failed=['external_iptm', 'ipsae']
      {"sc_rmsd": 1.94, "clashes": 0, "pdockq2": 0.5445, "external_plddt": 0.9135, "external_iptm": 0.73, "external_ptm": 0.83, "external_pae": 4.873, "ipsae": 0.4284, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 10, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 47.06}
13/15 | r1a-hT10-s32-mpnn-061 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.77, "clashes": 0, "pdockq2": 0.7325, "external_plddt": 0.93, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 4.0399, "ipsae": 0.5847, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 56.25}
13/15 | r1a-p2-hT10-s32-027-m4 | conservative-opt | failed=['external_iptm', 'ipsae']
      {"sc_rmsd": 1.61, "clashes": 0, "pdockq2": 0.4167, "external_plddt": 0.9132, "external_iptm": 0.67, "external_ptm": 0.8, "external_pae": 5.263, "ipsae": 0.3794, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 0.9412, "interface_shape_comp": 0.65, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.32, "interface_hydrophobicity": 52.94}
12/15 | r1a-hT05-s31-mpnn-004 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.97, "clashes": 0, "pdockq2": 0.6164, "external_plddt": 0.9183, "external_iptm": 0.74, "external_ptm": 0.84, "external_pae": 4.4398, "ipsae": 0.4938, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 9.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 50.0}
12/15 | r1a-hT05-s31-mpnn-005 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.6, "clashes": 0, "pdockq2": 0.5159, "external_plddt": 0.9178, "external_iptm": 0.72, "external_ptm": 0.82, "external_pae": 4.943, "ipsae": 0.4188, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
12/15 | r1a-hT05-s31-mpnn-008 | conservative-opt | failed=['ipsae', 'interface_hbonds', 'surface_hydrophobicity']
      {"sc_rmsd": 2.69, "clashes": 0, "pdockq2": 0.7337, "external_plddt": 0.9322, "external_iptm": 0.8, "external_ptm": 0.87, "external_pae": 4.078, "ipsae": 0.5908, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.66, "interface_hbonds": 2.0, "surface_hydrophobicity": 0.45, "interface_hydrophobicity": 55.56}
12/15 | r1a-hT05-s31-mpnn-011 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.05, "clashes": 0, "pdockq2": 0.4569, "external_plddt": 0.9062, "external_iptm": 0.68, "external_ptm": 0.8, "external_pae": 5.347, "ipsae": 0.3896, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 57.14}
12/15 | r1a-hT05-s31-mpnn-012 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae']
      {"sc_rmsd": 4.88, "clashes": 0, "pdockq2": 0.3524, "external_plddt": 0.8741, "external_iptm": 0.64, "external_ptm": 0.77, "external_pae": 6.5139, "ipsae": 0.3474, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.77, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 57.14}
12/15 | r1a-hT05-s31-mpnn-035 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.54, "clashes": 0, "pdockq2": 0.5488, "external_plddt": 0.9071, "external_iptm": 0.71, "external_ptm": 0.82, "external_pae": 4.786, "ipsae": 0.4758, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 57.14}
12/15 | r1a-hT05-s31-mpnn-039 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.01, "clashes": 0, "pdockq2": 0.606, "external_plddt": 0.9191, "external_iptm": 0.74, "external_ptm": 0.84, "external_pae": 4.4733, "ipsae": 0.4869, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
12/15 | r1a-hT10-s32-mpnn-007 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae']
      {"sc_rmsd": 5.99, "clashes": 0, "pdockq2": 0.3802, "external_plddt": 0.889, "external_iptm": 0.62, "external_ptm": 0.77, "external_pae": 5.9853, "ipsae": 0.3518, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.74, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
12/15 | r1a-hT10-s32-mpnn-010 | conservative-opt | failed=['ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 1.69, "clashes": 0, "pdockq2": 0.6415, "external_plddt": 0.9215, "external_iptm": 0.76, "external_ptm": 0.85, "external_pae": 4.3664, "ipsae": 0.5278, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.58, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
12/15 | r1a-hT10-s32-mpnn-029 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.93, "clashes": 0, "pdockq2": 0.622, "external_plddt": 0.9233, "external_iptm": 0.74, "external_ptm": 0.84, "external_pae": 4.472, "ipsae": 0.4752, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.6, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 50.0}
12/15 | r1a-hT10-s32-mpnn-038 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.73, "clashes": 0, "pdockq2": 0.4797, "external_plddt": 0.9135, "external_iptm": 0.72, "external_ptm": 0.82, "external_pae": 5.1632, "ipsae": 0.3793, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 46.67}
12/15 | r1a-hT10-s32-mpnn-048 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 4.42, "clashes": 0, "pdockq2": 0.6141, "external_plddt": 0.9193, "external_iptm": 0.73, "external_ptm": 0.84, "external_pae": 4.4854, "ipsae": 0.5017, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 52.94}
12/15 | r1a-hT10-s32-mpnn-049 | conservative-opt | failed=['ipsae', 'surface_hydrophobicity', 'interface_hydrophobicity']
      {"sc_rmsd": 1.93, "clashes": 0, "pdockq2": 0.6794, "external_plddt": 0.9241, "external_iptm": 0.78, "external_ptm": 0.85, "external_pae": 4.3004, "ipsae": 0.5398, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.6, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 43.75}
12/15 | r1a-hT10-s32-mpnn-056 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.65, "clashes": 0, "pdockq2": 0.6103, "external_plddt": 0.9208, "external_iptm": 0.74, "external_ptm": 0.84, "external_pae": 4.3561, "ipsae": 0.5044, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 47.06}
12/15 | r1a-hT10-s32-mpnn-062 | conservative-opt | failed=['interface_shape_comp', 'surface_hydrophobicity', 'interface_hydrophobicity']
      {"sc_rmsd": 1.64, "clashes": 0, "pdockq2": 0.7401, "external_plddt": 0.9308, "external_iptm": 0.81, "external_ptm": 0.88, "external_pae": 3.8561, "ipsae": 0.6281, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.56, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 43.75}
12/15 | r1a-hT10-s32-mpnn-063 | conservative-opt | failed=['external_iptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 1.78, "clashes": 0, "pdockq2": 0.3883, "external_plddt": 0.9134, "external_iptm": 0.68, "external_ptm": 0.8, "external_pae": 5.4817, "ipsae": 0.328, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 53.33}
12/15 | r1a-hT10-s32-mpnn-064 | conservative-opt | failed=['ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 2.31, "clashes": 0, "pdockq2": 0.6766, "external_plddt": 0.9276, "external_iptm": 0.77, "external_ptm": 0.85, "external_pae": 4.2052, "ipsae": 0.5185, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.57, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
12/15 | r1a-p2-hT10-s32-026-m1 | conservative-opt | failed=['external_iptm', 'ipsae', 'interface_shape_comp']
      {"sc_rmsd": 1.7, "clashes": 0, "pdockq2": 0.4092, "external_plddt": 0.9133, "external_iptm": 0.68, "external_ptm": 0.8, "external_pae": 5.3822, "ipsae": 0.359, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.58, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 50.0}
12/15 | r1a-p2-s9a-mpnn-006-v2 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae']
      {"sc_rmsd": 3.16, "clashes": 0, "pdockq2": 0.3597, "external_plddt": 0.9085, "external_iptm": 0.66, "external_ptm": 0.79, "external_pae": 5.6047, "ipsae": 0.3183, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.63, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.35, "interface_hydrophobicity": 52.94}
11/15 | r1a-hT05-s31-mpnn-029 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 5.11, "clashes": 0, "pdockq2": 0.2667, "external_plddt": 0.9118, "external_iptm": 0.58, "external_ptm": 0.76, "external_pae": 6.1768, "ipsae": 0.2092, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 56.25}
11/15 | r1a-hT05-s31-mpnn-031 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.23, "clashes": 0, "pdockq2": 0.3642, "external_plddt": 0.9108, "external_iptm": 0.62, "external_ptm": 0.78, "external_pae": 5.4053, "ipsae": 0.3233, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.67, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 64.71}
11/15 | r1a-hT05-s31-mpnn-036 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 2.55, "clashes": 0, "pdockq2": 0.3573, "external_plddt": 0.9094, "external_iptm": 0.65, "external_ptm": 0.78, "external_pae": 5.7691, "ipsae": 0.3033, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.52, "interface_hydrophobicity": 57.14}
11/15 | r1a-hT10-s32-mpnn-006 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.26, "clashes": 0, "pdockq2": 0.3204, "external_plddt": 0.8905, "external_iptm": 0.67, "external_ptm": 0.78, "external_pae": 6.1097, "ipsae": 0.3186, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.61, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 52.94}
11/15 | r1a-hT10-s32-mpnn-011 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.17, "clashes": 0, "pdockq2": 0.2728, "external_plddt": 0.9083, "external_iptm": 0.59, "external_ptm": 0.76, "external_pae": 5.9735, "ipsae": 0.2564, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.65, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 60.0}
11/15 | r1a-hT10-s32-mpnn-014 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.54, "clashes": 0, "pdockq2": 0.4145, "external_plddt": 0.9042, "external_iptm": 0.65, "external_ptm": 0.79, "external_pae": 5.6249, "ipsae": 0.3543, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.68, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 53.33}
11/15 | r1a-hT10-s32-mpnn-020 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.5, "clashes": 0, "pdockq2": 0.4402, "external_plddt": 0.8965, "external_iptm": 0.67, "external_ptm": 0.79, "external_pae": 5.4869, "ipsae": 0.4031, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.41, "interface_hydrophobicity": 57.14}
11/15 | r1a-hT10-s32-mpnn-030 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.11, "clashes": 0, "pdockq2": 0.2503, "external_plddt": 0.8937, "external_iptm": 0.58, "external_ptm": 0.75, "external_pae": 6.5181, "ipsae": 0.2387, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 53.33}
11/15 | r1a-hT10-s32-mpnn-041 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 3.88, "clashes": 0, "pdockq2": 0.4005, "external_plddt": 0.8947, "external_iptm": 0.65, "external_ptm": 0.78, "external_pae": 5.8181, "ipsae": 0.3527, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.67, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.45, "interface_hydrophobicity": 53.33}
11/15 | r1a-p2-hT10-s32-008-s1 | conservative-opt | failed=['sc_rmsd', 'external_iptm', 'ipsae', 'interface_hbonds']
      {"sc_rmsd": 14.15, "clashes": 0, "pdockq2": 0.6171, "external_plddt": 0.9064, "external_iptm": 0.73, "external_ptm": 0.82, "external_pae": 5.3561, "ipsae": 0.4891, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 4, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.8, "interface_hbonds": 1.0, "surface_hydrophobicity": 0.35, "interface_hydrophobicity": 53.85}
11/15 | r1a-p2-hT10-s32-031-m3 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'ipsae']
      {"sc_rmsd": 4.79, "clashes": 0, "pdockq2": 0.169, "external_plddt": 0.9038, "external_iptm": 0.51, "external_ptm": 0.73, "external_pae": 6.9588, "ipsae": 0.1128, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 50.0}
11/15 | r1a-p2-s9b-mpnn-022-v1 | conservative-opt | failed=['sc_rmsd', 'external_iptm', 'ipsae', 'interface_shape_comp']
      {"sc_rmsd": 9.12, "clashes": 0, "pdockq2": 0.5157, "external_plddt": 0.9009, "external_iptm": 0.73, "external_ptm": 0.8, "external_pae": 5.452, "ipsae": 0.4813, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 0.8824, "interface_shape_comp": 0.58, "interface_hbonds": 10.0, "surface_hydrophobicity": 0.4, "interface_hydrophobicity": 52.94}
11/15 | r1a-p2-s9b-mpnn-051-v1 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'ipsae']
      {"sc_rmsd": 4.15, "clashes": 0, "pdockq2": 0.1545, "external_plddt": 0.8901, "external_iptm": 0.51, "external_ptm": 0.7, "external_pae": 7.5156, "ipsae": 0.1284, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.73, "interface_hbonds": 10.0, "surface_hydrophobicity": 0.37, "interface_hydrophobicity": 52.94}
10/15 | r1a-hT05-s31-mpnn-002 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 5.16, "clashes": 0, "pdockq2": 0.141, "external_plddt": 0.8994, "external_iptm": 0.49, "external_ptm": 0.72, "external_pae": 6.9077, "ipsae": 0.1105, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 50.0}
10/15 | r1a-hT05-s31-mpnn-003 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae']
      {"sc_rmsd": 4.4, "clashes": 0, "pdockq2": 0.0591, "external_plddt": 0.8853, "external_iptm": 0.41, "external_ptm": 0.66, "external_pae": 8.9503, "ipsae": 0.014, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 60.0}
10/15 | r1a-hT05-s31-mpnn-009 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 5.13, "clashes": 0, "pdockq2": 0.2282, "external_plddt": 0.895, "external_iptm": 0.55, "external_ptm": 0.74, "external_pae": 6.4847, "ipsae": 0.2184, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.77, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.45, "interface_hydrophobicity": 52.94}
10/15 | r1a-hT05-s31-mpnn-025 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 3.01, "clashes": 0, "pdockq2": 0.3773, "external_plddt": 0.9063, "external_iptm": 0.65, "external_ptm": 0.79, "external_pae": 5.5569, "ipsae": 0.3281, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.54, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 57.14}
10/15 | r1a-hT10-s32-mpnn-016 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 3.46, "clashes": 0, "pdockq2": 0.2497, "external_plddt": 0.8944, "external_iptm": 0.54, "external_ptm": 0.73, "external_pae": 6.8065, "ipsae": 0.1915, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.58, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 50.0}
10/15 | r1a-hT10-s32-mpnn-017 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae']
      {"sc_rmsd": 4.83, "clashes": 0, "pdockq2": 0.0689, "external_plddt": 0.8912, "external_iptm": 0.43, "external_ptm": 0.68, "external_pae": 8.4056, "ipsae": 0.0134, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.38, "interface_hydrophobicity": 50.0}
10/15 | r1a-hT10-s32-mpnn-025 | conservative-opt | failed=['external_iptm', 'external_ptm', 'ipsae', 'interface_hbonds', 'surface_hydrophobicity']
      {"sc_rmsd": 3.75, "clashes": 0, "pdockq2": 0.3578, "external_plddt": 0.8718, "external_iptm": 0.67, "external_ptm": 0.78, "external_pae": 6.3006, "ipsae": 0.3889, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.69, "interface_hbonds": 2.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 62.5}
10/15 | r1a-p2-hT10-s32-026-m4 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae']
      {"sc_rmsd": 4.2, "clashes": 0, "pdockq2": 0.066, "external_plddt": 0.8883, "external_iptm": 0.42, "external_ptm": 0.68, "external_pae": 8.1948, "ipsae": 0.0236, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.7, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.39, "interface_hydrophobicity": 53.33}
 9/15 | r1a-hT10-s32-mpnn-015 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 5.13, "clashes": 0, "pdockq2": 0.0298, "external_plddt": 0.8718, "external_iptm": 0.23, "external_ptm": 0.6, "external_pae": 10.5075, "ipsae": 0.0122, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 5, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 7.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 57.14}
 9/15 | r1a-hT10-s32-mpnn-022 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 4.01, "clashes": 0, "pdockq2": 0.0716, "external_plddt": 0.8781, "external_iptm": 0.43, "external_ptm": 0.66, "external_pae": 8.6908, "ipsae": 0.0164, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.78, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 52.94}
 9/15 | r1a-hT10-s32-mpnn-037 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 4.34, "clashes": 0, "pdockq2": 0.0552, "external_plddt": 0.8806, "external_iptm": 0.41, "external_ptm": 0.65, "external_pae": 8.9147, "ipsae": 0.0128, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.72, "interface_hbonds": 6.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 53.33}
 9/15 | r1a-hT10-s32-mpnn-045 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 4.35, "clashes": 0, "pdockq2": 0.0953, "external_plddt": 0.8776, "external_iptm": 0.48, "external_ptm": 0.68, "external_pae": 8.2095, "ipsae": 0.0682, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.71, "interface_hbonds": 9.0, "surface_hydrophobicity": 0.44, "interface_hydrophobicity": 56.25}
 9/15 | r1a-p2-s9a-mpnn-024-v1 | conservative-opt | failed=['sc_rmsd', 'pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae']
      {"sc_rmsd": 12.97, "clashes": 0, "pdockq2": 0.0425, "external_plddt": 0.8208, "external_iptm": 0.33, "external_ptm": 0.61, "external_pae": 10.6519, "ipsae": 0.0123, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 4, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.73, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.37, "interface_hydrophobicity": 53.85}
 8/15 | r1a-hT05-s31-mpnn-006 | conservative-opt | failed=['sc_rmsd', 'pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 11.32, "clashes": 0, "pdockq2": 0.0471, "external_plddt": 0.889, "external_iptm": 0.32, "external_ptm": 0.63, "external_pae": 9.1843, "ipsae": 0.0126, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 4, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.62, "interface_hbonds": 3.0, "surface_hydrophobicity": 0.48, "interface_hydrophobicity": 60.0}
 8/15 | r1a-hT05-s31-mpnn-010 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 4.38, "clashes": 0, "pdockq2": 0.0306, "external_plddt": 0.8768, "external_iptm": 0.25, "external_ptm": 0.6, "external_pae": 10.0753, "ipsae": 0.0117, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 7, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.52, "interface_hbonds": 4.0, "surface_hydrophobicity": 0.46, "interface_hydrophobicity": 50.0}
 8/15 | r1a-hT05-s31-mpnn-027 | conservative-opt | failed=['sc_rmsd', 'pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 17.76, "clashes": 0, "pdockq2": 0.0183, "external_plddt": 0.8462, "external_iptm": 0.19, "external_ptm": 0.54, "external_pae": 11.9213, "ipsae": 0.0, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 11, "percent_interface_cdr": 0.9231, "interface_shape_comp": 0.68, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 61.54}
 8/15 | r1a-hT10-s32-mpnn-034 | conservative-opt | failed=['pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'interface_shape_comp', 'surface_hydrophobicity']
      {"sc_rmsd": 3.98, "clashes": 0, "pdockq2": 0.0463, "external_plddt": 0.8815, "external_iptm": 0.37, "external_ptm": 0.65, "external_pae": 9.3352, "ipsae": 0.013, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 6, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.58, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.43, "interface_hydrophobicity": 56.25}
 8/15 | r1a-hT10-s32-mpnn-042 | conservative-opt | failed=['sc_rmsd', 'pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 28.19, "clashes": 0, "pdockq2": 0.0295, "external_plddt": 0.8618, "external_iptm": 0.39, "external_ptm": 0.65, "external_pae": 9.8322, "ipsae": 0.0117, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 9, "percent_interface_cdr": 0.7368, "interface_shape_comp": 0.62, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.47, "interface_hydrophobicity": 52.63}
 8/15 | r1a-hT10-s32-mpnn-051 | conservative-opt | failed=['sc_rmsd', 'pdockq2', 'external_iptm', 'external_ptm', 'external_pae', 'ipsae', 'surface_hydrophobicity']
      {"sc_rmsd": 9.38, "clashes": 0, "pdockq2": 0.014, "external_plddt": 0.8202, "external_iptm": 0.26, "external_ptm": 0.57, "external_pae": 12.5608, "ipsae": 0.0107, "binder_near_hotspot": true, "cdr3_hotspot_contacts": 8, "percent_interface_cdr": 1.0, "interface_shape_comp": 0.64, "interface_hbonds": 5.0, "surface_hydrophobicity": 0.42, "interface_hydrophobicity": 46.15}```

---

## 5. P3（staged pool，零建模成本）与未评分项
- 已把 n006-002 `pool.json` 的 174 条设计复制进本 run（`candidates-pool.json`；`sha256_local == sha256_src` 全部一致；`structure_file` 已改写为本 run 相对路径），切成 `batches/pool-fw-01..07`（hT20/hT25 框架重采样 80 条）+ `batches/pool-hit-01..08`（`hs-*` 单点突变 94 条）。
- 队列（依主会话 feedback）：`pool-fw` 次之，**`hs-*` 排最后**（锚点 `hit-s9b-057`，历史 ipsae 余量仅 0.0019，扰动代价大于收益）。
- **实际：pool 一条都未评分**（GPU 竞争下预算被 P1/P2 吃满）→ **如实记为「未评分」，不是失败**。
- 其他未评分：`r1a-hT10-s32-mpnn-037..048`(F 批 12)、`-051..064`(G 批 pending 14)、`batches/b1..b5-hT05.json` 除 b1 外 52 条、部分 P2 变体（026-m?/027/031/033/008 的未跑项、`038-v1`）。逐条见 `.pending_dump.txt`。

---

## 6. 复现信息
- 脚本：`scripts/{build_set.py, verify_pdb.py, analyze_surface.py, make_p2.py, make_p2_fresh.py, make_surfdrop.py, make_safe_variants.py, make_batches.py, summarize.py, queue_driver.py}`
- 数据：`candidates-*.json`、`batches/*.json`、`designs/<id>/{design.pdb,result.json}`、`reward-*/{metrics.json,attempt-*/,candidates/}`、`p2/SHA256.txt`、`sets/SHA256.txt`、`logs/`。
- 汇总：`python3 workers/conservative-opt/scripts/summarize.py`（`--pend` 打印未评分）。

---

## 7. 环境/阻塞/遗留（如实）
- **GPU 等待是主要瓶颈**。`minimum_free_gpu_mb=20000`（卡 24 GB，需近乎空卡），入口用 `assets/locks/gpu-GPU-node003-N.lock` flock + 本机显存探测分配：
  - `reward-A-hT10-b1` 02:19 提交后**饿死约 38 分钟**，02:57 才拿到卡；同批 B/D 早已在跑。
  - 03:47 实测 `GPU-node003` 的 **0–7 号锁全部 HELD**，而 `nvidia-smi` 多张卡 0 MiB/低占用（持锁方处于 CPU 阶段或不同命名空间）；本容器内只有自己的 L/U 两个持锁者 → 该时段我的 T/W/F/G 4 条流全部 `waiting_gpu`。**未绕过入口、未手工占卡。**
  - 主会话确认 1/2/4/5 号卡多次空闲后，把 reward 流上限由 4 提到 6（仍全部走 `gpu_lease`）；实测 6 条并发可跑。
- **后台进程**：Codex 会话结束会回收普通 `&` 子进程；统一改用 `setsid … </dev/null >log 2>&1 &` + `disown` 后稳定。
- **遗留**：`queue_driver.py` 设 04:20Z（`STOP_NEW_JOBS`）后不再启动新长作业；在飞 reward 调用在自身 timeout（≤05:08 硬截止）内自然结束。结束状态与清理见 §7.1。
- 未读/未改任何凭证、原生会话存储、run 元数据；未编辑任何其它 run（历史/兄弟 run 只读，仅复制）。



---

## 7.1 收尾记录（04:52Z 冻结快照）
- 冻结时已评 **116 条**：`{15:8, 14:25, 13:32, 12:19, 11:13, 10:8, 9:5, 8:6}`。
- `queue_driver.py` 已于 **04:20:16Z 自动退出**（`stop: past 04:20Z`），**04:20Z 之后未再启动任何新的长作业**。
- 冻结时仍有 2 条本 run 的 reward 流在自身 timeout 内运行（`reward-J-hT05-b4(5/12)`、`-W-p2-safe(2/4)`），另有 `reward-H-hT05-b2` 一直在 `waiting_gpu`。这些流由各自 `tools.py reward` 进程持有，**由入口在自身 timeout / 05:08 硬截止时自动终止**；其已完成候选已写入各自的 `metrics.json`（上面的 116 条即已含）。
- **收尾清理（04:51:03Z）**：已 kill 本 run 剩余 3 条在飞 reward 流及其 invoke 子进程
  `reward-W-p2-safe(pid 40975/66071)`、`reward-H-hT05-b2(pid 45585)`、`reward-J-hT05-b4(pid 51576/59285)`；kill 后 `ps -eo args | grep conservative-opt` 无本 run 进程残留（进程快照存 `logs/final-procs.txt`）。kill 只丢弃各流**当前未完成的那 1 条**候选，已完成候选全部已落 `metrics.json`。
- `queue_state.json` 记录了本 run 启动过的全部批（含未跑到的）；`scripts/queue_driver.py` 已于 04:20:16Z 自行退出，无 Python 级守护进程/孤儿残留。
- 复核命令：`ps -eo pid,args | grep conservative-opt/reward`；`ls workers/conservative-opt/reward-*/metrics.json`。
- 未评分项（明确记为「未评分」）：`r1a-hT10-s32-mpnn-045..064` 中的少数、`batches/b4/b5-hT10` 尾项、`batches/b2..b5-hT05` 大部、`p2-fresh-033/008`（`-V`/`-W` 批）、`batches/pool-fw-01..07`、`batches/pool-hit-01..08`（hs-*）。逐条见 `.pending_dump.txt` 与 `queue_state.json`。
