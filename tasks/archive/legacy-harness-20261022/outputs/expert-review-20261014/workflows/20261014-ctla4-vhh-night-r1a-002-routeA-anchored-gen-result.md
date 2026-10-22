# 路线 A — 姿态锚定的生成式 CDR 重设计（BoltzGen `nanobody-anything`）+ reward — result

Run: `/data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1a-002`
Workdir: `workers/routeA-anchored-gen/`（本文件同目录；所有产物都在这里）
抗原: CTLA4 胞外 Ig-like 域，链 A，118 aa（固定）。热点 A45(T)/A63(D)/A81(G)。Binder: VHH 链 B，125 aa。
CDR（IMGT 1-based）：CDR1 26–33、CDR2 51–58、CDR3 97–115。
所有设计坐标均先于对应评分存在；从未用 AF3 预测结果构造或回填设计结构。

## 0. 口径声明（必须）
`reward` 是**结构筛选计算**（fresh AF3 推理 + 官方 ipSAE + PyRosetta 几何 + germinal 15 条规则），
**不是**实验结合/亲和力/功能证据。未测量、被 kill、未过筛的候选如实记录，**不得称为实验阴性**。
下文所有 "15/15"、"14/15" 都只表示 15 条结构筛选规则中的通过条数，与实验结合能力无关。

## 1. 摘要
1. **标定对照通过**：历史 15/15 序列 + 它自己的历史设计坐标送本 run 的 fresh reward，完全复现
   `sc_rmsd 2.91 / ipSAE 0.608746 / interface_hydrophobicity 50.0 / 15-15`（与 panel2 `gen-rfab/reward-06` 逐项一致）。
   → 本 run 的 AF3/ipSAE/PyRosetta 管线与坐标口径可信，后面的 `sc_rmsd` 才有意义。
2. **坐标流程诊断已有两组独立对照证据（feedback-02 §1 的核心，已修复）**：
   同一序列，若设计坐标不是"该序列自己的设计坐标"，AF3 指标完全一样却卡在 `sc_rmsd`；

   | 序列 | AF3 指标（两组内完全相同） | 坐标来源 | sc_rmsd | 结果 |
   |---|---|---|---|---|
   | 历史 15/15 `mG102A_S109A` | ipsae 0.608746 / hyd 50.0 / ipTM 0.79 | **自有**历史设计坐标 | **2.91** | **15/15** |
   | 历史 15/15 `mG102A_S109A` | 同上 | r1b 生成式骨架 `g08` | 11.32 | 14/15 |
   | 历史 15/15 `r8_109I_31A_114N` | ipsae 0.675548 / hyd 45.0 / ipTM 0.83 | **自有**历史设计坐标 | **1.76** | **15/15** |
   | 历史 15/15 `r8_109I_31A_114N` | 同上 | 生成式骨架 `p1_12` | 7.24 | 14/15 |

   → **14/15 与 15/15 的唯一差别就是"设计坐标是否等于该序列的设计坐标"**。把坐标喂对，14/15 立即补成 15/15（§3.1）。
3. **姿态锚定的生成式产物在本靶点系统性崩 AF3 界面置信度**（复现历史结论）：只重采样 CDR2 51..58、
   重造整条 CDR3 97..115、重采样 CDR3 108..110 窄窗、以及 r1b 原始生成产物，全部 ipTM≤0.28、ipSAE≈0、PAE 12–15 Å。
4. **能过门的是"生成式骨架 + 把 CDR3 修回已知能保住 AF3 置信度的化学"**：本轮共 **7 条 15/15（6 条唯一序列）**，见 §5。
5. **新序列**：**1 条唯一新序列拿到 15/15** —— 历史 15/15 化学 `mG102A_S109A` 上的**单点 `E101L`**（CDR3 `ASAPLAVAYCPRAPSGYSV`），
   且在**两个独立生成式骨架**上各自复现（`hist_p101L_p1_15` @ `pose1_15`、`reuse_r3_p1_06_r101L` @ `pose1_06`）→ 不是单次侥幸。
   另有 14/15 新序列 `nov_31A_101L_109W`（`sw_S109W_N31A` + `E101L`），只差 `ipSAE 0.584949 < 0.6`（缺口 0.015）。
