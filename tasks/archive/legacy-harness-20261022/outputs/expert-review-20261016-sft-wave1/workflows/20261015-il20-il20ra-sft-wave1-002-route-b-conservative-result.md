# 路线 B（route-b-conservative）result.md — 保守序列/局部骨架优化 + 定向顶过线

**最终版**（2026-10-15 12:15 UTC；全部 reward 流已收尾——`reward-rb07` 的 15 条已全部跑完，无 pending）。
本次所有数字都是 `python3 <root>/src/tools.py reward` 实际产出的 fresh AF3 推理 + PyRosetta/ipSAE 指标
（协议 `germinal-af3-il20-target-msa-screening-20260930`，阈值只读文件 `src/biology/reward.json`）。
**是模型结构筛选分数，不是实验结合/亲和力/阻断证据**，也不是 positive-control。

---

## 1 结论摘要

- 本路线评出 **新 15/15 序列 9 条**（全部是本 run 新造的序列，不是历史复现；逐条 15 项值见 §5.1）：
  `b01-019-114n75s`、`b01-q107l-75s`、`b02-046-110q23s`、`b08-a75s93n`、`b09-019-114n23s`、
  `b10-q107l-75s93n`、`b11-b75n`、`b11-b75t`、`b12-019-114n75s93d`。
- 记录口径（本路由）：**共 78 条候选记录 = 49 条完整 15 项评分 + 22 条工具失败 + 7 条指标不全（Stage I 短路）**；
  49 条完整评分里 **9 条 15/15、25 条 14/15、10 条 13/15、5 条 ≤12/15**（逐条见 §7）。
- **工具失败（`error`）全部是 `numbering` 子进程 120 s 超时**（宿主 CPU 争用），`metrics` 为空。
  它们**不是姿态崩盘、也不等于 0/15**：其中 `b01-019-114n23s` 换一次调用重评即为 **15/15**（`b09-019-114n23s`）。
- 一条可复核的机制信号：**框架位 75 的极性替换（A→S/N/T）在 114N 或 q107l 母本上抬 `interface_shape_comp`**，
  但 75 与 110Q 同用会互相抵消，且 75 的收益在第三次改动下经常归零。
- 本靶点 route B 的硬瓶颈是 **`interface_shape_comp`**（25 条 14/15 里 24 条只差这一项，且多数只差 0.01–0.04），
  第二瓶颈是 `interface_hydrophobicity`；AF3 一侧（ipTM/pTM/pLDDT/PAE/ipSAE/pdockq2）在本母本族里几乎从不失败。

## 2 方法与被证伪的假设（含可复核证据）

### 2.1 口径实现（读源码 + 用历史数据验证）
1. **9 项几何规则算在"relaxed AF3 预测"上，不是算在设计模型上**：
   `src/biology/geometry.py::calculate → prediction_geometry` 先 `pr_relax(prediction_pdb)`，再在 relaxed 预测上算
   shape_comp / hbonds / surface_hydrophobicity / interface_hydrophobicity / clashes / picdr / hotspot；
   **设计模型（`structure_file`）只进入 `sc_rmsd`**（按 A 链对齐后比 B 链 all-heavy RMSD）。
   我用历史 `geometry/relaxed.pdb` 复算了 019/046 的四项几何值，与记录的 `metrics.json` **逐位一致**
   （`scripts/recheck_relaxed.py`：019 = 0.64 / 13 / 0.40 / 46.67；046 = 0.62 / 11 / 0.44 / 50.0）。
2. **推论（决定整条路线的排产）**：AF3 只吃序列（`msa_mode=target`、`templates=none`、固定 seed），
   所以同一序列的 15 项里有 **14 项由序列唯一决定**，换 co-fold/设计姿态只能改 `sc_rmsd`。
   → "把 14/15 的 surf/shape/ihyd 顶过线"**只能改序列**；本 run 的 `reward-report.json` 同样显示奖励对 (序列, 结构) 确定性。
   （这与路线 A"换 co-fold 姿态 = 新信息"不矛盾：那边换的是序列+姿态。）
3. 界面残基判据是 **4.0 Å all-atom**（`geometry.py::interface_metrics`），不是 protocol 文本里的 6.0 Å；
   019 的界面 B 链残基实测为 `[1,2,27,32,44,95,98,99,100,101,103,104,105,106,107]`（15 个）。

### 2.2 被数据否决的假设（省下大量白烧）
- **"单个已验证良性替换可以叠加" —— 否决**：`019+110Q`（历史 15/15）与 `019+114N`（历史 15/15）叠加得到
  `b01-019-110q114n` shape 0.58 / ihyd 43.75；`046+110Q` shape **0.54**（3 项失败）而 `046+110Q+23S` = **15/15**；
  `019+114N+75S` = **15/15** 而 `019+110Q+114N+75S` shape 0.56。**替换效应强母本依赖、非可加**。
- **"设计姿态可作数值代理预筛" —— 不采用**：本 run 观测到同一序列的几何值随 AF3 姿态变动 ≥0.05，
  与 r1b 的结论一致（`cdr2_22` 设计姿态 0.43 vs 官方 0.60）。
  设计姿态只用于**定性**信息（哪些位在表面/在 4.0 Å 界面内），`scripts/surface_exact.py` 的输出**只对该姿态成立，不是代理值**。

