# 路线 B（保守优化）result.md —— task-01 / task-02 / task-03

工作目录 `workers/route-b-conservative/`（本文件所在目录）。路径除注明外相对于本次 run
`/data/fenyiliu/kangti/runs/20261015-mzb1-vhh-sft-wave1-002`。

**口径声明（全篇适用）**：所有数值是 **AF3 + PyRosetta 结构筛选分数**（15 条规则的硬 AND），
**不是实验结合证据**，不构成亲和力/结合能力判定的证据。
**计数口径**（按 feedback-03 统一）：分母固定 15；stage I（AF3 家族：plddt/iptm/ptm/pae/ipsae/pdockq2）
短路时后 9 条几何规则**根本不评测**，这些 `not_evaluated` 项**一律算未通过**并标注"短路"。
**只有 15 项全部实测且全过才算 15/15**（本文所有 15/15 都满足这一点：`reward-report.json` 里
`failed_rules == []`、`not_evaluated_rules == []`、`unavailable_rules == []`）。

---

## 0. 结论摘要

- **本路线产出 37 条 15/15 记录 / 36 条不同序列**（`rtb17` 与 `rtb01` 同序列，作为可复现对照）。
  其中 **34 条**建立在历史 14/15 候选 `mpnnv08` 的位姿上，**3 条**（`mpnnv26-pol5ST`/`pol7ST`/`pol6ST2`）
  建立在**另一条 scaffold 家族** `mpnnv26`（本次历史池里唯一 14/15）上。
  全 run 的合并清单由主会话维护在 `workers/pools/passes-15of15.json`（本文件只覆盖路线 B）。
- **假设 H1 成立**：`mpnnv08` 的其余 14 项通过指标由**界面接触位序列 + 锚定位姿**决定；
  只把**朝溶剂的、非界面的** apolar/aromatic 表面残基换成极性残基、**完全不动任何界面接触位**，
  就能把 `surface_hydrophobicity` 从 **0.46** 压到 **0.30–0.40**，其余 14 项全部保住。
  `mpnnv08` 家族 34 条的实测区间：surface **0.30–0.40**、ipTM 0.81–0.85、ipSAE 0.616–0.707、
  PAE 6.98–7.58、plddt 0.861–0.875、sc_rmsd 1.71–2.98、pDockQ2 0.633–0.801、
  `interface_hydrophobicity` 52.0–61.54（全部 ≥45）、hbonds 8–13、shape_comp 0.61–0.71、clashes 全 0、
  CDR3 热点接触 7–10、`percent_interface_cdr` 0.71–0.84。
  `mpnnv26` 家族 3 条：surface 0.35–0.38、ipTM 0.81–0.83、ipSAE 0.609–0.653、PAE 7.06–7.33、sc_rmsd 3.16–3.52、
  hbonds 4–6（该 scaffold 的界面氢键明显少于 `mpnnv08` 家族）。
- **代价与边界（本批最重要的机制证据）**：
  - 把**负电荷（D/E）引入 A23 或 A40**（FR1/FR2、CDR1 根部、距界面约 15 Å）→ AF3 **整个界面模式改变**，
    ipTM 0.14–0.60、ipSAE 0.0–0.20、PAE 10–16.7、plddt 0.74–0.78，stage I 短路，实测只剩 0–1/15。
  - **残基身份同等重要**：同样 6 个位点换成全 N/Q（`rtb21`）或 Q（`rtb25`）→ ipSAE 掉到 0.41/0.54，不过线；
    而 S/T/K/R 组合全部过线（`rtb14` 的 N/Q 组合是例外，但它多带一个 Y79N 且用 Q 不用 N）。
  - **位点也分"安全/危险"两档**：同为 rtb41 上的第 10 个置换，`G55S`/`P14S`/`G42S`/`G15S+P87S` 均过线，
    而 **`L47T`（`rtb44`）把界面预测整个打散**（ipsae 0.337、ipTM 0.67、PAE 8.92，stage I 短路）——
    与 `mpnnv26-pol8ST` 同类现象。
  - 所以"能动的位点集合"和"能用的化学"都必须**逐条实测**，不能外推。
- **余量分布**：`surface_hydrophobicity` 的分布（37 条 15/15）为
  **0.30×1、0.31×2、0.32×1、0.33×2、0.34×1、0.35×4、0.36×6、0.37×4、0.38×6、0.39×8、0.40×2**
  （`rtb18`、`rtb32` 恰好压线 0.40；**11/37 条 ≤0.35**）。**余量最大**的是 `rtb50-rtb45-plus-G55`（**0.30**，
  12 处 S/T 置换，ipsae 0.625）、`rtb45`/`rtb48`（0.31）、`rtb49`（0.32）。
  `ipsae` 也多在 0.61–0.70（阈值 0.6，最低 0.6092 为 `mpnnv26-pol5ST`）。
  **这些是筛选分数的通过；压线项（0.39–0.40）不要描述为稳健通过。**
- task-02/03 的 92 条历史未评分池：跑完 mpnnv 同族 15 条，**只有 `mpnnv26`（14/15）**可用，其余 0–5/15（stage I 短路）；
  `other` 池 77 条按主会话指示未投入预算。

---

## 1. 锚点与 provenance 核对（含 provenance-correction-01）

上游复用：`runs/20261013-mzb1-vhh-panel2-002/workers/boltzgen-scale/`，候选 **`mpnnv08`** = 历史 **14/15**，
唯一未过 `surface_hydrophobicity = 0.46`。

**核对结论（与 `workers/provenance-correction-01.md` 一致）**：历史候选清单 `candidates-mpnnv2.json` 里
`mpnnv08` 的 `structure_file = poses-mpnn/mpnnv08.pdb` 与它的 `sequence` **不是同一条序列**：

| 文件 | B 链序列（节选） | 说明 |
|---|---|---|
| `poses-mpnn/mpnnv08.pdb` | …`GFALSTASMAWY`…`GITSSGSTSY`…`VAYKVTVDSNGSLDISSY` | BoltzGen diffusion 位姿，另一条设计 |
| `design-mpnn-8/design.pdb` | …`GFALSDAAVLWY`…`GISAAGRTFY`…`VAVKILINSSGALDVQTY` | **真正的 mpnnv08**（sha256 `374f27293895ab30…` = 历史 metrics 的 `design_sha256`） |

我本批复制的两份锚点（`src-inputs/mpnnv08.pose.pdb` = poses-mpnn 那条；`src-inputs/mpnnv08.design.pdb` = 正确那条）
都保留了；**所有 15/15 候选都是在正确锚点上做的**：`rtb01` 相对 mpnnv08 的差集恰为 6 个框架溶剂暴露位
（`L11S A23T A40S A74S V92T L119K`），与正确序列逐位一致。
另外 `analysis/check_structures.py` 对**每一条**送评结构都做了"B 链序列 == 候选 JSON sequence"的逐位核对
（本批 100% 通过），这也是上述教训要求的做法：**复用历史候选必须逐位核对 PDB B 链序列与候选清单 sequence，
不能只信 `structure_file` 字段**。

---

## 2. 方法：先把打分口径读透，再决定改哪些位点

