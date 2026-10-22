# result.md — 路线 B（task-01 + task-02）：B 系 129 aa 保守优化

- run: `/data/fenyiliu/kangti/runs/20261015-il20-il20rb-sft-wave1-002`（deadline 2026-10-15 12:43:15 UTC）
- 本文件只覆盖 `workers/route-b-conservative/`（B 系 129 aa / `if306`·`Q35M` 谱系 + seed 保守优化）。A 系 137 aa 归 `route-a-pose-anchored`，本目录未触碰。
- `reward_version` = `germinal-af3-il20-target-msa-screening-20260930`（`reward-b1a` 等 `metrics.json` 内可核）。
- 所有候选都用 `python3 /data/fenyiliu/kangti/src/tools.py reward --output <新目录> --candidates <候选.json>` 评测；
  设计结构由 `workers/route-b-conservative/bin/build_designs.py` 生成，内部调用 `src/biology/repack.py:build`
  （PyRosetta `mutate_residue` + 6 Å repack，母本骨架），即内置 `design` 命令同一条代码路径，
  PyRosetta `2026.29+releasequarterly.80a0635615`。**设计结构在评分前独立存在，没有任何预测结构回填。**
- 口径澄清（照 task-02 §1）：`short_circuited="stage_i"` 是评测器有意 early-exit —— Stage I（AF3 推断 + ipSAE）已挂推断 gate 时跳过 Stage G（PyRosetta），
  9 项几何 gate 记为 `not_evaluated`，**仍算 fail 但从未被测量**；下表里这些行记为「9 项几何 gate 未测量（short_circuit）」。
  `artifact_provenance.mutations=["different_length_from_reference"]` 只是「与 `context.json` 的 `seed_binder_sequence` 长度不同」的注解，与成败无关。

## 1. 本批新的 ≥13/15 候选（全部是我新造、新评的序列）

### 1.1 新的 15/15（4 条）
| id | 谱系（相对母本新增点） | reward 目录 | design sha256 |
|---|---|---|---|
| `b1_S105A_A23S` | 母本 `Q35M_S105A`(历史 15/15) **+ A23S**；等价于 `Q35M` + A23S + S105A | `workers/route-b-conservative/reward-b1a` | `15985863cff3a455d6e422a9c2aa089a00d40bb30f236aee219e4b7ca241b456` |
| `b1_A23S_N110L_A53S_Y99H` | 母本 `Q35M_N110L_A44S_Y99H`(历史 14/15, hyd 43.75) **+ A23S**（= A23S+A53S+Y99H+N110L） | `workers/route-b-conservative/reward-b1b` | `15ffad60f2b94c290ad639b4e6eeb1d52d9f5b5e869409748b0d08eec15bbc93` |
| `b2_A23S_S105A_Y84H` | 母本 `b1_S105A_A23S`(本次新 15/15) **+ Y84H** | `workers/route-b-conservative/reward-b2b` | `ba214e7103953fdeb2ffa2ea02d8d023ca46c9e7144b98b3be42248a72735a5e` |
| `b4_A23S_S105A_Y84H_S30A` | 母本 `b2_A23S_S105A_Y84H`(本次新 15/15) **+ S30A**（S30→Ala） | `workers/route-b-conservative/reward-b4c` | `e4c82e74cf43f0768bd99feec42f440959260f9d2f305ee80c220eaebfeefc39` |

完整 15 项数值（`failed_rules` 均为空、`not_evaluated_rules` 均为空、`short_circuited` 均为 `None`）：

