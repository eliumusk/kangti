# routeA-anchored-gen — result（run 20261015-ctla4-vhh-sft-wave1-001）

**口径声明（必读）**：本文件所有分数来自 `python3 src/tools.py reward`
= **fresh AF3 推理 + 官方 ipSAE + PyRosetta 几何** 的 15 项结构筛选（阈值见只读 `src/biology/reward.json`，
`definition_revision=germinal-af3-live-pdl1-v1`）。**它是结构筛选计算，不是实验结合/亲和力/功能证据**；
未测量/未过筛的候选**不得**称为实验阴性。所有设计坐标**先于**对应评分存在；未用任何已有 AF3 预测回填/对齐设计结构。

---

## 0. 结论摘要

| 项 | 值 |
|---|---|
| 固化生成式工具真实调用 | **BoltzGen `nanobody-anything`**（11 次调用：7 个分支产出产物 + 4 个 2 位窗口因 GPU 租约未启动）、**IgGM**（5 次：4×`inverse_design` + 1×`affinity_maturation`）、**ProteinMPNN**（`tools.py sample`，14 次） |
| RFantibody | 只做能力核查（`--help`），**未跑真实设计**（见 §5.4） |
| 送评批次 | reward-01/02b/03/04/05/06/07/08/09/10/11/12（+ `reward-ctrl` 正对照）——**全部完成** |
| 已评分候选 | **111 条去重候选**（机读：`task-01-result.json`；含生成工具 / 放开位点 / 突变 / pose 漂移 / passed / failed_rules / 全部 15 项指标） |
| **本 run 新唯一 15/15（`origin=NEW-unique-this-run`）** | **2 条**：`bz2_design-cdr2sub-rb15_1`（BoltzGen，d15+V54I+T56S，ipsae **0.6133**/hyd 55.56）与 `s115_rb15_mpnn-001`（ProteinMPNN，d15+Y115T，ipsae **0.6538**/hyd 60.0） |
| 复现/复用 15/15（**不计新增**） | `bz5r5456_design-r5456_2`（与 `bz2_…_1` **序列逐字相同**、ipsae 逐位相同）；`ctrl_rb15_d15` / `ctrl_rb14_d14`（与路线 B 的 d15/d14 序列与指标逐位相同）；`ctrl_f2i_anchor`（历史 F2I 骨架复用） |
| 12/15 | 1 条：`iggm_invdes_cdrNC_4`（IgGM `inverse_design`，ipsae 0.610925，换表位；未过 `sc_rmsd`/`binder_near_hotspot`/`cdr3_hotspot_contacts`）→ 单独见 §2 |
| 生成式结论 | 姿态锚定 + **只改 1–2 个位点**可过 15/15；**整段 CDR2(51–58, 8 位)** 或**整段 CDR(20+ 位)** 一律 AF3 换表位崩解 |

### 两个核心机制发现

1. **结局是双稳态，不是连续劣化**。AF3 要么复现锚定 dock（ipTM 0.75–0.82、PAE 5–6、ipsae 0.48–0.65），
   要么整体换表位/换朝向（ipTM 0.10–0.33、PAE 13–16、ipsae ≈ 0）。**重设计位数决定落入好盆的比例**
   （好盆定义：`ipsae ≥ 0.48` 或 `ipTM ≥ 0.75`；已排除 `ctrl_*`；按最终 111 条统计）：
   **1 位 6/27、2 位 2/12、3–4 位 6/18、5–7 位 0/13、8–9 位 1/6、10–11 位 1/6、20+ 位 1/12**。
   → 关键对照是 **5–7 位窗口 0/13「全灭带」**（`52..58` 的 7 位窗口 0/6 是其中最大一块），
   而 3–4 位还能保住 6/18；**只有 1–2 位窗口能产出 15/15**。
2. **正对照证明「哪条姿态可锚定」**（`reward-ctrl`）：把 unmutated 序列直接放在**锚定设计骨架**上 →
   `ctrl_f2i_anchor` 15/15（ipsae 0.6504）、`ctrl_rb15_d15` 15/15（0.6636）、`ctrl_rb14_d14` 15/15（0.6064）；
   而把 unmutated seed 序列放在**实验 6RPJ 复合物姿态**上 → **`ctrl_seed` 只有 1/15**
   （ipsae **0.0101**、ipTM 0.22、PAE 13.04）。→ **本 target 上「实验晶体姿态」本身无法被 fresh AF3 复现**；
   能过 15/15 的是 mosaic 家族设计骨架诱导出的 AF3 一致姿态。这解释了为什么「按实验 seed 姿态锚定」的生成式产物全灭，
   也说明 15/15 门禁实质上在筛「是否落在该 AF3 一致盆地」。