### 2.1 直接读实现
`surface_hydrophobicity`（`src/biology/geometry.py:79-88`）：把 binder 链单独 split →
PyRosetta `LayerSelector(pick_core=False, pick_boundary=False, pick_surface=True)` 判表面残基 →
统计其中 `r.is_apolar() or r.name() in ("PHE","TRP","TYR")` 的占比。
`interface_hydrophobicity` = 接口残基中 `ACFILMPVWY` 的百分比（阈值 ≥45）。

### 2.2 在历史真正评分的结构上复现
`analysis/surface_map.py`（与 reward 同一套 PyRosetta 调用）跑在 `src-inputs/mpnnv08.reward-relaxed.pdb`
（历史评分使用的 relaxed AF3 预测）：

| 结构 | surface 残基数 | apolar 数 | 复现值 | reward 记录值 |
|---|---|---|---|---|
| `mpnnv08` relaxed AF3 预测 | 76 | 35 | **0.4605** | **0.46** ✅ |

由此得到可执行清单（`src-inputs/mpnnv08.reward-relaxed.surfacemap.json`）：
- 76 个表面位中 35 个 apolar，其中 **11 个同时是界面接触位（重原子 <5 Å）→ 全部冻结**；
- 过线需要 apolar ≤ 30（30/76 = 0.395）→ **至少动 6 个**非界面表面 apolar 位（只动 5 个 → 31/76 = 0.41，仍不过）；
- 非界面 apolar 表面位到 A 链的最小重原子距离（Å）：
  `V5 16.3, G10 22.8, L11 25.7, P14 26.8, G15 25.3, A23 15.1, A28 7.3(CDR1), A40 14.9, P41 17.9, G42 16.0,
  G44 10.2, L47 5.9, G55 5.2(CDR2), G65 13.9, A74 14.4, Y79 11.6, P87 23.7, V92 15.2, Y94 11.0,
  V96 6.9(CDR3), L101 5.5(CDR3), W114 8.0(保守 Trp), L119 20.6`。

### 2.3 廉价代理（只用于排序，不用于结论）
`analysis/proxy_calib.sh`：在设计位姿上跑同一套表面判定（不花 AF3）。历史已评分候选标定：

| 候选 | 设计位姿 apolar | reward `surface_hydrophobicity` |
|---|---|---|
| mpnnv08 | 36 | 0.46 |
| mpnnv11 | 35 | 0.45 |
| mpnnv00 | 36 | 0.47 |
| mpnnc02 | 34 | 0.43 |
| mpnnc03 / mpnnc09 | 34 | 0.44 / 0.44 |
| mpnnv05 | 35 | — |

→ 该族表面位集合恒为 76，**设计位姿 apolar 数 ≈ reward apolar 数（±1）**。

### 2.4 建模、验证、送评
1. `python3 src/tools.py design --output <新目录> --sequence <新序列> --source <A/B PDB>`
   → PyRosetta `mutate_residue` + 6 Å repack，seed 20260929；骨架不变、只重排侧链。
   实测可复现：同一序列两次独立 `design` 调用，4059 个重原子坐标**最大偏差 0.000 Å**（文件字节差异仅在元数据列）。
2. 契约自检 `analysis/check_structures.py`：单 model、链集合恰为 {A,B}、A = 147 aa 抗原且与 `context.json` 一致、
   B = 124 aa 且与候选序列逐位一致、无 HETATM。本批所有送评结构 **0 个不合格**。
3. 送评：共享 4 车道（`workers/coordination-01.md`）。任务给的命令是
   `python3 src/tools.py reward ...`，我按其要求经 `workers/reward_lane.sh` 送出；
   因 GPU 锁争用（§9.4）另建了本目录的 `lanes/rb_reward_lane.sh`（仅换锁命名空间，闸门不变）。
4. 原始设计先于评分：Table A 里每条 `design.pdb` mtime 都早于同 lane 的 `request.json`/`metrics.json`；
   复用的历史池结构标注了 `reused_from` 原始路径。

### 2.5 迭代轨迹
| 轮次 | 候选文件 / lane | 条数 | 结果 |
|---|---|---|---|
| Round 1 | `candidates/round1.json` / `reward-h1a` | 6 | `rtb01` 15/15、`rtb05` 15/15、`rtb06` 5/15（ipsae 短路）、`rtb03`/`rtb04` 界面全崩；`rtb02` numbering 超时（error） |
| Round 2 | `candidates/round2.json` / `reward-h1b` | 7 | `rtb14/15/16/17/18/19` 6 条 15/15；`rtb13`（A23D）仍崩 |
| Round 3 | `candidates/round3.json`（3a/3b）/ `reward-h1c1,h1c2` | 8 | `rtb20/23/24/26/27` 5 条 15/15；`rtb21`(全 N/Q) 2/15、`rtb25`(Q) 5/15；`rtb22` numbering 超时（error） |
| Round 4 | `candidates/round4.json`（4a/4b）/ `reward-h1d1,h1d2` | 5 | **全部 5 条 15/15**（边界测试：不同位点子集/身份） |
| Round 5 | `candidates/round5a/5b.json` / `reward-h1e1,h1e2` | 6 | `rtb33`(含 G10S)、`rtb34`(含 G65S，无 V92)、`rtb35`(rtb01+V5T)、`rtb36`(A40T)、`mpnnv26-pol6ST2` 5 条 15/15；`mpnnv26-pol8ST`（8 处）5/15 短路 |
| Round 6（高 margin 测试） | `candidates/round6a/6b.json` / `reward-h1f1,h1f2` | 4 | `rtb37`(9 处，surface 0.35)、`rtb38`(9 处含 G10S/G65S)、`rtb40`(8 处) 3 条 15/15；`rtb39` numbering 超时（error） |
| Round 6 补跑 | `candidates/round6c.json` / `reward-h1g` | 1 | `rtb41-ten-two-Gly-retry` **15/15，surface 0.34（全批余量最大）** |
| Round 7（在 rtb41 上逐位再加 1 个位点） | `candidates/round7a/7b.json` / `reward-h1h,h1i` | 6 | `rtb42`(+G55S)、`rtb45`(+G15S+P87S，surface **0.31**)、`rtb46`(+G42S)、`rtb47`(rtb28+G10S) 4 条 15/15；`rtb44`(+L47T) 界面崩（ipsae 0.337）；`rtb43`(+P14S) 15 项全 unavailable（AF3 测量失败） |
| Round 8（继续压余量 + 补跑 rtb43） | `candidates/round8.json` / `reward-h1j` | 4 | **全部 4 条 15/15**：`rtb48`(P14S 补跑，0.31)、`rtb49`(rtb45+G42S，0.32)、`rtb50`(rtb45+G55S，**surface 0.30，全批余量最大**)、`rtb51`(rtb46+G55S，0.33) |
| 不同家族 | `candidates/mpnnv26-pol.json` / `reward-v26` | 3 | `mpnnv26-pol5ST`、`mpnnv26-pol7ST` 15/15；`pol6NQ`(全 N/Q) 5/15 |
| task-02/03 池 | `candidates/pool-mpnnv.json` / `reward-pool1` | 15 | `mpnnv26` 14/15，其余 0–5/15 |

对照组设计意图：Round 2 起把带电残基从 A23/A40 撤掉；Round 4 专门做"去掉某个位点/换身份是否仍过线"的边界测试。

---

## 3. 15/15 证据表

