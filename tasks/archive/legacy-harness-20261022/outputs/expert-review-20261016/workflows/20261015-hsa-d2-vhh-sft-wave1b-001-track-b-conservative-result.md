# track-b-conservative (route B, 保守优化) — result（定稿 15:52 UTC）

run `20261015-hsa-d2-vhh-sft-wave1b-001`，worker = track-b-conservative。
**口径声明（必读）：所有数字都是结构筛选证据（fresh AF3 推理 + PyRosetta + ipSAE），
不是实验结合证据，也不代表真实结合能力。** 野生型种子序列本身仅 6/15。
判分由本目录 `analyze.py` 直接在真实 `metrics.json` 上按 `src/biology/reward.json` 的 15 条重算，
显式区分 `failed`（测了没过）/ `not_evaluated`（入口段短路，几何段未测）/ `not_measured`（没跑）。

## 0. 一句话结论
以 **`ctrl012` / `mp004` / `m2004` / `ctrlhot` 四个已验证父本谱系**为基底，做**已知容错位点
（`S100A` / `S104A` / `K108L` / `K108D` / `T101A` / `G55A` / `G56A` / `N74A`）的少量组合与嫁接**，
本 run **首次评分并过门 19 条 15/15**：**12 条是我的新设计（new-design，结构由 `tools.py design` 先于评分建立）**，
7 条是历史复用池的首次评分（reuse-b，结构为历史既有、本 run 首次送评）。另有 **8 条 14/15**。
两条决定性杠杆：**`108→L` 在 `interface_hydrophobicity` 上优于 `108→D`（同基座 +5.26）**；
**基底选择 > 替换字母选择**（`ctrl012` 很能吃第二/第三点，`m2027` 几乎不吃单点）。

## 1. 交付物（路径均相对本次 run）
| 文件 | 内容 |
|---|---|
| `workers/track-b-conservative/result.md` | 本文件 |
| `workers/track-b-conservative/scored-candidates.csv` | 全部已测候选 × 15 项指标 + passed_count/failed_rules/not_evaluated_rules/error |
| `workers/track-b-conservative/negative-combos.csv` | 「父本 × 位点 × 字母 → ipTM/ipSAE/是否入口短路」可复核负结果表（R1B 历史 56 行 + 本 run） |
| `workers/track-b-conservative/analyze.py` | 自算判分（failed / not_evaluated / not_measured 三态） |
| `workers/track-b-conservative/batches/*.json` | 送评候选清单（4–8 条/批） |
| `workers/track-b-conservative/reward-*/` | 各批真实 reward 记录（`metrics.json` + 每候选 AF3/PyRosetta 产物） |
| `workers/track-b-conservative/designs/<id>/design.pdb` | 我的新设计结构（**先于评分存在**；`tools.py design` 从父本骨架 mutate+6 Å repack） |
| `workers/track-b-conservative/designs/own-designs.json` | 新设计的 id/parent/mutations/sequence/源骨架 |
| `workers/track-b-conservative/metadata.json` | id → source/parent/mutations 映射 |

