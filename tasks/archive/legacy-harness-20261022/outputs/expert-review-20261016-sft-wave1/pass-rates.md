# 通过率总览（label：sft-wave1、sft-wave1b）

**范围：仅 `label` 为 `sft-wave1`、`sft-wave1b` 的候选**（`candidates.tsv` 精确匹配）；全库口径见 `tasks/outputs/reward-audit/`。

口径与 `tasks/outputs/reward-audit/candidates.tsv`（`tasks/tools/reward_audit.py` 的缓存）一致：
「已评分」是上述范围内的每一行候选，「通过」是 `rules_passed == 15`。

## 总体

| 已评分候选 | 15/15 通过 | 通过率 | 14/15 近通过 |
|---:|---:|---:|---:|
| 19691 | 1364 | 6.9% | 889 |

## 逐 site

| site | evaluated | pass | pass_rate | best rules_passed |
|---|---:|---:|---:|---:|
| `arc-nl-vhh-exploration` | 595 | 267 | 44.9% | 15/15 |
| `cep164-ntd-vhh-exploration` | 560 | 218 | 38.9% | 15/15 |
| `cfl1-vhh-exploration` | 583 | 169 | 29.0% | 15/15 |
| `egfr-vhh-exploration` | 629 | 128 | 20.3% | 15/15 |
| `bcma-vhh-exploration` | 979 | 113 | 11.5% | 15/15 |
| `rfk-vhh-exploration` | 1085 | 87 | 8.0% | 15/15 |
| `mzb1-vhh-exploration` | 126 | 68 | 54.0% | 15/15 |
| `ctla4-vhh-exploration` | 617 | 51 | 8.3% | 15/15 |
| `idi2-vhh-exploration` | 127 | 48 | 37.8% | 15/15 |
| `hsa-d2-vhh-exploration` | 128 | 32 | 25.0% | 15/15 |
| `il20-il20ra-site` | 184 | 28 | 15.2% | 15/15 |
| `epo-vhh-exploration` | 255 | 24 | 9.4% | 15/15 |
| `isg15-vhh-exploration` | 310 | 23 | 7.4% | 15/15 |
| `phhy-vhh-exploration` | 171 | 21 | 12.3% | 15/15 |
| `cd28-vhh-exploration` | 497 | 18 | 3.6% | 15/15 |
| `il4ra-vhh-exploration` | 415 | 18 | 4.3% | 15/15 |
| `il20-il20rb-site` | 267 | 11 | 4.1% | 15/15 |
| `gsn-vhh-exploration` | 198 | 9 | 4.5% | 15/15 |
| `ox40-vhh-exploration` | 478 | 7 | 1.5% | 15/15 |
| `pmvk-vhh-exploration` | 132 | 6 | 4.5% | 15/15 |
| `cd86-vhh-exploration` | 77 | 4 | 5.2% | 15/15 |
| `cd9-ec2-vhh-exploration` | 263 | 4 | 1.5% | 15/15 |
| `il2-vhh-exploration` | 735 | 4 | 0.5% | 15/15 |
| `cfh-vhh-exploration` | 439 | 3 | 0.7% | 15/15 |
| `il15-vhh-exploration` | 502 | 3 | 0.6% | 15/15 |
| `cd47-vhh-exploration` | 1087 | 0 | 0.0% | 14/15 |
| `cd80-vhh-exploration` | 70 | 0 | 0.0% | 14/15 |
| `fgf2-vhh-exploration` | 371 | 0 | 0.0% | 14/15 |
| `fxn-vhh-exploration` | 372 | 0 | 0.0% | 14/15 |
| `il13-vhh-exploration` | 295 | 0 | 0.0% | 14/15 |
| `il18-vhh-exploration` | 472 | 0 | 0.0% | 14/15 |
| `il3-germinal-site` | 234 | 0 | 0.0% | 14/15 |
| `il6-vhh-exploration` | 153 | 0 | 0.0% | 14/15 |
| `tigit-vhh-exploration` | 277 | 0 | 0.0% | 14/15 |
| `tim3-vhh-exploration` | 698 | 0 | 0.0% | 14/15 |
| `il1b-vhh-exploration` | 312 | 0 | 0.0% | 13/15 |
| `caix-catalytic-vhh-exploration` | 205 | 0 | 0.0% | 12/15 |
| `cd38-vhh-exploration` | 224 | 0 | 0.0% | 12/15 |
| `cdkn2a-vhh-exploration` | 547 | 0 | 0.0% | 12/15 |
| `gmcsf-vhh-exploration` | 184 | 0 | 0.0% | 12/15 |
| `pd1-vhh-exploration` | 603 | 0 | 0.0% | 11/15 |
| `vwf-a1-vhh-exploration` | 957 | 0 | 0.0% | 10/15 |
| `il33-vhh-exploration` | 442 | 0 | 0.0% | 9/15 |
| `bace1-vhh-exploration` | 115 | 0 | 0.0% | 5/15 |
| `cd16a-vhh-exploration` | 612 | 0 | 0.0% | 5/15 |
| `cd40-vhh-exploration` | 107 | 0 | 0.0% | 5/15 |
| `lyz-vhh-exploration` | 160 | 0 | 0.0% | 5/15 |
| `4-1bb-vhh-exploration` | 458 | 0 | 0.0% | 4/15 |
| `il21-vhh-exploration` | 115 | 0 | 0.0% | 4/15 |
| `il4-il4ra-site` | 120 | 0 | 0.0% | 3/15 |
| `her2-d4-fragment-vhh-exploration` | 14 | 0 | 0.0% | 0/15 |
| `hnmt-vhh-exploration` | 2 | 0 | 0.0% | 0/15 |
| `il22-vhh-exploration` | 1 | 0 | 0.0% | 0/15 |
| `lag3-d34-vhh-exploration` | 76 | 0 | 0.0% | 0/15 |
| `mphosph8-cd-vhh-exploration` | 1 | 0 | 0.0% | 0/15 |
| `pdl1-vhh-exploration` | 55 | 0 | 0.0% | 0/15 |

> **边界**：15/15 是**结构筛选**（fresh AF3 + Rosetta 的 15 条规则，
> 冻结合约见 `src/biology/reward.json`），不是实验结合/亲和力/功能证据。
> 通过只说明结构与置信度达标，是否值得湿实验需要专家判断。

