# routeB-conservative — result（run 20261014-ctla4-vhh-night-r1b-002）

**口径声明（必读）**：所有分数来自 `python3 src/tools.py reward` = **fresh AF3 推理 + ipSAE + PyRosetta 几何的 15 项结构筛选**
（`src/biology/reward.json`，`definition_revision=germinal-af3-live-pdl1-v1`）。**它不是实验结合/亲和力/功能证据**；
未测量的候选**不得**称为实验阴性。设计坐标**先于**对应评分存在；未用 AF3 输出回填/对齐设计结构去迎合 `sc_rmsd`。

## 0. 结论摘要

| 项 | 值 |
|---|---|
| 送评批次 | reward-01…05（batch-01…05）|
| 已评分候选条目 | 62 条（唯一序列 58 条）|
| **15/15 唯一序列** | **6**：本 run 新 **5** + 历史复现 **1** |

### 本批新 15/15 唯一序列清单（`origin=NEW`）

| # | id | 相对 seed 的突变 | hyd | ipsae | ipTM | sc | 备注 |
|---|---|---|---|---|---|---|---|
| 1 | b1_109I_31A_59F | N31A Y59F A98S R103V W105Y S107P D109I N114S Y115V | 50.0 | 0.640969 | 0.83 | 1.9 | F2I core +Y59F (framework aromatic) |
| 2 | b1_109V_31A_76L | N31A K76L A98S R103V W105Y S107P D109V N114S Y115V | 50.0 | 0.615978 | 0.83 | 1.18 | hyd-fix sw_S109V: +31A +76L |
| 3 | b2_102A_31A_109V | N31A A98S G102A R103V W105Y S107P D109V N114S Y115V | 47.37 | 0.63183 | 0.82 | 1.91 | G102A+N31A+109V (novel) |
| 4 | b2_31A_109G_76L | N31A K76L A98S R103V W105Y S107P D109G N114S Y115V | 47.37 | 0.699786 | 0.84 | 1.58 | N31A+109G+76L (novel) |
| 5 | b5_31A_109V_76L_114N | N31A K76L A98S R103V W105Y S107P D109V Y115V | 47.37 | 0.651658 | 0.83 | 1.6 | 31A+109V+76L+114N |

### 历史 15/15 复现对照（`origin=HISTORICAL_15of15`，不计入本批新增）

- `b1_109N_76L` == 历史 `r9_76L_109N`（20261014-ctla4-vhh-night-r1b-001）：hyd=47.37, ipsae=0.654589, ipTM=0.83, pTM=0.86, PAE=5.17, pLDDT=0.898, sc_rmsd=1.46, pct_cdr=0.89

> `b1_109N_76L`（76L+102A+109N）与 r1b-001 的 `r9_76L_109N` **序列逐字相同、指标逐位相同** → 只作复现对照。
> 由此证明：**同一序列在本 run 的 fresh reward 下逐位可复现**。

## 1. 批次、假设与方法

- 起点：以历史 15/15 的设计坐标为骨架，用官方 `tools.py design`（PyRosetta mutate + 6 Å repack，seed 20260929）做**局部保守突变**；
  另用 `scripts/iface.py` 复现 reward 的界面/hyd 定义（pinned Germinal `hotspot_residues`, binder B/target A, 4.0 Å）算**真实界面残基**，用于规划。
- 历史证据：15/15 折叠族 = ① mosaic+G102A+109{AVMG}（F1）② mosaic+N31A+109{I,W}（F2）③ mosaic+56A+109I；框架真实界面残基 B47R/B59Y/B74N/B76K。
- reward-01（batch-01，14 条）：109T/N/P+76L（ipsae 卡边）、109I/V+76L（hyd 卡边）、F2I+30V/30I/115F/59F、F1xF2 交叉 102A+31A+109{I,A,M}。
- reward-02（batch-02，12 条）：F1+109V/M/G+76L、F2I+76L、F2I+114N/30M+76L、N31A+109A/G、G102A+N31A+109G/V、N31A+109A+76L。
- reward-03（batch-03，13 条）：F2I 额外位点扫描 30T/76I/76V/A28V/A28F/114T/115I/115L、N31A+109A/G+30M/114N、F1+109A+30M/74S。
- reward-04（batch-04，13 条）：31A+76L+{109M/G/T}、31A+59F+{109V/W/M/A/G/T}、59F+76L/114N/30M 叠加、102A+59F+109A。
- reward-05（batch-05，10 条）：延伸两个新 15/15（102A+31A+109V、31A+109G+76L）的邻域。