6. `E101L` 的收益**强依赖背景**：在 `mG102A_S109A`（`109A/102A`）上 15/15，在 `109I/114N`、`109W N31A` 等背景上要么崩（ipSAE 0）、要么卡 ipsae。
7. 本靶点在 15 条规则下 **pass basin 极窄**：51 条已评候选里 7 条 15/15、4 条 14/15、1 条 13/15，其余快速衰减（§6）。

## 2. 做了什么（方法、工具、口径）
生成入口：`python3 src/generate.py --tool boltzgen ...`（dry-run 先验证）。**三个坑（可复现）**：
- `generate.py` 默认 `--gpus 0,1`；共享宿主上这两张卡常被占 → 必须显式 `--gpus 2,4,6,7`，否则一直 `waiting_gpu`；
- BoltzGen 以 **output 目录为 cwd**，`design-*.yaml` 与 `scaffold` 路径**必须写绝对路径**，否则 `FileNotFoundError`；
- 必须 `setsid nohup` 起（普通 `&` 在会话回收时会连进程组一起死）；`--use_kernels false --cache` 由入口自动补。

| 分支 | 锚定骨架（pose anchor，全部只读复用/生成） | 重设计区域 | 生成/变体产物 | 送评目录 |
|---|---|---|---|---|
| **标定** | 历史 15/15 设计坐标 `mG102A_S109A` | 无（原样） | 1 | `reward-08-calib` |
| **G1** | 15/15 `r5_109I_31A` 设计坐标 | CDR2 51..58 | 30（去重 20） | `reward-02` |
| **G2/G2c** | 同上 | CDR3 97..115 | 4（design 步被 SIGKILL） | — |
| **G3** | 历史 15/15 `mG102A_S109A` 坐标 | CDR3 108..110 | 27（去重 15） | `reward-09` |
| **G4c** | 历史 15/15 `mG102A_S109A` 设计坐标（**r1b 快折叠背景**，feedback-02 §3.2 指定） | CDR2 51..58 | 30（去重 18） | `reward-16b`（6 条） |
| **nov4** | 生成式骨架 `pose2b_05`（CDR3-pose 距 15/15 姿态 2.72 Å） | CDR3 化学替换 | 11 | `reward-04` |
| **hist-07** | 生成式骨架 `pose1_15/p2b_00/p1_06/p2b_04/p1_12/p2b_02` | CDR1(30/31)+CDR3（含单点 `101L`） | 6 | `reward-07` |
| **nov-11/12/14** | 生成式骨架 `pose2b_05` / `p2b_*` | 历史化学上单点 `101L`（新序列） | 12 | `reward-11/12b/13b/14` |
| **nov-15** | **历史 15/15 自有坐标** `r8_109I_31A_114N` | 无 + 单点 `E101L` | 2 | `reward-15` |
| **raw-06** | r1b 的 BoltzGen 原始设计（未评过） | 无（原样） | 13 | `reward-06`（2 已评） |
| **reuse-01/01b** | r1b 生成式骨架 | CDR3 替换（r1b 未评过） | 11 | `reward-01 / 01b` |

脚本（本目录 `scripts/`，可复跑）：
- `design_to_candidates.py`：BoltzGen 设计态 `intermediate_designs_inverse_folded/*.cif` → 规范单 model A/B PDB（A=抗原在前）+ 设计态预筛；
- `filter_cdr2_identity.py`：CDR2 分支筛选（CDR1/CDR3 保持模板身份、CDR2 真被改动，feedback-02 §3.2）；
- `build_rescues.py`：用 run 自带 builder（`PyRosetta mutate_residue + 6 Å repack`，与 `src/biology/repack.build` 同实现，CPU）把骨架上的 CDR 改成目标化学；坐标只来自设计/生成骨架；
- `pose_rmsd.py`：链 A 叠合后 CDR3 主链 RMSD（纯 CPU 预筛，非 reward 指标）；
- `sum_metrics.py` / `collect_all.py`：从 `metrics.json` 汇总每候选 15 项与失败规则（`all_rewarded.json`、`all_rewarded_seq.json`）。
设计态预筛是设计坐标上的弱代理（历史上 50%→23.5% 的偏差），只用于排序，不作 reward 指标。

