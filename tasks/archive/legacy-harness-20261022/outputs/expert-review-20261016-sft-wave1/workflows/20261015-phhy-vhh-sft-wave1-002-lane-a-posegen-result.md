# 路线 A（姿态锚定生成式 CDR 重设计）结果 — PHYH / 2A1X
run `20261015-phhy-vhh-sft-wave1-002`，lane `workers/lane-a-posegen/`（本文件所在目录）
时间窗 2026-10-15 12:07Z–14:05Z（UTC）。所有路径相对 run 根。

## 0. 一句话结论

**真实送评 124 条候选（全部走 `tools.py reward`，无代理值），4 条 15/15，另有 4 条只差 1 条规则。**
原始 de novo 生成式（BoltzGen 姿态锚定 spec + IgGM 直接设计）在本靶点**全灭**——失败点是 stage I 的
`external_iptm / external_ptm / external_pae / ipsae / pdockq2`，**不是** `sc_rmsd`；
能把候选顶过门的路径是"**在 AF3 可复现的姿态上放一条会被 AF3 对到热点的序列**"（详见 §3）。

**14 项规则算在 relax 后的 AF3 预测上，只有 `sc_rmsd` 用设计结构**。本 lane 的所有评分都是
**结构筛选分数，不是实验结合证据**；`seed` 的 SPR kd 6.48/9.19 nM 是外部证据，与本 lane 的 15 项数值无关。
本 lane **没有**把任何候选的 AF3 预测回填成该候选自己的设计结构（唯一涉及 AF3 姿态的是 §4.3 的 `itg33-*`，
其设计结构来自**父代**候选的 AF3 预测，见那里的显著标注）。

## 1. 送评总量与分层结果

`reward-summary.tsv` 是 124 行 × 15 项的全量表；每条的逐项判定在 `reward-*/reward-report.json` 的 `checks`。

| 来源 | 已评条数 | 15/15 | ipTM 中位 [min,max] | ipsae 中位 | `sc_rmsd`=NA 条数 |
|---|---|---|---|---|---|
| **BoltzGen 姿态锚定 spec（原始生成）** | 28 | 0 | 0.165 [0.10, 0.28] | 0.000 | 28 |
| **IgGM 直接 CDR 重设计（原始生成）** | 21 | 0 | 0.220 [0.16, 0.81] | 0.000 | 20 |
| 种子姿态 + 生成式 CDR repack（`rep-graft-*`） | 10 | 0 | 0.150 [0.12, 0.32] | 0.000 | 10 |
| 姿态锚定 CDR 重设计 iter3（025 姿态 + 生成式 CDR3） | 19 | 0 | 0.320 [0.09, 0.81] | 0.006 | 18 |
| 姿态锚定 CDR 重设计 iter5/7（父代 AF3 姿态 + 子代 CDR 重设计） | 30 | **3** | 0.285 [0.10, 0.86] | 0.000 | 26 |
| 姿态锚定 CDR 重设计 iter4/8（IgGM cdr23 族） | 8 | 0 | 0.710 [0.18, 0.79] | 0.470 | 7 |
| 姿态锚定 CDR 重设计 iter6（025 姿态 + 新生成式 CDR3） | 7 | **1** | 0.160 [0.12, 0.86] | 0.000 | 6 |
| 其它 | 1 | 0 | 0.130 | 0.000 | 1 |
| **合计** | **124** | **4** | — | — | 96 |

失败规则数分布（119 条未过）：6 条失败 ×71、5 条 ×34、4 条 ×6、3 条 ×2、2 条 ×2、1 条 ×4；
另有 1 条 `status=incomplete`（`q025w3-gen3-13`，AF3/几何未跑完，非评分失败）。

### 为什么大量 `sc_rmsd` 是 `NA`

`sc_rmsd`／`clashes`／界面几何（`binder_near_hotspot`、`cdr3_hotspot_contacts`、`percent_interface_cdr`、
`interface_shape_comp`、`interface_hbonds`、`surface_hydrophobicity`、`interface_hydrophobicity`）走 **stage G**，
只有在 stage I（AF3 置信度）没被短路时才算；stage I 失败即 `short_circuited: "stage_i"`，
这些项记为 `not_evaluated / "short_circuit"`，在 `reward-report.json` 里就是 `NA`。
**这不是工具失败，也不是缺数据**：AF3 明确判定该 binder 没对接到 A:126/128/156，后面的几何没有意义。
（`sc_rmsd` 本身在所有 124 条里都没有报错，只有"未评估"或"已评估"两种。）

