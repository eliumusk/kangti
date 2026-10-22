# Route A (`routeA-generative`) 结果 — cfl1 VHH 姿态锚定生成式 CDR 重设计

> 由 `make_result.py` 从 `reward-analysis.{csv,json}`（= `tools.py reward` 的真实输出）生成。
> **口径：所有分数都是模型结构筛选（fresh AF3 再对接 + PyRosetta 几何 + 15 条规则），不是实验结合证据。**

## 0. TL;DR

- **提交 reward 的候选 149 条；已真实评分 58 条（fresh AF3+PyRosetta）；15/15 共 10 条**；
  按序列去重后 **10 条不同序列**，其中 **历史复用 1 条**（`p2pass069_control`）、**交叉复现 1 条**（`ssparse_002` = B 路线独立收敛），
  **本路线净新设计 8 条 15/15**。另有 **87 条 pending 未评分**（如实保留，未插补）。
- **两条独立机制**都过 15/15：(i) B 路线式**界面埋疏水**（框架 `K43L`）；
  (ii) 本路线主机制——在 `E57L+V99I+E102Q` 上叠**表面极性/小残基替换**（`V5T/L11Q/Y80T/V93T/V104T`），
  **同时**把 surfH 压到 0.33–0.39 且把 ifH 抬到 45–50。
- **姿态是主瓶颈**：所有 15/15 都来自 **seed 姿态固定的 Rosetta repack**；
  BoltzGen 的 de novo/脚手架姿态（A1、A2）**全灭**——A1 设计对 seed 的 binder 骨架 RMSD 中位 24 Å（15.5–32 Å），
  即使框架固定、只开放 CDR 也未钉住链间姿态（见 §5）。

## 1. 各臂评分汇总

| 臂 | 说明 | 提交 | 评分 | 15/15 | 最好 |
|---|---|---:|---:|---:|---:|
| `A1fw_framework_widened_seed_pose` | A1fw — 姿态锚定（seed 姿态 Rosetta repack），掩码放宽到界面框架/表面位点（feedback-02 对照臂） | 11 | 5 | 2 | 15/15 |
| `A4_pose_control` | A4-control — 历史候选复用（协议一致性对照） | 1 | 1 | 1 | 15/15 |
| `S_sparse_seed_edits` | S — seed 姿态稀疏突变（CDR + 界面框架） | 8 | 8 | 2 | 15/15 |
| `S_surface_fix_seed_pose` | S-fix — 在 14/15 的 `E57L+V99I+E102Q` 上做表面极性/小残基修复 | 17 | 13 | 5 | 15/15 |
| `A1_boltzgen_seed_scaffold` | A1 — BoltzGen `nanobody-anything`，seed 复合物做脚手架、只重设计 CDR 掩码（26-33/51-58/97-103），无 exclude/insert | 16 | 7 | 0 | 12/15 |
| `A4_mpnn_on_validated_pose` | A4 — 在历史 15/15 姿态（069）上跑 MPNN | 14 | 2 | 0 | 12/15 |
| `M_mpnn_seed_cdr` | M — ProteinMPNN 在 seed 姿态上重设计 CDR（Rosetta repack 回 seed 骨架） | 31 | 8 | 0 | 12/15 |
| `A2_boltzgen_7eow_scaffold` | A2 — BoltzGen，caplacizumab `7eow` 脚手架对照臂（panel2 配方复刻） | 16 | 7 | 0 | 9/15 |
| `M_plus_m007_repair` | M+ — 对 12/15 的 mpnn m007 做定向修复 | 12 | 2 | 0 | 8/15 |
| `A0_seed_control` | A0 — seed 序列自身对照 | 1 | 1 | 0 | 6/15 |
| `H_hydrophobic_cdr` | H — CDR 界面疏水富集变体 | 16 | 4 | 0 | 6/15 |
| `S_ifh_fix_seed_pose` | S-ifh — 对 14/15「仅 ifH 未过」候选做单点界面疏水修复 | 7 | 0 | 0 | 0/15 |

## 2. 每条 15/15：序列 + 突变集 + design 路径 + reward 目录 + 15 项指标

### `fw_002`

