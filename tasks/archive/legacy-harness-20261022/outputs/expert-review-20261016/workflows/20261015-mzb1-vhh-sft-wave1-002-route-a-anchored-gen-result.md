# 路线 A：姿态锚定的生成式 CDR 重设计

更新：2026-10-15 12:45 UTC。下表来自本目录各 `reward-*/reward-report.json`，NA 表示 reward 提前短路而未计算，绝非通过。

## 关键发现

- 本路线 4 条 15/15：`ag-ref-54s`、`ag-ref-28s54s`、`agp_design-rtb01-peripheral_05`、`agp_design-rtb01-peripheral_19`。前两条分别是已评分 mpnnv08 的 A54S、A28S+A54S CDR 提案，加上 rtb01 已验证的六处框架极性化；A54S/A28S 来自本 run `gen-scored-subset` 的 BoltzGen 扩散结构，随后用 `tools.py design` 在历史已评分锚点建模。后两条的 A/B 设计结构直接来自本 run BoltzGen 扩散产物，以 rtb01 为 scaffold，只改 V5/A28/A54 等外围位点。所有设计先于独立 reward 存在。
- A28S 单独改动的 `ag-ref-28s` 卡在 ipSAE 0.5706（阈值 ≥0.6）；A54S 与 A28S+A54S 分别达到 0.7099、0.6801。说明 CDR 位点有明显的非加性序列效应。
- 早期 BoltzGen 全 CDR 重新设计的 AF3 ipTM 大多只有 0.08–0.60，直接把低 apolar 序列送评并不足以保住结合模式。外围批次中 `agp_09` 的 ANARCII 编号进程超时，reward 将其记为 error；15 项均不可用。

## 假设与方法

H1：在已有 MZB1 VHH 结合位姿上用 BoltzGen `nanobody-anything` 重设计 CDR，可能保住 AF3 结合模式并降低表面疏水性。H2：限制重采样到外围 CDR 或框架位点，并以已通过 15/15 的 rtb01 为锚点，可能提高通过率。所有结果仅是结构筛选，不是实验结合证据。

- 固定 A 链 147 aa、热点 A32/A51/A55，B 链 124 aa；BoltzGen 0.3.2，调用均经 `src/generate.py`，并使用 `--steps design inverse_folding`、`--use_kernels false`（入口自动加）。生成目录的 `*-exec/step.json` 记录完整命令、GPU、时间及退出状态。
- 历史 run `20261013-mzb1-vhh-panel2-002` 中的 `poses-mpnn/mpnnv08.pdb` 与实际 14/15 送评的 `design-mpnn-8/design.pdb` **不是同一 B 链序列**。前者被任务文档误称为 14/15 锚点；本路线先按文档用前者生成/评分，核对历史 `candidates-directed.json` 后改为实际送评结构 `anchor-mpnnv08-scored.pdb`。两者 SHA256 及序列可从保留的 PDB 和 `provenance-*.json` 核验。
- 旧锚点先生成 8 条并送评，另生成 32 条及 16 条局部重设计供诊断；32 条记录于 `candidates-old-anchor-unscored.json`，未继续占用 reward。正确锚点生成 8 条全 CDR 与 16 条局部 CDR；低表面 apolar 候选才送评。
- 局部生成的 CDR 提案进一步用 `make_refined.py` 在已验证的六个框架极性化位点（L11S/A23T/A40S/V92T/L119K）上保守建模。候选 `ag-ref-54s` 相对历史已评分 mpnnv08 为 A54S + 六框架位改变；`ag-ref-28s54s` 再加 A28S。`provenance-refined.json` 给出每条提案的 BoltzGen 来源；`design_refined.py` 调用 `src/tools.py design`，设计结构先于 reward 存在；没有用 AF3 预测回填。
- 批量表面代理量使用 `rank_surface.py`，按 PyRosetta `LayerSelector` 与 `is_apolar` 计算设计位姿表面 apolar 数；`surface-rank-*.json` 是送评前证据。共享 reward 均通过 `workers/reward_lane.sh`，采用协调文件中的 `minimum_free_gpu_mb=12000`（默认 20000）及全局四车道限制。
- BoltzGen 逆折叠 CIF 转出的部分 PDB 含 17–21 个原点占位原子，无法由 PyRosetta 读取；这些结构没有送评。`candidates-scored-inverse-all.json` 仅存档候选序列。

## 评分结果

### reward-peripheral-low3

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agp_design-rtb01-peripheral_05 | pass | 2.41 | 0 | 0.7506 | 0.8686 | 0.84 | 0.84 | 7.318 | 0.6676 | True | 9 | 0.7917 | 0.66 | 11 | 0.36 | 50 | 无 | 无 |
| agp_design-rtb01-peripheral_09 | incomplete | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | NA | 无 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| agp_design-rtb01-peripheral_19 | pass | 3.71 | 0 | 0.8132 | 0.8741 | 0.86 | 0.85 | 7.024 | 0.7117 | True | 8 | 0.8261 | 0.65 | 10 | 0.36 | 52.17 | 无 | 无 |