## 3 产出（全部"先有结构、后有评分"）

- **MPNN 重采样库 22 个 / 528 条序列**：`sample-*`（母本 = 锚点 hist14 姿态）、`sample19-*`（母本 = 019 姿态）、
  `sample19lock-*`（019 且锁定已验证开关 53=K/114=A）、`sample19noniface-*`（019 且只采样非界面位
  26-33,51-52,54-58,108-113,115）。每库含 `sequences.json`（每条带 `mpnn_negative_log_likelihood` 与突变列表）。
- **设计结构** `designs/<id>/design.pdb`（`tools.py design`：PyRosetta `mutate_residue` + 6 Å repack，seed 20260929，
  见同名 `design.design.json`）；候选批 `candidates/batch-b0*.json` + `.provenance.json`（母本/替换/seed/丢弃原因）。
- **送评前本地自查** `scripts/validate_batch.py`（id 字符集、重复 id/序列、`structure_file` 存在且为本 run 相对路径、
  A 链 = 固定抗原、B 链逐字等于 `sequence`）：共 11 批、130 条候选在租卡前全部通过，未发生"租到卡才报格式错"的白烧。

## 4 结局汇总（按 reward 输出目录）

| 输出目录 | 候选文件 | 提交 | 已测 | 15/15 | 14/15 | 13/15 | ≤12/15 | 工具失败(`error`) | 指标不全(short-circuit) | 未跑 |
|---|---|---|---|---|---|---|---|---|---|---|
| `reward-rb01` | `batch-b01.json` | 13 | 13 | **2** | 5 | 2 | 1 | 3 | 0 | 0 |
| `reward-rb02` | `batch-b02.json` | 16 | 16 | **1** | 4 | 4 | 2 | 5 | 0 | 0 |
| `reward-rb03` | `batch-b08.json` | 14 | 14 | **1** | 6 | 0 | 0 | 5 | 2 | 0 |
| `reward-rb04` | `batch-b07.json` | 12 | 0 | – | – | – | – | – | – | **12**（见 §6.2） |
| `reward-rb05` | `batch-b09.json` | 8 | 8 | **1** | 2 | 1 | 2 | 1 | 1 | 0 |
| `reward-rb06` | `batch-b10.json` | 12 | 12 | **1** | 4 | 2 | 0 | 4 | 1 | 0 |
| `reward-rb07` | `batch-b12.json` | 15 | 15 | **3** | 4 | 1 | 0 | 4 | 3 | 0 |
| **合计** | | **90** | **78** | **9** | **25** | **10** | **5** | **22** | **7** | **12** |

**分类计数（本路线口径，与协调者 feedback-04 一致）**：
`总记录 78 = 完整 15 项评分 49（9×15/15 + 25×14/15 + 10×13/15 + 5×≤12/15）+ 工具失败 22 + 指标不全 7`。
- **工具失败 22 条**：全部 `ValueError: Sequence numbering failed`（anarcii 子进程 120 s 上限，实测 178–216 s）。
  `metrics = {}`，`reward-report.json` 里 status = `incomplete`。**不得读成 0/15，也不得算进"未过筛"**。
  已用**新 `--output` 目录 + 新 id** 重试 error 派生序列 14 条，其中 3 条现为 **15/15**：`b09-019-114n23s`、`b11-b75n`、`b11-b75t`。
- **指标不全 7 条**：Stage I 已判失败被 short-circuit（典型"界面塌缩姿态"，ipSAE 0.00–0.58），
  只剩 6 项 AF3 指标（`external_plddt`/`iptm`/`ptm`/`pae`/`pdockq2`/`ipsae`），缺其余 9 项界面/几何项
  （`sc_rmsd`/`clashes`/`binder_near_hotspot`/`cdr3_hotspot_contacts`/`percent_interface_cdr`/`interface_shape_comp`/`interface_hbonds`/`surface_hydrophobicity`/`interface_hydrophobicity`）。
  按 `failed_rules` 如实报，不计入 15 项分母。

## 5 机制性发现（每条都能从 `metrics.json` 复算）

### 5.1 本批新造序列的 9 条 15/15（15 项原始值）