| 指标 | `b1_S105A_A23S` | `b1_A23S_N110L_A53S_Y99H` | `b2_A23S_S105A_Y84H` | `b4_A23S_S105A_Y84H_S30A` |
|---|---|---|---|---|
| sc_rmsd (<6) | 2.19 | 1.93 | 4.35 | 2.22 |
| clashes (<1) | 0 | 0 | 0 | 0 |
| pdockq2 (>0.23) | 0.7911 | 0.8361 | 0.7675 | 0.8493 |
| external_plddt (≥0.8) | 0.9044 | 0.9059 | 0.8577 | 0.9084 |
| external_iptm (≥0.75) | 0.83 | 0.83 | 0.82 | **0.85** |
| external_ptm (≥0.8) | 0.88 | 0.88 | 0.86 | **0.89** |
| external_pae (<8) | 4.793 | 4.759 | 5.935 | 4.459 |
| ipsae (≥0.6) | 0.6735 | **0.7003** | 0.6876 | **0.7372** |
| binder_near_hotspot (true) | true | true | true | true |
| cdr3_hotspot_contacts (≥1) | 7 | 6 | 7 | 7 |
| percent_interface_cdr (≥0.5) | 1.0 | 1.0 | 1.0 | 1.0 |
| interface_shape_comp (≥0.6) | 0.67 | 0.65 | 0.65 | 0.66 |
| interface_hbonds (≥3) | 8.0 | 8.0 | 7.0 | 5.0 |
| surface_hydrophobicity (≤0.40) | 0.36 | 0.38 | **0.30** | 0.35 |
| interface_hydrophobicity (≥45) | 46.67 | 46.67 | 46.67 | **53.33** |

边际（相对母本的变化，说明为什么更稳）：
- `b1_S105A_A23S` vs `Q35M_S105A`：shyd 0.38→**0.36**、ipSAE 0.6556→**0.6735**、pdockq2 0.789→0.7911，hyd 不变 46.67。A23S 是暴露面（非界面）Ala→Ser，把一条表面疏水换成极性，买到了 shyd 边际。
- `b1_A23S_N110L_A53S_Y99H` vs `Q35M_N110L_A44S_Y99H`：**hyd 43.75→46.67（+2.92，越线）**、ipSAE 0.6602→**0.7003**、pdockq2 0.8014→0.8361、sc_rmsd 2.20→1.93。这是本批最干净的 B2 定向修复成功例。
- `b2_A23S_S105A_Y84H` vs `b1_S105A_A23S`：shyd 0.36→**0.30**（大边际）、hyd 不变；代价是 sc_rmsd 2.19→4.35、plddt 0.904→0.858（仍全部过线）。

### 1.2 新的 14/15（4 条，唯一失败都是 `interface_hydrophobicity`）
| id | 谱系 | reward 目录 | design sha256 | hyd（缺口） | shyd | ipSAE | sc_rmsd |
|---|---|---|---|---|---|---|---|
| `b2_A23S_S105A_A92S` | `b1_S105A_A23S` + A92S | `reward-b2b` | `0df66e3a055bb46fd63e961d31fdc022a35b1346ab6ed49de50c59dbc6e342b9` | 43.75（差 1.25） | 0.34 | 0.7126 | 2.06 |
| `b2_A23S_S105A_L11N` | `b1_S105A_A23S` + L11N | `reward-b2b` | `eed1c595fa37a1cf4d5c1a96302d27e1d41e550893791f1dbfb67c94635486c5` | 43.75（差 1.25） | 0.34 | 0.7130 | 2.13 |
| `b2_A23S_S105A_V128T` | `b1_S105A_A23S` + V128T | `reward-b2b` | `a12b3cf2e9d9d71dc68af9f68ce3c83a9891d2c0b65c17003da9f22938ad0f35` | 43.75（差 1.25） | 0.38 | 0.6936 | 2.03 |
| `b1_A23S` | `Q35M` + A23S（单点） | `reward-b1b` | `a85ccd0d49040afb1b352d20d058c963d36a676f8e553edf061581060b6bef3a` | 40.0（差 5.0） | 0.39 | 0.6597 | 4.48 |