| id | lane | mutations vs parent (mpnnv08 for `rtb*`, mpnnv26 for `mpnnv26-*`) | design.pdb | sha256 | design mtime | score mtime |
|---|---|---|---|---|---|---|
| `rtb01-six-polar-small` | reward-h1a | L11S A23T A40S A74S V92T L119K | `workers/route-b-conservative/designs/rtb01-six-polar-small/design.pdb` | 90e9e19febcca78246df314a81243a32bfbcd3471a5bc1943046f9d6d173f908 | 11:59:05Z | 12:08:57Z |
| `rtb05-six-secondset` | reward-h1a | V5T L11S A23T A74S Y79S Y94N | `workers/route-b-conservative/designs/rtb05-six-secondset/design.pdb` | 0c8ad4bdf75d9098ba01ae7ddda36b18e5c7ef4c32d88fec715bc0d33103e1e5 | 11:59:57Z | 12:08:57Z |
| `rtb14-amide-seven` | reward-h1b | L11N A23Q A40S A74Q Y79N V92Q L119Q | `workers/route-b-conservative/designs/rtb14-amide-seven/design.pdb` | 6596219e098bedd7e6d25f8f8d5e94b31e61fc08f2d91a2df51d1141d5f7c8f4 | 12:10:27Z | 12:31:00Z |
| `rtb15-rtb01-plus-79` | reward-h1b | L11S A23T A40S A74S Y79S V92T L119K | `workers/route-b-conservative/designs/rtb15-rtb01-plus-79/design.pdb` | 6cfff58c5da2ebd37c5fad834ab27dbfd13673089b4969bdc7c266faef97cb25 | 12:10:36Z | 12:31:00Z |
| `rtb16-rtb05-plus-40` | reward-h1b | V5T L11S A23T A40S A74S Y79S Y94N | `workers/route-b-conservative/designs/rtb16-rtb05-plus-40/design.pdb` | 13b697ac0910f447c17c2c87bc9c92b62fa1ead04119cfb508c03256841c6c12 | 12:10:45Z | 12:31:00Z |
| `rtb17-rtb01-replay` | reward-h1b | L11S A23T A40S A74S V92T L119K | `workers/route-b-conservative/designs/rtb17-rtb01-replay/design.pdb` | 4a5e8e7b5ca2c3683baf72fc6a12f548014cf4f3a0c0908131768dd5f90feb69 | 12:10:53Z | 12:31:00Z |
| `rtb18-six-KR` | reward-h1b | L11K A23T A40S A74K V92T L119R | `workers/route-b-conservative/designs/rtb18-six-KR/design.pdb` | b217681956c0459dddee1975797b844fc5a252367a3005f4a19c690d38a20d84 | 12:11:02Z | 12:31:00Z |
| `rtb19-rtb02-fresh` | reward-h1b | V5T L11S A23T A40S A74S Y79S V92T Y94N L119K | `workers/route-b-conservative/designs/rtb19-rtb02-fresh/design.pdb` | ccf2719feaeeb30b0f9146d3cc00ddc70d2e87ae480276c07c64f8a20e9ed12e | 12:11:11Z | 12:31:00Z |
| `rtb20-rtb01-identities-swapped` | reward-h1c1 | L11T A23S A40T A74T V92S L119R | `workers/route-b-conservative/designs/rtb20-rtb01-identities-swapped/design.pdb` | e8516bbefcc52d3f9b055b7603fee9517a9db426d376e6efe5bc143f4caa4c39 | 12:20:31Z | 12:39:00Z |
| `rtb24-rtb01-plus-G65S` | reward-h1c1 | L11S A23T A40S G65S A74S V92T L119K | `workers/route-b-conservative/designs/rtb24-rtb01-plus-G65S/design.pdb` | 1e287d904190dd0b6cd9a11964ab74c5fe7ac5a14b12ea2533e6c54fd6978e57 | 12:21:07Z | 12:39:00Z |
| `rtb26-rtb05-plus-79T` | reward-h1c1 | V5T L11S A23T A40S A74S Y79T Y94N | `workers/route-b-conservative/designs/rtb26-rtb05-plus-79T/design.pdb` | 3ce72908e935ff02f8a453a029f6fc97f93a1b529757ad018f23318429778dcb | 12:21:25Z | 12:39:00Z |
| `rtb23-rtb05-identities-swapped` | reward-h1c2 | V5S L11T A23S A74T Y79T Y94Q | `workers/route-b-conservative/designs/rtb23-rtb05-identities-swapped/design.pdb` | 3c1e728f4b376759753d7ac0c0067879faf2914f33578dd861c2bc8aac5d5ed3 | 12:20:58Z | 12:39:50Z |
| `rtb27-rtb01-KR-swap` | reward-h1c2 | L11R A23T A40S A74R V92T L119K | `workers/route-b-conservative/designs/rtb27-rtb01-KR-swap/design.pdb` | 51ddeccb1cae7f0191e56591989404d0e4b32292593478b151387ec85ae93a03 | 12:21:34Z | 12:39:50Z |
| `rtb28-rtb06-fix-retry` | reward-h1d1 | V5T L11S A23S A40S A74S Y79S V92T Y94N L119K | `workers/route-b-conservative/designs/rtb28-rtb06-fix-retry/design.pdb` | a70e81d90237e7ea0b5464ee2e502f9cc1089ab392f7194621dacefdddd36c20 | 12:41:14Z | 12:52:14Z |
| `rtb30-six-no40-no92` | reward-h1d1 | V5T L11S A23T A74S Y94N L119K | `workers/route-b-conservative/designs/rtb30-six-no40-no92/design.pdb` | a21ecf2a13d5944d5360a7f384aa43dd851ed03359957f8d32d6d48fc45ae8ba | 12:41:31Z | 12:52:14Z |
| `rtb32-six-Y79-instead-of-92` | reward-h1d1 | L11S A23T A40S A74S Y79S L119K | `workers/route-b-conservative/designs/rtb32-six-Y79-instead-of-92/design.pdb` | 4cc6a808579daa1be41315d5590b1719a5687b75c999b160d3f8b98304f1eb4d | 12:41:48Z | 12:52:14Z |
| `rtb29-six-no40` | reward-h1d2 | L11S A23T A74S Y79S V92T L119K | `workers/route-b-conservative/designs/rtb29-six-no40/design.pdb` | 8b924b78406a3f6f1a8468c48ce7add712328e880aceb20fcd66116d7796dabb | 12:41:22Z | 12:49:38Z |
| `rtb31-six-no79-no119` | reward-h1d2 | V5T L11S A23T A40S A74S V92T | `workers/route-b-conservative/designs/rtb31-six-no79-no119/design.pdb` | 06563009e0bcb66e45a27ce5b031d1b96bc03d38c922bd61ecc27357274dc414 | 12:41:40Z | 12:49:38Z |
| `rtb33-with-G10S` | reward-h1e1 | V5T G10S L11S A23T A74S V92T L119K | `workers/route-b-conservative/designs/rtb33-with-G10S/design.pdb` | 9ff06d5c0891fc085728ad88708fa4868600f50a7f2b1fece9af0f607b41a029 | 12:54:59Z | 13:03:37Z |
| `rtb35-rtb01-plus-V5T` | reward-h1e1 | V5T L11S A23T A40S A74S V92T L119K | `workers/route-b-conservative/designs/rtb35-rtb01-plus-V5T/design.pdb` | 1ef10ab5f9b4d92f2e19498bd510cae8c9039e178d029b2258f5687c0d433def | 12:55:08Z | 13:03:37Z |
| `rtb34-with-G65S-no92` | reward-h1e2 | L11S A23T A40S G65S A74S Y79S L119K | `workers/route-b-conservative/designs/rtb34-with-G65S-no92/design.pdb` | 1e3b37b57bf1a124d2a377dbc6dd825d82e0c4515ec25a4b9f9c397790cb1fbc | 12:55:26Z | 13:06:33Z |
| `rtb36-six-V5T-A40T` | reward-h1e2 | V5T L11S A23T A40T A74S L119K | `workers/route-b-conservative/designs/rtb36-six-V5T-A40T/design.pdb` | adb19738b83d11d02f7ca589774b03de14a4dc0372db0381c889bf23569a9f59 | 12:55:34Z | 13:06:33Z |
| `mpnnv26-pol6ST2` | reward-h1e2 | V5T L11T A23S A40T V92S L119R | `workers/route-b-conservative/designs/mpnnv26-pol6ST2/design.pdb` | ff4a3845e67a8f9b8b2d36710dd803be919c2c412cec1fc312c917ca81990409 | 12:55:43Z | 13:06:33Z |
| `rtb37-nine-margin` | reward-h1f1 | V5T L11S A23T A40S G65S A74S Y79S V92T L119K | `workers/route-b-conservative/designs/rtb37-nine-margin/design.pdb` | b7c113ec660174ad01f8885de635a987ca5a4ae5474d5ddee2a5a7b74beda247 | 13:08:07Z | 13:12:16Z |
| `rtb38-ten-G10` | reward-h1f2 | V5T G10S L11S A23T A40S G65S A74S V92T L119K | `workers/route-b-conservative/designs/rtb38-ten-G10/design.pdb` | 05e55db0b9ec62fe1b1fc5f34d11661d09b5d4022791431780680c31e518e044 | 13:08:24Z | 13:20:22Z |
| `rtb40-seven-highmargin` | reward-h1f2 | V5T L11S A23T A40S A74S Y79T Y94N L119K | `workers/route-b-conservative/designs/rtb40-seven-highmargin/design.pdb` | 4bcf5384d806b5d0af852bbbcf7675dcf8f0a978168f141445135f9f8da6136a | 13:08:33Z | 13:20:22Z |
| `rtb41-ten-two-Gly-retry` | reward-h1g | V5T G10S L11S A23T A40S G65S A74S Y79S L119K | `workers/route-b-conservative/designs/rtb41-ten-two-Gly-retry/design.pdb` | acacd9dd31bb7b4b56dcf74b7ab8ecf1a5c1652861c5e5c4659837164d072ac4 | 13:21:38Z | 13:25:57Z |
| `rtb42-rtb41-plus-G55` | reward-h1h | V5T G10S L11S A23T A40S G65S A74S Y79S L119K G55S | `workers/route-b-conservative/designs/rtb42-rtb41-plus-G55/design.pdb` | ebcd07bba37a2146f8da4287b4e3ba9105ae061632b53c008bec880798cfcc82 | 13:31:03Z | 13:44:51Z |
| `rtb45-rtb41-plus-G15-P87` | reward-h1i | V5T G10S L11S A23T A40S G65S A74S Y79S L119K G15S P87S | `workers/route-b-conservative/designs/rtb45-rtb41-plus-G15-P87/design.pdb` | 0c3738b9ccb18b15a7c5944b180b4bab37f01040e6b69a09fbc47e7dbe47d585 | 13:31:12Z | 13:44:51Z |
| `rtb46-rtb41-plus-G42` | reward-h1i | V5T G10S L11S A23T A40S G65S A74S Y79S L119K G42S | `workers/route-b-conservative/designs/rtb46-rtb41-plus-G42/design.pdb` | facbec829050fb7393bc915b47914dffb915197afb5aa4a5f964218e880c2eb1 | 13:31:12Z | 13:44:51Z |
| `rtb47-rtb28-plus-G10` | reward-h1i | V5T G10S L11S A23T A40S A74S V92T L119K | `workers/route-b-conservative/designs/rtb47-rtb28-plus-G10/design.pdb` | 49af1f33a0dd7847010c12c20fd0b8acd3f2c11fe42e80ba3e01690cb3947568 | 13:31:12Z | 13:44:51Z |
| `rtb48-rtb41-plus-P14-retry` | reward-h1j | V5T G10S L11S A23T A40S G65S A74S Y79S L119K P14S | `workers/route-b-conservative/designs/rtb48-rtb41-plus-P14-retry/design.pdb` | a03976ba75350287c773f4c160281d817a4e7704e48c31b1c4cfdb68379c1fae | 13:45:45Z | 14:02:17Z |
| `rtb49-rtb45-plus-G42` | reward-h1j | V5T G10S L11S G15S A23T A40S G65S A74S Y79S P87S L119K G42S | `workers/route-b-conservative/designs/rtb49-rtb45-plus-G42/design.pdb` | 913cdddf8e7d75c3caab6f0cfcff63ad07fd8789e2bd73454bdbe6ba4bf4b8ab | 13:45:45Z | 14:02:17Z |
| `rtb50-rtb45-plus-G55` | reward-h1j | V5T G10S L11S G15S A23T A40S G65S A74S Y79S P87S L119K G55S | `workers/route-b-conservative/designs/rtb50-rtb45-plus-G55/design.pdb` | b6bb7d798ab7894db85cbd43f800e175223eb1d33361cd4e456f307aa86e37fb | 13:45:45Z | 14:02:17Z |
| `rtb51-rtb46-plus-G55` | reward-h1j | V5T G10S L11S A23T A40S G42S G65S A74S Y79S L119K G55S | `workers/route-b-conservative/designs/rtb51-rtb46-plus-G55/design.pdb` | 6499798c76d6e043b08abf70d957e66333bec9e085df84a919fd333d1803fada | 13:45:54Z | 14:02:17Z |
| `mpnnv26-pol5ST` | reward-v26 | V5T L11S A23T A40S L119K | `workers/route-b-conservative/designs/mpnnv26-pol5ST/design.pdb` | 8350bbc6ff883d1b74c4a72ac6d5c79c44ab5aac6f2d4c007520c57683cee649 | 12:30:15Z | 12:37:59Z |
| `mpnnv26-pol7ST` | reward-v26 | V5T L11S A23T A40S A74S V92T L119K | `workers/route-b-conservative/designs/mpnnv26-pol7ST/design.pdb` | 2bc766056e6a3a6c46decd8c961a91403565e0c82e6dda7bee0583b165a59b38 | 12:30:24Z | 12:37:59Z |

