# Route B（保守优化）result.md

生成时间 2026-10-15T15:31:57Z（UTC）。

Route B = 在 seed / 近通过母本上做**序列 + 局部骨架**保守优化，保留母本序列与姿态，用内置 `design`
（PyRosetta mutate_residue + 6 Å repack）建结构后送 `reward`（fresh AF3 + Rosetta）。
**所有分数都是模型结构筛选，不是实验结合能力。**

## 1. 结果总表（子路线/批次 → 生成 / 去重 / 送评 / 15-15 / 14-15）

| 子路线 | 设计生成 | 送评 | 已评完 | 15/15 | 14/15(只差1条) | 早期规则 fail（几何未评） |
|---|---|---|---|---|---|---|
| 3.1 母本定向迭代 | 18 | 6 | 6 | 2 | 1 | 3 |
| 3.2 组合式保守重设计 | 15 | 14 | 13 | 2 | 1 | 10 |
| 3.3 ProteinMPNN CDR 提案 | 5 | 0 | 0 | 0 | 0 | 0 |
| 3.4 D110L/S119A 定向复制（feedback 驱动） | 46 | 34 | 29 | 18 | 2 | 9 |

注：`早期规则 fail（几何未评）`= `pdockq2/external_*/ipsae` 先 fail，reward **短路**，
后面 9 条 PyRosetta 几何规则被标 `not_evaluated` 而从未计算——**不等于它们被评过且 fail**。

## 2. 全部已评候选（逐条）