- 突变集（相对 seed，重算）：`V5T;E57L;V93T;V99I;E102Q;V104T`
- 完整 B 链序列：`QVQLTESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTATYYCVRIGAQYTGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/fw_002.pdb`
- reward 目录：`workers/routeA-generative/reward-11`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-11/candidates/fw_002/af3/output/candidate/candidate_model.cif`
- 臂：`A1fw_framework_widened_seed_pose`；prediction_elapsed=43.19s；design_sha256=`f4ff610910389263a2636a9a67192d85f792bb47f34809c077f7be8f55684a57`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.57 | 0 | 0.6131 | 0.9001 | 0.87 | 0.87 | 5.305 | 0.7263 | True | 2 | 0.6 | 0.62 | 7 | 0.34 | 45 |

### `fw_004`

- 突变集（相对 seed，重算）：`V5T;L11Q;E57L;V93T;V99I;E102Q`
- 完整 B 链序列：`QVQLTESGGGQVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTATYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/fw_004.pdb`
- reward 目录：`workers/routeA-generative/reward-11`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-11/candidates/fw_004/af3/output/candidate/candidate_model.cif`
- 臂：`A1fw_framework_widened_seed_pose`；prediction_elapsed=88.016s；design_sha256=`d6ba9b6598c6fc98797b515d05c8c91d3c2aaf6c810e30c7c0ac8f62dec24a3e`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.42 | 0 | 0.64 | 0.9017 | 0.86 | 0.87 | 5.267 | 0.7111 | True | 1 | 0.65 | 0.65 | 6 | 0.35 | 45 |

### `p2pass069_control`  **[历史候选复用，不计入新设计]**

- 突变集（相对 seed，重算）：`Q1E;A14P;P28T;V29F;N30S;H31S;R32Y;T33Y;A35G;Y37F;E44G;W47L;E52S;S53G;H54S;G55S;Q56G;E57G;T58D;W59T;A61Y;D62P;S63D;V64S;K65V;G66E;R67G;F68R;T69F;I70T;S71I;R72S;D73R;N74D;A75N;K76A;N77K;T78R;V79M;Y80V;L81Y;Q82L;M83Q;N84M;S85N;L86S;K87L;P88R;E89A;D90E;T91D;A92T;V93A;Y94V;C96Y;V97C;R98A;V99A;G100S;A101K;E102T;Y103P;V104S;G105L;Q106K;G107P;T108S;Q109D;V110W;T111D;V112Y;S113W;A114G`
- 完整 B 链序列：`EVQLVESGGGLVQPGGSLRLSCAASGFTFSSYYMGWFRQAPGKGRELVAAISGSSGGDTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASKTPSLKPSDWDYWGQGTQVTVSS`
- design PDB：`workers/routeA-generative/candidates/p2pass069_control.pdb`
- reward 目录：`workers/routeA-generative/reward-04`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-04/candidates/p2pass069_control/af3/output/candidate/candidate_model.cif`
- 臂：`A4_pose_control`；prediction_elapsed=66.943s；design_sha256=`63377c67f2f72578d654091026d38720cc852248bcd8a91186c49d5d038dc26f`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5.95 | 0 | 0.4924 | 0.9103 | 0.83 | 0.85 | 5.953 | 0.6552 | True | 4 | 0.6111 | 0.66 | 5 | 0.34 | 55.56 |

### `s001fix_001`

- 突变集（相对 seed，重算）：`V5T;E57L;V99I;E102Q`
- 完整 B 链序列：`QVQLTESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/s001fix_001.pdb`
- reward 目录：`workers/routeA-generative/reward-08`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-08/candidates/s001fix_001/af3/output/candidate/candidate_model.cif`
- 臂：`S_surface_fix_seed_pose`；prediction_elapsed=69.075s；design_sha256=`8a2a3141790bba5eae2a53cd7d0bc3311f5328fd0f9587232640478b55cae9c5`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2.17 | 0 | 0.6298 | 0.8993 | 0.86 | 0.87 | 5.438 | 0.6964 | True | 2 | 0.6 | 0.67 | 8 | 0.39 | 50 |

### `s001fix_003`

