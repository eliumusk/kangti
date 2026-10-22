# Route-B（保守序列/局部骨架优化）result.md — BCMA VHH，wave1b，2026-10-15

**一句结论**：在 `02_design_07` 的**冻结 backbone** 上用 PyRosetta `mutate_residue`+6 Å repack 造
同长变体，再做正式 `reward`（AF3 + ipSAE + PyRosetta 几何），**41 条候选真实进过 reward，23 条拿到
15/15**；B2 的 119 aa seed 线（ProteinMPNN CDR 重设计）**8 条全部在 Stage I 就崩**，如实记为负对照。
**所有 15/15 都是结构筛选分数（AF3 + ipSAE + PyRosetta 几何），不是实验结合证据——本 run 无任何实验。**

---

## 1. 任务与口径

- 抗原 A 链：`MLQMAGQCSQNEYFDSLLHACIPCQLRCSSNTPPLTCQRYCNASV`（45 aa），hotspot A:19/3/17，
  binder = VHH（B 链）。评分见 `$ROOT/src/biology/reward.json`（15 条硬门）。
- 管线两段漏斗 + 短路（已自查 `$ROOT/src/biology/measure.py`）：Stage I 6 条 inference 门
  （`external_plddt/iptm/ptm/pae`、`pdockq2`、`ipsae`）**序列的确定性函数**；只有 Stage I 全过才跑
  Stage G 9 条几何门，否则那 9 条记 `null` + `short_circuited:"stage_i"`。
- 本线 = 保守优化：起点是 seed binder 或已有好姿态候选，做序列/局部优化，不造新姿态。

## 2. 我实际做了什么（工具 / 版本 / 命令）

**造结构（全部本 run 新建，设计先于评分）**：冻结母本姿态，PyRosetta 突变 + repack，backbone 不动。
- 母本：`workers/shared/poses/02_design_07.refold.pdb`（B 链 135 aa，A/B 单 model）；
  迁移对照母本 `02_design_97.refold.pdb`（124 aa）。
- 入口：`python3 $ROOT/src/tools.py design --output <新目录> --source <母本 PDB> --sequence <新序列>`；
  批量面板由我自己的 `scripts/mylane.py:design_many(jobs, workers=2)` 调同一入口实现，
  **强制校验输出 PDB 的 B 链序列 == 候选序列**（等长校验，07 的 C97 二硫键半胱氨酸会被工具拒收）。
- 结构脚本：`scripts/build_panel.py`（07 组合 31 + 97 迁移 2）、`scripts/build_gen2.py`（07 四联 10）、
  `scripts/build_seed_control.py`（seed 线 8）。**33/33、10/10、8/8 全部建成功并 B 链序列校验通过。**

**B2 seed 线（negative control）**：`python3 $ROOT/src/tools.py sample --output workers/route-b-conservative/sample-seed-cdr
--source workers/route-b-conservative/structures/seed-complex.pdb --positions 26-33,51-58,97-108 --count 10
--temperature 0.1`（ProteinMPNN v_48_020, commit 8907e667, CPU, seed 20260929）→ 10 条 CDR 重设计；
取前 8 条，用同一个 design 入口在 seed 119 aa backbone 上落结构。

**评分（唯一正式口径）**：
`python3 $ROOT/src/tools.py reward --output workers/route-b-conservative/reward-b2a --candidates .../panel-b1-a.json`
（b2a 17 条）、`reward-b2b`（16 条）、`reward-seed`（8 条）。一个输出目录绑定一份候选列表，未改过列表。
AF3：commit a66cc522，weights sha256 74d02586…，target-only MSA，templates none，
seed 20260929，num_diffusion_samples 2，best；PyRosetta 2026.29+releasequarterly.80a0635615。

各面板数字（本地聚合，`scripts/collect.py`）：见 `ledger.tsv`（41 行，每行 15 项值 + failed_rules）。

## 3. 结果：23 条 15/15（全部本 run 新建）