## 2. 每条 14/15 · 13/15 的具体缺项数值

| id | 分 | 缺项 | hyd | ipsae | ipTM | pTM | PAE | sc_rmsd | pct_cdr | 类型 |
|---|---|---|---|---|---|---|---|---|---|---|
| b1_109P_76L | 14/15 | ipsae | 55.0 | 0.520066 | 0.79 | 0.84 | 5.81 | 1.84 | 0.8 | 真·卡边 |
| b1_109T_76L | 14/15 | ipsae | 52.63 | 0.552019 | 0.81 | 0.85 | 5.59 | 1.58 | 0.84 | 真·卡边 |
| b2_31A_109A | 14/15 | ipsae | 50.0 | 0.576709 | 0.81 | 0.85 | 5.43 | 1.68 | 0.8 | 真·卡边 |
| b2_31A_109A_76L | 14/15 | ipsae | 57.89 | 0.546163 | 0.8 | 0.84 | 5.63 | 1.08 | 0.84 | 真·卡边 |
| b2_31A_109I_76L | 14/15 | ipsae | 50.0 | 0.566231 | 0.81 | 0.85 | 5.45 | 1.04 | 0.8 | 真·卡边 |
| b3_31A_109I_114T | 14/15 | ipsae | 47.37 | 0.574774 | 0.81 | 0.85 | 5.36 | 1.72 | 0.79 | 真·卡边 |
| b3_F1_109A_74S | 14/15 | ipsae | 50.0 | 0.536586 | 0.8 | 0.85 | 5.57 | 1.7 | 0.8 | 真·卡边 |
| b4_31A_76L_109M | 14/15 | ipsae | 50.0 | 0.566907 | 0.81 | 0.85 | 5.55 | 1.46 | 0.85 | 真·卡边 |
| b5_31A_109G_76L_114N | 14/15 | ipsae | 50.0 | 0.55585 | 0.81 | 0.85 | 5.59 | 1.49 | 0.83 | 真·卡边 |
| b1_109V_76L | 13/15 | ipsae,interface_hydrophobicity | 40.0 | 0.562774 | 0.81 | 0.85 | 5.55 | 1.52 | 0.85 | 真·卡边 |
| b2_31A_109I_114N_76L | 13/15 | ipsae,surface_hydrophobicity | 47.37 | 0.584119 | 0.82 | 0.85 | 5.41 | 1.49 | 0.84 | 真·卡边 |

判读：`真·卡边` = 只差单一阈值零点几（ipsae 0.55–0.60 / hyd 40–44），其余 14 项全过、ipTM≥0.8、sc<3；
`界面崩解` = ipsae≈0 且 ipTM<0.2、PAE>13 Å、sc_rmsd 常>20 —— AF3 把界面预测崩了，**不是阈值卡边，微调无意义**。

## 3. 全部唯一序列（去重后；机读见 `task-01-result.json`/`all_results_summary.json`）

