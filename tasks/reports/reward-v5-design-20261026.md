# Reward V5 设计文档（供外部审计）

- 版本：v5.0-draft
- 日期：2026-10-26
- 状态：设计稿；未实现；生产 reward 仍是 V4（V2/V4 文件未动）
- 读者：外部审阅 AI。假定读者懂 ML/统计，但不假定懂抗体生物学；术语在 §1.3 解释
- 目的：在「无湿实验、agent 可无限生成、reward 只是内部信号」的约束下，把 V4 的
  「15 条规则 AND」改成一个可审计、可校准、抗过拟合的**在线验证器**

---

## 0. 给审阅者的十行摘要

1. 系统是 agent 驱动的 VHH（纳米抗体）设计实验室；agent 可以无限生成候选，唯一的
   自动反馈是 reward。
2. 现 reward V4 = 15 条规则的 AND。其中 6 条来自 AF3 结构预测的置信度，9 条来自
   PyRosetta 几何/接触；**全部通过才算 pass**。
3. 实测：33 个真实 VHH-抗原复合物只有 **2/33** 过 Stage-I；Adaptyv 195 条 de novo
   设计上 V2 灵敏度 **5.0%**、特异度 **97.7%**（8 靶点集），留出 3 靶点却是
   **52.9%/69.6%**；与 Kd 的相关性 **r≈0.06–0.10**。
4. 所以 V4 实际在验证「AF3 能否自信地重建这个界面 + 几何是否合理」，**不是**
   「是否结合」。
5. V4 十靶点实战 44 个 pass，但 38 个是 seed 或 ≤8 个突变的近邻；isg15 的 pass
   就是 seed 原序列；没有可证明的新 paratope 家族；锚定层在实战中没有改变任何判定。
6. 无湿实验 + 无限生成 ⇒ **top-N 不可用**（没有固定下游预算）。需要的是在线
   `pass / unknown / fail` 验证器；阈值不是问题，阈值就是验证器的实现方式。
7. V5 设计：**L0 有效性硬门**（客观、便宜）+ **L1 单一证据分数**（同样特征加权，
   不是 15 个 AND）+ **L2 一条阈值 + 一个"未定"带** + **级联**（便宜在前，贵在后）。
8. 无标签时分数是「共识分」（decoy 归一化 + 先验权重）；有标签时是校准的
   `P(bind)`（Adaptyv 195 条，留一靶点交叉验证）。
9. 抗游戏化：held-out 特征组、阈值抖动、多样性下限、尝试预算、对抗 FPR 审计、
   跨靶点/打乱序列 canary。
10. 验收两级：**可用**（AUC≥0.65，FPR≤10% 时灵敏度≥40%）与**已验证**
    （AUC≥0.80，PPV≥2× prevalence）。达不到就如实叫「共识验证器」，不叫「结合
    验证器」。

---

## 1. 背景、约束与目标

### 1.1 系统在做什么

- 输入：一个抗原靶点（结构 + 表位/热点）、一个可选的实验种子复合物（已知结合该
  靶点的 VHH）、历史 journal。
- agent：读文件、提假设、选生成器（BoltzGen / RFantibody / IgGM / Germinal /
  BindCraft2 / Mosaic）、调用固定科学工具、读逐规则反馈、决定下一步。
- 工具：AF3 全预测、ipSAE、PyRosetta 几何、ProteinMPNN、Chai-1、ESMFold2 等。
- 事实源：append-only `journal.jsonl`；`memory` 是从 journal 重建的只读视图。
- 输出：`experiment` / `candidate` / `evaluation` / `observation` 记录，以及
  artifact（PDB、metrics JSON、Rosetta 结果）。

### 1.2 四条硬约束（决定了 V5 的形态）

1. **没有湿实验**：短期不会有 SPR/BLI/细胞读出。唯一可用的真标签是公开的、
   有湿实验的设计集（例如 Adaptyv/BoltzGen 195 条）。
2. **生成无限**：agent 可以持续生成、评估、再生成；不存在"候选池耗尽"。
3. **reward 是内部信号**：不是对客户的质量承诺，而是 agent 的停止/继续信号，
   未来会迭代。
4. **验证成本是瓶颈**：每个候选一次 AF3 约 2 分钟 + Rosetta relax 约 100 秒；
   无限生成时，验证器的**每次调用成本**决定吞吐。

### 1.3 术语表（给非生物读者）

| 术语 | 含义 |
|---|---|
| VHH / 纳米抗体 | 单域抗体，约 110–130 个氨基酸；本项目的 candidate_kind |
| CDR1/2/3 | 抗体上负责接触抗原的三个环；CDR3 通常贡献最大 |
| paratope | 抗体一侧实际参与结合的表面（通常由 CDR 构成） |
| epitope / hotspot | 抗原一侧被结合的表面 / 指定的关键残基 |
| seed | 已由实验证明能结合靶点的 VHH（常有晶体结构）；"种子改造"= 在它基础上改序列 |
| de novo | 没有已知 binder，仅根据靶点表面从零设计新抗体 |
| AF3 | AlphaFold3，本项目的主要共折叠预测器 |
| ipTM / ipSAE / pDockQ2 / pLDDT / PAE | AF3 的置信度指标；越高/越低代表模型对界面越自信，**不等于亲和力** |
| decoy | 用作负对照的序列/结构（无关 VHH、CDR 打乱、姿态错位） |
| Stage-I / Stage-G | 本项目的两段漏斗：AF3+ipSAE（Stage-I）/ PyRosetta 几何（Stage-G） |
| FPR / 灵敏度 / PPV / AUC | 假阳性率 / 真阳性召回 / 过线者中真 binder 的比例 / 排序判别力 |

### 1.4 目标（V5 要解决什么）

- 让"过线"有一个**可解释、可校准**的含义，而不是 15 个阈值的偶然交集。
- 让验证器在**无限生成**下不容易被 agent 优化/游戏。
- 让验证器在**没有湿实验**时仍能诚实地输出"我不知道"。
- 保留 V2/V4 历史；V5 是新的 ruleset，可回退。

---

## 2. 综述的核心思想（`docs/nanobody-design-survey.md`）

这一节只摘录与 reward 设计直接相关的部分；原文有 179 行、逐条带链接。

### 2.1 综述的五个核心判断

1. **路线已经转移**：近两年最有实验支撑的路线，从"生成很多候选"转向
   "结构/序列联合生成 + 明确表位约束 + 低 N 湿筛 + 功能复验"（原文第 3 行）。
2. **计算分数不能替代湿读出**：ipTM、pAE、pLDDT、DockQ、FoldX/Rosetta 能量
   不能替代 SPR/BLI、细胞结合和功能读出（第 3 行）。
3. **单一阈值不可外推**：任何单一 ipTM 阈值都不应直接转成湿实验结论（第 90 行）。
4. **亲和力与可制造性分开打分**：避免用高疏水界面"买"到虚假的计算高分（第 94 行）。
5. **最小可审计批次**：每个表位 24–48 个候选；对照至少包括已知 binder、无关 VHH、
   未设计 framework 和关键界面突变（第 96 行）。