| id（输出目录） | 相对 019 的差异 | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | PAE | ipsae | nearHS | cdr3HS | picdr | shape | hbonds | surf | ihyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `b01-019-114n75s` (rb01) | A75S+A114N | 2.94 | 0 | 0.6343 | 0.9085 | 0.80 | 0.87 | 4.344 | 0.6045 | True | 6 | 0.615 | **0.63** | 10.0 | 0.38 | 46.15 |
| `b01-q107l-75s` (rb01) | K53P+A75S+Q107L+L110Q+A114S+S115A | 2.62 | 0 | 0.6987 | 0.9128 | 0.84 | 0.89 | 4.131 | 0.7172 | True | 6 | 0.533 | **0.62** | 10.0 | **0.40** | 53.33 |
| `b02-046-110q23s` (rb02) | A23S+K53T+L110Q+S115A（046 家族） | 3.03 | 0 | 0.7000 | 0.9122 | 0.84 | 0.89 | 4.106 | 0.7153 | True | 6 | 0.571 | **0.60** | 9.0 | 0.38 | 50.00 |
| `b08-a75s93n` (rb03) | A75S+L93N+A114N | 2.78 | 0 | 0.6106 | 0.9084 | 0.80 | 0.87 | 4.175 | 0.6320 | True | 6 | 0.615 | **0.65** | 9.0 | 0.35 | 46.15 |
| `b09-019-114n23s` (rb05) | A23S+A114N | 3.08 | 0 | 0.6222 | 0.9079 | 0.80 | 0.87 | 4.344 | 0.6070 | True | 6 | 0.533 | **0.61** | 10.0 | 0.38 | 46.67 |
| `b10-q107l-75s93n` (rb06) | K53P+A75S+L93N+Q107L+L110Q+A114S+S115A | 2.64 | 0 | 0.6772 | 0.9113 | 0.82 | 0.88 | 4.179 | 0.6910 | True | 6 | 0.571 | **0.61** | 9.0 | 0.38 | **57.14** |
| `b11-b75n` (rb07) | K53P+A75N+Q107L+L110Q+A114S+S115A | 2.89 | 0 | 0.6945 | 0.9110 | 0.83 | 0.88 | 4.170 | 0.6988 | True | 6 | 0.533 | **0.61** | 10.0 | **0.40** | 53.33 |
| `b11-b75t` (rb07) | K53P+A75T+Q107L+L110Q+A114S+S115A | 2.82 | 0 | 0.6984 | 0.9110 | 0.84 | 0.89 | 4.195 | 0.7163 | True | 6 | 0.533 | **0.61** | 8.0 | **0.40** | 53.33 |
| `b12-019-114n75s93d` (rb07) | A75S+L93D+A114N | 3.12 | 0 | 0.7225 | 0.9145 | 0.83 | 0.89 | 4.000 | 0.7234 | True | 6 | 0.600 | **0.60** | 8.0 | 0.35 | 46.67 |

**边距排序（工程上更有用）**：`b10-q107l-75s93n` 的短板是 shape 0.61（+0.01）与 surf 0.38（−0.02），ihyd 57.14 有大余量；
`b08-a75s93n` shape 0.65 / surf 0.35 / ihyd 46.15（ihyd 余量最小，+1.15）；
`b12-019-114n75s93d` shape **0.60**（擦线）但 ipsae 0.7234 / surf 0.35 舒服、ihyd 46.67（余量 +1.67）。
反之 `b01-019-114n75s`（ipsae 0.6045）与 `b01-q107l-75s`、`b11-b75n`、`b11-b75t`（surf 正好 0.40）属于**擦线通过**，
同一序列换姿态很可能掉回 14/15（本 run 已多次观测到单点替换 ±0.05 的摆动）。

### 5.2 母本依赖 —— 本路线最重要的可复核约束
- `046 + 110Q` → shape **0.54**（picdr 0.381、ihyd 42.86 也掉）；`046 + 110Q + 23S` → **15/15**。
- `046 + 110Q + 114N` → shape 0.57（`b09`/`b02` 两次独立试都栽在 shape，与协调者 feedback-02 的"046 骨架不要用 114N"一致）。
- `019 + 114N`（0.64）→ `+75S` **0.63（15/15）**；`+93N` 0.65（在 75S 之上，`b08-a75s93n` 15/15）；`+23S` 0.61（15/15）；
  `+80S` 0.59；`+5S`/`+33T`/`+32K`/`+93D`/`+80N` 直接塌缩或 ≤13/15。
- **位置 75 是框架位（4.0 Å 界面外）**：在 019 母本上只有 **A→S** 抬 shape（A→T/N/Q/E 全在 0.55–0.57）；
  在 q107l 母本上 **A→S / A→N / A→T 都能过**（`b01-q107l-75s`、`b11-b75n`、`b11-b75t`，shape 均 0.61–0.62）。
- `019 + 114N + L93N` 单点（不带 75S）→ shape 0.57 且 picdr 0.44（失败）→ **93N 只在 75S 之上有效**（三重组合 shape 0.65）。

### 5.3 瓶颈分布（49 条完整评分）
失败项计数：`interface_shape_comp` **主导**（49 条里 **39** 条失败；14/15 的 25 条里 **24** 条只差它），其后
`interface_hydrophobicity`（11）、`percent_interface_cdr`（7）、`surface_hydrophobicity`（3）。
`sc_rmsd / clashes / ipsae / pdockq2 / pLDDT / ipTM / pTM / PAE / hbonds / nearHS / cdr3HS` 在完整评分里**从未单独成为失败项**。
→ 本靶点 route B 的正确打法就是"在已验证母本附近批量重采样序列，用 reward 筛 shape"，
  这与 r1b 的结论一致，本 run 把它量化到"单点效应 ±0.05、多数 14/15 只差 0.01–0.03"。

## 6 环境问题（如实记录）

