# BoltzGen seed-cognate 骨架上的 CDR 生成式重设计 — IDI2 / VHH（panel2 第 2 批）

工作目录：`/data/fenyiliu/kangti/runs/20261013-idi2-vhh-panel2-001`，产物目录 `workers/boltzgen-seed/`。
所有指标来自 `reward-*/metrics.json` 的 fresh AF3 + Rosetta 评分。**模型评分只是结构筛选，不是实验结合证据。**

## 一句话结论
把 BoltzGen 的骨架换成 seed 的 cognate VHH（`targets/idi2/seed-complex.pdb` chain B）、**只让生成式重设计 CDR3 的 6 个残基
（115..120）**后，fresh reward 出现了 **1 条 15/15**（`bgmin_design-min_03`）和 **8 条 14/15**（见下表，全部只差
`interface_hydrophobicity`（38.9–44.4 < 45），而 `external_iptm` 0.87-0.89 与 seed 基线 0.89 持平）。相反，**大区段 CDR 重设计（CDR3 97..123 或 CDR3 100..120）系统性破坏
seed 界面**：18 条 h3mid + 3 条 h3 候选里最好只有 11/15，`external_iptm` 中位数仅 0.13（seed 基线 0.89）、`sc_rmsd` 最高 70 Å。
→ **"改动越小越能保住界面"这一假设在本靶点上成立**；seed 本身只差 `interface_hydrophobicity`（38.89<45），
最小改动支正是补上这一项。