## 3. 标定对照（先做，保证后面 sc_rmsd 可信）
`reward-08-calib`：候选 = 历史 15/15 序列 `seedcdr3resc2_mG102A_S109A` + **它自己的历史设计坐标**
（`pose-seeds/mG102A_S109A-design.pdb`；md5 `acb1575705b5beecccf97c7a8f15fe78`，与 panel2 原始文件、r1b 副本三处一致）。

| rule | 本 run 实测 | 历史记录（panel2 gen-rfab/reward-06） |
|---|---|---|
| sc_rmsd | **2.91** | 2.91 |
| ipsae | **0.608746** | 0.6087 |
| external_iptm / ptm / plddt / pae | 0.79 / 0.85 / 0.8916 / 5.112 | 同 |
| pdockq2 / hbonds / shape_comp / surf_hyd | 0.6416 / 15 / 0.69 / 0.37 | 同 |
| interface_hydrophobicity | **50.0** | 50.0 |
| 结果 | **15/15** | 15/15 |

对照通过 → 后续 `sc_rmsd` 可比。**这 1 条是 historical reuse（序列+坐标都是历史）**，不是新设计。

## 3.1 坐标流程诊断与修复（feedback-02 §1，本轮最重要的修复）
feedback-02 指出：14/15 的 `reuse_g08_rescue_anchor` 只差 `sc_rmsd 11.32`，而**同一序列的历史设计坐标**应给 `sc_rmsd 2.91 → 15/15`；
根因是"交给 reward 的 PDB 坐标不是该序列的设计坐标"。本轮做了两件事：
1. **重新复现标定**：把 `mG102A_S109A` 序列接到**它自己的历史设计坐标** → `sc_rmsd 2.91 → 15/15`（§3，`reward-08-calib`）。
2. **换第二个序列独立复核**：历史 15/15 `r8_109I_31A_114N`（routeB `design-r8_109I_31A_114N/design.pdb`，
   md5 `40843e89e42e14fb83128173d6476fd2`）：
   - 用它**自己的**历史设计坐标 → `sc_rmsd 1.76 / ipsae 0.675548 / hyd 45.0 → 15/15`（`hist_r8_109I_31A_114N_owncoords`，`reward-15`）；
   - 用**生成式骨架 `p1_12`** 的坐标（同序列）→ `sc_rmsd 7.24 / ipsae 0.675548 / hyd 45.0 → 14/15`（`hist2_109I114N_p1_12`，`reward-14`）。
   两组 AF3 指标逐项相同，**只有 sc_rmsd 不同**，与 feedback-02 的诊断完全一致。

**修复/口径**：`build_rescues.py` 只从 base 骨架取坐标，因此**base 的选取决定 sc_rmsd**：
- 历史序列要拿 15/15，base 必须是该序列**自己的历史设计坐标**（或至少同姿态的锚定坐标）；
- 生成式新骨架只能承载"能保住 AF3 置信度"的化学，且其 CDR3 主链需贴近 AF3 预测姿态（见 §9）。
`reuse_g08_rescue_anchor` 的 11.32 因此定性为**坐标/pipeline 选择问题，不是化学阴性**，已在 §6 修正说明。

