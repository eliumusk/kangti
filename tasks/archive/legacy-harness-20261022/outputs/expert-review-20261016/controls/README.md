# 对照：同一套 15 项规则用在真实/已发表抗体上

（生成脚本：`tasks/tools/control_check.py`；下面每个靶点取与 seed 差异最小的可用参考。）
复核：`python3 tasks/tools/control_check.py`（只读 `tasks/outputs/reward-audit/` 缓存）。
可用前提：AF3 真的把实验复合物建出来了（`sc_rmsd < 6 Å`、`pdockq2 > 0.23`、`ipsae ≥ 0.5`）；姿态不对的参考不能用来校准界面指标。
每个靶点取"与 seed 差异最小"的那一条。

## 参考 binder 的逐条判定

| target | 参考 | 与 seed 差几个残基 | sc_rmsd | pdockq2 | ipsae | interface_hydrophobicity | 分数 | 未过规则 |
|---|---|---:|---:|---:|---:|---:|---|---|
| `arc-nl` | `seed-s02-mpnn-057` | 13 | 2.20 | 0.744 | 0.723 | 50.00 | 14/15 | — |
| `cd9-ec2` | `baseline_conservative_i57v` | 1 | 2.43 | 0.704 | 0.507 | 47.37 | 13/15 | `ipsae` |
| `cep164-ntd` | `seed_36z_ref` | 0 | 2.26 | 0.404 | 0.770 | 45.45 | 14/15 | — |
| `cfh` | `c32kA-seed_311` | — | 5.59 | 0.803 | 0.774 | 52.63 | 14/15 | — |
| `cfl1` | `control_S53N` | 1 | 1.53 | 0.689 | 0.771 | 39.13 | 13/15 | `interface_hydrophobicity` |
| `ctla4` | `seedcdr3_mpnn-001` | 7 | 1.81 | 0.721 | 0.607 | 40.00 | 13/15 | `interface_hydrophobicity` |
| `egfr` | `bb3_control_mpnn1_f47y` | 19 | 2.08 | 0.779 | 0.757 | 47.62 | 14/15 | — |
| `fxn` | `ref_4a7_9ho5_transfer_rebuilt` | — | 4.82 | 0.497 | 0.608 | 48.00 | 13/15 | `percent_interface_cdr` |
| `gsn` | `mv08-p4r101a-fromseed` | 3 | 2.00 | 0.847 | 0.721 | 46.67 | 14/15 | — |
| `hsa-d2` | `control_ctrl_hotspot_y32_s30v` | 11 | 2.39 | 0.811 | 0.790 | 45.45 | 14/15 | — |
| `idi2` | `seed_2pnynano_38813` | 0 | 1.41 | 0.862 | 0.769 | 38.89 | 13/15 | `interface_hydrophobicity` |
| `isg15` | `ctrl_seed_reference` | 0 | 3.82 | 0.714 | 0.667 | 26.09 | 13/15 | `interface_hydrophobicity` |
| `mzb1` | `ag-ref-28s54s` | 31 | 1.94 | 0.757 | 0.680 | 48.00 | 14/15 | — |
| `pdl1` | `bb3_control_mpnn1_f47y` | — | 2.51 | 0.814 | 0.769 | 47.37 | 14/15 | — |
| `phhy` | `q025-combo14-control` | 47 | 3.25 | 0.728 | 0.754 | 55.56 | 14/15 | — |
| `tigit` | `bcfbc_native_design_l120_18fec9f250df70c3_candidate9` | — | 4.47 | 0.559 | 0.593 | 50.00 | 12/15 | `ipsae`, `cdr3_hotspot_contacts` |

- n=16，`interface_hydrophobicity`：26.09, 38.89, 39.13, 40, 45.45, 45.45, 46.67, 47.37, 47.37, 47.62, 48, 48, 50, 50, 52.63, 55.56
- 中位 47.37，**12/16 达到 ≥45**
- 其中「与 seed 差 0 个残基」= 未改动的真实 binder：`cep164-ntd`、`idi2`、`isg15`
- 未过规则的参考 binder，扣分点都是 `interface_hydrophobicity` 一条。

## 读法与下一步

- 真抗体在这把尺子上并不都过门。要判定阈值，先得把"对照口径"固定下来——现在面板里
  同一靶点不同 run 各自造了不同的 reference，多数还改过序列。
- 未改动的参考只有极少几条，不是因为实验复合物少，而是因为**我们从没有系统地把未改动的
  seed 送进 reward**。`targets/*/seed-complex.pdb` 都已就位，4 条界面指标（含
  `interface_hydrophobicity`）只用 PyRosetta、不需要 AF3，补这个对照成本很低。
- 在那之前不要动全局阈值：`src/biology/reward.json` 是冻结契约，改了就与 10202 条历史不可比。

> 本文件只陈述分布，不改任何阈值。
