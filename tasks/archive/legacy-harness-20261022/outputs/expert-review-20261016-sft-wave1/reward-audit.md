# Reward 审计（范围：label = `sft-wave1`、`sft-wave1b`）

**范围：仅 `label` 为 `sft-wave1`、`sft-wave1b` 的候选**（`candidates.tsv` 精确匹配）；全库口径见 `tasks/outputs/reward-audit/`。
- 已评分候选 **19691** 条，`status=pass` **1364** 条，13/15 及以上 **2649** 条。
- 口径与 `tasks/tools/reward_audit.py` 完全一致（直接复用其 audit/single_failure/site_table/near_misses）；指标取自各 run 的 `reward-report.json`，缺失指标不算通过。
- 只读审计：不改阈值、不跑预测。

## 逐条规则

| rule | op | 阈值 | 已评分 | 通过 | 通过率 | 最接近值 | 距阈值 |
|---|---|---|---|---|---|---|---|
| `sc_rmsd` | lt | 6.0 | 2822 | 2104 | 74.6% | 0.89 | 5.11（达到） |
| `clashes` | lt | 1 | 2822 | 2822 | 100.0% | 0 | 1（达到） |
| `pdockq2` | gt | 0.23 | 17861 | 5384 | 30.1% | 0.8992 | 0.6692（达到） |
| `external_plddt` | ge | 0.8 | 17861 | 11275 | 63.1% | 0.9456 | 0.1456（达到） |
| `external_iptm` | ge | 0.75 | 17861 | 4567 | 25.6% | 0.92 | 0.17（达到） |
| `external_ptm` | ge | 0.8 | 17861 | 5021 | 28.1% | 0.92 | 0.12（达到） |
| `external_pae` | lt | 8 | 17861 | 5386 | 30.2% | 2.9774 | 5.0226（达到） |
| `ipsae` | ge | 0.6 | 17861 | 3281 | 18.4% | 0.8346 | 0.2346（达到） |
| `binder_near_hotspot` | eq | True | 布尔指标 | 2730 | – | – | – |
| `cdr3_hotspot_contacts` | ge | 1 | 2822 | 2681 | 95.0% | 17 | 16（达到） |
| `percent_interface_cdr` | ge | 0.5 | 2822 | 2572 | 91.1% | 1 | 0.5（达到） |
| `interface_shape_comp` | ge | 0.6 | 2822 | 2606 | 92.3% | 0.81 | 0.21（达到） |
| `interface_hbonds` | ge | 3 | 2822 | 2804 | 99.4% | 29 | 26（达到） |
| `surface_hydrophobicity` | le | 0.4 | 2822 | 2552 | 90.4% | 0.22 | 0.18（达到） |
| `interface_hydrophobicity` | ge | 45 | 2822 | 2252 | 79.8% | 77.78 | 32.78（达到） |

## 只差一条规则的近通过

这些候选 15 项里只错 1 条，是最值得先看的；最后一列是"阈值放宽到这些候选的中位数"时的通过数。

| 只卡这一条的候选 | 候选数 | 该指标 min | 中位 | max | 现在的阈值 | 放宽到中位数的阈值 | 该阈值下会通过 |
|---|---|---|---|---|---|---|---|
| `ipsae` | 1137 | 0.3492 | 0.5465 | 0.5999 | ge 0.6 | ge 0.5465 | 570 |
| `sc_rmsd` | 305 | 6.01 | 20.66 | 58.79 | lt 6.0 | lt 20.66 | 152 |
| `interface_hydrophobicity` | 303 | 25 | 42.11 | 44.83 | ge 45 | ge 42.11 | 155 |
| `surface_hydrophobicity` | 96 | 0.41 | 0.41 | 0.47 | le 0.4 | le 0.41 | 63 |
| `percent_interface_cdr` | 83 | 0.1429 | 0.32 | 0.4839 | ge 0.5 | ge 0.32 | 44 |
| `interface_shape_comp` | 76 | 0.52 | 0.57 | 0.59 | ge 0.6 | ge 0.57 | 60 |
| `external_ptm` | 35 | 0.74 | 0.78 | 0.79 | ge 0.8 | ge 0.78 | 28 |
| `external_iptm` | 26 | 0.72 | 0.74 | 0.74 | ge 0.75 | ge 0.74 | 19 |
| `external_pae` | 12 | 8.1342 | 8.3633 | 9.1661 | lt 8 | lt 8.3633 | 6 |
| `pdockq2` | 9 | 0.1218 | 0.1663 | 0.215 | gt 0.23 | gt 0.1663 | 4 |
| `interface_hbonds` | 7 | 1 | 2 | 2 | ge 3 | ge 2.0 | 4 |
| `cdr3_hotspot_contacts` | 4 | 0 | 0 | 0 | ge 1 | ge 0.0 | 4 |