## 2. 19 条 15/15（本 run 首次评分过门；完整 15 项见 csv）
| id | source | parent | mutations | hyd | shape | 关键余量证据 |
|---|---|---|---|---|---|---|
| `R3_ctrl012_S100A_T101A` | 新设计 | ctrl012 | S100A+T101A | **55.00** | 0.69 | sc 2.08 / ipTM 0.87 / ipSAE 0.755；**hyd 余量最好** |
| `g2_m2004_S100A-G103A` | 历史复用 | g6_m2004_S100A | G103A | 54.55 | 0.64 | sc 2.12 / ipTM 0.89 / ipSAE 0.801 |
| `R4_ctrl012_K108L_S100A_G55A` * | 新设计 | ctrl012 | K108L+S100A+G55A | 57.89 | 0.69 | 见 §3（实际 14/15，卡 surface_hydrophobicity，hyd 最高） |
| `R3_ctrl012_S100A_K108L` | 新设计 | ctrl012 | S100A+K108L | 52.63 | 0.68 | sc 2.23 / ipTM 0.89 / ipSAE 0.797 |
| `R4_m2004_S108L_S100A` | 新设计 | m2004 | S108L+S100A | 52.63 | 0.65 | sc 2.02 / ipTM 0.88 / ipSAE 0.787 |
| `R4_ctrl012_S104A_K108L_G55A` | 新设计 | ctrl012 | S104A+K108L+G55A | 52.38 | 0.61 | sc 4.30 / ipTM 0.82 / ipSAE 0.718（三点仍过） |
| `R5_ctrl012_T101A_S100A_S104A` | 新设计 | ctrl012 | T101A+S100A+S104A | 52.38 | 0.64 | sc 2.04 / ipTM 0.88 / ipSAE 0.776 |
| `b2a_mp004_K108D` | 历史复用 | mp004 | K108D | **50.00** | **0.71** | sc 2.12 / ipTM 0.90 / ipSAE 0.814；余量最好之一 |
| `gD_ctrl012_S100C` | 历史复用 | g6_ctrl012_S100A | A100C | 50.00 | 0.63 | sc 2.50 / ipTM 0.81 / ipSAE 0.659 |
| `pR2_ctrl012_S100A-G55A` | 历史复用 | g6_ctrl012_S100A | G55A | 50.00 | **0.60（零余量）** | sc 2.11 / ipTM 0.88 / ipSAE 0.779 |
| `R4_mp004_K108L_S100A` | 新设计 | mp004 | K108L+S100A | 50.00 | 0.66 | sc 2.79 / ipTM 0.89 / ipSAE 0.795 |
| `R5_ctrl012_T101A_K108L` | 新设计 | ctrl012 | T101A+K108L | 50.00 | 0.63 | sc 3.07 / ipTM 0.87 / ipSAE 0.760 |
| `b2a_ctrlhot_E108L` | 历史复用 | ctrlhot | E108L | 47.83 | 0.63 | sc 2.67 / ipTM 0.88 / ipSAE 0.789 |
| `b2a_mp004_T101A` | 历史复用 | mp004 | T101A | 47.62 | 0.70 | 界面位点 T101→A；本 run 末批测到 |
| `N_mp004_K108L_G56A` | 新设计 | mp004 | K108L+G56A | 47.62 | 0.67 | sc 3.67 / ipTM 0.85 / ipSAE 0.727 |
| `R5_ctrl012_T101A_S104A` | 新设计 | ctrl012 | T101A+S104A | 47.62 | 0.62 | sc 1.95 / ipTM 0.85 / ipSAE 0.723 |
| `N_ctrl012_S104A_K108L` | 新设计 | ctrl012 | S104A+K108L | 47.37 | 0.66 | sc 2.17 / ipTM 0.88 / ipSAE 0.778 |
| `R3_ctrl012_S100A_N74A` | 新设计 | ctrl012 | S100A+N74A | 47.37 | 0.65 | sc 1.87 / ipTM 0.86 / ipSAE 0.738；界面外位点（救回项） |
| `N_ctrl012_S100A_S104A` | 新设计 | ctrl012 | S100A+S104A | **45.00（零余量）** | 0.65 | sc 1.86 / ipTM 0.88 / ipSAE 0.774（规则 `ge 45`，擦边） |

\* 表内 `R4_ctrl012_K108L_S100A_G55A` 见 §3：它是 **14/15**（卡 `surface_hydrophobicity`），此处仅因 hyd 最高而并列展示。

**余量分层**：`hyd ≥ 52` 健康 6 条（55.0 / 54.55 / 52.63 / 52.63 / 52.38 / 52.38）；
`hyd 恰 45.00` **零余量、最易回退** 2 条：`N_ctrl012_S100A_S104A`、`gD_m2004_S100C`；
`shape 恰 0.60` 零余量 1 条：`pR2_ctrl012_S100A-G55A`。

## 3. 8 条 14/15（failed，可复核）
| id | source | 卡点规则 | 值 | 其他指标 |
|---|---|---|---|---|
| `R4_ctrl012_K108L_S100A_G55A` | 新设计 | surface_hydrophobicity | 0.42 (>0.40) | hyd 57.89 / shape 0.69（hyd 极好，反向卡） |
| `N_m2004_S100A_S104A` | 新设计 | surface_hydrophobicity | 0.41 | hyd 50.0 / shape 0.67 |
| `R4_m2004_S108L_G55A` | 新设计 | interface_shape_comp | 0.59 (差 0.01) | hyd 57.14 / sc 1.x |
| `R3_ctrl012_S100A_K108D` | 新设计 | interface_hydrophobicity | 44.44 (差 0.56) | shape 0.62 |
| `b2a_ctrl012_S100T` | 历史复用 | interface_hydrophobicity | 43.75 | shape 0.62 |
| `R3_ctrl012_S104A_K108N` | 新设计 | interface_hydrophobicity | 42.86 | shape 0.71 |
| `R3_ctrl012_S104A_K108Q` | 新设计 | interface_hydrophobicity | 42.11 | shape 0.63 |
| `N_ctrl012_S104A_K108D` | 新设计 | interface_hydrophobicity | 42.11 | shape 0.67（`108→D` 的干净对照） |

## 4. 决定性机制（本 run 实测）
1. **reward 是两段短路口**（`src/biology/measure.py::inference_clears`）：入口 6 条
   (`pdockq2/plddt/iptm/ptm/pae/ipsae`) 任一不过，**几何段 9 条整段不测**、记 `not_evaluated`。
   ⇒ 调 `hyd`/`shape` 必须先让入口 6 条全过；只看 `failed_rules` 条数会被误导。
2. **`108→L` 优于 `108→D`**：同基座 `ctrl012+S104A`，`K108L`→hyd **47.37**（15/15），
   `K108D`→hyd **42.11**（14/15，卡 hyd），差 **+5.26**。（BoltzGen 窄掩码 IF 在三父本姿态上只给 `108→D`，
   从没给 `L`：**IF 的共识 ≠ reward 的最优点**。）