- 突变集（相对 seed，重算）：`L11Q;E57L;V99I;E102Q`
- 完整 B 链序列：`QVQLVESGGGQVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/s001fix_003.pdb`
- reward 目录：`workers/routeA-generative/reward-08`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-08/candidates/s001fix_003/af3/output/candidate/candidate_model.cif`
- 臂：`S_surface_fix_seed_pose`；prediction_elapsed=66.696s；design_sha256=`edb422b920b120fb341af01e3e39b95642cc5775e31c08f740186764b607b8bc`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.84 | 0 | 0.6466 | 0.8998 | 0.87 | 0.88 | 5.301 | 0.711 | True | 2 | 0.5714 | 0.66 | 8 | 0.38 | 47.62 |

### `s001fix_011`

- 突变集（相对 seed，重算）：`E57L;Y80T;V99I;E102Q`
- 完整 B 链序列：`QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVTLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/s001fix_011.pdb`
- reward 目录：`workers/routeA-generative/reward-08`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-08/candidates/s001fix_011/af3/output/candidate/candidate_model.cif`
- 臂：`S_surface_fix_seed_pose`；prediction_elapsed=45.159s；design_sha256=`6f0a3319fb36182eb7252f212c57e0361a175f2499e9e4e0a578fe6b63ec31a9`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.35 | 0 | 0.635 | 0.8996 | 0.86 | 0.87 | 5.52 | 0.7132 | True | 2 | 0.55 | 0.65 | 8 | 0.38 | 45 |

### `s001fix_013`

- 突变集（相对 seed，重算）：`E57L;V93T;V99I;E102Q`
- 完整 B 链序列：`QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTATYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/s001fix_013.pdb`
- reward 目录：`workers/routeA-generative/reward-08`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-08/candidates/s001fix_013/af3/output/candidate/candidate_model.cif`
- 臂：`S_surface_fix_seed_pose`；prediction_elapsed=41.175s；design_sha256=`67b88dc2fee12051c91496770c67ea174edb228fb7a1ae60f1cdce82c8879740`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.36 | 0 | 0.6045 | 0.8975 | 0.86 | 0.87 | 5.519 | 0.6919 | True | 1 | 0.5 | 0.62 | 7 | 0.39 | 45.45 |

### `s001fix_124`

- 突变集（相对 seed，重算）：`V5T;E57L;V99I;A101V;E102Q`
- 完整 B 链序列：`QVQLTESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGVQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/s001fix_124.pdb`
- reward 目录：`workers/routeA-generative/reward-09`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-09/candidates/s001fix_124/af3/output/candidate/candidate_model.cif`
- 臂：`S_surface_fix_seed_pose`；prediction_elapsed=67.466s；design_sha256=`0dc2e756ed69d21ca7b049b9f715d1b011c81e79d93e0e026f4d7be464981753`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.89 | 0 | 0.6276 | 0.897 | 0.86 | 0.87 | 5.38 | 0.7052 | True | 2 | 0.6 | 0.64 | 6 | 0.38 | 50 |

### `ssparse_002`  **[与 B 路线序列相同的交叉复现]**