### 2.2 综述给出的湿实验命中率基准（保留原作者分母）

| 工作 | 靶点/规模 | 湿实验命中 | 备注 |
|---|---|---|---|
| BoltzGen | 9 个低同源新靶点，每靶最多测 15 条 | **6/9 靶点**得到 nM binder | 开放代码/权重/原始 sensogram |
| Chai-2 | 52 个无 PDB binder 靶点，≤20 条/格式 | **26/52 靶点**有 hit；VHH 平均 **20.0%** | 权重/全序列未完整开放 |
| Germinal | PD-L1 / IL-3 / IL-20 / BHRF1 | **7/101、2/46、4/43、11/52** | 代码/协议开放 |
| IgGM | PD-L1 | **7/60**（Kd 0.084–2.89 nM） | 代码开放 |
| BoltzProt-1 | 10 个低同源新靶点 | 确认 binder rate **8.0%**（BoltzGen 3.3%）；12/150 vs 5/150 | 预印本 |
| JAM-2 | 16 个 unseen soluble targets | VHH-Fc 平均 target binding **39%**；pM 2/16 | 模型未公开 |
| GeoFlow-V3 | 8 个表位条件 VHH campaign | 平均 hit rate **15.5%** | 技术报告 |
| tFold | Flu A / PD-1 / PD-L1 / RBD | binder yield **1.5–4.4%** | 抗体 campaign，非纯 VHH |
| mBER | 145 个靶点，>1 亿次相互作用 | **65/145 靶点**显著结合 | 代码开放 |
| 4-1BB de novo | 80 条送实验 | 10 条表达，仅弱信号且非特异 | **负结果，保留审计** |

**读法**：这些分母不同（靶点级/候选级/格式级），不能排成单一排行榜（原文第 23、
137 行）。但它们给出了一个量级：**当前最好的 de novo VHH 路线，候选级湿命中率大约
5–20%，靶点级成功大约 30–70%（每靶 ≤20 条）**。

### 2.3 综述对本项目的含义

- 综述是一份**设计 + 验证**的 playbook；本项目目前实现了它的前半段（生成 + 计算
  筛选），后半段（低 N 湿筛 + 功能复验）没有接上。
- 因此本项目不能把"计算 pass"当成"binder"；V5 的目标不是替代湿实验，而是让
  计算信号在**没有湿实验**时也尽可能诚实、可校准、可审计。
- 综述的"24–48/表位 + 对照"是 V5 验收实验的设计依据（§7）。

---

## 3. 当前 V4 的精确描述

### 3.1 规则表（`src/biology/reward_v4.json`）

15 条规则，全部 AND；`interface_hydrophobicity` 在 V4 中是 advisory（测了、报了、
不挡门）。其余 14 条与 V2 逐位相同。

| # | 规则 | 阈值 | 来源 | 阶段 |
|---|---|---|---|---|
| 1 | `sc_rmsd` | < 6.0 Å | Germinal `vhh_pdl1.yaml` | G |
| 2 | `clashes` | < 1（CA-only） | 同上 | G |
| 3 | `pdockq2` | > 0.23 | 同上（DockQ "acceptable" 下限） | I |
| 4 | `external_plddt` | ≥ 0.80 | 同上 | I |
| 5 | `external_iptm` | ≥ 0.75 | 同上 | I |
| 6 | `external_ptm` | ≥ 0.80 | 同上 | I |
| 7 | `external_pae` | < 8 Å（全矩阵均值） | 同上 | I |
| 8 | `ipsae` | ≥ 0.60 | 同上（AFDB high-confidence 定义） | I |
| 9 | `binder_near_hotspot` | == true | 同上 | G |
| 10 | `cdr3_hotspot_contacts` | ≥ 1 | 同上 | G |
| 11 | `percent_interface_cdr` | ≥ 0.50 | 同上 | G |
| 12 | `interface_shape_comp` | ≥ 0.60 | 同上（Lawrence-Colman Sc） | G |
| 13 | `interface_hbonds` | ≥ 3 | 同上 | G |
| 14 | `surface_hydrophobicity` | ≤ 0.40 | 同上 | G |
| 15 | `interface_hydrophobicity` | ≥ 45（**advisory**） | 同上 | G |

- 来源 commit：`SantiagoMille/germinal@1e1c1a5b79884ae45abae030c9df90d9423a990a`，
  `configs/filter/final/vhh_pdl1.yaml`。
- `status` 字段原文：`wet_lab_screening_reward_not_binding_classifier`。
- V2 与 V4 的**唯一**文件级差异：`interface_hydrophobicity` 增加 `advisory: true`，
  并进入 `not_hard_gates`。规则集、其余阈值完全相同（已用脚本 diff 验证）。

### 3.2 测量协议（`measurement_protocol`）

| 字段 | 值 |
|---|---|
| predictor | AF3 |
| sample_selection | best（2 个 diffusion samples 中取 best） |
| relax_mode | single |
| af3_seeds | `[20260929]` |
| num_recycles | 10 |
| num_diffusion_samples | 2 |
| buckets | `[256]` |
| flash_attention | triton |
| rosetta_seed | 20260929（固定） |
| ipsae_pae_cutoff / distance_cutoff | 10 / 10 |
| msa_mode | `target`（de novo 候选）；`target_binder` 仅用于有同源序列的 seed 评估 |
| templates | none |
| clash_ca_distance | 2.4 Å |
| hotspot_distance | 5.3 Å |
| residue_contact_distance | 6.0 Å |
| min_cdr_hotspot_contacts | 3 |

- AF3 commit `a66cc5226d5fbcf7b08af4495af6fd7262178e38`；权重 sha256
  `74d02586...`；PyRosetta `2026.29+releasequarterly.80a0635615`。
- 每个候选在 Stage-I 由 ANARCI 单独编号（IMGT），**不是**套 seed 的 CDR 编号；
  编号失败则候选报错，不静默 fallback。

### 3.3 判定与短路

- Stage-I（6 条推理规则）先算；任何一条 fail → **短路**，Stage-G 的 9 条记为
  `not_evaluated`，不付 Rosetta 成本。
- 只有 Stage-I 全过，才跑 Stage-G；15 条全过才 `verdict=pass`。
- 评估幂等：同一 candidate/target/reward/protocol/calculator 的 hash 相同则复用；
  否则报错，要求新目录。

### 3.4 锚定层（V4.1）

- `settings._apply_anchor_card`：spec `reward_ruleset="v4"` 时，按 MSA 模式匹配
  `calibration/anchors/<antigen>-<arm>.json`；卡里 `separating` 的指标阈值被覆盖。
- 推导公式（冻结）：只读 decoy 零分布（每靶 2 个：7D12/VHH2）+ 种子锚点
  （`stage1_control` 重预测）；阈值 = decoy p99 + margin（iptm/ipsae 0.05，
  pdockq2 0.03），上限 = 锚点值。campaign 候选永不进入公式。
- 现有 10 张卡都是 `-v2` arm（target MSA）。关键值：
  - `isg15`：ipTM 0.23 / ipSAE 0.05 / pDockQ2 0.0438（decoy max 0.18 / 0.0 / 0.0138）
  - `cep164-ntd`：ipSAE 0.3153（decoy max 0.2653，σ 0.1327）；ipTM/pDockQ2
    non-separating
  - 其余 8 个：non-separating 或无卡 → 保持全局阈值

