# 通过率总览

口径与 `tasks/outputs/reward-audit/candidates.tsv`（`tasks/tools/reward_audit.py` 的缓存）一致：
「已评分」是缓存里的每一行候选，「通过」是 `rules_passed == 15`。

## 总体

| 已评分候选 | 15/15 通过 | 通过率 | 14/15 近通过 |
|---:|---:|---:|---:|
| 32150 | 1997 | 6.2% | 1682 |

## 逐 site

| site | evaluated | pass | pass_rate | best rules_passed |
|---|---:|---:|---:|---:|
| `arc-nl-vhh-exploration` | 1263 | 499 | 39.5% | 15/15 |
| `cep164-ntd-vhh-exploration` | 1239 | 364 | 29.4% | 15/15 |
| `cfl1-vhh-exploration` | 1196 | 206 | 17.2% | 15/15 |
| `egfr-vhh-exploration` | 945 | 158 | 16.7% | 15/15 |
| `bcma-vhh-exploration` | 1268 | 113 | 8.9% | 15/15 |
| `rfk-vhh-exploration` | 1272 | 87 | 6.8% | 15/15 |
| `ctla4-vhh-exploration` | 1551 | 86 | 5.5% | 15/15 |
| `idi2-vhh-exploration` | 558 | 85 | 15.2% | 15/15 |
| `pdl1-vhh-exploration` | 782 | 80 | 10.2% | 15/15 |
| `mzb1-vhh-exploration` | 150 | 68 | 45.3% | 15/15 |
| `hsa-d2-vhh-exploration` | 241 | 48 | 19.9% | 15/15 |
| `il20-il20ra-site` | 452 | 31 | 6.9% | 15/15 |
| `isg15-vhh-exploration` | 531 | 26 | 4.9% | 15/15 |
| `epo-vhh-exploration` | 442 | 24 | 5.4% | 15/15 |
| `il20-il20rb-site` | 532 | 22 | 4.1% | 15/15 |
| `phhy-vhh-exploration` | 173 | 21 | 12.1% | 15/15 |
| `cd28-vhh-exploration` | 572 | 18 | 3.1% | 15/15 |
| `il4ra-vhh-exploration` | 487 | 18 | 3.7% | 15/15 |
| `gsn-vhh-exploration` | 337 | 10 | 3.0% | 15/15 |
| `ox40-vhh-exploration` | 571 | 7 | 1.2% | 15/15 |
| `pmvk-vhh-exploration` | 343 | 6 | 1.7% | 15/15 |
| `cd86-vhh-exploration` | 209 | 4 | 1.9% | 15/15 |
| `cd9-ec2-vhh-exploration` | 388 | 4 | 1.0% | 15/15 |
| `il2-vhh-exploration` | 965 | 4 | 0.4% | 15/15 |
| `cfh-vhh-exploration` | 513 | 3 | 0.6% | 15/15 |
| `il15-vhh-exploration` | 644 | 3 | 0.5% | 15/15 |
| `hnmt-vhh-exploration` | 57 | 2 | 3.5% | 15/15 |
| `cd47-vhh-exploration` | 1174 | 0 | 0.0% | 14/15 |
| `cd80-vhh-exploration` | 362 | 0 | 0.0% | 14/15 |
| `fgf2-vhh-exploration` | 606 | 0 | 0.0% | 14/15 |
| `fxn-vhh-exploration` | 892 | 0 | 0.0% | 14/15 |
| `il13-vhh-exploration` | 786 | 0 | 0.0% | 14/15 |
| `il18-vhh-exploration` | 600 | 0 | 0.0% | 14/15 |
| `il3-germinal-site` | 356 | 0 | 0.0% | 14/15 |
| `il6-vhh-exploration` | 351 | 0 | 0.0% | 14/15 |
| `tigit-vhh-exploration` | 754 | 0 | 0.0% | 14/15 |
| `tim3-vhh-exploration` | 985 | 0 | 0.0% | 14/15 |
| `4-1bb-vhh-exploration` | 545 | 0 | 0.0% | 13/15 |
| `il1b-vhh-exploration` | 420 | 0 | 0.0% | 13/15 |
| `caix-catalytic-vhh-exploration` | 226 | 0 | 0.0% | 12/15 |
| `cd38-vhh-exploration` | 311 | 0 | 0.0% | 12/15 |
| `cdkn2a-vhh-exploration` | 622 | 0 | 0.0% | 12/15 |
| `gmcsf-vhh-exploration` | 290 | 0 | 0.0% | 12/15 |
| `her2-d4-fragment-vhh-exploration` | 220 | 0 | 0.0% | 12/15 |
| `mphosph8-cd-vhh-exploration` | 129 | 0 | 0.0% | 11/15 |
| `pd1-vhh-exploration` | 669 | 0 | 0.0% | 11/15 |
| `cd40-vhh-exploration` | 268 | 0 | 0.0% | 10/15 |
| `il22-vhh-exploration` | 56 | 0 | 0.0% | 10/15 |
| `il4-il4ra-site` | 289 | 0 | 0.0% | 10/15 |
| `lyz-vhh-exploration` | 422 | 0 | 0.0% | 10/15 |
| `vwf-a1-vhh-exploration` | 1016 | 0 | 0.0% | 10/15 |
| `cd16a-vhh-exploration` | 684 | 0 | 0.0% | 9/15 |
| `il33-vhh-exploration` | 809 | 0 | 0.0% | 9/15 |
| `lag3-d34-vhh-exploration` | 162 | 0 | 0.0% | 9/15 |
| `il21-vhh-exploration` | 215 | 0 | 0.0% | 8/15 |
| `lif-vhh-exploration` | 94 | 0 | 0.0% | 8/15 |
| `bace1-vhh-exploration` | 156 | 0 | 0.0% | 7/15 |

> **边界**：15/15 是**结构筛选**（fresh AF3 + Rosetta 的 15 条规则，
> 冻结合约见 `src/biology/reward.json`），不是实验结合/亲和力/功能证据。
> 通过只说明结构与置信度达标，是否值得湿实验需要专家判断。

