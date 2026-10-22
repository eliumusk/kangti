# 路线 A（姿态锚定生成式 + 定向修补）result — 2026-10-15

**本文所有分数都是 fresh AF3 + PyRosetta 的结构筛选结果，不是实验结合/亲和力/功能证据。**15 项规则是硬 AND，`failed_rules` 即口径（`/data/fenyiliu/kangti/src/biology/reward.json`）；reward 的 AF3 无模板、binder 无 MSA，15 项里 14 项基本由序列决定，只有 `sc_rmsd` 用到提交的设计结构。所有设计结构都由本 run 的建模/生成先产生，没有任何一条用 AF3 预测回填成设计结构。

## 1. 做了什么

- **总计入分 90 条**（其中成功计分 85 条，Stage I 报错 5 条）：**46 条 15/15、17 条 14/15**、其余为多条失败或 AF3 置信度整组失败。
- 来源拆分（成功计分）：历史未评分池 `history-unscored` 38 条（15/15 17 条）、本 run 定向修补 `new-patch` 38 条（15/15 26 条）、本 run 新生成的姿态锚定 BoltzGen 候选 9 条（15/15 3 条）。
- 定向修补：在 64 个补丁变体（24 个 parent 设计）中送出计分；配方 1 = 框架表面极性化（暴露非界面框架疏水→亲水，V/I/L→T、A→S、P→S），配方 2 = 界面边界单点疏水化（core/boundary CDR 界面极性→保守疏水），配方 3 = 两者联合（界面补疏水 + 表面极性化 2 点）。分类用 parent 的 `geometry/relaxed.pdb`，突变施加在 parent 自己的 `design.pdb` 上并做固定骨架、突变点 6 Å 邻域 repack。
- 新生成：姿态锚定 BoltzGen 臂（`--protocol nanobody-anything --steps design`，scaffold = seed 36Z 的 B 链，设计区限全 CDR 26-32,50-56,95-106，热点 1,6,21）共 2 臂 × 24 designs，产出 48 个 A 前 B 后单 model 全原子候选（未筛选/已筛选见下表）。

## 2. 证据文件路径

- 候选 JSON：`workers/route-a-anchored/batches/`（`hs-*` = 历史未评分池按 BoltzGen 排序分片；`ps-*`/`pn-*`/`rt-*`/`rs-*` = 修补与救回；`bg-*` = BoltzGen 新生成）
- 补丁设计结构与元数据：`workers/route-a-anchored/patches/`（`*.pdb` + `*.json` 含 parent/突变）
- BoltzGen 产物：`workers/route-a-anchored/boltzgen/e1`、`boltzgen/e2`（`intermediate_designs/*.cif`，`command.json` 记录了完整命令）；转出的设计结构在 `boltzgen-designs/`
- 判分目录：`workers/route-a-anchored/reward-*/`（每目录 `metrics.json` + `candidates/<id>/`（design.pdb、prediction.pdb、af3/、geometry/））
- 脚本：`scripts/`（`make_patches.py`/`patch_near.py` 修补、`build_boltzgen_candidates.py` 转候选、`verify_candidates.py` 自检、`collect.py`+`write_summary.py` 汇总、`pipeline.py` 并发调度、`make_rescue.py` 错误救回）；机器可读汇总 `summary.json`；每条结果表 `scripts/scoring-table-full.md`
- context 适配副本：`workers/route-a-anchored/context-r2.json`（见 §5 故障）

## 3. 每条判分结果表（id / 通过数 / failed_rules / sc_rmsd·ipTM·ipSAE·SH·IH）

