# route B result — Human ISG15 C78S / VHH 保守优化 + 近通过修复

- worker：`routeb-conservative-repair`（路线 B；**未启动任何下级 agent**）
- run：`/data/fenyiliu/kangti/runs/20261015-isg15-vhh-sft-wave1-001`
- 协议：`reward_version = germinal-af3-isg15-target-msa-screening-20261003`（`src/biology/reward.json` 未改动）
- 配置：**本 run 默认 context**，`calculator.jax_cache = assets/cache/jax`（共享缓存），fresh AF3
  （seed 20260929 / 10 recycle / 2 diffusion sample / buckets 384 / triton FA / templates none / target MSA）
  → PyRosetta relax → 15 条门控规则。逐条读数见各 `reward-*/metrics.json` 与 `reward-*/reward-report.json`。
- host：`GPU-node003`；软件时间 10:12–12:0x UTC。

> **模型筛选分数 ≠ 实验结合证据。** 本文所有数值都是 `tools.py reward` 的真实输出；
> 未执行 / 工具失败的批次单独列出，不并入通过率。没有编造通过。

---

## 1. 结论（TL;DR）

1. **做出 15/15 全过候选，并在本 run 默认配置下独立复现：**
   - **`mB04_m2-011_S99L`** = 历史 `m2-003`/`m2-011` 母本背景 + 单点 `S99L`
     → `reward-report.json: status=pass, failed_rules=[], unavailable_rules=[]`
     （`ifhyd 45.45 / sfhyd 0.38 / ipsae 0.7519 / sc_rmsd 4.88 / ipTM 0.88 / shape 0.70 / hbonds 10`）
   - **独立复现 2 次**（不同 `--output`、同一序列）：`reward-R3`、`reward-R4` → 均 `pass`，
     15 项读数与 `reward-B`（`mB04`）**逐位相同** → 本 run 配置下逐位确定性。
   - **第 2 条 15/15：`k01`** = 同一背景 + `S99L` + `H50A`
     （`ifhyd 47.83 / sfhyd 0.40 / ipsae 0.7493 / sc_rmsd 5.20 / ipTM 0.87 / shape 0.72 / hbonds 10`）
     —— `ifhyd` 余量更大（47.83），但 `sfhyd` 恰好压在 0.40 阈值、`sc_rmsd` 5.20 偏紧。
2. **§5 的 8 条母本我全部复核过读数**，其中 `m2-011-l11q` 在本 run **逐位复现历史值**
   （`reward-B/mB00`：`ifhyd 36.0 / sfhyd 0.40 / ipsae 0.7078 / sc 1.70 / ipTM 0.86 / shape 0.65 / hbonds 9`），
   历史 14/15（只差 `interface_hydrophobicity`）成立，可作为可靠基线：
   **本 run 的 `assets/cache/jax` + 本机 GPU 与 20261003 run 的读数逐位一致。**
3. **"只差一条规则"的修复规律（本轮最可复核的机械结论）：**
   `interface_hydrophobicity` 的分母是 **AF3 relax 后** B 链 4.0 Å 接触集合，不是设计坐标上的接触集合。
   在**同一 seq→AF3 吸引子**内抬 ifhyd 的可行手法极窄：
   - 从 `m2-011-l11q`（ifhyd 36.0, 界面 25 残基 9 疏水）出发，**唯一活下来的单点是 `S99L`**：
     它把界面重构成 22 残基、10 疏水（`Y60` 退出、`A43` 进入）→ **45.45**，且置信度不降反升（ipTM 0.86→0.88）。
   - 同背景上 `S53A`/`T100A`/`E104A`/`H50A`/`S33A`/`H97F`/`T100L` 等单点**全部掉进低置信吸引子**
     （ipTM 0.09–0.52、ipsae 0–0.53），13–15 项指标直接 `unavailable`。
   - 从 `m2-003-l11q`（13/15：ifhyd 41.67 + sfhyd 0.42）出发，**"只差一点"诱人但不可行**：
     只要在界面埋藏极性位（`E46/S53/T100/E104`）上做疏水替换（A/V/L），**12/12 全部崩**
     （ipTM 0.12–0.27）——即"再抬 +1 疏水就过线"的路径在本靶被姿态置信度封死。
4. **姿态与 ifhyd 的对冲不是绝对的**：`S99L` 是反例（ifhyd +9.4 且 ipTM +0.02）。
   所以通向 15/15 的现实路线是**在已知健康母本上找"重排界面但仍被 AF3 采信"的单点**，
   而不是靠叠加疏水点（叠加必崩，本轮再次复现 r1b 的结论）。
