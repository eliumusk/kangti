# 给生物专家的复核包（2026-10-16） — label：sft-wave1、sft-wave1b

**范围：仅 `label` 为 `sft-wave1`、`sft-wave1b` 的候选**（`candidates.tsv` 精确匹配）；全库口径见 `tasks/outputs/reward-audit/`。

这批候选全部通过了同一套 15 项结构筛选（`src/biology/reward.json`，冻结合约）。
我们希望请你判断的是：**这些候选里哪些值得进入湿实验，哪些只是"结构上好看"**。

## 包里有什么

- `results.tsv`：**全部 1364 条** 15/15 候选，一条一行，含序列、15 项实测值、
  与 seed binder 的相似度、以及它离失败最近的那条规则。没有被精选藏起来的部分。
- `pass-rates.md`：总体与逐 site 的通过率（已评分 19691 条、15/15 1364 条、14/15 近通过），口径与 reward 审计缓存 `candidates.tsv` 一致。
- `reward-audit.md`：reward 审计报告（本包**仅含范围内的统计**，由 `reward_audit.py` 的同一套函数对过滤后候选生成，勿当全库报告。）
- `near-miss.md`：**14/15 的近通过**——只差一条规则被拦下的那批，按未过规则分组。
- `tool-chains.tsv`：**全部通过候选**的工具链索引（一条一行）：归因工具与证据等级、
  生成步输出、reward 报告与尝试次数。这是全量索引；`candidates/` 里的卡片是抽样详细页，
  两者可以互查。
- `candidates/`：抽样 60 条、逐条一页卡片。每页有序列、15 项实测值 vs 门槛（标出最脆弱的三条）、
  **这个抗体对应的工具调用**、以及 reward 调用记录和证据路径。
- `controls/`：同一个筛选用在**真实实验/已发表抗体**上的结果，用来判断这把尺子本身准不准。
- `prompts/`：我们给 agent 的提示词原文（主智能体 + 子智能体），以及每个 run 记录的哈希。
- `workflows/`：**每个靶点一条路线说明**，原文摘自当时子智能体的 result.md。
- `tool-attribution.md`：这些抗体分别出自哪个工具，以及新增的工具到底有没有派上用场。
- 旧的 `workflow_review/` 已移入 `tasks/archive/workflow_review-20261011/`，由本包取代。

## 请专家优先回答的三个问题

1. **这些序列像不像能结合的纳米抗体？** 重点看 CDR3 的长度/成环、是否有非典型的半胱氨酸、
   框架是否保持 VHH 的典型特征。
2. **"离失败最近的规则"那一列，是不是正好落在你最不放心的候选上？** 我们把它列出来，
   就是想请你用经验判断这 15 项是不是在度量你关心的东西。
3. **`interface_hydrophobicity`（阈值 ≥45）** 这条是否合理：真实晶体对照只有 45.45，
   面板里几个已发表纳米抗体反而不过（`controls/` 里有表）。这条要不要改、怎么改，
   我们不会自己动，等你定。

## 先说清边界

- 这是**结构筛选协议**，不是实验结合/亲和力/功能测量。通过只代表结构与置信度达标。
- 通过候选仍高度集中：最多的两个 site 是 `arc-nl-vhh-exploration` 267 条、`cep164-ntd-vhh-exploration` 218 条，合计 485/1364 条；本包共有 25 个 site 出现过 15/15。
- 多数通过候选与 seed binder 骨架高度相似（CDR 级重设计），不是全新的骨架；
  `results.tsv` 的 `identity_to_seed` 一列是逐条的实测相似度。

## 复核方式

```bash
python3 tasks/tools/expert_review.py --date 20261016 --labels sft-wave1,sft-wave1b   # 重新生成整个包（只读 runs/）
# 输出到 tasks/outputs/expert-review-20261016-sft-wave1；换目录用 --output PATH
```

## 贴线通过的情况（这是最需要专家看的一节）

在 1364 条通过候选里，有 **319 条（23%）是贴着阈值过的**（余量 < 1%，也就是恰好压在门槛上）。
按规则分布：`surface_hydrophobicity` 99 条、`interface_hydrophobicity` 60 条、`cdr3_hotspot_contacts` 58 条、`interface_shape_comp` 25 条、`ipsae` 22 条、`external_ptm` 21 条、`external_iptm` 12 条、`interface_hbonds` 11 条、`percent_interface_cdr` 9 条、`sc_rmsd` 2 条。

下面列 12 条例子。**如果这些恰恰是你最不放心的候选，那说明这 15 项确实在度量你关心的东西；如果不是，请告诉我们缺了什么。**

| site | id | 贴的是哪条 | 实测 | 门槛 |
|---|---|---|---|---|
| `cep164-ntd-vhh-exploration` | `pa_m1_des_an2_design_32_s3n1_desurface_d2` | `interface_shape_comp` | 0.6 | ge 0.6 |
| `cep164-ntd-vhh-exploration` | `pa_an2_design_32_desurface_d1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_m1_hyd_an4_design_30_s1n2_desurface_d1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_m1_hyd_an4_design_30_s1n3_desurface_d1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_an1_design_04_desurface_alt5` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_m1_des_an2_design_32_s1n1_hydrophobize_h1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_an2_design_24_hydrophobize_h1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `pa_m1_des_an2_design_32_s2n3_hydrophobize_h2` | `interface_shape_comp` | 0.6 | ge 0.6 |
| `cep164-ntd-vhh-exploration` | `m2_hyd_an2_design_24_s5n2` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `m2_hyd_an2_design_24_s4n3` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `m2_des_m0_des_an4_design_04_s2n1_s4n1` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `rb_b018_mpnn-026` | `surface_hydrophobicity` | 0.4 | le 0.4 |
