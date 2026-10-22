# track-b-conservative（r1b）结果

工作目录 `WS = /data/fenyiliu/kangti/runs/20261014-hsa-d2-vhh-night-r1b-001`。
本文件的**全部数字都是结构筛选证据**（fresh AF3 + PyRosetta，15 条冻结规则），**不是实验结合证据**，不能当作结合能力读。
判分口径：`scored-candidates.csv` 的 pass/fail 由 `analyze.py` 直接在真实 `metrics.json` 上按
`/data/fenyiliu/kangti/src/biology/reward.json` 的 15 条规则重算，不采信任何自报分数。
本 run 的 reward/calculator/target 配置与 R1A **逐字节相同**（已核对 `context.json` 的 `target/reward/calculator/toolbox`），
所以 R1A 的历史数字可以用作对照。

---

## 1. 结论摘要

- **本 run 新增 15/15：2 条**（两条都是「先补一个容错 A/C 替换，把 interface_shape_comp 抬过 0.6」的产物）：
  1. `gB_ctrl012_S100A-G55A`（父本 `ctrl_cdr2-broad012`，`S100A+G55A`；shape 0.60 / hyd 50.0 / ipSAE 0.779 / sc_rmsd 2.11）
     —— **解决了 R1A 第一条 shape 边界** `g5_ctrl012_G55A`（0.57 → 0.60）。
  2. `pF_m2004_G55A-S100C`（父本 `m2_m004__m004b__mpnn-004`，`G55A+S100C`；shape 0.61 / hyd 52.94 / ipSAE 0.794 / ipTM 0.89 / sc_rmsd 1.74）
     —— **解决了 R1A 第二条 shape 边界** `g5_m2004_G55A`（0.58 → 0.61）。
  两条都有**零/极小余量**风险：前者 shape 恰好 0.60、后者 `surface_hydrophobicity` 恰好 0.40（阈值 `le 0.4`）——见 §5。
- **本 run 另有 2 条「只差 1 项」的近失候选**（都已实测，如实保留）：
  `pG_m2004_G55A-S100T` = **14/15，只卡 `interface_shape_comp`**（shape 0.57；hyd 47.37、ipSAE 0.731、ipTM 0.86、sc_rmsd 1.73 全过）——
  说明「在 G55A 基座上补 S100 替换」保住了界面识别，但补 `S100T` 抬不动 packing（补 `S100C` 才到 0.61）。
  `pF_ctrl012_G55A-Y109F` = **13/15，卡 `interface_hydrophobicity`（44.44 < 45）与 `surface_hydrophobicity`（0.42 > 0.4）**，
  但 shape 已到 0.60、ipSAE 0.718、ipTM 0.82、sc_rmsd 3.58 —— 同一个 `ctrl012+G55A` 基座上 `S100A`（hyd 50.0）比 `Y109F`（hyd 44.44）好。
- **确认的负家族（本 run 实测 11 条，全部 `ipSAE→0`）**：`G55/G56/S100` 上的 `V/L/I/M` 单点、
  以及 `S100A+*`/`G55A+*` 双点，都会让 AF3 不再把这个序列识别为该界面。**同父本的 A 版本却过门。**
  本 run 共评 **15** 条，其中 11 条 `ipSAE→0`（见 §6.3）。
- **`interface_shape_comp` 与设计结构无关**（源码层核实，§6.1）：它算在 **AF3 预测复合物 relax 后**，
  所以「对设计结构做界面 relax」不能改 shape_comp，只能改 `sc_rmsd`。改 shape 的唯一杠杆是序列。
- **「补一个替换抬 shape_comp」的机制已复现 2 次**，但**替换字母极挑**（§6.5）：
  同一个基座 `m2004_G55A` 加 `S100C` → 15/15，加 `S100T` → shape 仍 0.57（14/15）、加 `Y109F` → `ipSAE→0`；
  同一个基座 `ctrl012_G55A` 加 `S100A` → 15/15，加 `Y109F` → shape 0.60 但 hyd 掉到 44.44（13/15），加 `S100C`/`S100T` → `ipSAE→0`。**必须逐组合实测。**
- **ProteinMPNN（窄位点 + 低温）对 `interface_hydrophobicity` 零收益**（96 条提案，最大 Δhyd = 0，§4）。
- **算力现实**：本 run 后段 8 张 GPU 的 lease 全部被其他进程持有（其中多张显存 1–4 MiB、利用率 0%，实质闲置），
  本 worker 的两个批次自 05:26 起长期停在 `waiting_gpu`（`reward-pR2a/attempt-01/call.json`），
  因此 §7 有大量「已建好设计但未评分」的候选。

---

## 2. 做了哪些工作