### 6.1 `numbering` 子进程超时（本批最大测量损失）
`src/biology/numbering.py` 给 anarcii（torch CPU, ncpu=2）子进程 **120 s** 上限。宿主 load average 一度到 **53**
（本容器 route A 两条 reward 流 + 别的容器作业 + 我自己 6–10 个 MPNN 进程与 4 路 PyRosetta design 并发）时，
实测耗时 **178.9 / 187.7 / 190.9 / 191.3 / 198.6 / 206.0 / 209.7 / 215.8 s** → 进程 `status="timeout"`。
后果与补救：
- 22 条候选被记为 `error`（**geometry 从未计算，不是失败序列**）。reward 对同一 `--output` 目录内的 id（含 error）不重算，
  所以**必须换新 `--output` 目录 + 新 id** 才能重评（我用 `batch-b09.json` 重试 8 条、`batch-b12.json` 重试 6 条）。
- 已验证这条推理：`b01-019-114n23s(工具失败)` 与 `b09-019-114n23s(15/15)` 是**同一条序列**。
- 缓解：把 design 并发压到 4，reward 期间不起 MPNN/design 批量作业（见 `logs/sample*.log` 与 `designs/*/logs`）。

### 6.2 GPU 锁饱和 ≠ 显存饱和
11:1x 时本容器 `assets/locks/gpu-GPU-node006-2404-{0..7}.lock` **8 个全部被占**（占用者含本 run route A 的两条流与别的容器），
而 `nvidia-smi` 显示多张卡只占 1–2.5 GB。我第二条流 `reward-rb04`（`batch-b07.json`，12 条）`waiting_gpu` ≈8 min 没拿到卡；
为不浪费墙钟，我把它**终止**并换成当时期望收益更高的重试池 `reward-rb05`（`batch-b09.json`）。
`b07` 的 9 条序列随后以新 id 并入 `batch-b12`（`reward-rb07`）15 条**已全部评完**。
→ 本路线最终未测面：**`batch-b07.json` 的 12 条（含并入 b12 的 9 条中的对应序列）**，见 §8。

### 6.3 纪律
未修改任何历史 run / `assets/` / 凭证 / 原生会话日志；历史复用（母本姿态、历史候选序列）一律先 `cp` 到本 run
并把 `structure_file` 改写成**本 run 相对路径**；GPU 全部经 `tools.py` / `runtime.py::gpu_lease` 获取；
所有失败与 pending 如实记录，未编造成功。

## 7 逐条结果（自动生成，来源 `reward-*/metrics.json`）

判定用 `src/biology/reward.json` 的 15 条阈值重算（`scripts/make_result_tables.py`）。
**`error`（工具失败 22 条）单独成节，不计入"未过筛"**。
读法提醒：下面 `13/15 and below (22)` 这一节 = **15 条完整 15 项评分里失败 ≥2 项的**（10×13/15 + 5×≤12/15）
+ **7 条"指标不全"**（Stage I 短路的塌缩姿态，只剩 6 项 AF3 指标、缺 9 项界面/几何项，脚本按"缺失=未过"计入末尾 7 行）
→ 所以那 22 条 **= 15 条完整评分 + 7 条短路**，**不等于** 22 条完整评分。
`reward-rb04`（终止，无 `metrics.json`）不出现在任何表里，它的 12 条候选在 §8 单独列出。

<!-- generated by scripts/make_result_tables.py -->

### 15/15 (9)

- `b01-019-114n75s` (reward-rb01): sc=2.94 cl=0 pd2=0.6343 plddt=0.908470538243626 iptm=0.8 ptm=0.87 pae=4.344434625257754 ipsae=0.604519 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.63 hb=10.0 surf=0.38 ihyd=46.15
- `b01-q107l-75s` (reward-rb01): sc=2.62 cl=0 pd2=0.6987 plddt=0.9127506862281117 iptm=0.84 ptm=0.89 pae=4.130649889884835 ipsae=0.717248 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.62 hb=10.0 surf=0.4 ihyd=53.33
- `b02-046-110q23s` (reward-rb02): sc=3.03 cl=0 pd2=0.7 plddt=0.9121567439659252 iptm=0.84 ptm=0.89 pae=4.106033188851015 ipsae=0.715336 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.6 hb=9.0 surf=0.38 ihyd=50.0
- `b08-a75s93n` (reward-rb03): sc=2.78 cl=0 pd2=0.6106 plddt=0.9084163833805476 iptm=0.8 ptm=0.87 pae=4.175429589417722 ipsae=0.632044 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.65 hb=9.0 surf=0.35 ihyd=46.15
- `b09-019-114n23s` (reward-rb05): sc=3.08 cl=0 pd2=0.6222 plddt=0.9079229933899906 iptm=0.8 ptm=0.87 pae=4.344398153992902 ipsae=0.606992 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.61 hb=10.0 surf=0.38 ihyd=46.67
- `b10-q107l-75s93n` (reward-rb06): sc=2.64 cl=0 pd2=0.6772 plddt=0.9113284902981542 iptm=0.82 ptm=0.88 pae=4.17870498954958 ipsae=0.691038 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.61 hb=9.0 surf=0.38 ihyd=57.14
- `b11-b75n` (reward-rb07): sc=2.89 cl=0 pd2=0.6945 plddt=0.9110151300236408 iptm=0.83 ptm=0.88 pae=4.169999579177713 ipsae=0.698836 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.61 hb=10.0 surf=0.4 ihyd=53.33
- `b11-b75t` (reward-rb07): sc=2.82 cl=0 pd2=0.6984 plddt=0.9110361400189215 iptm=0.84 ptm=0.89 pae=4.195403217887752 ipsae=0.71631 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.61 hb=8.0 surf=0.4 ihyd=53.33
- `b12-019-114n75s93d` (reward-rb07): sc=3.12 cl=0 pd2=0.7225 plddt=0.9145443342776204 iptm=0.83 ptm=0.89 pae=4.000405392136234 ipsae=0.723383 nearHS=True cdr3HS=6 picdr=0.6 shape=0.6 hb=8.0 surf=0.35 ihyd=46.67