5. **工具/环境问题（如实记录，不构成科学阴性）：** 本容器 cgroup 32 GB，
   并发 AF3 ≥3（叠加同容器内 routeA 的 PyRosetta/AF3 作业）会触发 **OOM killer（返回码 -9）**；
   被 SIGKILL 的候选会被 `reward` 记为 `error` 且不再重试。为此我把并行度降到 1–2 条流，
   受影响批次换新 `--output` 重跑（见 §5）。

---

## 2. 方法

### 2.1 先复刻判定函数并校准（CPU 代理）
`proxy/proxy_scan.py`（`assets/envs/biology/bin/python` + PyRosetta/BioPython）**逐字调用**
`src/biology/geometry.py` 固定的上游函数（`germinal.utils.utils.hotspot_residues`，4.0 Å 重原子接触 +
`LayerSelector(pick_surface)`），在任何 A/B 复合物上复算 `interface_hydrophobicity /
surface_hydrophobicity / percent_interface_cdr`。

**校准（在真实 reward 产出的 `relaxed.pdb` 上，7/7 逐位相同）**：

| PDB（历史 run 的 relaxed 预测） | 代理复算 | reward 记录 |
|---|---|---|
| 20261003 `dev_M78L` | 25.0 / 0.3611 / 0.625 | 25.0 ✅ |
| 20261003 `dev_L11Q` | 26.09 / 0.3662 / 0.6522 | 26.09 ✅ |
| 20261003 `dev_D62E` | 26.09 / 0.3649 / 0.6522 | 26.09 ✅ |
| r1b `ctrl_seed_reference` | 26.09 / 0.3662 / 0.6522 | 26.09 / 0.37 / 0.6522 ✅ |
| r1b `rb_s05_S53A` | 33.33 / 0.3521 / 0.625 | 33.33 / 0.35 ✅ |
| r1b `rb_y02_S53A_H50A_S33A` | 40.0 / 0.3714 / 0.64 | 40.0 ✅ |
| r1a `rb_d13_A14S_A23S`（私有缓存那次） | 45.45 / 0.3662 / 0.5909 | 45.45 / 0.37 / 0.59 ✅ |

**校准边界（必须写清）**：代理在**设计坐标**上算出的值**不等于** reward 值（reward 算在 AF3 relax 后的结构上）。
例：`m2-003-l11q` 设计坐标 → ifhyd 43.48 / sfhyd 0.380，而 reward 记录 41.67 / 0.42。
所以代理只用于**枚举接触集合与排序**，最终判定一律以 `reward` 为准（`proxy/design_proxy.json`）。

### 2.2 界面分解（决定所有设计的依据）
用代理在母本**真实 relaxed 预测**上分解界面，得到"埋藏 vs 暴露"和疏水/极性两张名单：

| 背景 | ifhyd | n | 疏水界面位 | 极性界面位 | 埋藏界面位（改疏水不动 surface 分子） |
|---|---|---|---|---|---|
| seed（=9NN9，`bp_cd_ref`） | 26.09 | 23 | 37F 47W 101L 102W 103P 110W | 33S 35K 44E 45R 46E 50H 52T 53S 54T 58T 97H 99S 100T 104E 105K 106H 108D | 53, 101, 104 |
| `m2-003-l11q` | 41.67 | 24 | 37F 47W **60Y** **99L** 101L 102W 103P 105P 106P 108L | 33S 35K 44E 45R 46E 50H 52S 53S 54T 58T 62D 97H 100T 104E | 46, 53, 100, 101, 104 |
| `m2-011-l11q` | 36.00 | 25 | 37F 47W 101L 102W 103P 105P 106P 108L 110W | 33S 35K 44E 45R 46E 50H 52S 53S 54D 56K 57T 59H 97H 99S 100T 104E | 53, 97, 100, 101, 104 |
| **`mB04`（15/15）** | **45.45** | 22 | 37F **43A** 47W **99L** 101L 102W 103P 105P 106P 108L | 33S 35K 44E 45R 46E 50H 52S 53S 59H 97H 100T 104E | 53, 101, 104 |

关键结构事实：`S99L` 让界面从 25 残基缩到 22，`Y60` 退出、`A43` 进入 → 分子 +1、分母 −3 → 36.0→45.45。

### 2.3 设计生成（结构先于评分）
全部用 `python3 $ROOT/src/tools.py design --source <母本 PDB> --sequence <变体 B 链>`（PyRosetta
`mutate_residue` + 6 Å repack），母本用**历史 design.pdb**（`reuse/m2-011-l11q.design.pdb`、
`reuse/m2-003-l11q.design.pdb`）与 `reuse/seed-complex.pdb`。已核对：这些母本的 A 链与 seed 逐原子相同、
B 链 CA RMSD = 0.0 → 与 20261003 同一条骨架流水线。所有 `designs/<id>/design.pdb` 的 mtime **早于**
对应 reward 目录，未用 AF3 输出回填。
生成脚本：`mk_designs.py`、`mk_wave2.py`、`mk_wave3.py`、`mk_wave4.py`；候选 JSON：`cands/*.json`。
送评前用 `validate_cands.py` 逐条核对 A 链 == 抗原、B 链 == `sequence`、id/序列不重复（本轮借此抓到 1 处
序列-坐标错配与 1 处重复序列，均已在送评前修正）。

