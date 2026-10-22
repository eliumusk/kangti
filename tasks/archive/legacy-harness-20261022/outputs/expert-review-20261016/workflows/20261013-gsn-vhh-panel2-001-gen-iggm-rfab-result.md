# IgGM + RFantibody 臂 result（gsn-vhh-panel2-001）

工作目录：`/data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001/workers/gen-iggm-rfab/`。总纲 `task-01.md`，追加 `task-02.md`（H1 主攻）、`task-03.md`（单点 probe 反馈 + 收尾纪律）。
所有 reward 判定均来自本 run `reward`（fresh AF3，seed 20260929，`reward_version=germinal-af3-gsn-target-msa-screening-20261003`，`definition_revision=germinal-af3-live-pdl1-v1`）；不编造指标，缺失/失败/未启动如实列出。

## 0. 一句话结论
- **p4 锚定姿态上，CDR3 界面残基 R101→A（小侧链）做出 15/15 满门候选 `p4-R101A`**：sc_rmsd 2.00、interface_hydrophobicity 46.67、ipTM 0.88、ipSAE 0.7213、pDockQ2 0.8473、clashes 0、hbonds 12。它把历史 14/15 的唯一短板 `interface_hydrophobicity 40<45` 补齐，且没有牺牲 AF3 界面置信度。
- **次优 `p4R101A-S29A` = 14/15**（sc 3.91、iphob 50.0、ipTM 0.78、仅挂 ipsae 0.420）——说明"在 R101A 基础上再加一个受控小侧链替换"能保住界面对接与疏水比例，是目前最接近满门的组合。
- 反例（task-03 主会话 probe + 本臂实测一致）：在 26/27/29/30/52/100/112 等极性界面位置做**大侧链疏水替换**保不住 AF3 界面置信度（ipTM 崩到 0.1–0.5、sc_rmsd 40+ Å）；只有少数**小侧链替换**（R101A、S29A、D98A）能保住姿态。
- **`p4-R101A` 是非生成式产物**：来自"实验姿态（repaired 6H1F）上的 PyRosetta 小侧链替换 + repack"，**不是 IgGM / RFantibody 等生成式工具生成**（见 §4 数据来源链）。两条生成式线本批各送评 1 条已出分，均低分（IgGM 5/15、RFantibody 3/15）。

## 1. 环境：IgGM 入口在本容器不可用（已诊断 + 绕过）
- `assets/envs/iggm/bin/python` 是悬空软链 → `/home/fenyi/.local/share/uv/python/cpython-3.10-.../python3.10`（本容器无此路径，`/` 只读），`python3 src/generate.py --tool iggm` 直接报 No such file。
- 绕过：`workers/gen-iggm-rfab/run_iggm.py`——用 rfantibody env 自带的同版本 cpython-3.10（`assets/envs/rfantibody/_python310/bin/python3.10`）+ `PYTHONPATH=assets/envs/iggm/lib/python3.10/site-packages`，经 `runtime.gpu_lease` 租卡、`cwd=$WS`（使 IgGM 命中 `os.getcwd()/checkpoints` 软链），再执行 `assets/sources/iggm/design.py`。等价于入口约定，仅替换解释器。
- 注意：torch 读到空 `CUDA_VISIBLE_DEVICES` 会 device_count=0；launcher 里显式设为租到卡的 UUID。

## 2. 各条线的实际命令 / 配置 / 产出

### 2.1 IgGM（生成式；只在序列层锚定，姿态由 repack 给出）
- 冒烟：`python3 workers/gen-iggm-rfab/run_iggm.py 2,3,4,5 1500 --fasta inputs/ab_cdr12.fasta --antigen workers/main-prep/seed-complex-repaired.pdb --output workers/gen-iggm-rfab/iggm-smoke/out --epitope 74 83 85 --num_samples 2 --run_task design`（~20 s/样本）。
- 生产（`gen_lanes.sh` / `gen_cdrall.sh`）：cdr12（`ab_cdr12.fasta`，X 掩码 CDR1 25–32 / CDR2 50–57）与 cdrall（`ab_cdrall.fasta`，再加 CDR3 96–115），各请求 96 样本，`--epitope 74 83 85 --run_task design`。
  - cdr12：中途停止（已采 32 样本）以让出 GPU 给 reward；cdrall：96 样本跑完。
  - 合计去重 **160 条唯一 B 序列**（`iggm-unique.json`），其中 cdr12 子集 64 条（`iggm-cdr12-unique.json`，CDR3 保持天然）。