## 4. 每轮：假设 → 新候选 → 真实结果
| 轮 | 假设 | 候选 | 结果（真实指标） |
|---|---|---|---|
| 0 | 管线可信（标定） | 历史 15/15 序列 + 历史坐标 | **15/15**（§3） |
| 1 | r1b 生成式骨架 + 未评过的补救/原始候选能捡漏 | 9（`reward-01`）+ 2（`01b`） | 1×**15/15**（`reuse_r3_p1_06_r101L`）、1×14/15（`g08_rescue_anchor`，只差 sc_rmsd 11.32）、其余 6–9/15（ipSAE=0 崩） |
| 2 | **只重采样 CDR2 短环**能守住锚定姿态与置信度（G1，在 `r5_109I_31A` 背景） | 12（`reward-02`） | 全部崩：ipTM 0.11–0.28、ipSAE 0–0.012、sc_rmsd 19.7–31.3；最好 10/15 |
| 3 | 生成式骨架 + 新 CDR3 化学（nov4） | 11（`reward-04/05`） | 全崩（5–10/15，ipSAE≈0） |
| 4 | CDR3 窄窗 108..110 重采样（G3，锚定 15/15 坐标） | 8（`reward-09`） | 最好 13/15（`g3_04`：ipSAE 0.5796、sc_rmsd 26.73），其余 5–8/15（另 4 条 AF3 被 SIGKILL） |
| 5 | 历史 15/15 化学搬到**新的**生成式骨架 | 6（`reward-07`） | **4×15/15**（其中 `hist_p101L_p1_15` 实为**新序列**）、1×14/15（sc_rmsd 7.53），1 条因序列抄写错误作废（§6.4） |
| 6 | 历史 15/15 化学上单点 `101L`（**新序列**） | 12（`reward-11/12b/13b/14`） | 最好 14/15（`nov_31A_101L_109W`，只差 ipSAE 0.5849）；`101L` 在 `109I/114N`、`30A/30M` 背景全崩（4–9/15） |
| 7 | 原始生成产物基线 | 13（`reward-06`） | 已评 2 条 6–7/15（ipTM 0.12–0.22、ipSAE 0），其余 11 条未评 |
| 8 | **坐标流程修复**：历史序列配自有历史坐标 | 2（`reward-15`） | **1×15/15**（`hist_r8_109I_31A_114N_owncoords`，sc_rmsd 1.76）、1×8/15（同序列 + `E101L` 生成式坐标 → 崩） |
| 9 | feedback-02 §3.2：r1b 快折叠背景上**只重采样 CDR2**（G4c） | 18（送评 6） | **全崩**：5–8/15，ipTM 0.11–0.17、ipSAE=0、sc_rmsd 19.9–47.6（§5.1） |

## 5. 最佳候选：15 项逐条
`hist_r8_109I_31A_114N_owncoords`（reward-15，历史序列 + **自有历史坐标**）为例：

| # | rule | 阈值 | 值 | # | rule | 阈值 | 值 |
|---|---|---|---|---|---|---|---|
| 1 | sc_rmsd | < 6.0 | **1.76** | 9 | binder_near_hotspot | true | ✓ |
| 2 | clashes | < 1 | 0 | 10 | cdr3_hotspot_contacts | ≥ 1 | 8 |
| 3 | pdockq2 | > 0.23 | 0.7214 | 11 | percent_interface_cdr | ≥ 0.5 | 0.75 |
| 4 | external_plddt | ≥ 0.8 | 0.9015 | 12 | interface_shape_comp | ≥ 0.6 | 0.75 |
| 5 | external_iptm | ≥ 0.75 | 0.83 | 13 | interface_hbonds | ≥ 3 | 14 |
| 6 | external_ptm | ≥ 0.8 | 0.86 | 14 | surface_hydrophobicity | ≤ 0.4 | 0.38 |
| 7 | external_pae | < 8 | 4.939 | 15 | interface_hydrophobicity | ≥ 45 | **45.0** |
| 8 | ipsae | ≥ 0.6 | **0.6755** | | | | |

**本 run 的 15/15（7 条，6 条唯一序列；数值读自各 `reward-*/metrics.json`）**