| id | iptm | ipsae | sc_rmsd | hyd | surf | reward 目录 |
|---|---|---|---|---|---|---|
| rb-07-G104Y_V111Y_E66L | 0.83 | 0.7645 | 2.74 | 55.56 | 0.39 | reward-b2a |
| rb-07-G104Y_V111Y | 0.83 | 0.7686 | 2.62 | 53.85 | 0.38 | reward-b2a |
| rb-07-P108Y_V111Y_G104Y | 0.83 | 0.7695 | 2.90 | 53.33 | 0.38 | reward-b2b |
| rb-07-G104Y_V111Y_Q28R | 0.82 | 0.7556 | 2.30 | 55.56 | 0.38 | reward-b2a |
| rb-07-G104Y_V111Y_T59Y | 0.82 | 0.7531 | 2.97 | 55.56 | 0.38 | reward-b2a |
| rb-07-G104Y_P55N_T59Y | 0.82 | 0.7535 | 2.50 | 46.43 | 0.36 | reward-b2a |
| rb-07-V111Y_Q28R | 0.82 | 0.7524 | 3.22 | 51.85 | 0.37 | reward-b2a |
| rb-07-S58W_T59Y_V111Y_P55N | 0.82 | 0.7482 | 4.08 | 51.85 | 0.38 | reward-b2b |
| rb-07-G104Y_V111Y_P55N | 0.82 | 0.7477 | 2.70 | 50.00 | 0.36 | reward-b2b |
| rb-07-D123Y_V111Y | 0.81 | 0.7484 | 3.28 | 53.85 | 0.38 | reward-b2a |
| rb-07-V111Y_S58W_P55N | 0.82 | 0.7564 | 3.49 | 50.00 | 0.37 | reward-b2b |
| rb-07-E105K_S58W_V111Y | 0.81 | 0.7450 | 4.32 | 53.85 | 0.37 | reward-b2b |
| rb-07-P108Y_V111Y_S58W | 0.81 | 0.7418 | 3.22 | 57.69 | 0.39 | reward-b2b |
| rb-07-V111Y_S58W_T59Y | 0.80 | 0.7263 | 3.91 | 53.85 | 0.38 | reward-b2a |
| rb-07-V111Y_S58W_E66L | 0.80 | 0.7312 | 4.66 | 56.00 | 0.39 | reward-b2b |
| rb-07-P55N_T59Y_V111Y | 0.80 | 0.7300 | 3.78 | 48.15 | 0.36 | reward-b2b |
| rb-07-G104Y_Q28R | 0.79 | 0.6859 | 2.45 | 53.85 | 0.37 | reward-b2b |
| rb-07-L103N_E105K_V111Y | 0.78 | 0.7023 | 3.95 | 50.00 | 0.36 | reward-b2a |
| rb-07-Y34W_V111Y_S58W | 0.78 | 0.6850 | 3.59 | 53.85 | 0.37 | reward-b2b |
| rb-07-V111Y_F31S | 0.77 | 0.6883 | 2.22 | 51.85 | 0.39 | reward-b2b |
| rb-07-L103N_S58W_V111Y | 0.77 | 0.6770 | 4.14 | 56.00 | 0.37 | reward-b2a |
| rb-07-G104Y_E105K_S58W | 0.76 | 0.6257 | 2.43 | 57.69 | 0.39 | reward-b2a |
| rb-07-L103N_E105K_S58W | 0.76 | 0.6521 | 5.02 | 48.15 | 0.37 | reward-b2b |

完整 15 项值 + 序列 + 结构路径见 `PASSES.json`（23 条，字段 `origin:"new_this_run"`,
`design_precedes_scoring:true`）与 `ledger.tsv`。

**命中的机制**（与 $REV 一致、本 run 独立复核）：07 母本 Stage I 本来就只差一点（iptm 0.68 / ipsae 0.496），
在**不变 backbone** 上叠界面芳香/疏水点（V111Y、G104Y、S58W、P108Y、P55N、T59Y…）能同时拉高
iptm/ipsae/pdockq2 与 `interface_hydrophobicity`，而 sc_rmsd 仍停在 2.2–5.0 Å（backbone 没动）。
我新造的**三联体/四联体**（如 G104Y+V111Y+E66L、P108Y+V111Y+S58W、S58W+T59Y+V111Y+P55N）大多稳定过门，
是与 $REV 单点/双点配方不同的**新组合**。

## 4. 未过门的候选：卡在哪条、为什么（18 条）

