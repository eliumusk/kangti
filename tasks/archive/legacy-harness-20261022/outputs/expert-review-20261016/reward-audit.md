# Reward 全库审计 20261016

- 已评分候选 **32150** 条，`status=pass` **1997** 条，13/15 及以上 **4396** 条。
- 只读审计：本文件不改任何阈值、不跑预测。指标取自各 run 的 `reward-report.json`。
- 每条规则的分母是"该指标确实算出来的候选数"；缺失指标不算通过（与 reward 契约一致）。

## 逐条规则

| rule | op | 阈值 | 已评分 | 通过 | 通过率 | 最接近值 | 距阈值 |
|---|---|---|---|---|---|---|---|
| `sc_rmsd` | lt | 6.0 | 14208 | 4479 | 31.5% | 0.87 | 5.13（达到） |
| `clashes` | lt | 1 | 14208 | 14208 | 100.0% | 0 | 1（达到） |
| `pdockq2` | gt | 0.23 | 29264 | 7541 | 25.8% | 0.9008 | 0.6708（达到） |
| `external_plddt` | ge | 0.8 | 29264 | 17364 | 59.3% | 0.9456 | 0.1456（达到） |
| `external_iptm` | ge | 0.75 | 29264 | 6454 | 22.1% | 0.92 | 0.17（达到） |
| `external_ptm` | ge | 0.8 | 29264 | 7024 | 24.0% | 0.92 | 0.12（达到） |
| `external_pae` | lt | 8 | 29264 | 7667 | 26.2% | 2.9064 | 5.0936（达到） |
| `ipsae` | ge | 0.6 | 29264 | 4692 | 16.0% | 0.8455 | 0.2455（达到） |
| `binder_near_hotspot` | eq | True | 布尔指标 | 9045 | – | – | – |
| `cdr3_hotspot_contacts` | ge | 1 | 14208 | 9221 | 64.9% | 17 | 16（达到） |
| `percent_interface_cdr` | ge | 0.5 | 14208 | 9306 | 65.5% | 1 | 0.5（达到） |
| `interface_shape_comp` | ge | 0.6 | 14208 | 9686 | 68.2% | 0.83 | 0.23（达到） |
| `interface_hbonds` | ge | 3 | 14208 | 13857 | 97.5% | 29 | 26（达到） |
| `surface_hydrophobicity` | le | 0.4 | 14208 | 11166 | 78.6% | 0.19 | 0.21（达到） |
| `interface_hydrophobicity` | ge | 45 | 14208 | 8243 | 58.0% | 92.31 | 47.31（达到） |

## 只差一条规则的近通过

这些候选 15 项里只错 1 条，是最值得先看的；最后一列是"阈值放宽到这些候选的中位数"时的通过数。

| 只卡这一条的候选 | 候选数 | 该指标 min | 中位 | max | 现在的阈值 | 放宽到中位数的阈值 | 该阈值下会通过 |
|---|---|---|---|---|---|---|---|
| `ipsae` | 1337 | 0.3492 | 0.5496 | 0.5999 | ge 0.6 | ge 0.5496 | 669 |
| `interface_hydrophobicity` | 675 | 25 | 41.94 | 44.83 | ge 45 | ge 41.94 | 344 |
| `sc_rmsd` | 338 | 6.01 | 19.015 | 58.79 | lt 6.0 | lt 19.015 | 169 |
| `percent_interface_cdr` | 181 | 0.1429 | 0.2917 | 0.4839 | ge 0.5 | ge 0.2917 | 108 |
| `surface_hydrophobicity` | 159 | 0.41 | 0.41 | 0.51 | le 0.4 | le 0.41 | 92 |
| `interface_shape_comp` | 102 | 0.5 | 0.575 | 0.59 | ge 0.6 | ge 0.575 | 51 |
| `external_ptm` | 36 | 0.74 | 0.785 | 0.79 | ge 0.8 | ge 0.785 | 18 |
| `external_iptm` | 26 | 0.72 | 0.74 | 0.74 | ge 0.75 | ge 0.74 | 19 |
| `external_pae` | 12 | 8.1342 | 8.3633 | 9.1661 | lt 8 | lt 8.3633 | 6 |
| `pdockq2` | 9 | 0.1218 | 0.1663 | 0.215 | gt 0.23 | gt 0.1663 | 4 |
| `interface_hbonds` | 7 | 1 | 2 | 2 | ge 3 | ge 2.0 | 4 |
| `cdr3_hotspot_contacts` | 4 | 0 | 0 | 0 | ge 1 | ge 0.0 | 4 |

