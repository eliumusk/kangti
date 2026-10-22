# 路线 B（cons-b-repair）结果：IL20 / IL20RB 界面疏水化修复

> 评分口径：`reward_version = germinal-af3-il20-target-msa-screening-20260930`（fresh AF3 + Rosetta + 15 规则）。
> 只报告工具实际产生的数值；模型评分 = 结构筛选依据，**不等于**实验结合证据。
> 历史母本复用与本 run 新候选分开标注。未测完的按 **incomplete** 记录，不等于阴性。

## 0. 结论（最重要）：本靶点历史首个 15/15
**`Q35M_S105A` = 全 15/15 通过（本 run 全新候选）。**

- 相对 14/15 母本 `if306_S34M_E35Q` 的两点改动：**Q35M + S105A**（母本 129 aa）。
- 修复的失败项：`interface_hydrophobicity` 35.71% → **46.67%（7/15 界面残基疏水，阈值 ≥45）**。
- **独立重复评分确认**：`reward-13/reward-report.json`（`evaluated_count=1, passed_count=1`）在**新目录、同协议**下重跑，15 项数值与 `reward-08` 完全一致（hyd 46.67 / ipsae 0.655589 / shyd 0.38 / sc_rmsd 2.25 / pDockQ2 0.789 / ipTM 0.82 / pTM 0.87 / pAE 4.8684 / shape 0.66 / hbonds 5 / CDR3 热点接触 7）。主会话另行独立核验了该 PDB（单结构、A 抗原在前、B binder 在后、A 序列正确）。
- 证据（全部已落盘）：
  - `reward-08/metrics.json`（`candidates[2].id == "Q35M_S105A"`）、`reward-08/candidates/Q35M_S105A/{design.pdb,prediction.pdb,af3/,ipsae/,geometry/,numbering.json}`
  - **`reward-13/reward-report.json` + `reward-13/metrics.json`**（独立重复）
  - `panels/report-Q35M_S105A.json`（候选 JSON）
  - `designs/Q35M_S105A/design.pdb`（源设计）
  - `submissions/Q35M_S105A.design.pdb`（提交件：单 model、无 `MODEL` 记录、A 152 aa + B 129 aa）
  - 设计 sha256 = `e62bb12f000f0c0e9842c0039824e6c1e1c8316119286af1c65e23026f173084`（`designs/…` 与 `submissions/…` 一致；设计先于评分存在）

### `Q35M_S105A` 全 15 项实测值
| 规则 | 阈值 | 实测 | 通过 |
|---|---|---|---|
| sc_rmsd | < 6.0 | 2.25 | ✓ |
| clashes | < 1 | 0 | ✓ |
| pdockq2 | > 0.23 | 0.789 | ✓ |
| external_plddt | ≥ 0.8 | 0.8995 | ✓ |
| external_iptm | ≥ 0.75 | 0.82 | ✓ |
| external_ptm | ≥ 0.8 | 0.87 | ✓ |
| external_pae | < 8 | 4.87 | ✓ |
| ipsae | ≥ 0.6 | 0.6556 | ✓ |
| binder_near_hotspot | = true | true | ✓ |
| cdr3_hotspot_contacts | ≥ 1 | 7 | ✓ |
| percent_interface_cdr | ≥ 0.5 | 1.0 | ✓ |
| interface_shape_comp | ≥ 0.6 | 0.66 | ✓ |
| interface_hbonds | ≥ 3 | 5 | ✓ |
| surface_hydrophobicity | ≤ 0.40 | 0.38 | ✓ |
| interface_hydrophobicity | ≥ 45 | 46.67 | ✓ |

- 序列（B 链 129 aa）：
  `QVQLVESGGGLVQPGGSLRLSCAASGDISSHPLMMYSLGWFRQAPGQGLEAVAAIDGDGSKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCAAKKAYINVNPFDPSEYEYWGQGTLVTVS`

**本 run 全量小结**：38 条唯一候选有 fresh metrics，其中 **1 条 15/15**（`Q35M_S105A`）、**3 条 14/15**（`Q35M` 缺 hyd 40.0；历史复用 `if306_S34M_E35Q` 缺 hyd 35.71；`Q35M_N110L` 缺 shyd 0.42），其余 34 条姿态崩或置信度不足。完整表见 `analysis/table.md`。