### 14/15 (25)

- `b01-019-110n114n` (reward-rb01): failed `interface_shape_comp`; sc=3.08 cl=0 pd2=0.6822 plddt=0.9108306565895136 iptm=0.83 ptm=0.88 pae=4.173514848013018 ipsae=0.695505 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.59 hb=6.0 surf=0.38 ihyd=50.0
- `b01-019-110q114n23s` (reward-rb01): failed `interface_shape_comp`; sc=3.19 cl=0 pd2=0.7346 plddt=0.9107480415290232 iptm=0.83 ptm=0.88 pae=4.155273604623434 ipsae=0.68685 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.57 hb=9.0 surf=0.35 ihyd=46.67
- `b01-019-110q114n75s` (reward-rb01): failed `interface_shape_comp`; sc=3.11 cl=0 pd2=0.6837 plddt=0.9107079754601226 iptm=0.82 ptm=0.88 pae=4.195119864214676 ipsae=0.685588 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.56 hb=8.0 surf=0.35 ihyd=46.15
- `b01-019-110q114n93d` (reward-rb01): failed `interface_shape_comp`; sc=3.13 cl=0 pd2=0.6761 plddt=0.9115319169027384 iptm=0.82 ptm=0.88 pae=4.205156475753623 ipsae=0.693562 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.57 hb=7.0 surf=0.35 ihyd=46.15
- `b01-019-114n80s` (reward-rb01): failed `interface_shape_comp`; sc=3.04 cl=0 pd2=0.666 plddt=0.9093435812411179 iptm=0.82 ptm=0.88 pae=4.277732890067191 ipsae=0.668917 nearHS=True cdr3HS=7 picdr=0.6 shape=0.59 hb=8.0 surf=0.37 ihyd=46.67
- `b02-035-110q23s` (reward-rb02): failed `interface_shape_comp`; sc=2.98 cl=0 pd2=0.6885 plddt=0.9101590737240076 iptm=0.83 ptm=0.88 pae=4.162545413738445 ipsae=0.696479 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.59 hb=8.0 surf=0.38 ihyd=50.0
- `b02-035-114n110q` (reward-rb02): failed `interface_shape_comp`; sc=2.89 cl=0 pd2=0.691 plddt=0.9102187529522909 iptm=0.83 ptm=0.88 pae=4.15367447993379 ipsae=0.696807 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.59 hb=7.0 surf=0.39 ihyd=50.0
- `b02-044-110q114n` (reward-rb02): failed `interface_shape_comp`; sc=2.99 cl=0 pd2=0.6864 plddt=0.9116596690307328 iptm=0.83 ptm=0.88 pae=4.207318099566553 ipsae=0.696728 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.56 hb=8.0 surf=0.4 ihyd=46.15
- `b02-046-110q114n23s` (reward-rb02): failed `interface_shape_comp`; sc=3.12 cl=0 pd2=0.7511 plddt=0.911862854442344 iptm=0.84 ptm=0.89 pae=4.075063474028251 ipsae=0.71906 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.59 hb=10.0 surf=0.38 ihyd=46.67
- `b08-a75e` (reward-rb03): failed `interface_shape_comp`; sc=2.87 cl=0 pd2=0.6193 plddt=0.9072915134370579 iptm=0.8 ptm=0.87 pae=4.3591788354444585 ipsae=0.60606 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.55 hb=9.0 surf=0.38 ihyd=46.15
- `b08-a75n` (reward-rb03): failed `interface_shape_comp`; sc=3.26 cl=0 pd2=0.6213 plddt=0.9073496226415094 iptm=0.79 ptm=0.86 pae=4.428397087909776 ipsae=0.614848 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.57 hb=9.0 surf=0.37 ihyd=46.15
- `b08-a75q` (reward-rb03): failed `interface_shape_comp`; sc=3.07 cl=0 pd2=0.6476 plddt=0.9086433286185762 iptm=0.81 ptm=0.88 pae=4.2406065451893 ipsae=0.637204 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.56 hb=8.0 surf=0.38 ihyd=46.15
- `b08-a75s33t` (reward-rb03): failed `interface_shape_comp`; sc=3.17 cl=0 pd2=0.6147 plddt=0.9070755314123761 iptm=0.8 ptm=0.86 pae=4.465810994683612 ipsae=0.601408 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.58 hb=8.0 surf=0.34 ihyd=50.0
- `b08-a75s40s` (reward-rb03): failed `interface_shape_comp`; sc=3.99 cl=0 pd2=0.6642 plddt=0.9059649834827749 iptm=0.8 ptm=0.87 pae=4.461458289497679 ipsae=0.607446 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.54 hb=9.0 surf=0.36 ihyd=46.67
- `b08-a75t` (reward-rb03): failed `interface_shape_comp`; sc=3.02 cl=0 pd2=0.6294 plddt=0.9077022180273714 iptm=0.8 ptm=0.87 pae=4.39060303833691 ipsae=0.629097 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.57 hb=9.0 surf=0.37 ihyd=46.67
- `b09-046-110q114n` (reward-rb05): failed `interface_shape_comp`; sc=3.02 cl=0 pd2=0.7027 plddt=0.9118036406619386 iptm=0.84 ptm=0.89 pae=4.104579949220778 ipsae=0.722068 nearHS=True cdr3HS=7 picdr=0.5625 shape=0.57 hb=7.0 surf=0.38 ihyd=50.0
- `b09-q107l-23s` (reward-rb05): failed `interface_shape_comp`; sc=2.68 cl=0 pd2=0.7042 plddt=0.911147799337435 iptm=0.84 ptm=0.89 pae=4.1788494718680305 ipsae=0.718161 nearHS=True cdr3HS=6 picdr=0.5 shape=0.59 hb=9.0 surf=0.4 ihyd=50.0
- `b10-019-114n75s93q` (reward-rb06): failed `interface_shape_comp`; sc=3.67 cl=0 pd2=0.7657 plddt=0.9132767343086361 iptm=0.84 ptm=0.89 pae=4.009008402418326 ipsae=0.733186 nearHS=True cdr3HS=5 picdr=0.5333333333333333 shape=0.56 hb=10.0 surf=0.34 ihyd=46.67
- `b10-019-114n75s93s` (reward-rb06): failed `interface_shape_comp`; sc=2.99 cl=0 pd2=0.6776 plddt=0.9125101606805294 iptm=0.82 ptm=0.88 pae=4.157516587411803 ipsae=0.696087 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.57 hb=9.0 surf=0.34 ihyd=46.67
- `b10-019-114n80t` (reward-rb06): failed `interface_hydrophobicity`; sc=2.99 cl=0 pd2=0.6571 plddt=0.9090332859848484 iptm=0.81 ptm=0.87 pae=4.302707290044747 ipsae=0.655638 nearHS=True cdr3HS=6 picdr=0.5625 shape=0.62 hb=10.0 surf=0.37 ihyd=43.75
- `b10-q107l-75s33t` (reward-rb06): failed `interface_shape_comp`; sc=3.04 cl=0 pd2=0.7682 plddt=0.912227509469697 iptm=0.85 ptm=0.89 pae=4.144501956823634 ipsae=0.732282 nearHS=True cdr3HS=6 picdr=0.6153846153846154 shape=0.58 hb=6.0 surf=0.39 ihyd=53.85
- `b11-035-110q` (reward-rb07): failed `interface_shape_comp`; sc=3.05 cl=0 pd2=0.74 plddt=0.9114379196217495 iptm=0.83 ptm=0.88 pae=4.163901864242731 ipsae=0.710582 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.56 hb=8.0 surf=0.39 ihyd=46.67
- `b11-a75s80t` (reward-rb07): failed `interface_shape_comp`; sc=3.02 cl=0 pd2=0.6544 plddt=0.9088409843823948 iptm=0.81 ptm=0.87 pae=4.334722046879603 ipsae=0.656486 nearHS=True cdr3HS=6 picdr=0.5333333333333333 shape=0.57 hb=9.0 surf=0.35 ihyd=46.67
- `b11-b75d` (reward-rb07): failed `interface_shape_comp`; sc=3.48 cl=0 pd2=0.7333 plddt=0.9105701182033096 iptm=0.82 ptm=0.88 pae=4.163598872196271 ipsae=0.695094 nearHS=True cdr3HS=5 picdr=0.5333333333333333 shape=0.58 hb=10.0 surf=0.4 ihyd=53.33
- `b12-019-114n56t57v` (reward-rb07): failed `interface_shape_comp`; sc=2.8 cl=0 pd2=0.647 plddt=0.9097530023640662 iptm=0.81 ptm=0.87 pae=4.279202962588898 ipsae=0.657884 nearHS=True cdr3HS=6 picdr=0.5714285714285714 shape=0.58 hb=10.0 surf=0.4 ihyd=50.0