## 按 site

| site | 已评分候选 | 15/15 | 最好 rules_passed |
|---|---|---|---|
| `arc-nl-vhh-exploration` | 1263 | 499 | 15/15 |
| `cep164-ntd-vhh-exploration` | 1239 | 364 | 15/15 |
| `cfl1-vhh-exploration` | 1196 | 206 | 15/15 |
| `egfr-vhh-exploration` | 945 | 158 | 15/15 |
| `bcma-vhh-exploration` | 1268 | 113 | 15/15 |
| `rfk-vhh-exploration` | 1272 | 87 | 15/15 |
| `ctla4-vhh-exploration` | 1551 | 86 | 15/15 |
| `idi2-vhh-exploration` | 558 | 85 | 15/15 |
| `pdl1-vhh-exploration` | 782 | 80 | 15/15 |
| `mzb1-vhh-exploration` | 150 | 68 | 15/15 |
| `hsa-d2-vhh-exploration` | 241 | 48 | 15/15 |
| `il20-il20ra-site` | 452 | 31 | 15/15 |
| `isg15-vhh-exploration` | 531 | 26 | 15/15 |
| `epo-vhh-exploration` | 442 | 24 | 15/15 |
| `il20-il20rb-site` | 532 | 22 | 15/15 |
| `phhy-vhh-exploration` | 173 | 21 | 15/15 |
| `cd28-vhh-exploration` | 572 | 18 | 15/15 |
| `il4ra-vhh-exploration` | 487 | 18 | 15/15 |
| `gsn-vhh-exploration` | 337 | 10 | 15/15 |
| `ox40-vhh-exploration` | 571 | 7 | 15/15 |
| `pmvk-vhh-exploration` | 343 | 6 | 15/15 |
| `cd9-ec2-vhh-exploration` | 388 | 4 | 15/15 |
| `il2-vhh-exploration` | 965 | 4 | 15/15 |
| `cd86-vhh-exploration` | 209 | 4 | 15/15 |
| `il15-vhh-exploration` | 644 | 3 | 15/15 |
| `cfh-vhh-exploration` | 513 | 3 | 15/15 |
| `hnmt-vhh-exploration` | 57 | 2 | 15/15 |
| `il13-vhh-exploration` | 786 | 0 | 14/15 |
| `fxn-vhh-exploration` | 892 | 0 | 14/15 |
| `cd47-vhh-exploration` | 1174 | 0 | 14/15 |
| `cd80-vhh-exploration` | 362 | 0 | 14/15 |
| `fgf2-vhh-exploration` | 606 | 0 | 14/15 |
| `tigit-vhh-exploration` | 754 | 0 | 14/15 |
| `il6-vhh-exploration` | 351 | 0 | 14/15 |
| `il18-vhh-exploration` | 600 | 0 | 14/15 |
| `il3-germinal-site` | 356 | 0 | 14/15 |
| `tim3-vhh-exploration` | 985 | 0 | 14/15 |
| `4-1bb-vhh-exploration` | 545 | 0 | 13/15 |
| `il1b-vhh-exploration` | 420 | 0 | 13/15 |
| `gmcsf-vhh-exploration` | 290 | 0 | 12/15 |
| `caix-catalytic-vhh-exploration` | 226 | 0 | 12/15 |
| `cd38-vhh-exploration` | 311 | 0 | 12/15 |
| `her2-d4-fragment-vhh-exploration` | 220 | 0 | 12/15 |
| `cdkn2a-vhh-exploration` | 622 | 0 | 12/15 |
| `mphosph8-cd-vhh-exploration` | 129 | 0 | 11/15 |
| `pd1-vhh-exploration` | 669 | 0 | 11/15 |
| `il22-vhh-exploration` | 56 | 0 | 10/15 |
| `il4-il4ra-site` | 289 | 0 | 10/15 |
| `lyz-vhh-exploration` | 422 | 0 | 10/15 |
| `cd40-vhh-exploration` | 268 | 0 | 10/15 |
| `vwf-a1-vhh-exploration` | 1016 | 0 | 10/15 |
| `il33-vhh-exploration` | 809 | 0 | 9/15 |
| `lag3-d34-vhh-exploration` | 162 | 0 | 9/15 |
| `cd16a-vhh-exploration` | 684 | 0 | 9/15 |
| `lif-vhh-exploration` | 94 | 0 | 8/15 |
| `il21-vhh-exploration` | 215 | 0 | 8/15 |
| `bace1-vhh-exploration` | 156 | 0 | 7/15 |