## 1. 第二重要结果：`Q35M_N110L` = 14/15，唯一失败 `surface_hydrophobicity=0.42`
在 `Q35M` 上把**暴露**界面位点 N110 换成 L：界面疏水与置信度全部达标，但把**全表面疏水推过 0.40**——正好验证了本轮最担心的第二卡点。
| 指标 | 实测 | 判定 |
|---|---|---|
| interface_hydrophobicity | **50.00** | ✓ (≥45) |
| surface_hydrophobicity | **0.42** | ✗ (≤0.40) |
| ipsae / ipTM / pTM / pLDDT / pAE | 0.7129 / 0.83 / 0.87 / 0.8759 / 5.93 | ✓ |
| pDockQ2 / sc_rmsd / shape / hbonds | 0.7982 / 4.50 / 0.66 / 7 | ✓ |
| cdr3 热点接触 / percent_interface_cdr / hotspot / clashes | 7 / 1.0 / true / 0 | ✓ |
证据：`reward-14/metrics.json`（`Q35M_N110L`）、`designs/Q35M_N110L/design.pdb`。

## 2. 关键科学发现（本靶点 AF3 极脆）
本靶点无 binder MSA，AF3 对 binder 序列改动极其敏感：**大多数单/双突变把预测姿态换到另一个低置信解**（`sc_rmsd` 20–59、`ipsae`→0、`ipTM`→0.1）。因此"界面疏水 +X%"不能只看算术，必须每个改动单独送评。
- `interface_hydrophobicity = 100*|{A,C,F,I,L,M,P,V,W,Y}|/|界面残基|`（`src/biology/geometry.py`）。
- 可达 15/15 的路径：先 `Q35M`（保姿态，抬到 40.0% = 6/15），再叠加 1 个**埋藏**位点 `S105A`（+1 疏水、不消耗表面疏水预算）→ 46.67% = 7/15。
- 反例：同一策略用在**暴露**位点（N110L）→ hyd 达标但 shyd 超限。**埋藏 vs 暴露是成败分水岭。**