- 姿态锚定：IgGM 自身姿态在本靶点不可复现（历史 sc_rmsd 24–45 Å），因此**只取 IgGM 的序列**，用 PyRosetta repack 到 repaired seed 骨架上（`repack_panel.py`，`mutate_residue` pack_radius=6.0、seed 20260929，与 `src/biology/repack.py` 一致）。
- 产出/送评：160 唯一序列 → cdr12 子集选 **18 条** repack（`repack-iggm/`，manifest `validated-iggm.json`）→ **送评 3 条**（`iggm12-77`[reward-02，已出分 5/15]、`iggm12-71`、`iggm12-6`[reward-03，未启动]）。

### 2.2 RFantibody（生成式，de novo 姿态）
- 标准四段链（`rfab_driver.sh` / `rfab_driver2.sh`，`generate.py --tool rfantibody --stage ...`，`RFANTIBODY_ROOT=$WS/workers/gen-iggm-rfab/rfroot`）：
  1. rfdiffusion `-t rfabin/gsn-target-A.pdb -f h-NbBCII10.pdb -q .../rf_bb.qv -n 12 -l "H1:7,H2:6,H3:5-13" -h "A74,A83,A85"`（12 骨架，~1 min）
  2. proteinmpnn `-q rf_bb.qv --output-quiver rf_mpnn.qv -n 2 -t 0.2 -l "H1,H2,H3"`
  3. rf2 `-q rf_mpnn.qv --output-quiver rf_rf2.qv -r 10 --hotspot-show-prop 0.0`（~3.5 min）
  4. qvextract → 24 个 PDB（12 骨架 × 2 序列，`rfab/step4b_extract/pdb/`）
- **坑（已修复）**：`proteinmpnn` CLI 以 `cwd=PathConfig.PROJECT_ROOT` 起子进程，默认 PROJECT_ROOT=只读源码树 → `dump_pdb('temp.pdb')` OSError、全部 pose 失败（step2 0 成功）。设 `RFANTIBODY_ROOT`（可写）+ `RFANTIBODY_SCRIPTS=源码 scripts` 后 step2 成功。
- **框架偏差（如实记录）**：本项目规定用 seed 的 Nb11 chain B 当框架，但该 PDB 无 rfdiffusion 需要的 HLT/CDR 标注，本臂实际用官方 `h-NbBCII10.pdb` 当 framework（含 PDBinfo-LABEL 标注）。因此 **RFantibody binder 长 113 aa（≠Nb11 的 126 aa）**，主会话的 Nb11 界面残基编号（26/29/30/52/98/101/112…）**不直接对应** RFantibody 输出的残基号，H1 启发式只对 126 aa 候选计算。
- 产出/送评：24 PDB（`validated-rfab.json`）→ **送评 3 条**（`rfab-samples_design_0_dldesign_0`[reward-02，已出分 3/15]、`rfab-samples_design_0_dldesign_1`、`rfab-samples_design_10_dldesign_0`[reward-03，未启动]）。历史同类（cd47 run）de novo 0/16，预期低。