## 按 site

| site | 已评分候选 | 15/15 | 最好 rules_passed |
|---|---|---|---|
| `arc-nl-vhh-exploration` | 595 | 267 | 15/15 |
| `cep164-ntd-vhh-exploration` | 560 | 218 | 15/15 |
| `cfl1-vhh-exploration` | 583 | 169 | 15/15 |
| `egfr-vhh-exploration` | 629 | 128 | 15/15 |
| `bcma-vhh-exploration` | 979 | 113 | 15/15 |
| `rfk-vhh-exploration` | 1085 | 87 | 15/15 |
| `mzb1-vhh-exploration` | 126 | 68 | 15/15 |
| `ctla4-vhh-exploration` | 617 | 51 | 15/15 |
| `idi2-vhh-exploration` | 127 | 48 | 15/15 |
| `hsa-d2-vhh-exploration` | 128 | 32 | 15/15 |
| `il20-il20ra-site` | 184 | 28 | 15/15 |
| `epo-vhh-exploration` | 255 | 24 | 15/15 |
| `isg15-vhh-exploration` | 310 | 23 | 15/15 |
| `phhy-vhh-exploration` | 171 | 21 | 15/15 |
| `cd28-vhh-exploration` | 497 | 18 | 15/15 |
| `il4ra-vhh-exploration` | 415 | 18 | 15/15 |
| `il20-il20rb-site` | 267 | 11 | 15/15 |
| `gsn-vhh-exploration` | 198 | 9 | 15/15 |
| `ox40-vhh-exploration` | 478 | 7 | 15/15 |
| `pmvk-vhh-exploration` | 132 | 6 | 15/15 |
| `cd86-vhh-exploration` | 77 | 4 | 15/15 |
| `il2-vhh-exploration` | 735 | 4 | 15/15 |
| `cd9-ec2-vhh-exploration` | 263 | 4 | 15/15 |
| `il15-vhh-exploration` | 502 | 3 | 15/15 |
| `cfh-vhh-exploration` | 439 | 3 | 15/15 |
| `il13-vhh-exploration` | 295 | 0 | 14/15 |
| `cd47-vhh-exploration` | 1087 | 0 | 14/15 |
| `fxn-vhh-exploration` | 372 | 0 | 14/15 |
| `il6-vhh-exploration` | 153 | 0 | 14/15 |
| `il18-vhh-exploration` | 472 | 0 | 14/15 |
| `cd80-vhh-exploration` | 70 | 0 | 14/15 |
| `fgf2-vhh-exploration` | 371 | 0 | 14/15 |
| `il3-germinal-site` | 234 | 0 | 14/15 |
| `tim3-vhh-exploration` | 698 | 0 | 14/15 |
| `tigit-vhh-exploration` | 277 | 0 | 14/15 |
| `il1b-vhh-exploration` | 312 | 0 | 13/15 |
| `caix-catalytic-vhh-exploration` | 205 | 0 | 12/15 |
| `gmcsf-vhh-exploration` | 184 | 0 | 12/15 |
| `cd38-vhh-exploration` | 224 | 0 | 12/15 |
| `cdkn2a-vhh-exploration` | 547 | 0 | 12/15 |
| `pd1-vhh-exploration` | 603 | 0 | 11/15 |
| `vwf-a1-vhh-exploration` | 957 | 0 | 10/15 |
| `il33-vhh-exploration` | 442 | 0 | 9/15 |
| `lyz-vhh-exploration` | 160 | 0 | 5/15 |
| `cd40-vhh-exploration` | 107 | 0 | 5/15 |
| `cd16a-vhh-exploration` | 612 | 0 | 5/15 |
| `bace1-vhh-exploration` | 115 | 0 | 5/15 |
| `il21-vhh-exploration` | 115 | 0 | 4/15 |
| `4-1bb-vhh-exploration` | 458 | 0 | 4/15 |
| `il4-il4ra-site` | 120 | 0 | 3/15 |
| `pdl1-vhh-exploration` | 55 | 0 | 0/15 |
| `her2-d4-fragment-vhh-exploration` | 14 | 0 | 0/15 |
| `mphosph8-cd-vhh-exploration` | 1 | 0 | 0/15 |
| `hnmt-vhh-exploration` | 2 | 0 | 0/15 |
| `il22-vhh-exploration` | 1 | 0 | 0/15 |
| `lag3-d34-vhh-exploration` | 76 | 0 | 0/15 |