### 13/15 and below (22)

- `b01-019-110q114n` (reward-rb01): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.58 surf=0.38 ihyd=43.75 ipsae=0.701185 sc=3.06
- `b01-019-110q114q` (reward-rb01): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.58 surf=0.38 ihyd=43.75 ipsae=0.707056 sc=3.81
- `b02-017-112s23s` (reward-rb02): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.56 surf=0.39 ihyd=43.75 ipsae=0.718578 sc=2.68
- `b02-044-110q` (reward-rb02): 2 failed `interface_shape_comp,surface_hydrophobicity`; shape=0.59 surf=0.42 ihyd=46.15 ipsae=0.691079 sc=3.01
- `b02-046-110q23s75s` (reward-rb02): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.58 surf=0.36 ihyd=43.75 ipsae=0.742675 sc=3.78
- `b02-046-23s75s` (reward-rb02): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.59 surf=0.39 ihyd=43.75 ipsae=0.674626 sc=3.79
- `b09-044-110q23s` (reward-rb05): 2 failed `percent_interface_cdr,interface_shape_comp`; shape=0.53 surf=0.4 ihyd=47.06 ipsae=0.729008 sc=3.75
- `b10-019-114n75s93t` (reward-rb06): 2 failed `percent_interface_cdr,interface_shape_comp`; shape=0.47 surf=0.35 ihyd=47.62 ipsae=0.722049 sc=3.3
- `b10-019-114n93n` (reward-rb06): 2 failed `percent_interface_cdr,interface_shape_comp`; shape=0.58 surf=0.37 ihyd=45.45 ipsae=0.608374 sc=3.09
- `b11-a75s56t57v` (reward-rb07): 2 failed `interface_shape_comp,interface_hydrophobicity`; shape=0.59 surf=0.38 ihyd=43.75 ipsae=0.605263 sc=2.78
- `b01-019-110q114h` (reward-rb01): 3 failed `percent_interface_cdr,interface_shape_comp,interface_hydrophobicity`; shape=0.53 surf=0.36 ihyd=42.86 ipsae=0.717828 sc=3.86
- `b02-017-23s75s` (reward-rb02): 3 failed `interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity`; shape=0.58 surf=0.41 ihyd=43.75 ipsae=0.709017 sc=3.73
- `b02-046-110q` (reward-rb02): 3 failed `percent_interface_cdr,interface_shape_comp,interface_hydrophobicity`; shape=0.54 surf=0.39 ihyd=42.86 ipsae=0.699629 sc=3.0
- `b09-017-110q112s` (reward-rb05): 3 failed `percent_interface_cdr,interface_shape_comp,surface_hydrophobicity`; shape=0.57 surf=0.42 ihyd=50.0 ipsae=0.676474 sc=3.5
- `b09-044-110q23s75s` (reward-rb05): 3 failed `percent_interface_cdr,interface_shape_comp,interface_hydrophobicity`; shape=0.56 surf=0.37 ihyd=42.86 ipsae=0.727807 sc=3.67
- `b08-a75d` (reward-rb03): 10 failed `sc_rmsd?,clashes?,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.548239 sc=None
- `b12-019-114n33t` (reward-rb07): 10 failed `sc_rmsd?,clashes?,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.583657 sc=None
- `b09-019-114n5s` (reward-rb05): 11 failed `sc_rmsd?,clashes?,external_iptm,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.519545 sc=None
- `b08-b75s93d` (reward-rb03): 14 failed `sc_rmsd?,clashes?,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.010959 sc=None
- `b10-019-114n80n` (reward-rb06): 14 failed `sc_rmsd?,clashes?,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.0 sc=None
- `b12-019-114n28n115p` (reward-rb07): 14 failed `sc_rmsd?,clashes?,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.105062 sc=None
- `b12-019-114n32k` (reward-rb07): 14 failed `sc_rmsd?,clashes?,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot?,cdr3_hotspot_contacts?,percent_interface_cdr?,interface_shape_comp?,interface_hbonds?,surface_hydrophobicity?,interface_hydrophobicity?`; shape=None surf=None ihyd=None ipsae=0.0 sc=None