## 2. 路线 A 原始生成的完整证据（这是"de novo 姿态全灭"的可复核部分）

### 2.1 BoltzGen `nanobody-anything` + 种子姿态锚定 spec，4 shard × 48

- 12:07:06Z 起 4 shard 并行（GPU 1/4/6/7），各 `--num_designs 48 --budget 48 --devices 1 --num_workers 0 --steps design inverse_folding`，
  17.9–18.8 分钟跑完（`gen-shard{1..4}/step.json` 里有完整 argv 与 elapsed）。
- spec（`spec_phhy.yaml`）：A 链实体 `binding_types: 126,128,156`；B 链 scaffold 里 `design` 与
  `structure_groups(visibility 0)` 只覆盖 `26..33,51..58,97..112`（框架锁定）。**生成时姿态是锚死的**。
- 产出 192 条 CIF，转 PDB 去 0 占位侧链后去重 **191 条设计**（`designs_pdb/`、`candidates_designs.json`）。
- **已评 28 条全部 stage-I 短路**：`ipTM 0.10–0.28`（中位 0.165）、`ipsae 0.000–0.014`、`ptm 0.65–0.82`、
  `pae 13.0–16.3`、`plddt 0.65–0.82`；典型 = `gen-shard2_spec_phhy_25`（ipTM 0.19 / PAE 14.03 / ipsae 0.0 / plddt 0.813）。
  代表性条目：`gen-shard1_spec_phhy_44` 0.28、`gen-shard3_spec_phhy_40` 0.10、`gen-shard4_spec_phhy_38` 0.19。
- 与 r1b 完全一致（r1b 6 条 4–6/15，典型 `gen-shard1_spec_phhy_43` ipTM 0.16 / PAE 15.87 / ipsae 0.0）。

### 2.2 IgGM CDR 重设计（`--epitope 126 128 156`，11 批共 146 条设计）

- `iggm-cdr{1,2,3,12,123,23}`、`iggmw2-cdr{1,2,3,12}`、`iggmw2-on23-cdr{2,3,23}`；每条 6–24 samples，单批 3–4 分钟
  （`iggm*/step.json`、`iggm-*/pdbs/*.pdb`）。
- **工具行为（重要）**：`cdr123`（三段全 mask）输入时 IgGM **原样返回输入序列**，等于没有重设计；
  只有 `cdr3` / `cdr23` / `cdr2` mask 真正改环。`iggm-cdr123-*`（24 条）因此是"种子序列 + IgGM 姿态"，
  已从迭代池剔除（`iggm-cdr123-cdr123_22` 实测 ipTM 0.40 印证它不比种子好）。
- **已评 21 条**：`ipTM 0.16–0.81`（中位 0.22），`ipsae` 中位 0.000。**最好的一条是 `iggm-cdr23-cdr23_11`（§4.1）**，
  它是本 lane 唯一"原始生成即热点对接"的序列。
- IgGM 输出的 binder 链是 **N/CA/C trace**：`iggm_fix.py` 只做 H→B 改名/A 链置前，并按 CA/C/N(i+1) 平面补 1.23 Å 肽羰基 O
  （123 个/条）；**不加侧链、不移动任何 IgGM 坐标**。因此 IgGM 候选的 `sc_rmsd` 只比较主链原子（已如实标注）。

### 2.3 为什么原始生成全灭（机制，不是"筛得少"）

- `sc_rmsd` 之外的 14 项都算在 **AF3 复算并 relax 后的预测**上，所以"生成时锚定输入姿态"只保证生成器自己坐标系内的姿态，
  不保证 AF3 会把同一条序列放到同一个地方。
- 对照（同一 reward 协议，r1b 实测）：**种子本身** `main-seed-raw` = `sc_rmsd 52.58 / ipTM 0.40 / ipsae 0.0`；
  本 lane 用种子姿态 + 生成式 CDR 的 10 条 repack 也全是 `ipTM 0.12–0.32`。