其余 11 项数值（均过线）：`b2_A23S_S105A_A92S` pdockq2 0.8411 / plddt 0.9055 / iptm 0.84 / ptm 0.88 / pae 4.723 / shape 0.67 / hb 7 / %cdr 1.0 / cdr3 7 / clashes 0；
`b2_A23S_S105A_L11N` pdockq2 0.8563 / plddt 0.9116 / iptm 0.84 / ptm 0.88 / pae 4.545 / shape 0.66 / hb 6 / %cdr 1.0 / cdr3 7 / clashes 0；
`b2_A23S_S105A_V128T` pdockq2 0.8471 / plddt 0.9095 / iptm 0.84 / ptm 0.88 / pae 4.700 / shape 0.67 / hb 9 / %cdr 1.0 / cdr3 7 / clashes 0；
`b1_A23S` pdockq2 0.7518 / plddt 0.8674 / iptm 0.81 / ptm 0.85 / pae 6.293 / shape 0.64 / hb 8 / %cdr 1.0 / cdr3 7 / clashes 0。

**除 hyd 外全是厚边际**：这 4 条是下一批首选修复对象 —— 3 条 A92S/L11N/V128T 只差 `hyd` +1.25（把界面里一个极性位点(a)换成小的疏水 Ala 或 (b) 把它挤出 4 Å 接触面，任一都能到 50.0 或 46.67），且 shyd 只剩 0.34/0.38。

## 2. 历史复用候选（≥13/15，只读对照；本批**没有**重投它们）
| id | gates | hyd | shyd | ipSAE | 唯一失败 |
|---|---|---|---|---|---|
| `Q35M_S105A` | 15 | 46.67 | 0.38 | 0.6556 | — |
| `Q35M_S105A_N110L` | 15 | 53.33 | 0.38 | 0.7316 | — |
| `Q35M_N110L_A23S` | 15 | 46.67 | 0.36 | 0.6734 | — |
| `Q35M_N110L_A44S_A23S` | 15 | 46.67 | 0.38 | 0.6447 | — |
| `Q35M_N110L_A44S_V97T` | 15 | 46.67 | 0.37 | 0.6628 | — |
| `Q35M` | 14 | 40.0 | 0.39 | 0.7305 | interface_hydrophobicity 40.0 |
| `Q35M_N110L` | 14 | 50.0 | **0.42** | 0.7129 | surface_hydrophobicity 0.42 |
| `Q35M_N110L_V128T` | 14 | 43.75 | 0.40 | 0.6898 | interface_hydrophobicity 43.75 |
| `Q35M_N110L_A44S_Y99H` | 14 | 43.75 | 0.38 | 0.6602 | interface_hydrophobicity 43.75 |
| `if306_S34M_E35Q` | 14 | 35.71 | 0.36 | 0.6375 | interface_hydrophobicity 35.71 |
| `Q35M_N110L_A44S_V128T` | 13 | 43.75 | 0.42 | 0.6922 | hyd 43.75 + shyd 0.42 |
| `epi306_E35Q` | 13 | 26.67 | 0.36 | 0.4624 | ipSAE 0.4624（差 0.14）+ hyd 26.67 |
来源：`../20261015-il20-il20rb-sft-wave1-001/workers/coordinator/{history_reference.json,mothers.json}`。

## 3. B1 真实产出
- 设计（新唯一序列）：本批共造 **68 条**（`b1-spec` 12 / `b2-spec` 16 / `b3a-spec` 8 / `b3b-spec` 8 / `b4c-spec` 8 / `b4d-spec` 8 / `b4-spec` 8，另 2 条被覆盖作废）；全部序列与历史 290 条 / 本次批次互不相同。
- 已送评并落盘：`reward-b1a`(6)、`reward-b1b`(6)、`reward-b2a`(8)、`reward-b2b`(8)、`reward-b3a2`(8)、`reward-b3b`(8)、`reward-b4c`(8)、`reward-b4d`(8)、`reward-b5`(6) = **66 条，全部已跑完，无 pending、无 AF3 SIGKILL(-9)**。
  其中 63 条测得 15 项，3 条为 ANARCII 编号工具失败（见 §6）。