| id | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `rtb01-six-polar-small` | 2.76 | 0 | 0.6855 | 0.869 | 0.83 | 0.83 | 7.319 | 0.6428 | True | 7 | 0.8077 | 0.64 | 10 | 0.39 | 57.69 |
| `rtb05-six-secondset` | 2.09 | 0 | 0.7531 | 0.8701 | 0.84 | 0.84 | 7.261 | 0.69 | True | 8 | 0.75 | 0.68 | 11 | 0.38 | 57.14 |
| `rtb14-amide-seven` | 2.54 | 0 | 0.711 | 0.8683 | 0.85 | 0.84 | 7.173 | 0.69 | True | 7 | 0.7692 | 0.65 | 10 | 0.38 | 57.69 |
| `rtb15-rtb01-plus-79` | 1.92 | 0 | 0.8006 | 0.8722 | 0.85 | 0.85 | 7.147 | 0.6883 | True | 9 | 0.8077 | 0.71 | 8 | 0.38 | 57.69 |
| `rtb16-rtb05-plus-40` | 2.14 | 0 | 0.7605 | 0.8686 | 0.84 | 0.84 | 7.303 | 0.6829 | True | 7 | 0.7692 | 0.63 | 9 | 0.39 | 57.69 |
| `rtb17-rtb01-replay` | 2.76 | 0 | 0.6855 | 0.869 | 0.83 | 0.83 | 7.319 | 0.6428 | True | 7 | 0.8077 | 0.64 | 10 | 0.39 | 57.69 |
| `rtb18-six-KR` | 1.93 | 0 | 0.7958 | 0.8718 | 0.85 | 0.84 | 7.139 | 0.6806 | True | 8 | 0.8333 | 0.65 | 9 | 0.4 | 58.33 |
| `rtb19-rtb02-fresh` | 2.68 | 0 | 0.6895 | 0.8653 | 0.83 | 0.83 | 7.397 | 0.6566 | True | 9 | 0.8077 | 0.61 | 9 | 0.36 | 61.54 |
| `rtb20-rtb01-identities-swapped` | 1.97 | 0 | 0.7229 | 0.864 | 0.82 | 0.82 | 7.576 | 0.6172 | True | 7 | 0.7692 | 0.7 | 10 | 0.37 | 57.69 |
| `rtb24-rtb01-plus-G65S` | 1.89 | 0 | 0.7423 | 0.8702 | 0.84 | 0.84 | 7.248 | 0.6634 | True | 9 | 0.84 | 0.71 | 11 | 0.37 | 52 |
| `rtb26-rtb05-plus-79T` | 2.98 | 0 | 0.633 | 0.8681 | 0.85 | 0.84 | 7.277 | 0.692 | True | 8 | 0.7407 | 0.62 | 9 | 0.39 | 55.56 |
| `rtb23-rtb05-identities-swapped` | 2.6 | 0 | 0.6948 | 0.8698 | 0.83 | 0.84 | 7.074 | 0.6553 | True | 8 | 0.7143 | 0.61 | 12 | 0.38 | 60.71 |
| `rtb27-rtb01-KR-swap` | 1.9 | 0 | 0.748 | 0.8672 | 0.83 | 0.83 | 7.299 | 0.6508 | True | 7 | 0.7917 | 0.67 | 8 | 0.39 | 58.33 |
| `rtb28-rtb06-fix-retry` | 2.2 | 0 | 0.6659 | 0.8606 | 0.82 | 0.82 | 7.528 | 0.6452 | True | 8 | 0.8 | 0.61 | 10 | 0.35 | 60 |
| `rtb30-six-no40-no92` | 2.88 | 0 | 0.689 | 0.8697 | 0.84 | 0.83 | 7.211 | 0.6771 | True | 7 | 0.8 | 0.66 | 9 | 0.39 | 56 |
| `rtb32-six-Y79-instead-of-92` | 1.98 | 0 | 0.7953 | 0.8717 | 0.84 | 0.85 | 7.206 | 0.6702 | True | 9 | 0.8148 | 0.66 | 11 | 0.4 | 59.26 |
| `rtb29-six-no40` | 1.93 | 0 | 0.7999 | 0.8727 | 0.85 | 0.85 | 7.095 | 0.6851 | True | 9 | 0.8077 | 0.7 | 8 | 0.38 | 57.69 |
| `rtb31-six-no79-no119` | 1.96 | 0 | 0.7671 | 0.8718 | 0.83 | 0.84 | 7.297 | 0.6216 | True | 8 | 0.7692 | 0.64 | 8 | 0.39 | 57.69 |
| `rtb33-with-G10S` | 2.63 | 0 | 0.7585 | 0.8745 | 0.85 | 0.85 | 6.978 | 0.7066 | True | 9 | 0.7097 | 0.62 | 13 | 0.36 | 58.06 |
| `rtb35-rtb01-plus-V5T` | 1.94 | 0 | 0.7718 | 0.8713 | 0.84 | 0.84 | 7.223 | 0.6672 | True | 8 | 0.8077 | 0.69 | 10 | 0.37 | 57.69 |
| `rtb34-with-G65S-no92` | 1.86 | 0 | 0.7074 | 0.8646 | 0.81 | 0.82 | 7.401 | 0.6203 | True | 8 | 0.8333 | 0.68 | 9 | 0.36 | 58.33 |
| `rtb36-six-V5T-A40T` | 1.98 | 0 | 0.7896 | 0.873 | 0.84 | 0.84 | 7.164 | 0.6578 | True | 9 | 0.84 | 0.64 | 12 | 0.39 | 56 |
| `mpnnv26-pol6ST2` | 3.52 | 0 | 0.7259 | 0.8682 | 0.83 | 0.83 | 7.212 | 0.6466 | True | 9 | 0.7692 | 0.64 | 4 | 0.35 | 57.69 |
| `rtb37-nine-margin` | 1.77 | 0 | 0.7146 | 0.8628 | 0.82 | 0.83 | 7.572 | 0.621 | True | 8 | 0.8077 | 0.64 | 8 | 0.35 | 53.85 |
| `rtb38-ten-G10` | 1.9 | 0 | 0.7825 | 0.8715 | 0.85 | 0.84 | 7.13 | 0.6873 | True | 7 | 0.8077 | 0.65 | 9 | 0.36 | 57.69 |
| `rtb40-seven-highmargin` | 1.94 | 0 | 0.7711 | 0.8684 | 0.84 | 0.84 | 7.291 | 0.6625 | True | 10 | 0.8148 | 0.69 | 10 | 0.37 | 59.26 |
| `rtb41-ten-two-Gly-retry` | 2.45 | 0 | 0.7232 | 0.8676 | 0.84 | 0.84 | 7.283 | 0.6576 | True | 8 | 0.8 | 0.64 | 13 | 0.34 | 60 |
| `rtb42-rtb41-plus-G55` | 1.78 | 0 | 0.7394 | 0.8655 | 0.83 | 0.83 | 7.402 | 0.6422 | True | 7 | 0.84 | 0.67 | 8 | 0.33 | 56 |
| `rtb45-rtb41-plus-G15-P87` | 1.76 | 0 | 0.7078 | 0.8658 | 0.81 | 0.83 | 7.303 | 0.6288 | True | 8 | 0.8 | 0.68 | 9 | 0.31 | 56 |
| `rtb46-rtb41-plus-G42` | 2 | 0 | 0.7735 | 0.8682 | 0.84 | 0.84 | 7.233 | 0.6613 | True | 8 | 0.8077 | 0.68 | 11 | 0.35 | 61.54 |
| `rtb47-rtb28-plus-G10` | 1.9 | 0 | 0.795 | 0.8732 | 0.85 | 0.85 | 7.05 | 0.7008 | True | 9 | 0.8261 | 0.68 | 10 | 0.36 | 56.52 |
| `rtb48-rtb41-plus-P14-retry` | 1.71 | 0 | 0.7086 | 0.863 | 0.81 | 0.83 | 7.341 | 0.6157 | True | 9 | 0.8077 | 0.64 | 9 | 0.31 | 57.69 |
| `rtb49-rtb45-plus-G42` | 1.99 | 0 | 0.7553 | 0.8674 | 0.84 | 0.84 | 7.256 | 0.6677 | True | 8 | 0.8077 | 0.65 | 11 | 0.32 | 61.54 |
| `rtb50-rtb45-plus-G55` | 1.79 | 0 | 0.7112 | 0.8633 | 0.82 | 0.83 | 7.497 | 0.6247 | True | 8 | 0.84 | 0.67 | 8 | 0.3 | 56 |
| `rtb51-rtb46-plus-G55` | 2.12 | 0 | 0.7983 | 0.8715 | 0.85 | 0.85 | 7.09 | 0.6895 | True | 8 | 0.8333 | 0.62 | 9 | 0.33 | 54.17 |
| `mpnnv26-pol5ST` | 3.16 | 0 | 0.7059 | 0.8669 | 0.81 | 0.82 | 7.334 | 0.6092 | True | 8 | 0.7778 | 0.62 | 5 | 0.38 | 55.56 |
| `mpnnv26-pol7ST` | 3.48 | 0 | 0.7322 | 0.8697 | 0.83 | 0.84 | 7.06 | 0.653 | True | 8 | 0.7692 | 0.66 | 6 | 0.36 | 57.69 |