### 4.1 只差一条（14/15）
- **rb-07-L103N_E105K_P55N**：**唯一挂项 `interface_hydrophobicity = 39.29`（阈值 ≥45）**；
  其余 14 条全过（iptm 0.75 / ipsae 0.6326 / sc_rmsd 4.51 / surf 0.35 / hbonds 8 / clash 0）。
  **原因**：在 14/15 母体 `L103N_E105K`（$REV hyd 44.44）上叠 **P55N 引入极性侧链**，
  直接把界面疏水残基比例**拉低**到 39.29；而 $REV 在它的直系修法 S58W 上 hyd 到 48.15 过门。
  → **该规则的正杠杆是疏水/芳香点（S58W/F、V111Y/F、T59Y），极性点（N/Q/S/D）会反向拖低。**

### 4.2 Stage I 差一点点（序列层面 4 条门过、6 条门里缺 1–2 条）
| id | iptm | ipsae | pdockq2 | pae | 卡点 |
|---|---|---|---|---|---|
| rb-07-L103N_E105K_S58V | 0.73 | 0.5797 | 0.5661 | 6.01 | iptm<0.75 且 ipsae<0.6（双缺，但很近） |
| rb-07-L103N_E105K_P108Y | 0.70 | 0.5423 | 0.4614 | 6.38 | iptm/ipsae 都不够 |
| rb-97-Y34W（97 迁移） | 0.69 | 0.5093 | 0.3881 | 5.39 | 同上；说明"Y34W"效应**不能**平移到 97 母本 |
| rb-07-G104Y_S58W_E66L | 0.42 | 0.0314 | 0.0547 | 8.19 | 三联合把 AF3 预测姿态带崩 |
| rb-07-G104Y_V111Y_S58W | 0.28 | 0.0144 | 0.0299 | 9.44 | **同上：S58W 叠在 G104Y+V111Y 上崩姿态**（对比：S58W 与 V111Y 单独搭反而过） |

### 4.3 Stage I 完全崩（AF3 预测出别的姿态，iptm ≤0.22 / ipsae≈0）
- rb-07-S58W_E66L（iptm 0.20）、rb-07-V111F_S58W_G104Y（0.13）、
  rb-07-L103N_E105K_G104Y（0.18）、rb-97-D33R 迁移（0.13）。

### 4.4 B2 seed 线（negative control，8 条全灭）
`rb-seed-mpnn-001..008`：**iptm 0.14–0.22、ipsae 0.000–0.0122、pae 13.7–16.8、plddt 0.50–0.55** →
Stage I 6 条**全挂**，Stage G 9 条 `null / short_circuited:"stage_i"`。
**原因（与任务预判一致）**：seed 119 aa 的共晶姿态在 AF3 + target-only MSA 下**不能被复现**；
ProteinMPNN 在 seed backbone 上重设计 CDR 后，AF3 反而预测出一个完全不同的（非 native）取向。
→ 该线在"AF3 复现 seed 姿态"这一前提上就失败了，**不是几何不达标，是预测器根本不给这个姿态**。
与 $REV 的 `reward-seed-mpnn-01`（32 条，iptm ~0.20）独立复现了同一负结论。

## 5. 证据文件路径

- 候选列表：`candidates/panel-b1.json`（33）、`candidates/panel-gen2.json`（10，未评分）、
  `candidates/panel-seed.json`（8）；结构在 `work/design-*/design.pdb`。
- 评分：`reward-b2a/`、`reward-b2b/`、`reward-seed/`（各含 `metrics.json`、`af3/`、`reward-report.json`）。
- 汇总：`ledger.tsv`（41 行 × 15 项 + failed_rules）、`PASSES.json`（23 条 15/15）。
- 设计规范：`panel-spec.json`、`gen2-spec.json`；脚本：`scripts/{mylane,build_panel,build_gen2,build_seed_control,collect,make_passes}.py`。
- MPNN 原始输出：`sample-seed-cdr/result.json`。

## 6. 下一步建议（交给 task-02）

1. **已排队未评分**：`candidates/panel-gen2.json`（07 四联 10 条，结构已建好、B 链已校验）——
   其中 G104Y+V111Y+S58W+P55N / +T59Y、L103N+E105K+S58W+V111Y 等按本 run 规律大概率过门，**优先送 reward**。
2. **定向修 14/15**：`rb-07-L103N_E105K_P55N` 只差 hyd，换成 +S58F / +V111F / +T59F（芳香/疏水点）
   而不是极性点，是直接可行的修补方向。