- 本 run 新增的关键发现（§3）：**种子姿态坐标本身没问题**——它与 r1a/r1b 的 `design-all-t01-s17__mpnn-025` 设计姿态
  **逐原子相同**（A/B 链 CA RMSD 均 0.00 vs `targets/phhy/seed-complex.pdb`）；**是种子的序列** AF3 折不回这个姿态。
  换一条"AF3 会折到这个姿态"的序列（025 那条 ProteinMPNN 全链重采样序列），同一个姿态就能 `sc_rmsd 3.4 / ipTM 0.76` 过门。

## 3. 有效的口径：可复现姿态 + 会被 AF3 对到热点的序列

过门的 4 条 15/15 全部满足：**设计结构 = 一个真实存在的设计姿态（非 AF3 回填）**，且**序列会被 AF3 对到 A:126/128/156**。
其中 `sc_rmsd` 3.25–3.99 说明该姿态对这条序列确实可复现。

### 3.1 四条 15/15 记录（3 条互异设计 + 1 条重复测量）

| id | reward 目录 | 结构来源（生成式哪一步） | sc_rmsd | ipTM | ipsae | PAE | hbonds |
|---|---|---|---|---|---|---|---|
| `q025-parent-surf` | `reward-iter3-3` | **025 设计姿态本身**（r1a `sample all-t01-s17` → r1b `designs/design-all-t01-s17__mpnn-025/design.pdb`，与本 run `seed-complex.pdb` 坐标相同）+ PyRosetta 固定骨架 repack（框架表面 Ser×6） | 3.39 | 0.76 | 0.607 | 6.71 | 7 |
| `q025-combo14-control` | `reward-iter3-1` | 同上姿态；序列 = r1b 已知 15/15 `main-combo-025-combo-14`（**历史复用，控制组**） | 3.25 | 0.86 | 0.754 | 5.59 | 9 |
| `itg33-e-G103P` | `reward-iter5-1` | **父代候选 `q025w3-gen3-3` 的 AF3 预测复合物**（`scaffolds/gen3-3-af3.pdb`）+ 子代 CDR3 重设计（G103P） | 3.99 | 0.82 | 0.685 | 6.49 | 5 |
| `q025w4-p-combo14` | `reward-iter6-2` | 与 `q025-combo14-control` **同序列**、同姿态的重复测量 | 3.25 | 0.86 | 0.754 | 5.59 | 9 |

→ `q025w4-p-combo14` 与 `q025-combo14-control` **15 项逐位相同**：这是评分管线**确定性**的独立确认，
不计为新设计。**本 lane 的新设计 15/15 是 2 条**：`q025-parent-surf`、`itg33-e-G103P`。

完整 15 项（其余见 `reward-summary.tsv`）：

- `q025-parent-surf`：sc_rmsd 3.39 / clashes 0 / pdockq2 0.30 / pLDDT 0.84 / ipTM 0.76 / pTM 0.86 / PAE 6.71 /
  ipsae 0.607 / binder_near_hotspot true / cdr3_hotspot_contacts 4 / percent_interface_cdr 0.867 /
  interface_shape_comp 0.64 / interface_hbonds 7 / surface_hydrophobicity 0.32 / interface_hydrophobicity 53.33
- `itg33-e-G103P`：3.99 / 0 / 0.40 / 0.83 / 0.82 / 0.88 / 6.49 / 0.685 / true / 5 / 0.846 / 0.69 / 5 / 0.33 / 69.23
- `q025-combo14-control`：3.25 / 0 / 0.728 / 0.899 / 0.86 / 0.90 / 5.59 / 0.754 / true / 4 / 0.833 / 0.62 / 9 / 0.34 / 55.56

### 3.2 生成式 CDR 序列（本 run 新产出，可直接复用）

- **IgGM CDR3**（`candidates_iggm.json` 的 `sequence[96:112]`，60+ 条互异），例如
  `QQIDRGSSYDLATYGY`（→ 15/15 `itg33-e-G103P`）、`QQIRRGASYDTATFGY`（→ 14/15 `q025-gen3-2`）、
  `HLQDPGPAYDLATYGY`、`NLQDPTSTYDLATYDY`。