### 2.3 姿态锚定定点/组合（**非生成式**，H1 检验与 KPI 主要来源）
- 用 `repack_panel.py` 把序列 repack 到 repaired seed 骨架（与 p4 同机制，不生成新姿态）。
- panel1（138 条，`panel.py`/`panel.json`）：p4/pc1/p4t 三个历史可保姿态母本 × 极性界面位置的疏水/小侧链替换（26/27/29/30/52/98/100/101/112）。
- panel2（100 条，`panel2.py`）：界面**相邻**位置（25/32/50/51/54/55/57/96/97/104/106/107/108/110/115）换大侧链疏水。
- panel3（29 条，`panel3.py`）：围绕 15/15 的 `p4-R101A` 做组合（R101A+D98A/S29A/T27I/H100A/…，pc1+R101A 等）。
- panel4（21 条，`panel4.py`）：更多 R101A 单/双位点组合。
- panel5（6 条，`panel5.py`，收尾补做）：R101 的小侧链单替换 `p4-R101{G,S,T,V,C,N}`（试探"R101 位容忍哪种小侧链"）。
- 合并 manifest `validated-all.json` = **315 条**可用设计（repack 305 + IgGM 18 + RFantibody 24 + 3 对照）。
- H1 启发式（仅用于排序，不改坐标）：统计界面极性位 [26,27,29,30,52,98,100,101,112,114] 中被疏水残基（A/V/I/L/M/F/W/Y）占据的个数（nhyd）。

## 3. reward 送评与规模统计
输入均为 `{id,sequence,structure_file}` JSON 数组，`structure_file` 相对 `$WS`；每批 ≤16；同一文件同一 `--output` 续跑到 `pending_candidates` 空。
- `reward-01` = `candidates-01.json`（16，panel1 丙氨酸/小侧链扫描）→ **16/16 完成**
- `reward-02` = `candidates-02.json`（11 = 9 repack + 1 IgGM + 1 RFantibody）→ **11/11 完成**
- `reward-03` = `candidates-03.json`（22 = 18 repack + 2 IgGM + 2 RFantibody，含 panel5 的 6 条 R101 变体置于队首）→ **0/22 完成：卡在 `waiting_gpu`**
- 驱动：`reward_driver.sh`（01→02）、`reward_driver3.sh`（02 完再 03），STOP=17:40 UTC；**串行**，不与其它 worker 并行多路（容器 32 GiB / 4 CPU）。

| 线 | 生成/设计产出 | 进入可用 manifest | 送评 | 已完成评分 | 15/15 | ≥13/15 |
|---|---|---|---|---|---|---|
| IgGM（生成式，序列） | 160 唯一序列 | 18 repack | 3 | 1（`iggm12-77`=5/15） | 0 | 0 |
| RFantibody（生成式，de novo） | 24 PDB | 24 | 3 | 1（`rfab-...0_dldesign_0`=3/15） | 0 | 0 |
| 锚定 repack（**非生成式**，含 p4-R101A） | panel1–5 | 305 | 43 | 25 | **1** | **3** |

（送评/完成口径：IgGM 3 送评=1 出分+2 未启动；RFantibody 同；repack 43 送评=16(reward-01)+9(reward-02)+18(reward-03 未启动)。）

## 4. p4-R101A 数据来源链（明确：非生成式，锚定姿态上小侧链替换）
1. **姿态来源（实验姿态修复，只读改造另存）**：`workers/main-prep/seed-complex-repaired.pdb`
   - 由 `workers/main-prep/repair_seed.py` 从 `/data/fenyiliu/kangti/targets/gsn/seed-complex.pdb`（6H1F 实验姿态）重建 B1 VAL、B64 LYS 完整侧链；`check_completeness.py` 校验 0 缺重原子。chain A = 目标抗原 102 aa（在前），chain B = Nb11 126 aa（在后），**未改动其它坐标**。
2. **序列设计（先设计）**：`workers/gen-iggm-rfab/panel.py` → `panel.json`
   - p4 母本序列（= 历史 14/15 的 `mpnn_p4`：`S53D/V56Q`）叠加 H1 单点 `R101A`，得 id `p4-R101A`，记录 `mutations=["S53D","V56Q","R101A"]`，设计侧预测 `predicted_ih=46.67`。**此步只出序列，不看任何 AF3 结果**。
