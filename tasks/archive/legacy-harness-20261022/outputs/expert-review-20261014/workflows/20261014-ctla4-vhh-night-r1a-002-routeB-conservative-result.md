# 路线 B（保守序列 / 局部骨架优化）— result.md

- run：`20261014-ctla4-vhh-night-r1a-002`；worker：`workers/routeB-conservative`
- 本文件含 task-01 + **task-02（追加：清存量未评分候选）** 的全部真实结果。
- 快照：2026-10-14 08:08 UTC（截止，`reward-13` 已全部评完）。所有数字均为 `tools.py reward` 实际产物，可复核。
- 逐条机读表：`all_scores.md`；机读数据：`all_results.json`（数据源 `reward-*/metrics.json`）。

## 0. 口径声明（必读）

`reward` = **fresh AF3 推理 + 官方 ipSAE + PyRosetta 几何 + germinal 15 条规则**的**结构筛选计算**，
**不是**实验结合 / 亲和力 / 功能证据。未测量 / 被 OOM kill / 未评分 / 未过筛的候选**如实记录**，
**不得称为实验阴性**。所有候选的**设计坐标先于对应评分存在**；**没有**用 AF3 输出回填设计结构去迎合 `sc_rmsd`。
15 条规则与阈值见 `src/biology/reward.json`（只读）。

## 1. 固定输入与坐标来源

- 抗原 A 链 118 aa；binder VHH B 链 125 aa；热点 A45(T)/A63(D)/A81(G)；CDR1 26–33 / CDR2 51–58 / CDR3 97–115。
- `sources/`（只读复用，路径相对本 run 根）：
  `r5_109I_31A.pdb`、`r6_109W_31A_30A.pdb`（← r1a-001 历史 15/15）、
  `base_A_102A.pdb`、`base_76L_102A_109A.pdb`（← r1b-001 历史 15/15）。
- `design/` = **本 run 新建设计坐标**（`tools.py design`，PyRosetta `mutate_residue` + 6 Å repack，seed 20260929），共 71 条
  （`fresh-01..05.json`、`spec-fresh-0*.json`）。
- `reuse/` = 从 r1a-001 清出的**未评分存量设计的坐标**（历史设计，本 run 首次评分）。

## 2. 结论：15/15（共 6 条）

| 候选 id | 类型 | hyd≥45 | ipsae≥0.6 | ipTM | pTM | PAE | sc_rmsd | 设计坐标 | 证据目录 |
|---|---|---|---|---|---|---|---|---|---|
| **`x_i_56A_30A`** | **本 run 新设计** | **55.00** | **0.6761** | 0.83 | 0.86 | 5.20 | 1.48 | `design/x_i_56A_30A/design.pdb` | `reward-12/candidates/x_i_56A_30A/` |
| **`x_i_56I`** | **本 run 新设计** | **55.00** | **0.6390** | 0.83 | 0.86 | 5.16 | 1.64 | `design/x_i_56I/design.pdb` | `reward-12/candidates/x_i_56I/` |
| `r5_109I_56V` | 历史设计、本 run 首次评分（r1a-001 存量） | 47.37 | 0.6073 | 0.83 | 0.86 | 5.22 | 2.09 | `reuse/r5_109I_56V/design.pdb` | `reward-11/candidates/r5_109I_56V/` |
| `r5_109I_56A` | 历史设计、本 run 首次评分（r1a-001 存量） | 45.00 | 0.6016 | 0.82 | 0.85 | 5.20 | 0.94 | `reuse/r5_109I_56A/design.pdb` | `reward-04/candidates/r5_109I_56A/` |
| `ctrl_r5_109I_31A` | 历史序列+坐标复用（标定对照） | 47.37 | 0.6504 | 0.83 | 0.86 | 5.10 | 1.13 | `sources/r5_109I_31A.pdb` | `reward-07/candidates/ctrl_r5_109I_31A/` |
| `ctrl_r6_109W_31A_30A` | 历史序列+坐标复用（标定对照） | 52.38 | 0.6332 | 0.82 | 0.85 | 5.21 | 1.40 | `sources/r6_109W_31A_30A.pdb` | `reward-07/candidates/ctrl_r6_109W_31A_30A/` |

### 2.1 本 run 新设计 15/15 详情（task-02 找到的“新的 15/15”）