### 3.5 版本与历史

- V2 文件 `src/biology/reward.json` **未动**；V4 通过 spec 字段
  `reward_ruleset: "v4"` 选择；缺省 = v2。
- 历史 journal 的每条 evaluation 记 `reward_version`；audit 可双口径重判。
- 2026-10-18 的 V3 预注册验收线（见 `calibration/v3-verdict-20261018.md`）明确：
  **通过率上升不是验收项**；V3 因留出集 top-25% precision 56.3%→45.5% 被否。

---

## 4. V4 作为验证器的实测行为（证据）

### 4.1 33 个真实 VHH-抗原复合物（SAbDab，带 Kd）

- 33 个真实复合物跑完整协议（fresh AF3 + Rosetta），只有 **2/33** 过 V2 Stage-I。
- ipTM 中位 **0.15**（p75 0.23，max 0.81）；ipSAE 中位 **0.0**；pDockQ2 中位
  **0.01**。
- 最强结合物（Kd 30–80 pM）ipTM 只有 0.12–0.26。
- 全面板 ipTM × log10(Kd) 的 |pearson| < 0.2；非地板子集（ipTM≥0.25，n=8）
  r≈+0.49，但样本太小且含反例。
- **binder MSA 模式**（binder 链注册自己的 UniRef MSA）：ipTM 中位 0.64，
  16/33 过 ipTM≥0.75；ipSAE 中位 0.209，15/33 过 0.6。但 Kd 排序能力不变
  （r≈0.06–0.10）。
- 解释：AF3 需要 binder 的进化上下文才敢给高置信度；真实免疫来源的 VHH 有深
  UniRef 谱，de novo 设计没有。**这个修复不迁移到 de novo 场景。**

### 4.2 Adaptyv 195 条 de novo 设计（14 靶点，37 正/150 负/8 未知）

- 8 靶点校准集（110 条，20 正/86 负）：V2 灵敏度 **5.0%**、特异度 **97.7%**。
- 留出 3 靶点（40 条，17 正/23 负）：V2 **52.9%/69.6%**。
- binder MSA：8 靶点集灵敏度 33.3%、特异度 67.8%（pooled AUC 下降）。
- V4 的 iphob 降级只在 Stage-I 通过者（16 条，8 正/8 负）上可测：
  V2 2 TP/2 FP（sens 25%、spec 75%）→ V4 4 TP/3 FP（sens 50%、spec 62.5%）。
- 独立信号筛查：Chai-1 ipTM pooled AUC **0.519**；Rosetta 界面 dG 留出 0.634
  （IL-7RA 0.357，不可迁移）；最佳组合 AUC **0.616**，top-25% precision 54.5%
  < V2 硬门 56.3%。
- 单靶点 90/90 不可达；5 折靶点特异阈值在测试折特异度 **0.04/0.00**。

### 4.3 50 靶点批量（V2）

- 963 次评估 / 19.1 GPU 小时 / **14 pass / 2 个靶点通过**（cfl1、cep164-ntd）。
- 48 个无历史靶点：**0 通过**。
- 失败规则计数：ipsae 893、ipTM 875、pTM 871、pDockQ2 862、PAE 846（50/50
  靶点都有）；pLDDT 425（45 靶点）。
- 时间解剖：2 小时预算的 **80–90% 在模型思考**，工具+GPU 只占 10–20%；
  每 campaign 92–151 步，中位 45–62 秒/步。

### 4.4 10 靶点 V4 实战（2026-10-25，agent 独立 campaign）

报告表（`tasks/reports/v4-field-comparison-20261026.md`）：

| 靶点 | V2 evals/pass | V4 evals/pass | V4 fresh | V4 eff_ind |
|---|---:|---:|---:|---:|
| cep164-ntd | 74 / 8 | 35 / **35** | 1 | 1.83 |
| cfl1 | 24 / 6 | 14 / 1 | 1 | 1.00 |
| dcx | 14 / 0 | 25 / **5** | 5 | 1.11 |
| gsn | 40 / 0 | 35 / **2** | 0 | 1.00 |
| isg15 | 37 / 0 | 38 / **1** | 0 | 1.00 |
| klrk1 | 119 / 0 | 49 / 0 | 0 | — |
| hla-e | 15 / 0 | 15 / 0 | 0 | — |
| cxcl13 | 18 / 0 | 17 / 0 | 0 | — |
| her2-d4 | 68 / 0 | 33 / 0 | 0 | — |
| bcma | 28 / 0 | 41 / 0 | 0 | — |
| **合计** | **365 / 14** | **327 / 44** | **7** | **~5.9** |

> 口径注：`pass` 数两种口径一致（44）；评估次数报告为 327，audit 按"每个候选
> 最终评估"计为 278，差异来自重复评估请求。

**44 个 pass 的构成（逐条对回 seed 序列；本次审计复核）**：

| 靶点 | pass | 与 seed 的关系 | fresh 序列 | 可评估的新 CDR3 |
|---|---:|---|---:|---:|
| cep164-ntd | 35 | 9 条 = seed 原序列；27 条唯一序列全部 ≤8 个突变 | 1 | 1 |
| gsn | 2 | S53D/V56Q、S53D/V56T；8 个突变；来自 batch 历史 | 0 | 0 |
| isg15 | 1 | **identity 1.0 = seed 原序列** | 0 | 0 |
| dcx | 5 | 128 aa 另一 scaffold；同 CDR3 家族；框架补丁（M30N/V43N/V96N 等） | 5 | 不可评估 |
| cfl1 | 1 | 125 aa；V2 batch pass 的 replay | 1 | 不可评估 |
| **合计** | **44** | **38 条 seed/≤8 突变；6 条跨 scaffold** | **7** | **1 + 6 未知** |

- “可评估的新 CDR3”用 `src/lab/audit.py` 的修正版：只有与 seed 等长的候选才能用
  seed 的相对 CDR3 窗口判定；跨 scaffold 的 6 条标为 `not evaluable`，不再假装
  “新鲜”。修正前报告里的“2 个新 CDR3”是审计指标 bug 造成的，已修（测试 7/7）。
- **没有可证明的新 paratope 家族**：dcx 来自已知成功系谱（Germinal
  `dcx_nb_s80278`）的框架补丁；cep164 是 seed + 点突变；gsn 是 batch 近邻；
  isg15 是 seed；cfl1 是 replay。

**锚定层在实战中是惰性的（可复核）**：

- 10/10 campaign 的 `measurement_protocol.msa_mode = "target"`（没有用 binder MSA）。
- cep164 的 35 个 pass：最低 ipSAE **0.6251** > 全局 0.6；最低 ipTM **0.78** >
  0.75；最低 pDockQ2 **0.2308** > 0.23。没有任何 pass 依赖锚定阈值 0.3153。
- isg15 的唯一 pass：ipSAE **0.6666** / ipTM **0.83** / pDockQ2 **0.7137**，
  全部高于全局阈值；它过门是因为 **iphob 降级**，不是锚定卡（报告里
  “ipTM 0.23 解锁真种子盆地”的归因不成立）。