---

## 1. 本 run 新唯一 15/15（`origin=NEW-unique-this-run`，共 2 条）

| id | 生成工具 | 放开位点 | ipsae | ipTM | pTM | PAE | sc_rmsd | hyd | pct_cdr | hbonds | shape |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `bz2_design-cdr2sub-rb15_1` | BoltzGen `nanobody-anything` | CDR2 **54,56**（骨架 d15 已定） | **0.613261** | 0.82 | 0.86 | 5.29 | 1.96 | 55.56 | 0.889 | 15 | 0.80 |
| `s115_rb15_mpnn-001` | ProteinMPNN（`tools.py sample`） | **单点 115**（放开 1 位） | **0.653758** | 0.82 | 0.85 | 5.18 | 1.26 | 60.0 | 0.85 | 11 | 0.79 |

两条都在**同一个本 run 已验证 15/15 骨架 `d15`/`rb15`**（`N31A T56A K76L mosaic D109A`）上；一条来自结构生成（BoltzGen），
一条来自序列生成（ProteinMPNN）——**同一条「锚定姿态 + 极小改动」路线，两个独立工具各自给出 1 条全过解**，互为交叉验证。

- 15/15 全部数值：sc_rmsd 1.96 / clashes 0 / pDockQ2 0.7351 / pLDDT 0.9036 / ipTM 0.82 / pTM 0.86 / PAE 5.2939 /
  ipsae 0.6133 / binder_near_hotspot True / cdr3_hotspot_contacts 8 / pct_cdr 0.8889 / shape 0.80 /
  hbonds 15 / surface_hydrophobicity 0.39 / interface_hydrophobicity 55.56。`failed_rules = []`。
- 相对 **seed** 的突变（11 处）：`N31A V54I T56S K76L A98S R103V W105Y S107P D109A N114S Y115V`
  → 其中 `mosaic = A98S R103V W105Y S107P N114S Y115V`。
- 相对**本 run 已验证 15/15 骨架 `rb15`**（`N31A T56A K76L mosaic D109A`）只有 **2 处：V54I + T56S**。
- **去重（vs `evidence/history-15of15-table.md` 的 15 条历史 15/15）**：历史条目在 56 位只有 `T56A/T56I`，
  **无一条含 `V54I`，也无 `T56S`** → 本条为**新序列**，不是历史复用。
- 生成路径：BoltzGen 在骨架 `rb15-Bonly.pdb` 上**只重设计 CDR2 53..56**（`binding_types 45,63,81`，抗原 A 链来自 `targets/ctla4/seed-complex.pdb`）
  → `intermediate_designs_inverse_folded/*.cif` → `scripts/design_to_candidates.py` → `scripts/repair_boltzgen.py`（补侧链）→ 送评。
- 证据：`reward-06/candidates/bz2_design-cdr2sub-rb15_1/`（`ipsae/`、`geometry/`、`numbering/`）、
  AF3 原始输出 `reward-06/af3/…/bz2_design-cdr2sub-rb15_1_model.cif`；坐标 `boltzgen-repaired/bz2_design-cdr2sub-rb15_1.pdb`。

**`s115_rb15_mpnn-001`（ProteinMPNN 侧的新唯一 15/15）**

- 15/15 全部数值：sc_rmsd 1.26 / clashes 0 / pDockQ2 0.6952 / pLDDT 0.8961 / ipTM 0.82 / pTM 0.85 / PAE 5.1815 /
  ipsae **0.653758** / binder_near_hotspot True / cdr3_hotspot_contacts 8 / pct_cdr 0.85 / shape 0.79 /
  hbonds 11 / surface_hydrophobicity 0.39 / interface_hydrophobicity **60.0**。`failed_rules = []`。
- 相对 **seed** 的突变（10 处）：`N31A T56A K76L A98S R103V W105Y S107P D109A N114S Y115T`
  → 即 **`d15` 骨架 + 单点 `Y115T`**（相对 `rb15` 骨架记为 `V115T`：该骨架 115 位已是 `V`）。