1. **复用与移植**：只读复制 R1A 的 11 个父本 `parents/*.design.pdb` 与脚本；
   重写 `mkvariants.py`（对每个突变断言野生型字母）/`thread.py`（`tools.py design`，PyRosetta `mutate_residue` + 6 Å repack，2 并发）/
   `mkcands.py`/`relaxed_iface.py`/`analyze.py`。共 **64 个设计模型**（thread-pA 12 / pB 12 / pD 12 / pF 12 / R2 16）。
   **校验**：62 条候选 JSON 全部满足「candidate.sequence == parent 序列 + 声明的突变」，且 structure_file 的
   A 链 188 aa / B 链 122 aa 且与 sequence 完全一致（脚本见 §9 记录）。
2. **廉价 CPU 预筛**：在**设计结构**上算 4 Å 界面疏水比例（`relaxed_iface.py`）只用于**排序**。
   注意口径差异：reward 的 `interface_hydrophobicity` 算在 **AF3 预测复合物**上，两者不能互相替代；
   R1A 的 `prescreen.py` 在本环境因缺 `Bio.PDB` 返回 None，故未采用。
3. **ProteinMPNN 窄位点低温采样**（任务 B4）：`--positions 54-58,99-104 --temperature 0.1 --count 48`，
   在 `m2004` 与 `mp024` 上各一板（`sample-m2004-T0.1/`、`sample-mp024-T0.1/`，原始 `sequences.json` 保留）。
4. **送评**（全部走 `workers/_shared/slot_reward.sh`，全局 3 槽 flock）：
   `reward-pA`(12) / `reward-pB`(12) / `reward-pD`(12，被主会话反馈 01 判定为负家族后中止，未评) /
   `reward-pR2a`(8) / `reward-pF`(定稿面板 7 条，全部压在 shape_comp 线上) / `reward-pE`(2) / `reward-pR2b`(4)。
   收到反馈 01/02 后：停掉 55/56/100 的 `V/L/I/M` 与双点 A，把 `reward-pF` 重写成**单一方向**——
   `G55A + 一个补偿替换（S100A/C/T、Y109F）`，即复现 `gB_ctrl012_S100A-G55A` 的抬 shape 思路：
   `pF_m2004_G55A+S100C`、`pF_ctrl012_G55A+S100C`、`pF_m2004_S100T`、`pG_m2004_G55A+S100T`、
   `pG_ctrl012_G55A+S100T`、`pF_m2004_G55A+Y109F`、`pF_ctrl012_G55A+Y109F`（按 ROI 排序）。
   `reward-pE/pR2b` 留作「方向 2：未测过的极性界面位点单点 A」的备份批。
5. **按 `failed_rules` 迭代**：pA/pB 首轮返回 `ipSAE→0` 后，立即停掉 V/L/I/M 枚举与双点 A，把剩余额度转到
   (a) `shape_comp` 边界（`ctrl012/S100A+G55A` 等）、(b) 未测过的单点 A/S/T/C 替换、
   (c) 15/15 父本上的「界面中性」单点（`Y109F`/`E6D`/`K65R`）。
6. **进程管理**：自写 `drive.py` 串行调度器，保持最多 2 个自家 reward 批次并发、自动续跑、
   **06:45 UTC 后不再启动新批次（`reward-pF` 是 06:11 启动的、唯一跨过 07:00 的既存批次，按规则允许跑完）**、
   07:22 UTC 该批次自然跑完（`pending_candidates` 空）后不再送评，**07:25 UTC 前 kill 掉自己起的所有进程**。

时间线（UTC）：04:50 起；04:55 `reward-pA` 送评；05:26 起 GPU lease 被外部占满、吞吐≈0；
06:11 `reward-pF`（shape 线定稿面板）拿到 lease 开跑；06:15 `reward-pR2a` 因 id 带 `+` 的 bug 浪费一次 lease；
06:45 之后不再开新批次；07:22 `reward-pF` 7 条全部返回；07:24 定稿本文件；07:25 释放自起进程。

---

## 3. 证据路径

| 内容 | 路径（相对 `WS`） |
|---|---|
| 父本拷贝（只读来源：R1A） | `workers/track-b-conservative/parents/*.design.pdb` |
| 移植设计模型（**先于评分存在**） | `workers/track-b-conservative/thread-{pA,pB,pD,pF,pG,R2}/<id>/design.pdb`（+ `result.json`） |
| 候选 JSON（送评原文） | `workers/track-b-conservative/candidates-p{A,B,D,R2a,R2b,F,G,E}.json` |
| reward 原始返回 | `workers/track-b-conservative/reward-p{A,B,R2a,F}/metrics.json`、`reward-report.json`、`candidates/<id>/{design,prediction,geometry/relaxed}.pdb` |
| ProteinMPNN 原始输出 | `workers/track-b-conservative/sample-m{2004,p024}-T0.1/{sequences.json,native/}` |
| 机读汇总表 | `workers/track-b-conservative/scored-candidates.csv`（id/parent/mutations/15 项指标/passed_rules/failed_rules） |
| 定稿用表格与日志 | `tables.md`、`analyze.out`、`drive.log`、`thread-p*.log` |
| 主会话汇总（含 track A） | `workers/orchestration/scored-candidates.csv` |