3. **姿态锚定 repack（生成结构坐标）**：`workers/gen-iggm-rfab/repack_panel.py panel.json repack-panel`
   - PyRosetta `mutate_residue(..., pack_radius=6.0)`、`-constant_seed -jran 20260929`，**只重建 B 链侧链，backbone/实验姿态不动** → `workers/gen-iggm-rfab/repack-panel/p4-R101A/design.pdb`。
4. **候选校验/打包**：`mk_candidates.py`（单 model、无 0,0,0、chain 顺序 A→B、A==抗原、B==候选）→ `workers/gen-iggm-rfab/candidates-01.json`。
5. **打分（后评分，fresh AF3）**：`python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/gen-iggm-rfab/reward-01 --candidates workers/gen-iggm-rfab/candidates-01.json`
   - 结果目录 `workers/gen-iggm-rfab/reward-01/`（`metrics.json`、`reward-report.json`、`candidates/p4-R101A/{design.pdb,af3/,ipsae/,geometry/,prediction.pdb}`）。
   - 判定 **15/15**；design sha256 = `7d1d0aba0a48e457874143b90abc8339110f00cfaca0089385188924fd9df3a0`；AF3 结构 sha256 = `7c5538997d8218369acdf6147b02473d93d87233cda602ed1d758655e2e53cb7`。
- **一句话**：R101A 是在**修复后的 6H1F 实验姿态**上做的跨链小侧链替换；序列先由 `panel.py` 设计、坐标由 PyRosetta repack 贴着实验姿态生成，随后才送 fresh AF3 reward。**不涉及 IgGM/RFantibody 等生成模型，也不是由 AF3 预测坐标回填。**

## 5. 通过分布与 top 候选逐项指标
**合并口径（reward-01+02，共 27 条已评分）通过分布**：15/15 ×1、14/15 ×1、13/15 ×1、12/15 ×1、10/15 ×3、9/15 ×5、8/15 ×1、7/15 ×3、6/15 ×3、5/15 ×6、4/15 ×1、3/15 ×1。
（reward-03 的 22 条**全部未启动**，不计入通过/失败。）

### 5.1 reward-01（16/16 完成）
分布：**15/15 ×1、13/15 ×1、10/15 ×1、9/15 ×2、8/15 ×1、7/15 ×3、6/15 ×2、5/15 ×5**。