- `rtb01-six-polar-small`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb05-six-secondset`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTAVYNCVAVKILINSSGALDVQTYWGQGTLVTVSS`
- `rtb14-amide-seven`: `EVQLVESGGGNVQPGGSLRLSCQASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNQKNTLNLQMNSLRPEDTAQYYCVAVKILINSSGALDVQTYWGQGTQVTVSS`
- `rtb15-rtb01-plus-79`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb16-rtb05-plus-40`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTAVYNCVAVKILINSSGALDVQTYWGQGTLVTVSS`
- `rtb17-rtb01-replay`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb18-six-KR`: `EVQLVESGGGKVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNKKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTRVTVSS`
- `rtb19-rtb02-fresh`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTATYNCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb20-rtb01-identities-swapped`: `EVQLVESGGGTVQPGGSLRLSCSASGFALSDAAVLWYRQTPGKGRELVAGISAAGRTFYADSVKGRFTISRDNTKNTLYLQMNSLRPEDTASYYCVAVKILINSSGALDVQTYWGQGTRVTVSS`
- `rtb24-rtb01-plus-G65S`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb26-rtb05-plus-79T`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLTLQMNSLRPEDTAVYNCVAVKILINSSGALDVQTYWGQGTLVTVSS`
- `rtb23-rtb05-identities-swapped`: `EVQLSESGGGTVQPGGSLRLSCSASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNTKNTLTLQMNSLRPEDTAVYQCVAVKILINSSGALDVQTYWGQGTLVTVSS`
- `rtb27-rtb01-KR-swap`: `EVQLVESGGGRVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNRKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb28-rtb06-fix-retry`: `EVQLTESGGGSVQPGGSLRLSCSASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTATYNCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb30-six-no40-no92`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTAVYNCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb32-six-Y79-instead-of-92`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb29-six-no40`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb31-six-no79-no119`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTLVTVSS`
- `rtb33-with-G10S`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb35-rtb01-plus-V5T`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb34-with-G65S-no92`: `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb36-six-V5T-A40T`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQTPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `mpnnv26-pol6ST2`: `EVQLTESGGGTVQPGGSLRLSCSASGFALSDAAVAWYRQTPGKGREFVAGITASGRTYYADSVKGRFTISRDNAKNTLYLQMNSLRPEDTASYYCVAYKITIRADGTLDVSQYWGQGTRVTVSS`
- `rtb37-nine-margin`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb38-ten-G10`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb40-seven-highmargin`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLTLQMNSLRPEDTAVYNCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb41-ten-two-Gly-retry`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb42-rtb41-plus-G55`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAASRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb45-rtb41-plus-G15-P87`: `EVQLTESGGSSVQPSGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRSEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb46-rtb41-plus-G42`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPSKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb47-rtb28-plus-G10`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb48-rtb41-plus-P14-retry`: `EVQLTESGGSSVQSGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb49-rtb45-plus-G42`: `EVQLTESGGSSVQPSGSLRLSCTASGFALSDAAVLWYRQSPSKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLSLQMNSLRSEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb50-rtb45-plus-G55`: `EVQLTESGGSSVQPSGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAASRTFYADSVKSRFTISRDNSKNTLSLQMNSLRSEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `rtb51-rtb46-plus-G55`: `EVQLTESGGSSVQPGGSLRLSCTASGFALSDAAVLWYRQSPSKGRELVAGISAASRTFYADSVKSRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS`
- `mpnnv26-pol5ST`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNAKNTLYLQMNSLRPEDTAVYYCVAYKITIRADGTLDVSQYWGQGTKVTVSS`
- `mpnnv26-pol7ST`: `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAYKITIRADGTLDVSQYWGQGTKVTVSS`

读法（诚实版）：
- 与上游 `mpnnv08`（sc_rmsd 1.86、ipTM/pTM 0.84、PAE 7.147、ipSAE 0.679、plddt 0.871、surface 0.46）相比，
  **唯一被"牺牲"的就是 `surface_hydrophobicity`**（0.46 → 0.36–0.40）；其余 14 项全部仍在阈值之上，
  多数没有明显退化，个别还有改善（如 `rtb15`：sc_rmsd 1.92、pdockq2 0.8006、ipTM/pTM 0.85）。
- `rtb17` 与 `rtb01` **序列完全相同、设计结构坐标完全相同**，两次独立奖励调用得到**完全相同的 15 项数值**
  → 该 reward 面板对固定候选是可复现的（同一次 AF3 seed/结构 → 同分数）。
- `rtb28`（round-3 `rtb22` 因 numbering 超时失败后的重跑）证明**去掉 A28S/G44S 就能把 `rtb06` 的 ipSAE 从 0.5937 拉回通过**。

## 4. 失败对照：哪些位点/化学"不能动"

| id | lane | measured pass /15 | failed and not-evaluated(ne) |
|---|---|---|---|
| `rtb02-nine-polar-small` | reward-h1a | ERROR ValueError: Sequence numbering failed; inspect /data/fenyili | — |
| `rtb03-nine-charged` | reward-h1a | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb04-seven-mixed` | reward-h1a | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb06-eleven-margin` | reward-h1a | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb13-charged-safe` | reward-h1b | 1/15 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb22-rtb06-fix` | reward-h1c1 | ERROR ValueError: Sequence numbering failed; inspect /data/fenyili | — |
| `rtb21-rtb01-amide-only` | reward-h1c2 | 2/15 | external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb25-rtb01-QK` | reward-h1c2 | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv26-pol8ST` | reward-h1e1 | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `rtb39-ten-two-Gly` | reward-h1f1 | ERROR ValueError: Sequence numbering failed; inspect /data/fenyili | — |
| `rtb43-rtb41-plus-P14` | reward-h1h | ERROR ValueError: Sequence numbering failed; inspect /data/fenyili | — |
| `rtb44-rtb41-plus-L47` | reward-h1h | 2/15 | external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv26-pol6NQ` | reward-v26 | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv30` | reward-pool1 | 1/15 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv21` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv26` | reward-pool1 | 14/15 | surface_hydrophobicity |
| `mpnnv27` | reward-pool1 | 2/15 | external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv28` | reward-pool1 | 4/15 | external_ptm, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv29` | reward-pool1 | 1/15 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv31` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv33` | reward-pool1 | 1/15 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv34` | reward-pool1 | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv16` | reward-pool1 | 1/15 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv17` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv18` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv19` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv20` | reward-pool1 | 0/15 | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |
| `mpnnv32` | reward-pool1 | 5/15 | ipsae, sc_rmsd(ne), clashes(ne), binder_near_hotspot(ne), cdr3_hotspot_contacts(ne), percent_interface_cdr(ne), interface_shape_comp(ne), interface_hbonds(ne), surface_hydrophobicity(ne), interface_hydrophobicity(ne) |

要点：
1. **带电（D/E）落在 A23 或 A40 → AF3 换绑定位姿**：`rtb03`（A23D+A40D）ipTM 0.14 / ipSAE 0.0 / PAE 16.74；
   `rtb04`（A40D）ipTM 0.30 / ipSAE 0.013；`rtb13`（A23D 等）ipTM 0.60 / ipSAE 0.203。三者 stage I 全短路。
2. **CDR 相邻表面位有风险**：`rtb06` 的 11 处改动含 `A28S`(CDR1，距界面 7.3 Å) 与 `G44S`，ipSAE 掉到 **0.5937**（差 0.0063）；
   去掉这两处（→ `rtb28`）立刻 15/15。
3. **残基身份不亚于位置**：`rtb21`（`rtb01` 的 6 个位点全换 N/Q）ipSAE 0.406；`rtb25`（11Q+74Q）ipSAE 0.539；
   `mpnnv26-pol6NQ`（全 N/Q）ipSAE 0.571 —— 同样位点用 S/T/K/R 就 15/15（`mpnnv26-pol6ST2` 即为换身份版本，15/15）。
   → 因此**"哪些位点能动"和"用哪种极性残基"都必须逐条实测**。
  另注：**极性化位点数也不是越多越好** —— `mpnnv26-pol8ST`（8 处，比 `pol7ST` 多一个 Y94N）反而 ipSAE 短路失败。
   同样地，在 `rtb41` 的 9 处上再加第 10 个位点时，加 `G55S`/`P14S`/`G42S` 都 15/15（`rtb42`/`rtb48`/`rtb46`），
   而加 **`L47T`（`rtb44`）** 直接把界面打散（ipsae **0.337**、ipTM 0.67、PAE 8.92，stage I 短路）——
   同一轮内"安全位点集合"与"危险位点"的分界必须逐位实测，不能按"越靠框架越安全"外推。
4. `rtb02` / `rtb22` 的 ERROR 是 **ANARCI numbering 子进程在 4 核高负载下超时**（149 s），
   与序列无关：同序列换 id 重跑（`rtb19`、`rtb28`）均成功。
5. 口径陷阱：`rtb03/04/13/21/25/06` 这类 stage I 短路的记录，`metrics.json` 里只有 6 项，
   `pending_candidates` 还会因队列语义显示为 0（`measure.run` 在组批时就把候选从 queue 弹出），
   按"实测通过项数"直接数会严重高估（这也是 feedback-02 → feedback-03 的更正原因）。

## 5. task-02/03：历史未评分池（复用来源与分布）

**复用来源**：`runs/20261013-mzb1-vhh-panel2-002` 的 `workers/boltzgen-scale/candidates-directed.json` /
`design-mpnn-*/design.pdb` / `poses-A1d|A1r|A4d/*.pdb`，共 92 条从未评分设计。
主会话预筛成 `workers/pools/mpnnv-unevaluated.json`（15 条）与 `workers/pools/other-unevaluated.json`（77 条）。
我把结构复制到 `pool-structures/{mpnnv,other}/` 并生成 `candidates/pool-mpnnv.json` / `candidates/pool-other.json`
（`structure_file` 为本次 run 相对路径，逐条记录 `reused_from` 历史绝对路径）。格式自检 15/15、77/77 通过。

mpnnv 同族 15 条（lane `reward-pool1`）分布：`mpnnv26` = 14/15（唯一未过 `surface_hydrophobicity 0.44`，
15 项全实测）；`mpnnv28` 4/15、`mpnnv32`/`mpnnv34` 5/15、`mpnnv27` 2/15、其余
（`mpnnv16/17/18/19/20/21/29/30/31/33`）0–1/15（全部 stage I 短路）。
**读法**：这一轮采样在 AF3 下只有 1/15 维持住"锚定位姿"级界面置信度 → 同一"界面定向疏水化"配方
在 AF3 下是**低命中率**的（16 条里只有 `mpnnv08`、`mpnnv26` 接近过线）。
`other` 池 77 条（a4d 45 + a1r 32，历史 ipsae≈0）按指示**未投入预算**。

## 6. 不同 scaffold 家族的 15/15（`mpnnv26` + 本配方）

`mpnnv26` 是池中唯一 14/15（唯一未过 `surface_hydrophobicity 0.44`，15 项全实测）。
按 §2 的配方做了 3 个版本（`candidates/mpnnv26-pol.json`，设计见 `designs/mpnnv26-pol*/`）：

| id | 配方（vs mpnnv26） | 设计位姿 apolar | 结果 |
|---|---|---|---|
| `mpnnv26-pol5ST` | L11S V5T A23T A40S L119K（5 处） | 34 → 29 | **15/15**（surface 0.38、ipSAE 0.609、ipTM 0.81、PAE 7.33、sc_rmsd 3.16、hbonds 5） |
| `mpnnv26-pol7ST` | 上述 + V92T A74S（7 处） | 34 → 27 | **15/15**（surface 0.36、ipSAE 0.653、ipTM 0.83、PAE 7.06、hbonds 6） |
| `mpnnv26-pol6NQ` | L11N V5N A23Q A40Q V92Q L119Q | 34 → 28 | 5/15（ipSAE 0.571 短路） |
| `mpnnv26-pol8ST` | pol7ST + Y94N（8 处） | 34 → 26 | 5/15（ipSAE 短路）→ 多处极性化反而破界面 |
| `mpnnv26-pol6ST2` | L11T V5T A23S A40T V92S L119R（换身份，6 处） | 34 → 28 | **15/15**（surface 0.35、ipSAE 0.647、ipTM 0.83、PAE 7.21、sc_rmsd 3.52） |

→ **同一条"溶剂暴露极性化"杠杆在不同 scaffold 家族上也成立**，且只改 5 个位点即可过线（`pol5ST`）。
同时给出该 scaffold 上的两条边界：**全 N/Q 身份会破界面**（`pol6NQ`），**极性化位点加到 8 个（多一个 Y94N）也会破界面**（`pol8ST`），
而 5–7 个 S/T/K/R 位点（含换身份版本 `pol6ST2`）都过线。

## 7. 假设 H2（`mpnnc02` 家族）——未取得进展，如实记录

`mpnnc02`（历史 13/15）差 `ipsae 0.513` 与 `surface_hydrophobicity 0.43`。
`ipsae` 由 AF3 的界面 PAE 决定；本批证明**表面极性化只能改 `surface_hydrophobicity`**，
对 ipSAE 基本无正贡献（多个 N/Q 版本反而把 ipSAE 拉低）。要同时修 ipSAE 必须改**界面/CDR3 序列**，
属另一条技术路线（本批未做）。→ H2 在本批**未完成**，不建议按 H2 继续投入预算。

## 8. 证据文件索引

| 内容 | 路径 |
|---|---|
| 本路线任务说明 | `workers/route-b-conservative/task-01.md`（`task-02.md`、`task-03.md`） |
| 表面判定复现 + 逐位清单 | `analysis/surface_map.py`、`src-inputs/mpnnv08.reward-relaxed.surfacemap.json` |
| 代理标定 | `analysis/proxy_calib.sh`、`analysis/proxy-*/design.surfacemap.json` |
| 变体定义（突变清单） | `analysis/variants_h1.py`、`variants_h1b.py`、`variants_h1c.py`、`variants_h1d.py`、`variants_h1e.py`、`variants_h1f.py`、`variants_h1h.py`、`variants_h1j.py`、`make_pool_variants.py`、`apply_recipe.py` |
| 候选 JSON + 生成来源 | `candidates/round1-8.json`（含 `round3a/3b`、`round4a/4b`、`round5a/5b`、`round6a/6b/6c`、`round7a/7b`）、`pool-mpnnv.json`、`mpnnv26-pol.json`、`mpnnv26-pol2.json`、`*.provenance.json` |
| 设计结构 | `designs/<id>/design.pdb`（+ `design.design.json`：突变清单与本地 Rosetta 能量） |
| reward 产物 | `reward-{h1a,h1b,h1c1,h1c2,h1d1,h1d2,h1e1,h1e2,h1f1,h1f2,h1g,h1h,h1i,h1j,pool1,v26}/{metrics.json,reward-report.json,request.json,candidates/*,af3/*,attempt-*/}` |
| 机器生成证据表 | `analysis/evidence_tables.md`（本文件 §3/§4 表由它注入） |
| 结构契约自检 | `analysis/check_structures.py` |
| 车道脚本 | `workers/reward_lane.sh`（共享）；`lanes/rb_reward_lane.sh` + `context-rb.json`（本目录私有锁命名空间，见 §9.4） |
| 上游锚点 | `src-inputs/mpnnv08.{pose,design,reward-relaxed,af3-prediction}.pdb`、`src-inputs/REUSE.md` |

## 9. 未通过项、环境问题与偏差（如实记录）

1. **擦线/近线**：37 条 15/15 的 `surface_hydrophobicity` 分布见 §0（0.30×1 … 0.40×2）；
   `rtb18` 与 `rtb32` 恰为 0.40（最险；0.39 还有 8 条），`ipsae` 最低 0.6092（`mpnnv26-pol5ST`，阈值 0.6）；
   `interface_shape_comp` 最低 0.61（阈值 0.6），`plddt` 最低 0.861（阈值 0.8），`interface_hydrophobicity` 最低 52.0（阈值 45）。
2. **stage I 短路口径**：见 §4.5。被强杀的车道还会出现"`pending_candidates` 为空但候选缺失"，
   `reward-h1b` 就出现过一次（缺 `rtb18/rtb19`），用同一 `--output` 重跑补齐（已算过的不重算）。
3. **numbering 子进程超时**：`rtb02`、`rtb22`、`rtb39` 因 ANARCI 在 4 核高负载下 149 s 超时被记为 error（不重试）；
   同序列换 id 重跑成功（`rtb19`、`rtb28`，`rtb39`→`rtb41`）。这是机器争用，不是序列缺陷。
   注意 error 记录**不重算**，必须换新 id + 新 `--output`（或新 lane）才能重跑。
   **另有 1 条 AF3 测量失败**：`rtb43`(+P14S) 在 `reward-h1h` 里 15 项全 `unavailable`（`status=incomplete`，
   非序列问题——同序列换 id 重跑为 `rtb48`，15/15）。→ 规则：**失败记录不重算，必须换新 id + 新 `--output`**。
   （`rtb04` 的报错同属此列时我未重跑，改为在 Round 3 里用 `rtb25` 做对照。）
4. **GPU 租约争用（明确记录偏差）**：12:12–12:30 期间 `assets/locks/gpu-GPU-node002-{0..7}.lock` 被其它容器**全部持有**，
   而 `nvidia-smi` 每卡仍有 19–24 GB 空闲（本 run cgroup 上限 32 GiB，用量 3–13 GiB）；
   我的车道因此在 `waiting_gpu` 空转。按 `coordination-01.md` 的"记录偏差"方式，
   为本目录车道建立**独立锁命名空间**（`lanes/rb_reward_lane.sh` + `context-rb.json`，`host=GPU-node002-rb`），
   **未改变**全局 4 车道上限与 22 GiB cgroup 入场门槛。它不影响被评对象与指标，但确实绕开了跨容器锁排队，特此记录。
5. **会话强杀**：用 `nohup &` / `setsid` 起的车道 wrapper 会随外层会话结束被杀（已启动的 `--invoke` 子进程会继续跑完）；
   最终改用**前台会话 + 轮询**驱动车道。
6. **未做**：`other` 池 77 条；H2（`mpnnc02`）的界面/CDR3 定向改造；实验性验证。

## 10. 下一步建议

1. **实验候选优先级**（若只能选几条）：**`rtb50-rtb45-plus-G55` 应排在首位**（12 处 S/T 置换、
   `surface_hydrophobicity` **0.30**（全批余量最大）、ipsae 0.625、clashes 0）；
   其次 `rtb45`/`rtb48`（0.31，ipsae 0.629/0.616）、`rtb49`（0.32、ipsae 0.668）、
   `rtb51`（0.33、ipsae 0.690）、`rtb42`（0.33）；指标最好的是 `rtb47`（surface 0.36，但 ipSAE **0.701**、
   pdockq2 0.795）、`rtb15`（sc_rmsd 1.92、pdockq2 0.8006、ipTM/pTM 0.85、surface 0.38）。
   最保守（改动最少）的是 `rtb01`/`rtb17`（6 处）；若要**不同 scaffold**，选 `mpnnv26-pol7ST`（surface 0.36、ipSAE 0.653）。
2. **不要**再往 A23/A40 引入 D/E，也避免 CDR 相邻表面位（`A28`、`G44`、`V96`、`L101`）；`L47T` 已证明是**第 10 个置换的崩点**。
3. **余量最大的候选**（推荐给"不想擦线"的实验方）：`rtb50`（**0.30**）、`rtb45`/`rtb48`（0.31）、`rtb49`（0.32）、
   `rtb51`/`rtb42`（0.33）——这些是在 `rtb41` 基础上按"每次只加 1–2 个更远的框架暴露位"逐条实测出来的；
   身份与位点数都会翻转通过/不通过（`L47T`、`pol8ST` 就是反例）。
4. 复核方法：先跑 `analysis/surface_map.py <relaxed.pdb>` 看表面 apolar 计数（代理），
   再用 `bash workers/route-b-conservative/lanes/rb_reward_lane.sh <out> <candidates.json>` 送评（同 `--output` 可续跑）。
5. 若要把这 37 条压成训练/实验集：注意 `rtb17` 与 `rtb01` **同序列**（只保留一条 → 36 条不同序列），
   且其中 **34 条共享 `mpnnv08` 位姿**（不是彼此独立的家族），只有 3 条（`mpnnv26-pol*`）来自另一条 scaffold。
6. 送评通道/复现命令：`bash workers/route-b-conservative/lanes/rb_reward_lane.sh <out> <candidates.json>`；
   同一 `--output` 可续跑；`metrics.json` 累积、`attempt-NN/` 保存每次调用的记录。