- **去重**：`evidence/history-15of15-table.md` 的 15 条历史 15/15 在 115 位**全部是 `Y115V`**，**无一含 115T** → 新序列。
- 生成方式：`tools.py sample`（ProteinMPNN v_48_020）在 `d15-Bonly` 上放开 115 位（其余冻结）→ 官方 `biology.repack.build` 落坐标 → 送评 `reward-08`。
- 证据：`reward-08/candidates/s115_rb15_mpnn-001/`；坐标 `vbuild/s115_rb15_mpnn-001/design.pdb`；候选 `candidates-b08.json`。

### 1.1 复现/复用 15/15（**不计入本 run 新增唯一序列**）

| id | 生成工具 | 与谁相同 | 结论 |
|---|---|---|---|
| `bz5r5456_design-r5456_2` | BoltzGen `nanobody_anything`（54..56 窗口） | 与 `bz2_…_1` **序列逐字相同**（都只 `V54I+A56S`） | ipsae/ipTM/pae/hyd 逐位相同（0.613261 / 0.82 / 5.29 / 55.56）；仅 sc_rmsd 1.86 vs 1.96，因两条分支的**设计阶段 loop 坐标**略有差异。→ **BoltzGen 从两个不同窗口独立复现同一序列**，是强可复现性证据，**不是新唯一序列** |
| `ctrl_rb15_d15` | 正对照（锚定骨架、序列未改） | 与**路线 B 的 d15 序列逐字相同** | 指标 0.663627 与路线 B 逐位相同 → **跨路线复现**，不计新增 |
| `ctrl_rb14_d14` | 正对照（锚定骨架、序列未改） | 与**路线 B 的 d14 序列逐字相同** | 指标 0.606394 与路线 B 逐位相同 → **跨路线复现**，不计新增 |
| `ctrl_f2i_anchor` | 正对照 | 未改序列放在历史 15/15 骨架 `F2I-31A-109I` 上 | 0.6504；历史骨架复用对照，不计新增 |

> 「正对照」的作用是**证明 15/15 门禁筛的是姿态**（见 §0 发现 2）：同一套「未改序列」放到锚定设计骨架上就 15/15，
> 放回实验 6RPJ 姿态（`ctrl_seed`）只有 1/15、ipsae 0.0101。四条 15/15 对照**没有任何一条是新的结合证据**。

## 2. 12/15：IgGM 高置信「换表位」解（最有信息量的负结果）

**`iggm_invdes_cdrNC_4` = 12/15**（`origin=NEW`，IgGM 侧唯一「界面可信」解，但**姿态换表位**）。

- 通过 12 项：clashes 0、pDockQ2 0.6475、pLDDT 0.880、**ipTM 0.80**、pTM 0.84、PAE 5.65、
  **ipsae 0.610925**、pct_cdr 0.722、shape 0.72、hbonds 11、surface_hydrophobicity 0.36、hyd 55.56。
- **未过且只未过这 3 条**：
  1. `sc_rmsd` = **37.18 Å**（阈值 <6）——binder 相对锚定姿态整体漂到**另一个表位/朝向**；
  2. `binder_near_hotspot` = **False**——binder 不再贴近 A45/A63/A81 三个指定 hotspot；
  3. `cdr3_hotspot_contacts` = **0**——CDR3 与 hotspot 零接触（接触全部来自别的 loop）。
- 工具/argv（真实调用，见 `iggm-cdr-nocys/step.json`）：
  `python3 src/generate.py --tool iggm --workspace . --output workers/routeA-anchored-gen/iggm-cdr-nocys --gpus 5 --timeout 1800 -- --fasta workers/routeA-anchored-gen/iggm-in-03/nb_cdr_nocys.fasta --antigen workers/routeA-anchored-gen/anchors/seed-complex.pdb --epitope 45 63 81 --run_task inverse_design --num_samples 10 --steps 10`
- **命中率 1/10**：10 条 proposal 里 1 条落「高置信界面」盆（本 12/15），其余 9 条 ipsae ≈ 0、ipTM 0.10–0.21（整体换向崩解）。
- 另有 10 条 IgGM proposal 因删掉保守 Cys33/Cys106 被**拒评**（未计分，非阴性，见 §5.2 发现 B）。