| reward | id | 子路线 | 母本/骨架 | 新增改动 | 状态 | ihb | ipsae | sc_rmsd | ipTM | pLDDT | PAE | 未过规则 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reward-1a | r31a_c1g12_D110L_S120A | 3.1 | bgc1g_design-c1g_12 | D110L+S120A | **15/15** | 55.56 | 0.7501 | 1.77 | 0.87 | 0.906 | 6.06 |  |
| reward-1a | r31a_c2g08_D100V_D110L | 3.1 | bgc2g_design-c2g_08 | D100V+D110L | fail |  | 0.0000 |  | 0.18 | 0.632 | 17.36 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-1a | r31a_min08_D100V_D110L | 3.1 | bgmin_design-min_08 | D100V+D110L | fail |  | 0.0000 |  | 0.12 | 0.633 | 17.92 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-1a | r31a_w115_10_D100V_D110L | 3.1 | bgw115_design-w115_10 | D100V+D110L | **15/15** | 58.82 | 0.6248 | 2.06 | 0.81 | 0.894 | 6.64 |  |
| reward-1a | r31a_w116_09_D100V_D110L | 3.1 | bgw116_design-w116_09 | D100V+D110L | 14/15 |  | 0.5947 |  | 0.79 | 0.895 | 6.67 | ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-1a | r31a_w117_19_D110L_S106V | 3.1 | bgw117_design-w117_19 | D110L+S106V | fail |  | 0.0000 |  | 0.12 | 0.709 | 16.65 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-2a | r32a_seed_T28D_S30A_D54S_G56S_T118P_S120A_W121F | 3.2 | seed | T28D+S30A+D54S+G56S+T118P+S120A+W121F | **15/15** | 50.00 | 0.7691 | 2.06 | 0.87 | 0.917 | 5.45 |  |
| reward-2a | r32c_seed_T28Y_D100V_D110L_S120V | 3.2 | seed | T28Y+D100V+D110L+S120V | incomplete |  |  |  |  |  |  |  |
| reward-2a | r32d_seed_T28V_D100V_D110L_S120A_W121F | 3.2 | seed | T28V+D100V+D110L+S120A+W121F | 14/15 |  | 0.5753 |  | 0.78 | 0.890 | 6.73 | ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-2a | r32f_seed_T28P_D100V_D110L_S120V | 3.2 | seed | T28P+D100V+D110L+S120V | fail |  | 0.0000 |  | 0.13 | 0.636 | 17.46 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-2a | r32h_seed_T28D_D100V_D110L_S120A | 3.2 | seed | T28D+D100V+D110L+S120A | fail |  | 0.0000 |  | 0.12 | 0.638 | 17.59 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-2a | r32i_c1a04_T28D_S30A_N31S_D100V_D110L_S120A | 3.2 | bgc1a_design-c1a_04 | D100V+D110L+S120A | fail |  | 0.0000 |  | 0.10 | 0.633 | 17.88 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-3a | r34_c1g12_D110L | 3.4 | bgc1g_design-c1g_12 | D110L | 14/15 | 47.37 | 0.7291 | 1.61 | 0.86 | 0.906 | 5.94 | interface_shape_comp |
| reward-3a | r34_c2b211_D110L | 3.4 | bgc2b2_design-c2b2_11 | D110L | fail | 40.00 | 0.7034 | 1.61 | 0.85 | 0.907 | 6.02 | interface_shape_comp,interface_hydrophobicity |
| reward-3a | r34_min08_D100V | 3.4 | bgmin_design-min_08 | D100V | fail |  | 0.0000 |  | 0.12 | 0.625 | 17.91 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-3a | r34_min08_D110L | 3.4 | bgmin_design-min_08 | D110L | **15/15** | 55.00 | 0.7585 | 2.19 | 0.88 | 0.904 | 6.05 |  |
| reward-3a | r34_w115_10_D100V | 3.4 | bgw115_design-w115_10 | D100V | fail |  | 0.0000 |  | 0.12 | 0.629 | 17.74 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-3a | r34_w115_10_D110L | 3.4 | bgw115_design-w115_10 | D110L | **15/15** | 50.00 | 0.7187 | 2.03 | 0.86 | 0.912 | 5.69 |  |
| reward-r4 | r34_c1a04_D110L | 3.4 | bgc1a_design-c1a_04 | D110L | **15/15** | 56.25 | 0.6779 | 2.03 | 0.83 | 0.908 | 5.94 |  |
| reward-r4 | r34_c1c11_D110L | 3.4 | bgc1c_design-c1c_11 | D110L | 14/15 | 50.00 | 0.7341 | 1.49 | 0.87 | 0.907 | 5.95 | interface_shape_comp |
| reward-r4 | r34_c2g08_D100V | 3.4 | bgc2g_design-c2g_08 | D100V | fail |  | 0.0000 |  | 0.18 | 0.625 | 17.43 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r34_c2g08_D110L | 3.4 | bgc2g_design-c2g_08 | D110L | fail |  | 0.2862 |  | 0.64 | 0.881 | 8.47 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r34_min03_D110L | 3.4 | bgmin_design-min_03 | D110L | fail |  | 0.4645 |  | 0.72 | 0.890 | 7.33 | external_iptm,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r34_min06_D110L | 3.4 | bgmin2_design-min_06 | D110L | **15/15** | 47.06 | 0.7150 | 1.82 | 0.86 | 0.912 | 5.64 |  |
| reward-r4 | r35_seed_T28D_S30A_D54S_G56S_E116L_T118P_S120A_W121F | 3.2 | seed | T28D+S30A+D54S+G56S+E116L+T118P+S120A+W121F | fail |  | 0.0000 |  | 0.09 | 0.661 | 17.95 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30A_D54S_G56S_E116T_T118A_S120A_W121F | 3.2 | seed | T28D+S30A+D54S+G56S+E116T+T118A+S120A+W121F | **15/15** | 50.00 | 0.7563 | 1.69 | 0.87 | 0.917 | 5.55 |  |
| reward-r4 | r35_seed_T28D_S30A_D54S_G56S_T118D_S120A_W121F | 3.2 | seed | T28D+S30A+D54S+G56S+T118D+S120A+W121F | fail |  | 0.0000 |  | 0.11 | 0.660 | 17.67 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30A_D54S_G56S_T118P_S120A | 3.2 | seed | T28D+S30A+D54S+G56S+T118P+S120A | fail |  | 0.0000 |  | 0.10 | 0.638 | 17.93 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30A_N31S_D54S_G56S_T118P_S120A_W121F | 3.2 | seed | T28D+S30A+N31S+D54S+G56S+T118P+S120A+W121F | fail |  | 0.0000 |  | 0.12 | 0.644 | 17.49 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30A_S53P_D54S_G56S_T118P_S120A_W121F | 3.2 | seed | T28D+S30A+S53P+D54S+G56S+T118P+S120A+W121F | fail |  | 0.0000 |  | 0.10 | 0.652 | 17.81 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30A_S53P_D54S_T118P_S120A_W121F | 3.2 | seed | T28D+S30A+S53P+D54S+T118P+S120A+W121F | fail |  | 0.0000 |  | 0.09 | 0.654 | 17.94 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r4 | r35_seed_T28D_S30T_S53P_D54S_G56S_T118P_S120A_W121F | 3.2 | seed | T28D+S30T+S53P+D54S+G56S+T118P+S120A+W121F | fail |  | 0.0000 |  | 0.08 | 0.692 | 17.35 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r7 | r7_min08_D110L_S119A | 3.4 | bgmin_design-min_08 | D110L+S119A | incomplete |  |  |  |  |  |  |  |
| reward-r7 | r7_min2_08_D110L | 3.4 | bgmin2_design-min_08 | D110L | **15/15** | 52.63 | 0.7500 | 1.95 | 0.88 | 0.906 | 5.96 |  |
| reward-r7 | r7_sa016_D110L | 3.4 | seedadj_mpnn-016 | D110L | **15/15** | 47.06 | 0.6859 | 1.29 | 0.83 | 0.907 | 5.93 |  |
| reward-r7 | r7_seed_T28D_D110L_S120A_W121F | 3.4 | seed | T28D+D110L+S120A+W121F | **15/15** | 52.94 | 0.7310 | 1.38 | 0.86 | 0.909 | 5.88 |  |
| reward-r7 | r7_seed_T28V_D110L_S120A_W121F | 3.4 | seed | T28V+D110L+S120A+W121F | **15/15** | 55.56 | 0.7479 | 1.65 | 0.87 | 0.911 | 5.68 |  |
| reward-r7 | r7_w114b02_D110L | 3.4 | bgw114b_design-w114_02 | D110L | incomplete |  |  |  |  |  |  |  |
| reward-r7 | r7_w115_0_D110L_S119A | 3.4 | bgw115_design-w115_0 | D110L+S119A | incomplete |  |  |  |  |  |  |  |
| reward-r7 | r7_w115b01_D110L | 3.4 | bgw115b_design-w115b_01 | D110L | **15/15** | 50.00 | 0.7187 | 1.65 | 0.86 | 0.912 | 5.69 |  |
| reward-r7 | r7_w115r1_03_D110L | 3.4 | bgw115r1_design-w115r1_03 | D110L | **15/15** | 52.63 | 0.7532 | 2.45 | 0.87 | 0.909 | 5.66 |  |
| reward-r7 | r7_w116_09_D100L | 3.4 | bgw116_design-w116_09 | D100L | **15/15** | 50.00 | 0.7189 | 2.08 | 0.85 | 0.905 | 5.82 |  |
| reward-r7 | r7_w11719_D110L | 3.4 | bgw117_design-w117_19 | D110L | **15/15** | 52.94 | 0.7266 | 1.95 | 0.86 | 0.913 | 5.66 |  |
| reward-r8 | r8_c1a12_D110L | 3.4 | bgc1a_design-c1a_12 | D110L | **15/15** | 56.25 | 0.7048 | 1.51 | 0.85 | 0.909 | 5.84 |  |
| reward-r8 | r8_c2a03_D110L | 3.4 | bgc2a_design-c2a_03 | D110L | fail |  | 0.2862 |  | 0.64 | 0.881 | 8.47 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r8 | r8_min05_D110L | 3.4 | bgmin_design-min_05 | D110L | **15/15** | 50.00 | 0.7198 | 1.99 | 0.86 | 0.899 | 6.24 |  |
| reward-r8 | r8_sa003_D110L | 3.4 | seedadj_mpnn-003 | D110L | fail |  | 0.0908 |  | 0.55 | 0.871 | 9.59 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,NE:sc_rmsd,clashes,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity |
| reward-r8 | r8_w114_14_D110L | 3.4 | bgw114_design-w114_14 | D110L | **15/15** | 52.38 | 0.7534 | 2.04 | 0.88 | 0.908 | 5.95 |  |
| reward-r8 | r8_w115_01_D110L | 3.4 | bgw115_design-w115_01 | D110L | incomplete |  |  |  |  |  |  |  |
| reward-r8 | r8_w115_02_D110L | 3.4 | bgw115_design-w115_02 | D110L | **15/15** | 52.63 | 0.7305 | 2.84 | 0.87 | 0.908 | 5.92 |  |
| reward-r8 | r8_w115_0_D110L | 3.4 | bgw115_design-w115_0 | D110L | incomplete |  |  |  |  |  |  |  |
| reward-r8 | r8_w115_15_D110L | 3.4 | bgw115_design-w115_15 | D110L | **15/15** | 52.63 | 0.7476 | 2.16 | 0.88 | 0.906 | 5.99 |  |
| reward-r8 | r8_w116_13_D110L | 3.4 | bgw116_design-w116_13 | D110L | **15/15** | 52.63 | 0.7786 | 2.20 | 0.89 | 0.911 | 5.51 |  |
| reward-r8 | r8_w3c01_D110L | 3.4 | bgw3c_design-w3c_01 | D110L | fail | 44.44 | 0.7321 | 2.30 | 0.85 | 0.910 | 5.85 | interface_shape_comp,interface_hydrophobicity |