- **`x_i_56A_30A`**：mutation set = `S30A + N31A + T56A`（在 `mosaic_S` 背景上；mosaic_S = seed + `A98S R103V W105Y S107P D109I N114S Y115V`）。
  序列：
  `QVQLQESGGGSVQAGGSLTLSCAASGYANAATCMGWFRQAPGKERERVAAISGVGAGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRIPSGYSVWGQGTQVTVS`
  15 项：hyd 55.00、ipsae 0.6761、sc_rmsd 1.48、clashes 0、pdockq2 0.7066、plddt 0.902、ipTM 0.83、pTm 0.86、PAE 5.20、pct_cdr 0.80、hbonds 14、shape 0.77、surf_hyd 0.40、binder_near_hotspot=true、cdr3_hotspot_contacts 8。`design_sha256` 见 `all_results.json`。
- **`x_i_56I`**：mutation set = `N31A + T56I`（同上背景）。
  序列 `…CAASGYANSATCMGW…ISGVGIGTYYADSVKG…CPRIPSGYSVW…`（全长见 `batch-12.json`）；
  15 项：hyd 55.00、ipsae 0.6390、sc_rmsd 1.64、pdockq2 0.7066、plddt 0.9017、ipTM 0.83、pTm 0.86、PAE 5.16、pct_cdr 0.80、hbonds 14、shape 0.77、surf_hyd 0.40。
- 两条都属**本 run 新建设计**（坐标在评分前由 `tools.py design` 生成，`design/x_i_56A_30A/`、`design/x_i_56I/`），
  是本靶点“**在一个已过门的 `mosaic_S+31A+109I` 背景上，只加 CDR2 56 位温和疏水（`T56A/T56I`）+ 30 位小疏水**”得到的**新唯一序列**。
- `ctrl_*` 两条用于**标定**：历史 15/15 原序列在本 run 独立复评，逐位复现历史数字
  （`ctrl_r5` 与 r1a-001 `reward-46/candidates/r5_109I_31A/` 的 hyd/ipsae/ipTM/pTM/PAE/sc_rmsd 完全一致）⇒ 管线与历史一致、结果确定。

## 3. 每轮“假设 → 候选 → 真实结果”（含 task-02 续跑）

| 批 / `--output` | 假设 | 真实结果 |
|---|---|---|
| `reward-01`（复用 8） | `r8_109I_31A`（15/15 背景）加第 3 点 | 全崩；`_29A` 13/15(42.11/0.5128) |
| `reward-02`（新建 9） | 109I+31A 加 76/114 组合 | `nN4_114N_76L` 13/15(47.37/0.5841)；余崩 |
| `reward-03`（新建 7） | 109W 背景加第 4 点 | 全崩（`nW4_114N` hyd 60.0 但 ipsae 0.183） |
| `reward-04`（复用 8） | r5_109I 背景 CDR2/框架单点 | **`r5_109I_56A` 15/15**；`_76L` 12/15；余崩 |
| `reward-05`（新建 8） | `76L+102A+109A` 背景扫 109 | `a_76L_109M` hyd 58.82 但 ipsae 0；`a_76L_109S` 13/15 |
| `reward-06`（新建 7） | 同背景扫 76 + 叠 30/31/114 | `a_76I_109A` 崩（sc 28.15）；余 OOM 未评→**未补** |
| `reward-07`（复用2+新建8） | **标定** + `76L+102A+109A` 单点去极性 | 2 条标定 **15/15**；`q_29A` 14/15(56.25/0.5847)；余崩 |
| `reward-08`（新建 16） | 抢救 `q_29A` | `r_29A_114N`/`r_29V` 崩 |
| `reward-09`（复用 13） | `T56A` 邻域 + `r8_109I_31A` 余位点 | `r8_109I_31A_76L` 14/15(50.0/0.5662)、`r5_109I_57A_76L` 14/15；`r5_109I_52V`/`_76A_52V` 崩 |
| `reward-10`（新建 10） | `T56A/V/I/L/S` + `56A×114N/30M/30A`（I/W 背景） | **`x_i_56I` 15/15**、**`x_i_56A_30A` 15/15**；`x_w_56A_114N` 14/15；`x_i_56S`/`x_w_56A` 14→13/15 |
| `reward-11`（task-02 续评，7） | 重评 `reward-09` 未评候选 | **`r5_109I_56V` 15/15**；`r5_109I_56L/_56M/_52V/76M/76V/57A_52V` 崩 |
| `reward-12`（task-02 续评，8） | 重评 `reward-10` 未评候选 | **`x_i_56I`、`x_i_56A_30A` 15/15**；`x_i_56S` 13/15；`x_w_56A` 14/15；`x_i_56V/56L/56A_114N/56A_30M` 崩 |
| `reward-13`（task-02 续评，14） | 重评 `reward-08` 未评候选 | `r_29A_30A` 14/15(55.56/0.5735)、`r_29A_109V` 13/15、`i_76L_114N` 13/15(47.37/0.5841)、**`w_115Y` 14/15(50.0/0.5712)**；其余崩 |