## 近通过榜（≥13/15，范围内）

| # | site | id | passed | 未过规则 | report |
|---|---|---|---|---|---|
| 1 | `arc-nl-vhh-exploration` | `ns-if160-S54A` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 2 | `arc-nl-vhh-exploration` | `ns-mpnn041s2-H28M` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 3 | `arc-nl-vhh-exploration` | `ns2-if160-S53M` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 4 | `arc-nl-vhh-exploration` | `ns2-mpnn035s2-H28L` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 5 | `arc-nl-vhh-exploration` | `ns2-mpnn041s2-R33V` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 6 | `arc-nl-vhh-exploration` | `ns-mpnn048s2-K57L` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 7 | `arc-nl-vhh-exploration` | `ns2-if160-N112I` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 8 | `arc-nl-vhh-exploration` | `ns-mpnn035s2-S30A` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 9 | `arc-nl-vhh-exploration` | `ns-mpnn041s2-K57L` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 10 | `arc-nl-vhh-exploration` | `ns2-mpnn035s2-S52I` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 11 | `arc-nl-vhh-exploration` | `ns2-mpnn048s2-T100L` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json` |
| 12 | `arc-nl-vhh-exploration` | `gen-a11_spec_a11_55` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 13 | `arc-nl-vhh-exploration` | `gen-a11_spec_a11_13` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 14 | `arc-nl-vhh-exploration` | `deriv-xg31_S53Y` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 15 | `arc-nl-vhh-exploration` | `deriv-xg31_D33V` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 16 | `arc-nl-vhh-exploration` | `deriv-xa04_K100Y` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 17 | `arc-nl-vhh-exploration` | `deriv-xg42_K100Y` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-reuse-01/reward-report.json` |
| 18 | `arc-nl-vhh-exploration` | `gen-a01_spec_a01_05` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a-newgen-01/reward-report.json` |
| 19 | `arc-nl-vhh-exploration` | `psp-if160-P28I` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 20 | `arc-nl-vhh-exploration` | `psp-mpnn048s2-P28I` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 21 | `arc-nl-vhh-exploration` | `psp-if160-P30V` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 22 | `arc-nl-vhh-exploration` | `psp-mpnn001s2-P28F` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 23 | `arc-nl-vhh-exploration` | `psp-mpnn001s2-P30V` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 24 | `arc-nl-vhh-exploration` | `psp-mpnn041s2-P31V` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
| 25 | `arc-nl-vhh-exploration` | `psp-mpnn041s2-P33L` | 15/15 | — | `runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-reuse-03/reward-report.json` |