- 因此 10 靶点 V4 的 delta（14→44 pass，2→5 靶点）在**规则层面**可完全归因于
  `interface_hydrophobicity` 一条规则的降级；锚定层贡献 0 个判定。生成侧的
  agent 行为差异不能排除，但规则层面没有第二种解释。

### 4.5 关键结论（供审阅者判断）

1. V4 的 iphob 降级有独立的、强的证据（33 复合物 + 文献 + Adaptyv 16 条 +
   gsn/isg15 的数学证伪）；这条规则该拆。
   - 历史重判补充：963 条完成评估中 V2 14 → V4 43 pass，29 个翻转全部是
     `interface_hydrophobicity` 为唯一失败规则的评估（cep164 21、gsn 4、
     cfl1 2、isg15 2）；其他 46 个靶点零翻转。这说明 iphob 确实是一堵独立的墙，
     不是全局放水。
2. 但“5/10 靶点通过”不是“设计能力提升”的证据：它度量的是“已知 binder 现在
   能过门”。这与 2026-10-18 预注册的“通过率不是验收项”直接冲突。
3. 锚定层在实战中没有生效；它的风险（2 decoy 拟合）没有被这次实战检验。
4. 10 靶点里 5 个 campaign 在 120 分钟看门狗处超时（cep164/cxcl13/hla-e/
   isg15/klrk1），5 个自行结束；2 小时预算本身是约束。
5. 44 个 pass 的可审计产出是 **7 个新序列、1 个可评估的新 CDR3、0 个可证明的
   新 paratope 家族**。

---

## 5. 诊断：V4 作为验证器的七个结构性问题

### P1. 它验证的是「可检测性/自然度」，不是「结合」

6 条 Stage-I 规则全部来自 AF3 置信度。33 个真 binder 中 31 个被拒；与 Kd 的相关性
r≈0.1。AF3 需要 binder 的进化/结构上下文；天然/种子序列有，de novo 设计没有。
因此优化这个验证器，最优点会落在 seed 附近。**实证：44 个 pass 里 38 个是
seed/≤8 突变。**

### P2. 15 个 AND 让假阴性相乘

设每条规则对真 binder 的通过率为 p_i，全部通过的概率是 ∏p_i。即使每条 0.9，
15 条也只有 0.21；实际 6 条 AF3 的通过率只有 6%（2/33）。AND 的设计目标是高
特异度（97.7%），代价是极低灵敏度（5%）。在"无限生成"下，低灵敏度意味着
**大量真 binder 被静默丢掉**，而且没有 ground truth 能发现。

### P3. 没有「未定」档

不在适用域的靶点（小界面、AF3 盲种子、GPCR、构象敏感）会被静默判 fail，与
"真的不好"混在一起。agent 会把 fail 当成"再试一次"的信号，继续在错误的区域
搜索。**没有"我不知道"的验证器，在无湿实验时是不可审计的。**

### P4. 阈值没有校准，且不可迁移

15 条阈值来自一篇 PDL1 论文的 filter 配置；per-target 锚定来自 2 个 decoy +
1 个 seed。项目自己的 5 折实验显示：靶点特异阈值在测试折的特异度是 0.04/0.00。
本次 10 靶点的锚定阈值也没有改变任何判定。**阈值不是"学出来的"，是"抄来的 +
局部拟合的"。**

### P5. 验证器是 agent 的目标函数，会被优化/游戏

无限生成 + 可见的固定阈值 ⇒ agent 会找到满足阈值的候选，而不是满足生物学的
候选。已有前兆：
- cep164 35 个 pass 里 27 条唯一序列，全部 ≤8 突变（局部打磨）；
- iphob 贴线 45.00（"刚好过"）；
- dcx 的 2 个导入 pass 的提交坐标就是它自己的 AF3 输出（`sc_rmsd` 软性 gaming，
  agent 自己在 summary 里记录了）。

这不是 agent 作弊，是优化必然。**任何固定、可见、可微的目标，在无限采样下
都会被攻破。**

### P6. 成本结构反了

Stage-I 对每个候选跑 AF3（约 2 分钟），Stage-G 只对 Stage-I 通过的跑 Rosetta。
无限生成时，最贵的一步在最前面，且它同时是最不可靠的"结合证据"。
2 小时预算里 80–90% 是模型思考，GPU 只占 10–20%；真正限制吞吐的是 agent 的
串行决策，不是 GPU。

### P7. 语义漂移：校准结果被当成能力验证

V4 的实验设计是"看已知 binder 能不能过门"（校准），报告的主标题却是"通过靶点
2/10→5/10"（能力）。这两件事的证据要求不同：前者只需要正对照，后者需要
**负对照 + 留出靶点 + 湿标签**。项目自己的 V3 裁决已经写明这一点，但 V4 的报告
没有遵守。

---

## 6. V5 设计

### 6.1 设计原则（五条）

1. **验证器只回答它被校准过的问题**：有效性、结合证据、可开发性是三件事，不能
   压成一个布尔值。
2. **一个分数 + 一条阈值 + 一个未定带**，替代 15 个 AND；阈值仍是便宜的验证器，
   但它是**一个**可校准的数。
3. **无标签时输出「共识分」，不输出「结合概率」**；有标签时输出校准的 P(bind)。
4. **验证器必须能被审计**：每个候选存完整特征向量、分组 z、贡献、分数、带、
   配置哈希、协议哈希、种子。
5. **验证器必须抗游戏化**：held-out、抖动、多样性、预算、对抗审计、canary。

### 6.2 总体架构：measure → verify

V5 **不改变测量协议**（AF3/ipSAE/Rosetta 不动），只在测量结果之上加一个决策层：

```
candidate
  │
  ├─ L0 validity（硬门，毫秒级）── fail → reject（客观、可解释）
  │
  ├─ Stage-I AF3 + ipSAE（约 2 min）── 存 6 项推理特征 + 新增正交特征
  │
  ├─ Stage-G Rosetta（约 100 s，只对 L0 通过者）── 存 9 项几何特征
  │
  └─ L1 score（一个数）→ L2 decision（pass / unknown / fail）
```

- 与 V4 的 Stage-I 短路不同：**L0 只做有效性拒绝；结合证据不做早拒**。
  如果为了成本要早筛，必须先用一个**已校准的召回下限**（例如"保留 95% 的真
  binder"）验证该级，否则不允许用结合证据早拒。
- `lab evaluation run` 仍负责测量；新增 `lab verify` 读 metrics 并给出决策。
  这样 V5 可以先离线回放历史 journal，不需要重跑 GPU。

### 6.3 L0：有效性硬门（不是结合判断）

只保留客观、便宜、坏了就是坏了的检查：

| 门 | 规则 | 失败含义 |
|---|---|---|
| `sequence_canonical` | 只含 20 种标准氨基酸；长度在目标 spec 的允许范围 | 序列非法 |
| `structure_sequence_consistency` | PDB 链序列 == candidate 序列 + 抗原链序列 | 坐标与序列不符 |
| `clashes` | CA-only clash < 1 | 结构撞车 |
| `sc_rmsd` | < 6.0 Å（design vs prediction，target 对齐） | 设计与预测不一致 |
| `motif` | 无 `N[^P][ST]` 糖基化模体（VHH 表达相关） | 表达风险 |