---

## 4. ProteinMPNN 窄位点采样：负结果（保留证据）

`sample-m2004-T0.1/sequences.json`、`sample-mp024-T0.1/sequences.json`（各 48 条，T=0.1）。
按「相对父本在设计结构上的界面疏水残基数变化 Δhyd」排序，**48 + 48 条里最大 Δhyd = 0**；
高频提案是 `M102L`（等疏水）、`V58T`/`A57Y`（中性或等疏水）、`G103S`（极性）。
即 **ProteinMPNN（窄位点 + 低温）不会给出抬高界面疏水比例的序列**，与 R1A「全域 384 条零收益」一致。
**结论：不要再用 MPNN 采样去攻 `interface_hydrophobicity`。**

---

## 5. 新增 15/15 清单

| # | id | 来源 | parent | mutations | hyd | shape | ipTM | pTM | ipSAE | plddt | pdockq2 | sc_rmsd | hbonds | surf_hyd | 证据路径 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `gB_ctrl012_S100A-G55A` | **本 run 新候选** | `ctrl_cdr2-broad012`（R1A 14/15，hyd 42.86） | `S100A+G55A` | 50.0 | 0.60 | 0.88 | 0.90 | 0.779 | 0.912 | 0.8154 | 2.11 | 10.0 | 0.39 | `reward-pB/metrics.json`；设计 `thread-pB/gB_ctrl012_S100A+G55A/design.pdb`；候选 `candidates-pB.json` |
| 2 | `pF_m2004_G55A-S100C` | **本 run 新候选** | `m2_m004__m004b__mpnn-004`（R1A 15/15） | `G55A+S100C` | 52.94 | 0.61 | 0.89 | 0.91 | 0.794 | 0.913 | 0.8237 | 1.74 | 9.0 | **0.40** | `reward-pF/metrics.json`；设计 `thread-pF/pF_m2004_G55A+S100C/design.pdb`；候选 `candidates-pF.json` |

- **零/极小余量警告**（都必须标出来，不能当稳健解）：
  - 候选 1：`interface_shape_comp` 规则 `ge 0.6`，其值**恰好 0.60**（舍入后压线）。
  - 候选 2：`interface_shape_comp` = 0.61（余量 0.01），但 `surface_hydrophobicity` = **恰好 0.40**，
    规则为 `le 0.4`，即**同样压线**。两条都可能在 AF3/relax 扰动下掉门。
  - 相比之下 R1A 的 `m2004_S100A+G55A`（15/15，shape 0.65）才是有余量的稳健 shape 解。
- 两条的共同机制：「G55A 掉 packing → 在 S100 补一个替换把 packing 抬回去」。
  候选 2 与 R1A `m2004_S100A+G55A`（shape 0.65）互为旁证；候选 1 与 R1A `g6_ctrl012_S100A`（单点，shape 0.63）互为旁证。

---

## 6. 14/15 卡点明细与原因

### 6.1 卡在 `interface_shape_comp ≥ 0.6`（R1A 2 条已全解决；本 run 线内又出 1 条新的 14/15）

| id | parent + 突变 | shape | hyd | ipSAE | 现状 |
|---|---|---|---|---|---|
| `g5_ctrl012_G55A` | ctrl012 + G55A | 0.57 | 47.37 | 0.747 | **本 run 已解决** → `+S100A` = 15/15 `gB_ctrl012_S100A-G55A`（shape 0.60） |
| `g5_m2004_G55A` | m2004 + G55A | 0.58 | 47.62 | 0.762 | **本 run 已解决** → `+S100C` = 15/15 `pF_m2004_G55A-S100C`（shape 0.61）；另有已知解 R1A `m2004+S100A+G55A`（shape 0.65） |

⇒ **R1A 遗留的两条 `interface_shape_comp` 边界、本 run 全部解决（各新增 1 条 15/15）。**

**本 run 在 shape 线上的完整实测矩阵（7 条，逐条真评，全部来自 `reward-pB`/`reward-pF`）**：