- **IgGM CDR2+CDR3**（`cdr23` mask），例如 `iggm-cdr23-cdr23_11` 的 CDR2 `VSWSGGRN` + CDR3 `QRQSRPTEVDAATYNY`
  —— 序列本身就能让 AF3 把 binder 对到热点（ipTM 0.81），是本 lane 最有价值的生成产物。
- **BoltzGen CDR1/2/3**：`candidates_designs.json` 191 条（本靶点全部未过 stage I，序列可作多样性池，但单用无效）。

## 4. 姿态锚定 CDR 重设计的逐条真实结果

### 4.1 原始生成里唯一"热点对接"的序列

`iggm-cdr23-cdr23_11`（`reward-mix-b3`，IgGM `cdr23` mask，设计结构 = IgGM 自己共设计的复合物，**不是 AF3 预测**）：
`sc_rmsd 46.41(fail) / clashes 0 / pdockq2 0.269 / pLDDT 0.826 / ipTM 0.81 / pTM 0.88 / PAE 7.37 / ipsae 0.701 /
binder_near_hotspot true / cdr3_hotspot_contacts 5 / percent_interface_cdr 0.509 / shape_comp 0.69 / hbonds 26 /
surface_hydrophobicity 0.40 / interface_hydrophobicity 49.06` → **14/15，只差 `sc_rmsd`**。
原因：IgGM 共设计的姿态取向与 AF3 复算姿态不同（同一条序列 AF3 能对到热点，只是坐标系不同），**序列是对的**。

### 4.2 只差 1 条规则的 4 条（卡点）

| id | reward 目录 | sc_rmsd | ipTM | ipsae | 唯一失败规则 | 实测 / 阈值 |
|---|---|---|---|---|---|---|
| `iggm-cdr23-cdr23_11` | `reward-mix-b3` | 46.41 | 0.81 | 0.701 | `sc_rmsd` | 46.41 / <6 |
| `q025w3-gen3-3` | `reward-iter3-2` | 8.13 | 0.81 | 0.630 | `sc_rmsd` | 8.13 / <6（其余 14 项全过，含 hbonds 12、shape_comp 0.67） |
| `q025-gen3-2` | `reward-iter3-1` | 4.13 | 0.75 | 0.627 | `interface_hbonds` | 2.0 / ≥3 |
| `it23-11-surf6-N111F` | `reward-iter4` | 4.80 | 0.79 | 0.653 | `surface_hydrophobicity` | 0.41 / ≤0.40 |

另有 2 条 13/15：`itg33-c-Y111F`（ipTM 0.75 / ipsae 0.513，差 `pdockq2`+`ipsae`）、
`q2-hb-L103S`（ipTM 0.73 / ipsae 0.538，差 `external_iptm`+`ipsae`）。

### 4.3 `itg33-*` / `it23-*` / `q2-hb-*` 的结构来源（显著标注）

- 这些候选的**设计结构 = 子代序列在"父代候选的 AF3 预测复合物"上的 PyRosetta 固定骨架 repack**
  （`tools.py design --source scaffolds/<parent>-af3.pdb --sequence <子代新序列>`）。
- 因此它们**不是**"某候选自己的 AF3 预测被回填成该候选的设计结构"：每条子代都带**全新 CDR 序列**，
  `sc_rmsd` 度量的是"AF3 能否为这条新设计复现父代姿态"。这与 r1b 已验证的 `scr-025-*` / `main-combo-*` 做法一致。
- **但这个 `sc_rmsd` 更接近"姿态可复现性"，而不是独立的实验姿态一致性**；引用 `itg33-e-G103P` 时请按此理解。
  §3.1 的 `q025-parent-surf` 不存在这个问题（其姿态是 r1a 的设计姿态，与 `seed-complex.pdb` 坐标相同）。

### 4.4 定向修补的实测成败（failed_rules 口径）

