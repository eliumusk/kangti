# 夜批结果（2026-10-14T09:50Z 刷新）

## 两个任务书口径对比

| 口径 | 已评分候选 | 15/15 | ≥14/15 | 通过率 |
|---|---|---|---|---|
| 其他/早期 | 5142 | **172** | 363 | 3.35% |
| 新任务书（两路线 + 姿态锚定） | 1927 | **208** | 487 | 10.79% |
| 旧任务书（只推生成式工具） | 4851 | **158** | 376 | 3.26% |

## 夜批（label `night-*`）按 site

| site | 已评分候选 | 15/15 | 最好 rules_passed |
|---|---|---|---|
| `cep164-ntd-vhh-exploration` | 181 | 56 | 15/15 |
| `arc-nl-vhh-exploration` | 101 | 40 | 15/15 |
| `cfl1-vhh-exploration` | 217 | 35 | 15/15 |
| `ctla4-vhh-exploration` | 492 | 28 | 15/15 |
| `egfr-vhh-exploration` | 124 | 25 | 15/15 |
| `hsa-d2-vhh-exploration` | 38 | 10 | 15/15 |
| `pdl1-vhh-exploration` | 181 | 8 | 15/15 |
| `isg15-vhh-exploration` | 147 | 3 | 15/15 |
| `il20-il20rb-site` | 51 | 3 | 15/15 |
| `cd9-ec2-vhh-exploration` | 93 | 0 | 14/15 |
| `il20-il20ra-site` | 27 | 0 | 14/15 |
| `fxn-vhh-exploration` | 137 | 0 | 14/15 |
| `il13-vhh-exploration` | 136 | 0 | 14/15 |
| `phhy-vhh-exploration` | 2 | 0 | 0/15 |

夜批合计：**1927 条已评分 / 208 条 15/15**。

注意：旧口径的通过候选几乎全部集中在 `arc-nl` 一个 site，比较通过率时请把 site 拆开看。

数字来源：`tasks/outputs/reward-audit/candidates.tsv`（由 `tasks/tools/reward_audit.py` 重扫 runs/ 得到）。
阈值未改动；逐规则分布见 `tasks/outputs/reward-audit/reward-audit-*.md`。