| 基座（parent + 突变） | 叠加的补偿替换 | shape | hyd | ipSAE | 结果 |
|---|---|---|---|---|---|
| ctrl012 + G55A | `S100A` | **0.60** | 50.0 | 0.779 | **15/15**（`gB_ctrl012_S100A-G55A`） |
| ctrl012 + G55A | `Y109F` | **0.60** | 44.44 | 0.718 | **13/15**，卡 hyd(44.44<45) + surface_hyd(0.42>0.4)（`pF_ctrl012_G55A-Y109F`） |
| ctrl012 + G55A | `S100C` | 0.56 | 55.56 | 0.000 | 崩（`pF_ctrl012_G55A-S100C`） |
| ctrl012 + G55A | `S100T` | 0.69 | 65.62 | 0.000 | 崩：shape/hyd 反而最高，但 AF3 丢界面（`pG_ctrl012_G55A-S100T`） |
| m2004 + G55A | `S100C` | **0.61** | 52.94 | 0.794 | **15/15**（`pF_m2004_G55A-S100C`） |
| m2004 + G55A | `S100T` | 0.57 | 47.37 | 0.731 | **14/15**，只卡 shape（`pG_m2004_G55A-S100T`） |
| m2004 + G55A | `Y109F` | 0.56 | 47.37 | 0.000 | 崩（`pF_m2004_G55A-Y109F`） |

⇒ 同一个基座上叠一个替换：**7 条里 2 条 15/15、2 条 14/13、3 条崩**。
`S100C` 只能救 m2004 基座、救不了 ctrl012 基座；`S100T` 在 m2004 基座上保界面但抬不动 shape，在 ctrl012 基座上直接崩。
**「叠一个 A 替换把 shape 抬过 0.6」这条思路只在本 run 复现 2 次，其余 5 条都不成立**——不可当成通用套路。

**本 run 新增的 shape 边界 14/15 明细**（入 `scored-candidates.csv`）：

| id | parent + 突变 | shape | hyd | ipSAE | ipTM | sc_rmsd | 唯一失败规则 |
|---|---|---|---|---|---|---|---|
| `pG_m2004_G55A-S100T` | m2004 + G55A+S100T | 0.57 | 47.37 | 0.731 | 0.86 | 1.73 | `interface_shape_comp`（差 0.03） |

**机制（已在源码核实，纠正一条流传的误解）**：
`src/biology/geometry.py::calculate` 先用 `prediction_geometry()` 在 **AF3 预测复合物**上做
`pr_relax` + `InterfaceAnalyzerMover`，`interface_shape_comp = sc_value`；
`design_pdb` 只在最后用于 `align_pdbs` + `unaligned_rmsd` 算 `sc_rmsd`。
⇒ **shape_comp 与设计（移植）结构无关**，对其做界面受限 relax 不会改变 shape_comp，
**只有改序列**（→ 改 AF3 姿态与侧链 packing）才能动它。同一机制也说明 hyd / hbonds / surface_hydrophobicity
全部是**序列驱动**的。

### 6.2 卡在 `interface_hydrophobicity ≥ 45`（R1A 遗留 7 条，只读复核）

| id | parent/血统 | hyd | shape | ipSAE | 卡住的原因 |
|---|---|---|---|---|---|
| `ctrlb_ctrl_cdr2-broad012` | ctrl012 父本 | 42.86 | 0.70 | 0.751 | 差 2.14；本 run 与 R1A 均已解决（`S100A`；本 run 再加 `G55A` 得 15/15） |
| `ctrlb_mp_hotspot_y32_s30v__mpnn-024` | mp024 父本 | 42.86 | 0.65 | 0.752 | R1A `G55A`/`S100A`/`G56A` 三个单点都能过门，属已解 |
| `ctrlb_m2_m004__m004b__mpnn-027` | m2027 父本 | 38.89 | 0.64 | 0.794 | 差 6.11；R1A `G55A` 过门，属已解 |
| `g5_mp004_G55A` | mp004 + G55A | 42.11 | 0.67 | 0.816 | 关键反例：**G55A 把父本 47.62 拉低到 42.11** ⇒ 加一个疏水残基会改变界面残基集合，hyd 可能不升反降 |
| `g7_ctrl003_G56A` | ctrl003 + G56A | 40.0 | 0.61 | 0.677 | ctrl003 极脆（`G55A`/`S100A` 单点即崩），且 `G56A` 把 hyd 拉低 |
| `graft_p004_S104A` | 生成式嫁接（track A 血统） | 42.11 | 0.67 | 0.806 | 本 run 不做（归 track A） |
| `graft_p004_S104A_V106T_Y109F` | 生成式嫁接（track A 血统） | 42.11 | 0.68 | 0.799 | 同上 |

**本 run 新增的 hyd 边界近失（1 条）**：
`pF_ctrl012_G55A-Y109F`（ctrl012 + G55A+Y109F）= **13/15**，hyd **44.44**（差 0.56）、`surface_hydrophobicity` 0.42（超 0.02），
而 shape 已到 0.60、ipSAE 0.718、ipTM 0.82——即它把 R1A 的 shape 缺口补上了，却把 hyd 从 47.37 拉到 44.44、把 surface_hyd 从 0.39 拉到 0.42。
**同一个 `ctrl012+G55A` 基座上，`S100A`（hyd 50.0 → 15/15）严格优于 `Y109F`（hyd 44.44 → 13/15）。**
这是「叠替换」不能只看 shape 的直接证据：**必须同时守住 hyd ≥45 与 surface_hydrophobicity ≤0.4 两条边界。**