证据：`reward-peripheral-low3/metrics.json`、`reward-peripheral-low3/reward-report.json`、`reward-peripheral-low3/candidates/`。

### reward-pilot-rest4

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ag1_design-pilot_4 | fail | NA | NA | 0.0095 | 0.7756 | 0.08 | 0.49 | 17.17 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_5 | fail | NA | NA | 0.0098 | 0.7774 | 0.1 | 0.5 | 16.45 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_6 | fail | NA | NA | 0.0403 | 0.7981 | 0.52 | 0.64 | 12.62 | 0.0319 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_7 | fail | NA | NA | 0.0101 | 0.796 | 0.11 | 0.5 | 17.25 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |

证据：`reward-pilot-rest4/metrics.json`、`reward-pilot-rest4/reward-report.json`、`reward-pilot-rest4/candidates/`。

### reward-pilot4

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ag1_design-pilot_0 | fail | NA | NA | 0.0101 | 0.7871 | 0.12 | 0.5 | 16.59 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_1 | fail | NA | NA | 0.0103 | 0.8034 | 0.12 | 0.51 | 15.75 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_2 | fail | NA | NA | 0.0104 | 0.7895 | 0.11 | 0.5 | 16.33 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag1_design-pilot_3 | fail | NA | NA | 0.0107 | 0.8096 | 0.13 | 0.51 | 15.48 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |

证据：`reward-pilot4/metrics.json`、`reward-pilot4/reward-report.json`、`reward-pilot4/candidates/`。

### reward-refined-first3

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ag-ref-28s | fail | NA | NA | 0.6073 | 0.8632 | 0.79 | 0.81 | 7.532 | 0.5706 | NA | NA | NA | NA | NA | NA | NA | ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| ag-ref-54s | pass | 1.87 | 0 | 0.7682 | 0.8727 | 0.85 | 0.84 | 7.075 | 0.7099 | True | 8 | 0.7917 | 0.68 | 11 | 0.38 | 50 | 无 | 无 |
| ag-ref-28s54s | pass | 1.94 | 0 | 0.7573 | 0.8701 | 0.84 | 0.84 | 7.197 | 0.6801 | True | 8 | 0.84 | 0.67 | 12 | 0.37 | 48 | 无 | 无 |

证据：`reward-refined-first3/metrics.json`、`reward-refined-first3/reward-report.json`、`reward-refined-first3/candidates/`。

### reward-scored-full-low2

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agf_design-scored_4 | fail | NA | NA | 0.0784 | 0.7802 | 0.6 | 0.7 | 11.68 | 0.2438 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |
| agf_design-scored_7 | fail | NA | NA | 0.0099 | 0.6088 | 0.18 | 0.54 | 17.96 | 0 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |

证据：`reward-scored-full-low2/metrics.json`、`reward-scored-full-low2/reward-report.json`、`reward-scored-full-low2/candidates/`。

### reward-subset-first

| 候选 | 状态 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 未过项 | 未评/不可用项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ags_design-subset_00 | fail | NA | NA | 0.0424 | 0.8056 | 0.35 | 0.59 | 12.74 | 0.0131 | NA | NA | NA | NA | NA | NA | NA | pdockq2, external_iptm, external_ptm, external_pae, ipsae | sc_rmsd, clashes, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity |

证据：`reward-subset-first/metrics.json`、`reward-subset-first/reward-report.json`、`reward-subset-first/candidates/`。

## 判定与下一步

本路线当前 15/15：agp_design-rtb01-peripheral_05, agp_design-rtb01-peripheral_19, ag-ref-54s, ag-ref-28s54s。正在运行或尚未形成报告的车道：无。`reward-peripheral-low3` 的 `complete_batch=false` 是 `agp_09` 编号超时导致的一条 incomplete，不是其它两条通过结果的缺失。

早期完整 CDR 重设计（包括正确 14/15 锚点上的低表面 apolar 候选）显著降低 AF3 的 ipTM/ipSAE/pDockQ2；姿态锚定并不能单独保住序列依赖的界面置信度。局部 CDR + 六个框架极性化的边界主要在 ipSAE 与表面疏水性，需要以实际 reward 数值判定。建议只在当前已通过的序列附近做少量外围替换，并进行独立实验结合与表达验证；不能把本结构筛选结果解释为实验亲和力。

生成命令与来源：`pilot-exec/step.json`、`batch32-exec/step.json`、`subset-exec/step.json`、`scored-subset-exec/step.json`、`scored-full-exec/step.json`、`rtb01-peripheral-exec/step.json`；历史 14/15 锚点与本 run 路线 B 15/15 rtb01 的设计 PDB 均只读复制到本目录。