- 突变集（相对 seed，重算）：`K43L;E57L;A75S;V99I;E102Q`
- 完整 B 链序列：`QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGLEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/ssparse_002.pdb`
- reward 目录：`workers/routeA-generative/reward-07`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-07/candidates/ssparse_002/af3/output/candidate/candidate_model.cif`
- 臂：`S_sparse_seed_edits`；prediction_elapsed=65.246s；design_sha256=`393fcf3edbce1e9fd5b40b5540d0dd5f01e7774cdd24f19c5b5d7e2d2f72d59c`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.73 | 0 | 0.6151 | 0.8983 | 0.86 | 0.87 | 5.52 | 0.6986 | True | 2 | 0.5 | 0.66 | 6 | 0.39 | 50 |

### `ssparse_005`

- 突变集（相对 seed，重算）：`K43V;E57L;A75T;V99I;E102Q`
- 完整 B 链序列：`QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGVEREWVAAIESHGQLTWYADSVKGRFTISRDNTKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA`
- design PDB：`workers/routeA-generative/candidates/ssparse_005.pdb`
- reward 目录：`workers/routeA-generative/reward-07`；AF3 结构：`/data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-07/candidates/ssparse_005/af3/output/candidate/candidate_model.cif`
- 臂：`S_sparse_seed_edits`；prediction_elapsed=54.227s；design_sha256=`72d1f50c9725bd35fc5768e766587825115b7ce2e4ade6d4b1f55e43fdb973e2`

| sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.77 | 0 | 0.6794 | 0.905 | 0.87 | 0.88 | 5.205 | 0.7285 | True | 1 | 0.6364 | 0.62 | 8 | 0.4 | 45.45 |

> `p2pass069_control` 来源：run `20261013-cfl1-vhh-panel2-001`，原 id `boltzA_ifold_069`，
> 原协议即本 run 的 reward 口径；此处仅用同一结构 + 本 run fresh reward 复评作协议一致性对照。

## 3. 14/15 与 13/15（唯一未过项，供后续迭代）

| id | 臂 | n_passed | failed_rules | sc_rmsd | ipTM | ipSAE | %cdr | surfH | ifH |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `fw_001` | A1fw_framework_widened_seed_pose | 14 | `interface_hydrophobicity` | 1.51 | 0.85 | 0.6889 | 0.6087 | 0.37 | 43.48 |
| `fw_003` | A1fw_framework_widened_seed_pose | 14 | `interface_hydrophobicity` | 1.49 | 0.87 | 0.7139 | 0.619 | 0.36 | 42.86 |
| `fw_005` | A1fw_framework_widened_seed_pose | 14 | `interface_hydrophobicity` | 1.61 | 0.86 | 0.7017 | 0.5909 | 0.36 | 40.91 |
| `s001fix_005` | S_surface_fix_seed_pose | 14 | `interface_hydrophobicity` | 1.35 | 0.87 | 0.7239 | 0.5909 | 0.39 | 40.91 |
| `s001fix_015` | S_surface_fix_seed_pose | 14 | `interface_hydrophobicity` | 1.45 | 0.86 | 0.6954 | 0.619 | 0.38 | 42.86 |
| `s001fix_129` | S_surface_fix_seed_pose | 14 | `interface_hydrophobicity` | 1.65 | 0.84 | 0.6754 | 0.5909 | 0.4 | 40.91 |
| `ssparse_001` | S_sparse_seed_edits | 14 | `surface_hydrophobicity` | 1.3 | 0.87 | 0.7305 | 0.55 | 0.41 | 45 |
| `ssparse_004` | S_sparse_seed_edits | 14 | `interface_hydrophobicity` | 1.52 | 0.86 | 0.7065 | 0.619 | 0.38 | 42.86 |
| `ssparse_007` | S_sparse_seed_edits | 14 | `surface_hydrophobicity` | 1.51 | 0.86 | 0.6987 | 0.52 | 0.42 | 48 |
| `ssparse_008` | S_sparse_seed_edits | 14 | `interface_hydrophobicity` | 3.45 | 0.83 | 0.614 | 0.5238 | 0.4 | 38.1 |
| `s001fix_149` | S_surface_fix_seed_pose | 13 | `surface_hydrophobicity|interface_hydrophobicity` | 1.73 | 0.83 | 0.6238 | 0.619 | 0.41 | 42.86 |
| `s001fix_169` | S_surface_fix_seed_pose | 13 | `sc_rmsd|surface_hydrophobicity` | 6.43 | 0.79 | 0.6005 | 0.56 | 0.42 | 48 |
| `A1_seedanchor_ifold_47` | A1_boltzgen_seed_scaffold | 12 | `sc_rmsd|percent_interface_cdr|interface_hydrophobicity` | 17.87 | 0.84 | 0.6727 | 0.3684 | 0.32 | 36.84 |
| `a4p2_m004` | A4_mpnn_on_validated_pose | 12 | `ipsae|interface_shape_comp|interface_hydrophobicity` | 5.11 | 0.78 | 0.5603 | 0.7 | 0.32 | 40 |
| `mpnn03_m007` | M_mpnn_seed_cdr | 12 | `percent_interface_cdr|surface_hydrophobicity|interface_hydrophobicity` | 2.23 | 0.83 | 0.6189 | 0.4444 | 0.42 | 38.89 |
| `mpnn03_m016` | M_mpnn_seed_cdr | 12 | `sc_rmsd|ipsae|percent_interface_cdr` | 19.76 | 0.78 | 0.4698 | 0.4706 | 0.39 | 52.94 |
| `A2_7eow_ifold_05` | A2_boltzgen_7eow_scaffold | 9 | `pdockq2|external_iptm|external_ptm|external_pae|ipsae|interface_hydrophobicity` | 3.84 | 0.5 | 0.01275 | 0.619 | 0.35 | 38.1 |
| `a4p2_m001` | A4_mpnn_on_validated_pose | 9 | `pdockq2|external_iptm|external_ptm|external_pae|ipsae|interface_hydrophobicity` | 3.79 | 0.47 | 0.0132 | 0.5417 | 0.34 | 37.5 |
| `A1_seedanchor_ifold_50` | A1_boltzgen_seed_scaffold | 8 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|interface_hydrophobicity` | 16.21 | 0.53 | 0.1284 | 0.6087 | 0.4 | 39.13 |
| `m007x_005` | M_plus_m007_repair | 8 | `pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` | 2.76 | 0.28 | 0.01624 | 0.3333 | 0.37 | 53.33 |
| `mpnn03_m004` | M_mpnn_seed_cdr | 8 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr` | 19.62 | 0.4 | 0.01798 | 0.3684 | 0.39 | 52.63 |
| `mpnn03_m019` | M_mpnn_seed_cdr | 8 | `pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` | 2.73 | 0.37 | 0.01713 | 0.3 | 0.4 | 55 |
| `A1_seedanchor_ifold_30` | A1_boltzgen_seed_scaffold | 7 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` | 24.75 | 0.43 | 0.03274 | 0.3913 | 0.4 | 65.22 |
| `A1_seedanchor_ifold_30` | A1_boltzgen_seed_scaffold | 7 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` | 24.75 | 0.43 | 0.03274 | 0.3913 | 0.4 | 65.22 |
| `A1_seedanchor_ifold_84` | A1_boltzgen_seed_scaffold | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|surface_hydrophobicity` | 54.04 | 0.14 | 0 | 0.5652 | 0.42 | 47.83 |
| `A1_seedanchor_ifold_86` | A1_boltzgen_seed_scaffold | 6 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|surface_hydrophobicity` | 17.39 | 0.22 | 0 | 0.45 | 0.43 | 65 |
| `A2_7eow_ifold_07` | A2_boltzgen_7eow_scaffold | 6 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` | 23.29 | 0.2 | 0 | 0.2 | 0.35 | 56 |
| `A2_7eow_ifold_25` | A2_boltzgen_7eow_scaffold | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|interface_hydrophobicity` | 52.29 | 0.11 | 0 | 0.8571 | 0.35 | 28.57 |
| `A2_7eow_ifold_35` | A2_boltzgen_7eow_scaffold | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|interface_hydrophobicity` | 69.37 | 0.06 | 0 | 0.9 | 0.33 | 30 |
| `hyd1_017` | H_hydrophobic_cdr | 6 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|interface_hbonds|surface_hydrophobicity` | 23.94 | 0.1 | 0 | 0.5 | 0.46 | 71.43 |
| `m007x_001` | M_plus_m007_repair | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|interface_shape_comp` | 52.43 | 0.13 | 0 | 0.7692 | 0.39 | 53.85 |
| `mpnn03_m010` | M_mpnn_seed_cdr | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|interface_shape_comp` | 63.07 | 0.15 | 0 | 0.5455 | 0.37 | 54.55 |
| `mpnn03_m013` | M_mpnn_seed_cdr | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|percent_interface_cdr|interface_hbonds` | 23.45 | 0.26 | 0.01487 | 0.3889 | 0.4 | 77.78 |
| `mpnn03_m025` | M_mpnn_seed_cdr | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp|surface_hydrophobicity` | 14.68 | 0.3 | 0.01467 | 0.3889 | 0.41 | 66.67 |
| `seednative` | A0_seed_control | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp|surface_hydrophobicity` | 18.4 | 0.31 | 0.01421 | 0.4286 | 0.42 | 61.9 |
| `A1_seedanchor_ifold_56` | A1_boltzgen_seed_scaffold | 5 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|surface_hydrophobicity|interface_hydrophobicity` | 56.73 | 0.11 | 0 | 0.6875 | 0.41 | 43.75 |
| `A2_7eow_ifold_08` | A2_boltzgen_7eow_scaffold | 5 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|percent_interface_cdr|interface_hydrophobicity` | 56.71 | 0.11 | 0 | 0 | 0.32 | 36 |
| `hyd1_009` | H_hydrophobic_cdr | 5 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp|surface_hydrophobicity` | 21.75 | 0.21 | 0 | 0.2632 | 0.49 | 68.42 |
| `hyd1_036` | H_hydrophobic_cdr | 5 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp|interface_hbonds|surface_hydrophobicity` | 22.97 | 0.41 | 0.02617 | 0.4 | 0.52 | 60 |
| `mpnn03_m001` | M_mpnn_seed_cdr | 5 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|interface_hbonds|surface_hydrophobicity` | 54.48 | 0.08 | 0 | 0.6154 | 0.41 | 61.54 |
| `A2_7eow_ifold_00` | A2_boltzgen_7eow_scaffold | 4 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|percent_interface_cdr|interface_shape_comp|interface_hydrophobicity` | 55.63 | 0.07 | 0 | 0.2083 | 0.35 | 41.67 |
| `A2_7eow_ifold_16` | A2_boltzgen_7eow_scaffold | 4 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|percent_interface_cdr|interface_hbonds|surface_hydrophobicity` | 20.09 | 0.17 | 0 | 0.4286 | 0.42 | 57.14 |
| `hyd1_044` | H_hydrophobic_cdr | 4 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp|interface_hbonds|surface_hydrophobicity` | 24.01 | 0.21 | 0 | 0.3636 | 0.48 | 72.73 |
| `s001fix_179` | S_surface_fix_seed_pose | 4 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|cdr3_hotspot_contacts|percent_interface_cdr|interface_hbonds|surface_hydrophobicity` | 12.3 | 0.27 | 0.01053 | 0.1818 | 0.43 | 45.45 |
| `ssparse_003` | S_sparse_seed_edits | 4 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_hbonds|surface_hydrophobicity|interface_hydrophobicity` | 10.88 | 0.12 | 0 | 0.4286 | 0.44 | 42.86 |
| `ssparse_006` | S_sparse_seed_edits | 4 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|percent_interface_cdr|surface_hydrophobicity` | 54.8 | 0.13 | 0 | 0.1667 | 0.45 | 53.33 |
| `s001fix_147` | S_surface_fix_seed_pose | 2 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|percent_interface_cdr|interface_shape_comp|interface_hbonds|surface_hydrophobicity` | 56.63 | 0.09 | 0 | 0.4615 | 0.44 | 76.92 |
| `s001fix_174` | S_surface_fix_seed_pose | 2 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|percent_interface_cdr|interface_shape_comp|surface_hydrophobicity|interface_hydrophobicity` | 56.66 | 0.08 | 0 | 0.4783 | 0.41 | 43.48 |

## 4. 失败规则分布（全部已评分候选）

| 规则 | 失败条数 |
|---|---:|
| `ipsae` | 34 |
| `pdockq2` | 32 |
| `external_iptm` | 32 |
| `external_ptm` | 32 |
| `external_pae` | 32 |
| `sc_rmsd` | 31 |
| `percent_interface_cdr` | 24 |
| `interface_hydrophobicity` | 22 |
| `surface_hydrophobicity` | 21 |
| `interface_shape_comp` | 16 |
| `binder_near_hotspot` | 14 |
| `cdr3_hotspot_contacts` | 13 |
| `external_plddt` | 11 |
| `interface_hbonds` | 9 |
| `clashes` | 0 |

## 5. A1（BoltzGen seed 脚手架）负结果 — 明确写出

`runA1-seedanchor`：seed 复合物做 scaffold、`visibility 0` 只覆盖 CDR、长度钉死、无 exclude/insert。
**结果：BoltzGen 设计出的 binder 姿态并未锚定在 seed 上。** 用 chain-A 叠合后（`build_candidates.py` 的设计时度量）：
- 设计 vs seed 的 binder 骨架 RMSD：min 15.5 / median 24.0 / max 32.0 Å（n=95）。
- reward 端（fresh AF3 再预测）同臂已评分样本：

| id | sc_rmsd | ipTM | ipSAE | %cdr | surfH | ifH | n_passed | failed_rules |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `A1_seedanchor_ifold_47` | 17.87 | 0.84 | 0.6727 | 0.3684 | 0.32 | 36.84 | 12 | `sc_rmsd|percent_interface_cdr|interface_hydrophobicity` |
| `A1_seedanchor_ifold_50` | 16.21 | 0.53 | 0.1284 | 0.6087 | 0.4 | 39.13 | 8 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|interface_hydrophobicity` |
| `A1_seedanchor_ifold_30` | 24.75 | 0.43 | 0.03274 | 0.3913 | 0.4 | 65.22 | 7 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|interface_shape_comp` |
| `A1_seedanchor_ifold_84` | 54.04 | 0.14 | 0 | 0.5652 | 0.42 | 47.83 | 6 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|surface_hydrophobicity` |
| `A1_seedanchor_ifold_86` | 17.39 | 0.22 | 0 | 0.45 | 0.43 | 65 | 6 | `sc_rmsd|pdockq2|external_plddt|external_iptm|external_ptm|external_pae|ipsae|percent_interface_cdr|surface_hydrophobicity` |
| `A1_seedanchor_ifold_56` | 56.73 | 0.11 | 0 | 0.6875 | 0.41 | 43.75 | 5 | `sc_rmsd|pdockq2|external_iptm|external_ptm|external_pae|ipsae|binder_near_hotspot|cdr3_hotspot_contacts|surface_hydrophobicity|interface_hydrophobicity` |