| id | source | 通过 | failed_rules | sc_rmsd | ipTM | ipSAE | SH | IH |
|---|---|---|---|---|---|---|---|---|
| m2_des_an2_design_32_s5n2 | history-unscored | 15/15 | - | 1.44 | 0.82 | 0.70 | 0.39 | 45.16 |
| m2_des_an2_design_32_s5n3 | history-unscored | 15/15 | - | 1.63 | 0.83 | 0.71 | 0.37 | 45.16 |
| m2_des_m0_des_an1_design_04_s1n1_s4n2 | history-unscored | 15/15 | - | 2.76 | 0.83 | 0.70 | 0.38 | 51.72 |
| m2_des_m0_des_an1_design_04_s1n1_s4n3 | history-unscored | 15/15 | - | 2.15 | 0.83 | 0.69 | 0.37 | 50.00 |
| m2_des_m0_des_an1_design_04_s1n1_s5n1 | history-unscored | 15/15 | - | 2.73 | 0.83 | 0.70 | 0.39 | 51.72 |
| m2_des_m0_des_an1_design_04_s1n1_s5n2 | history-unscored | 15/15 | - | 2.75 | 0.82 | 0.69 | 0.37 | 48.28 |
| m2_des_m0_des_an1_design_04_s1n1_s5n3 | history-unscored | 15/15 | - | 2.81 | 0.82 | 0.68 | 0.37 | 46.43 |
| m2_des_m0_des_an1_design_04_s1n1_s6n2 | history-unscored | 15/15 | - | 2.48 | 0.82 | 0.67 | 0.38 | 53.12 |
| m2_des_m0_des_an4_design_04_s2n1_s4n1 | history-unscored | 15/15 | - | 2.62 | 0.82 | 0.68 | 0.40 | 50.00 |
| m2_des_m0_des_an4_design_04_s2n1_s4n2 | history-unscored | 15/15 | - | 2.43 | 0.83 | 0.70 | 0.38 | 53.33 |
| m2_des_m0_des_an4_design_04_s2n1_s6n2 | history-unscored | 15/15 | - | 2.48 | 0.83 | 0.67 | 0.37 | 53.57 |
| m2_des_m0_des_an4_design_04_s2n1_s6n3 | history-unscored | 15/15 | - | 2.64 | 0.83 | 0.69 | 0.36 | 51.72 |
| m2_hyd_an2_design_24_s4n2 | history-unscored | 15/15 | - | 1.80 | 0.84 | 0.73 | 0.39 | 50.00 |
| m2_hyd_an2_design_24_s4n3 | history-unscored | 15/15 | - | 1.82 | 0.84 | 0.73 | 0.40 | 48.15 |
| m2_hyd_an2_design_24_s5n1 | history-unscored | 15/15 | - | 1.71 | 0.84 | 0.74 | 0.38 | 46.15 |
| m2_hyd_an2_design_24_s5n2 | history-unscored | 15/15 | - | 2.00 | 0.83 | 0.72 | 0.40 | 46.15 |
| m2_hyd_an4_design_30_s6n3 | history-unscored | 15/15 | - | 2.26 | 0.84 | 0.74 | 0.38 | 53.12 |
| pa_an1_design_03_desurface_d2 | new-patch | 15/15 | - | 2.33 | 0.84 | 0.71 | 0.39 | 55.17 |
| pa_an1_design_04_desurface_alt5 | new | 15/15 | - | 2.80 | 0.81 | 0.67 | 0.40 | 50.00 |
| pa_an1_design_26_desurface_d1 | new-patch | 15/15 | - | 1.74 | 0.85 | 0.75 | 0.39 | 50.00 |
| pa_an1_design_26_desurface_d2 | new-patch | 15/15 | - | 1.53 | 0.85 | 0.75 | 0.39 | 50.00 |
| pa_an2_design_24_hydrophobize_h1 | new-patch | 15/15 | - | 1.98 | 0.82 | 0.69 | 0.40 | 48.15 |
| pa_an2_design_32_desurface_d1 | new-patch | 15/15 | - | 1.63 | 0.84 | 0.73 | 0.40 | 48.28 |
| pa_an4_design_30_hydrophobize_h1 | new-patch | 15/15 | - | 2.37 | 0.83 | 0.72 | 0.38 | 46.43 |
| pa_an4_design_30_hydrophobize_h2 | new-patch | 15/15 | - | 3.09 | 0.85 | 0.75 | 0.39 | 48.15 |
| pa_m0_des_an1_design_04_s1n1_desurface_d2 | new-patch | 15/15 | - | 2.88 | 0.83 | 0.70 | 0.38 | 50.00 |
| pa_m0_des_an4_design_04_s2n1_desurface_d2 | new-patch | 15/15 | - | 2.72 | 0.82 | 0.67 | 0.39 | 56.67 |
| pa_m1_des_an2_design_32_s1n1_combined_h1d1 | new | 15/15 | - | 1.69 | 0.85 | 0.75 | 0.39 | 48.28 |
| pa_m1_des_an2_design_32_s1n1_hydrophobize_h1 | new | 15/15 | - | 1.61 | 0.84 | 0.73 | 0.40 | 48.39 |
| pa_m1_des_an2_design_32_s2n1_desurface_d1 | new-patch | 15/15 | - | 1.67 | 0.82 | 0.67 | 0.39 | 50.00 |
| pa_m1_des_an2_design_32_s2n3_hydrophobize_h1 | new-patch | 15/15 | - | 1.61 | 0.83 | 0.71 | 0.37 | 48.39 |
| pa_m1_des_an2_design_32_s2n3_hydrophobize_h2 | new-patch | 15/15 | - | 1.53 | 0.85 | 0.74 | 0.39 | 51.61 |
| pa_m1_des_an2_design_32_s3n3_hydrophobize_h1 | new-patch | 15/15 | - | 1.59 | 0.83 | 0.71 | 0.38 | 46.43 |
| pa_m1_hyd_an2_design_24_s3n2_desurface_d1 | new-patch | 15/15 | - | 2.07 | 0.82 | 0.70 | 0.38 | 50.00 |
| pa_m1_hyd_an4_design_30_s1n2_desurface_d1 | new-patch | 15/15 | - | 2.80 | 0.83 | 0.72 | 0.40 | 51.61 |
| pa_m1_hyd_an4_design_30_s1n3_desurface_d1 | new-patch | 15/15 | - | 3.13 | 0.82 | 0.65 | 0.40 | 55.17 |
| pa_m1_hyd_an4_design_30_s1n3_desurface_d2 | new-patch | 15/15 | - | 3.21 | 0.82 | 0.66 | 0.39 | 57.14 |
| pa_m1_hyd_an4_design_30_s3n3_desurface_d1 | new-patch | 15/15 | - | 3.30 | 0.82 | 0.68 | 0.39 | 51.61 |
| pa_m1_hyd_an4_design_30_s3n3_desurface_d2 | new-patch | 15/15 | - | 3.00 | 0.82 | 0.67 | 0.38 | 55.17 |
| pa_m2_des_an1_design_04_s5n1_desurface_d2 | new-patch | 15/15 | - | 2.83 | 0.83 | 0.70 | 0.39 | 48.28 |
| pa_m2_des_an2_design_32_s4n3_combined_h2d2 | new-patch | 15/15 | - | 1.59 | 0.84 | 0.74 | 0.36 | 53.33 |
| pa_m2_des_an2_design_32_s4n3_hydrophobize_h1 | new-patch | 15/15 | - | 1.48 | 0.83 | 0.72 | 0.39 | 48.39 |
| pa_m2_des_an2_design_32_s5n1_desurface_d1 | new-patch | 15/15 | - | 1.60 | 0.83 | 0.72 | 0.38 | 48.28 |
| pa_m2_des_m0_des_an1_design_04_s1n1_s6n3_hydrophobize_h1 | new-patch | 15/15 | - | 2.77 | 0.81 | 0.65 | 0.36 | 48.28 |
| pa_m2_hyd_an2_design_24_s5n3_desurface_d1 | new-patch | 15/15 | - | 2.12 | 0.84 | 0.73 | 0.39 | 53.85 |
| pa_m2_hyd_an2_design_24_s5n3_desurface_d2 | new-patch | 15/15 | - | 2.15 | 0.84 | 0.74 | 0.36 | 50.00 |
| an2_design_26 | history-unscored | 14/15 | interface_hydrophobicity | 1.98 | 0.84 | 0.73 | 0.38 | 43.75 |
| m2_des_an2_design_32_s4n3 | history-unscored | 14/15 | interface_hydrophobicity | 1.42 | 0.85 | 0.75 | 0.38 | 44.83 |
| m2_des_an2_design_32_s5n1 | history-unscored | 14/15 | surface_hydrophobicity | 1.40 | 0.83 | 0.71 | 0.41 | 45.45 |
| m2_des_m0_des_an1_design_04_s1n1_s6n3 | history-unscored | 14/15 | interface_hydrophobicity | 2.63 | 0.82 | 0.68 | 0.35 | 42.86 |
| m2_des_m0_des_an4_design_04_s2n1_s5n1 | history-unscored | 14/15 | surface_hydrophobicity | 2.53 | 0.84 | 0.71 | 0.41 | 56.67 |
| m2_hyd_an2_design_24_s5n3 | history-unscored | 14/15 | surface_hydrophobicity | 2.06 | 0.84 | 0.73 | 0.41 | 53.85 |
| pa_an1_design_03_desurface_d1 | new-patch | 14/15 | surface_hydrophobicity | 2.29 | 0.84 | 0.72 | 0.41 | 53.57 |
| pa_an1_design_04_desurface_alt6 | new | 14/15 | surface_hydrophobicity | 2.88 | 0.83 | 0.69 | 0.41 | 51.72 |
| pa_an1_design_04_desurface_d1 | new-patch | 14/15 | surface_hydrophobicity | 2.88 | 0.82 | 0.68 | 0.41 | 51.72 |
| pa_an1_design_04_desurface_d2 | new-patch | 14/15 | surface_hydrophobicity | 2.91 | 0.82 | 0.68 | 0.41 | 51.72 |
| pa_an2_design_32_desurface_d2 | new-patch | 14/15 | interface_shape_comp | 1.65 | 0.83 | 0.71 | 0.39 | 50.00 |
| pa_an4_design_04_desurface_alt4 | new | 14/15 | surface_hydrophobicity | 2.84 | 0.82 | 0.67 | 0.42 | 51.85 |
| pa_an4_design_04_desurface_alt6 | new | 14/15 | surface_hydrophobicity | 2.36 | 0.82 | 0.69 | 0.41 | 56.25 |
| pa_an4_design_04_desurface_d1 | new-patch | 14/15 | surface_hydrophobicity | 2.69 | 0.83 | 0.68 | 0.41 | 55.17 |
| pa_m0_des_an1_design_04_s1n1_desurface_d1 | new-patch | 14/15 | surface_hydrophobicity | 2.82 | 0.83 | 0.70 | 0.41 | 51.72 |
| pa_m1_des_an2_design_32_s1n1_desurface_d1 | new-patch | 14/15 | interface_hydrophobicity | 1.62 | 0.84 | 0.74 | 0.39 | 44.83 |
| pa_m2_des_an1_design_04_s5n1_desurface_d1 | new-patch | 14/15 | surface_hydrophobicity | 2.89 | 0.82 | 0.69 | 0.41 | 50.00 |
| an4_design_34 | history-unscored | 5/15 | sc_rmsd, clashes, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.78 | 0.56 | - | - |
| m2_des_an2_design_32_s6n3 | history-unscored | 5/15 | sc_rmsd, clashes, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.76 | 0.53 | - | - |
| an4_design_06 | history-unscored | 4/15 | sc_rmsd, clashes, pdockq2, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.76 | 0.56 | - | - |
| an4_design_09 | history-unscored | 4/15 | sc_rmsd, clashes, pdockq2, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.75 | 0.55 | - | - |
| e1_design_00 | new | 4/15 | sc_rmsd, clashes, pdockq2, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.76 | 0.51 | - | - |
| m2_des_an2_design_32_s4n2 | history-unscored | 2/15 | sc_rmsd, clashes, pdockq2, external_iptm, external_ptm, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.74 | 0.54 | - | - |
| pa_m2_des_m0_des_an1_design_04_s1n1_s6n3_combined_h2d2 | new-patch | 2/15 | sc_rmsd, clashes, pdockq2, external_iptm, external_ptm, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.62 | 0.29 | - | - |
| an1_design_16 | history-unscored | 1/15 | sc_rmsd, clashes, pdockq2, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.52 | 0.11 | - | - |
| an1_design_09 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.14 | 0.00 | - | - |
| an2_design_01 | history-unscored | 0/15 | ERROR: ValueError: Sequence numbering failed; i | - | - | - | - | - |
| an2_design_03 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.23 | 0.00 | - | - |
| an3_design_10 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.12 | 0.00 | - | - |
| an3_design_16 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.15 | 0.00 | - | - |
| an3_design_29 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.43 | 0.07 | - | - |
| an4_design_18 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.21 | 0.01 | - | - |
| m2_des_an2_design_32_s4n1 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.11 | 0.00 | - | - |
| m2_des_an2_design_32_s6n2 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.12 | 0.00 | - | - |
| m2_des_m0_des_an4_design_04_s2n1_s4n3 | history-unscored | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.17 | 0.00 | - | - |
| pa_an1_design_04_desurface_alt4 | new | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.28 | 0.00 | - | - |
| pa_an4_design_04_desurface_alt5 | new | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.15 | 0.00 | - | - |
| pa_an4_design_04_desurface_d2 | new-patch | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.63 | 0.21 | - | - |
| pa_m1_des_an2_design_32_s1n1_desurface_d2 | new-patch | 0/15 | ERROR: ValueError: Sequence numbering failed; i | - | - | - | - | - |
| pa_m1_des_an2_design_32_s2n1_desurface_d2 | new-patch | 0/15 | ERROR: ValueError: Sequence numbering failed; i | - | - | - | - | - |
| pa_m1_des_an2_design_32_s3n1_desurface_d2 | new-patch | 0/15 | ERROR: ValueError: Sequence numbering failed; i | - | - | - | - | - |
| pa_m1_hyd_an4_design_30_s1n2_desurface_d2 | new-patch | 0/15 | ERROR: ValueError: Sequence numbering failed; i | - | - | - | - | - |
| pa_m2_des_an2_design_32_s4n3_hydrophobize_h2 | new-patch | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.37 | 0.01 | - | - |
| pa_m2_des_m0_des_an1_design_04_s1n1_s6n3_hydrophobize_h2 | new-patch | 0/15 | sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity | - | 0.16 | 0.00 | - | - |