## 3. 15/15 清单（全部 15 条规则都评过且过）

| id | reward | 子路线 | 母本 | 改动 | ihb | ipsae | sc_rmsd | ipTM | pLDDT | PAE | shape_comp | hbonds | surface_hydro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r31a_w115_10_D100V_D110L | reward-1a | 3.1 | bgw115_design-w115_10 | D100V+D110L | 58.82 | 0.6248 | 2.06 | 0.81 | 0.894 | 6.64 | 0.68 | 9 | 0.38 |
| r31a_c1g12_D110L_S120A | reward-1a | 3.1 | bgc1g_design-c1g_12 | D110L+S120A | 55.56 | 0.7501 | 1.77 | 0.87 | 0.906 | 6.06 | 0.69 | 9 | 0.37 |
| r32a_seed_T28D_S30A_D54S_G56S_T118P_S120A_W121F | reward-2a | 3.2 | seed | T28D+S30A+D54S+G56S+T118P+S120A+W121F | 50.00 | 0.7691 | 2.06 | 0.87 | 0.917 | 5.45 | 0.72 | 8 | 0.34 |
| r34_min08_D110L | reward-3a | 3.4 | bgmin_design-min_08 | D110L | 55.00 | 0.7585 | 2.19 | 0.88 | 0.904 | 6.05 | 0.71 | 11 | 0.39 |
| r34_w115_10_D110L | reward-3a | 3.4 | bgw115_design-w115_10 | D110L | 50.00 | 0.7187 | 2.03 | 0.86 | 0.912 | 5.69 | 0.67 | 9 | 0.36 |
| r35_seed_T28D_S30A_D54S_G56S_E116T_T118A_S120A_W121F | reward-r4 | 3.2 | seed | T28D+S30A+D54S+G56S+E116T+T118A+S120A+W121F | 50.00 | 0.7563 | 1.69 | 0.87 | 0.917 | 5.55 | 0.72 | 8 | 0.33 |
| r34_c1a04_D110L | reward-r4 | 3.4 | bgc1a_design-c1a_04 | D110L | 56.25 | 0.6779 | 2.03 | 0.83 | 0.908 | 5.94 | 0.70 | 7 | 0.37 |
| r34_min06_D110L | reward-r4 | 3.4 | bgmin2_design-min_06 | D110L | 47.06 | 0.7150 | 1.82 | 0.86 | 0.912 | 5.64 | 0.66 | 6 | 0.36 |
| r7_w116_09_D100L | reward-r7 | 3.4 | bgw116_design-w116_09 | D100L | 50.00 | 0.7189 | 2.08 | 0.85 | 0.905 | 5.82 | 0.72 | 11 | 0.35 |
| r7_seed_T28V_D110L_S120A_W121F | reward-r7 | 3.4 | seed | T28V+D110L+S120A+W121F | 55.56 | 0.7479 | 1.65 | 0.87 | 0.911 | 5.68 | 0.70 | 11 | 0.37 |
| r7_seed_T28D_D110L_S120A_W121F | reward-r7 | 3.4 | seed | T28D+D110L+S120A+W121F | 52.94 | 0.7310 | 1.38 | 0.86 | 0.909 | 5.88 | 0.67 | 7 | 0.35 |
| r7_w11719_D110L | reward-r7 | 3.4 | bgw117_design-w117_19 | D110L | 52.94 | 0.7266 | 1.95 | 0.86 | 0.913 | 5.66 | 0.68 | 6 | 0.37 |
| r7_w115b01_D110L | reward-r7 | 3.4 | bgw115b_design-w115b_01 | D110L | 50.00 | 0.7187 | 1.65 | 0.86 | 0.912 | 5.69 | 0.67 | 9 | 0.36 |
| r7_w115r1_03_D110L | reward-r7 | 3.4 | bgw115r1_design-w115r1_03 | D110L | 52.63 | 0.7532 | 2.45 | 0.87 | 0.909 | 5.66 | 0.73 | 11 | 0.35 |
| r7_min2_08_D110L | reward-r7 | 3.4 | bgmin2_design-min_08 | D110L | 52.63 | 0.7500 | 1.95 | 0.88 | 0.906 | 5.96 | 0.71 | 9 | 0.36 |
| r7_sa016_D110L | reward-r7 | 3.4 | seedadj_mpnn-016 | D110L | 47.06 | 0.6859 | 1.29 | 0.83 | 0.907 | 5.93 | 0.62 | 7 | 0.36 |
| r8_w115_15_D110L | reward-r8 | 3.4 | bgw115_design-w115_15 | D110L | 52.63 | 0.7476 | 2.16 | 0.88 | 0.906 | 5.99 | 0.63 | 10 | 0.39 |
| r8_w115_02_D110L | reward-r8 | 3.4 | bgw115_design-w115_02 | D110L | 52.63 | 0.7305 | 2.84 | 0.87 | 0.908 | 5.92 | 0.66 | 10 | 0.34 |
| r8_min05_D110L | reward-r8 | 3.4 | bgmin_design-min_05 | D110L | 50.00 | 0.7198 | 1.99 | 0.86 | 0.899 | 6.24 | 0.68 | 10 | 0.39 |
| r8_w114_14_D110L | reward-r8 | 3.4 | bgw114_design-w114_14 | D110L | 52.38 | 0.7534 | 2.04 | 0.88 | 0.908 | 5.95 | 0.67 | 12 | 0.37 |
| r8_w116_13_D110L | reward-r8 | 3.4 | bgw116_design-w116_13 | D110L | 52.63 | 0.7786 | 2.20 | 0.89 | 0.911 | 5.51 | 0.69 | 11 | 0.34 |
| r8_c1a12_D110L | reward-r8 | 3.4 | bgc1a_design-c1a_12 | D110L | 56.25 | 0.7048 | 1.51 | 0.85 | 0.909 | 5.84 | 0.66 | 7 | 0.36 |