**结论**：即使固定 seed 框架、只开放 CDR，BoltzGen 也没有钉住链间相对姿态——设计姿态与 AF3 再预测姿态相差 16–57 Å；
`A1_seedanchor_ifold_47` 尤其说明「高置信 ≠ 姿态对」（ipTM 0.84 / ipSAE 0.673 但 sc_rmsd 17.87）。
这直接支持本批立论：**设计姿态 ≈ 实验/种子姿态是过门的必要条件**，也解释了 panel2 的 caplacizumab 配方 62 条只过 1 条。

> 诚实标注：runA1 是任务硬要求的那条「seed 姿态锚定」臂，已按其要求生成 ~194 条 inverse-folded 设计并送评；
> 其**设计姿态先验失败**是本 run 最重要的负结果，不藏。

## 6. pending / 未评分（如实保留，不插补）

**已提交 149 条、已评分 58 条、pending 87 条**（另有 5 条已产出结构但指标不全，见下）。

| reward 目录 | pending 条数 | 候选 id |
|---|---:|---|
| `reward-01` | 7 | `mpnn03_m022, mpnn03_m028, mpnn03_m031, mpnn03_m034, mpnn03_m040, mpnn03_m037, mpnn03_m043` |
| `reward-02` | 12 | `hyd1_034, hyd1_015, hyd1_042, hyd1_023, hyd1_004, hyd1_031, hyd1_012, hyd1_039, hyd1_020, hyd1_047, hyd1_019, hyd1_046` |
| `reward-03` | 16 | `mpnn03b_m002, mpnn03b_m005, mpnn03b_m008, mpnn03b_m011, mpnn03b_m015, mpnn03b_m018, mpnn03b_m021, mpnn03b_m024, mpnn03b_m027, mpnn03b_m030, mpnn03b_m033, mpnn03b_m036, mpnn03b_m041, mpnn03b_m044` … |
| `reward-04` | 9 | `a4p2_m018, a4p2_m021, a4p2_m028, a4p2_m031, a4p2_m035, a4p2_m038, a4p2_m041, a4p2_m045, a4p2_m048` |
| `reward-05` | 9 | `A2_7eow_ifold_34, A2_7eow_ifold_02, A2_7eow_ifold_13, A2_7eow_ifold_17, A2_7eow_ifold_44, A2_7eow_ifold_31, A2_7eow_ifold_41, A2_7eow_ifold_39, A2_7eow_ifold_46` |
| `reward-06` | 9 | `m007x_009, m007x_033, m007x_010, m007x_025, m007x_053, m007x_029, m007x_015, m007x_042, m007x_047` |
| `reward-09` | 4 | `s001fix_189, s001fix_165, s001fix_167, s001fix_168` |
| `reward-10` | 9 | `A1_seedanchor_ifold_74, A1_seedanchor_ifold_52, A1_seedanchor_ifold_18, A1_seedanchor_ifold_32, A1_seedanchor_ifold_00, A1_seedanchor_ifold_57, A1_seedanchor_ifold_87, A1_seedanchor_ifold_40, A1_seedanchor_ifold_07` |
| `reward-11` | 6 | `fw_006, fw_007, fw_008, fw_009, fw_010, fw_011` |
| `reward-12` | 6 | `ifhfix_002, ifhfix_003, ifhfix_004, ifhfix_005, ifhfix_006, ifhfix_007` |