完整 15 项指标见 `scripts/scoring-table-full.md`。

## 4. 14/15 卡在哪条规则、为什么

- 疏水类卡点（可修补）16 条：
  - `an2_design_26`：interface_hydrophobicity = 43.75（阈值 ≥45）。IH 是「界面残基中疏水比例」，补 1 个界面疏水点约 +1/N_iface ≈ +2 至 +3.5；但同一改动可能把 SH 推过 0.40，故 IH 44.83 这类只补 1 点并联合表面极性化。
  - `m2_des_an2_design_32_s4n3`：interface_hydrophobicity = 44.83（阈值 ≥45）。IH 是「界面残基中疏水比例」，补 1 个界面疏水点约 +1/N_iface ≈ +2 至 +3.5；但同一改动可能把 SH 推过 0.40，故 IH 44.83 这类只补 1 点并联合表面极性化。
  - `m2_des_an2_design_32_s5n1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `m2_des_m0_des_an1_design_04_s1n1_s6n3`：interface_hydrophobicity = 42.86（阈值 ≥45）。IH 是「界面残基中疏水比例」，补 1 个界面疏水点约 +1/N_iface ≈ +2 至 +3.5；但同一改动可能把 SH 推过 0.40，故 IH 44.83 这类只补 1 点并联合表面极性化。
  - `m2_des_m0_des_an4_design_04_s2n1_s5n1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `m2_hyd_an2_design_24_s5n3`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an1_design_03_desurface_d1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an1_design_04_desurface_alt6`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an1_design_04_desurface_d1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an1_design_04_desurface_d2`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an4_design_04_desurface_alt4`：surface_hydrophobicity = 0.42（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an4_design_04_desurface_alt6`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_an4_design_04_desurface_d1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_m0_des_an1_design_04_s1n1_desurface_d1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
  - `pa_m1_des_an2_design_32_s1n1_desurface_d1`：interface_hydrophobicity = 44.83（阈值 ≥45）。IH 是「界面残基中疏水比例」，补 1 个界面疏水点约 +1/N_iface ≈ +2 至 +3.5；但同一改动可能把 SH 推过 0.40，故 IH 44.83 这类只补 1 点并联合表面极性化。
  - `pa_m2_des_an1_design_04_s5n1_desurface_d1`：surface_hydrophobicity = 0.41（阈值 ≤0.40）。SH 是「暴露残基中疏水比例」，每改掉 1 个暴露非界面疏水位点约降 1/N_exposed ≈ 0.02，故 0.41 需 1 点、0.42 需 2 点。