- 结果：**新的 15/15 = 4 条**（§1.1）、**新的 14/15 = 4 条**（§1.2）、其余 55 条在 AF3 推断阶段就崩（`stage_i`，§5）。
- 命中率：66 → 4 条 15/15（6.1%）、8 条 ≥14/15（12.1%）。
- 方法/命令：
  - 造结构：`assets/envs/biology/bin/python workers/route-b-conservative/bin/build_designs.py <spec.json> <outdir> <candidates.json>`
  - 送评：`python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/route-b-conservative/<dir> --candidates workers/route-b-conservative/<file>.json`
  - 本地预筛（不烧 GPU，用 reward 同一条 `biology.geometry.interface_metrics` 代码在「母本预测结构 + 替换」上复算 hyd/shdy/shape/hbonds）：
    `bin/prescreen.py`、`bin/iface_exact.py`、`bin/burial.py`（ΔSASA）；表格汇总：`bin/table.py`、`bin/report.py`。
  - 预筛结果存档：`analysis/prescreen_results.json`、`analysis/*.exact.json`、`analysis/summary.json`。

## 4. B2 定向修复对照表（母本 → 改动 → 结果，含数值缺口）
| 母本（状态） | 改动 | 结果 | 缺口/结论 |
|---|---|---|---|
| `Q35M`（14/15, hyd 40.0） | +A23S | `b1_A23S` 14/15 | hyd 仍 40.0（差 5.0）；shyd 0.39、ipSAE 0.6597；sc_rmsd 1.89→4.48 |
| `Q35M`（hyd 40.0） | +S105A | `Q35M_S105A` 15/15（历史） | hyd 40.0→46.67 ✓ |
| `Q35M`（hyd 40.0） | +N110L | `Q35M_N110L` 14/15（历史） | hyd 40.0→50.0 ✓ 但 shyd 0.39→0.42（超 0.02） |
| `Q35M_N110L`（shyd 0.42） | +A23S | `Q35M_N110L_A23S` 15/15（历史） | shyd 0.42→0.36 ✓ |
| `Q35M_N110L`（shyd 0.42） | +A53S（历史名 A44S） | `Q35M_N110L_A44S` 8/15 | **姿态崩**：ipSAE 0.0、ipTM 0.14、sc_rmsd 21.98 |
| `Q35M_N110L_V128T`（14/15, hyd 43.75, shyd 0.40） | +S105A | `b1_S105A_N110L_V128T` 0/15 | **姿态崩**：ipSAE 0.0、ipTM 0.19、pae 14.80 |
| `Q35M_N110L_A44S_Y99H`（14/15, hyd 43.75） | **+A23S** | **`b1_A23S_N110L_A53S_Y99H` 15/15（新）** | **hyd 43.75→46.67 ✓，ipSAE 0.6602→0.7003** |
| `b1_S105A_A23S`（本次 15/15） | +Y84H | **`b2_A23S_S105A_Y84H` 15/15（新）** | shyd 0.36→0.30 ✓，hyd 不变 |
| `b1_S105A_A23S`（15/15） | +A92S / +L11N / +V128T | 3× 14/15（新） | 三者 hyd 均 43.75（差 1.25），shyd 0.34/0.34/0.38，ipSAE 0.6936–0.7130 |
| `Q35M_N110L_V128T` / `Q35M_N110L_A44S_Y99H`（hyd 43.75） | 见上行 | 均已随新 15/15 或新 14/15 记录补完 | 剩余缺口：`Q35M_N110L_V128T` 系列 ±0.5 内无法在不崩姿态的前提下抬 hyd |
| `if306_S34M_E35Q`（14/15, hyd 35.71） | +M35Q | `Q35M` 14/15（历史） | hyd 35.71→40.0，仍差 5.0 |