### tool errors (22)

- `b01-019-114n23s` (reward-rb01): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b01-019-114n5s` (reward-rb01): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b01-q107l-23s` (reward-rb01): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b02-017-110q112s` (reward-rb02): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b02-035-110q` (reward-rb02): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b02-044-110q23s` (reward-rb02): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b02-044-110q23s75s` (reward-rb02): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b02-046-110q114n` (reward-rb02): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b08-a75s56t57v` (reward-rb03): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b08-a75s80t` (reward-rb03): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b08-b75d` (reward-rb03): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b08-b75n` (reward-rb03): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b08-b75t` (reward-rb03): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b09-035-110q` (reward-rb05): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b10-019-114n56t57v` (reward-rb06): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b10-019-114n75s28n` (reward-rb06): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b10-019-114n75s32k` (reward-rb06): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b10-q107l-75s80s` (reward-rb06): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b12-019-114n107l` (reward-rb07): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b12-019-114n40s` (reward-rb07): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b12-019-114n75s107l` (reward-rb07): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re
- `b12-019-114n93d` (reward-rb07): ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/re

### not yet measured in these outputs (0)

## 8 未评测 / 排队未跑（如实列出）

1. **`reward-rb04`（`candidates/batch-b07.json`，12 条）**：因 GPU 锁饱和在收尾前被终止，0 条被测。
   其中 9 条序列已以新 id 并入 `batch-b12.json`（`reward-rb07` 15 条已全部跑完），**其余 3 条从未送评**。