**根因**：`interface_hydrophobicity = 100 × 疏水界面残基数 / 界面残基数`，集合来自 AF3 预测复合物。
可用杠杆只有两条——(i) 把界面极性残基换成疏水（抬分子），(ii) 让极性残基退出接触集（缩分母）。
但 **55/56/100 邻域对替换字母极度敏感**：实测只有 `A` 稳定可用（`S/T/C` 未测完），
`V/L/I/M/F` 与「A+A」双点都会触发 **AF3 丢失界面**（见 §6.3）。
而「抬分子」还会同时改变集合，导致 hyd 有时反而下降（`g5_mp004_G55A`）。
⇒ **hyd 边界不是靠「换更大的疏水残基」能推过去的，这是本批最硬的墙。**

### 6.3 负家族实测明细（本 run 15 条已评分中有 **11 条** `ipSAE→0`）

| id | parent + 突变 | hyd | shape | ipTM | ipSAE | sc_rmsd | 失败规则数 |
|---|---|---|---|---|---|---|---|
| `gA_m2004_S100V` | m2004 + S100V | 46.15 | 0.63 | 0.09 | 0.000 | 59.56 | 9/15 |
| `gA_mp024_S100V` | mp024 + S100V | 56.25 | 0.62 | 0.16 | 0.000 | 17.59 | 6/15 |
| `gA_mp004_G56V` | mp004 + G56V | 47.06 | 0.59 | 0.16 | 0.000 | 13.87 | 7/15 |
| `gA_mp004_G56L` | mp004 + G56L | 53.57 | 0.66 | 0.10 | 0.000 | 60.93 | 9/15 |
| `gB_m2004_S100A-G55V` | m2004 + S100A+G55V | 45.16 | 0.61 | 0.15 | 0.000 | 56.60 | 9/15 |
| `gB_m2004_S100A-G56A` | m2004 + S100A+G56A | 58.82 | 0.55 | 0.13 | 0.000 | 3.21 | 7/15 |
| `gB_mp004_G55A-G56A` | mp004 + G55A+G56A | 50.00 | 0.70 | 0.37 | 0.000 | 2.51 | 5/15 |
| `pF_ctrl012_G55A-S100C` | ctrl012 + G55A+S100C | 55.56 | 0.56 | 0.22 | 0.000 | 17.24 | 7/15 |
| `pF_m2004_S100T` | m2004 + S100T（单点） | 37.93 | 0.56 | 0.08 | 0.000 | 60.15 | 12/15 |
| `pF_m2004_G55A-Y109F` | m2004 + G55A+Y109F | 47.37 | 0.56 | 0.17 | 0.000 | 15.96 | 9/15 |
| `pG_ctrl012_G55A-S100T` | ctrl012 + G55A+S100T | 65.62 | 0.69 | 0.09 | 0.000 | 59.86 | 5/15 |

**签名**：`hyd`/`shape` 可能仍然「好看」（上表多行 hyd 到 45–65、`pG_ctrl012_G55A-S100T` shape 甚至 0.69），
但 `ipTM` 掉到 0.09–0.37、`ipSAE = 0`、`pae` 升高、`sc_rmsd` 3–61 Å。
**注意 `pG_ctrl012_G55A-S100T` 是全表最好的反例**：shape 0.69 / hyd 65.62 都是全批最高之一，却被 AF3 判为「不是这个界面」——
说明这两个界面指标在识别崩塌时**完全无判别力**，不能拿它们当通过信号。
这不是几何/疏水/碰撞问题，而是「AF3 不再认为这条序列属于该界面」。对照：同父本单点 **A** 版本
（`g6_m2004_S100A`、`g6_mp004_G56A`、`g5_mp024_G56A`、`gA?/gB?` 等）都是 15/15。

### 6.4 为什么「拥挤度」不能解释容错性（本 run 新增分析）

在 R1A 的 relaxed 预测复合物上统计每个界面残基与抗原的重原子接触（≤4.5 Å 对数、CB 6 Å 内抗原原子数）：

| parent | 位点 | 残基 | 接触对 ≤4.5 Å | 最近距离 | CB 6 Å 内抗原原子 |
|---|---|---|---|---|---|
| mp004 | 100 | S | 66 | 2.47 | 31 |
| mp024 | 100 | S | 79 | 2.10 | 35 |
| m2004 | 100 | S | 109 | 1.76 | 41 |
| m2027 | 100 | S | 121 | 1.83 | 41 |
| ctrl012 | 100 | S | 117 | 1.59 | 38 |
| ctrlhot | 100 | S | 100 | 1.86 | 39 |