- 这些门**不参与**"是否结合"的判断；失败即 reject，并记录原因。
- 不做 `binder_near_hotspot` / `cdr3_hotspot_contacts` / `percent_interface_cdr`
  的硬门——它们是表位证据，进 L1。

### 6.4 L1：单一证据分数

#### 6.4.1 特征分组

| 组 | 特征 | 方向 | 先验权重（无标签时） |
|---|---|---|---|
| **G1 界面置信度** | `ipsae`, `external_iptm`, `pdockq2`, `interface_pae`, `plddt_binder`, `plddt_interface` | 高好（pae 低好） | 0.35 |
| **G2 正交置信度** | `boltz2_iptm`, `boltz2_pae`, `chai_iptm`, `esmfold2_interface` | 高好 | 0.20 |
| **G3 界面物理** | `rosetta_dg_per_bsa`, `interface_shape_comp`, `hbond_density`, `salt_bridge_density`, `packing` | dG 负好，其余高好 | 0.25 |
| **G4 表位一致性** | `hotspot_overlap`（设计热点被接触的比例）, `pose_rmsd_to_intended`, `cdr_interface_fraction` | 高好 / 低好 | 0.10 |
| **G5 可开发性** | `surface_hydrophobicity`, `aggregation`, `net_charge`, `esm_likelihood` | 报告为主 | 0.10（可设 0） |

- G2 的"正交"是弱正交：AF3/Boltz/Chai/ESMFold2 都训练在 PDB 上。它们共享偏差，
  所以 G2 只能作为**分歧信号**（agreement/disagreement），不能当独立证据。
- G5 默认 **report_only**；只有客户明确要求可开发性筛选时才进入分数，且权重 ≤0.1。

#### 6.4.2 归一化（每个靶点自己的 decoy 零分布）

对靶点 t、特征 f：

```
m_f,t = median({x_f(d) : d ∈ D_t})
s_f,t = max(1.4826 * MAD({x_f(d)}), eps_f)      # 稳健标准差，eps_f 防零
z_f(x) = d_f * (x_f - m_f,t) / s_f,t            # d_f = +1 高好，-1 低好
```

- `D_t` 是该靶点的 decoy 集：无关 VHH 骨架、CDR 打乱、姿态错位、序列反转/
  打乱。**要求 |D_t| ≥ 30**（V4 只有 2 个，这是 V4.2 要补的）。
- 若 |D_t| < 30：先补到 30；补不齐时用同靶点类（界面大小/抗原类型）的 pooled
  decoy 补足；若 pooled 后仍 < 10：该特征标记 `unavailable`，依赖它的决策输出
  `unknown:insufficient_decoys`。
- **不做全局 z-score**：靶点间的尺度差异是 V4 锚定层想解决但没解决的核心问题；
  per-target decoy 归一化是它的统计上更干净的替代。

#### 6.4.3 分数

组内先等权平均（或 1/σ 加权）：

```
Z_g(x) = Σ_{f∈G_g} w_f z_f(x) / Σ w_f
```

总分（logistic 形式，便于校准）：

```
S(x) = σ( b0 + Σ_g W_g Z_g(x) ),   W_g ≥ 0,  Σ_g W_g = 1
```

- **Mode B（无标签，默认）**：`W_g` = §6.4.1 的先验权重；`b0 = 0`。
  `S` 是"共识分"，**不是**概率。σ 只是把分数压到 0–1 便于报阈值；排序与阈值
  不受这个单调变换影响。
- **Mode A（有标签）**：用 Adaptyv 195（或更多公开湿标集）拟合 `b0, W_g`；
  加 L2 正则 + 单调约束（`ipsae/iptm/shape/hbonds` 的系数 ≥0，
  `surface_hydrophobicity` 的系数 ≤0）。`S` 是校准的 `P(bind)`。
- 为什么用线性 logistic 而不是 GBDT/NN：n=195（37 正），14 个靶点；线性模型
  的方差小、可审计、可单调约束。GBDT 留作 v5.2 的对照实验，不作为默认。

#### 6.4.4 缺失值

- **不静默补默认值**（沿用仓库约定）。必需特征缺失 → `unknown:missing_feature`。
- 可选特征缺失 → 组内重新归一化权重，并在审计里记 `imputed: false, skipped: [...]`。
- 正交预测器没跑 → G2 整组缺失；分数仍可算，但标 `confidence: low`。

### 6.5 L2：决策（pass / unknown / fail）

#### 6.5.1 阈值

对靶点 t，decoy 分数分布 `S(D_t)`：

```
t_high = quantile_{1-α}( S(D_t) )        # α = 目标 FPR，默认 0.01
t_low  = quantile_{1-2α}( S(D_t) )       # 未定带下沿
```

- `S(x) > t_high` → **pass**
- `t_low ≤ S(x) ≤ t_high` → **unknown**（borderline）
- `S(x) < t_low` → **fail**
- 若 `S(D_t)` 退化（σ≈0）或 `t_high - t_low < ε`：输出
  `unknown:out_of_domain`（该靶点无法用这套 decoy 分离）。

**为什么用"未定带"而不是单阈值**：无限生成下，agent 会在阈值附近反复试探；
未定带让边界没有梯度，减少"贴线优化"。同时，真 binder 落在带内时不会被静默
判 fail，而是转人工/换协议。

> α 是配置参数（默认 0.01）；验收时同时在 FPR=5% 和 FPR=10% 两个工作点报告
> 灵敏度/PPV，不把 α 和验收线混为一谈。

#### 6.5.2 两种模式

| | Mode B：共识模式 | Mode A：校准模式 |
|---|---|---|
| 标签 | 不需要 | 需要（Adaptyv 等） |
| 分数含义 | 相对 decoy 的共识 z | P(bind)（校准） |
| 阈值 | decoy 99 分位 | 按目标 FPR/PPV 选 |
| 输出命名 | `consensus_pass` | `calibrated_pass` |
| 适用 | 冷启动、无标签靶点 | 有足够标签的靶点/靶点类 |

- **默认 Mode B**；只有在留一靶点验证达到 §7.4 的 **Tier 2** 后，才允许对客户/
  报告使用 Mode A 的"概率"措辞。Tier 1 只能叫"共识验证器"。
- 一个 campaign 内不允许混用两种模式的阈值。

#### 6.5.3 靶点适配

- 默认：全局模型 + per-target decoy 归一化（§6.4.2）。
- 只有当某靶点有 **≥10 个独立正对照 + ≥10 个独立负对照** 时，才允许拟合
  靶点特异阈值；否则报告 `target_reliability: uncalibrated`。
- **取消 V4.1 的 2-decoy 锚定卡**：它不是统计上可辩护的估计；保留为历史。

#### 6.5.4 未定的三种原因（不同动作）