| id | n/15 | sc_rmsd | iphob | ipTM | ipSAE | pDockQ2 | pLDDT | pTM | PAE | hb | %CDR | shape | surf | 失败项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p4-R101A | **15** | 2.00 | 46.67 | 0.88 | 0.7213 | 0.8473 | 0.937 | 0.90 | 3.73 | 12 | 0.93 | 0.79 | 0.29 | — |
| p4-D98A | 13 | 3.47 | 37.50 | 0.83 | 0.5348 | 0.7215 | 0.924 | 0.86 | 4.66 | 12 | 0.94 | 0.78 | 0.33 | ipsae, iphob |
| p4-R26A | 10 | 4.31 | 46.67 | 0.16 | 0.0000 | 0.0117 | 0.848 | 0.57 | 13.84 | 7 | 0.93 | 0.66 | 0.34 | pdockq2,ipTM,pTM,PAE,ipsae |
| p4t-D112A | 9 | 9.45 | 46.15 | 0.21 | 0.0000 | 0.0126 | 0.808 | 0.54 | 14.13 | 4 | 0.92 | 0.75 | 0.36 | sc_rmsd + 5 |
| pc1-D98A | 9 | 4.96 | 41.67 | 0.45 | 0.0118 | 0.0333 | 0.871 | 0.67 | 10.26 | 6 | 0.92 | 0.67 | 0.31 | ipTM,pTM,PAE,ipsae,iphob |
| p4-D112A | 8 | 39.24 | 35.29 | 0.48 | 0.0147 | 0.0383 | 0.841 | 0.67 | 10.25 | 13 | 0.59 | 0.64 | 0.32 | sc_rmsd + 6 |
| p4-H100A | 7 | 47.17 | 46.15 | 0.24 | 0.0000 | 0.0112 | 0.622 | 0.50 | 16.46 | 19 | 0.59 | 0.53 | 0.36 | sc_rmsd + 7 |
| p4t-R52A | 7 | 29.07 | 33.33 | 0.25 | 0.0000 | 0.0171 | 0.848 | 0.61 | 11.59 | 9 | 0.87 | 0.58 | 0.32 | … |
| pc1-H100A | 7 | 54.13 | 46.67 | 0.13 | 0.0000 | 0.0124 | 0.837 | 0.56 | 13.70 | 7 | 0.87 | 0.63 | 0.31 | …含 hotspot,cdr3 |
| p4-T27A | 6 | 30.84 | 41.67 | 0.18 | 0.0000 | 0.0123 | 0.620 | 0.50 | 16.28 | 9 | 0.58 | 0.63 | 0.35 | … |
| pc1-R26A | 6 | 39.66 | 25.00 | 0.13 | 0.0000 | 0.0112 | 0.837 | 0.56 | 14.18 | 4 | 0.92 | 0.59 | 0.32 | … |
| p4-R52A | 5 | 56.14 | 33.33 | 0.14 | 0.0000 | 0.0130 | 0.848 | 0.57 | 13.31 | 4 | 1.00 | 0.57 | 0.29 | … |
| p4t-D98A | 5 | 46.55 | 30.00 | 0.13 | 0.0000 | 0.0125 | 0.832 | 0.55 | 13.45 | 3 | 1.00 | 0.51 | 0.33 | … |
| p4t-R26A | 5 | 56.82 | 43.75 | 0.14 | 0.0000 | 0.0121 | 0.831 | 0.55 | 13.58 | 7 | 0.81 | 0.54 | 0.34 | … |
| pc1-D112A | 5 | 25.04 | 41.67 | 0.11 | 0.0000 | 0.0118 | 0.787 | 0.52 | 14.81 | 3 | 0.75 | 0.50 | 0.31 | … |
| pc1-R52A | 5 | 39.20 | 21.43 | 0.15 | 0.0000 | 0.0142 | 0.830 | 0.56 | 13.46 | 3 | 0.93 | 0.52 | 0.33 | … |

### 5.2 reward-02（11/11 完成）
分布：**14/15 ×1、12/15 ×1、10/15 ×2、9/15 ×3、6/15 ×1、5/15 ×1、4/15 ×1、3/15 ×1**。

| id | n/15 | sc_rmsd | iphob | ipTM | pTM | ipSAE | PDockQ2 | hb | 失败项 |
|---|---|---|---|---|---|---|---|---|---|
| p4R101A-S29A | **14** | 3.91 | 50.00 | 0.78 | 0.81 | 0.420 | 0.411 | 7 | ipsae 0.420 |
| p4R101A-T27A | 12 | 4.70 | 46.15 | 0.74 | 0.79 | 0.369 | 0.470 | 6 | ipTM,pTM,ipsae |
| p4t-R101A | 10 | 5.03 | 47.06 | 0.18 | 0.53 | 0.000 | 0.011 | 10 | pdockq2,ipTM,pTM,PAE,ipsae |
| pc1R101A-D98A | 10 | 5.52 | 46.15 | 0.46 | 0.67 | 0.012 | 0.034 | 6 | pdockq2,ipTM,pTM,PAE,ipsae |
| p4R101A-D112A | 9 | 6.45 | 50.00 | 0.22 | 0.55 | 0.000 | 0.013 | 8 | sc_rmsd + 5 |
| p4R101A-D98A | 9 | 6.09 | 50.00 | 0.38 | 0.62 | 0.000 | 0.021 | 5 | sc_rmsd + 5 |
| p4R101A-D98A-S29A | 9 | 34.69 | 66.67 | 0.11 | 0.53 | 0.000 | 0.011 | 8 | sc_rmsd + 5 |
| p4-R101L | 6 | 52.92 | 36.84 | 0.21 | 0.57 | 0.010 | 0.018 | 9 | sc_rmsd + 8 |
| **iggm12-77**（IgGM） | 5 | 44.61 | 38.89 | 0.12 | 0.54 | 0.000 | 0.011 | 10 | sc_rmsd + 9 |
| pc1-R101A | 4 | 48.36 | 29.41 | 0.27 | 0.58 | 0.000 | 0.016 | 9 | sc_rmsd + 10 |
| **rfab-samples_design_0_dldesign_0**（RFantibody） | 3 | 18.70 | 46.15 | 0.29 | 0.58 | 0.013 | 0.020 | 10 | sc_rmsd + 11 |