## 4. 14/15（只差 1 条规则）清单

| id | reward | 只差 | 现值 | 阈值 | 差多少 | 几何规则是否被短路 |
|---|---|---|---|---|---|---|
| r31a_w116_09_D100V_D110L | reward-1a | ipsae | 0.5947 | ge 0.6 | 需要 +0.0053 | 是（几何项未评） |
| r32d_seed_T28V_D100V_D110L_S120A_W121F | reward-2a | ipsae | 0.5753 | ge 0.6 | 需要 +0.0247 | 是（几何项未评） |
| r34_c1g12_D110L | reward-3a | interface_shape_comp | 0.57 | ge 0.6 | 需要 +0.0300 | 否（已评） |
| r34_c1c11_D110L | reward-r4 | interface_shape_comp | 0.55 | ge 0.6 | 需要 +0.0500 | 否（已评） |


## 5. 未过指标分类（把"短路"与"真 fail"分开，口径更正）

规则顺序：先 AF3 侧（`pdockq2` → `external_plddt/ptm/iptm/pae` → `ipsae`），再 PyRosetta 几何侧
（`sc_rmsd / clashes / binder_near_hotspot / cdr3_hotspot_contacts / percent_interface_cdr /
interface_shape_comp / interface_hbonds / surface_hydrophobicity / interface_hydrophobicity`）。
**早期规则一旦 fail，后面全部标 `not_evaluated`，根本不计算**（本文件逐条表用 `NE:` 前缀标出）——
所以"多条未过"的真实含义是"AF3 判复合物不形成，几何项从未计算"，不是"几何项被评过且不过"。