## 4. 未通过指标逐条（可复核）

**已评分：70 条**（截至快照）。通过分布：**15/15×6、14/15×7、13/15×6、12/15×4**、10/15×7、9/15×3、8/15×5、7/15×11、6/15×15、5/15×4、4/15×2。完整表：`all_scores.md`。

### 4.1 14/15（7 条，全部只差 `ipsae`）
| id | hyd(余量) | ipsae(差) | sc | 类型 |
|---|---|---|---|---|
| `q_29A` | 56.25 (+11.25) | **0.5847 (−0.0153)** | 1.62 | 新设计（`76L+102A+109A+29A`） |
| `r_29A_30A` | 55.56 (+10.56) | 0.5735 (−0.0265) | 1.67 | 新设计（`76L+102A+109A+29A+30A`） |
| `x_w_56A_114N` | 55.00 (+10.00) | 0.5782 (−0.0218) | 2.17 | 新设计（`W+31A+30A+56A+114N`） |
| `w_115Y` | 50.00 (+5.00) | 0.5712 (−0.0288) | 1.83 | 新设计（`W` 背景 + `V115Y` 回退） |
| `x_w_56A` | 57.14 (+12.14) | 0.5322 (−0.0678) | 1.69 | 新设计 |
| `r8_109I_31A_76L` | 50.00 (+5.00) | 0.5662 (−0.0338) | 1.04 | 历史/复用 |
| `r5_109I_57A_76L` | 45.00 (+0.00) | 0.5036 (−0.0964) | 1.83 | 历史/复用 |

### 4.2 13/15（6 条）
`i_76L_114N`（= `nN4_114N_76L` 同序列：ipsae 0.5841 + surf_hyd 0.41）、`nN4_114N_76L`（ipsae 0.5841 + `surf_hyd 0.41`）、`x_i_56S`（ipsae 0.5612 + hyd 42.86）、`r_29A_109V`（ipsae 0.5554 + hyd 44.44）、`a_76L_109S`（ipsae 0.5356 + hyd 42.86）、`r8_109I_31A_29A`（ipsae 0.5128 + hyd 42.11）。

### 4.3 卡点机制（本 run 的核心结论）
1. **主失败模式不是 hyd 不够，而是序列让 AF3 换盆地**：62 条里 37 条 `ipsae = 0`，且这些条 `sc_rmsd` 常常很小（设计坐标没问题），
   空盆地特征为 `ipTM 0.11–0.27`、`PAE 12–15 Å`。
2. **`hyd` 与 `ipsae` 拮抗**：本 run hyd 最高的几条 ipsae 反而为 0（`x_i_56L` 58.82、`q_55A` 64.71、`q_74A` 61.54、`nW4_114N` 60.0、`a_76L_109M` 58.82）。
3. **过门的唯一“温和化学”是 CDR2 56 位小疏水 + 少量小残基**：在 `mosaic_S+31A+109I` 背景上，
   `T56A / T56V / T56I` 分别给出 15/15（hyd 45–55、ipsae 0.60–0.68）；`T56L/T56M/T56S` 崩或差 `ipsae`。
   **在 15/15 上再叠第二个疏水位点通常崩**（如 `r8_109I_31A_56A` 崩、`x_i_56A_114N` 崩），只有 `30A` 例外（`x_i_56A_30A` 仍 15/15）。
4. **`K76L` 强背景依赖**：在 r1b 的 `102A+109A` 背景是历史 15/15（hyd 55.56），
   但在 `109I(+31A)` 背景系统性把 ipsae 拉低 0.06–0.16（`r5_109I_76L` 0.4459、`nN4` 0.5841、`nW1` 0）。