→ **IgGM 能在 CTLA4 上做出高置信度 VHH 界面，但 AF3 把 binder 放在不同于种子姿态的另一个表位。**
「界面可信度」与「是否落在种子/锚定姿态」是两件独立的事；本 target 的 15/15 门禁真正卡的是后者。

## 3. 近通过清单

| id | 生成工具 | 分 | 缺的规则 | 关键数值 | 证据 |
|---|---|---|---|---|---|
| `iggm_invdes_cdrNC_4` | IgGM inverse_design | **12/15** | `sc_rmsd`(37.18)、`binder_near_hotspot`(False)、`cdr3_hotspot_contacts`(0) | ipsae 0.6109 / ipTM 0.80 / hyd 55.56 | `reward-04/candidates/iggm_invdes_cdrNC_4/` |

**只差 `ipsae` 一条的「贴边带」**（因 short-circuit，其余规则未跑，passed 显示 5/15；表格按 ipsae 降序）：

| id | 生成工具 | 放开位点 / 窗口 | ipsae | ipTM | PAE | 距 0.6 |
|---|---|---|---|---|---|---|
| `iggm_am_cdrNC4_B_103_0` | IgGM `affinity_maturation` | 12/15 解上的 `A104T` | 0.596612 | 0.80 | 6.05 | −0.003 |
| `bz4p5456_design-p5456_0` | BoltzGen（**54+56 真 2 位**） | `V54I + A56D` | 0.575641 | 0.81 | 5.52 | −0.024 |
| `iggm_am_cdrNC4_B_99_0` | IgGM `affinity_maturation` | `V100L` | 0.570782 | 0.79 | 6.17 | −0.029 |
| `bz2_design-cdr2sub-rb15_2` | BoltzGen（53–56） | `A56S` | 0.570644 | 0.81 | 5.55 | −0.029 |
| `iggm_am_cdrNC4_B_100_0` | IgGM `affinity_maturation` | `C101G` | 0.565086 | 0.78 | 6.15 | −0.035 |
| `bz35356b_design-cdr2-5356-rb15_2` | BoltzGen（53–56 复现） | `V54I + A56N` | 0.563027 | 0.81 | 5.62 | −0.037 |
| `bz5r5456_design-r5456_1` | BoltzGen（54–56） | `V54I + A56N` | 0.563027 | 0.81 | 5.62 | −0.037 |
| `dir_S114N` | 定向对照（bolt-on） | `S114N` | 0.559356 | 0.80 | 5.64 | −0.041 |
| `s30_rb15_mpnn-001` | ProteinMPNN | `S30K` | 0.552191 | 0.80 | 5.61 | −0.048 |
| `bz2_…_0` / `bz35356b_…_0` / `bz4p5456_…_4` / `bz5r5456_…_5` / `bz6p5356_…_0` | BoltzGen（**5 条独立分支**） | `A56D` | 0.551693 | 0.80 | 5.71 | −0.048 |
| `bz2_…_3` / `bz5r5456_…_7` | BoltzGen（2 条分支） | `A56T` | 0.546163 | 0.80 | 5.63 | −0.054 |
| `bz1_design-cdr2-f1a_3` | BoltzGen（51–58 整段） | 整段 CDR2（8 位） | 0.498078 | 0.78 | 6.04 | −0.102 |
| `mpnn_cdr_f1a_mpnn-001` | ProteinMPNN | 整段 CDR | 0.479469 | 0.78 | 6.02 | −0.121 |

**贴边带的可复现性（新发现）**：同一个残基效应在**互相独立的分支**上给出**逐位相同**的 ipsae——
`A56D → 0.551693`（**5 条独立分支**：`53–56`、`53+56`、`54+56`、`54–56` 四个不同窗口都收到同一分数）、`A56T → 0.546163`（2 条）、`V54I+A56N → 0.563027`（2 条）。
这说明 0.55–0.58 这一段是**由序列决定的 AF3 共同盆地**，而不是随机噪声；也说明「只差 0.02–0.05」不是采样运气问题，
而是这些残基组合**恰好停在门槛下**。

## 4. 重设计位数 → ipTM / ipsae 对照表（本轮主证据）