| 原因 | 触发 | agent 的下一步 |
|---|---|---|
| `unknown:borderline` | 分数在带内 | 换父代/pose，或补正交证据；不要重复同一候选 |
| `unknown:out_of_domain` | decoy 分不开 / 靶点类没校准 | 换协议（binder MSA、模板、更多样本）或停止该靶点 |
| `unknown:insufficient_evidence` | 必需特征/decoy 缺失 | 补工具；不要把它当 fail |

### 6.6 级联与成本

无限生成时，验证器的每次调用成本决定吞吐。V5 采用"便宜在前、贵在后"：

| 级 | 内容 | 成本 | 作用 | 早拒规则 |
|---|---|---|---|---|
| L0 | 序列/结构有效性、motif | ms | 挡坏设计 | **允许**（客观） |
| L1a | ESM 似然、CDR 长度、表面疏水 | ms | 序列级分诊 | 仅当校准过召回下限 |
| L1b | ESMFold2 / 快速结构分诊 | ~分钟 | 结构级分诊 | 仅当校准过召回下限 |
| L1c | AF3 + ipSAE | ~2 min | G1 特征 | 不早拒 |
| L1d | Rosetta geometry | ~100 s | G3/G4 特征 | 不早拒 |
| L2 | 分数 + 决策 | μs | pass/unknown/fail | — |

- **只有 L0 可以无条件早拒**；L1a/L1b 的早拒必须先用一个已知正对照集验证
  "保留 ≥95% 真 binder"，否则不允许。
- 这样最贵的 AF3 只跑在通过 L0/L1a/L1b 的候选上；如果 L1a/L1b 能把 90% 的候选
  挡掉，AF3 成本降一个数量级。
- 代价：L1a/L1b 的假阴性会传播；所以它们必须是**高召回**的，不是高精度。

### 6.7 抗游戏化（V5 的核心差异）

**威胁模型**：agent 看得到决策和部分原因；它可以无限生成并迭代；它会找到让
验证器说 pass 的最短路径，而不一定是真 binder。

七条防御（从弱到强）：

1. **阈值抖动**：每个 campaign 从 `[t_high, t_high + δ]` 采样阈值（δ≈0.03），
   记录种子；agent 不知道确切的线。
2. **held-out 特征组**：每个 campaign 随机选一组（如 G2）不进入分数，只用于审计；
   轮换。agent 无法针对被隐藏的组优化。
3. **多样性下限**：pass 集的有效独立数（participation ratio）必须 ≥2；否则
   标记 `mode_collapse`，要求换父代/pose。这直接针对 cep164 的 35 个近邻。
4. **尝试预算**：同一父代/pose 的 fail 次数上限 K（默认 8）；超过则强制换路线。
   这针对"在一条死路上无限打磨"。
5. **对抗 FPR 审计**：每个 campaign 结束后，用**agent 自己生成的 fail 候选**和
   一个 held-out decoy 集重打分；如果 pass 率显著高于校准 FPR，标记
   `verifier_drift`。decoy 不是对抗样本；agent 的候选才是。
6. **跨靶点 canary**：把靶点 A 的候选拿去打靶点 B；应当 fail。如果 pass，说明
   验证器没有靶点特异性。
7. **打乱序列 canary**：随机打乱/反转的序列应 fail；如果 pass，验证器坏了。

这些是缓解，不是证明。**无限生成 + 固定验证器，过拟合是不可避免的；目标是让它
变慢、可见、可回滚。**

**信息隔离的现实边界**：agent 有文件读写能力，"看不到"不能只靠 UI 隐藏。审计
artifact 应写到 agent 工作区之外（或只读、不可写），prompt/工具返回值只给组级
原因；如果无法隔离，至少记录 agent 是否读取过审计文件，并在审计里标注
`visibility_compromised`。否则"held-out/抖动"只是降低概率，不是保证。

### 6.8 Agent 接口与信息可见性

```
lab verify --candidate <id> [--mode consensus|calibrated] --json
```

返回（agent 可见）：

```json
{
  "candidate": "cand-...",
  "decision": "pass | unknown | fail",
  "band": "high | borderline | low",
  "reasons": ["G1:ipsae_low", "G4:epitope_off"],
  "calibration": {"version": "v5.0", "mode": "consensus",
                  "target_reliability": "uncalibrated"},
  "audit_ref": "artifacts/verify/<hash>/report.json"
}
```

- agent **看不到**完整分数、权重、精确阈值；只看到决策、带、top-2 原因。
- 完整分数/贡献/阈值/配置在 `audit_ref` 里，人类可读。
- 原因用**组级**标签（G1/G3/G4），不给逐特征数值；这样 agent 仍能诊断"该换
  pose 还是改序列"，但不能拟合边界。
- 如果 agent 需要更多信息，它必须换实验（例如补 Chai），而不是"再试一次"。

### 6.9 审计字段与 journal

每个 `verification` 记录必须存：

| 字段 | 内容 |
|---|---|
| `candidate` / `evaluation` | 指向已有记录 |
| `feature_vector` | 15 项 + 新增特征的原值 |
| `group_z` | 每个组的 z |
| `contributions` | 每组对 S 的贡献 |
| `score` | S（完整精度） |
| `decision` / `band` | pass/unknown/fail；high/borderline/low |
| `thresholds` | t_high/t_low、α、δ、采样种子 |
| `config` | ruleset 版本、权重、模型 hash、held-out 组、协议 hash |
| `calibration` | 数据版本、切分、AUC/CI、prevalence 假设 |
| `canaries` | 跨靶点/打乱序列的结果 |
| `reasons` | 组级 top-k |

- journal 仍 append-only；`verification` 是新事件类型，不覆盖 `evaluation`。
- `lab audit` 增加：pass/unknown/fail 比例、unknown 原因分布、pass 集 eff_ind、
  verifier_drift 标记、canary 结果。

### 6.10 版本与迁移

- 新增 `src/biology/reward_v5.json`（配置）和 `src/lab/verifier.py`（实现）。
- spec 字段 `reward_ruleset: "v5"` 选择；缺省仍是 v2/v4。
- **V2/V4 文件、阈值、历史 journal 一律不动**；V5 的分数可对历史 metrics
  离线重算（因为 15 项特征已存）。
- 迁移顺序：
  1. `v5.0-replay`：只用历史 metrics 离线重算，产出"V2/V4 vs V5"的判定变化表；
  2. `v5.1-shadow`：新 campaign 同时跑 V4 和 V5，V5 只记录不驱动 agent；
  3. `v5.2-active`：V5 驱动 agent，V4 作为对照保留；
  4. `v5.3-calibrated`：Adaptyv 校准达标后，启用 Mode A 的"概率"措辞。
- 回滚：spec 字段改回 `v4` 即可；journal 不受影响。

### 6.11 Campaign 级目标与停止规则（防止 Goodhart）

V5 的验证器只回答"单个候选过不过"；它不回答"这个 campaign 什么时候算完成"。
后者必须单独设计，否则 agent 会把"通过数"当成事实上的目标。

**两层决策**：

| 层 | 谁决定 | 内容 |
|---|---|---|
| campaign 级 | harness 预注册 | 问题、靶点、预算、停止规则、成功标准、验证器配置 |
| experiment 级 | agent 自主 | 父代、pose、生成器、局部修补、下一个实验 |