- 置信度/姿态类卡点（保守序列改动不响应，需姿态锚定重采样）0 条：
- 若 14/15 恰好落在 `ipsae`/`sc_rmsd`（历史 r1b 证据：序列保守改动不响应 ipSAE），不投入修补算力。

## 4b. 首轮 Stage I 报错后的救回（`rs-*`）

报错的候选在同一个 `--output` 里不会被重试（reward 把 error 永久记录），因此对它们另开新目录、用只含这些 id 的新候选文件重跑：`batches/rs-00.json`(8)、`rs-01.json`(5)、`rs-02.json`(4)。
- `m2_des_m0_des_an1_design_04_s1n1_s4n2`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-hs-m01
- `m2_des_m0_des_an1_design_04_s1n1_s5n1`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-hs-m01
- `m2_des_m0_des_an1_design_04_s1n1_s6n2`：救回后 15/15（全部通过）；相关目录 reward-rs-01, reward-rs-01, reward-hs-m02
- `m2_des_m0_des_an4_design_04_s2n1_s4n3`：救回后 0/15（sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity）；相关目录 reward-rs-00, reward-rs-00, reward-hs-m01
- `m2_des_m0_des_an4_design_04_s2n1_s6n3`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-hs-m01
- `pa_m1_des_an2_design_32_s1n1_combined_h1d1`：救回后 15/15（全部通过）；相关目录 reward-rs-02, reward-rs-02, reward-pa-00
- `pa_m1_hyd_an2_design_24_s3n2_desurface_d1`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-ps-00
- `pa_m1_hyd_an4_design_30_s1n2_desurface_d1`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-ps-00
- `pa_m1_hyd_an4_design_30_s1n3_desurface_d1`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-ps-00
- `pa_m1_hyd_an4_design_30_s3n3_desurface_d1`：救回后 15/15（全部通过）；相关目录 reward-rs-00, reward-rs-00, reward-ps-00
- `pa_m1_hyd_an4_design_30_s3n3_desurface_d2`：救回后 15/15（全部通过）；相关目录 reward-rs-02, reward-rs-02, reward-ps-02
- `pa_m2_des_an1_design_04_s5n1_desurface_d2`：救回后 15/15（全部通过）；相关目录 reward-rs-02, reward-rs-02, reward-ps-02
- `pa_m2_hyd_an2_design_24_s5n3_desurface_d2`：救回后 15/15（全部通过）；相关目录 reward-pn-00, reward-ps-02, reward-rs-02