| 重设计位点数（实际放开窗口） | 代表候选（生成工具） | 落好盆 | ipsae | ipTM | 结局 |
|---|---|---|---|---|---|
| **1** | **`s115_rb15_mpnn-001`（ProteinMPNN `Y115T`）** | 是 | **0.6538** | 0.82 | **15/15（新唯一 #2）** |
| **2** | **`bz2_design-cdr2sub-rb15_1`（BoltzGen `V54I+A56S`）** | 是 | **0.6133** | 0.82 | **15/15（新唯一 #1）** |
| 1 | `s30_rb15_mpnn-001`(`S30K`)、`s114/s31/s76/…_rb15`、`dir_*` 单点对照 | 1/9 | 0.552 / ≤0.012 | 0.80 / ≤0.33 | 除 `S30K` 贴边外全崩 |
| 2（真 2 位窗口 **54+56**） | `bz4p5456_design-p5456_0`(`V54I+A56D`)、`…_4`(`A56D`) | 0/3 | 0.5756 / 0.5517 | 0.81 / 0.80 | 贴边但不过 0.6 |
| 2（真 2 位窗口 **53+56**） | `boltzgen-p5356`（唯一序列 `A56D`） | 0/1（贴边） | 0.5517 | 0.80 | 8 条 design 收敛到**同一序列**，落在 `A56D` 盆 |
| 2 | `s2_3059_rb15`(`S30K+Y59F`)、`iggm_d108_110_0`(`P110G`) | 1/8 | 0.327 / 0 | 0.70 / 0.16 | 崩 |
| 3（窗口 **54–56**） | `bz5r5456_design-r5456_*` | 1/5 | 0.6133(=重复序列)/0.563/0.5517/0.5462/0 | 0.82/0.81/0.80 | 1 条与 2 位解**序列相同**，其余贴边 |
| 4（窗口 **53–56**） | `bz2_*`、`bz35356b_*`（两组独立复现） | 1/4 + 3 贴边 | 0.546–0.613 | 0.80–0.82 | 1 条 15/15 + 3 条 0.546–0.571 |
| 5–6 | `mpnn_levers_f2i_b_*`、`iggm_invdes_leversP_*` | 0 | 0 | 0.11–0.20 | 崩解 |
| **7（窗口 52–58）** | `bz35258_design-cdr2-5258-rb15_*` | **0/6** | ≤0.027 | 0.12–0.50 | **全部崩解——窗口一放宽就崩** |
| **8（整段 CDR2 51–58）** | `mpnn_cdr2_f1a_*`、`mpnn_cdr2_f2i_*`、`bz1_design-cdr2-f1a_*` | 1/18 | 0.498(1 条)/0 | 0.78 / 0.11–0.17 | 系统性崩解（PAE 14–15） |
| 10–11（整段 CDR） | `mpnn_cdr_f1a_*` | 1/5 | 0.479 | 0.78 | 崩解，1 条落好盆 |
| 20–25（整段 CDR，IgGM） | `iggm_invdes_cdrNC_*` | 1/10 | 0.611（换表位） | 0.80 | 崩解 + 1 条高置信换表位解 |

> 该表与主会话 feedback-01/02/03 的「收紧到 ≤2 位点」修正一致；**收紧到 1–2 位后，本 target 生成式路线出现 2 条新唯一 15/15**
> （BoltzGen 1 条、ProteinMPNN 1 条）。7 位窗口（52–58）0/6 与 4 位窗口（53–56）1/4 的对比，是本轮「位点数 = 崩解概率」最干净的一组对照。

## 5. 每条固化生成式线的真实结局

### 5.1 BoltzGen `nanobody-anything`（产出**新唯一 15/15 #1** + 1 条同序列复现）
全部锚定：抗原 A 链取自 `targets/ctla4/seed-complex.pdb` 且 `binding_types 45,63,81`；binder 来自骨架 `-Bonly.pdb`（其 A 链坐标与 seed 逐位相同，已核验 A-CA RMSD 0.000 Å）。

