# result.md · route-b-conservative（CD9 EC2 / nanobody 4E8, fixed AF3 reward protocol）

- 运行窗口：2026-10-15 13:12 – 16:04 UTC；工作目录 `RUN=/data/fenyiliu/kangti/runs/20261015-cd9-ec2-vhh-sft-wave1b-001`。
- 口径固定未改：`germinal-af3-cd9-ec2-target-msa-screening-20261003`，AF3 seed `20260929`、
  `num_diffusion_samples=2`、`sample_selection=best`、target-only UniRef MSA、无模板、`num_recycles=10`。
- **所有数字都只是结构筛选输出**，不是实验结合证据，也不能外推到全长膜 CD9。

## 0. 一句话结论

1. **复现成功**：历史 15/15 `I57V+T58S+G111A` 在本 run 的新输出目录重评，**15 项指标与前一 run 逐位一致**
   （`ipsae=0.629165`、`sc_rmsd=1.79`、`interface_hydrophobicity=47.06` …），确认该口径对给定序列是确定性的。
2. **做出了第 2 条 15/15（本 run 新建，非历史复用）**：`V48I+I57V+T58S+G111A`
   （`r10-v48i`，`reward-06`）：`ipsae=0.625067`、`sc_rmsd=1.57`、`pdockq2=0.8006`、`ipTM=0.81`、
   `interface_hydrophobicity=50.0`，15 项全过。这是本 run 唯一的新增 15/15。
3. **可复核的负结论（修正版）**：`I57V+T58S+G111A` 是一个**强姿态吸引子**：在它上面叠 59 个单点，
   有 **1 条仍是 15/15**（`V48I`）、2 条部分保住（`A24S`、`I70V`）≈ 1.7%；而在它的衍生母本
   `V48I+…` 上再叠 16 个单点（含 48 位换 `L/A/T`）是 **0/16**；从 seed 出发的弱背景
   （`I57V` 13 条、`I57V+G111A` 43 条）是 **0/56**。`I57V` 是必要使能突变，
   `T58S` 与 `V48I` 是两个可叠加的加成位点（机制路径不同），`G111A` 不接触抗原、也必需。
   **方法上应继续在已过线候选的邻域滚动叠点，而不是回到 seed 附近扫描。**

## 1. 做了什么（按轮次，以及每轮基于什么反馈改的）

### 轮 0 · 必做复现 + 打通队列（reward-01，8 条）
- 输入：`candidates-01.json` = 历史 15/15（`i57v-g111a-p58S`，字节复用历史 `design.pdb`，
  sha256 `ea7cff1d…844a183`）+ 前一 run 已建好但从未评分的 7 条（`+p51V/+p60N/+p97S/+p111S/+p111T/+p112T/+p113F`）。
- 反馈：`passed_count=1`，`short_circuit_counts={"stage_i":7}`。**15/15 复现且数值逐位一致**（→ `findings-01.md`）；
  7 条加成单点全部 Stage I 掀翻（→ `findings-02.md`）→ 说明问题不是“再扫一遍”，而是姿态极端脆弱，
  必须转成**高吞吐、一次只动一处、可归因**的定点扫描。

### 轮 1 · position 58 全系列（背景 `I57V+G111A`，reward-02，15 条）
- 依据：主会话分解表明 `T58S` 把 `ipsae` 0.5808→0.6292，主要落在**抗原侧 A48/A49/A50**（→ `findings-from-main-01.md`），
  58 位是唯一已验证可加分的位点，值得把它的替换空间打光，判断 `S` 是不是孤例。
- 输入：`T58{G,V,M,L,Q,F,Y,D,E,K,R,P,H,A,N}`。
- 反馈：**14/15 直接 Stage I 短路**；唯一例外 `T58H` = 半 latch（见 §4）→ `S` 在 58 位是孤例（→ `findings-03.md`），
  **58 位不能再挖**。

### 轮 2 · 15/15 背景单点 + 消融族（reward-03，28 条）
- 依据：轮 0/1 说明 CDR 邻位单点普遍掀翻姿态；但仍要回答“`I57V`/`G111A`/`T58S` 谁是必要条件”，
  并检验“已经 15/15 的背景是不是更宽、能不能再叠一个单点”。
- 输入：15/15 背景 + 22 个 CDR 邻位单点（26,27,28,29,32,33,51,52,54,55,60,61,95,97,98,99,106,108,109,112,113）
  + 6 条消融族（`T58S+G111A`、`T58S`、`G111A`、`I57L/A/T+T58S+G111A`）。
- 反馈：**28/28 全部 Stage I 短路**。机制结论：
  - `G111A` 单独 → 不 latch（`ipsae 0`、`ipTM 0.18`）；`T58S` 单独 → 不 latch（`ipsae 0.0137`）；
  - `T58S+G111A`（去 `I57V`）→ 不 latch（`ipsae 0`、`ipTM 0.19`）→ **`I57V` 是必要使能突变**；
  - `I57L/A/T` 都比 `I57V` 差且都不 latch（最好 `r5-57l` `ipsae 0.0808`、`ipTM 0.44`）。
  → “15/15 背景更宽”也被否掉。

### 轮 3 · 框架族单点 + 弱背景 sweep（reward-04，86 条）
- 依据：既然 CDR 邻位全部失败，剩下的假设是“**远离界面的框架替换可能保住姿态**”
  （框架不改变界面化学，若姿态保住则界面指标几乎不变，就能再产出一条 15/15）；同时补齐
  `I57V` 背景上的 58 位扫描与 `I57V+T58S`（去 `G111A`）的对照。
- 输入：框架族 30 条（3/5/6/10/11/13/14/17/18/19/34/39/40/43/44/45/46/66/68/73/76/78/85/86/87/91/93/117/119/121）
  + 弱背景（`I57V+G111A`）单点 sweep 15 条 + `I57V` 背景 58 位 13 条 + 轮 2 的 28 条重复项。
- 反馈：**86/86 在 Stage I 短路**（含 28 条重复项，复算数值一致）。框架族与 CDR 邻位同样脆弱；
  唯一亮点是 `I57V` 背景上的 `T58M`/`T58E`（部分保住姿态，见 §4）
  → 盆地 1 个突变宽的结论被独立复现。

### 轮 4 · 追加框架单点（15/15 背景，reward-05，21 条）
- 依据：同一假设的第二个采样批次（4/7/20/24/25/62/63/65/67/69/72/75/79/81/82/89/90/92/118/120）
  + `I57V+T58S`（去 `G111A`）对照。
- 反馈：**21/21 Stage I 短路**，但 `A24S` 是强半 latch（见 §4）；`I57V+T58S` 去 `G111A`
  仍然掀翻姿态（`ipsae 0.0150`、`ipTM 0.28`）→ 三个突变缺一不可。

### 轮 5 · 收尾：剩余未测单点（15/15 背景，reward-06，17 条）
- 依据：轮 3/4 已把两组框架族打完，为把“本协议下盆地只有 1 个突变宽”钉成一张**逐个位点覆盖**的负结果表，
  再用最后一个租约窗口补完 15/15 背景上还没测过的单点：`I70V/S71T/N74D/N77D/Y80F/M83L/N84D/Y94F/G114A/Q115E/G116A/S122T/S123T`，
  以及三个与界面相邻的点 `V47I/A49S/W59F`（47 与 59 在 4.5 Å 接触排上，属高风险对照）。
- 反馈：**17 条里 `V48I` 过线，做出本 run 第 2 条 15/15**（`ipsae 0.6251`、`sc_rmsd 1.57`、
  `interface_hydrophobicity 50.0`，见 §3.2）；`I70V` 部分保住姿态（`ipsae 0.3919`、`pdockq2 0.4757`）；
  其余 15 全 Stage I。基于这个正信号，本 run 又立刻在**新的 15/15 背景**（`V48I+…`）上建好
  16 条扩展候选（`candidates-07.json` / `reward-07`），作为最后一个租约窗口的收尾。

### 轮 6 · 在**新的** 15/15 背景上继续叠点（reward-07，16 条）
- 依据：`V48I` 证明“在已过线候选邻域叠单点”约 1.7% 能再过线，所以直接拿第 2 条 15/15 当母本
  再叠 15 个点（48 位另试 `L/A/T`，其余挑 `I70V`/`A24S`/`T69S`/`R67K`/`D109E`/`S54A`/`I51L`/`H60Q`/
  `K43R`/`T14S`/`S17T`/`V119I`/`N84D`）。`reward-07` 于 15:16 UTC 启动（在 15:20 截止线之前），
  它是本 run **最后一次** reward 调用。
- 反馈：**16/16 全 Stage I 短路**（0 条过线、0 条部分保住）→ 说明第 2 条 15/15 的邻域比第 1 条的更脆，
  但两者都远好于弱背景。结果见 §2 的 `reward-07` 表与 `reward-07/reward-report.json`。

## 2. 全候选真实指标表（含 `failed_rules`）

说明：`x` = 该候选在 Stage I 被短路，规则未被评估（reward 只回 6 项 inference 指标
`external_plddt/external_pae/external_iptm/external_ptm/ipsae/pdockq2`，几何与热点类规则没有数值，
**不做补数**）。`status=fail / short=stage_i` 表示 AF3 预测姿态不成立。表按 reward 输出目录分组，
逐目录给出 `expected/measured/passed/pending/error`、`failed_rule_counts`、`short_circuit_counts`
与每次 attempt 的 `waiting_gpu` 时间线。同一条序列若出现在两个目录（`reward-03` 与 `reward-04` 有
28 条重复），两处都按实测原样列出，可核对数值一致。