要点：`p4R101A-S29A` = **14/15**（只挂 ipsae）是目前锚定组合最好；IgGM/RFantibody 各 1 条送评均低分（5/15、3/15），与"de novo 姿态过不了 AF3 置信度门"的历史一致。

### 5.3 reward-03（未启动）
`reward-03` 自 16:51 起在 `waiting_gpu` 空等，到 17:18（人工终止前）约 27 分钟仍未拿到租约（本机 `gpu-GPU-node001-*` 8 个 lock 全被同宿主其它并发 run 长任务占用；主会话 16:35 起的同类批次到 17:00 亦未拿到）。收尾时已主动 kill `reward-03`/`reward_driver3.sh`，以确保不残留抢占显卡的进程。**22 条候选全部未启动、未评分**（不是通过也不是失败），清单见 `candidates-03.json`：
- repack 18：`p4-R101G/S/T/V/C/N`（panel5）、`p4R101A-D98A-S29A-T27I`、`p4R101A-D98A-S29A`、`p4R101A-D98A-T27I`、`p4R101A-S29A-T27I`、`p4R101A-S107A`、`p4R101A-T110A`、`p4R101A-G104A`、`p4R101A-D98A-S107A`、`p4R101A-S55A`、`p4R101A-T57A`、`p4-R101F`、`p4-R101I`
- IgGM 2：`iggm12-71`、`iggm12-6`
- RFantibody 2：`rfab-samples_design_0_dldesign_1`、`rfab-samples_design_10_dldesign_0`

## 6. H1 检验（nhyd 分组的 `interface_hydrophobicity` / ipTM）
按界面极性位 [26,27,29,30,52,98,100,101,112,114] 的疏水占据数（nhyd）分组（27 条已评分；RFantibody 113 aa 不适用，记 n/a）：