而 `S100A` 的实测结果是：mp004 **崩**、mp024 过、m2004 过、m2027 **崩**、ctrl012 过、ctrlhot **崩**。
**口袋最松的 mp004 反而崩、最紧的 ctrl012/m2004 反而过** ⇒ **局部空间/拥挤度不能预测容错性**。
这与本 run 的机制前提一致：`predict.py::prediction_input` 只把**序列**交给 AF3，
「位点 × 替换 × 父本」的容错性是 **AF3 的序列驱动识别结果**，必须逐组合实测，不可外推。

### 6.5 同一基座上的“替换字母”敏感性（本 run 新增，核心负结果）

`G55A` 基座（shape 掉 packing 的 14/15）上补一个 S100 替换，实测：

| 基座 | 补偿替换 | 结果 | shape | ipSAE | 证据 |
|---|---|---|---|---|---|
| ctrl012 + G55A | `S100A` | **15/15** | 0.60 | 0.779 | `reward-pB` |
| ctrl012 + G55A | `S100C` | 崩 | 0.56 | 0.000 | `reward-pF` |
| m2004 + G55A | `S100C` | **15/15** | 0.61 | 0.794 | `reward-pF` |
| m2004 + G55A | `S100A` | 15/15（R1A 已知） | 0.65 | 0.762 | R1A `g5_m2004_S100A-G55A` |
| m2004 + G55A | `S100T` | **14/15（只卡 shape，shape 0.57）** | 0.57 | 0.731 | `reward-pF`（`pG_m2004_G55A-S100T`） |
| m2004 + G55A | `Y109F` | 崩 | 0.56 | 0.000 | `reward-pF`（`pF_m2004_G55A-Y109F`） |
| ctrl012 + G55A | `S100T` | 崩（shape 反而 0.69） | 0.69 | 0.000 | `reward-pF`（`pG_ctrl012_G55A-S100T`） |
| ctrl012 + G55A | `Y109F` | **13/15（shape 0.60 达标，卡 hyd 44.44 / surface_hyd 0.42）** | 0.60 | 0.718 | `reward-pF`（`pF_ctrl012_G55A-Y109F`） |
| m2004（无 G55A） | `S100A` | 15/15（R1A 已知） | 0.64 | 0.786 | R1A `g6_m2004_S100A` |
| m2004（无 G55A） | `S100V` / `S100T` | 崩 | 0.63 / 0.56 | 0.000 | `reward-pA` / `reward-pF` |

⇒ **“加一个疏水/近等排替换”到底会不会崩、会不会抬 shape，取决于「父本 × 基座 × 具体字母」的三元组合**：
`S100A` 在 ctrl012 基座上过、`S100C`/`S100T` 在 ctrl012 基座上崩；`S100C` 在 m2004 基座上过、`S100T` 保界面但抬不动 shape、`Y109F` 崩。
**7 条里只有 2 条复制出 15/15，另外 2 条停在 14/13、3 条崩。不可外推，组合必须逐条实测**（与 R1A 的结论一致，本 run 再次确认）。

---

## 7. 已建好设计但**未评分（未跑到）**的候选

完整清单见 `scored-candidates.csv` 中 `passed_rules` 为空、`failed_rules = not_scored` 的行：**共 42 条 / 57 条**
（本 run 建的候选 JSON 共 57 个 id / 62 个设计模型，最终 **15 条**真正拿到评分）。
未评分的 42 条分解：批次从未启动或长期停在 `waiting_gpu`（`reward-pA` 余 7、`reward-pB` 余 7、`reward-pD` 全 12、
`reward-pR2a` 全 8、`reward-pR2b` 全 4、`reward-pE` 全 2），再加 2 条「AF3 中途被 kill，记录为 `RuntimeError: AF3 cancelled`」。
它们的 `design.pdb` 都已先于评分存在，**用同一份 candidates 文件 + 同一 `--output` 可续跑**。按类别：

- **属于已确认负家族、不应再跑**：`reward-pA/pB` 中剩余的 `55/56/100` 的 `V/L` 单点与 `A+A` 双点（如 `gA_mp024_G56V`、
  `gA_mp024_G55V/G55L/G56L`、`gA_m2004_G55V/G55L`、`gA_ctrl012_G55V`、`gA_m2027_G55V`、`gB_mp024_G55A-G56A`、
  `gB_mp024_S100L`、`gB_ctrl012_G55L`）。