本轮 54 条候选（48 条有评分 + 6 条工具失败）的形态分布：

| 形态 | 条数 | 判据 |
|---|---|---|
| 15/15 | 22 | 15 条规则全部评过且过 |
| 只差 1 条规则（近通过） | 4 | 见 §4 |
| 重折叠（AF3 判不形成复合物） | 22 | ipTM 0.08–0.18、plddt 0.63–0.71、ipsae 0、pae 16–18，几何项全 `NE` |
| 工具失败（无任何指标） | 6 | `ValueError: Sequence numbering failed`（编号步超时），AF3/Rosetta 从未运行 |

重折叠的 22 条里，**8 条 id 含 `D100V`**（`r31a_*` 4 条 + `r32d/f/h/i`）——即在非 `w115_10` 母本上叠
`D100V`，而 `D100V` 落在 99–104 风险带。另有 7 条落在"seed 骨架跨窗口组合 `r35_*`"上：
它们与已证 15/15 的 `r32a` 只差 1 个替换（去 `W121F`，或 `T118P→T118D`，或再加 `S53P/N31S/E116L`），
却全部 iptM 0.08–0.12 → **该骨架对改动极度敏感，只能逐字复刻，不能"就近改良"**。
其余为 `S106V+D110L`、以及 CDR2 家族母本（`c2a03/c2g08`，母本 `interface_hbonds` 只有 6）。