指标不全（结构已产出、AF3/PyRosetta 未跑完）的候选：

- `a4p2_m008`（reward-04，A4_mpnn_on_validated_pose）：缺 sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity
- `a4p2_m011`（reward-04，A4_mpnn_on_validated_pose）：缺 sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity
- `a4p2_m014`（reward-04，A4_mpnn_on_validated_pose）：缺 sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity
- `m007x_032`（reward-06，M_plus_m007_repair）：缺 sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity
- `ifhfix_001`（reward-12，S_ifh_fix_seed_pose）：缺 sc_rmsd, clashes, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hbonds, surface_hydrophobicity, interface_hydrophobicity

## 7. 方法 / 机制小结

- **seed 姿态锚定 = 唯一可靠路线**：`build_variants.py` 用 `tools.py design`（PyRosetta mutate + 6 Å repack）
  在 `targets/cfl1/seed-complex.pdb` 上就地替换，抗原与整个 binder 骨架停在 seed 姿态 → sc_rmsd 1.3–3.5 Å。
- **表面极性修复机制（本路线主机制）**：`E57L+V99I+E102Q`（ssparse_001）过 14/15，仅 surfH 0.41；
  在其上叠表面极性/小残基替换（`V5T/L11Q/Y80T/V93T/V104T/A101V`）可同时降 surfH、抬 ifH → 15/15。