- **有价值但被 GPU 卡住未跑**：`reward-pR2a`(8) 与 `reward-pF`(12)，其中高优先的是
  `pR2_m2004_wt`（15/15 父本复评控制）、`pR2_mp024_G55A`（已知 15/15 复评控制）、`pR2_ctrlhot_G56A`（15/15 父本上的未测单点 A）、
  `pR2_ctrlhot_Y109F` 系（15/15 父本的界面中性单点）、`pR2_m2004_S100C`/`pF_*_S100T`（S/T/C 类替换）、
  `pR2_m2a029_wt`（未测父本是否本身过门）、`pR2_m2004_T31A`、`pE_m2004_N74A`（未测极性位点单点 A）。
- **被中止的批次**：`reward-pD`（12 条，S100C/T31A/V 等）——与 `reward-pR2a/pR2b` 有重叠，被反馈判定后未评。

---

## 8. 本 run 全部已评分候选（明细）

见 `tables.md` §A 与 `scored-candidates.csv`（含 parent、mutations、15 项真实指标、passed_rules、failed_rules）。
摘要：

| id | parent + 突变 | passed | 关键失败项 |
|---|---|---|---|
| `gB_ctrl012_S100A-G55A` | ctrl012 + S100A+G55A | **15/15** | — |
| `pF_m2004_G55A-S100C` | m2004 + G55A+S100C | **15/15** | — |
| `pG_m2004_G55A-S100T` | m2004 + G55A+S100T | 14/15 | 只卡 `interface_shape_comp`（0.57，差 0.03） |
| `pF_ctrl012_G55A-Y109F` | ctrl012 + G55A+Y109F | 13/15 | `interface_hydrophobicity` 44.44（<45）、`surface_hydrophobicity` 0.42（>0.4） |
| `gB_mp004_G55A-G56A` | mp004 + G55A+G56A | 10/15 | ipSAE→0（AF3 丢界面） |
| `gA_mp024_S100V` | mp024 + S100V | 9/15 | ipSAE→0 |
| `gA_mp004_G56V` | mp004 + G56V | 8/15 | ipSAE→0, shape 0.59 |
| `gB_m2004_S100A-G56A` | m2004 + S100A+G56A | 8/15 | ipSAE→0, shape 0.55 |
| `pF_ctrl012_G55A-S100C` | ctrl012 + G55A+S100C | 8/15 | ipSAE→0 |
| `gA_m2004_S100V` | m2004 + S100V | 6/15 | ipSAE→0, sc_rmsd 59.6 |
| `gA_mp004_G56L` | mp004 + G56L | 6/15 | ipSAE→0, sc_rmsd 60.9 |
| `gB_m2004_S100A-G55V` | m2004 + S100A+G55V | 6/15 | ipSAE→0, sc_rmsd 56.6 |
| `pF_m2004_G55A-Y109F` | m2004 + G55A+Y109F | 6/15 | ipSAE→0 |
| `pG_ctrl012_G55A-S100T` | ctrl012 + G55A+S100T | 5/15 | ipSAE→0（但 shape 0.69 / hyd 65.62 全批最高之一——负例） |
| `pF_m2004_S100T` | m2004 + S100T | 3/15 | ipSAE→0 + hyd 37.93 |

合计 **15 条已评分：2×15/15、1×14/15（shape）、1×13/15（hyd+surface_hyd）、11×`ipSAE→0`（崩）**。
（15/15 父本复评控制 `pR2_m2004_wt`、`pR2_mp024_G55A` 因 GPU 卡住未跑，属 §7 的未评分项；
本 run 因此**没有独立于 R1A 的父本复评对照**，这是本批的一个已知缺口。）

---

## 9. 下一步建议

1. **先补对照与低风险解**（GPU 一恢复就跑，优先级最高）：
   `pR2_m2004_wt`（15/15 父本复评）、`pR2_mp024_G55A`（已知 15/15 复评）、
   `pR2_ctrlhot_G56A`（15/15 父本上唯一未测的容错位点 A）、`pR2_m2a029_wt`（判定未测父本能否过门）。
2. **shape_comp 边界**：`S100A/C` 是已验证的「补 packing」字母，但**不要停在 0.60**；
   下一步应找能到 0.63–0.65 的组合（以 `ctrl012+S100A` 或 `m2004+S100A` 为基，再叠一个界面内小体积替换），
   把两条零余量解换掉。两个具体的续跑靶：
   - `pG_m2004_G55A-S100T`（**14/15，shape 0.57，其余 14 项全过**）→ 在 `m2004+G55A+S100T` 基座上再叠 `S100C`/`S100A` 型补偿或邻位小替换；
   - `pF_ctrl012_G55A-Y109F`（13/15）→ shape 已达标，改用 `S100A`（hyd 50.0）替代 `Y109F`（hyd 44.44）。
   不要对设计结构做界面 relax 去改 shape_comp（机制上无效，只会动 `sc_rmsd`）。
   **注意不要用 `S100C` 打 ctrl012 基座、不要用 `S100T` 打 ctrl012 基座**（本 run 实测都崩）。