| 批次 | 针对 | 做法 | 结果 |
|---|---|---|---|
| `candidates_iter2/3.json`（`rep-q025-*`，31 条互异） | 种子姿态 + 生成式 CDR 不可复现 | 换到 025 可复现姿态 + 生成式 CDR3 + 框架表面 Ser + D100 | 产出 `q025-parent-surf` **15/15**、`q025-gen3-2` 14/15、`q025w3-gen3-3` 14/15；其余 ipTM 0.09–0.70 |
| `candidates_iter5.json`（`rep-itg33-*`，10 条） | `q025w3-gen3-3` 的 `sc_rmsd` 8.13 | 以该候选 AF3 预测复合物为骨架，重设计 CDR3/CDR2/CDR1 | 产出 `itg33-e-G103P` **15/15**（sc 3.99）；`itg33-b-T109D` 0.74/0.523、`itg33-d-P105R` 0.73/0.508、`itg33-c-Y111F` 0.75/0.513 |
| `candidates_iter4.json`（`rep-it23-*`，8 条） | `iggm-cdr23-cdr23_11` 的 `sc_rmsd` 46.41 | 同法，改用 IgGM 序列族 + 框架表面 Ser + CDR3 修补 | `it23-11-surf6-N111F` 14/15（sc 4.80，只差 `surface_hydrophobicity` 0.41）；`it23-11-surf4` ipTM 0.76/ipsae 0.593 |
| `candidates_iter7.json`（`rep-q2-hb-*`，8 条，**已跑完**） | `q025-gen3-2` 的 `interface_hbonds` 2/≥3 | 在实测界面残基（`rep-q025-gen3-2/design.pdb` <4.5 Å）做极性替换（L103N/S、T105N、S104D、S108D/T、F110Y、双突变） | **0/8**：`q2-hb-L103S` ipTM 0.73/ipsae 0.538、`q2-hb-L103N-T105N` 0.69/0.513、`q2-hb-L103N` 0.66/0.402，其余 ≤0.38（T105N/S104D/S108D 掉到 0.12–0.16） |
| `candidates_iter8.json`（`rep-it23b-*`，6 条） | `it23-11-surf6-N111F` 的 `surface_hydrophobicity` 0.41 | Shrake-Rupley SASA>40 找暴露非极性框架残基（L4/V5/L11/P41/A75/A88），逐个换 Ser/Thr | 13:29Z 起排队等 GPU lease，14:05Z 只跑了 5 条 AF3：`it23b-L11S-A75S` ipTM 0.75/ipsae 0.559、`L11S` 0.70/0.471、`A75S` 0.62/0.374、`A88S` 0.60/0.236、`L11T-A88S` 0.25/0.0；**尚无一条可能过门**（ipsae 全 <0.6） |
| `candidates_iter6.json`（`rep-q025w4-*`，15 条互异） | 扩量生成式 CDR3（12 条 IgGM 新 CDR3 落在 025 可复现姿态） | 同 §4.4 第 1 行配方 | 7 条已出 AF3 值：ipTM 0.12–0.60，**全部未过 stage I**；同批 `q025w4-p-combo14` 复测 15/15（确定性确认，见 §3.1） |

**迭代口径的经验教训**：这个靶点上"差一条规则"的定向微调**很容易先把已过线的规则打掉**。
`q025-gen3-2` 的 `external_iptm` 恰好等于阈值 0.75、`external_pae` 7.93（阈值 <8），任何界面扰动都先崩 `ipTM/ipsae`
（iter7 实测 0.75→0.73/0.66/≤0.38；iter8 实测 ipsae 0.65→0.56/0.47/0.37）。**顶过线要靠重采样而不是微调**：
同一配方扩到 12–15 条只命中 1 条 15/15（约 7–10%）。

## 5. 诚实性口径

- 全部 124 条数值都来自 `tools.py reward` 的新 AF3 推理 + PyRosetta/Germinal 几何，**没有使用代理值**；
  设计姿态代理（`prescreen_phhy.py` 的接触/疏水比例）只用于**排序**，从不作为分数上报。
- 本 lane **未使用 `batch_screen`**：它与一次 reward 的 GPU 成本几乎相同（同样是一次固定 AF3 推理），但 reward 直接给 15 项判定，
  因此排序用免费 CPU 代理、判定全部走 reward。`batch_screen.py` 已改好 `WS` 留档备用。