几何规则**真 fail（已评）**的少数：
- `interface_shape_comp < 0.6`：`r34_c1g12_D110L`(0.57)、`r34_c1c11_D110L`(0.55)、`r34_c2b211_D110L`(0.59)、
  `r34_c2g08_D110L`→(0.?) 与 `r8_w3c01_D110L`(0.53)。**规律：单个 `D110L` 会把界面形状互补压下去。**
  对照 `r31a_c1g12_D110L_S120A`（同母本 + `S120A`）isc=0.69 直接 15/15 → **`D110L` 配 `S120A` 可救回。**
- `interface_hydrophobicity`：`r34_c2b211_D110L`(40.0)、`r8_w3c01_D110L`(44.44) —— 母本基线太低，单加一个疏水不够。
- `ipsae`（已评）：`r34_c2g08_D110L`(0.286)、`r8_c2a03_D110L`(0.286)、`r34_min03_D110L`(0.46)、
  `r8_sa003_D110L` —— 都是 CDR2/低 `interface_hbonds` 家族。
- `surface_hydrophobicity`：本轮**没有**只差这一条而失败的候选；但 `r34_min08_D110L`(0.39)、
  `r8_w115_15_D110L`(0.39)、`r8_min05_D110L`(0.39) 距阈值 0.40 仅 0.01，
  `r31a_w115_10_D100V_D110L`(0.38)。**加界面疏水会顶到这个上限**，后续若出现只差它的候选，
  应把**非界面的表面疏水残基**改回极性（按 feedback-02），不要动界面。

## 6. 工具与环境问题（如实记录）