3. **hyd 边界换思路**：停掉 55/56/100 的 `V/L/I/M/F` 与双点 A。改走
   (a) **未测过的极性/带电界面位点上的单点 A/S/T/C**（本 run 已准备 `T31A/V`、`S52V`、`N74A`、`S104T`、`G103S`，多数未跑到）；
   (b) **缩小分母**：把界面极性残基换 A/G 让其退出接触集。
   下手前先从 seed 复合物算 5 Å 接触面并标出「极性 且 未测」的位点。
   注意 `interface_hydrophobicity` 不是「越大越好」的单调函数：`ctrl012+G55A` 的 hyd 47.37，加 `Y109F` 反而掉到 44.44，
   而 `pG_ctrl012_G55A-S100T` 的 hyd 65.62 却是崩的——**hyd 只有在 AF3 保住界面的前提下才有意义，必须与 ipSAE 一起读**。
4. **低成本新 15/15 通道（信息量低，须诚实标注）**：在 15/15 父本上做**界面中性**单点（`Y109F`/`E6D`/`K65R`）。
   它们不改界面残基身份，理论上保住 15 条门——这能刷出「新的结构筛选通过序列」，但对「结合」的科学信息量很低，
   报告中必须与「界面疏水化」类候选区分开，不能混为结合证据。
5. **不要再投算力**：整条 CDR 生成式重设计（R1A 已证全崩）、ProteinMPNN 全域/窄域采样直接送评（本 run 证 Δhyd=0）。
6. **工程**：本批实测单候选 ≈6 min（AF3 ~2 min + Rosetta ~3–4 min，受 CPU 争用影响），
   且 8 张 GPU lease 被外部占满（多张实质闲置但锁未释放），导致 05:26 之后近乎零吞吐。
   下批应把 batch 切小（≤4 条/批）以便更早拿到 lease，并预留 GPU 排队时间；同时给 worker 一个「lease 长期拿不到」的降级预案
   （例如只保留 1 个在跑的批次 + 把其余候选写成可直接续跑的 JSON）。

---

## 10. 本 run 的失败与事故记录（如实保留）

1. **2026-10-14 06:15:08 — 一次 GPU lease 被浪费（我自己的 bug）**：
   `reward-pR2a/attempt-01` 在等了 49 分钟后**拿到了 GPU（`call.json.gpu_index = 1`）**，
   但候选 id 里带 `+`（`pR2_ctrl012_S100A+G55A`），`src/utils.py::safe_id` 直接拒绝：
   `Invalid identifier: 'pR2_ctrl012_S100A+G55A'`，整批立刻失败（`reward-pR2a.log`）。
   06:32 已把所有待评候选 JSON 的 id 改为 `-`（`G55A-S100C` 形式）并用 `safe_id` 本地校验通过后重投（attempt-02）。
   **教训**：候选 id 必须预先过 `safe_id`（只允许安全字符集），`mkcands.py` 里的 `replace('+','-')` 不能漏。
3. **GPU 饥饿与跨 07:00 的唯一既存批次**：05:26 之后 8 张 `gpu-GPU-node006-2404-*.lock` 长期全部被占，
   而 6–7 张卡显存使用 1–4 MiB、利用率 0%（实质闲置但 lease 未释放）。
   本 worker 的 `reward-pR2a`/`reward-pF` 长期停在 `waiting_gpu`（见各自 `attempt-01/call.json`），
   06:15 一次拿到 lease 又因事故 1 浪费。`reward-pF` 于 **06:49:38 拿到 gpu_index=2** 后开跑，
   07:22 跑完 7 条（~4.5 min/条），是本 run **唯一跨过 07:00 的批次**（06:11 启动，属既存批次，规则允许跑完；
   07:00 之后本 worker 未启动任何新批次）。**GPU 饥饿是本批只有 15/57 条拿到评分的直接原因。**

---

## 11. 声明

- 所有候选的 `design.pdb` 都在其评分之前生成：**15 条已评分**候选的 `design.pdb` 时间戳全部早于对应
  `reward-*/candidates/<id>/af3/input.json`（逐条核对，`design_before_scoring=True`；领先 10.9–110.5 分钟），
   **没有**用 AF3 预测结构回填设计结构去迎合 `sc_rmsd`。
- 缺失指标、失败候选、未跑到候选均按原样保留（`scored-candidates.csv` 的 `error` 列）；
  **42 条未评分候选不参与任何结论**，只列在 §7。
- 时间线合规：**07:00 UTC 后未启动任何新 reward 批次**；`reward-pF`（06:11 启动）作为既存批次于 07:22 跑完后即停；
  07:25 UTC 释放全部自起进程（`slot_reward.sh` / `tools.py reward` 均无残留）。
- 本文件中的分数只代表**结构筛选通过/不通过**，**不代表实验结合能力**；未做任何湿实验验证。