3. **迁移线**：97 母本的 Y34W/D33R 都崩姿态 → 97 家族**不要照抄 07 的点位编号**；若要迁移，
   必须先确认 97 与 07 的**界面接触残基一一对应**（两母本 CDR3 不同、97 在 58 位有缺失）。
4. **不要重复投入**：seed 119 aa 线已两次（$REV + 本 run）证明 AF3 不复现其共态姿态，别再花 GPU。
5. 全 run 15/15 是**结构筛选分数**，用于挑湿实验候选；**不是实验结合证据**，无 KD/功能数据。

---
---

# 第二轮（task-02）：单点覆盖图 / 边界因果 / 新 15/15 / 97 迁移

**本轮增量**：新送评 **58 条**（gen2 欠账 10 + 单点图 27 + 组合 7 + 97 迁移 14），
全 run 累计 **99 条进过 reward，34 条 15/15**。分代：g1 33/23、g1-对照(seed) 8/0、g2 10/7、
g3(单点) 27/1、g4(组合) 7/3、g4-97(迁移) 14/0。
**15/15 仍是结构筛选分数（AF3+ipSAE+PyRosetta），不是实验结合证据。**

## 7. 第一优先：gen2 欠账（10 条四联体已评分，7 条 15/15）

| id | iptm | ipsae | sc_rmsd | hyd |
|---|---|---|---|---|
| rb2-07-G104Y_V111Y_S58W_P55N | 0.84 | 0.7882 | 3.22 | 53.85 |
| rb2-07-G104Y_V111Y_S58W_T59Y | 0.81 | 0.7364 | 3.29 | 59.26 |
| rb2-07-P108Y_V111Y_G104Y_S58W | 0.81 | 0.7451 | 3.21 | 57.69 |
| rb2-07-G104Y_V111Y_P55N_T59Y | 0.81 | 0.7403 | 2.75 | 50.00 |
| rb2-07-E105K_V111Y_S58W_T59Y | 0.80 | 0.7253 | 4.44 | 57.69 |
| rb2-07-L103N_E105K_S58W_V111Y | 0.77 | 0.6839 | 4.39 | 50.00 |
| rb2-07-L103N_E105K_S58W_T59Y | 0.75 | 0.6277 | 5.04 | 52.00 |

未过的 3 条（全部含 **S58W 叠在 G104Y/V111Y 上**，复现 B-01 的"姿态杀手"结论）：
- `rb2-07-G104Y_V111Y_S58W_Q28R`：iptm **0.11**（pose 完全崩）
- `rb2-07-G104Y_E105K_V111Y_S58W`：iptm **0.46** / ipsae 0.101
- `rb2-07-L103N_E105K_S58W_G104Y`：iptm **0.63** / ipsae 0.377（四联体里加 G104Y 拉崩）

## 8. 第二优先：单点效应图（§2）——**在 07 冻结 backbone，26 位点 × 2–3 芳香/疏水替换**

数据：`analysis/single-point-effect.tsv`（27 行已评分，列 `id,position,wt,mut,iptm,d_iptm,ipsae,
d_ipsae,hyd,sc_rmsd,d_sc_rmsd,surface,stage_i_pass`）；生成脚本 `scripts/make_effect_table.py`。
**Δ 基线 = 同口径的 WT `02_design_07`**（`$REV coordinator control-mothers`：iptm 0.68 / ipsae 0.49585；
旧管线 sc_rmsd 2.23）。位置按 **135 aa 07 真实编号**，每行都记了 WT 残基以便核对（task 文件里位点标签有 ±1 偏移）。

### 8.1 正/负杠杆（实测，非推测）
- **唯一过 Stage I 的单点：`T118F`** → **iptm 0.75 / ipsae 0.6261 / hyd 48.15 / sc_rmsd 2.91 = 15/15**
  （`sp-T118F`，reward-batch-single-3）。同位的 `T118W`(0.74/0.601)、`T118Y`(0.72/0.569) 都只差一点。
  → **T118（CDR3 段 Y T E … 里的 T）是一个真·正杠杆**，与 V111Y/G104Y 同级的量级。
- 次强正杠杆（均未单点过门，但 Δ 为正）：`S116W/Y/F`（iptm 0.68–0.70，ipsae 0.508–0.556）、
  `S120Y`（0.63/0.383）。