---

## 3. 15/15 候选（逐条读数 + 证据路径）

### 3.1 `mB04_m2-011_S99L`（第 1 条，3 次独立测量逐位相同）
- 序列（120 aa）：`QLQLVETGGGQVQAGGSLRLSCAASGRTFAGLSVKWFRQPPGAEREWVAHISSDGKTTHYADSVKGRFTISRDYDRNMVYLQMSSLKPEDTAVYYCHALTLWPEPPQLYWGQGIQVTVSS`
- 突变（相对 seed 9NN9）：`L11Q,T52S,T54D,S56K,S57T,S99L,K105P,H106P,D108L`（= 历史 `m2-011-l11q` + `S99L`）
- design：`workers/routeb-conservative-repair/designs/mB04_m2-011_S99L/design.pdb`
- 15 项：`sc_rmsd 4.88 / clashes 0 / pdockq2 0.8398 / plddt 0.9095 / ipTM 0.88 / pTM 0.86 / pae 5.281 /
  ipsae 0.7519 / near_hotspot True / cdr3_contacts 4 / picdr 0.5909 / shape 0.70 / hbonds 10 /
  sfhyd 0.38 / ifhyd 45.45`
- 证据（`status=pass, failed=[]`）：
  - `reward-B/reward-report.json` + `reward-B/metrics.json`（首次）
  - `reward-R3/reward-report.json` + `reward-R3/metrics.json`（独立复现 1，序列 sha 同）
  - `reward-R4/reward-report.json` + `reward-R4/metrics.json`（独立复现 2，15 项与首次逐位相同）

### 3.2 `k01`（第 2 条，ifhyd 余量更大）
- 序列：`QLQLVETGGGQVQAGGSLRLSCAASGRTFAGLSVKWFRQPPGAEREWVAAISSDGKTTHYADSVKGRFTISRDYDRNMVYLQMSSLKPEDTAVYYCHALTLWPEPPQLYWGQGIQVTVSS`
- 突变：`m2-011-l11q` + `S99L` + `H50A`
- design：`workers/routeb-conservative-repair/designs/k01_m2-011_S99L_H50A/design.pdb`
  （`cands/K2.json` 里 id `k01`；构建期目录名为 `n02_m2-011_S99L_H50A`，两者序列同一）
- 15 项：`sc_rmsd 5.20 / clashes 0 / pdockq2 0.8315 / plddt 0.9092 / ipTM 0.87 / pTM 0.86 / pae 5.271 /
  ipsae 0.7493 / near_hotspot True / cdr3_contacts 4 / picdr 0.6087 / shape 0.72 / hbonds 10 /
  sfhyd 0.40 / ifhyd 47.83`
- 证据：`reward-K3/metrics.json`（`status=pass`）
- 注意：`sfhyd` 恰好 = 0.40（阈值 `le 0.40`，通过但**零余量**）；`sc_rmsd` 5.20 也偏紧（阈值 < 6.0）。

---

## 4. 失败机制分析（近通过候选为什么过不去）

1. **`m2-003-l11q` 是"最像 15/15"的母本（13/15：ifhyd 41.67、sfhyd 0.42），但方向被双重封死。**
   - 它只差：`ifhyd ≥45`（+1 疏水即可，因为埋藏位 46/53/100/104 不计入 surface 分子）与 `sfhyd ≤0.40`（需 −2 个暴露 apolar）。
   - 实测：`S53A / S53V / T100A / T100V / E104A / E104L` 以及任意组合（含 `+V5T/M78T/A14S` 的表面极性化补偿）
     **全部塌到低置信分支**（ipTM 0.12–0.27、pae 13–15 Å、ipsae 0）→ 界面一旦被改动，AF3 就换吸引子。
   - 复现证据：`reward-A/metrics.json`（12/12 全部同一失败模式）。
2. **`m2-011-l11q` 的单点菜单同样极窄。** `reward-B/metrics.json`：`H50A` 0.17、`S53A`（ipsae 0.5255）、
   `S53A+S33A` 0.25、`S33A+H50A` 0.09、`H97F+S53A` 0.09、`T100L` 0.40 → 全部失败；
   **只有 `S99L` 保住健康姿态并把 ifhyd 顶过线**；再叠加 `H50A`（`k01`）仍健康。
3. **"叠加不增点"在本轮再次成立**：`S53A+H50A`、`S53A+S99L`、`S53A+V5T+M78T` 全部崩，
   而单点 `S99L` 与其 +`H50A` 双点存活。可用的组合方向是**同一化学策略（99 位疏水化 + 一个已被证明无害的小点）**，
   不是"多堆几个疏水位"。