**campaign contract（启动时写入 `campaign.json`，agent 不可改）**：

```json
{
  "question": "gsn 是否存在第二个 AF3 可重建的姿态盆地？",
  "budget": {"wall_clock_s": 7200, "max_evaluations": 200, "max_gpu_hours": 8},
  "stopping_rule": {
    "saturation": {"window": 20, "min_new_families": 1},
    "route_exhaustion": ["boltzgen", "rfantibody", "germinal"],
    "budget": "safety_net"
  },
  "success_criterion": ">=2 个 effective independent 解，且至少 1 个新姿态/新 CDR3",
  "verifier_config": "v5.0-consensus"
}
```

**四类停止信号**：

1. **饱和（saturation）**：最近 K 次评估没有产生新的独立家族（新 CDR3/新 pose/
   新父代），eff_ind 增量 < δ。这是"科学上做完了"。
2. **路线穷尽（route exhaustion）**：预注册的每条路线都试过，且每条都有
   falsification 记录（不是"没时间试"）。
3. **预算（budget）**：wall-clock/eval/GPU 上限；只是安全网，标记
   `budget_exhausted`，**不算 completed**。
4. **验证器故障（verifier failure）**：canary 失败、unknown 率超阈值、对抗 FPR
   漂移；此时停止搜索，先修验证器，不要继续生成。

**agent 可以提前停，但必须写论证**：停的原因是"哪条假设被证伪/哪个家族已饱和"，
不是"我觉得够了"。harness 审计这个论证；如果只是预算用完，标
`budget_exhausted`。

**campaign 记分（不是通过率）**：

| 指标 | 定义 | 为什么不是通过率 |
|---|---|---|
| `eff_ind_gain_per_gpu_hour` | 新增有效独立解 / GPU 小时 | 分母是成本，不是 agent 自己选的提交量 |
| `new_families` | 新 CDR3/新 pose/新父代的数量 | 防止 35 个近邻刷分 |
| `coverage` | 尝试过的路线/pose/framework 数 | 衡量"地图"扩大了多少 |
| `verifier_health` | canary 通过率、unknown 率、drift | 防止"把验证器改松"当成进展 |
| `budget_used` | 实际用的预算 / 预注册预算 | 区分"做完"和"超时" |

**通过率的正确位置**：只在"验证器校准"里出现——固定靶点集、固定验证器、
固定协议，报 sens/spec/PPV。它**不是** campaign KPI，也不能跨靶点/跨版本比较。
项目自己的 V3 裁决已经写过这句话；V5 把它落实到 campaign contract 里。

**报告模板**：两张表分开——「验证器校准」（已知 binder 的通过率、sens/spec）与
「搜索产出」（eff_ind/GPU-h、new families、coverage）。现在的报告把两者混在
一张"通过靶点"表里，是语义漂移的来源。

---

## 7. V5 的校准与验收

### 7.1 数据

| 数据 | 用途 | 现状 |
|---|---|---|
| Adaptyv 195（37 正/150 负/8 未知，14 靶点） | 主校准集 | 已有；几何特征只算了 16 条，需补全 |
| SAbDab 33 复合物（带 Kd） | 正对照/召回压力测试 | 已有 |
| decoy 库（每靶 ≥30） | per-target 归零分布 | 当前每靶 2 个，需扩 |
| 50 靶点历史（963 evals） | 分布/漂移审计 | 已有 |
| agent 生成的 fail 候选 | 对抗 FPR 审计 | 已有（注意选择偏差） |
| 公开 de novo 集（Germinal/IgGM/BoltzProt 等） | 外部验证 | 需核对序列可得性 |

### 7.2 切分

- **留一靶点**（leave-one-target-out，14 折）：靶点不泄漏；同一靶点的候选不跨折。
- 序列聚类去重（CDR3 相似度）后再切，避免近邻泄漏。
- 阈值只在训练折选；测试折不调。
- 报告 95% CI（bootstrap 1000 次）。

### 7.3 指标

- AUC（排序）、灵敏度/特异度（在选定 FPR 下）、PPV（给定 prevalence）、
  NPV、unknown 比例、校准曲线（reliability）、Brier score。
- 分层：按靶点类（小界面/大界面、有种子/无种子、AF3 可折叠/盲）。
- 关键对照：
  - V2/V4 同口径；
  - 单一 AF3 ipSAE；
  - 共识分（Mode B）；
  - 随机基线。

### 7.4 验收线（两级）

| 级别 | 指标 | 含义 |
|---|---|---|
| **Tier 1 可用** | LOO AUC ≥ 0.65；FPR ≤10% 时灵敏度 ≥40%；unknown ≤30%；pass 集 eff_ind ≥2 | 可以作为内部信号，但只能叫"共识验证器" |
| **Tier 2 已验证** | LOO AUC ≥ 0.80；FPR ≤5% 时灵敏度 ≥60%；PPV ≥2× prevalence（prevalence=10%）；校准斜率 0.8–1.2；Brier ≤0.15 | 可以叫"校准的结合验证器" |
| **Tier 3 生产** | Tier 2 + 前瞻性 campaign 的湿标签验证 | 目前不可能（无湿实验） |

- Tier 2 直接复用项目 2026-10-18 的预注册线（AUC≥0.8、top-N ≥2×）。
- 如果只达到 Tier 1：V5 仍值得上线（它比 15-AND 更可解释、更便宜、有 unknown），
  但报告和 agent prompt 必须写"共识验证器，不是结合概率"。
- 如果 Tier 1 都达不到：保留 V4 作为有效性过滤器，V5 只做诊断，不驱动 agent。

### 7.5 如果达不到怎么办

- **AUC 0.6–0.65**：说明当前特征族（结构置信度 + 几何）没有足够信号；需要
  新信号类别（序列先验、亲和力模型、实验标签），而不是继续调阈值。
- **AUC <0.6**：V5 不比 V4 好；保留 V4，停止在 reward 上投入，转向生成器/湿实验。
- **unknown >50%**：decoy 库或靶点类覆盖不足；先扩 decoy/补协议，不要硬调阈值。

---

## 8. V4 vs V5 对比

| 维度 | V4 | V5 |
|---|---|---|
| 判定 | 15 条 AND | L0 硬门 + 单一分数 + 阈值 + 未定带 |
| 语义 | "全部规则过" | "校准/共识意义上的过线" |
| 假阴性 | 相乘（15 条） | 由单一分数 + 未定带控制 |
| 域外 | 静默 fail | `unknown:out_of_domain` |
| 阈值来源 | 1 篇论文 + 2 decoy/靶点 | per-target decoy（≥30）+ 公开湿标签 |
| 靶点适配 | 2-decoy 锚定卡 | 仅 ≥10 正/10 负；否则 uncalibrated |
| 可开发性 | 混在 AND 里 | 单独报告（默认不进分数） |
| 成本 | AF3 每个候选，Rosetta 通过者 | 级联；L0/L1a 先挡 |
| 抗游戏 | 无 | 抖动/held-out/多样性/预算/对抗审计/canary |
| 可审计 | 逐规则值 | 特征向量 + 分组 z + 贡献 + 配置哈希 |
| 历史 | V2/V4 | V5 新文件；V2/V4 不动；可离线回放 |