2. **`reward-rb07` 无 pending**：收尾前最后一条 `b12-019-114n75s93d` 已跑完并判定 **15/15**（见 §5.1）。
3. **从未送评的整批**（按下一轮优先级排序）：

| 文件 | 条数 | 内容 | 为什么没跑 |
|---|---|---|---|
| `candidates/batch-b06.json` | 15 | 3 条 error 重试 + 12 条 `sample19noniface-*`（只改非界面位的 MPNN 序列） | 被 error 重试池（b09/b12）挤掉；**下一轮最值得先补** |
| `candidates/batch-b03.json` | 12 | 046/044/017/035 母本上的第 3 个极性替换 | 在 b08/b10 证明"第 2 个 swap 就常把 shape 拉低"后优先级下调 |
| `candidates/batch-b05.json` | 8 | 对两条 shape 0.59（`b01-019-110n114n`、`b02-046-110q114n23s`）定向抬 shape（+107L/+32K/+106A） | 同上；`G106A` 有历史 ipsae −0.34 的反例 |
| `candidates/batch-b04.json` | 8 | `sample19noniface-*` 极小扰动（H32K、K56T+T57V…） | 同上 |
| 各 `sample*/` 库 | 528 条 | 22 个 MPNN 库（含 `sample19lock-*` 锁定 53K/114A、`sample19noniface-*` 只采非界面位） | 只投了其中 12 条；**剩余是下一轮最便宜的广度来源** |

## 9 下一步建议（给下一轮 route B）

1. **先补 error，再扩量**：本路线 22 条工具失败里已重试 error 派生序列 14 条，出了 3 条 15/15（`b09-019-114n23s`、`b11-b75n`、`b11-b75t`）→ 剩余未重试的（含 `batch-b06.json` 里的 3 条）
   应优先用**新 `--output` + 新 id** 重评；同时避免 reward 期间跑 CPU 密集作业（这是 6.1 的根因）。
2. **主攻已收敛的配方**：`q107l 母本 + A75{SNT} + 极性表面替换`，以及 `019 + A114N + {75S, 93N, 23S}`。
   下一步最该做的是 **位置 93 / 75 / 80 的饱和**（在 `q107l-75s` 与 `019-114n-75s` 两个已验证母本上，
   各位置只换**极性**残基、每次只动一个），目标是拉开 `shape` 与 `surf` 的擦线边距（`b10-q107l-75s93n` 已是边距最舒服的一条）。
3. **不要再做**：① 直接叠加两个"已验证良性"单点（非可加，反例 ≥4 组）；
   ② 用设计姿态当数值代理做筛选（官方值算在预测上，代理相关性弱）；
   ③ 把 `046` 骨架与 `114N` 组合（两次独立尝试都栽在 shape 0.57）；
   ④ 期望 5 位/80 位/33 位/32 位上的极性替换能普遍抬 shape（实测多为塌缩或 ≤0.59）。
4. **广度 vs 深度**：49 条完整评分的命中率 ≈ 18%（9/49），其中"已验证母本 ±1 个极性表面替换"的子集命中率最高。
   下一轮若时间有限，优先"在 3 个已验证 15/15 母本上做单点饱和"，其次才是未评的 528 条库。

## 10 证据索引

- 候选与来源：`candidates/batch-b01..b12.json`（b01 13 / b02 16 / b03 12 / b04 8 / b05 8 / b06 15 / b07 12 / b08 14 / b09 8 / b10 12 / b12 15）
  + 同名 `.provenance.json`；spec 与直构清单：`candidates/spec-b0*.json`、`candidates/items-b0*.json`
- 设计结构：`designs/<id>/design.pdb` + `design.design.json`（**全部先于对应评分存在**，`tools.py design`，seed 20260929）
- reward 原始记录：`reward-rb01/rb02/rb03/rb05/rb06/rb07/{request.json,metrics.json,reward-report.json,attempt-*/call.json}`
  与逐条 `candidates/<id>/{design.pdb,prediction.pdb,geometry/relaxed.pdb,ipsae/,numbering.json}`；`reward-rb04`（终止，无 metrics）
- MPNN 库：`sample*/sequences.json`（22 库 / 528 条，含 NLL 与突变）
- 只读复用的姿态：`poses/{M019,M046,M044,M017,M035,MQ107L}-pose.pdb`、`poses/anchor-histfix.pdb`、`poses/hist14.pdb`
  （母本序列核对见 `logs/mothers.json`；来源 run 见 §3 与 `candidates/*.provenance.json`）
- 分析/复核脚本：`scripts/{dump_history,score_watch,surface_exact,recheck_relaxed,validate_batch,build_batch,build_from_sequences,make_result_tables}.py`
  （`surface_report.py` 是 `surface_exact.py` 的前身，保留以说明"代理值 ≠ 官方值"的教训）
  中间产物：`logs/history-table.json`（188 条历史记录）、`logs/mothers.json`、`logs/mpnn-pool.json`、
  `logs/noniface-pool.json`、`logs/sample*.log`、`logs/reward-rb0*.log`
- 边界：历史 run/`assets/`/凭证/原生会话日志**只读**；GPU 全部经 `gpu_lease`；所有失败与 pending 如实记录。