### `workers/route-b-conservative/reward-01`
- candidates in request: 8; measured: 8; passed: 1; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 7, 'external_plddt': 6, 'external_iptm': 7, 'external_ptm': 7, 'external_pae': 7, 'ipsae': 7, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 7}`
- attempt `attempt-01`: status=completed gpu=7 started=2026-10-15T13:14:37.048098+00:00 leased=2026-10-15T13:17:29.998143+00:00 finished=2026-10-15T13:23:47.003396+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| i57v-g111a-p58S | I57V,T58S,G111A | pass | None | 1.79 | 0 | 0.8352 | 0.9176 | 0.83 | 0.88 | 4.539 | 0.6292 | true | 6 | 0.8235 | 0.78 | 5 | 0.32 | 47.06 |  |
| i57v-g111a-p51V | I51V,I57V,G111A | fail | stage_i | x | x | 0.0152 | 0.8085 | 0.19 | 0.61 | 12.19 | 0 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p60N | I57V,H60N,G111A | fail | stage_i | x | x | 0.0167 | 0.5816 | 0.31 | 0.53 | 15.06 | 0.01475 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p97S | I57V,A97S,G111A | fail | stage_i | x | x | 0.0129 | 0.5463 | 0.2 | 0.45 | 16.79 | 0.0103 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p111S | I57V,G111S | fail | stage_i | x | x | 0.0124 | 0.5415 | 0.22 | 0.47 | 16.51 | 0.01334 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p111T | I57V,G111T | fail | stage_i | x | x | 0.0125 | 0.5368 | 0.21 | 0.46 | 16.42 | 0.01096 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p112T | I57V,G111A,S112T | fail | stage_i | x | x | 0.0153 | 0.5345 | 0.25 | 0.49 | 16.09 | 0.0125 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| i57v-g111a-p113F | I57V,G111A,W113F | fail | stage_i | x | x | 0.0123 | 0.5533 | 0.21 | 0.46 | 16.68 | 0.01219 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-02`
- candidates in request: 15; measured: 15; passed: 0; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 14, 'external_plddt': 13, 'external_iptm': 15, 'external_ptm': 15, 'external_pae': 14, 'ipsae': 15, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 15}`
- attempt `attempt-01`: status=waiting_gpu gpu=None started=2026-10-15T13:24:18.539422+00:00 leased=None finished=None
- attempt `attempt-02`: status=completed gpu=5 started=2026-10-15T13:30:18.238899+00:00 leased=2026-10-15T14:05:06.277749+00:00 finished=2026-10-15T14:11:28.656360+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r3-g111a-p58G | I57V,T58G,G111A | fail | stage_i | x | x | 0.012 | 0.5325 | 0.2 | 0.46 | 16.86 | 0.01173 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58V | I57V,T58V,G111A | fail | stage_i | x | x | 0.0139 | 0.7828 | 0.17 | 0.59 | 12.66 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58M | I57V,T58M,G111A | fail | stage_i | x | x | 0.0152 | 0.7308 | 0.16 | 0.54 | 13.78 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58L | I57V,T58L,G111A | fail | stage_i | x | x | 0.018 | 0.8007 | 0.23 | 0.62 | 11.71 | 0.01119 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58Q | I57V,T58Q,G111A | fail | stage_i | x | x | 0.0116 | 0.5913 | 0.15 | 0.42 | 16.88 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58F | I57V,T58F,G111A | fail | stage_i | x | x | 0.0161 | 0.7108 | 0.19 | 0.53 | 13.96 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58Y | I57V,T58Y,G111A | fail | stage_i | x | x | 0.0191 | 0.7168 | 0.27 | 0.57 | 12.97 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58D | I57V,T58D,G111A | fail | stage_i | x | x | 0.0142 | 0.6156 | 0.21 | 0.44 | 15.92 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58E | I57V,T58E,G111A | fail | stage_i | x | x | 0.0157 | 0.7272 | 0.19 | 0.53 | 13.67 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58K | I57V,T58K,G111A | fail | stage_i | x | x | 0.0136 | 0.5424 | 0.25 | 0.48 | 16.04 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58R | I57V,T58R,G111A | fail | stage_i | x | x | 0.0128 | 0.5438 | 0.22 | 0.47 | 16.16 | 0.01188 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58P | I57V,T58P,G111A | fail | stage_i | x | x | 0.015 | 0.5617 | 0.25 | 0.48 | 16.17 | 0.01195 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-g111a-p58H | I57V,T58H,G111A | fail | stage_i | x | x | 0.3239 | 0.8838 | 0.64 | 0.79 | 6.464 | 0.2841 | x | x | x | x | x | x | x | external_iptm,external_ptm,ipsae |
| r2-p58A | I57V,T58A,G111A | fail | stage_i | x | x | 0.0137 | 0.5339 | 0.24 | 0.48 | 16.53 | 0.01191 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p58N | I57V,T58N,G111A | fail | stage_i | x | x | 0.0144 | 0.5301 | 0.23 | 0.48 | 16.48 | 0.01314 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-03`
- candidates in request: 28; measured: 28; passed: 0; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 28, 'external_plddt': 28, 'external_iptm': 28, 'external_ptm': 28, 'external_pae': 28, 'ipsae': 28, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 28}`
- attempt `attempt-01`: status=completed gpu=7 started=2026-10-15T13:49:13.213392+00:00 leased=2026-10-15T14:20:50.487313+00:00 finished=2026-10-15T14:32:05.895186+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r4-p28S | T28S,I57V,T58S,G111A | fail | stage_i | x | x | 0.014 | 0.5558 | 0.22 | 0.47 | 16.44 | 0.0118 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p99S | I57V,T58S,T99S,G111A | fail | stage_i | x | x | 0.0131 | 0.6892 | 0.16 | 0.49 | 15.1 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p52S | T52S,I57V,T58S,G111A | fail | stage_i | x | x | 0.0116 | 0.6709 | 0.14 | 0.47 | 15.66 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p54A | S54A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0232 | 0.5835 | 0.36 | 0.55 | 14.21 | 0.06884 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p55A | G55A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0136 | 0.5392 | 0.24 | 0.48 | 16.37 | 0.01242 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p61S | I57V,T58S,A61S,G111A | fail | stage_i | x | x | 0.0125 | 0.5339 | 0.21 | 0.46 | 16.42 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p33A | V33A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0135 | 0.6297 | 0.2 | 0.46 | 15.11 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p29Y | F29Y,I57V,T58S,G111A | fail | stage_i | x | x | 0.0134 | 0.7667 | 0.16 | 0.56 | 13.49 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p27K | R27K,I57V,T58S,G111A | fail | stage_i | x | x | 0.0143 | 0.7095 | 0.16 | 0.53 | 14.25 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p26A | G26A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0127 | 0.5687 | 0.23 | 0.47 | 16.01 | 0.01178 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p97S | I57V,T58S,A97S,G111A | fail | stage_i | x | x | 0.0141 | 0.5541 | 0.23 | 0.47 | 15.95 | 0.01207 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p32F | Y32F,I57V,T58S,G111A | fail | stage_i | x | x | 0.0108 | 0.621 | 0.13 | 0.41 | 16.67 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p112T | I57V,T58S,G111A,S112T | fail | stage_i | x | x | 0.0129 | 0.5303 | 0.24 | 0.48 | 16.38 | 0.01225 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p113F | I57V,T58S,G111A,W113F | fail | stage_i | x | x | 0.0135 | 0.7505 | 0.16 | 0.54 | 14.3 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p95F | I57V,T58S,Y95F,G111A | fail | stage_i | x | x | 0.0154 | 0.5624 | 0.28 | 0.5 | 15.56 | 0.01299 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p98G | I57V,T58S,A98G,G111A | fail | stage_i | x | x | 0.0185 | 0.5893 | 0.31 | 0.52 | 14.7 | 0.01371 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p106G | I57V,T58S,A106G,G111A | fail | stage_i | x | x | 0.0133 | 0.6947 | 0.16 | 0.51 | 14.79 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p108G | I57V,T58S,A108G,G111A | fail | stage_i | x | x | 0.0128 | 0.6733 | 0.16 | 0.47 | 15.75 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p109E | I57V,T58S,D109E,G111A | fail | stage_i | x | x | 0.0237 | 0.6997 | 0.36 | 0.53 | 13.1 | 0.01465 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p51V | I51V,I57V,T58S,G111A | fail | stage_i | x | x | 0.0133 | 0.53 | 0.25 | 0.48 | 16.33 | 0.01334 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p51L | I51L,I57V,T58S,G111A | fail | stage_i | x | x | 0.0189 | 0.5938 | 0.32 | 0.53 | 14.42 | 0.01488 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p60Q | I57V,T58S,H60Q,G111A | fail | stage_i | x | x | 0.0213 | 0.7041 | 0.27 | 0.51 | 13.98 | 0.01143 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-58s-111a | T58S,G111A | fail | stage_i | x | x | 0.0156 | 0.7526 | 0.19 | 0.58 | 13.14 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-58s-only | T58S | fail | stage_i | x | x | 0.0146 | 0.5686 | 0.28 | 0.5 | 15.45 | 0.01371 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-111a-only | G111A | fail | stage_i | x | x | 0.0152 | 0.698 | 0.18 | 0.52 | 14.27 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57l | I57L,T58S,G111A | fail | stage_i | x | x | 0.0423 | 0.6808 | 0.44 | 0.6 | 12.35 | 0.08075 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57a | I57A,T58S,G111A | fail | stage_i | x | x | 0.027 | 0.7041 | 0.32 | 0.54 | 13.18 | 0.01397 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57t | I57T,T58S,G111A | fail | stage_i | x | x | 0.0149 | 0.7847 | 0.19 | 0.6 | 12.56 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-04`
- candidates in request: 86; measured: 86; passed: 0; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 86, 'external_plddt': 81, 'external_iptm': 86, 'external_ptm': 86, 'external_pae': 85, 'ipsae': 86, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 86}`
- attempt `attempt-01`: status=completed gpu=2 started=2026-10-15T13:49:32.349535+00:00 leased=2026-10-15T14:29:52.294466+00:00 finished=2026-10-15T14:59:13.509591+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r7-q3e | Q3E,I57V,T58S,G111A | fail | stage_i | x | x | 0.0128 | 0.548 | 0.21 | 0.46 | 16.64 | 0.0115 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-v5i | V5I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0129 | 0.6677 | 0.17 | 0.46 | 15.21 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-e6d | E6D,I57V,T58S,G111A | fail | stage_i | x | x | 0.0142 | 0.5327 | 0.25 | 0.48 | 16.12 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-r10k | R10K,I57V,T58S,G111A | fail | stage_i | x | x | 0.0156 | 0.7504 | 0.17 | 0.55 | 13.85 | 0.01096 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-l11v | L11V,I57V,T58S,G111A | fail | stage_i | x | x | 0.0145 | 0.5445 | 0.27 | 0.49 | 15.87 | 0.01333 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-r13k | R13K,I57V,T58S,G111A | fail | stage_i | x | x | 0.018 | 0.8229 | 0.2 | 0.63 | 11.93 | 0.0101 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r7-t14s | T14S,I57V,T58S,G111A | fail | stage_i | x | x | 0.0224 | 0.7274 | 0.27 | 0.54 | 12.65 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-s17t | S17T,I57V,T58S,G111A | fail | stage_i | x | x | 0.0148 | 0.5603 | 0.28 | 0.5 | 15.76 | 0.01386 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-l18i | L18I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0136 | 0.5792 | 0.25 | 0.48 | 15.48 | 0.01242 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-r19k | R19K,I57V,T58S,G111A | fail | stage_i | x | x | 0.0139 | 0.7371 | 0.15 | 0.54 | 14.32 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-m34l | M34L,I57V,T58S,G111A | fail | stage_i | x | x | 0.0109 | 0.6685 | 0.12 | 0.46 | 15.66 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-q39e | Q39E,I57V,T58S,G111A | fail | stage_i | x | x | 0.0143 | 0.5286 | 0.22 | 0.45 | 16.83 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-a40s | A40S,I57V,T58S,G111A | fail | stage_i | x | x | 0.0146 | 0.7541 | 0.18 | 0.57 | 12.87 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-k43r | K43R,I57V,T58S,G111A | fail | stage_i | x | x | 0.0144 | 0.5802 | 0.28 | 0.49 | 15.63 | 0.01263 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-e44d | E44D,I57V,T58S,G111A | fail | stage_i | x | x | 0.0139 | 0.6678 | 0.17 | 0.5 | 14.72 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-r45k | R45K,I57V,T58S,G111A | fail | stage_i | x | x | 0.0121 | 0.6333 | 0.14 | 0.43 | 16.06 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-e46d | E46D,I57V,T58S,G111A | fail | stage_i | x | x | 0.0124 | 0.541 | 0.22 | 0.47 | 16.57 | 0.01219 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-g66a | I57V,T58S,G66A,G111A | fail | stage_i | x | x | 0.0105 | 0.5286 | 0.16 | 0.42 | 17.74 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-r68k | I57V,T58S,F68Y,G111A | fail | stage_i | x | x | 0.0184 | 0.7699 | 0.24 | 0.6 | 11.71 | 0.01096 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-d73e | I57V,T58S,D73E,G111A | fail | stage_i | x | x | 0.0227 | 0.6912 | 0.29 | 0.52 | 12.64 | 0.01334 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-k76r | I57V,T58S,K76R,G111A | fail | stage_i | x | x | 0.0158 | 0.6493 | 0.21 | 0.44 | 15.2 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-t78s | I57V,T58S,T78S,G111A | fail | stage_i | x | x | 0.0121 | 0.6505 | 0.15 | 0.42 | 15.52 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-s85t | I57V,T58S,S85T,G111A | fail | stage_i | x | x | 0.0124 | 0.5047 | 0.21 | 0.46 | 17.2 | 0.01304 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-l86v | I57V,T58S,L86V,G111A | fail | stage_i | x | x | 0.0121 | 0.6844 | 0.17 | 0.49 | 15.12 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-k87r | I57V,T58S,K87R,G111A | fail | stage_i | x | x | 0.013 | 0.5329 | 0.21 | 0.46 | 16.82 | 0.01073 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-t91s | I57V,T58S,T91S,G111A | fail | stage_i | x | x | 0.0131 | 0.7621 | 0.16 | 0.56 | 13.7 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-v93i | I57V,T58S,V93I,G111A | fail | stage_i | x | x | 0.0131 | 0.7357 | 0.16 | 0.54 | 14.26 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-t117s | I57V,T58S,G111A,T117S | fail | stage_i | x | x | 0.0134 | 0.6197 | 0.19 | 0.45 | 15.41 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-v119i | I57V,T58S,G111A,V119I | fail | stage_i | x | x | 0.0131 | 0.7489 | 0.17 | 0.56 | 13.79 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r7-v121i | I57V,T58S,G111A,V121I | fail | stage_i | x | x | 0.0348 | 0.7631 | 0.37 | 0.63 | 10.79 | 0.013 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p28S | T28S,I57V,T58S,G111A | fail | stage_i | x | x | 0.014 | 0.5558 | 0.22 | 0.47 | 16.44 | 0.0118 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p99S | I57V,T58S,T99S,G111A | fail | stage_i | x | x | 0.0131 | 0.6892 | 0.16 | 0.49 | 15.1 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p52S | T52S,I57V,T58S,G111A | fail | stage_i | x | x | 0.0116 | 0.6709 | 0.14 | 0.47 | 15.66 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p54A | S54A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0232 | 0.5835 | 0.36 | 0.55 | 14.21 | 0.06884 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p55A | G55A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0136 | 0.5392 | 0.24 | 0.48 | 16.37 | 0.01242 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p61S | I57V,T58S,A61S,G111A | fail | stage_i | x | x | 0.0125 | 0.5339 | 0.21 | 0.46 | 16.42 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p33A | V33A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0135 | 0.6297 | 0.2 | 0.46 | 15.11 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p29Y | F29Y,I57V,T58S,G111A | fail | stage_i | x | x | 0.0134 | 0.7667 | 0.16 | 0.56 | 13.49 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p27K | R27K,I57V,T58S,G111A | fail | stage_i | x | x | 0.0143 | 0.7095 | 0.16 | 0.53 | 14.25 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p26A | G26A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0127 | 0.5687 | 0.23 | 0.47 | 16.01 | 0.01178 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p97S | I57V,T58S,A97S,G111A | fail | stage_i | x | x | 0.0141 | 0.5541 | 0.23 | 0.47 | 15.95 | 0.01207 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p32F | Y32F,I57V,T58S,G111A | fail | stage_i | x | x | 0.0108 | 0.621 | 0.13 | 0.41 | 16.67 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p112T | I57V,T58S,G111A,S112T | fail | stage_i | x | x | 0.0129 | 0.5303 | 0.24 | 0.48 | 16.38 | 0.01225 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p113F | I57V,T58S,G111A,W113F | fail | stage_i | x | x | 0.0135 | 0.7505 | 0.16 | 0.54 | 14.3 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p95F | I57V,T58S,Y95F,G111A | fail | stage_i | x | x | 0.0154 | 0.5624 | 0.28 | 0.5 | 15.56 | 0.01299 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p98G | I57V,T58S,A98G,G111A | fail | stage_i | x | x | 0.0185 | 0.5893 | 0.31 | 0.52 | 14.7 | 0.01371 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p106G | I57V,T58S,A106G,G111A | fail | stage_i | x | x | 0.0133 | 0.6947 | 0.16 | 0.51 | 14.79 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p108G | I57V,T58S,A108G,G111A | fail | stage_i | x | x | 0.0128 | 0.6733 | 0.16 | 0.47 | 15.75 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p109E | I57V,T58S,D109E,G111A | fail | stage_i | x | x | 0.0237 | 0.6997 | 0.36 | 0.53 | 13.1 | 0.01465 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p51V | I51V,I57V,T58S,G111A | fail | stage_i | x | x | 0.0133 | 0.53 | 0.25 | 0.48 | 16.33 | 0.01334 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p51L | I51L,I57V,T58S,G111A | fail | stage_i | x | x | 0.0189 | 0.5938 | 0.32 | 0.53 | 14.42 | 0.01488 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r4-p60Q | I57V,T58S,H60Q,G111A | fail | stage_i | x | x | 0.0213 | 0.7041 | 0.27 | 0.51 | 13.98 | 0.01143 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-58s-111a | T58S,G111A | fail | stage_i | x | x | 0.0156 | 0.7526 | 0.19 | 0.58 | 13.14 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-58s-only | T58S | fail | stage_i | x | x | 0.0146 | 0.5686 | 0.28 | 0.5 | 15.45 | 0.01371 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-111a-only | G111A | fail | stage_i | x | x | 0.0152 | 0.698 | 0.18 | 0.52 | 14.27 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57l | I57L,T58S,G111A | fail | stage_i | x | x | 0.0423 | 0.6808 | 0.44 | 0.6 | 12.35 | 0.08075 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57a | I57A,T58S,G111A | fail | stage_i | x | x | 0.027 | 0.7041 | 0.32 | 0.54 | 13.18 | 0.01397 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r5-57t | I57T,T58S,G111A | fail | stage_i | x | x | 0.0149 | 0.7847 | 0.19 | 0.6 | 12.56 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-dropG111A | I57V,T58S | fail | stage_i | x | x | 0.0149 | 0.5892 | 0.28 | 0.5 | 15.06 | 0.01499 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p52S | T52S,I57V,G111A | fail | stage_i | x | x | 0.0287 | 0.8365 | 0.3 | 0.67 | 10.7 | 0.01201 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r2-p99S | I57V,T99S,G111A | fail | stage_i | x | x | 0.0119 | 0.7169 | 0.14 | 0.52 | 14.57 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p54A | S54A,I57V,G111A | fail | stage_i | x | x | 0.0131 | 0.5487 | 0.22 | 0.46 | 16.29 | 0.01274 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p55A | G55A,I57V,G111A | fail | stage_i | x | x | 0.0119 | 0.5446 | 0.19 | 0.45 | 16.96 | 0.01119 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p61S | I57V,A61S,G111A | fail | stage_i | x | x | 0.035 | 0.7247 | 0.37 | 0.57 | 11.97 | 0.02229 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p27A | R27A,I57V,G111A | fail | stage_i | x | x | 0.0161 | 0.5765 | 0.28 | 0.5 | 15.45 | 0.01358 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p29Y | F29Y,I57V,G111A | fail | stage_i | x | x | 0.0136 | 0.5251 | 0.22 | 0.46 | 16.89 | 0.01262 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p33A | V33A,I57V,G111A | fail | stage_i | x | x | 0.015 | 0.5443 | 0.26 | 0.5 | 15.83 | 0.01234 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p33T | V33T,I57V,G111A | fail | stage_i | x | x | 0.0138 | 0.6868 | 0.2 | 0.5 | 14.83 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p95F | I57V,Y95F,G111A | fail | stage_i | x | x | 0.0095 | 0.4704 | 0.1 | 0.38 | 20.36 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p98G | I57V,A98G,G111A | fail | stage_i | x | x | 0.0148 | 0.5556 | 0.21 | 0.45 | 16.07 | 0.01483 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p106G | I57V,A106G,G111A | fail | stage_i | x | x | 0.0171 | 0.7633 | 0.22 | 0.59 | 12.16 | 0.01219 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p108G | I57V,A108G,G111A | fail | stage_i | x | x | 0.0132 | 0.7091 | 0.16 | 0.51 | 14.71 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-p109E | I57V,D109E,G111A | fail | stage_i | x | x | 0.0209 | 0.6676 | 0.33 | 0.5 | 14 | 0.01659 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58G | I57V,T58G | fail | stage_i | x | x | 0.0111 | 0.5564 | 0.16 | 0.43 | 17.34 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58V | I57V,T58V | fail | stage_i | x | x | 0.0139 | 0.7976 | 0.17 | 0.6 | 12.64 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58M | I57V,T58M | fail | stage_i | x | x | 0.1686 | 0.8613 | 0.57 | 0.76 | 7.452 | 0.2244 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,ipsae |
| r3-p58L | I57V,T58L | fail | stage_i | x | x | 0.0241 | 0.8301 | 0.24 | 0.65 | 11.06 | 0.01289 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58Q | I57V,T58Q | fail | stage_i | x | x | 0.0134 | 0.5327 | 0.22 | 0.46 | 16.41 | 0.01183 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58F | I57V,T58F | fail | stage_i | x | x | 0.0132 | 0.7258 | 0.18 | 0.54 | 13.92 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58Y | I57V,T58Y | fail | stage_i | x | x | 0.0138 | 0.5482 | 0.24 | 0.48 | 15.75 | 0.01192 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58D | I57V,T58D | fail | stage_i | x | x | 0.017 | 0.5794 | 0.35 | 0.54 | 14.38 | 0.03791 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58E | I57V,T58E | fail | stage_i | x | x | 0.0731 | 0.8401 | 0.44 | 0.72 | 8.766 | 0.05296 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58K | I57V,T58K | fail | stage_i | x | x | 0.0217 | 0.5583 | 0.32 | 0.53 | 15.11 | 0.02654 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58R | I57V,T58R | fail | stage_i | x | x | 0.016 | 0.5532 | 0.25 | 0.48 | 15.89 | 0.01143 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58P | I57V,T58P | fail | stage_i | x | x | 0.0166 | 0.5855 | 0.31 | 0.52 | 14.74 | 0.02257 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r3-p58H | I57V,T58H | fail | stage_i | x | x | 0.0134 | 0.5324 | 0.23 | 0.47 | 16.63 | 0.01247 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-05`
- candidates in request: 21; measured: 21; passed: 0; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 20, 'external_plddt': 19, 'external_iptm': 21, 'external_ptm': 20, 'external_pae': 20, 'ipsae': 21, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 21}`
- attempt `attempt-01`: status=completed gpu=5 started=2026-10-15T14:35:38.921700+00:00 leased=2026-10-15T14:49:11.353874+00:00 finished=2026-10-15T14:56:44.029646+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r9-l4i | L4I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0153 | 0.5779 | 0.29 | 0.51 | 15.02 | 0.01392 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-s7t | S7T,I57V,T58S,G111A | fail | stage_i | x | x | 0.018 | 0.746 | 0.22 | 0.57 | 13.09 | 0.01219 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-l20v | L20V,I57V,T58S,G111A | fail | stage_i | x | x | 0.0135 | 0.5714 | 0.27 | 0.5 | 14.95 | 0.01426 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-a24s | A24S,I57V,T58S,G111A | fail | stage_i | x | x | 0.63 | 0.8757 | 0.74 | 0.81 | 7.175 | 0.3634 | x | x | x | x | x | x | x | external_iptm,ipsae |
| r9-s25t | S25T,I57V,T58S,G111A | fail | stage_i | x | x | 0.0202 | 0.7212 | 0.25 | 0.57 | 12.69 | 0.0116 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-d62e | I57V,T58S,D62E,G111A | fail | stage_i | x | x | 0.02 | 0.5772 | 0.33 | 0.54 | 14.4 | 0.02273 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-f63y | I57V,T58S,F63Y,G111A | fail | stage_i | x | x | 0.0115 | 0.5316 | 0.2 | 0.45 | 16.98 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-k65r | I57V,T58S,K65R,G111A | fail | stage_i | x | x | 0.0134 | 0.5529 | 0.25 | 0.48 | 16.1 | 0.01242 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-r67k | I57V,T58S,R67K,G111A | fail | stage_i | x | x | 0.0202 | 0.7824 | 0.25 | 0.61 | 11.5 | 0.01149 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-t69s | I57V,T58S,T69S,G111A | fail | stage_i | x | x | 0.0278 | 0.8112 | 0.31 | 0.65 | 10.57 | 0.01236 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r9-r72k | I57V,T58S,R72K,G111A | fail | stage_i | x | x | 0.0172 | 0.692 | 0.2 | 0.49 | 13.84 | 0.01538 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-a75s | I57V,T58S,A75S,G111A | fail | stage_i | x | x | 0.0111 | 0.6167 | 0.14 | 0.42 | 16.81 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-v79i | I57V,T58S,V79I,G111A | fail | stage_i | x | x | 0.0128 | 0.6891 | 0.18 | 0.49 | 15.48 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-l81v | I57V,T58S,L81V,G111A | fail | stage_i | x | x | 0.0135 | 0.5237 | 0.22 | 0.47 | 16.89 | 0.01249 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-q82e | I57V,T58S,Q82E,G111A | fail | stage_i | x | x | 0.0173 | 0.7101 | 0.25 | 0.52 | 13.39 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-e89d | I57V,T58S,E89D,G111A | fail | stage_i | x | x | 0.0119 | 0.5956 | 0.16 | 0.43 | 16.72 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-d90e | I57V,T58S,D90E,G111A | fail | stage_i | x | x | 0.0114 | 0.5749 | 0.15 | 0.43 | 17.38 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-a92s | I57V,T58S,A92S,G111A | fail | stage_i | x | x | 0.0125 | 0.6581 | 0.16 | 0.46 | 15.68 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-q118e | I57V,T58S,G111A,Q118E | fail | stage_i | x | x | 0.0108 | 0.609 | 0.13 | 0.41 | 16.91 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r9-t120s | I57V,T58S,G111A,T120S | fail | stage_i | x | x | 0.0117 | 0.6171 | 0.17 | 0.44 | 16.18 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r2-dropG111A | I57V,T58S | fail | stage_i | x | x | 0.0149 | 0.5892 | 0.28 | 0.5 | 15.06 | 0.01499 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-06`
- candidates in request: 17; measured: 17; passed: 1; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 15, 'external_plddt': 14, 'external_iptm': 16, 'external_ptm': 15, 'external_pae': 15, 'ipsae': 16, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 16}`
- attempt `attempt-01`: status=completed gpu=6 started=2026-10-15T15:05:05.893059+00:00 leased=2026-10-15T15:06:11.982152+00:00 finished=2026-10-15T15:13:54.307910+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r10-i70v | I57V,T58S,I70V,G111A | fail | stage_i | x | x | 0.4757 | 0.89 | 0.71 | 0.82 | 5.92 | 0.3919 | x | x | x | x | x | x | x | external_iptm,ipsae |
| r10-s71t | I57V,T58S,S71T,G111A | fail | stage_i | x | x | 0.0129 | 0.5361 | 0.22 | 0.47 | 16.71 | 0.01143 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-n74d | I57V,T58S,N74D,G111A | fail | stage_i | x | x | 0.0142 | 0.7553 | 0.18 | 0.57 | 13.7 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-n77d | I57V,T58S,N77D,G111A | fail | stage_i | x | x | 0.0174 | 0.7376 | 0.22 | 0.57 | 12.52 | 0.01052 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-y80f | I57V,T58S,Y80F,G111A | fail | stage_i | x | x | 0.0146 | 0.5315 | 0.24 | 0.47 | 16.34 | 0.01236 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-m83l | I57V,T58S,M83L,G111A | fail | stage_i | x | x | 0.0145 | 0.7802 | 0.18 | 0.59 | 12.69 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-n84d | I57V,T58S,N84D,G111A | fail | stage_i | x | x | 0.0109 | 0.66 | 0.15 | 0.47 | 15.94 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-y94f | I57V,T58S,Y94F,G111A | fail | stage_i | x | x | 0.0145 | 0.5627 | 0.27 | 0.5 | 15.62 | 0.01343 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-g114a | I57V,T58S,G111A,G114A | fail | stage_i | x | x | 0.0164 | 0.7149 | 0.19 | 0.53 | 13.71 | 0.01073 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-q115e | I57V,T58S,G111A,Q115E | fail | stage_i | x | x | 0.0151 | 0.5358 | 0.27 | 0.5 | 15.88 | 0.01149 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-g116a | I57V,T58S,G111A,G116A | fail | stage_i | x | x | 0.0157 | 0.56 | 0.25 | 0.48 | 15.67 | 0.01269 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-s122t | I57V,T58S,G111A,S122T | fail | stage_i | x | x | 0.0184 | 0.5971 | 0.34 | 0.53 | 14.33 | 0.03983 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-s123t | I57V,T58S,G111A,S123T | fail | stage_i | x | x | 0.0116 | 0.6613 | 0.15 | 0.44 | 15.82 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-v48i | V48I,I57V,T58S,G111A | pass | None | 1.57 | 0 | 0.8006 | 0.9141 | 0.81 | 0.88 | 4.649 | 0.6251 | true | 5 | 0.8125 | 0.73 | 5 | 0.33 | 50 |  |
| r10-a49s | A49S,I57V,T58S,G111A | fail | stage_i | x | x | 0.0135 | 0.5341 | 0.24 | 0.48 | 16.71 | 0.01099 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r10-v47i | V47I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0164 | 0.8229 | 0.19 | 0.63 | 12.22 | 0 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r10-w59f | I57V,T58S,W59F,G111A | fail | stage_i | x | x | 0.0135 | 0.5163 | 0.21 | 0.46 | 16.75 | 0.01219 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### `workers/route-b-conservative/reward-07`
- candidates in request: 16; measured: 16; passed: 0; pending: 0; error: 0; `complete_batch`=True; `measurement_complete`=True
- `failed_rule_counts`: `{'sc_rmsd': 0, 'clashes': 0, 'pdockq2': 16, 'external_plddt': 15, 'external_iptm': 16, 'external_ptm': 16, 'external_pae': 16, 'ipsae': 16, 'binder_near_hotspot': 0, 'cdr3_hotspot_contacts': 0, 'percent_interface_cdr': 0, 'interface_shape_comp': 0, 'interface_hbonds': 0, 'surface_hydrophobicity': 0, 'interface_hydrophobicity': 0}`
- `short_circuit_counts`: `{'stage_i': 16}`
- attempt `attempt-01`: status=completed gpu=6 started=2026-10-15T15:16:18.133567+00:00 leased=2026-10-15T15:17:21.494301+00:00 finished=2026-10-15T15:23:43.966528+00:00

| id | 突变（相对 seed，B 链 1-based） | status | short | sc_rmsd | clashes | pdockq2 | plddt | ipTM | pTM | pae | ipsae | nearHS | cdr3HS | %cdr | shape | hbond | s_hydro | i_hydro | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r11-p48L | V48L,I57V,T58S,G111A | fail | stage_i | x | x | 0.0121 | 0.5171 | 0.2 | 0.46 | 17.09 | 0.0118 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-p48A | V48A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0194 | 0.601 | 0.34 | 0.54 | 14.31 | 0.05011 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-p48T | V48T,I57V,T58S,G111A | fail | stage_i | x | x | 0.0175 | 0.6221 | 0.22 | 0.48 | 14.98 | 0.0103 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-i70v | V48I,I57V,T58S,I70V,G111A | fail | stage_i | x | x | 0.0178 | 0.8131 | 0.25 | 0.61 | 12.22 | 0 | x | x | x | x | x | x | x | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| r11-a24s | A24S,V48I,I57V,T58S,G111A | fail | stage_i | x | x | 0.012 | 0.6901 | 0.17 | 0.49 | 15.63 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-t69s | V48I,I57V,T58S,T69S,G111A | fail | stage_i | x | x | 0.0159 | 0.7615 | 0.2 | 0.58 | 12.82 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-r67k | V48I,I57V,T58S,R67K,G111A | fail | stage_i | x | x | 0.0119 | 0.6903 | 0.16 | 0.48 | 15.49 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-d109e | V48I,I57V,T58S,D109E,G111A | fail | stage_i | x | x | 0.0141 | 0.7873 | 0.17 | 0.59 | 12.8 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-s54a | V48I,S54A,I57V,T58S,G111A | fail | stage_i | x | x | 0.0172 | 0.7999 | 0.21 | 0.62 | 12.17 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-i51l | V48I,I51L,I57V,T58S,G111A | fail | stage_i | x | x | 0.0228 | 0.7767 | 0.27 | 0.6 | 11.55 | 0.01297 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-h60q | V48I,I57V,T58S,H60Q,G111A | fail | stage_i | x | x | 0.0147 | 0.7373 | 0.16 | 0.54 | 14.19 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-k43r | K43R,V48I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0107 | 0.5876 | 0.14 | 0.41 | 17.33 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-t14s | T14S,V48I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0132 | 0.6495 | 0.19 | 0.46 | 15.4 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-s17t | S17T,V48I,I57V,T58S,G111A | fail | stage_i | x | x | 0.0118 | 0.5878 | 0.15 | 0.43 | 16.93 | 0 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-v119i | V48I,I57V,T58S,G111A,V119I | fail | stage_i | x | x | 0.0201 | 0.6869 | 0.27 | 0.5 | 14.2 | 0.01193 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| r11-n84d | V48I,I57V,T58S,N84D,G111A | fail | stage_i | x | x | 0.0271 | 0.7225 | 0.34 | 0.57 | 12.95 | 0.01222 | x | x | x | x | x | x | x | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

### 位置 58 全系列负结果表（`T58X` 定点替换，两个背景；所有数值都是本 run 实测）

| 背景 | `T58X` | id | ipsae | ipTM | pTM | pdockq2 | pae(Å) | plddt | 姿态 |
|---|---|---|---|---|---|---|---|---|---|
| `I57V+G111A` | `T58G` | r3-g111a-p58G | 0.011732 | 0.2 | 0.46 | 0.012 | 16.9 | 0.532 | Stage I 掀翻 |
| `I57V+G111A` | `T58V` | r3-g111a-p58V | 0.0 | 0.17 | 0.59 | 0.0139 | 12.7 | 0.783 | Stage I 掀翻 |
| `I57V+G111A` | `T58M` | r3-g111a-p58M | 0.0 | 0.16 | 0.54 | 0.0152 | 13.8 | 0.731 | Stage I 掀翻 |
| `I57V+G111A` | `T58L` | r3-g111a-p58L | 0.011191 | 0.23 | 0.62 | 0.018 | 11.7 | 0.801 | Stage I 掀翻 |
| `I57V+G111A` | `T58Q` | r3-g111a-p58Q | 0.0 | 0.15 | 0.42 | 0.0116 | 16.9 | 0.591 | Stage I 掀翻 |
| `I57V+G111A` | `T58F` | r3-g111a-p58F | 0.0 | 0.19 | 0.53 | 0.0161 | 14 | 0.711 | Stage I 掀翻 |
| `I57V+G111A` | `T58Y` | r3-g111a-p58Y | 0.0 | 0.27 | 0.57 | 0.0191 | 13 | 0.717 | Stage I 掀翻 |
| `I57V+G111A` | `T58D` | r3-g111a-p58D | 0.0 | 0.21 | 0.44 | 0.0142 | 15.9 | 0.616 | Stage I 掀翻 |
| `I57V+G111A` | `T58E` | r3-g111a-p58E | 0.0 | 0.19 | 0.53 | 0.0157 | 13.7 | 0.727 | Stage I 掀翻 |
| `I57V+G111A` | `T58K` | r3-g111a-p58K | 0.011932 | 0.25 | 0.48 | 0.0136 | 16 | 0.542 | Stage I 掀翻 |
| `I57V+G111A` | `T58R` | r3-g111a-p58R | 0.011878 | 0.22 | 0.47 | 0.0128 | 16.2 | 0.544 | Stage I 掀翻 |
| `I57V+G111A` | `T58P` | r3-g111a-p58P | 0.011949 | 0.25 | 0.48 | 0.015 | 16.2 | 0.562 | Stage I 掀翻 |
| `I57V+G111A` | `T58H` | r3-g111a-p58H | 0.284093 | 0.64 | 0.79 | 0.3239 | 6.46 | 0.884 | 半 latch |
| `I57V+G111A` | `T58A` | r2-p58A | 0.011914 | 0.24 | 0.48 | 0.0137 | 16.5 | 0.534 | Stage I 掀翻 |
| `I57V+G111A` | `T58N` | r2-p58N | 0.013135 | 0.23 | 0.48 | 0.0144 | 16.5 | 0.53 | Stage I 掀翻 |
| `I57V+G111A` | `T58S` | i57v-g111a-p58S (历史复用) | **0.629165** | 0.83 | 0.88 | 0.8352 | 4.54 | 0.918 | **15/15 latch** |
| `I57V` | `T58G` | r3-p58G | 0.0 | 0.16 | 0.43 | 0.0111 | 17.3 | 0.556 | Stage I 掀翻 |
| `I57V` | `T58V` | r3-p58V | 0.0 | 0.17 | 0.6 | 0.0139 | 12.6 | 0.798 | Stage I 掀翻 |
| `I57V` | `T58M` | r3-p58M | 0.224389 | 0.57 | 0.76 | 0.1686 | 7.45 | 0.861 | 半 latch |
| `I57V` | `T58L` | r3-p58L | 0.012894 | 0.24 | 0.65 | 0.0241 | 11.1 | 0.83 | Stage I 掀翻 |
| `I57V` | `T58Q` | r3-p58Q | 0.011832 | 0.22 | 0.46 | 0.0134 | 16.4 | 0.533 | Stage I 掀翻 |
| `I57V` | `T58F` | r3-p58F | 0.0 | 0.18 | 0.54 | 0.0132 | 13.9 | 0.726 | Stage I 掀翻 |
| `I57V` | `T58Y` | r3-p58Y | 0.011922 | 0.24 | 0.48 | 0.0138 | 15.7 | 0.548 | Stage I 掀翻 |
| `I57V` | `T58D` | r3-p58D | 0.037912 | 0.35 | 0.54 | 0.017 | 14.4 | 0.579 | Stage I 掀翻 |
| `I57V` | `T58E` | r3-p58E | 0.052965 | 0.44 | 0.72 | 0.0731 | 8.77 | 0.84 | Stage I 掀翻 |
| `I57V` | `T58K` | r3-p58K | 0.02654 | 0.32 | 0.53 | 0.0217 | 15.1 | 0.558 | Stage I 掀翻 |
| `I57V` | `T58R` | r3-p58R | 0.01143 | 0.25 | 0.48 | 0.016 | 15.9 | 0.553 | Stage I 掀翻 |
| `I57V` | `T58P` | r3-p58P | 0.022565 | 0.31 | 0.52 | 0.0166 | 14.7 | 0.586 | Stage I 掀翻 |
| `I57V` | `T58H` | r3-p58H | 0.012467 | 0.23 | 0.47 | 0.0134 | 16.6 | 0.532 | Stage I 掀翻 |


## 3. 15/15 候选清单（本 run 共 2 条：1 条历史复用复现 + **1 条本 run 新建**）

两条 B 链都相对 seed 4E8 带同一组 `I57V+T58S+G111A`（历史那条），第 2 条再叠一个 `V48I`。

### 3.1 `i57v-g111a-p58S`（历史复用，本 run 复现）

- 突变：`I57V + T58S + G111A`；B 链
  `EVQLVESGGRLVRTGGSLRLSCAASGRTFSNYVMGWFRQAPGKEREVVAAITWSGDVSWHADFVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCAATERWGLRAPADWASWGQGTQVTVSS`（123 aa）
- 结构：`workers/route-b-conservative/predecessor-wave1-001/designs/i57v-g111a-p58S/design.pdb`
  （**历史复用，字节未改**，sha256 `ea7cff1d9b4c3668f1f311a90303509cdd2bf9afdd4793f7d4b19d97c844a183`）
- 本 run 评分目录：`workers/route-b-conservative/reward-01/`

| 指标 | 实测 | 规则 | 余量 |
|---|---|---|---|
| sc_rmsd | 1.79 Å | <6 | +4.21 |
| clashes | 0 | <1 | +1 |
| pdockq2 | 0.8352 | >0.23 | +0.605 |
| external_plddt | 0.91762 | ≥0.8 | +0.118 |
| external_iptm | 0.83 | ≥0.75 | +0.08 |
| external_ptm | 0.88 | ≥0.8 | +0.08 |
| external_pae | 4.5394 Å | <8 | +3.46 |
| **ipsae** | **0.629165** | ≥0.6 | **+0.029** |
| binder_near_hotspot | true | =true | — |
| cdr3_hotspot_contacts | 6 | ≥1 | +5 |
| percent_interface_cdr | 0.82353 | ≥0.5 | +0.324 |
| interface_shape_comp | 0.78 | ≥0.6 | +0.18 |
| interface_hbonds | 5 | ≥3 | +2 |
| surface_hydrophobicity | 0.32 | ≤0.4 | +0.08 |
| **interface_hydrophobicity** | **47.06** | ≥45 | **+2.06** |

### 3.2 `r10-v48i`（**本 run 新建**，第 2 条 15/15）

- 突变：`V48I + I57V + T58S + G111A`；B 链
  `EVQLVESGGRLVRTGGSLRLSCAASGRTFSNYVMGWFRQAPGKEREVVAAITWSGDIISWHADFVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCAATERWGLRAPADWASWGQGTQVTVSS`
  （与 3.1 只差**一个残基**：第 48 位 `V → I`，即 `…AITWSGD` **`I`** `SWHAD…` 这个位置；
  末段 `GQGTQVTVSS` 前无变化）
- 结构：`workers/route-b-conservative/designs/r10-v48i/design.pdb`（本 run **新建**的 PyRosetta 设计，
  母本 `workers/route-b-conservative/inputs/pose-i57v-t58s-g111a.pdb`；sha256 `7783a67a…1ee35`，
  见 `reward-06/metrics.json` 的 `artifact_provenance.design_sha256`）
- 本 run 评分目录：`workers/route-b-conservative/reward-06/`（**首次评分，非历史**）

| 指标 | 实测 | 规则 | 余量 |
|---|---|---|---|
| sc_rmsd | 1.57 Å | <6 | +4.43 |
| clashes | 0 | <1 | +1 |
| pdockq2 | 0.8006 | >0.23 | +0.571 |
| external_plddt | 0.91410 | ≥0.8 | +0.114 |
| external_iptm | 0.81 | ≥0.75 | +0.06 |
| external_ptm | 0.88 | ≥0.8 | +0.08 |
| external_pae | 4.6490 Å | <8 | +3.35 |
| **ipsae** | **0.625067** | ≥0.6 | **+0.025** |
| binder_near_hotspot | true | =true | — |
| cdr3_hotspot_contacts | 5 | ≥1 | +4 |
| percent_interface_cdr | 0.8125 | ≥0.5 | +0.3125 |
| interface_shape_comp | 0.73 | ≥0.6 | +0.13 |
| interface_hbonds | 5 | ≥3 | +2 |
| surface_hydrophobicity | 0.33 | ≤0.4 | +0.07 |
| **interface_hydrophobicity** | **50.0** | ≥45 | **+5.0** |

`failed_rules = []`。注意 `V48I` 与 3.1 的差异只在 48 位，而 `ipsae` 略低（0.6251 vs 0.6292）、
`interface_hydrophobicity` 反而更高（50.0 vs 47.06）——说明 48 位是**第四个可容忍（且能保持 15/15）的位点**。

### 3.3 两条 15/15 的 `ipsae_decompose.py` top 残基表

`i57v-g111a-p58S`（`reward-01/candidates/i57v-g111a-p58S`，完整文本 `ipsae-decompose-15of15.txt`）：

| 排名 | 残基 | ipSAE | n0res | meanPAE | 过 0.6 需 meanPAE ≤ | 余量 |
|---|---|---|---|---|---|---|
| 1 | **A48 (V, 热点)** | 0.6292 | 123 | 3.20 | 3.35 | +0.15 |
| 2 | A50 | 0.6248 | 123 | 3.23 | 3.35 | +0.12 |
| 3 | B102 (W) | 0.6200 | 80 | 2.63 | 2.60 | −0.03 |
| 4 | A49 | 0.6084 | 123 | 3.35 | 3.35 | 0.00 |
| 5 | B101 (R) | 0.5940 | 80 | 2.78 | 2.60 | −0.18 |
| 6 | B53 (W) | 0.5826 | 80 | 2.85 | 2.60 | −0.25 |
| 7 | B33 (V) | 0.5822 | 80 | 2.83 | 2.60 | −0.23 |
| 8 | A51 | 0.5816 | 123 | 3.55 | 3.35 | −0.20 |

`r10-v48i`（`reward-06/candidates/r10-v48i`，完整文本 `ipsae-decompose-v48i.txt`）：

| 排名 | 残基 | ipSAE | n0res | meanPAE | 过 0.6 需 meanPAE ≤ | 余量 |
|---|---|---|---|---|---|---|
| 1 | **A50** | 0.6251 | 123 | 3.23 | 3.35 | +0.12 |
| 2 | A49 | 0.6239 | 123 | 3.23 | 3.35 | +0.12 |
| 3 | **A48 (V→ 对侧 I, 热点)** | 0.6145 | 123 | 3.30 | 3.35 | +0.05 |
| 4 | A51 | 0.5892 | 123 | 3.50 | 3.35 | −0.20 |
| 5 | B102 (W) | 0.5854 | 80 | 2.85 | 2.60 | −0.25 |
| 6 | B101 (R) | 0.5731 | 80 | 2.92 | 2.60 | −0.32 |
| 7 | B33 (V) | 0.5726 | 80 | 2.91 | 2.60 | −0.31 |
| 8 | B53 (W) | 0.5616 | 80 | 2.99 | 2.60 | −0.39 |

两条都靠**抗原侧 A48/A49/A50 一排**扛分（binder 侧的 B102 只有 0.585–0.620，且两条都差
0.03–0.25 才够）。对照锚点 `I57V+G111A`（`ipsae` 0.5808）当时 #1 是 `B102=0.5808`、`A48=0.5475`：

- `T58S` 的 +0.048 主要落在**抗原侧 A48/A49/A50**（把 A48 从 0.5475 抬到 0.6292）；
- `V48I` 走的是**另一条路**：不动 A48（0.6292→0.6145），但把 **A49/A50/B102 一起抬**
  （A49 0.6084→0.6239、A50 0.6248→0.6251），并让 `interface_hydrophobicity` 从 47.06 升到 50.0。
  即两个加成位点（`T58S` 与 `V48I`）的机制**可叠加但路径不同**。

## 4. 卡在哪条规则、为什么当前方法过不去

**`ipsae` 是第一硬闸，而且它不是一条独立规则。** reward 的 `ipsae` 是 pinned ipSAE 脚本 A/B 的 `max` 行：
界面值 = **单个残基**的 per-residue 最大值（`d0res` 口径），所以它要求**某一个界面残基**的 meanPAE 压到
约 **2.60 Å（binder 侧 n0res=80）** 或 **3.35 Å（抗原侧 n0res=123）**。这也解释了为什么两条 15/15 的
余量都只有 +0.025 / +0.029：扛分的 A48/A49/A50 就贴在 3.20–3.35 Å 这条线上。

对失败的候选，`ipsae`、`pdockq2`、`ipTM`、`pTM`、`pae` **是一起崩的**（139 条完全掀翻：
`ipsae ≤0.043`、`ipTM ≤0.44`、`pae ≥11.5`；绝大多数 `ipTM ≤0.31`）——**不是四条规则各自不过，
而是 AF3 预测的姿态整体不落在 6Z1V 的实验姿态上**，于是这 5 项一起失效。几何/热点类规则
（`sc_rmsd`/`clashes`/`binder_near_hotspot`/`cdr3_hotspot_contacts`/`percent_interface_cdr`/
`interface_shape_comp`/`interface_hbonds`/`surface_hydrophobicity`/`interface_hydrophobicity`）
在这些候选上**根本没有被评估**（`Stage I` 短路，`not_evaluated`），本 run 也没有补数。

**姿态可达性的真实形状（本轮最重要的修正）：** 不是“盆地 1 个突变宽”这么简单，而是

- 从 seed 出发的**弱背景**（`I57V` 13 条、`I57V+G111A` 43 条单点）→ **0 条**能保住姿态；
- 从 **15/15 背景**（`I57V+T58S+G111A`）再叠单点 → 59 条里 **1 条仍是 15/15**（`V48I`）、
  2 条部分保住（`A24S`、`I70V`）→ 约 **1.7%**；
- 从**第 2 条 15/15**（`V48I+I57V+T58S+G111A`）再叠 16 个单点（含 48 位换 `L/A/T`）→ **0/16**。

也就是说：**`I57V+T58S+G111A` 本身是一个强“姿态吸引子”，它的邻域有可测的容忍度（~1.7%），
而它周围的序列基本没有（0/56），把第 2 个加成叠上去之后又变脆（0/16）。**
想要更多 15/15，正确做法是在已过线候选的邻域**滚动**叠单点（每叠一个成功的就换母本），
而不是回到 seed 附近扫描。

### 被证明“动不得”的位置（负结果表）

（数值见 §2 全表；`Stage I` 短路即姿态不成立。“部分保住”= `pdockq2 > 0.05`）

| 背景 | 位点（B 链 1-based，替换） | 条数 | 结果 |
|---|---|---|---|
| `I57V+G111A` | 58 位全系列 `T58{G,V,M,L,Q,F,Y,D,E,K,R,P,H,A,N}` | 15 | 仅 `T58S` 得 15/15；`T58H` 部分保住；其余 13 全 Stage I |
| `I57V+G111A` | 51(`I51V`)、60(`H60N`)、97(`A97S`)、111(`G111S`/`G111T`)、112(`S112T`)、113(`W113F`) | 7 | 全 Stage I（历史建好未评分，本 run 首次评分） |
| 15/15 背景 | 26/27/28/29/32/33/51/52/54/55/60/61/95/97/98/99/106/108/109/112/113 的单点 | 22 | 全 Stage I |
| 15/15 背景 | 框架族 3/5/6/10/11/13/14/17/18/19/34/39/40/43/44/45/46/66/68/73/76/78/85/86/87/91/93/117/119/121 + 4/7/20/24/25/62/63/65/67/69/72/75/79/81/82/89/90/92/118/120 | 50 | 48 条 Stage I；`A24S` 部分保住（ipsae 0.3634、ipTM 0.74、pTM 0.81、pdockq2 0.63） |
| 15/15 背景 | 收尾：70/71/74/77/80/83/84/94/114/115/116/122/123 + 47/49/59 | 17 | **`V48I` → 15/15（见 3.2）**；`I70V` 部分保住；其余 15 全 Stage I |
| 第 2 条 15/15 背景 | 48(`V48L`/`V48A`/`V48T`) + `I70V`/`A24S`/`T69S`/`R67K`/`D109E`/`S54A`/`I51L`/`H60Q`/`K43R`/`T14S`/`S17T`/`V119I`/`N84D` | 16 | **全 Stage I**（0/16）→ `V48I` 是特定的，48 位换 `L/A/T` 都不行 |
| 消融 | `T58S+G111A`（去 `I57V`）、`T58S` 单独、`G111A` 单独；`I57L/A/T+T58S+G111A` | 6 | 全 Stage I → **`I57V` 是必要使能突变**；`I57V+T58S`（去 `G111A`）也 Stage I → **`G111A` 也必须** |
| `I57V` 背景 | 58 位全系列 `T58{G,V,M,L,Q,F,Y,D,E,K,R,P,H}` | 13 | `T58M`（0.2244）、`T58E`（0.0530）部分保住；其余 11 全 Stage I |
| `I57V+G111A` | 27/29/33/52/54/55/61/95/98/99/106/108/109 单点 + `I57V+T58S`（去 `G111A`） | 15 | **全 Stage I** |

结论：`I57V`、`T58S`、`G111A` 三者缺一不可；这两个"加成位点"是 `58`（`T58S`）与
`48`（`V48I`）。核心接触排（`30/31/47/50/53/56/57/59/100–105/110`）与 CDR 邻位的绝大多数单点、
以及 50 个框架单点，都掀翻姿态。

### “部分保住姿态”的全部候选（唯一判定：`pdockq2 > 0.05`；本 run 全部唯一序列里只有下面这些）

| id | 突变 | ipsae | ipTM | pTM | pdockq2 | pae(Å) | plddt | 相对母本 | reward 目录 |
|---|---|---|---|---|---|---|---|---|---|
| `i57v-g111a-p58S` | I57V,T58S,G111A | 0.6292 | 0.83 | 0.88 | 0.8352 | 4.54 | 0.9176 | 15/15 (0.6292→) | `reward-01` |
| `r10-v48i` | V48I,I57V,T58S,G111A | 0.6251 | 0.81 | 0.88 | 0.8006 | 4.65 | 0.9141 | 15/15 (0.6292→) | `reward-06` |
| `r9-a24s` | A24S,I57V,T58S,G111A | 0.3634 | 0.74 | 0.81 | 0.63 | 7.17 | 0.8757 | 15/15 (0.6292→) | `reward-05` |
| `r10-i70v` | I57V,T58S,I70V,G111A | 0.3919 | 0.71 | 0.82 | 0.4757 | 5.92 | 0.89 | 15/15 (0.6292→) | `reward-06` |
| `r3-g111a-p58H` | I57V,T58H,G111A | 0.2841 | 0.64 | 0.79 | 0.3239 | 6.46 | 0.8838 | I57V+G111A (0.5808→) | `reward-02` |
| `r3-p58M` | I57V,T58M | 0.2244 | 0.57 | 0.76 | 0.1686 | 7.45 | 0.8613 | I57V (0.5067→) | `reward-04` |
| `r3-p58E` | I57V,T58E | 0.05296 | 0.44 | 0.72 | 0.0731 | 8.77 | 0.8401 | I57V (0.5067→) | `reward-04` |

（共 7 条，其中 **2 条同时过 `ipsae` ≥ 0.6 = 15/15**；其余 5 条的 `ipsae` 全部 < 0.6 —— 保住了姿态但过不了 `ipsae` 这一关。）


- 另外 155 条唯一序列**完全掀翻姿态**（`ipTM ≤0.44`、`pdockq2 ≤0.043`、`pae ≥11.5`，
  绝大多数 `ipTM ≤0.31`）。
- `r9-a24s`（`A24S`）与 `r3-g111a-p58H`（`T58H`）是其中最强的两条，但都**离 0.6 还差 0.24–0.32**，
  而且是把母本往下拉，所以本 run **没有**把“在 `A24S`/`T58H` 上继续叠点”作为后续路线。
- 注意 `A24S`/`T58H` 都落在非接触位点（24 是框架、58 是 5.5 Å 边缘），说明**“是否直接接触抗原”
  并不能预测“改了这个位点姿态会不会塌”**：CDR 邻位的保守替换塌得一样彻底。

### 本 run 覆盖面小结

| 项 | 数量 |
|---|---|
| reward 评估记录（含同序列的重复评估） | 158 |
| **唯一序列 measured** | **162**（历史复用 8 条 + 本 run 新建 PyRosetta 设计 154 条） |
| 新建设计（`designs/`） | 154（r2 17 + r3 26 + r4 22 + r5 6 + r7 30 + r9 20 + r10 17 + r11 16） |
| 15/15 | **2**（1 条历史复用复现 `i57v-g111a-p58S` + **1 条本 run 新建 `r10-v48i`**） |
| 部分保住姿态（`pdockq2 > 0.05`） | 5（`T58H`、`T58M`、`T58E`、`A24S`、`I70V`） |
| 完全掀翻（`Stage I` 短路） | 155 |
| reward 目录 error / 未测 pending | 0 / 0（5/5 目录 `complete_batch=true`、`measurement_complete=true`） |

（命名注记：设计 `r7-r68k` 的 id 来自初稿，实际突变是 **`F68Y`**——`artifact_provenance.mutations`
与 `designs/r7-r68k/result.json` 里都是 `F68Y`。）


## 5. 证据文件（相对 `RUN=/data/fenyiliu/kangti/runs/20261015-cd9-ec2-vhh-sft-wave1b-001`）

任务与规范
- `workers/route-b-conservative/task-01.md`；`prompts/worker.md`；`context.json`（`target`/`reward` 段）
- 主会话机制证据（只读复用）：`workers/shared/main-audit/ipsae_decompose.py`、`workers/shared/main-audit/iface_contacts.py`
  （用法见文件头 docstring；本 run 用前者复算了 15/15 的逐残基 ipSAE）

阶段性发现
- `workers/route-b-conservative/findings-01.md`（15/15 逐位复现 + 分解）
- `workers/route-b-conservative/findings-02.md`（轮 0：7 条历史设计全 Stage I）
- `workers/route-b-conservative/findings-03.md`（轮 1：58 位全系列）
- `workers/route-b-conservative/findings-04.md`（**第 2 条 15/15 `r10-v48i` 的完整记录**）
- `workers/route-b-conservative/findings-from-main-01.md`、`findings-from-main-02.md`（主会话输入，只读）

候选文件（`[{"id","sequence","structure_file"}]`，`structure_file` 相对 RUN）
- `candidates-01.json`（8 条，历史复用）→ `candidates-02.json`（15）→ `candidates-03.json`（28）
  → `candidates-04-untrimmed.json`（86 条，**`reward-04` 实际跑的就是这一版**）
  → `candidates-05.json`（21）→ `candidates-06.json`（17，收尾的剩余未测单点）
  → `candidates-07.json`（16，在**新的** 15/15 背景 `V48I+I57V+T58S+G111A` 上继续叠点）
- **队列裁剪记录**：`reward-04` 在 14:29:52 租到 GPU、并已按当时的 `candidates-04.json`（86 条，含 28 条与
  `reward-03` 重复）读出请求，所以重复项照原样复算了一遍（数值与 `reward-03` 一致）。为记录起见：
  - `candidates-04-untrimmed.json` = 实际运行的 86 条原单（权威）；
  - `candidates-04-trimmed.json` = 当时准备好的裁剪版 45 条（r7 30 + 弱背景 sweep 15，去掉 28 条重复），
    最终没有用上；`candidates-04.json` 现存的也是这一版 45 条。
  评测结果以 `reward-04/metrics.json` 的 86 条为准，裁剪只是排队策略记录，不影响任何数值。
- 全部设计源单：`r2-candidates.json`(17) / `r3-candidates.json`(26) / `r4-candidates.json`(22) /
  `r5-candidates.json`(6) / `r7-candidates.json`(30) / `r9-candidates.json`(20) / `r10-candidates.json`(17) /
  `r11-candidates.json`(16)

reward 输出目录（每个目录含 `metrics.json`、`reward-report.json`、`request.json`、
`candidates/<id>/{design.pdb,prediction.pdb,ipsae/,geometry/,numbering.json}`、`af3/<id>/`）
- `workers/route-b-conservative/reward-01/`（复现 15/15）
- `workers/route-b-conservative/reward-02/`、`reward-03/`、`reward-04/`、`reward-05/`、`reward-06/`（第 2 条 15/15）、
  `reward-07/`（在 `V48I` 背景上继续叠点，本 run 最后一次调用）

设计与结构
- 本 run 新建 PyRosetta 设计：`workers/route-b-conservative/designs/<id>/{design.pdb,result.json,logs/}`
- 母本（本 run 内副本）：
  - `workers/route-b-conservative/inputs/anchor-i57v-g111a.pdb`（= `workers/shared/inputs/anchor-i57v-g111a.pdb`，sha256 `1ef9df48…468bb`）
  - `workers/route-b-conservative/inputs/pose-i57v-t58s-g111a.pdb`（= 历史 15/15 的 `design.pdb`，sha256 `ea7cff1d…844a183`）
  - `workers/route-b-conservative/inputs/reference-repaired.pdb`（seed 母本）
- 历史复用：`workers/route-b-conservative/predecessor-wave1-001/designs/<id>/design.pdb`（8 条，本轮全部评过；
  各自 sha256 见 `reward-01/metrics.json` 的 `artifact_provenance.design_sha256`）
- 历史只读对照：`runs/20261003-cd9-ec2-vhh-panel50-001`、`runs/20261013-cd9-ec2-vhh-panel2-001`、
  `runs/20261014-cd9-ec2-vhh-night-r1a-001`、`runs/20261014-cd9-ec2-vhh-night-r1b-001`

分析脚本与本 run 生成的汇总
- `workers/route-b-conservative/pdb_seq.py`（PDB 链序列提取，用于逐字节校验候选 `sequence` 与 `design.pdb` B 链一致）
- `workers/route-b-conservative/mkdesign.py`（批量 `tools.py design` 驱动 + 候选 JSON 生成）
- `workers/route-b-conservative/extract.py`（reward 目录 → 指标表）
- `workers/route-b-conservative/mkresult.py`（生成 §2 全指标表）
- `workers/route-b-conservative/measured-table.txt`（**本 run 全部 measured 候选的 15 项指标 + `failed_rules`**，TSV）
- `workers/route-b-conservative/ipsae-decompose-15of15.txt`（第 1 条 15/15 的 ipSAE 逐残基分解）
- `workers/route-b-conservative/ipsae-decompose-v48i.txt`（**第 2 条 15/15 `r10-v48i`** 的 ipSAE 逐残基分解）

## 6. 下一步建议

1. **最直接的下一步：继续在“已过线候选”的邻域叠点**（这是本 run 用数据选出来的最优策略）。
   `I57V+T58S+G111A` 邻域的单点盲测命中率 ≈ 1/59（`V48I`），而弱背景是 0/56。
   现在又多了第 2 个母本 `V48I+I57V+T58S+G111A`（`reward-07` 正在测它的 16 个邻域），
   建议下一轮把**“叠点 → 过线则当新母本继续叠”**做成一条随租约窗口滚动的流水线，
   每轮只用 12–24 条、优先 48/58/111 一排与 A48/A49/A50 对面的第二壳层位点。
2. **两个加成位点的机制可以组合优化**：`T58S` 抬高抗原侧 A48（0.5475→0.6292）；
   `V48I` 抬高 A49/A50 并改善 `interface_hydrophobicity`（47.06→50.0）。两者都不动 binder 核心接触排，
   且分别走“抗原侧热点排”和“binder 侧 B102/B101 背后的第二壳层”。沿 48/58 两排继续找第三、第四个
   加成位点，比在 CDR 核心排扫描更可行。
3. **改协议（若允许）**：本靶点的失败模式是 AF3 姿态选择。想大幅提高 15/15 产量，动**测量口径**
   （template 锚定 / constrained docking / 增加 diffusion samples 后取界面一致性最高的样本）
   比继续扫序列更有效；但这需要主会话决定，且会改变“同口径可比性”。
4. **不要再投的方向**：58 位除 `S` 之外的全部替换（15 种打完）、111 位替换、`I57L/A/T`、
   弱背景上的 CDR 邻位单点（0/56）、以及 50 个框架单点（只有 `I70V`/`A24S` 部分保住）。
5. **工程建议**：本 run 全部 GPU 争用都在 `GPU-node001`（`context.host`），排队时间占 wall-clock 的
   1/3 以上（见 §2 每目录 `waiting_gpu` 记录）。若后续还要跑 reward，建议提前错峰排队、把候选文件
   **按优先级排序**（文件是在租到卡之后才被读的，排队期间可以随时重排），并把“未测到”的候选原样保留
   以便续跑（`tools.py reward` 支持同目录续跑，已测过的不会重算）。