| id | 目录 | 序列类别（与已知历史 15/15 的 Hamming 距离） | sc_rmsd | ipsae | hyd | ipTM |
|---|---|---|---|---|---|---|
| `calib_hist_15of15_mG102A_S109A` | `reward-08-calib` | 历史序列 `mG102A_S109A`（d=0）+ 自有历史坐标 | 2.91 | 0.6087 | 50.0 | 0.79 |
| `hist_r8_109I_31A_114N_owncoords` | `reward-15` | 历史序列 `r8_109I_31A_114N`（d=0）+ 自有历史坐标 | **1.76** | **0.6755** | 45.0 | 0.83 |
| `hist_r5_p2b00` | `reward-07` | 历史序列 `r5_109I_31A`（d=0）+ 新生成式骨架 | 5.65 | 0.6504 | 47.37 | 0.83 |
| `hist_109W_p1_06` | `reward-07` | 历史序列 `sw_S109W_N31A`（d=0）+ 新生成式骨架 | 4.48 | 0.6287 | 50.0 | 0.82 |
| `hist_30A_109W_p2b04` | `reward-07` | 历史序列 `r6_109W_31A_30A`（d=0）+ 新生成式骨架 | 5.43 | 0.6332 | 52.38 | 0.82 |
| `hist_p101L_p1_15` | `reward-07` | **新序列**：`mG102A_S109A`+`E101L`（d=1）+ 新骨架 `pose1_15` | 5.52 | 0.6134 | 50.0 | 0.82 |
| `reuse_r3_p1_06_r101L` | `reward-01b` | **新序列**：同上（d=1，独立骨架 `pose1_06` 复现） | 5.23 | 0.6134 | 50.0 | 0.82 |

**14/15（各差一条）**

| id | 目录 | 差哪条 | 值 | 说明 |
|---|---|---|---|---|
| `nov_31A_101L_109W` | `reward-11` | **ipsae** | **0.584949** | **新序列**（`sw_S109W_N31A`+`E101L`，d=1）；其余 14 条全过：ipTM 0.80 / hyd 50.0 / sc_rmsd 5.38 / pdockq2 0.5906 / hbonds 15 |
| `hist2_109I114N_p1_12` | `reward-14` | **sc_rmsd** | 7.24 | 历史序列 `r8_109I_31A_114N`（d=0）放在新骨架 `p1_12` 上；**坐标非自有**→ 与 `hist_r8_..._owncoords` 同 ipsae(0.6755)/hyd(45.0)，只差 sc_rmsd |
| `reuse_g08_rescue_anchor` | `reward-01` | **sc_rmsd** | 11.32 | 历史序列 `mG102A_S109A`（d=0）；**坐标非自有**（r1b `g08`）→ 与标定同 ipsae(0.6087)/hyd(50.0)，只差 sc_rmsd |
| `hist_30M109I_p2b02` | `reward-07` | **sc_rmsd** | 7.53 | 历史序列 `r8_109I_31A_30M`（d=0）+ 新骨架；CDR3 姿态偏 |

**13/15**：`g3_design-g3-cdr3win_04`（`reward-09`）差 `sc_rmsd 26.73` + `ipsae 0.57956`。

### 5.1 G4c（CDR2 重采样，r1b 快折叠背景，feedback-02 §3.2）
生成 `boltzgen-g4c/`（骨架 = 历史 15/15 `mG102A_S109A` 设计坐标，`--gpus 2,4,6,7`）：设计阶段 30 个设计，`intermediate_designs/`
（设计坐标，无 0,0,0 原子）→ 18 条唯一序列；`scripts/filter_cdr2_identity.py` 保留"CDR1 26–33==`GYANSNTC`、
CDR3 97–115==`ASAPEAVAYCPRAPSGYSV`、CDR2 51..58 真被改动"的序列，**18/18 全部满足**（证明框架身份被保住）。
按预筛 hyd 取前 6 条送 `reward-16b`：

| id | CDR2(51–58) | sc_rmsd | ipsae | ipTM | 结果 |
|---|---|---|---|---|---|
| `g4c_..._14` | INGFGIAT | 19.89 | 0.0 | 0.17 | 8/15 |
| `g4c_..._08` | INGLTGAT | 29.43 | 0.0 | 0.11 | 5/15 |
| `g4c_..._09` | INGLSGAT | 28.33 | 0.0 | 0.14 | 6/15 |
| `g4c_..._01` | INGLGVGT | 33.50 | 0.0 | 0.13 | 5/15 |
| `g4c_..._03` | INGLGSAT | 47.60 | 0.0 | 0.13 | 6/15 |
| `g4c_..._06` | INGVSGAT | 31.00 | 0.0 | 0.13 | 6/15 |