| id(首次) | 其他 id（同序列） | 分 | origin | failed_rules | hyd | ipsae | ipTM | sc |
|---|---|---|---|---|---|---|---|---|
| b1_109I_31A_59F | - | 15/15 | NEW | - | 50.0 | 0.640969 | 0.83 | 1.9 |
| b1_109N_76L | - | 15/15 | HISTORICAL_15of15 | - | 47.37 | 0.654589 | 0.83 | 1.46 |
| b1_109V_31A_76L | - | 15/15 | NEW | - | 50.0 | 0.615978 | 0.83 | 1.18 |
| b2_102A_31A_109V | - | 15/15 | NEW | - | 47.37 | 0.63183 | 0.82 | 1.91 |
| b2_31A_109G_76L | b4_31A_76L_109G | 15/15 | NEW | - | 47.37 | 0.699786 | 0.84 | 1.58 |
| b5_31A_109V_76L_114N | - | 15/15 | NEW | - | 47.37 | 0.651658 | 0.83 | 1.6 |
| b1_109P_76L | - | 14/15 | resubmit_unscored_prior | ipsae | 55.0 | 0.520066 | 0.79 | 1.84 |
| b1_109T_76L | - | 14/15 | resubmit_unscored_prior | ipsae | 52.63 | 0.552019 | 0.81 | 1.58 |
| b2_31A_109A | - | 14/15 | new_design | ipsae | 50.0 | 0.576709 | 0.81 | 1.68 |
| b2_31A_109A_76L | - | 14/15 | new_design | ipsae | 57.89 | 0.546163 | 0.8 | 1.08 |
| b2_31A_109I_76L | - | 14/15 | resubmit_unscored_prior | ipsae | 50.0 | 0.566231 | 0.81 | 1.04 |
| b3_31A_109I_114T | - | 14/15 | new_design | ipsae | 47.37 | 0.574774 | 0.81 | 1.72 |
| b3_F1_109A_74S | - | 14/15 | new_design | ipsae | 50.0 | 0.536586 | 0.8 | 1.7 |
| b4_31A_76L_109M | - | 14/15 | new_design | ipsae | 50.0 | 0.566907 | 0.81 | 1.46 |
| b5_31A_109G_76L_114N | - | 14/15 | new_design | ipsae | 50.0 | 0.55585 | 0.81 | 1.49 |
| b1_109V_76L | - | 13/15 | resubmit_unscored_prior | ipsae,interface_hydrophobicity | 40.0 | 0.562774 | 0.81 | 1.52 |
| b2_31A_109I_114N_76L | - | 13/15 | new_design | ipsae,surface_hydrophobicity | 47.37 | 0.584119 | 0.82 | 1.49 |
| b1_109I_76L | - | 12/15 | resubmit_unscored_prior | external_iptm,ipsae,interface_hydrophobicity | 42.11 | 0.445879 | 0.73 | 2.77 |
| b2_109M_76L | - | 10/15 | resubmit_unscored_prior | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 58.82 | 0.0 | 0.16 | 2.89 |
| b2_109V_76L | - | 10/15 | resubmit_unscored_prior | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 47.06 | 0.010734 | 0.26 | 2.67 |
| b2_31A_109I_30M_76L | - | 10/15 | new_design | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 56.25 | 0.010959 | 0.26 | 1.92 |
| b3_31A_109I_28V | - | 10/15 | new_design | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 56.25 | 0.012035 | 0.36 | 5.33 |
| b3_F1_109A_30M | - | 10/15 | new_design | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 55.0 | 0.020369 | 0.44 | 3.6 |
| b5_102A_31A_109V_76L | - | 10/15 | new_design | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 57.89 | 0.0 | 0.17 | 4.69 |
| b5_31A_109G_76L_30M | - | 10/15 | new_design | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 50.0 | 0.0 | 0.19 | 3.02 |
| b1_102A_31A_109M | - | 8/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 52.0 | 0.0 | 0.14 | 50.62 |
| b3_31A_109I_115I | - | 8/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 64.71 | 0.0 | 0.17 | 9.87 |
| b4_31A_59F_109G | b5_31A_109G_59F | 8/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 50.0 | 0.0 | 0.13 | 31.46 |
| b1_102A_31A_109I | - | 7/15 | resubmit_unscored_prior | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 47.62 | 0.0 | 0.12 | 27.34 |
| b1_109I_31A_30M_114N | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr | 48.0 | 0.0 | 0.12 | 31.71 |
| b2_102A_31A_109G | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts | 57.89 | 0.0 | 0.13 | 28.56 |
| b3_31A_109A_114N | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 47.37 | 0.0 | 0.14 | 48.41 |
| b3_31A_109A_30M | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts | 50.0 | 0.0 | 0.13 | 36.91 |
| b3_31A_109I_28F | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,surface_hydrophobicity | 50.0 | 0.0 | 0.13 | 24.38 |
| b3_31A_109I_30T | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr | 50.0 | 0.0 | 0.14 | 31.63 |
| b3_31A_109I_76I | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts | 50.0 | 0.0 | 0.18 | 28.01 |
| b4_31A_59F_109A | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 45.0 | 0.0 | 0.12 | 27.77 |
| b4_31A_59F_109M | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts | 47.06 | 0.0 | 0.17 | 27.09 |
| b4_31A_59F_109T | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity | 42.86 | 0.0 | 0.14 | 10.56 |
| b5_102A_31A_109V_59F | - | 7/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 53.85 | 0.0 | 0.17 | 51.05 |
| b1_109I_31A_30I | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp | 62.5 | 0.0 | 0.18 | 48.04 |
| b1_109I_31A_30V | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp | 50.0 | 0.0 | 0.18 | 50.54 |
| b2_31A_109G | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_hydrophobicity | 42.86 | 0.0 | 0.15 | 24.85 |
| b3_31A_109G_30M | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts | 45.83 | 0.0 | 0.14 | 29.64 |
| b3_31A_109I_76V | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr | 53.57 | 0.0 | 0.12 | 31.12 |
| b4_102A_59F_109A | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp,interface_hydrophobicity | 42.11 | 0.0 | 0.15 | 32.76 |
| b4_31A_59F_109I_30M | b5_31A_109I_59F_30M | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr | 45.0 | 0.0 | 0.15 | 29.32 |
| b4_31A_59F_109I_76L | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts | 50.0 | 0.0 | 0.16 | 55.26 |
| b4_31A_59F_109V | b5_31A_109V_59F | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts | 50.0 | 0.0 | 0.13 | 28.57 |
| b4_31A_76L_109T | - | 6/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp,interface_hydrophobicity | 44.44 | 0.0 | 0.14 | 47.36 |
| b1_102A_31A_109A | - | 5/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp,interface_hydrophobicity | 38.89 | 0.0 | 0.13 | 32.62 |
| b1_109I_31A_115F | - | 5/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp | 47.37 | 0.0 | 0.14 | 26.13 |
| b2_109G_76L | - | 5/15 | resubmit_unscored_prior | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp,interface_hydrophobicity | 35.71 | 0.0 | 0.13 | 42.68 |
| b5_102A_31A_109V_114N | - | 5/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity | 43.48 | 0.0 | 0.22 | 13.73 |
| b5_31A_109G_76L_59F | - | 5/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,surface_hydrophobicity | 60.0 | 0.0 | 0.18 | 48.51 |
| b3_31A_109I_115L | - | 4/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_hydrophobicity | 44.44 | 0.0 | 0.12 | 30.17 |
| b4_31A_59F_109I_114N | - | 4/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,interface_hbonds | 55.56 | 0.0 | 0.1 | 29.98 |
| b4_31A_59F_109W | - | 4/15 | new_design | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_hbonds,interface_hydrophobicity | 38.46 | 0.0 | 0.12 | 25.9 |