| 分支 | 骨架 | 重设计窗口 | designs/budget | 结局 |
|---|---|---|---|---|
| `boltzgen-cdr2-f1a` | `F1-G102A-109A`（历史 15/15） | CDR2 **51..58**（8 位） | 8 / 25min | 6 条唯一；最好 `bz1_…_3` ipsae 0.498，其余 0 |
| `boltzgen-rb15-5356` | `rb15`（本 run 15/15 骨架） | **53..56**（4 位） | 6 / 18min | **1 条 15/15**（`bz2_…_1`，0.6133），3 条 0.546–0.571，1 条 0 |
| `boltzgen-rb15-5258` | `rb15` | **52..58**（7 位） | 8 / 14min | 6 条唯一：**0/6 落好盆**，ipsae ≤0.027、ipTM 0.12–0.50 |
| `boltzgen-rb15-5356b` | `rb15` | **53..56**（独立复现） | 8 / 14min | 5 条：2 条贴边（`V54I+A56N` 0.5630、`A56D` 0.5517），3 条崩 |
| `boltzgen-p5456` | `rb15` | **54 + 56（真 2 位对）** | 8 / 12min | 3 条：`V54I+A56D` **0.5756**（最接近 0.6）、`A56D` 0.5517、`A56N` 崩 |
| `boltzgen-p5356` | `rb15` | **53 + 56（真 2 位对）** | 8 / 7min | GPU 租约等了 26 分钟后拿到卡，11:33 完成；8 条 design **全部收敛到同一序列**（`A56D`）→ 1 条唯一、5/15（0.5517，只差 `ipsae`） |
| `boltzgen-r5456` | `rb15` | **54–56**（3 位） | 8 / 12min | 5 条：1 条 15/15（`bz5r5456_…_2` 与 `bz2_…_1` **同序列**）、1 条 0.5630、2 条 0.55 贴边、1 条 0 |

- argv（示例，完整见各 `step.json`）：`assets/envs/boltzgen/bin/boltzgen run yamls/design-cdr2sub-rb15.yaml --protocol nanobody-anything --output …/boltzgen-rb15-5356 --num_designs 6 --budget 18 --devices 1 --num_workers 0 --steps design inverse_folding folding analysis filtering --cache …/assets/models/boltzgen --use_kernels false`。
- **产物缺陷（已修复，须记录）**：BoltzGen `intermediate_designs_inverse_folded/*.cif` 中**被重设计位点只有主链坐标，
  侧链原子写在 (0,0,0)**。直接转换会得到零坐标缺口，reward 报错原文：
  `{"tool": "reward", "status": "failed", "error": "Structure has 23 atoms at 0,0,0 (conversion artifact), e.g. ['B:ILE51:CB', 'B:ILE51:CG1', 'B:ILE51:CG2']"}`
  （见 `logs/reward-02.out`）。修复：`scripts/repair_boltzgen.py`（删占位原子 + 在 **BoltzGen 自己的** loop 主链上用 PyRosetta 重建侧链，序列与主链不变）；
  修复后全部通过 `scripts/check_integrity.py`。未修复的首版（`boltzgen-conv-cdr2-f1a/`）6 条在 reward-02 被拒评、**未计分**。

### 5.2 IgGM（`inverse_design` / `affinity_maturation`）
- `--run_task inverse_design` / `affinity_maturation` **只写 FASTA、不写 PDB**（源码 `IgGM/deploy/ab_design.py:113`：只有 `design`/`fr_design` 调 `_output_to_pdb`）。
  因此：序列由 IgGM 生成、坐标用冻结锚定骨架 + 官方 `biology.repack.build`（PyRosetta mutate + 6 Å repack）落地 → **姿态漂移恒 0.000 Å**。
- 5 次真实调用：`iggm-levers-smoke`(4)、`iggm-levers-prod`(10)、`iggm-cdr-prod`(10)、`iggm-cdr-nocys`(10)、`iggm-am-cdrNC4`(8)。
- **发现 A（先验冲突）**：IgGM 在 102/109 上**每次都**给 `G102P`、`I109D`——与本题安全族（`G102A`、`109∈{A,V,M,G,I,W}`）系统性冲突，
  这是多杠杆位候选全崩的直接原因。