| nhyd | 候选（iphob / ipTM） |
|---|---|
| 3 | p4R101A-D98A-S29A (66.67/**0.11**) |
| 2 | p4R101A-S29A (50.0/**0.78**)、p4R101A-D98A (50.0/0.38)、p4R101A-D112A (50.0/0.22)、p4t-R101A (47.06/0.18)、p4t-D112A (46.15/0.21)、pc1R101A-D98A (46.15/0.46)、p4R101A-T27A (46.15/**0.74**)、p4t-R26A (43.75/0.14)、p4t-R52A (33.33/0.25)、p4t-D98A (30.0/0.13) |
| 1 | p4-R101A (**46.67/0.88**)、p4-R26A (46.67/0.16)、pc1-H100A (46.67/0.13)、p4-H100A (46.15/0.24)、iggm12-77 (38.89/0.12)、p4-T27A (41.67/0.18)、pc1-D98A (41.67/0.45)、pc1-D112A (41.67/0.11)、p4-D98A (37.50/**0.83**)、p4-R101L (36.84/0.21)、p4-D112A (35.29/0.48)、p4-R52A (33.33/0.14)、pc1-R101A (29.41/0.27)、pc1-R26A (25.0/0.13)、pc1-R52A (21.43/0.15) |
| 0 | rfab-samples_design_0_dldesign_0 (46.15/0.29) |

结论：
- **疏水替换确实能抬高 `interface_hydrophobicity`**（R101A/R26A/H100A 都到 46+），但**大多数同时把 ipTM/ipSAE 打崩**（0.11–0.24）；即 H1 的"提高界面疏水"与"保持界面置信度"存在张力，**nhyd 越高并不保证 iphob 越高、且越容易崩界面**——该启发式不能单独用来挑过门候选，只能当次要排序。
- 唯一同时满足的是 **`p4-R101A`**（nhyd=1、iphob 46.67、ipTM 0.88）；`p4R101A-S29A`（nhyd=2、iphob 50.0、ipTM 0.78）与 `p4R101A-T27A`（nhyd=2、iphob 46.15、ipTM 0.74）也保住了 ipTM，说明"**R101A + 一个受控小侧链替换**"比单纯的疏水回插稳健。
- 生成式线（IgGM/RFantibody）本批 2 条出分均低（5/15、3/15），且未在界面位形成有效疏水增益，与 task-03 的警告一致。

## 7. 未评分 / 失败 / 未启动 / 环境问题
- **未启动（非通过非失败）**：`reward-03` 的 22 条（见 §5.3），根因 `waiting_gpu`（同宿主其它 run 占满 `gpu-GPU-node001-*`）。
- **未评分（从未送评）**：`validated-all.json` 共 315 条设计，本臂累计送评 49 条、已完成评分 27 条；余下 ~266 条从未送评。生成式未评分全集：`iggm-unique.json`（160 唯一序列，仅 18 repack）、`validated-rfab.json`（24，仅 3 送评）。
- IgGM 入口（`generate.py --tool iggm`）在本容器不可用（悬空 venv 软链），已用等价 launcher `run_iggm.py` 绕过。
- RFantibody proteinmpnn 首跑全败（子进程 cwd=只读源码树 OSError），已用 `RFANTIBODY_ROOT` 修复；batch1 的 0 成功记录保留在 `logs/rfab*.log`。
- **RFantibody 转换 bug（已修复）**：初版 `mk_rfab_cand.py` 逐 **atom** 递增残基号（A 链 1–1594、B 链 1–1634）且 B 链在前，被 reward 校验 `biology.structures.pdb_sequences` 拒绝（"consecutive local numbering / target A followed by binder B"）；导致 `reward-02` 前 97 次调用全部秒败（`reward-02.call.log`）。现按**残基**逐链重编号、A 置前，24/24 复验通过后再送评（首个 invoke 起于修复后）。
- 未试 Germinal（时间不足，如实记录）。
- `nb11-crystal-reference`（实验姿态对照）本 run 只有 5/15（主会话 findings-anchor），再次印证"必须设计姿态≈实验姿态"。

## 8. 下一步建议
1. **围绕 `p4-R101A` 与近 seed 序列做组合**（下一批主攻）：`p4-R101A`（本批唯一 15/15）证明"**在锚定实验姿态上、把小侧链替换与保姿序列结合**"有效；应把 R101A 作为固定锚点，只叠**体积小/极性**的替换（S29A✅、T27A✅；避免 D98A/D112A 这类会连带崩界面的组合），并把 `p4R101A-S29A` 的短板 **ipSAE（0.42<0.6）** 作为下一个要补的门去挑/微调。
2. **生成式线只做姿态锚定**：IgGM 只取序列 + repack 到实验姿态；RFantibody 的 de novo 骨架在本靶点预期继续 0 命中。优先筛选与 seed 差异小、且 AF3 置信组可复现的设计（避免 CDR1 26/29/30、CDR2 52、CDR3 100/101 上的大侧链疏水）。
3. **排序启发式**：H1（nhyd）只能当次要排序，不能单独用；应结合"与 p4-R101A 的相似度 + 界面极性位小侧链化 + 少突变数"。
4. **放量与排程**：先把 `validated-all.json` 里 300+ 未评分候选按上述启发式排序、分小批串行送评（每批保留对照）；`reward-03` 的 22 条应在其获得租约后优先续跑。注意容器显存/GPU lock 竞争（本批 reward-03 即因 `waiting_gpu` 未跑）。
5. **接口疏水 vs 置信度张力**需靠"整体协同采样 + 挑选"解决，纯点突变路线收益有限（本臂实测 + 主会话 probe 一致）。