---

## 9. 风险、失败模式、开放问题

### 9.1 风险

1. **域偏移**：Adaptyv 195 是 BoltzGen 的设计；本项目的生成器不同，校准可能
   不迁移。
2. **小样本**：37 个正例、14 个靶点；LOO 的 CI 会很宽；线性模型也会过拟合。
3. **伪正交**：AF3/Boltz/Chai/ESMFold2 共享 PDB 训练数据；G2 的"分歧"可能只是
   噪声。
4. **decoy 不是对抗样本**：per-target decoy 的低 FPR 不代表 agent 优化后的低 FPR。
5. **自然度偏差**：分数可能仍在奖励"像天然抗体"；需要 novelty/diversity 约束。
6. **unknown 泛滥**：难靶点可能大部分进 unknown；需要一个"换协议"的 fallback。
7. **agent 游戏**：held-out/抖动/预算都是缓解，不是证明。
8. **无前瞻验证**：没有湿实验，Tier 3 永远达不到；所有结论都是条件性的。

### 9.2 失败模式

- 分数被单一特征主导（例如 ipSAE），退化成"单指标 + 复杂包装"。
- per-target decoy 太少或太同质，阈值失去意义。
- unknown 带太宽，agent 学会"只要进 unknown 就换一个候选"，而不是换路线。
- held-out 组被 agent 推断出来（通过 reasons 的分布）。
- 校准集和实际生成器之间发生 covariate shift，P(bind) 不再校准。

### 9.3 开放问题（给审阅者）

1. 在 n=37 正例、14 靶点的条件下，线性 logistic + LOO 是否可接受？是否应该
   用 hierarchical/Bayesian 模型（靶点随机效应）？
2. 单一分数的可解释性是否足够？是否应该保留"逐规则画像"给 agent（现在的
   prompt 依赖它）？
3. 未定带应该由 decoy 分位数定，还是由模型不确定度（bootstrap/ensemble）定？
4. 在无限生成下，FPR 应该定在 1% 还是 5%？这取决于 unknown 的成本，但 unknown
   的成本目前没有定义。
5. 抗游戏化的七条里，哪几条是必要的？哪几条会伤害 agent 的学习信号？
6. "共识分"是否应该叫"验证器"？还是应该叫"分诊器"（triage），避免语义漂移？
7. 如果 Adaptyv 校准达不到 Tier 1，是否应该直接放弃 reward 迭代，转向生成器
   或湿实验？

---

## 10. 给审阅 AI 的检查清单

请逐条回答"是/否/为什么"：

1. V5 把"有效性 / 结合证据 / 可开发性"分开，是否解决了 V4 的 P1–P7？
2. 单一分数 + 阈值 + 未定带，是否比 15-AND 更适合"无限生成 + 无湿实验"？
3. per-target decoy 归一化（≥30）是否是可辩护的替代，替代 2-decoy 锚定卡？
4. 在 37 正例上拟合 logistic 是否合理？如果不，应该用什么？
5. 未定带是否会被 agent 利用？如何改进？
6. 级联的早拒规则（只有 L0 可无条件早拒）是否足够保守？
7. 抗游戏化七条是否过度设计？哪一条最可能伤害 agent 的学习？
8. 验收线（Tier 1/2）是否合理？Tier 1 的 AUC 0.65 是否太低？
9. 如果只能做一件事，应该先做 replay 还是先补 Adaptyv 全量特征？
10. 这个设计有没有根本性的错误，应该直接放弃？

---

## 11. 附录

### 11.1 关键文件

| 路径 | 内容 |
|---|---|
| `src/biology/reward.json` | V2 冻结规则（未动） |
| `src/biology/reward_v4.json` | V4 规则（iphob advisory） |
| `src/biology/measure.py` | 两段漏斗、短路、resume |
| `src/biology/geometry.py` | Rosetta 几何、CDR 规则 |
| `src/biology/numbering.py` | ANARCI 逐候选编号 |
| `src/settings.py` | ruleset 选择、锚定卡接线 |
| `src/lab/audit.py` | 只读审计（本次修正 `fresh_cdr3`） |
| `calibration/anchors/*.json` | V4.1 锚定卡（10 靶点） |
| `calibration/affinity-panel/affinity-metrics.csv` | 33 复合物面板 |
| `calibration/data/adaptyv-nano-20261018/manifest.json` | Adaptyv 195 条 |
| `tasks/reports/reward-v4-calibration-20261025.md` | V4 六轮校准全记录 |
| `tasks/reports/v4-field-comparison-20261026.md` | 10 靶点实战 |
| `tasks/reports/lab-batch50-report-20261025.md` | 50 靶点批量 |
| `calibration/v3-verdict-20261018.md` | V3 预注册裁决 |
| `docs/nanobody-design-survey.md` | 综述 |

### 11.2 复现命令

```bash
# 审计测试
PYTHONPATH=src python3 -m unittest src.tests.test_lab_audit -v

# 10 靶点审计（会扫历史 journal，需几分钟）
PYTHONPATH=src python3 - <<'PY'
from pathlib import Path
from lab.audit import audit
for d in sorted(Path('runs').glob('20261025-v4-*')):
    a = audit(d, history_roots=[Path('runs')], current_roots=[d])
    print(d.name, a['pass'], a['fresh_pass'], a['fresh_cdr3'],
          a['fresh_cdr3_unevaluable'], a['effective_independent']['pass_cdr3'])
PY
```

### 11.3 本次审计修正说明

- `src/lab/audit.py` 的 `fresh_cdr3` 原先用 seed 的 CDR3 索引切所有候选；跨 scaffold
  的候选会切到框架区，导致"新鲜度"虚高。
- 修正：只有与 seed 等长的候选才计算 CDR3 novelty；其余标为
  `fresh_cdr3_unevaluable`，并新增 `cdr3_evaluable` 计数。
- 影响：10 靶点的 `fresh_cdr3` 从 2 变为 **1 个可评估 + 6 个不可评估**；pass 判定
  不变。
- 测试：`src/tests/test_lab_audit.py` 7/7 通过；新增跨长度用例。
- **未改动** reward 测量链、V4 规则、锚定卡。

### 11.4 数据口径说明

- “pass”是每个候选最终评估的 verdict；同一候选的重复评估只计一次。
- “fresh”是候选完整序列不出现在历史 runs 的文本中（rg 扫描）。
- “eff_ind”是 pass 集 CDR3 的 participation ratio；对跨 scaffold 候选不可评估，
  修正后按可评估子集计算（本次为 0）。
- “厚 pass”是 pDockQ2 > 0.5；它是 AF3 派生指标，不是湿实验亲和力。
- 33 复合物面板的 Kd 来自 SAbDab 注释；ipTM 与 log10(Kd) 的相关性只在非地板
  子集（n=8）有弱信号。
- Adaptyv 的灵敏度/特异度分母按 8 靶点校准集（20 正/86 负）与 3 靶点留出集
  （17 正/23 负）分别报告；不要混算。