**结论（直接回答 feedback-02 §3.2）**：在 r1b 快折叠背景（历史 15/15 `mG102A_S109A`）上只重采样短 CDR2 环，
AF3 界面置信度**仍然系统性崩**（ipTM≤0.17、ipSAE=0、sc_rmsd 20–48），与 G1（`r5_109I_31A` 背景）完全一致。
即"短环重采样守姿态"只在**生成器自己的设计态**成立，**在 fresh AF3 评分上并不守**：改了 CDR2 序列，AF3 就把 binder 重新 docking。
- 生成器内部的 `intermediate_designs_inverse_folded/` 副本含 ~15–23 个位于原点的原子（B:51–58 侧链等），
  reward 校验器以 `Structure has N atoms at 0,0,0 (conversion artifact)` 拒收；必须从 `intermediate_designs/`（设计阶段，0 假原子）取坐标（G1 当时亦如此）。
- 首批 `reward-16`（从 inverse-folded 取坐标）因此被拒（0 条评分），改用 `reward-16b` 重跑。

## 6. 未通过指标逐条 + 关键发现（51 条已评候选，读自 `all_rewarded.json`）
规则级失败计数：`ipsae 41/51`、`pdockq2 39`、`external_iptm 39`、`external_ptm 39`、`external_pae 39`、
`sc_rmsd 38`、`external_plddt 32`、`cdr3_hotspot_contacts 14`、`interface_shape_comp 14`、
`interface_hydrophobicity 13`、`binder_near_hotspot 10`、`percent_interface_cdr 4`。

1. **14/15 的两种卡法，本轮都各抓到一对"同序列不同坐标"的对照**（§3.1）：
   `reuse_g08_rescue_anchor`(11.32)/`hist2_109I114N_p1_12`(7.24) 都是**坐标**卡 `sc_rmsd`，
   一旦换成该序列自己的设计坐标就是 15/15。所以这些是**坐标/pipeline 问题，不是化学阴性**。
2. **真正卡在化学（AF3 置信度）的**是：改了 CDR2/CDR3 序列（G1/G3/raw/nov4/nov-11/12/14）之后，
   AF3 ipTM 掉到 0.11–0.28、ipSAE=0（binder 重新 docking）。这类**不是坐标问题**，是序列问题。
3. `ipsae ≥ 0.6` 与 `interface_hydrophobicity ≥ 45` 在本协议下**拮抗**：最均衡的 15/15 余量也只 ~0.03–0.05；
   `hist_r8_..._owncoords` 的 hyd 恰好 = 45.0（贴线过）。新序列 `nov_31A_101L_109W` 因为 `E101L` 把 ipSAE 从 0.6287 拉到 **0.5849**，仅差 0.015。
4. **`E101L` 的效应有背景依赖**：在 `mG102A_S109A`（`109A`）背景上 15/15（2 个骨架复现）；
   在 `109I/114N`、`109W N31A+30A/30M`、`30A/30M` 背景上崩（ipSAE 0，sc_rmsd 20–41）。
5. **一处我自己的错误（如实记录）**：`hist_109I114N_p1_12`（4/15）与 `nov_..._114N` 我最初按记忆抄错了 CDR3
   （把 114N 写成 111 位，序列 = `...CPRIPNGYSV` 而非真值 `...CPRIPSGYNV`）。真值取自 route B 的设计坐标
   `design-r8_109I_31A_114N/design.pdb`（md5 `40843e89e42e14fb83128173d6476fd2`）；修正后的候选见 `reward-14/15`。
   所以那条 4/15 是"序列抄错"而非阴性，不作为化学结论。

## 7. 环境问题 / 工具坑（如实记录）
- **`generate.py` 默认 `--gpus 0,1`**：被占时 BoltzGen 永远 `waiting_gpu`（卡号门，不是显存门）。必须显式给空闲卡。
- **BoltzGen 的 yaml 路径必须绝对**（它以 output 目录为 cwd），否则 `design-*.yaml`/`scaffold-*.yaml` 直接 `FileNotFoundError`。
- **32 GiB cgroup 下的并发 OOM**：本 run 多次被 `SIGKILL`（exit -9）：
  - G2/G2c 的 design 步、`boltzgen-g4b` 的 design 步（我并发起了 reward-14 的 AF3，把 anon 顶到 30.6/32 GiB）；
  - `reward-12/12b/13/13b` 的 AF3（兄弟 worker route B 同时跑 3 个 reward 调用）；
  - 缓解：**同一时刻只跑一个重活**；我 kill 掉自己残留的 `boltzgen-g3` analysis 树后，anon 从 28.4 → 14.4 GiB，后续 reward-14/15 全部正常完成。