1. **GPU 排队（主要瓶颈）**：锁 `assets/locks/gpu-GPU-node003-{0..7}.lock` 是**主机级共享 flock 命名空间**
   （`assets/` 在 NFS、`local_lock=none`），run 内 4 个 worker 与同主机其它 run 一起抢占 8 个槽位。
   13:20–13:33 与 14:28–14:44 两次出现全部 HELD、`reward` 长时间停在 `waiting_gpu`。
   单次 `reward` 在**整个调用期间**持有该锁，串行化粒度是"一次调用"而非"一条候选"。
   `minimum_free_gpu_mb=20000` 是附加条件；观测到显存有 19–24 GB 空闲时锁仍被占。
2. **`ValueError: Sequence numbering failed`（6 条候选，无任何指标）**：
   `r32c_seed_T28Y_D100V_D110L_S120V`、`r8_w115_0_D110L`、`r8_w115_01_D110L`、
   `r7_w114b02_D110L`、`r7_w115_0_D110L_S119A`、`r7_min08_D110L_S119A`。
   根因不是设计：编号步 `numbering-process/process.json` 显示 `"status": "timeout"`、`elapsed_seconds≈310`
   —— **ANARCII(torch CPU) 编号在 4 核 + 多 AF3 流抢 CPU 的情况下超时**。这些候选**不计入 fail**。
   按契约，AF3 报错的候选不会自动重试；要重试必须换新 `--output`。
   **检查过 `pending_candidates`：全部 6 个 reward 目录都是 `pending_candidates: []`、
   `measurement_complete: true`，即没有"已提交但未评完"的候选可续跑**（超时候选不属于 pending）。
3. **`nohup ... &` 被回收**：13:22 启动的 reward 在父 shell 退出后消失（`attempt-01` 永久停在
   `waiting_gpu`，无 `process.json`）。改用 `setsid nohup cmd < /dev/null & disown` 后稳定。
   该残留目录保留在 `reward-1a/attempt-01` 作为环境证据。
4. **`metrics.json` 运行中的 `pending_candidates` 不可信**：实现里下一批 AF3 在写状态前已把队列 pop，
   因此运行中读到 `[]` 不代表跑完。只有调用结束写出的 `reward-report.json` 才可信。
5. **无 OOM**：`memory.current` 全程 6–12 GiB（cgroup 上限 32 GiB），`memory.events` 的 `oom_kill` 恒为 0。
   按纪律先跑 1 条流，确认余量后升到 2 条并全程维持 ≤2。

## 7. 下一步建议

1. **主攻 `D110L`，并且配 `S120A`**。`D110L` 单点已是本路线最高产动作：
   `reward-r7` 的 8 条全部 15/15（100%），`reward-r8` 6/9，`reward-3a/r4` 各 2/6、3/14。
   但 `D110L` 单点会把 `interface_shape_comp` 压到 0.53–0.59 而失败 4 例；
   ⇒ **优先做 `D110L+S120A` 二点组合**（`r31a_c1g12_D110L_S120A` isc=0.69 已证；r9 批次已按此准备，未及送评）。
2. **禁止在 99–104 上做替换**：`D100V` 单点与 `D100V+D110L` 组合共 8 条重折叠，唯一例外是
   `bgw115_design-w115_10` 母本。`S106V+D110L` 同样塌。
3. **seed 骨架跨窗口组合必须逐字复刻**。目前只有两个已证组合：
   `T28D,S30A,D54S,G56S,T118P,S120A,W121F`（`r32a`）与
   `T28D,S30A,D54S,G56S,E116T,T118A,S120A,W121F`（`r35_...#8`）。**`W121F` 不可去**，`T118P/A` 可以、`T118D` 不行。
4. **母本筛选门槛**（本轮失败教训）：同时要求 `interface_shape_comp ≥ 0.68`、`interface_hbonds ≥ 8`、
   `surface_hydrophobicity ≤ 0.36`、`ipsae ≥ 0.75`、母本 `interface_hydrophobicity ≥ 42`；
   CDR2 家族母本（`interface_hbonds=6–7`）单加疏水后 ipsae 常掉到 0.28–0.46，应回避或改成两点组合。