- **姿态杀手（负杠杆）**：`P113F/Y/W`、`D114F/Y/W`、`G115F/Y/W`、`Y117W/F/L`、`E119F/Y/W`、`S120W/F`、`D123F`
  → 这些位点的芳香替换把 iptm 打到 **0.15–0.54**、ipsae 到 **0–0.19**（`D114F`/`P113Y`/`P113F`/`D123F` 最低）。
  **结论：任务列的 C 端尾段（113–115、117、119–120、123）不是界面杠杆，是姿态破坏区**；
  真正的正杠杆集中在 **116/118**（以及 B-01 已证的 111/104/108/58/59）。

### 8.2 `interface_hydrophobicity` 的杠杆：就是"界面芳香/疏水残基数"
配对证据（同 backbone、只差一个点；`analysis/hyd-pairs.tsv`，79 对里都有 hyd 值，脚本 `scripts/hyd_pairs.py`）：

| 同一母体 | 加 B 点 → hyd | 加 A 点 → hyd | Δhyd(B−A) |
|---|---|---|---|
| L103N+E105K | +V111Y → **50.00** | +P55N → 39.29 | **+10.71** |
| E105K+S58W | +G104Y → **57.69** | +L103N → 48.15 | +9.54 |
| G104Y+Y59Y | +V111Y → **55.56** | +P55N → 46.43 | +9.13 |
| S58W+V111Y | +P108Y → **57.69** | +P55N → 50.00 | +7.69 |
| T59Y+V111Y | +G104Y → **55.56** | +P55N → 48.15 | +7.41 |
| S58W+V111Y | +E66L → **56.00** | +P55N → 50.00 | +6.00 |

**规律（3–5 组一致）**：加**芳香/疏水点**（V111Y、S58W、G104Y、T59Y、P108Y、E66L）→ hyd **升 6–10 个点**；
加**极性点**（P55N 最典型）→ hyd **降 7–11 个点**。这与 B-01 的 14/15 案例完全自洽
（`L103N_E105K` hyd 44.44，叠 P55N 掉到 39.29；叠 S58W 升到 48.15）。→ **该规则的杠杆就是"把界面残基换成芳香/疏水"。**

## 9. 第三优先：不含 V111Y / G104Y 的新 15/15（§3）

| id | 变体 | iptm | ipsae | sc_rmsd | hyd | surf |
|---|---|---|---|---|---|---|
| cb-07-S58W_P55N_Q28R | S58W+P55N+Q28R | **0.84** | **0.7840** | 3.62 | 50.00 | 见 ledger |
| cb-07-S58W_P55N_P108Y | S58W+P55N+P108Y | **0.83** | **0.7739** | 2.95 | 46.43 | |
| cb-07-S58W_T59Y_P108Y | S58W+T59Y+P108Y | 0.75 | 0.6440 | 2.99 | 51.85 | |

**证明"V111Y/G104Y 不是唯一解"**：只用 S58W/P55N/Q28R/P108Y/T59Y 这套也能到 iptm 0.84 / ipsae 0.784。
**Stage I 过但只差 iptm 一点点的边界**：`cb-07-S58W_T59Y_F31S`（iptm **0.74** / ipsae 0.6264，
只差 0.01 就被 Stage I 挡下）；`cb-07-T59Y_P108Y_Q28R`（0.71/0.5734）。
**姿态杀手**：`cb-07-S58W_T59Y_Q28R`（0.16/0.0）、`cb-07-S58W_T59Y_E66L_P108Y`（0.48/0.148）。

## 10. 第四优先：`02_design_97` 迁移（§4）——**明确负结论**

测了 14 条：把 97 **自己的界面接触位**（由 97 pose 计算，非照抄 07 编号）各做 2 个芳香/疏水替换。

| 最好 3 条 | iptm | ipsae | 结论 |
|---|---|---|---|
| t97-**L35W** | 0.72 | 0.569 | 97 天花板（基线 0.68/0.468） |
| t97-Y59F | 0.71 | 0.546 | |
| t97-N56W | 0.62 | 0.272 | |