结论：这些报错确实是 CPU 抖动下的**瞬时**失败——重跑后多数恢复（部分直接 15/15），说明首轮的空 metrics 不是设计问题。

## 4c. 本 run 已建好但未计分的候选（受 11:45Z 最后启动窗口 + ≤2 并发限制）

- 已建候选总数（去重前按分片计）259，其中未计分 **169** 条；未计分主体是队列尾部（`hs-r-01..10` 历史池分片、`bg-01-b`、`ps-03/ps-04` 等），以及 `bg-00-a` 在本窗口内只算完一部分。
- 供下一批直接续跑：`batches/` 下的分片文件即候选清单，`pipeline.py` 会在下次运行时按同一队列继续；`reward-*` 目录续跑会自动跳过已算过的候选。

## 5. 环境与工具故障（如实）

1. **GPU 锁饥饿**：默认 context（`host=GPU-node002`、`minimum_free_gpu_mb=20000`）在本 run 期间被其他 worker 占满，仅 1 号卡锁空闲且其空闲显存 < 20 GB，我的 1 个 reward 调用在租约里等了 16 分钟仍未拿到卡。按任务书 §7 的资源适配条款，复制 `context.json` → `workers/route-a-anchored/context-r2.json`，把 `host` 改为共享 fallback 标签 **`GPU-node002-r2`**、`minimum_free_gpu_mb` 降到 **16000**，`workspace` 仍指向本 run；此后新批次都用 `--context` 副本启动。**这是资源适配而非标准路径。**
2. **ANARCII 编号 120 s 超时（Stage I 报错的主要来源）**：host load average 45–59 而容器只有 4 CPU，`numbering-process/process.json` 里 `status: "timeout"`。这些不是序列非法或 AF3 失败，是 CPU 抖动导致的**瞬时**失败；reward 把报错候选永久记为 error 且不重试，因此我为这类候选另开**新的** `--output` + 只含这些 id 的候选文件做救回（§1 的 `rs-*` 分片）。
3. **并发纪律**：本 run 全 run 曾同时有 7 个 reward 调用；我按主会话反馈把自有并发从 3 降到 **≤2**（`scripts/pipeline.py` 的 `MAX_CONCURRENT`），分片 7–12 条。
4. 其他：`assets/envs/boltzgen` 的 `--use_kernels false` 与 `--cache` 必带（入口已自动处理）；BoltzGen `--steps design` 两臂各 24 designs 分别用时约 12.6 min，产物为 diffusion 全原子 `*.cif`，**未**使用 `before_refolding/inverse_folded` 侧链置 0 的结构。

## 6. 下一步建议

1. 继续按 `batch-r-ranked.json` 顺序把历史未评分池剩余分片（`hs-r-*`）送评——每片纯增量；
2. 对仍然 14/15 且卡在 SH 0.41 的候选，把表面极性化加到 2 点（`ps-*` 的 `desurface_d2` 已在队列里）；
3. 卡 `ipsae`/置信度整组的候选不要再修补，改由姿态锚定的 BoltzGen 臂补供给（本 run 已产 48 个候选）；
4. 报错候选用 `scripts/make_rescue.py` 生成新 `--output` 救回（本轮已做一次）；
5. 若还要提产，建议把 host 侧 CPU 配额提高或给编号步骤更长超时，避免编号超时吞掉候选。

**再次强调：以上分数都是结构筛选依据，不是实验结合/亲和力证据。**