5. **两个 ipsae 近通过值得单独收尾**：`r31a_w116_09_D100V_D110L`(0.5947) 与
   `r32d_seed_T28V_D100V_D110L_S120A_W121F`(0.5753)。r7 已按"拿掉 `D100V`"做了替代
   （`r7_w116_09_D100L`、`r7_seed_T28V/T28D_D110L_S120A_W121F`），**4 条全部 15/15** —— 说明诊断正确。
   原两条本身因几何规则从未计算，**不能记为 14/15 已评**。
6. **未送评的存货**：`batch-r9.json`（11 条 `D110L+S120A` / `S119A`，已建好结构、已通过契约校验）与本
   `batch-r5/r6/2b`（含 5 条 MPNN 提案）因 15:15 停止新 GPU 重活而未送评，可直接复用。

## 8. 历史母本/库存复用来源（只读引用）

- 母本索引：`workers/_main/parents-index.json`（`near` 106 条 / `passed` 29 条），含每条 `design_pdb` 绝对路径。
- 复用的历史 id：**全部母本**均取自 `workers/_main/parents-index.json（本批未新采母本）。
  来源 run：`20261013-idi2-vhh-panel2-001`、`20261013-idi2-vhh-panel2-003`、
  `20261013-idi2-vhh-panel2-004`、`20261014-idi2-vhh-panel2-001`（只读，未改动）。
  例：`bgmin_design-min_08` ← panel2-001/boltzgen-seed；`bgw115_design-w115_10` ← panel2-001/bg-scale；
  `bgc1g_design-c1g_12` ← panel2-004/alt-gen2；`bgw116_design-w116_09` ← panel2-003/bg-win。
  骨架副本在 `parents/<母本 id>.pdb`。
- seed 骨架：`workers/_main/seed-complex.pdb` → 副本 `workers/route-b-cons-opt/seed-complex.pdb`
  （= `targets/idi2/seed-complex.pdb`，BoltzGen 预测位姿刚体搬到晶体抗原坐标系，**不是实验复合物**）。
- **本批新生成的序列**：全部 `r31a_*`（17）、`r32*`/`r35_*`（15）、`r33_*`（5）、`r34_*`（12）、
  `r7_*`（11）、`r8_*`（11）、`r9_*`（11）共 82 条设计序列；**没有一条是历史已评序列**——
  提交前逐条对 `workers/_main/scored-sequences.txt` 查重（含 seed 本身），重复者直接丢弃
  （例如 `r31a_w115_28_D100V_D110L` 与 `r31a_min08_D100V_D110L` 同序列，已去重）。
- 本批已提交清单：`submitted-sequences.txt`（`id<TAB>seq`，54 行 = 48 已评 + 6 工具失败）。

## 9. 交付物索引

- `result.md`（本文件）、`progress.md`（每轮 母本→改动→新指标）
- `parents/*.pdb`（母本骨架副本）、`designs/<id>/design.pdb`（本批设计结构；`designs/smoke001` 为管线自检）
- `batch-*.json`（送评批次）、`candidates-*.json`（候选元数据与预筛）
- `reward-*/metrics.json`、`reward-*/reward-report.json`、`reward-*/af3/`（AF3 原始输出）、
  `reward-*/attempt-*/call.json`（含 `gpu_index`）、`reward-*/candidates/*/numbering-process/`（编号步日志）
- `mpnn-1/`、`mpnn-2/`（ProteinMPNN 序列提案与 `mutations`）
- `submitted-sequences.txt`；复现脚本 `plan.py`、`plans*.py`、`build_batch.py`、`gen_*.py`、
  `summarize.py`、`write_rounds.py`、`gen_result.py`、`auto_launch.sh`；`logs/`（各调用 stdout）

## 10. 口径声明

本文件所有分数均为**模型结构筛选**（fresh AF3 预测 + PyRosetta 几何），用于在候选间排序与记录失败原因。
**不得称为实验结合能力**；seed binder 仅有外部 SPR 证据（kd 524 nM，单 replicate，medium/low），
不是本 run 的实验结论。15/15 只代表该候选通过了本 run 的 15 条结构筛选规则。