本地 ΔSASA 预筛（`analysis/b1_A23S.burial.json`）显示 `b1_A23S` 的界面极性位点里只有 **S105（complex SASA 13.2 Å²，非 surface）和 E116（50.5 Å²，非 surface）** 是「埋藏」的，
其余 (S29/S30/D58/S60/K61/K104) complex SASA ≥39 Å² 都还在表面 —— 所以在这些位点加疏水会把 shyd 顶过 0.40，只有 S105/E116 可用。
`b1_A23S` 的 hyd 修复实际有两条路：(a) +S105A → 得到 `b1_S105A_A23S`（本次 15/15）；(b) +E116L/M/I → 预筛 hyd 46.67/shdy 0.39（已送评，见 §6/§5）。

## 5. 反面清单：一改就把 AF3 推断打崩的位点（可复核，给出具体数值）
崩溃判据：Stage I 就挂 `ipsae`/`pdockq2`/`external_iptm`/`external_ptm`/`external_pae`（多数还挂 `external_plddt`），
`short_circuited="stage_i"`，9 项几何 gate 未测量（short_circuit），**不是 15 项都测了再判负**。

| 位点/组合（施加在哪个 15/15 或 14/15 上） | 最刺眼的数值 |
|---|---|
| `V109T`（历史名 V97T）加到 `S105A+N110L` / `A23S+N110L` / `A23S+A53S+N110L` | ipSAE **0.1156 / 0.0 / 0.0**，ipTM 0.56 / 0.10 / 0.09，pdockq2 0.1239 / 0.0106 / 0.0100；`b1_S105A_N110L_V109T` 是崩得最轻的一条（pae 8.33，离 8 只差 0.33） |
| `A53S`（历史名 A44S）加到含 `S105A` 的三重/四重 | `b1_S105A_N110L_A53S_Y99H` ipSAE 0.0、ipTM 0.12；`b1_S105A_N110L_A23S_A53S` ipSAE 0.0、ipTM 0.25 |
| `E116L/M/I/V`、`S60A`、`K61L`、`K104V`、`D58V` 加到 `b1_S105A_A23S`（reward-b3a2） | **8/8 全崩**：ipSAE 0.0，ipTM 0.10–0.15，pae 13.8–17.3（其中 `E116V` 的 `external_plddt` 0.80 贴线、`K104V` 掉到 0.637） |
| `E116L/M/I` 加到 `A23S+A53S+N110L+Y99H`、`b1_A23S`、`A23S+S105A+A92S`（reward-b3b） | **7/7 全崩**：ipSAE 0.0116–0.0，ipTM 0.10–0.19 |
| **`E116→疏水`合计**（6 个不同母本、13 次尝试：L/M/I/V/A × 母本） | **13/13 全部把 AF3 推断打崩（ipSAE ≤ 0.0129）**——本靶点最干净的「单点位点黑名单」 |
| `S30A`（唯一幸存的「极性→Ala」位点） | 在 `A23S+S105A+Y84H` 上活（15/15, hyd 53.33）；在 `A23S+S105A`、`A23S+A53S+N110L+Y99H`、`A23S+S105A+A92S`、`A23S+S105A+L11N` 上都崩（ipSAE 0.0–0.115） |
| `S105A` 加到 `A23S+A53S+N110L+Y99H`（reward-b3b） | 崩：ipSAE 0.0、ipTM 0.11（注意 `A53S+S105A` 同现即崩，见上下两行） |
| 「极性→Ala」加到 `b2_A23S_S105A_Y84H`（reward-b4c，除 S30A 外） | `K61A`/`K104A`/`N110A`/`E116A`/`S60A`/`E116M` **6/6 全崩**（ipSAE 0.0129–0.0，ipTM 0.10–0.15，pae 13.4–17.6）；**只有 `S30A` 活**（15/15，hyd 53.33） |
| 「极性→Ala」加到 `b2_A23S_S105A_A92S`（reward-b4d） | `S30A`/`D58A`/`K104A`/`N110A`/`K61A`/`E116A` **6/6 全崩**（同一个 S30A 在 Y84H 母本上活、在这里崩 → 再次证明「组合相关」） |
| `E116L`/`E116A` 加到 `b2_A23S_S105A_L11N`、`b2_A23S_S105A_V128T`、`b2_A23S_S105A_A92S`（reward-b4d、reward-b5） | 全部崩（ipSAE 0.0–0.0129） |
| `Y99H`/`A92S`/`L49N`/`V128T` 加到 `A23S+A53S+N110L` | ipSAE 0.0 / 0.0861 / 0.0 / 0.0，ipTM 0.11–0.54；最接近的是 `A92S`（pdockq2 0.10、pae 8.90） |
| `A23S` 加到 `S105A+N110L` | ipSAE 0.0、ipTM 0.12、pae 15.91（对比：A23S 加到 `Q35M` 或 `Q35M_N110L` 都活，说明崩不崩是「组合相关」，不是单个位点的固有属性） |
| `V128T`/`V126T`/`Y84H` 加到 `Q35M_N110L` | `V128T` 活（14/15），`V126T`/`Y84H` 崩（ipSAE 0.0，sc_rmsd 2.57/19.61） |