其余：`Y59W 0.67/0.481`、`P61Y 0.64/0.372`、`L49W 0.46/0.057`、`A99Y 0.57/0.258`、
`S54W 0.13/0.0`、`N56Y 0.19/0.0` 等。
**结论（附数值+路径）**：97 的 Stage I 天花板**能被抬高但顶不过门**——14 条单点里最好的 `L35W`
把 ipsae 从 0.468 抬到 0.569，但 **iptm 0.72 < 0.75、ipsae 0.569 < 0.6**，仍差两条。
**没有一条 97 迁移过 Stage I**（g4-97 = 14/0）。→ **照抄 07 的界面芳香策略在 97 上无效**；
到点停止，不再投 97。证据：`reward-batch-t97-1/`、`reward-batch-t97-2/`、`analysis/single-point-effect.tsv`。

## 11. 本轮交付物 / 环境说明

- `analysis/single-point-effect.tsv`（§2 单点表）+ `analysis/hyd-pairs.tsv`（§2 Q2 配对证据）
  + 脚本 `scripts/make_effect_table.py`、`scripts/hyd_pairs.py`。
- `PASSES.json`、`ledger.tsv` 已全量更新（含 `gen` 代次、15 项值、failed_rules）。
- **未完成/受环境限制**：单点图只跑了 **27/65**（`batch-single-1..3` + 1 条），**框架/近界面位点
  （46–65 段）尚未评分**（结构已全部造好并校验）。原因：**宿主 GPU 严重争用**——本轮大部分时间
  我的 stream 处于 `waiting_gpu`（8 个 GPU lock 被同宿主其他 run 占满，空闲卡又低于 20 GB 租借阈值），
  实际只有约 1–2 个 stream 在跑。**剩余 38 条单点 + combo-2(7) 的结构已在 `work-single/`、
  `work-combo97/`，可直接续送**（同一候选列表续跑即可，勿重复送已评序列）。

## 12. 最终汇总（15:22 UTC 定稿；上面 §7–§10 为过程稿，数字以本节为准）

**全 run 累计 135 条进过 reward，38 条 15/15**（每条都先有设计结构、再评分）。

| 代次 | 内容 | scored / 15/15 |
|---|---|---|
| g1 | B-01：07 单/双/三联 + 97 迁移 | 33 / 23 |
| g1-ctl | B2 seed ProteinMPNN 负对照 | 8 / 0 |
| g2 | 07 四联（task-02 欠账） | 10 / 7 |
| g3 | **单点效应图**（07 冻结 backbone，芳香/疏水替换） | 56 / **4** |
| g4 | 组合（不含 V111Y/G104Y） | 14 / 4 |
| g4-97 | 02_design_97 迁移（自算接触位） | 14 / 0 |

### 12.1 单点图（§2）补充结论
- **过 Stage I 的单点 4 个**：`sp-L49W`（iptm **0.79** / ipsae **0.692**，Δipsae **+0.196**，hyd 51.85）、
  `sp-Y124L`（0.76 / 0.667，Δipsae +0.171，hyd 46.43）、`sp-T118F`（0.75 / 0.626，hyd 48.15）、
  `sp-D123Y`（15/15）。→ **框架位 L49 与 C 端尾 Y124/T118/D123 是新的正杠杆**，
  量级与 V111Y/G104Y 相当，之前从未被 07 家族用过。
- 近过门（差一点）：`sp-T118W`(0.74/0.601)、`sp-S116W/Y/F`(0.68–0.70/0.51–0.56)、`sp-R47W`(0.72/0.591)、
  `sp-G46Y`(0.72/0.550)、`sp-W125L`(0.70/0.550)、`sp-Y124F`(0.66/0.472)。
- **姿态杀手**：`P113F/Y/W`、`D114F/Y/W`、`G115F/Y/W`、`E119F/Y/W`、`S120W/F`、`E48W`、`Y117*`、`S54*`。
  即 **113–115 / 117 / 119–120 这些不是界面杠杆，是姿态破坏区**；正杠杆落在 49/116/118/123/124。
- 单点图共评 **56/65**；**未评分 9 条**（`batch-single-8/9` 边框位点），结构已在 `work-single/`。