## 近通过榜（≥13/15）

| # | site | id | passed | 未过规则 | report |
|---|---|---|---|---|---|
| 1 | `arc-nl-vhh-exploration` | `robust-003a` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-followup/reward-report.json` |
| 2 | `arc-nl-vhh-exploration` | `robust-004a` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-followup/reward-report.json` |
| 3 | `arc-nl-vhh-exploration` | `robust-004b` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-followup/reward-report.json` |
| 4 | `arc-nl-vhh-exploration` | `robust-007a` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-followup/reward-report.json` |
| 5 | `arc-nl-vhh-exploration` | `mpnn-003` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-01/reward-report.json` |
| 6 | `arc-nl-vhh-exploration` | `mpnn-004` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-01/reward-report.json` |
| 7 | `arc-nl-vhh-exploration` | `mpnn-007` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-01/reward-report.json` |
| 8 | `arc-nl-vhh-exploration` | `vhh04-01` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 9 | `arc-nl-vhh-exploration` | `vhh04-03` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 10 | `arc-nl-vhh-exploration` | `vhh04-04` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 11 | `arc-nl-vhh-exploration` | `vhh04-05` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 12 | `arc-nl-vhh-exploration` | `vhh04-06` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 13 | `arc-nl-vhh-exploration` | `vhh04-07` | 15/15 | — | `runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/reward-report.json` |
| 14 | `arc-nl-vhh-exploration` | `historical-seq-mpnn005-r33` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/coordinator/historical/reward-r33/reward-report.json` |
| 15 | `arc-nl-vhh-exploration` | `boltzgen-fallback-001` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/boltzgen/reward1/reward-report.json` |
| 16 | `arc-nl-vhh-exploration` | `boltzgen-fallback-002` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/boltzgen/reward1/reward-report.json` |
| 17 | `arc-nl-vhh-exploration` | `bindcraft2-mpnn001` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/bindcraft2/reward1/reward-report.json` |
| 18 | `arc-nl-vhh-exploration` | `bindcraft2-mpnn002` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/bindcraft2/reward1/reward-report.json` |
| 19 | `arc-nl-vhh-exploration` | `mpnn-001` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/germinal/reward/reward-report.json` |
| 20 | `arc-nl-vhh-exploration` | `mpnn-002` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/germinal/reward/reward-report.json` |
| 21 | `arc-nl-vhh-exploration` | `mpnn-004` | 15/15 | — | `runs/20261009-arc-nl-vhh-gentools-001/workers/germinal/reward/reward-report.json` |
| 22 | `arc-nl-vhh-exploration` | `rp-mpnn048s2-d2` | 15/15 | — | `runs/20261014-arc-nl-vhh-night-r1b-001/workers/route-b-conservative/reward-reuse-1/reward-report.json` |
| 23 | `arc-nl-vhh-exploration` | `rp-mpnn031s2-d3` | 15/15 | — | `runs/20261014-arc-nl-vhh-night-r1b-001/workers/route-b-conservative/reward-reuse-1/reward-report.json` |
| 24 | `arc-nl-vhh-exploration` | `rp-mpnn041s2-t1` | 15/15 | — | `runs/20261014-arc-nl-vhh-night-r1b-001/workers/route-b-conservative/reward-reuse-1/reward-report.json` |
| 25 | `arc-nl-vhh-exploration` | `rp-mpnn048s2-t2` | 15/15 | — | `runs/20261014-arc-nl-vhh-night-r1b-001/workers/route-b-conservative/reward-reuse-1/reward-report.json` |