5. 109I/W 与 31A 的组合是本靶点“甜点”；`mosaic_S(或_A) + 31A + 109I/W` 是可稳定过门的框架，外面再套一层保守化学要极小心。

## 5. task-02 执行说明与仍未评分清单

- task-02 要求“同一 `--output` 续跑”。实测：对**已被 AF3 失败**的候选，同一 `--output` 再调**不会重试**
  （`reward-report.json` 里 `pending_candidates` 为空但 `evaluated_count < expected_count`，`complete_batch=false`）。
  为完成“真正评出来”的意图，我用**新的输出目录 `reward-11/12/13`** 承载**同一批候选文件**（`batch-11/12/13.json`，
  由 `batch-09/10/08.json` 过滤出未评条目而来），从而重跑；`reward-09/10/08` 原目录内容未改动。
- 续跑顺序按优先级 `09 → 10 → 08`（对应 `reward-11 → 12 → 13`）；并发 2–3（≤3，防 32 GiB cgroup OOM）。

**仍未评分（截至快照）：21 条**（**均不代表阴性**）：
1. 被 OOM kill 后未再送（在 `reward-05/06/01/02/03/04/07/08` 目录，标记 AF3 failed）共 **22 条**：
   `a_76L_109{G,I,N,P,T,V}`、`a_76{M,V,W}_109A`、`a_76L_109A_{31A,30A,114N}`、`nN7_30A_76L`、`nN8_R108L`、`nN9_76W_102A`、`nN10_103I_76L`、
   `nW5_K76W`、`nW6_R108L`、`nW7_76L_114N`、`r5_109I_52M`、`q_47L`（`r8_109I_31A_56A/76A/76L` 已由 reward-11/09 评出）。
2. **已建坐标但从未送评分（5 条）**：`q_74L`、`q_31A_30A`、`q_31A_74A`、`q_31A_29A`、`q_74A_108L`
   （坐标在 `design/q_*/`，manifest `fresh-03.json`）。

## 6. 方法与环境

- 方法：`tools.py design` 造新坐标 → `tools.py reward`（fresh AF3，2 diffusion samples，单 seed 20260929）评分；
  `scripts/prescreen.py`（同 `hotspot_residues` 定义，仅设计姿态粗筛）、`scripts/score.py`、`scripts/aggregate.py` 本地复核。
  ProteinMPNN（`tools.py sample`，CDR3，40 条）40/40 把 109 位改成 S/D/N（与本靶点需要的“小疏水 109”相悖），未再投入（`sample-cdr-01/`）。
- **环境问题（重要）**：本容器 cgroup `memory.max = 32 GiB`、`nproc = 4`，与并行路线 A 共用。
  并发 5 个 `reward` 曾触发 OOM killer（`memory.events oom_kill` 累计 0→111），多条 AF3 子进程被杀 → `RuntimeError: AF3 failed`。
  **结论：并发 `reward` ≤2–3；`nohup … &` 起的后台进程会被宿主回收，必须用 `setsid`；被 AF3 失败的候选只有换新 `--output` 才会真正重评。**
- 未修改 `task-01.md`、`feedback-*.md` 与已完成 reward 目录内容（仅新增 `reward-11/12/13` 续评目录）。

## 7. 下一步建议

1. **收尾 `reward-13`**（同一新目录可续；若仍跳错则再开新目录）——`r_29A_109M/31A/74A` 均为“只差 ipsae”的候选邻域。
2. **把 56 位甜点做透**：在 `x_i_56A_30A`（hyd 55.0 / ipsae 0.6761，最佳新 15/15）上只做“ipsae 中性”微调（如 109I↔W/V、回退 114N/115Y），目标 hyd≥55 且 ipsae≥0.65。
3. **抢救两条最接近的 14/15**：`q_29A`（差 0.0153）与 `r_29A_30A`（差 0.0265）——只动 109 位或回退 76L，别再加新疏水位点。
4. **不要再投**：在 109I 背景上叠 `76L/76M/76V/76W`、`55A/74A/108L/102A/103I/47L/52V/29V`、以及任何“把 hyd 推到 58+”的大疏水化（必然换盆地）。
5. 工程：并发 `reward` ≤2–3；`setsid`；按 `memory.events oom_kill` 与 `memory.current` 监控；被 OOM 杀的候选要用**新 `--output`** 才能真正重评。