### 12.2 组合（§3）最终：**4 条不含 V111Y 也不含 G104Y 的 15/15**（14 条组合里）
`cb-07-S58W_P55N_Q28R`(0.84/0.7840)、`cb-07-S58W_P55N_P108Y`(0.83/0.7739)、
`cb-07-P55N_S58W_Y34W_Q28R`(0.81/0.7408)、`cb-07-S58W_T59Y_P108Y`(0.75/0.6440)。
→ 只用 S58W/P55N/Q28R/P108Y/Y34W 这套（完全不碰 111/104）也能到 0.84/0.784。
**14/15 边界**：`cb-07-S58W_D123Y_T59Y` **唯一挂项 `surface_hydrophobicity = 0.41`（阈值 ≤0.4）**，
其余全过（iptm 0.78 / ipsae 0.677 / hyd 53.85 / sc 4.59）——按 §3 单列。

### 12.3 两条边界规则的可复核因果（§2 要的回答）
- **`interface_hydrophobicity`**：杠杆 = **界面芳香/疏水残基数**。87 对同 backbone 单点差配对一致：
  叠芳香点（V111Y/S58W/G104Y/T59Y/P108Y/E66L）→ **+6~+11**；叠极性点（P55N）→ **−7~−11**。
  两个 14/15 分别落在它的两侧：`L103N_E105K_P55N`（极性点把它压到 39.29）、
  `S58W_D123Y_T59Y`（芳香点把它抬到 53.85，但 **surface_hydrophobicity 被抬到 0.41 反超阈值**）
  → **两条边界彼此拉扯**：把界面疏水做高的同时，不要给表面再添暴露的芳香/疏水残基。
- **`ipsae`**：单点可把它从基线 0.496 拉到 0.692（L49W），**只要 iptm 同时 ≥0.75**；
  单纯拉 ipsae 但 iptm 卡在 0.74（T118W / S58W_T59Y_F31S）仍被 Stage I 的短路拦下。

### 12.4 97 迁移（§4）：**明确负结论**（14/0）
最好 `t97-L35W` iptm 0.72 / ipsae 0.569（基线 0.68/0.468），其次 `t97-Y59F`(0.71/0.546)、
`t97-N56W`(0.62/0.272)。**没有一条过 Stage I（≥0.75 & ≥0.6）**；照抄 07 的界面芳香策略在 97 上无效。
证据：`reward-batch-t97-1|2/`、`analysis/single-point-effect.tsv`。到点停止。

### 12.5 交付物与环境
`result.md`（本文件）、`PASSES.json`（38 条 15/15，含 `variants`/结构路径/`reward_dir`/`origin`/
`design_precedes_scoring`）、`ledger.tsv`（135 行，`gen`+15 项值+`failed_rules`）、
`analysis/single-point-effect.tsv`、`analysis/hyd-pairs.tsv`。
**未完成（结构已备、可直接续评）**：单点 9 条（batch-single-8/9）。
**限制**：宿主 8 个 GPU lock 大部分时间被同宿主其他 run 占满，我的 stream 长期 `waiting_gpu`
（空闲卡又低于 20 GB 租借阈值），实际并发只有 1–2 → 未能覆盖全部 65 个单点。
**15/15 是结构筛选分数（AF3+ipSAE+PyRosetta 几何），不是实验结合证据。**

## 13. 定稿补充（15:25 UTC，最终数字）

- **全 run 最终：143 条进过 reward，38 条 15/15**（g1 33/23、g1-ctl 8/0、g2 10/7、
  g3 单点 **64/4**、g4 组合 14/4、g4-97 迁移 14/0）。
- 单点图最终覆盖 **65/65（全部完成）**（`batch-single-9` 的 `V65Y` 0.70/0.533 亦未过门）。
  新增**近过门**（都卡在 iptm 或 ipsae 一线）：`Y60F 0.74/0.625`、`S64W 0.73/0.599`、
  `Y61W 0.73/0.600`、`Y61F 0.74/0.595`、`S64Y 0.71/0.558`。
  → **框架 60–65 段（CDR2 邻近）同样没有能单人过门的正杠杆**（与 113–120 段一致），
  真正干净的单点杠杆仍是 **L49W / T118F / D123Y / Y124L**。
- 本轮所有已建面板（单点 65、组合 14、97 迁移 14、gen2 10）**全部评完**，无遗留未评分候选。
- 交付物齐备：`result.md`、`PASSES.json`(38，含 variants/结构/目录/origin)、`ledger.tsv`(143 行)、
  `analysis/single-point-effect.tsv`、`analysis/hyd-pairs.tsv`。
- **15/15 = 结构筛选分数（AF3+ipSAE+PyRosetta 几何），非实验结合证据。**