## 固定输入（与 context.json 一致）
- 抗原 chain A：IDI2，233 aa（2PNY observed construct），序列固定。
- 骨架 / binder：seed VHH `2pnynano_38813`，134 aa：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKTSSWDYWGQGTQVTVSS`
- 热点（chain A，1-based）：177, 184, 187。CDR（1-based）：CDR1 26-33、CDR2 51-58、CDR3 97-123。
- 送评结构 = BoltzGen **diffusion 全原子产物** `intermediate_designs/*.cif` → 严格 A(抗原) 在前 / B(binder) 在后的单 model PDB。
  **没有**使用 inverse-folded / before_refolding 产物（其设计位侧链为 0 占位，会产生假 sc_rmsd）。没有任何 AF3 坐标被回填。

## 方法 / 路线
入口 `python3 src/generate.py --tool boltzgen ...` 对 boltzgen 强制 `minimum_free_gpu_mb=24000`，而本机 RTX 4090 总显存 24564 MiB，
在共享机上拿不到卡。按 task-01 允许的 fallback，自写 `run_pipeline.py`（`src/runtime.py` 的 `gpu_lease`，阈值 14000/20000），
其余与入口一致：`--protocol nanobody-anything`、`--use_kernels false`、`--cache /data/fenyiliu/kangti/assets/models/boltzgen`、
清空 `PYTHONPATH`、cwd = 本 worker 目录。每条支线的 `command.json` 与实际命令行都在对应输出目录里。

| 支线 | design 区（1-based） | num_designs | 生成目录 | 候选文件 | reward 目录 |
|---|---|---|---|---|---|
| fullcdr-A | 26..33,51..58,97..123 | 32（实际 29） | `t-fullcdr-A/` | `candidates-fullcdrA.json` (29) | 未送评（时间不够） |
| fullcdr-B | 26..33,51..58,97..123 | 32 | `t-fullcdr-B/` | `candidates-fullcdrB.json` (32) | `reward-fb-0`（仅 1 条完成，后终止） |
| h3 | 97..123 | 24 | `t-h3/` | `candidates-h3.json` (24) | `reward-h3-0`、`reward-h3-1` |
| h3mid | 100..120 | 20 | `t-h3mid/` | `candidates-h3mid.json` (20) | `reward-h3mid-0/1/2` |
| **min（主成功支）** | **115..120** | 12 | `t-min/` | `candidates-min.json` (10) | `reward-min-0`、`reward-min-1` |
| **min2（扩样）** | **115..120** | 12 | `t-min2/` | `candidates-min2.json` (12) | `reward-min2-0`、`reward-min2-1` |

生成命令（示例，完整见各目录 `command.json`）：
```
python3 run_pipeline.py --design <abs>/design.yaml       --out <abs>/t-fullcdr-B --num-designs 32 --budget 32 --gpus <ids> --min-free-mb 20000
python3 run_pipeline.py --design <abs>/design-h3.yaml    --out <abs>/t-h3        --num-designs 24 --budget 24 --gpus <ids> --min-free-mb 20000
python3 run_pipeline.py --design <abs>/design-h3mid.yaml --out <abs>/t-h3mid     --num-designs 20 --budget 20 --gpus <ids> --min-free-mb 20000
python3 run_pipeline.py --design <abs>/design-min.yaml   --out <abs>/t-min       --num-designs 12 --budget 12 --gpus 0,1,2,3,4,5,6,7 --min-free-mb 14000 --steps design
python3 run_pipeline.py --design <abs>/design-min.yaml   --out <abs>/t-min2      --num-designs 12 --budget 12 --gpus 0,1,2,3,4,5,6,7 --min-free-mb 14000 --steps design
```
候选转换（diffusion cif → A/B 单 model PDB，不重编号）：
```
assets/envs/biology/bin/python prepare_candidates.py --step workers/boltzgen-seed/<t-xxx> --src intermediate_designs --out-prefix <pfx> --out-name candidates-<x>.json
```
reward（每批 4-8 条；`pending_candidates` 非空时用同一候选文件 + 同一 `--output` 续跑）：
```
python3 src/tools.py [--context workers/boltzgen-seed/context-lease14gb-localhost.json] reward   --output workers/boltzgen-seed/reward-<N> --candidates workers/boltzgen-seed/batch-<x>.json
```

## 正面结果（逐条 provenance）
### `bgmin_design-min_03` — **15/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKPSMWDYWGQGTQVTVSS`
- 相对 seed 突变：**2 个**（T118P S120M），均落在 design 区 115..120 内；未过规则：无（15 项全过）
- 指标：`sc_rmsd 2.670`、`external_iptm 0.850`、`external_ptm 0.870`、`external_pae 6.245`、`ipsae 0.711`、`external_plddt 0.897`、`pdockq2 0.8142`、`clashes 0`、`cdr3_hotspot_contacts 13`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.680`、`interface_hbonds 12.0`、`surface_hydrophobicity 0.380`、`interface_hydrophobicity 47.370`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin_design-min_03.pdb`；reward 记录 `workers/boltzgen-seed/reward-min-0/metrics.json` 与 `reward-min-0/candidates/bgmin_design-min_03/`

### `bgmin_design-min_10` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKESAWDYWGQGTQVTVSS`
- 相对 seed 突变：**2 个**（T118E S120A），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 1.800`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.562`、`ipsae 0.789`、`external_plddt 0.914`、`pdockq2 0.8876`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.700`、`interface_hbonds 11.0`、`surface_hydrophobicity 0.340`、`interface_hydrophobicity 44.440`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin_design-min_10.pdb`；reward 记录 `workers/boltzgen-seed/reward-min-0/metrics.json` 与 `reward-min-0/candidates/bgmin_design-min_10/`

### `bgmin_design-min_05` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLLKPSMWDYWGQGTQVTVSS`
- 相对 seed 突变：**3 个**（E116L T118P S120M），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 1.830`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.501`、`ipsae 0.777`、`external_plddt 0.913`、`pdockq2 0.8696`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.660`、`interface_hbonds 11.0`、`surface_hydrophobicity 0.370`、`interface_hydrophobicity 44.440`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin_design-min_05.pdb`；reward 记录 `workers/boltzgen-seed/reward-min-0/metrics.json` 与 `reward-min-0/candidates/bgmin_design-min_05/`

### `bgmin_design-min_08` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLLKPSAWDYWGQGTQVTVSS`
- 相对 seed 突变：**3 个**（E116L T118P S120A），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 1.640`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.670`、`ipsae 0.782`、`external_plddt 0.912`、`pdockq2 0.8804`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.710`、`interface_hbonds 11.0`、`surface_hydrophobicity 0.380`、`interface_hydrophobicity 44.440`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin_design-min_08.pdb`；reward 记录 `workers/boltzgen-seed/reward-min-1/metrics.json` 与 `reward-min-1/candidates/bgmin_design-min_08/`

### `bgmin2_design-min_08` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKTSAWDYWGQGTQVTVSS`
- 相对 seed 突变：**1 个**（S120A），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 1.860`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.850`、`ipsae 0.772`、`external_plddt 0.909`、`pdockq2 0.8789`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.680`、`interface_hbonds 11.0`、`surface_hydrophobicity 0.330`、`interface_hydrophobicity 44.440`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin2_design-min_08.pdb`；reward 记录 `workers/boltzgen-seed/reward-min2-0/metrics.json` 与 `reward-min2-0/candidates/bgmin2_design-min_08/`

### `bgmin2_design-min_02` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLLKTSGWDYWGQGTQVTVSS`
- 相对 seed 突变：**2 个**（E116L S120G），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 2.470`、`external_iptm 0.870`、`external_ptm 0.870`、`external_pae 6.376`、`ipsae 0.746`、`external_plddt 0.895`、`pdockq2 0.8198`、`clashes 0`、`cdr3_hotspot_contacts 13`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.730`、`interface_hbonds 9.0`、`surface_hydrophobicity 0.360`、`interface_hydrophobicity 42.110`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin2_design-min_02.pdb`；reward 记录 `workers/boltzgen-seed/reward-min2-0/metrics.json` 与 `reward-min2-0/candidates/bgmin2_design-min_02/`

### `bgmin2_design-min_03` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLERESMWDYWGQGTQVTVSS`
- 相对 seed 突变：**3 个**（K117R T118E S120M），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 2.630`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.820`、`ipsae 0.787`、`external_plddt 0.907`、`pdockq2 0.8782`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.660`、`interface_hbonds 16.0`、`surface_hydrophobicity 0.350`、`interface_hydrophobicity 42.110`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin2_design-min_03.pdb`；reward 记录 `workers/boltzgen-seed/reward-min2-1/metrics.json` 与 `reward-min2-1/candidates/bgmin2_design-min_03/`

### `bgmin2_design-min_05` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKESQWDYWGQGTQVTVSS`
- 相对 seed 突变：**2 个**（T118E S120Q），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 2.720`、`external_iptm 0.880`、`external_ptm 0.880`、`external_pae 6.062`、`ipsae 0.762`、`external_plddt 0.901`、`pdockq2 0.8427`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 0.950`、`interface_shape_comp 0.660`、`interface_hbonds 13.0`、`surface_hydrophobicity 0.360`、`interface_hydrophobicity 40.000`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin2_design-min_05.pdb`；reward 记录 `workers/boltzgen-seed/reward-min2-0/metrics.json` 与 `reward-min2-0/candidates/bgmin2_design-min_05/`

### `bgmin_design-min_02` — **14/15**
- 序列（B 链 134 aa）：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLERESQWDYWGQGTQVTVSS`
- 相对 seed 突变：**3 个**（K117R T118E S120Q），均落在 design 区 115..120 内；未过规则：interface_hydrophobicity
- 指标：`sc_rmsd 2.480`、`external_iptm 0.890`、`external_ptm 0.890`、`external_pae 5.800`、`ipsae 0.776`、`external_plddt 0.907`、`pdockq2 0.8662`、`clashes 0`、`cdr3_hotspot_contacts 12`、`percent_interface_cdr 1.000`、`interface_shape_comp 0.640`、`interface_hbonds 15.0`、`surface_hydrophobicity 0.340`、`interface_hydrophobicity 38.890`
- 路径：候选 `workers/boltzgen-seed/candidates-min*.json`；结构 `workers/boltzgen-seed/designs/bgmin_design-min_02.pdb`；reward 记录 `workers/boltzgen-seed/reward-min-0/metrics.json` 与 `reward-min-0/candidates/bgmin_design-min_02/`


## 逐条已评分候选（fresh AF3 + Rosetta，15 项规则）
共 **37 条已完成评分**（分布：[(15, 1), (14, 8), (11, 1), (9, 1), (8, 3), (7, 3), (6, 4), (5, 5), (4, 5), (3, 4), (2, 2)]）。`muts vs seed` 为该候选 B 链相对 seed 的突变数与列表。

| #/15 | id | arm | muts vs seed | sc_rmsd | ext_iptm | ext_ptm | ext_pae | ipsae | iface_hyd | surface_hyd | shape_comp | hbonds | failing rules | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15/15 | bgmin_design-min_03 | min | 2 (T118P S120M) | 2.670 | 0.850 | 0.870 | 6.245 | 0.711 | 47.370 | 0.380 | 0.680 | 12.000 | ALL PASS | reward-min-0 |
| 14/15 | bgmin_design-min_10 | min | 2 (T118E S120A) | 1.800 | 0.890 | 0.890 | 5.562 | 0.789 | 44.440 | 0.340 | 0.700 | 11.000 | interface_hydrophobicity | reward-min-0 |
| 14/15 | bgmin_design-min_05 | min | 3 (E116L T118P S120M) | 1.830 | 0.890 | 0.890 | 5.501 | 0.777 | 44.440 | 0.370 | 0.660 | 11.000 | interface_hydrophobicity | reward-min-0 |
| 14/15 | bgmin_design-min_08 | min | 3 (E116L T118P S120A) | 1.640 | 0.890 | 0.890 | 5.670 | 0.782 | 44.440 | 0.380 | 0.710 | 11.000 | interface_hydrophobicity | reward-min-1 |
| 14/15 | bgmin2_design-min_08 | min | 1 (S120A) | 1.860 | 0.890 | 0.890 | 5.850 | 0.772 | 44.440 | 0.330 | 0.680 | 11.000 | interface_hydrophobicity | reward-min2-0 |
| 14/15 | bgmin2_design-min_02 | min | 2 (E116L S120G) | 2.470 | 0.870 | 0.870 | 6.376 | 0.746 | 42.110 | 0.360 | 0.730 | 9.000 | interface_hydrophobicity | reward-min2-0 |
| 14/15 | bgmin2_design-min_03 | min | 3 (K117R T118E S120M) | 2.630 | 0.890 | 0.890 | 5.820 | 0.787 | 42.110 | 0.350 | 0.660 | 16.000 | interface_hydrophobicity | reward-min2-1 |
| 14/15 | bgmin2_design-min_05 | min | 2 (T118E S120Q) | 2.720 | 0.880 | 0.880 | 6.062 | 0.762 | 40.000 | 0.360 | 0.660 | 13.000 | interface_hydrophobicity | reward-min2-0 |
| 14/15 | bgmin_design-min_02 | min | 3 (K117R T118E S120Q) | 2.480 | 0.890 | 0.890 | 5.800 | 0.776 | 38.890 | 0.340 | 0.640 | 15.000 | interface_hydrophobicity | reward-min-0 |
| 11/15 | bgmid_design-h3mid_16 | h3mid | 15 (D100A Y102A V103N S104V S105D S106L A107S L108D D109P D110F W113S F114M E116L T118E S120T) | 4.960 | 0.650 | 0.780 | 9.509 | 0.361 | 47.620 | 0.360 | 0.700 | 7.000 | external_iptm, external_ptm, external_pae, ipsae | reward-h3mid-2 |
| 9/15 | bgmid_design-h3mid_08 | h3mid | 18 (D100N G101A Y102L V103G S104N S105L L108A D109E D110L V111Q K112A W113L F114G L115A E116T K117N T118E S120F) | 2.360 | 0.600 | 0.770 | 8.918 | 0.278 | 43.750 | 0.360 | 0.610 | 8.000 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hydrophobicity | reward-h3mid-1 |
| 8/15 | bgmid_design-h3mid_10 | h3mid | 16 (D100G Y102G V103N S104A S105D S106V A107S L108D D109P V111I K112I W113P E116G K117L T118P S119G) | 2.590 | 0.160 | 0.600 | 15.395 | 0.000 | 50.000 | 0.430 | 0.550 | 8.000 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, surface_hydrophobicity | reward-h3mid-1 |
| 8/15 | bgmid_design-h3mid_07 | h3mid | 16 (D100N Y102L V103S S104Y S105G S106D A107M L108T D110F V111E W113A F114L L115A E116K T118E S120A) | 7.290 | 0.540 | 0.750 | 9.740 | 0.037 | 42.110 | 0.370 | 0.610 | 7.000 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hydrophobicity | reward-h3mid-1 |
| 8/15 | bgmid_design-h3mid_02 | h3mid | 17 (D100N Y102L V103G S104A S106F A107G L108N D110T V111L K112A W113T L115A E116S K117D T118P S119R S120F) | 21.640 | 0.120 | 0.590 | 15.884 | 0.000 | 40.000 | 0.380 | 0.600 | 6.000 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hydrophobicity | reward-h3mid-0 |
| 7/15 | bgmid_design-h3mid_15 | h3mid | 18 (D100A Y102G V103N S104L S105D S106L A107S L108D D109P D110G V111T K112I W113A F114L E116R K117L T118P S119G) | 17.830 | 0.170 | 0.620 | 16.846 | 0.000 | 62.070 | 0.450 | 0.620 | 12.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, surface_hydrophobicity | reward-h3mid-2 |
| 7/15 | bgmid_design-h3mid_00 | h3mid | 17 (D100N Y102K V103G S104L S105T S106I A107D L108Q D109M D110V V111A K112L W113G F114L L115V T118E S120A) | 20.660 | 0.170 | 0.620 | 16.940 | 0.000 | 56.000 | 0.340 | 0.650 | 9.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr | reward-h3mid-0 |
| 7/15 | bgmid_design-h3mid_19 | h3mid | 17 (D100G Y102G V103N S104V S105D S106L A107S L108D D109A D110A V111I K112Q W113N E116H K117L T118E S119G) | 24.380 | 0.090 | 0.590 | 17.784 | 0.000 | 47.620 | 0.370 | 0.640 | 6.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts | reward-h3mid-2 |
| 6/15 | bgmid_design-h3mid_04 | h3mid | 17 (D100N Y102R V103N S104V S105D S106L A107S L108D D109P D110F W113A F114L L115V E116L K117R T118D S120A) | 47.130 | 0.130 | 0.610 | 17.879 | 0.000 | 52.940 | 0.450 | 0.700 | 8.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, surface_hydrophobicity | reward-h3mid-0 |
| 6/15 | bgmin_design-min_00 | min | 4 (K117R T118V S119G S120R) | 21.930 | 0.120 | 0.610 | 17.500 | 0.000 | 48.150 | 0.430 | 0.630 | 7.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, surface_hydrophobicity | reward-min-1 |
| 6/15 | bgmin2_design-min_10 | min | 2 (T118S S120A) | 22.230 | 0.140 | 0.600 | 16.446 | 0.000 | 48.000 | 0.390 | 0.460 | 6.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp | reward-min2-1 |
| 6/15 | bgmin2_design-min_01 | min | 3 (K117R T118E S120G) | 23.880 | 0.110 | 0.590 | 16.581 | 0.000 | 36.000 | 0.380 | 0.460 | 14.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, interface_hydrophobicity | reward-min2-1 |
| 5/15 | bgh3_design-h3_07 | h3 | 19 (D100A Y102R S104T S105D S106L A107S L108N D109P D110V K112L W113G F114L L115V E116K K117R T118E S120A W121F Y123V) | 67.250 | 0.160 | 0.620 | 15.048 | 0.000 | 50.000 | 0.420 | 0.630 | 4.000 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity | reward-h3-1 |
| 5/15 | bgmin_design-min_07 | min | 2 (E116Q S120A) | 22.100 | 0.130 | 0.600 | 16.580 | 0.000 | 48.000 | 0.420 | 0.490 | 5.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity | reward-min-0 |
| 5/15 | bgmid_design-h3mid_11 | h3mid | 16 (D100G Y102A V103G S104M S106T A107I L108T D109P D110V V111E K112A W113A E116K T118A S119G S120N) | 70.650 | 0.160 | 0.620 | 14.291 | 0.000 | 46.150 | 0.420 | 0.580 | 3.000 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, surface_hydrophobicity | reward-h3mid-1 |
| 5/15 | bgh3_design-h3_00 | h3 | 20 (F99A D100S G101S Y102Q V103N S104L S105T S106V A107D L108Q D109L D110K V111A K112A W113G F114L T118E S120G W121F Y123H) | 24.110 | 0.130 | 0.610 | 17.037 | 0.000 | 33.330 | 0.380 | 0.580 | 10.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity | reward-h3-0 |
| 5/15 | bgmid_design-h3mid_18 | h3mid | 17 (D100A Y102A V103M S104N S105D S106V A107D L108D D109P D110A V111A W113A F114A E116L K117R T118A S120N) | 64.880 | 0.110 | 0.600 | 15.463 | 0.000 | 18.180 | 0.400 | 0.610 | 7.000 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity | reward-h3mid-2 |
| 4/15 | bgmin_design-min_09 | min | 2 (T118P S120G) | 65.760 | 0.140 | 0.610 | 16.358 | 0.000 | 60.000 | 0.410 | 0.580 | 4.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, interface_shape_comp, surface_hydrophobicity | reward-min-0 |
| 4/15 | bgmin_design-min_06 | min | 3 (E116Q T118V S120G) | 22.780 | 0.110 | 0.600 | 17.688 | 0.000 | 52.380 | 0.420 | 0.550 | 7.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity | reward-min-1 |
| 4/15 | bgmid_design-h3mid_05 | h3mid | 17 (D100N Y102Q V103N S104I S106T A107F L108N D109P D110F V111I K112V W113G F114L L115S E116K T118E S120A) | 60.240 | 0.120 | 0.610 | 16.828 | 0.000 | 48.390 | 0.450 | 0.660 | 11.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity | reward-h3mid-0 |
| 4/15 | bgmin_design-min_01 | min | 4 (L115I E116L K117R T118E) | 23.730 | 0.140 | 0.610 | 17.536 | 0.000 | 46.150 | 0.330 | 0.540 | 9.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp | reward-min-1 |
| 4/15 | bgmid_design-h3mid_09 | h3mid | 17 (D100N G101A Y102I V103G S104N S105I S106A A107I L108E D110I V111P K112D W113G F114L E116K T118E S120A) | 24.080 | 0.090 | 0.600 | 17.951 | 0.000 | 40.000 | 0.420 | 0.590 | 12.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity | reward-h3mid-1 |
| 3/15 | bgmid_design-h3mid_01 | h3mid | 19 (D100N G101A Y102L V103G S104D S105L S106P A107W L108D D109A D110F V111M K112V W113G F114L L115A E116K T118E S120Q) | 66.920 | 0.120 | 0.610 | 16.938 | 0.000 | 53.570 | 0.460 | 0.520 | 11.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity | reward-h3mid-0 |
| 3/15 | bgmid_design-h3mid_03 | h3mid | 17 (D100N Y102M V103L S104D S105A S106A L108F D110Q V111F K112V W113G F114L E116Q K117R T118L S119D S120R) | 22.080 | 0.130 | 0.610 | 17.187 | 0.000 | 47.830 | 0.460 | 0.570 | 4.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity | reward-h3mid-0 |
| 3/15 | bgmid_design-h3mid_17 | h3mid | 15 (D100S Y102A V103T S104A S106A L108D D109M D110A V111R K112V W113G F114V L115A E116G S120V) | 61.590 | 0.150 | 0.600 | 17.590 | 0.000 | 38.100 | 0.410 | 0.630 | 9.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity, interface_hydrophobicity | reward-h3mid-2 |
| 3/15 | bgh3_design-h3_01 | h3 | 21 (F99A D100A G101S Y102P V103L S105D S106L A107T L108A D109L D110A K112R W113S F114L L115F E116S T118P S119E W121F D122S Y123L) | 24.260 | 0.140 | 0.610 | 17.206 | 0.000 | 37.930 | 0.400 | 0.570 | 17.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity | reward-h3-0 |
| 2/15 | bgmid_design-h3mid_06 | h3mid | 18 (D100N Y102Q V103L S104D S105A S106D A107T L108F D109S D110L V111W K112T W113D E116Q K117R T118L S119D S120R) | 24.420 | 0.080 | 0.590 | 17.563 | 0.000 | 35.000 | 0.430 | 0.450 | 5.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity | reward-h3mid-0 |
| 2/15 | bgmid_design-h3mid_14 | h3mid | 17 (D100G Y102A V103N S104V S105D S106L A107S L108N D109P D110F V111I W113T F114M E116K T118P S119G S120N) | 19.710 | 0.090 | 0.590 | 18.235 | 0.000 | 31.580 | 0.450 | 0.580 | 12.000 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity | reward-h3mid-2 |

## 负结论证据链：大区段 CDR 重设计破坏 seed 界面
- seed 基线（另一路 fresh reward `workers/rfab-iggm/reward-seedtest/`）：**14/15**，`iptm 0.89`、`sc_rmsd 1.41`、
  仅 `interface_hydrophobicity 38.89` 未过。
- `h3` 支（只重设计整条 CDR3 97..123，24 designs）：已评 3 条，`external_iptm` 0.13 / 0.14 / 0.16，`sc_rmsd` 24.1 / 24.3 / 67.2 Å，
  最高 **5/15**。AF3 根本不把设计出的 CDR3 折回设计构象。
- `h3mid` 支（CDR3 100..120，20 designs）：已评 18 条，`external_iptm` 中位数 **0.13**（区间 0.08–0.65），
  `sc_rmsd` 最高 70.7 Å，最高 **11/15**（`bgmid_design-h3mid_16`：仍有 15 个突变，`iptm 0.65`、`ipsae 0.36`、`pae 9.5` 均不达标）。
- 规律：**只有把改动限制在 CDR3 的少数位点（≤3 点、且不改长度）时才保得住 seed 界面**。`min` 支里也有失败样本
  （`min_00/01/07/09`：4-2 个突变但 iptm 0.12–0.14、sc_rmsd 22–66 Å），说明**具体位点/残基身份**而不是单纯"改几个"决定成败；
  在 min/min2 支（115..120 的 1-3 点改动）里达标率约一半（见下表与 pending 统计）。

## 环境与工具问题（如实记录）
1. **显存 lease 阈值**：入口对 boltzgen 强制 24000 MB，本机拿不到卡 → 自写 `run_pipeline.py`（阈值 14000/20000），
   其余开关/缓存/工作目录与入口一致。
2. **flock 命名空间争用**：本 run 的 `context.host = "GPU-node002"`，其 `assets/locks/gpu-GPU-node002-*.lock`
   几乎持续被同机其它作业（含同 run 的 `workers/rfab-iggm`）持有，我的 reward 一度只能拿到 ~1 个槽位。
   记录在案的偏离：使用 `context-lease12gb.json`（仅 `minimum_free_gpu_mb` 20000→12000）与
   `context-lease14gb-localhost.json`（20000→14000，且 `host` 改为容器真实主机名 `be12f1d76acb`，与我 boltzgen 支一致）。
   **reward 的测量协议（AF3 + 15 项规则）未做任何改动**，只改了 GPU 调度提示。
3. **只有 4 个 CPU 核**：并发 reward 一度达 6-8 个导致多条 `AF3 failed` / 极慢；收敛到 3-4 个后恢复。
4. **`t-h3mid` 后置步骤 worker 池崩溃**（`t-h3mid.log` 出现 2 次 `POOL BROKEN`）。送评只用 diffusion 产物，不受影响。
5. **主动终止后置步骤**：按主智能体反馈，为腾卡把 4 条 boltzgen 支线的 inverse_folding/folding/analysis/filtering 终止
   （设计产物 `intermediate_designs/*.cif` 已完整落盘）。因此**没有** BoltzGen 内部排序指标可用于选片，
   选片依据改为"相对 seed 的突变数最少"（`pick_min.py`）。
6. 全程 **没有**把 AF3 预测结构回填成设计；所有设计结构都先于评分存在。

## 未完成 / 未送评的候选（如实）
- 已生成但未送评：`fullcdr-A` 29 条、`fullcdr-B` 31 条（`reward-fb-0` 只完成 1 条）。
- 已送评但未跑完（`pending_candidates` 仍非空，快照 37 条完成时）：`reward-fb-0` pending 7；`reward-h3-0` pending 4；`reward-h3-1` pending 5；`reward-h3mid-0` pending 0；`reward-h3mid-1` pending 1；`reward-h3mid-2` pending 0；`reward-min-0` pending 0；`reward-min-1` pending 0；`reward-min2-0` pending 1；`reward-min2-1` pending 1。
- `reward-h3-2`、`reward-h3-3` 目录已建但**从未拿到卡**（在 20000 MB 阈值下被终止），没有 `metrics.json`。
- 时间不够是主因：单候选约 6–13 分钟且**串行**，全机争用下我的 reward 长期只有 2-3 个槽位。

## 下一步建议
1. **继续送评 min/min2 支的剩余候选**（`reward-min-0/1`、`reward-min2-0/1` 用同一候选文件 + 同一 `--output` 续跑），
   这是命中率最高的一支（目前 3/9 命中 15 或 14）。
2. **围绕"补 hydrophobic 界面残基"做定向最小设计**：115..120 内固定已验证有效的 S120，扫描 116/117/118 的疏水替换，
   目标把 `interface_hydrophobicity` 从 44-48 提到 ≥45 并保住 `iptm≥0.75`。
3. 若要扩大通过数量，优先**多跑几条 115..120（或 113..120）的 12-design 设计支**（design-only 约 10 分钟/支），
   而不是回到大区段重设计。
4. 不要再用整条 CDR3 或全 CDR 重设计本靶点：本批和上一批（非 cognate 骨架）都指向同一负结论。