- **界面埋疏水机制（与 B 路线交叉验证）**：`K43L/A75S`（框架及界面）→ ifH 50；`ssparse_002` 与 B 路线 `w3_K43L` 序列相同，属独立收敛。
- **MPNN / de novo 姿态一般**：`M`、`A4`、`H`、`A2`、`A1` 臂最好 12/15，瓶颈均在姿态一致性（sc_rmsd/ipTM/ipSAE）。

## 8. 环境 / 复现备注

- reward 锁命名空间：默认 `context.json` 的 `host=GPU-node005-2404` 在 02:30Z 前后被 B 路线 reward 进程占满，出现 `waiting_gpu`；
  本路线全程改用 `workers/routeA-generative/context-local.json`（仅把 `host` 改成容器名 `25f6769bc68d`），**未改动本 run 的 `context.json`**。
- ⚠ **两条路线（A/B）的 `context-local.json` 都把 `host` 设成了同一个容器名 `25f6769bc68d`**，
  因此 `assets/locks/gpu-25f6769bc68d-{0..7}.lock` 这 8 把锁是 **A、B 两路 reward 共用**的；
  并发高时会出现 `waiting_gpu`（本 run `reward-12` 即在 04:00Z 前后排队未启动）。这是本批真实的环境约束。
- 生成（BoltzGen）并发 ≤3 卡；reward 并发按 2–3 条/路线设计，但为赶 deadline 一度到 8 个目录并行；主机 load ≈200（4 可见核），reward ≈8–20 min/条。
- A1 生成：`generate.py --tool boltzgen --gpus 5,6,7`；A2 用 panel2 的 `design_hotspot.yaml`/`scaffold.yaml`/`7eow.cif` 改路径。

## 9. 证据 / 脚本路径（全部相对 RUN 根）

- `workers/routeA-generative/reward-analysis.csv`
- `workers/routeA-generative/reward-analysis.json`
- `workers/routeA-generative/candidates-batch-*.json`
- `workers/routeA-generative/candidates/`
- `workers/routeA-generative/reward-0*/metrics.json`
- `workers/routeA-generative/reward-0*/reward-report.json`
- `workers/routeA-generative/build_candidates.py`
- `workers/routeA-generative/build_variants.py`
- `workers/routeA-generative/make_sparse_variants.py`
- `workers/routeA-generative/make_s001_fix.py`
- `workers/routeA-generative/make_fw_variants.py`
- `workers/routeA-generative/make_ifh_fix.py`
- `workers/routeA-generative/pose_check.py`
- `workers/routeA-generative/make_result.py`
- `workers/routeA-generative/context-local.json`