- **发现 B（半胱氨酸）→ 10 条 proposal 被拒评**：整段 CDR 的 `inverse_design`（mask 见 `iggm-in-02/nb_cdr.fasta`，`XXXXXXXX` 覆盖范围**含 33/106**）
  会改掉保守的 **Cys33/Cys106**（VHH 二硫键）。锚定 builder 保留 CYS → 构建结果与请求序列不符，`scripts/batch_build.py:35`
  的序列断言直接失败：`AssertionError: iggm_invdes_cdr_0: built B != requested`（原文见 `logs/batch_build_b03.out`）。
  因此 `iggm_invdes_cdr_0..9` **整批 10 条没有产出坐标、没有送评、没有计分**（登记于 `rejected-b03.json`）——
  **这是「未测量」，不是阴性**。随后把 mask 改为排除 33/106 重跑 → 得到 12/15 的 `iggm_invdes_cdrNC_4`。
- `affinity_maturation`（`--fasta_origin` = `iggm_invdes_cdrNC_4`，放开 100–105/109/110 单点）产出 4 条单点变体（`iggm_am_cdrNC4_*`，见 §6）。

### 5.3 保底线：`tools.py sample`（ProteinMPNN v_48_020，CPU）+ 官方 `design` builder
- 14 次 `sample`（`--positions` 屏蔽；低温 0.1–0.2）：整段 CDR2、整段 CDR、多杠杆位、单点扫（30/31/53/54/55/56/59/76/102/114/115 + 两对 `s2_*`）。
- **发现 C（模型先验与本题安全族冲突）**：MPNN 在 CDR2 上稳定偏好 `T56D / T58A / T58E`（本 target 已知崩解突变），
  在 30/31 上偏好 `S30P/K`、`A31R/N`，在 76 上偏好 `K76R`，在 56 上偏好 `A56D`；只有 `Y59F` 落在本题文档化的安全杠杆集合内。
  → **生成式序列先验与「本 target 的结构筛选安全族」不一致**，是 route A 在本 target 失败的首要原因。
- **该线也产出 1 条新唯一 15/15**：`s115_rb15_mpnn-001`（`d15` 上单点 `Y115T`，ipsae **0.6538**/hyd **60.0**/sc_rmsd 1.26，`reward-08`）。
  这是**序列生成本身**（不是结构生成）在本 target 上唯一一次全过；与 BoltzGen 那条走的是同一策略（锚定骨架 + 极小改动），
  两条互为独立交叉验证 → **「锚定姿态 + 1–2 位改动」是本 target 可复现的有效配方，不依赖某个特定生成模型**。
- 明确标注：序列来源 **ProteinMPNN v_48_020**；坐标由 PyRosetta mutate+repack 落在冻结锚定骨架上。
  与路线 B 的 PyRosetta mutate/repack 的区别只在**序列从哪来**（生成式模型提案 vs 人工指定保守突变）。

### 5.4 RFantibody（**只做能力核查，未跑真实设计**）
- `rfdiffusion --help`（完整原文见 `rfab-help/logs/stdout.jsonl`）显示抗体微调版**支持锚定**：
  `-t target.pdb -f framework.pdb -l "H1:7 H3:5-13" -h <hotspots> --diffuser-t --final-step` → **给定框架、只扩散指定 CDR loop**，天然满足姿态锚定。
- **阻止因素（如实记录）**：它要求输入为 **HLT 标注的 framework**（转换脚本 `scripts/util/chothia2HLT.py` 需 Chothia 标注 PDB，
  或 SabDab 提供）；本 run 的 seed VHH（6RPJ B 链）无 Chothia/HLT 标注；仓内现成 HLT framework 只有别的纳米抗体
  （`h-NbBCII10.pdb`），用它即变成 **de novo 对接**而非锚定 → 按任务要求**不退回 de novo 全链生成**，故未跑。
- 结论：**锚定式 RFantibody 在本 run 不可用**；下一步需先把 seed VHH 转成 HLT 标注 framework（约 1 条命令 + 标注来源）。

## 6. 最终结果与证据路径

- 机读全指标：`task-01-result.json`（每候选：id / origin / 生成工具 / 放开位点 / 突变 / pose 漂移 / passed / failed_rules / 全部 15 项指标）。
- 紧凑总表：`evidence-table.tsv`；原始批次候选：`candidates-*.json`；坐标溯源：`provenance-*.json`、`plan-b*.json`；被拒清单：`rejected-*.json`。
- 逐候选证据：`reward-*/candidates/<id>/{ipsae,geometry,numbering,prediction.pdb}` + `reward-*/af3/...`。
- **状态（收尾 @ 2026-10-15 11:30 UTC 停发新批次）**：`reward-01/02b/03/04/05/06/07/08/09/10/11/12` 与 `reward-ctrl` **全部完成**并已并入总表；
  `task-01-result.json` 共 **111 条去重候选**，`pending_or_incomplete_reward_batches = {}`（**没有未完成的送评批次**）。