**规律（本批最重要的负面经验）**：往界面/接触位点**加疏水侧链**（E116→L/M/I/V、D58→V、K104→V、V109→T、S60→A）几乎必然把 AF3 的姿态预测打断；
能在 15/15 上「活下来」的追加突变基本只有**表面（非界面）的极性化小改**（A23S、Y84H、A92S、L11N、V128T）。
这与 task-01 的假设（埋藏位点加疏水抬 hyd）**冲突**：本地 PyRosetta 预筛确实显示这些突变能抬 hyd 且不顶 shyd，但 AF3 重预测根本不保留那个姿态，
所以「抬 hyd」这条路在 15/15 母本上被姿态崩溃堵死。真正可行的抬 hyd 方式是**极性→Ala**（Ala 属 `ACFILMPVWY`，等于给界面加一个疏水点，或把该位点挤出 4 Å 接触面），
预筛（`analysis/prescreen_results.json`）显示此类改动在 `A23S+S105A+Y84H` 上可得 hyd 53.33 / shdy 0.30-0.32，已作为下一批主体送评。

## 6. 未完成 / 工具失败条目（**不等于阴性**）
| 条目 | 目录 | 性质 |
|---|---|---|
| `b2_A23S_S105A_L49N`、`b2_A53S_V109T_N110L_A92S` | `reward-b2b` | **工具失败**：`ValueError: Sequence numbering failed`（ANARCII CPU 编号），未测任何指标。已在 `reward-b5` 换名重投 —— 重投后两条**都跑通且都是 `stage_i` 阴性**（ipSAE 0.0，ipTM 0.11/0.10），即原失败掩盖的是阴性，不是阳性。 |
| `b4_A23S_S105A_Y84H_D58A` | `reward-b4c` | 同上一次 ANARCII 编号工具失败；已在 `reward-b5` 重投，重投结果为 `stage_i` 阴性（ipSAE 0.0，ipTM 0.10） |
| `reward-b5`(6) | 同上 | 已跑完（11:41 UTC），`evaluated_count=6`、`passed_count=0`、`pending_candidates=[]` —— 6/6 `stage_i` 阴性 |
| `b3_S105A_A23S_*`（8 条）第一次运行 | `reward-b3a` | **我方构建 bug + 被 kill**：`build_designs.py` 早期版本按 Q35M 参考序列而非母本序列生成 `sequence`，导致 PDB 与 `sequence` 不一致；该目录记录 `RuntimeError: AF3 cancelled`、`evaluated_count=1`、`pending_candidates=['b3_S105A_A23S_D58V']`。已修脚本（改为以**母本 PDB 序列**为基准并加 A 链/序列一致性断言）并换新目录重投为 `reward-b3a2`（8/8 完成）。**不是候选阴性证据。** |
| `reward-b3b`(8)、`reward-b4c`(8)、`reward-b4d`(8) | 同上 | 均已跑完（b3b 11:19、b4c 11:26、b4d 11:31 UTC）。各自 `pending_candidates=[]`；过线情况见 §1/§5。 |
| GPU 排队记录（非阴性） | `reward-b3a`/`b3b`/`b4c`/`b4d`/`b5` 的 `attempt-*/call.json` | 11:06–11:23 期间 `status=waiting_gpu`：本机 8 张卡宿主级 flock 被本 fleet 其它容器占住（显存其实空闲，`nvidia-smi` 显示 21–24 GB free/卡）。期间只有 2 条流在跑（符合上限），等锁平均约 1–10 分钟。**等待不等于阴性。** |
| `r2-b-` 独立重复 | — | 本批**未做**（时间全部用于扩量）；如需复核，建议对 `Q35M_S105A_N110L`、`b1_A23S_N110L_A53S_Y99H` 用新 reward 目录各复跑一次。 |