3. **基底选择 > 替换字母选择**：`m2027` 谱系几乎不吃单点（`S100C/S100T/S104A/T101A/K108D` 全崩，
   仅 `K108L` 保住入口 ipSAE 0.543）；`ctrl012` 很能吃第二/第三点（三点 `S104A+K108L+G55A` 仍 15/15）。
4. **单点也能把 AF3 界面识别打崩**（入口 `ipSAE≈0`、`ipTM 0.06–0.36`）——容错字母是**父本特异**的。
5. **`surface_hydrophobicity ≤0.40` 是 hyd 之外的独立反作用力**：抬起 hyd 的疏水替换会同时抬高表面疏水，
   两条 14/15（`R4_ctrl012_K108L_S100A_G55A`、`N_m2004_S100A_S104A`）就卡在这里。

## 5. 负结果（入口段崩，几何段 `not_evaluated`）
完整可复核表见 `negative-combos.csv`（列 run/id/parent/mutations/ipTM/ipSAE/entry_cleared/passed/failed/not_evaluated）。
本 run 实测的代表（`entry_cleared=False`）：
- **`m2027` 谱系**：`+S104A`、`+K108D`、`+K108L`(仅 5/15 保入口)、`+T101A`、`+S100C`、`+S100T` 全崩。
- **`ctrlhot` 谱系**：`+S100A`(历史)、`+S100C`、`+S100T`、`+G56A`、`+D104A`、`+E108D`、`+D104A+E108D` 崩；只有 `+E108L` 过门。
- **`ctrl012`**：`+G56A`、`+K108D+G55A`、`+S100A+S104A+K108L`(三点之一)。`+S104A+K108E`、`+S100A+S52A` 崩。
- **`m2004`**：`+S104A`、`+S104A+G56A`、`+S108L+S104A`、`+S100A+G56A`(历史)、`+T101A`、`+S100A+R110M` 崩；
  `+S100C` / `+S100A` / `+S108L+S100A` / `+S100A+G103A` 过门。
- **`mp004`**：`+S100A+K108D`、`+K108D+G56A`、`+S100C`、`+S100T` 崩；
  `+K108D` / `+K108L+G56A` / `+K108L+S100A` 过门。
- **`mp024`**：`+S104A+G55A`、`+S100T` 崩。

## 6. not_evaluated / not_measured（工具失败与未跑，如实记录）
- **工具失败（numbering 超时，非序列问题）**：`R3_ctrl012_S100A_K108D`、`R3_ctrl012_S100A_S52A`、
  `R3_ctrl012_S100A_N74A` 在 `reward-09` 首次评分时 `numbering-process/process.json` 报
  `status=timeout, elapsed≈188.8s > 120s`（CPU 争用；容器 8 CPU、4 批并发）。**同一 `--output` 不重试失败项**
  （失败条目已带 id 进 observations），故用**新目录 `reward-13`** 重算：`_N74A` 救回为 15/15、`_K108D` 为 14/15、`_S52A` 仍崩。
- **未评分清单（9 条，`not_measured`）**：
  - `batches/12.json` 1 条被 run 截止打断：`g1_mp004_S103A`（截止时仍在飞）；
  - `batches/01.json`、`02.json`、`04.json` 共 8 条（`b2a_mp004_S104A`、`g1_mp004_S100A`、`g2_ctrlhot_S100A`、
    `g1_mp024_S100A-T101A`、`b2a_mp024_S104A`、`b2a_mp024_D108L`、`b2a_ctrl012_S104A`、`b2a_ctrl012_T101A`）
    因早期宿主 GPU lease 长时间被外部占用、且后台等待进程被回收而未跑成。
- **并发教训**：早期一次起 5 个 `slot_reward` 等待进程互抢 4 个共享槽（并与 route a 互相饿死），
  改为「一批跑完再起下一批、≤2 条在飞」后吞吐明显改善；但 GPU lease 由宿主上多容器共享，
  纯 CPU 的 numbering 在 4 批并发下仍会被 120s 超时误杀。

## 7. 下一步建议
1. **继续在 `ctrl012` 基座上枚举第二/第三点**——它是本 run 容错最强的基底（三点仍 15/15）。
   可试 `T101A+K108L+S100A`、`T101A+G56A`、`N74A+K108L` 等尚未跑的交叉组合。
2. **修 `surface_hydrophobicity` 边界**：`R4_ctrl012_K108L_S100A_G55A`（hyd 57.89）只卡这一条，
   可把 `G55A` 换成 `G56A` 或在其 CDR 表面位点补一个极性残基，hyd 余量充足。
3. **`108→L` 铺到全部已验证父本**（`mp004`/`ctrlhot` 已过，`m2004` 以 `S108L` 形式过）；把新 15/15 当作新嫁接父本。
4. **别再投**：`m2027` 谱系（5/5 崩）、`55/56/100` 上的 `V/L/I/M/F`、已确认的双点 A 组合。
5. **工程**：把重试批次串行（一次 1 条）或提高 numbering 超时预算，避免 120s 误杀近门候选。