- **评分是结构筛选分数，不是实验结合能力**；无任何湿实验证据。
- **没有把 AF3 预测回填成设计结构**：所有候选的设计结构在各候选的 `structure_file` 里，
  `design_sha256` 与 AF3 输出（`af3_files`）在 `reward-report.json` 里分开记录。唯一涉及 AF3 姿态的是 §4.3 的 `itg33-*`/`it23-*`/`q2-hb-*`，
  其姿态来自**父代**候选的预测，已在 §4.3 显著说明。
- 历史复用（明确标注）：`reused-r1a/design-all-t01-s17__mpnn-025.pdb`（r1a 设计姿态）、
  r1b 已知 15/15 序列 `q025-combo14-control`（控制组）。其余设计均为本 run 新产出。

## 6. 证据文件清单

- 生成：`spec_phhy.yaml`、`phhy_scaffold.yaml`、`gen-shard{1..4}/step.json`、`iggm*/step.json`、`iggm-in/design_*.fasta`
- 设计结构与序列：`designs_pdb/`（290 PDB）、`rep-*/design.pdb`、`candidates_designs.json`(191)、
  `candidates_iggm.json`、`candidates_iter{,2,3,4,5,6,7,8}.json`、`candidates_all.json`(245)
- 送评：`cands-*.json`（17 个 reward 目录）；评分：`reward-*/request.json`、`metrics.json`、`reward-report.json`
- 汇总：`reward-summary.tsv`（124 行 × 15 项）；脚本：`collect_*.py`、`iggm_fix.py`、`build_candidates.py`、
  `make_repack_cands.py`、`make_iter{3,4,5,6,7,8}.py`、`launch_gen.sh`、`launch_iggm*.sh`、`run_reward.sh`、`summarize.py`
- 姿态来源：`reused-r1a/design-all-t01-s17__mpnn-025.pdb`（与 `targets/phhy/seed-complex.pdb` 坐标相同）、
  `scaffolds/cdr23-11-af3.pdb`、`scaffolds/gen3-3-af3.pdb`
- **续跑**：`bash run_reward.sh <tag> cands-<tag>.json 0`（同输出目录会自动续跑 `pending_candidates`）

## 7. 未解决 / 下一步

1. **哪些步骤有效**：IgGM `cdr3`/`cdr23` 的**序列**生成（能给出会被 AF3 对到热点的 CDR）+ 固定骨架 repack 落地；
   **哪些无效**：BoltzGen 姿态锚定 spec（4 shard × 48，28 条实测 ipTM ≤0.28）、IgGM `cdr123`（不改序列）、
   种子姿态上的 CDR 重设计（种子序列不被 AF3 复现）。
2. **`sc_rmsd` 仍是本路线最紧的一环**：3 条最靠前的候选里有 2 条卡在 `sc_rmsd`（8.13 / 46.41）。
   下一步应把"生成式 CDR3 + 可复现姿态"的组合**扩量到 60–80 条**（实测命中率 7–10%，见 §4.4 末），
   并在候选生成阶段就优先挑"CDR3 构象与父代相近"的设计（例如限制 CDR3 长度/基序），而不是事后微调。
3. **`surface_hydrophobicity`(0.41 vs ≤0.40) 与 `interface_hbonds`(2 vs ≥3)** 是两个"差一点点"的规则，
   但 §4.4 表明它们在**微调**下会连带打掉 `ipTM/ipsae`；建议改为与 CDR 重设计**联合采样**（一次改 2–3 个位置并重复采样数十条），
   而不是单点修补。
4. `iggm-cdr23-cdr23_11` 的 `sc_rmsd`（46.41）无解于 repack 微调：IgGM 的姿态取向与 AF3 差一个刚体自由度，
   除非用它的**序列**在可复现姿态上重建（`it23-11-*` 已做，最好 14/15）。
5. 未完成：`reward-iter8`（6 条只跑了 5 条 AF3）与 `reward-iter6-1`（8 条未跑）因 13:30Z 后 8 卡被其它 run 占用
   （各卡已用 2.9–14.6 GB，`minimum_free_gpu_mb=20000` 门限不满足）而排队；两者送评文件与结构都已就位，
   可用 §6 的续跑命令继续。**这是 GPU 排队，不是评分失败。**