## 7. 结论与下一步
- 一句话结论：以 `Q35M` 谱系 15/15 母本做**保守表面极性化 + 重组合**，本批拿到 **4 条全新 15/15**（`b1_S105A_A23S`、`b1_A23S_N110L_A53S_Y99H`、`b2_A23S_S105A_Y84H`、`b4_A23S_S105A_Y84H_S30A`）和 **4 条全新 14/15**（3 条只差 `interface_hydrophobicity` 1.25）；
  而**所有「往界面加疏水」的抬 hyd 尝试都在 AF3 推断阶段崩掉**，这是本靶点最硬的一堵墙。
- 边际最好的新 15/15：**`b4_A23S_S105A_Y84H_S30A`**（hyd **53.33**、ipSAE **0.7372**、pdockq2 0.8493、shyd 0.35、sc_rmsd 2.22、iptm 0.85 —— 本批唯一同时满足 hyd ≥48 / ipSAE ≥0.63 / shyd ≤0.39 三条安全边际）；
  若更看重界面质量与姿态保真而非 hyd 边际，选 `b1_A23S_N110L_A53S_Y99H`（ipSAE 0.7003、pdockq2 0.8361、sc_rmsd 1.93、hyd 46.67、shyd 0.38）；若更看重 shyd 边际，选 `b2_A23S_S105A_Y84H`（shyd **0.30**、ipSAE 0.6876、hyd 46.67）。
- 下一步建议：
  1) 本次已把 `A23S+S105A+Y84H + S30A` 做成 hyd 53.33 的 15/15（`b4_A23S_S105A_Y84H_S30A`）；下一步应把**同一「极性→Ala 且只在 `A23S+S105A+Y84H` 母本上试」**的思路扩大（该母本是唯一接受界面 Ala 化的母本），并对 3 条新 14/15（A92S/L11N/V128T，均只差 hyd 1.25）做定点修复；
  2) 已确认 `E116→疏水` 是全崩位点（13/13），`V109T`、`A53S` 与 `S105A` 同现、`S60A`/`K61A`/`K104A`/`N110A` 的界面 Ala 化在多数母本上崩 —— 这些方向不必再投；
  3) 若要稳定拿到 hyd ≥48，建议先固定 `b4_A23S_S105A_Y84H_S30A` 这一「母本」，只在其上叠**非界面**的表面极性化点（A23S/Y84H/A92S/L11N/V128T 一类），因为界面改动 = 姿态崩。
- 明确声明：**以上全部只是固定 15 项结构筛选（AF3 推断 + ipSAE + PyRosetta 几何）的模型评分，不是实验结合证据，也不能当作结合分类器结论。**