## 3. Q35M 系实测汇总（本 run 新候选）
| 候选 | hyd% | shyd | hb | shape | ipsae | ipTM | pTM | pLDDT | pAE | sc_rmsd | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Q35M_S105A` | **46.67** | 0.38 | 5 | 0.66 | 0.656 | 0.82 | 0.87 | 0.900 | 4.87 | 2.25 | **15/15** |
| `Q35M_N110L` | 50.00 | **0.42** | 7 | 0.66 | 0.713 | 0.83 | 0.87 | 0.876 | 5.93 | 4.50 | 14/15（仅 shyd）|
| `Q35M` | 40.00 | 0.39 | 8 | 0.63 | 0.731 | 0.85 | 0.89 | 0.909 | 4.42 | 1.89 | 14/15（仅 hyd）|
| `Q35M_N110F` | 66.67 | 0.41 | 6 | 0.72 | 0.000 | 0.14 | 0.56 | 0.614 | 16.96 | 50.16 | 姿态崩 + shyd |
| `Q35M_N110Y` | 52.17 | 0.44 | 9 | 0.63 | 0.000 | 0.15 | 0.56 | 0.627 | 16.46 | 45.85 | 姿态崩 + shyd |
| `Q35M_N110M` | 38.89 | 0.42 | 9 | 0.58 | 0.012 | 0.43 | 0.67 | 0.821 | 10.70 | 59.02 | 姿态崩 + shyd |
| `Q35M_N110V` | 43.75 | 0.39 | 5 | 0.60 | 0.013 | 0.41 | 0.65 | 0.784 | 11.50 | 5.45 | 姿态偏移（ipTM/ipSAE 不足）|
| `Q35M_S105C` | 48.00 | 0.40 | 5 | 0.56 | 0.000 | 0.36 | 0.62 | 0.782 | 13.62 | 39.91 | 姿态崩 |
| `Q35M_S105M` | 57.14 | 0.43 | 5 | 0.57 | 0.000 | 0.14 | 0.56 | 0.770 | 15.66 | 47.88 | 姿态崩 + shyd |
| `Q35M_S105L` | 60.87 | 0.46 | 5 | 0.58 | 0.000 | 0.23 | 0.57 | 0.678 | 15.93 | 45.48 | 姿态崩 + shyd |
| `Q35M_S105I` | 50.00 | 0.40 | 5 | 0.65 | 0.000 | 0.17 | 0.57 | 0.737 | 15.12 | 46.05 | 姿态崩* |
| `Q35M_N110W` | 57.89 | 0.37 | 2 | 0.61 | 0.000 | 0.14 | 0.56 | 0.756 | 14.32 | 51.95 | 姿态崩 |
| `Q35M_S105V` | 57.89 | 0.45 | 3 | 0.67 | 0.000 | 0.11 | 0.55 | 0.771 | 16.13 | 49.53 | 姿态崩 + shyd |
| `Q35M_E116L` | 33.33 | 0.36 | 3 | 0.56 | 0.000 | 0.13 | 0.55 | 0.819 | 14.52 | 44.56 | 姿态崩 + 疏水反降 |
| `Q35M_E116A` | 30.77 | 0.38 | 5 | 0.43 | 0.000 | 0.16 | 0.57 | 0.828 | 13.64 | 38.61 | 姿态崩 |
| `Q35M_E116W` | 47.06 | 0.38 | 4 | 0.54 | 0.000 | 0.30 | 0.62 | 0.839 | 12.39 | 60.18 | 姿态崩 |
| `Q35M_E116V` | 38.46 | 0.37 | 3 | 0.52 | 0.000 | 0.14 | 0.56 | 0.823 | 13.28 | 39.18 | 姿态崩 |
| `Q35M_E116M` | 44.44 | 0.38 | 2 | 0.57 | 0.000 | 0.12 | 0.56 | 0.826 | 13.10 | 44.50 | 姿态崩 |
| `Q35M_M34F` | 54.55 | 0.38 | 4 | 0.59 | 0.000 | 0.10 | 0.56 | 0.839 | 12.80 | 38.59 | 姿态崩 |
| `Q35M_M34W` | 40.00 | 0.37 | 3 | 0.55 | 0.000 | 0.27 | 0.57 | 0.851 | 11.70 | 1.97 | 姿态保住但置信度不足 |
| `Q35M_N110A` | 42.86 | 0.38 | 3 | 0.65 | 0.000 | 0.09 | 0.53 | 0.824 | 15.64 | 40.44 | 姿态崩 |
| `Q35M_S105A_N110W` | 56.25 | 0.41 | 6 | 0.65 | 0.014 | 0.41 | 0.67 | 0.848 | 10.03 | 6.10 | 双点：shyd 超限 + 姿态偏移 |
| `Q35M_S105V_E116L` | 61.90 | 0.49 | 6 | 0.65 | 0.000 | 0.09 | 0.54 | 0.771 | 16.29 | 48.47 | 双点：姿态崩 + shyd |
| `Q35M_S105A_N110A` | 53.33 | 0.46 | 8 | 0.63 | 0.000 | 0.12 | 0.55 | 0.670 | 16.61 | 49.69 | 双点：姿态崩 + shyd |
| `Q35M_S105V_N110W` | 47.62 | 0.41 | 7 | 0.65 | 0.000 | 0.13 | 0.56 | 0.719 | 16.07 | 50.10 | 姿态崩 + shyd |
| `Q35M_E116L_N110W` | 59.09 | 0.45 | 4 | 0.52 | 0.000 | 0.12 | 0.55 | 0.619 | 17.31 | 45.00 | 姿态崩 + shyd |
| `Q35M_S105V_N110F` | 44.44 | 0.42 | 8 | 0.61 | 0.000 | 0.14 | 0.55 | 0.633 | 17.56 | 22.61 | 姿态崩 + shyd |
| `Q35M_S105V_N110V` | 47.37 | 0.40 | 5 | 0.68 | 0.000 | 0.11 | 0.55 | 0.630 | 17.57 | 41.26 | 姿态崩 |
| `Q35M_S105A_E116A` | 37.50 | 0.39 | 7 | 0.65 | 0.000 | 0.19 | 0.58 | 0.830 | 12.80 | 38.26 | 姿态崩 |

（`*` `Q35M_S105I` shyd 恰为 0.40 未超限，但姿态崩；母本背景的 `K104W/K104F/N110W`、`S30V_S60V`、`S30A_S60A`、`Q35F/L/W` 见 `analysis/table.md` 与 `reward-01|04|05/metrics.json`。）

## 4. 卡住的具体规则与数值
- 主卡点 `interface_hydrophobicity`（≥45）：母本 35.71% → `Q35M` 40.0% → 需再加 1 个留在 4 Å 界面的疏水残基。**算术容易，难在改完还保姿态。**
- 第二卡点 `surface_hydrophobicity`（≤0.40）：`Q35M` 已是 0.39，只剩 0.01 余量。**暴露**位点加疏水必超限（`Q35M_N110L` 0.42、`N110Y` 0.44、`N110W/F` 0.41、`Q35M_S105V` 0.45、双点 0.41–0.49）。
- 第三卡点 `ipsae`（≥0.6）/ 姿态保真：绝大多数改动使 `ipsae`→0、`ipTM`→0.1。本 run 仅 `Q35M`、`Q35M_S105A`、`Q35M_N110L` 保住姿态。

## 5. 已知负结果（重要，非编造）
| 候选 | 关键失败 | 说明 |
|---|---|---|
| `Q35F`（母本背景）| sc_rmsd 38.71、ipsae 0、ipTM 0.14、hotspot 接触 0 | 同 35 位换 F 直接把界面打崩（hyd 50 无意义）|
| `Q35L` / `Q35W`（母本背景）| ipsae 0；Q35W rmsd 40.12 | 该位点不耐受大/小疏水侧链 |
| `K104W` / `K104F`（母本背景）| sc_rmsd 47.8 / 47.5，ipsae 0；K104F shyd 0.41 | 暴露位点，打崩姿态 |
| `N110W`（母本背景）| hyd 46.15 达标但 ipTM 0.63 / ipsae 0.227 | 疏水达标但置信度不足 |
| `S30V_S60V` / `S30A_S60A` | sc_rmsd 37.2 / 54.3，ipsae 0 | 表面双点，姿态崩 |
| `D58V_S60V` | 无 metrics（未跑完）| **incomplete，非阴性** |

## 6. 历史母本复用 vs 新候选
- **历史复用**（仅复制进本 run 评分，未改序列）：
  - `reuse_if306_S34M_E35Q` = 14/15，唯一失败 `interface_hydrophobicity=35.71`；hyd 35.71 / shyd 0.36 / hb 4 / shape 0.62 / ipsae 0.6375 / ipTM 0.81 / pTM 0.87 / pLDDT 0.9032 / pAE 5.05 / sc_rmsd 1.97 / pDockQ2 0.804 / CDR3 热点接触 7。**与历史 14/15 完全复现**（同协议对照）。来源 `sources/if306_S34M_E35Q.design.pdb`。
  - 本 run **未复评** `epi306_E35Q`(历史 13/15) 与 `rfab_306_mpnn_024`(历史 9/15)（时间不足）。
- **本 run 新候选**（`design` 从原始 design.pdb 突变 + 6 Å repack 构建）：**`Q35M_S105A`(15/15)**、`Q35M`(14/15)、`Q35M_N110L`(14/15) 等单/双点共 29 条有 fresh metrics。

## 7. incomplete / 未测 的真实数量
- `panels/` 计划候选：**144 个唯一 id**（`prioF` 55、`prioG` 36、`panel9` 28、`panel10` 23、`panel8A` 24 等；`panel10a/b` 为 `panel10` 子集，不重复计）；`designs/` 实际构建 **176 个** design 目录。
- 本 run 拿到 fresh metrics 的唯一候选：见 `analysis/table.md`（**38 条**，含 1 条历史复用）。
- 未完成（`pending_candidates` 非空，**incomplete，不等于阴性**）：`reward-04` 待 10、`reward-05` 待 22、`reward-08` 待 11、`reward-09` 待 7、`reward-12` 待 35、`reward-14` 待 2、`reward-15` 待 8（`reward-14/15` 为 04:20 前启动，04:32 UTC 停止看板循环、只让在跑调用自然结束，剩余按 incomplete 记录）。
- 无 metrics 的目录：`reward-02/03/06/07/10`（GPU 租约等待/被取消，未产出）。
- 失败调用日志：`logs/reward-*.out`（含 `GPU wait cancelled`、`Tool failed`、`already records a different evaluation`）。`reward` 失败时 rc 仍为 0，故所有结论均以 `metrics.json` 为准。

## 8. 方法（可复核）
1. 官方 relaxed 结构解析界面：binder 界面 = 与 A 链任一重原子 <4.0 Å 的 B 链残基 → 母本 14 残基 / 5 疏水 = 35.71%。证据 `analysis/interface-analysis.json`、`analysis/interface-analysis-raw.txt`、`analysis/analyze_interface.py`、`analysis/hbond_probe.py`、`analysis/surface_probe.py`。
2. 表面疏水预算：LayerSelector 在分离 B 链上判 apolar/aromatic → 母本 24/66 = 0.36；**`S105`、`E116` 不在表面集合（埋藏）**，改它们不消耗表面预算。证据 `analysis/surface_parent.json`、`analysis/surf_*.json`。
3. 命中子（H31/S30/Q35/D58/S60/K104/S105/N110/E116）逐个替换为疏水残基（F/Y/W/L/I/V/M，结合 shape 与 clash），`design` 重建后单条送 `reward`。
4. 收尾纪律：并发 ≤3 条流（`run_stream.sh`，同一 `--output` + 同一候选文件续跑）；04:20 UTC 后不再发起新 reward，04:32 UTC 停止再看板循环（只让在跑的调用自然结束）。

## 9. 证据路径清单
- 15/15：`reward-08/metrics.json`、**`reward-13/metrics.json` + `reward-13/reward-report.json`**、`reward-08/candidates/Q35M_S105A/{design.pdb,prediction.pdb,af3/,ipsae/,geometry/,numbering.json}`、`panels/report-Q35M_S105A.json`、`designs/Q35M_S105A/design.pdb`、`submissions/Q35M_S105A.design.pdb`。
- 其它评分：`reward-01|04|05|08|09|12|13|14|15/metrics.json`（`reward-01/reward-report.json` 含 `evaluated_count/passed_count`）。
- 界面/表面分析：`analysis/interface-analysis.json`、`analysis/interface-analysis-raw.txt`、`analysis/surface_parent.json`、`analysis/surf_*.json`、`analysis/all_measurements.json`、`analysis/table.md`（38 条实测汇总表）。
- 构建脚本：`analysis/analyze_interface.py`、`analysis/mk_candidates.py`、`analysis/build_designs.py`、`analysis/status.py`、`analysis/*.built.json`、`analysis/*.seqs.json`。
- 日志：`logs/*.out`；来源记录：`sources/`。
- 规则/口径只读参考：`/data/fenyiliu/kangti/src/biology/reward.json`、`/data/fenyiliu/kangti/src/biology/geometry.py`。

## 10. 下一步建议
1. `Q35M_S105A` 已双次独立评分通过（`reward-08`、`reward-13`），建议直接进入提交/后续实验评估；模型分数只是结构筛选依据。
2. 若要继续提升：在 `Q35M` 上只动**埋藏**位点（S105/E116 邻域）且每次单点；`N110`/`K104` 为暴露位点，加疏水必超 `surface_hydrophobicity`（`Q35M_N110L` 0.42 即证据）。
3. 另一条半成品线：`Q35M_N110L` 若能把表面疏水从 0.42 压回 ≤0.40（例如同界面内换更小疏水侧链或补偿 1 个表面极性残基），也可能成为第二条 15/15。
4. 对历史 13/15 的 `epi306_E35Q` 在真实界面上做同样单点疏水增补（本 run 时间不足未做）。
5. 未评完的 `prioF`/`prioG` 双点面板优先级低（双点在本靶点高概率打崩姿态），建议先做单点饱和扫描。
