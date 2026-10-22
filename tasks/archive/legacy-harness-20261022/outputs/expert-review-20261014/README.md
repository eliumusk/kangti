# 给生物专家的复核包（2026-10-14）

这批候选全部通过了同一套 15 项结构筛选（`src/biology/reward.json`，冻结合约）。
我们希望请你判断的是：**这些候选里哪些值得进入湿实验，哪些只是"结构上好看"**。

## 包里有什么

- `results.tsv`：**全部 538 条** 15/15 候选，一条一行，含序列、15 项实测值、
  与 seed binder 的相似度、以及它离失败最近的那条规则。没有被精选藏起来的部分。
- `near-miss.md`：**14/15 的近通过**——只差一条规则被拦下的那批，按未过规则分组。
- `candidates/`：逐条一页卡片。每页有序列、15 项实测值 vs 门槛（标出最脆弱的三条）、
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
- 通过候选高度集中在 `arc-nl` 与 `cep164-ntd` 两个抗原上（205/538），其余 9 个抗原合计 187 条。
- 多数通过候选与 seed binder 骨架高度相似（CDR 级重设计），不是全新的骨架；
  `results.tsv` 的 `identity_to_seed` 一列是逐条的实测相似度。

## 复核方式

```bash
python3 tasks/tools/expert_review.py     # 重新生成整个包（只读 runs/）
```

## 贴线通过的情况（这是最需要专家看的一节）

在 538 条通过候选里，有 **93 条（17%）是贴着阈值过的**（余量 < 1%，也就是恰好压在门槛上）。
按规则分布：`surface_hydrophobicity` 36 条、`interface_hydrophobicity` 19 条、`cdr3_hotspot_contacts` 17 条、`ipsae` 10 条、`interface_shape_comp` 6 条、`percent_interface_cdr` 4 条、`sc_rmsd` 1 条。

下面列 12 条例子。**如果这些恰恰是你最不放心的候选，那说明这 15 项确实在度量你关心的东西；如果不是，请告诉我们缺了什么。**

| site | id | 贴的是哪条 | 实测 | 门槛 |
|---|---|---|---|---|
| `cep164-ntd-vhh-exploration` | `u006-cep164-ntd` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `il20-il20ra-site` | `repose_histfix` | `interface_shape_comp` | 0.6 | ge 0.6 |
| `cep164-ntd-vhh-exploration` | `an3_design_03` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `an5_design_29` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `m19n2` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `w5_an3_design_27` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `w5_an5_design_18` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `v22_an1_design_12` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `w13_an2_design_06` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `z41_an1_design_25` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cep164-ntd-vhh-exploration` | `z41_an2_design_16` | `surface_hydrophobicity` | 0.4 | le 0.4 |
| `cfl1-vhh-exploration` | `w3L_Q102L` | `cdr3_hotspot_contacts` | 1 | ge 1 |