- **进程生命周期**：非 `setsid` 起的后台进程会在命令会话回收时被连带杀掉；重跑后用新输出目录补上
  （旧的 attempt 记录保留，`metrics.json` 里对应候选标 `incomplete`）。
- **`reward` 续跑语义**：同一输出目录只续跑**同一批**；若某候选目录已存在却没算出指标，同目录**不会**重试 →
  必须换新输出目录（`reward-12b/13b/14/15` 即为此）。
- **单候选成本**：8 CPU 共享下每候选 fresh AF3+几何约 3–6 分钟；并发 ≥3 个 reward 调用会互相拖慢并触发 OOM。
- GPU 锁：`/data/fenyiliu/kangti/assets/locks/gpu-<host>-<N>.lock`（NFS flock，跨容器生效）；0/1/2 长期被别的容器持有，3–7 可用。

## 8. 计数（新设计 vs 历史复用，严格按 Hamming 距离分类）
- **historical control（§3）**：1 条 15/15（序列+坐标都是历史）。
- **历史 15/15 序列复用**（与已知 15/15 序列 **d=0**）：**4 条 15/15** + 3 条 14/15
  （15/15：`hist_r8_109I_31A_114N_owncoords`、`hist_r5_p2b00`、`hist_109W_p1_06`、`hist_30A_109W_p2b04`；
  14/15：`hist2_109I114N_p1_12`、`hist_30M109I_p2b02`、`reuse_g08_rescue_anchor`）。**序列不是新的**，只有坐标是新的。
- **新序列设计（d≥1，本 run 自己产生）**：
  - **15/15：1 条唯一新序列** —— `mG102A_S109A + E101L`（d=1），在 2 个独立生成式骨架上各复现一次（`hist_p101L_p1_15`、`reuse_r3_p1_06_r101L`）；
  - 14/15：1 条（`nov_31A_101L_109W`，`sw_S109W_N31A + E101L`，d=1，只差 ipSAE 0.015）；
  - 13/15：1 条（`g3_design-g3-cdr3win_04`，d=2）。
- 已评候选总数：**51 条**（`all_rewarded.json`）；另有若干 incomplete（AF3 被 SIGKILL / 工具不重试 / 坐标含 0,0,0 被拒），未计入通过也未计入阴性：
  `reward-01`(+2)、`reward-02`(+1)、`reward-03`(+1)、`reward-04`(+2)、`reward-06`(+11)、`reward-09`(+4)、
  `reward-12/12b/13/13b`(+同批重复)、`reward-16`(+6，坐标伪影被拒，改 `reward-16b`)。
- 生成式总产出：G1 30 设计（去重 20，评 5）、G3 27（去重 15，评 4）、G2c 4（OOM 中断）、G4c 30（去重 18，评 6）、G4b（design 步 OOM 被杀）；
  补救/替换变体约 45 条。