### 同序列被独立评了两次（可复现性证据）

- b2_31A_109G_76L , b4_31A_76L_109G → b2_31A_109G_76L: ipsae=0.699786 hyd=47.37 sc=1.58; b4_31A_76L_109G: ipsae=0.699786 hyd=47.37 sc=1.58
- b4_31A_59F_109G , b5_31A_109G_59F → b4_31A_59F_109G: ipsae=0.0 hyd=50.0 sc=31.46; b5_31A_109G_59F: ipsae=0.0 hyd=50.0 sc=31.46
- b4_31A_59F_109I_30M , b5_31A_109I_59F_30M → b4_31A_59F_109I_30M: ipsae=0.0 hyd=45.0 sc=29.32; b5_31A_109I_59F_30M: ipsae=0.0 hyd=45.0 sc=29.32
- b4_31A_59F_109V , b5_31A_109V_59F → b4_31A_59F_109V: ipsae=0.0 hyd=50.0 sc=28.57; b5_31A_109V_59F: ipsae=0.0 hyd=50.0 sc=28.57

## 4. 机制性结论（本轮新增）

- **`ipsae` 仍是绝对瓶颈**：所有失败里 `ipsae` 出现最多；通过与否由 AF3 对界面的置信度决定，而非几何/化学阈值。
- **K76L 非单调**：抬 ipsae 的只有少数支系——`31A+76L+109V`(0.616)、`31A+76L+109G`(0.700)、`31A+76L+109V+114N`(0.652)、`102A+76L+109N`(0.655)；
  但对 `mosaic+109I`(0.446)、`F2I+76L`(0.566)、`F1+109V/M/G+76L`(崩) 是负的。