4. **`interface_hydrophobicity` 与置信度的对冲不是硬约束，但概率很低**：本轮在 3 个背景、61 个设计里
   只找到 2 个"抬 ifhyd 且不掉置信度"的单点事件（`S99L`；`S99L+H50A`）。这解释了历史上"永远差一条"的现象。

---

## 5. 工具失败与不可用记录（不计入通过率）

| 产物 | 状态 | 原因 |
|---|---|---|
| `reward-R1/`、`reward-E/`、`reward-G2/`、`reward-K3` 之前的一次尝试 | **工具失败** | 并发 ≥3 个 AF3（叠加同容器 routeA 作业）→ cgroup OOM，AF3 被 SIGKILL（`returncode -9`），候选记为 `error` 且不重试 |
| `reward-C/`、`reward-R2/`、`reward-R3/attempt-01`、`reward-G/`、`reward-R3` 早期 | **未执行（waiting_gpu）** | GPU 租约被其他容器/同容器作业占满；后续换 `--output` 重跑 |
| `mB01_m2-011_S53A_S99L`（`reward-B`） | **工具失败** | `ValueError: Sequence numbering failed`（ANARCII）→ 该条无任何指标，**不构成阴性**；已用 `k20` 重跑 |
| `cands/K.json` 首次送评（`reward-K/attempt-01`） | **工具失败** | `Design coordinates do not match candidate and target sequences`（我给的 `k20` 序列与 design 坐标错配）→ 已修 `cands/K2.json` 并加 `validate_cands.py` 预防 |
| `cands/J.json` | **送评前拦下** | `s13` 与 `s09` 序列重复（`D62E+S33A+H50A` 同集合）→ 出 `cands/J2.json` |
| `reward-D/` | **工具失败** | 候选文件为空（我的拆分脚本 bug）→ 未计分 |

---

## 6. 产物索引

- 代理与校准：`proxy/proxy_scan.py`（含校准命令）、`proxy/design_proxy.json`（24 个设计的代理读数）
- 候选 JSON：`cands/panel-01.json`（wave1，24）、`panel-03.json`（seed 家族 16）、`panel-04.json`（15/15 邻域 21）、
  `cands/{A,B,R1,R2,R3,G,H,I,J2,K,K2,K2a,K2b}.json`（实际送评文件）
- 设计坐标：`designs/<id>/design.pdb` + `design.design.json`（含 mutation 列表与 Rosetta 局部能量）
- reward 输出：`reward-{A,B,C,E,G2,K3,R1,R3,R4}/`（各含 `metrics.json`、`reward-report.json`、`attempt-NN/invocation.json`、逐候选 `candidates/<id>/{prediction.pdb,ipsae/,geometry/relaxed.pdb}`）
- 复用母本：`reuse/{seed-complex.pdb,m2-011-l11q.design.pdb,m2-003-l11q.design.pdb,rb_s05_S53A.design.pdb,rb_x15_H50A.design.pdb,rb_q06_S33A_H50A.design.pdb,rb_y02_*.design.pdb}`
- 脚本：`mk_designs.py`、`mk_wave2.py`、`mk_wave3.py`、`mk_wave4.py`、`validate_cands.py`、`status.py`、`report_table.py`

---

## 7. 下一步建议

1. **把 `ifhyd` 余量做厚**：`k01`（47.83）已比 `mB04`（45.45）多 2.8 个百分点；值得在 `S99L` 基础上继续找
   "又抬 ifhyd 又不动 `sfhyd`"的单点（优先 `S99L+50/53` 之外的埋藏位组合，且每次只加一点、单独送评）。
2. **`sfhyd` 是下一个卡点**：`mB04` 0.38、`k01` 0.40（零余量）。候选方向是在**非界面暴露面**做极性化
   （`V5T/M78T/A30S/A43S/Y80S` 一族），但要**单点单独测**——本轮 `m2-003` 背景上做表面极性化补偿时随界面改动一起崩，
   无法区分是界面改动还是表面改动导致。
3. **`m2-011-l11q` 背景是最有产出的骨架**：建议围绕它做 `sample`（ProteinMPNN，CDR `26..33,51..58,97..109`）
   的窄温采样，再用本报告 §2.2 的界面分解筛"埋藏界面极性位→疏水"提案，只在单点上送评。
4. **不要在 `m2-003-l11q` 上继续叠加**：本轮 12/12 崩溃已证明该背景对界面改动零容忍。
5. **工程**：reward 并发上限实测受 cgroup 32 GB 约束（≥3 个 AF3 触发 OOM，候选被永久记为 error）；
   批量送评应 ≤2 条流，并在送评前跑 `validate_cands.py`。