- **未算出指标的候选（incomplete，如实列出，不计为通过也不计为阴性）**：
  同一候选在旧目录失败后多数已在**新目录**重跑（如 `reuse_r3_p1_06_r101L` 在 `reward-01b`、`nov_*101L*` 在 `reward-14`、`hist2_109I114N_p1_12` 在 `reward-14`）；下列仅为**该目录内未产出指标**的残留条目：
  - `reward-01`：`reuse_r3_p1_06_r101L`, `reuse_r3_p1_06_r111A`
  - `reward-02`：`g1_design-g1-cdr2_29`
  - `reward-03`：`nov_v1_101L_109I`
  - `reward-04`：`nov4_v1_101L_109I`, `nov4_v8_101L_102G_109I`
  - `reward-06`：`raw_pose1_design-pose1_13`, `raw_pose1_design-pose1_14`, `raw_pose1_design-pose1_15`, `raw_pose1_design-pose1_16`, `raw_pose1_design-pose1_17`, `raw_pose1_design-pose1_18`, `raw_pose1_design-pose1_19`, `raw_pose2b_design-pose2_00`, `raw_pose2b_design-pose2_01`, `raw_pose2b_design-pose2_02`, `raw_pose2b_design-pose2_04`
  - `reward-09`：`g3_design-g3-cdr3win_14`, `g3_design-g3-cdr3win_22`, `g3_design-g3-cdr3win_12`, `g3_design-g3-cdr3win_03`
  - `reward-12`：`nov_31A_101L_109I_114N`, `nov_30A_31A_101L_109W`, `nov_30M_31A_101L_109W`
  - `reward-12b`：`nov_31A_101L_109I_114N`, `nov_30A_31A_101L_109W`, `nov_30M_31A_101L_109W`
  - `reward-13`：`hist2_109I114N_p1_12`, `nov_31A_101L_109I_114N_correct`
  - `reward-13b`：`hist2_109I114N_p1_12`, `nov_31A_101L_109I_114N_correct`

## 9. 下一步建议
1. **坐标优先**：任何"历史 15/15 序列 + 生成式坐标"的候选，先确认设计坐标是否等于该序列的设计坐标；
   不是就换 `base`（本 run 两组对照证明：换对坐标，14/15→15/15）。
2. **新序列的窄缝**：已知 15/15 化学上的**单点**改动 + 挑 ipSAE/hyd 余量大的背景（`mG102A_S109A` 的 `E101L` 已成功）。
   可继续试 `E101L` 之外的单点（`108`/`110`/`30`/`31` 位），并优先在 `mG102A_S109A`、`r8_109I_31A_114N` 两个背景上做。
3. **不要**再把算力投在"重造 CDR2/CDR3 让 AF3 自己找姿态"上（G1/G3/raw/nov4/nov-11/12/14 共 ~30 条佐证会换 docking 盆地）。
4. 若仍要做生成式：只重采样 **CDR3 108–110 三残基窄窗**（或 CDR2 短环），并用锚定坐标做 sc_rmsd 预筛；
   生成后**必须先看 AF3 ipTM/ipSAE 是否守住**，再看 sc_rmsd。
5. 环境：`generate.py` 显式 `--gpus <空闲卡>` + `setsid` + yaml 绝对路径；**并发重活 ≤1**，避免 32 GiB cgroup 下 OOM。

---
### 证据索引
- 标定：`reward-08-calib/{metrics.json,reward-report.json}`
- 坐标诊断：`reward-15/`（自有坐标 15/15）、`reward-14/`（同序列新骨架 14/15）、`reward-01/`（g08 坐标 14/15）
- G1（CDR2）：`reward-02/`，设计坐标 `designs-g1/`，预筛 `prescreen-g1.{json,csv}`，生成 `boltzgen-g1/`
- G3（108–110 窗）：`reward-09/`，`designs-g3/`，`boltzgen-g3/`
- G4c（CDR2，r1b 背景）：`boltzgen-g4c/`（坐标取 `intermediate_designs/`），筛选 `scripts/filter_cdr2_identity.py`，送评 `reward-16b/`（首批 `reward-16` 因坐标伪影被拒）
- 原始生成产物：`reward-06/`，坐标 `reuse-src/raw_*.pdb`
- 新化学（nov4/nov）：`reward-04/05/11/12b/13b/14/`，坐标 `variants/*/design.pdb`，spec `spec-*.json`
- 历史化学 + 新骨架：`reward-07/`、`reward-01b/`，坐标 `variants/hist_*/design.pdb`
- 自有坐标新序列：`reward-15/`，坐标 `variants/{hist_r8_109I_31A_114N_owncoords,nov_101L_on_r8_owncoords}/design.pdb`，spec `spec-novel-15.json`
- 机读汇总：`all_rewarded.json`、`all_rewarded_seq.json`；每候选 15 项见各 `reward-*/metrics.json`