- **收尾时追加完成的批次**：`boltzgen-p5356`（53+56 真 2 位对）在租约等了 26 分钟后于 11:33 完成，11:35 转成候选并送 `reward-12`（1 条唯一 `A56D`，5/15）。
  至此 **11 个 BoltzGen 分支里 7 个产出并全部计分**；另外 4 个（`53+54`/`54+55`/`53+55`/`55+56`）在 11:15 发起后因 8 卡租约长期占满、**未拿到卡即按 11:30 停发令终止，无产物、未计分**，如实记为未做。
- **本 run 新增唯一序列最终 = 2 条**：`bz2_design-cdr2sub-rb15_1`、`s115_rb15_mpnn-001`；
  另外 4 条 15/15（`bz5r5456_design-r5456_2` + 3 条 `ctrl_*`）是**复现/复用**，`origin` 字段已标 `REPRODUCTION-or-REUSE-not-new`。

## 7. 未解决问题 / 下一步建议

1. **为什么 fresh AF3 复现不了实验 seed 姿态**（`ctrl_seed` ipsae 0.0101）——需要看 AF3 对该复合物的 PAE/链间接触，
   判断是 MSA/模板设置、还是 6RPJ 表位本身就不在 AF3 的能量盆地。这决定「能不能用实验姿态做锚」。
2. **15/15 对骨架极敏感**：同一位点在 `rb15`/`rb14` 两种 15/15 骨架上结局可以相反
   （`Y59F` 在 rb15 崩、`S30K` 在 rb15 达 0.552 而在 rb14 崩）。需要「骨架 × 位点 × 残基」三维容忍度图谱。
3. **`bz2` 邻域还差 4 个窗口**：已判过 **4 个 2 位窗口**（`54+56` 最好 0.5756 `V54I+A56D`、`53+56` `A56D` 0.5517）与 2 个多位窗口（`53–56`、`54–56`），
   但 **`53+54`、`54+55`、`53+55`、`55+56` 因 GPU 租约长期占满没跑到**。
   已知 0.55–0.58 贴边带由序列决定且高度可复现（`A56D` 在 5 条独立分支上都给 0.551693），
   补齐这 4 个窗口就能把 `{53,54,55,56}` 的 2 位组合空间闭合。
   （BoltzGen 2 位窗口写法已验证：yaml 里写两条 `res_index: N..N`。）
4. **IgGM 的换表位高置信解**（12/15）值得反向利用：把它当表位探针，或在 `affinity_maturation` 里放开 CDR3 热点接触面，
   尝试把姿态拉回 A45/A63/A81（本轮已跑 4 条单点变体，见 §6）。
5. BoltzGen 侧链占位零坐标是**上游中间产物特性**，管线必须带 `repair_boltzgen.py`，否则会静默毁掉几何指标。

## 8. 复现与合规

- 生成式工具全部经入口调用（`src/generate.py`，自动补 `--cache/--use_kernels/hydra.run.dir`），未直接调上游 CLI。
- GPU 全部经 `src/runtime.py` 的 `gpu_lease`（flock）；未 kill 他人进程。因 8 卡被并发任务占用致 20000 MB 门槛长期不满足，
  使用**文档化 workaround**：`context-reward.json` 仅把 `minimum_free_gpu_mb` 降到 14000（仍走同一把锁），未绕过锁。
- 所有送评候选在送评前过 `scripts/check_integrity.py`（单 model / A 在前 B 在后 / B 序列与 `sequence` 逐字一致 / 无 (0,0,0) / 无缺主链原子）。
- 工作目录内所有脚本、日志、原始 CIF/PDB、转换前后校验记录均已落盘；`assets/**` 与旧 run 只读，坐标复用均显式登记（`rb15`/`rb14` 来自本 run 路线 B `reward-01` 的 `design.pdb`，`F1-G102A-109A`/`F2I-31A-109I`/`mosaic` 来自 `20261014-ctla4-vhh-night-r1b-002` 路线 B `sources/`）。