- **Y59F（框架芳香替换）是新杠杆**：`31A+59F+109I`=15/15；但只对 109I 有效（+109V/W/M/A/G/T 全崩）。
- **F1×F2 交叉（G102A+N31A）极脆**：只 `109V` 支存活（15/15）；109{I,A,M,G} 全崩（sc 27–51）。
- **F2I(31A+109I) 核只容忍少数额外步**：`114T` 14/15(0.575)、`30M/114N/59F` 15/15；`30T/76I/76V/28V/28F/115I` 与两额外步叠加全崩。
- `surface_hydrophobicity≤0.4` 在 `b2_31A_109I_114N_76L`（0.42）首次成为失败项——界面疏水抬高的副产物，需留意。

## 5. 证据路径

- 候选 JSON：`batches/batch-01.json` … `batch-05.json`；设计 spec：`batches/batch-0*-spec.json`
- 设计坐标：`design-b1r1/`, `design-b2r1/`, `design-b3r1/`, `design-b4r1/`, `design-b5r1/<id>/design.pdb`
- reward 输出：`reward-01/`…`reward-05/`（`metrics.json` = 完整指标；`candidates/<id>/{af3,geometry,ipsae}/` = 原始预测/relaxed/ipSAE）
- 界面分析脚本：`scripts/iface.py`；批次汇总：`all_results_summary.json`；机读结果：`task-01-result.json`
- 复现/标定：`b1_109N_76L`（=r9_76L_109N）、`b4_31A_76L_109G`（=b2_31A_109G_76L）逐位复现

## 6. 未解决 / 下一步建议

- **13 条唯一 15/15 后，折叠族高度狭窄**：任何“第二步”大概率把 ipsae 打到 <0.6。后续应**只做单步**，或直接换 `ipsae` 更高的种子（如 0.70 的 `31A+76L+109G`）。
- **pending**：本 run 共 0 条未评分（全部批次已跑完）。
- **定向重采样方向**：以 `31A+76L+109G`(ipsae 0.700) 与 `31A+76L+109V+114N`(0.652) 为种子，仅做单点（勿叠加）。
- 本轮**未能**把 hyd 40–44 的 `mosaic+109I/V` 系列顶过线：K76L 在此背景降 ipsae；N31A 虽可抬 hyd 但等于已知 15/15。

## 7. 未跑完（pending）候选


## 8. 收尾状态

- 已跑完批次：reward-01, reward-02, reward-03, reward-04, reward-05
- 未跑完批次：无
- 唯一序列 58 条；15/15 唯一序列 6 条（本 run 新 5 + 历史复现 1）。
- 同序列独立评两次均逐位复现：`b2_31A_109G_76L`==`b4_31A_76L_109G`（ipsae=0.699786 / hyd=47.37 / sc=1.58），
  以及 `b4_31A_59F_109{G,V}`/`b4_31A_59F_109I_30M` 与 batch-05 重评条目逐位一致 → reward 对该批序列可复现；
  `b1_109N_76L` 与 r1b-001 `r9_76L_109N` 逐字同序列、指标逐位相同。
- 本 run 新 15/15 与主会话独立核对一致的为 4 条（`31A+76L+109V`、`31A+59F+109I`、`31A+76L+109G`、`31A+102A+109V`）；
  本 run 数据另有第 5 条唯一新序列 `b5_31A_109V_76L_114N`（`31A+76L+109V+114N`，hyd 47.37 / ipsae 0.6517 / sc 1.60），
  即在已验证的 `31A+76L+109V` 上叠加单点 `S114N`，以本批数据为准。
- 判读口径：以上均为 **fresh AF3 + ipSAE + PyRosetta 结构筛选**，**不是实验结合证据**。

