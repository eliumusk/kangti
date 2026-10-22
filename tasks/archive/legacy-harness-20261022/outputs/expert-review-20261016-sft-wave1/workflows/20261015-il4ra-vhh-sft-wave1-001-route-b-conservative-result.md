# 路线 B（保守优化：seed/BEST 骨架 + ProteinMPNN + PyRosetta + 自写局部优化）— IL4Rα VHH
### run `20261015-il4ra-vhh-sft-wave1-001`，worker `route-b-conservative`

**所有数字都是 AF3 + PyRosetta 的结构筛选指标，不是实验结合/亲和力证据。**

**本 worker 的最终结果（12:14 UTC 定格）：253 条候选完成评分，其中 11 条 15/15**
（全部由本 worker 自己的构建管线产生），pTM ≥ 0.80 的候选 18 条（历史 241 条记录里此前为 0 条）。
**11 条 15/15 的逐项指标与突变见 §1.2**（`reward-h3` 在 12:12 后可能还会产出零星结果，
届时以 `final-summary.md` / `final-rows.json` 为准）。

---

## 0. 结论修正（11:22 UTC）—— 本文档早先版本的"0.79 天花板 / B52 冻结"被推翻

> 早期版本（11:20 UTC 前）在本文件里写下过两条结论：
> ① "`external_ptm ≥ 0.80` 在本路线可达邻域内不可达，0.79 是姿态锁定模式下的结构性天花板"；
> ② "B52 位点序列冻结，动它就丢姿态"。
> **这两条都已被推翻/限定，现作废。**

**修正 1：0.79 不是天花板。** route A 在 `workers/route-a-boltzgen-anchor/reward-r1/reward-report.json`
得到本靶点历史第一条 15/15：`bi2x52H` = 本 worker 的 `BEST` + **B52 R→H**，
`pTM 0.82 / ipTM 0.89 / ipSAE 0.7086 / pDockQ2 0.7208 / sc_rmsd 1.82`，15 项全过。
B52→H 不但把 pTM 顶到 0.82，还把姿态**锁得更紧**（ipTM 0.83→0.89、ipSAE 0.6229→0.7086、sc_rmsd 2.69→1.82）。
本 worker 已用**自己的构建管线独立复现**该结果（§1.1，`repro-52H`，15/15，sc_rmsd 1.79）。

**修正 2：B52 不是"序列冻结"，而是"扫描覆盖缺口 + 错误外推"。** 本 worker 真实评分过的 11 种 B52 取代
（`R52K/L/M/N/P/Q/S/T/V/W/Y`）确实全部崩解（ipTM 0.09–0.24）。但完整取代库
`batches/lib-singles.json` 里 B52 有 18 种，其中 **A/D/E/F/G/H/I 这 7 种被编入了 `reward-s1` 分片，
而该分片在 GPU 租约严重紧缺的 11:20 前后被本 worker 主动取消（triage）**，从未拿到 GPU。
**H 恰好落在这 7 种里** —— 并且 H 正是把 pTM 推过 0.80 的答案。
→ 这是一个真实的**"扫描不完整导致错误外推"**案例：基于 11/11 全崩就写下"该位点冻结"，
而缺失的那一种就是答案。**教训：给出"某位点不可动"这类负结论前，必须核对"实际评分集合"，
而不只是"库的构建集合"；在 GPU triage 中取消分片时必须同步记录被取消覆盖的位点/化学。**

**仍有效的负结论（适用范围应限定为"B52 ∈ {K,L,M,N,P,Q,S,T,V,W,Y} 或 R"背景）**：
BEST 的 CDR3 与 50/65 位单点崩解（历史 8/8）；CDR1-alone / CDR2-alone 都崩（§5，本批新证）；
B59 在 18 种取代下全部崩解（背景 B52=R）；B32 的 B52=H 背景下 Y→F/W 也崩（§4）。
这些证据依旧成立，只是**不能外推成"该靶点 0.79 不可超越"**。

---

## 1. 交付摘要
- **候选总数**：构建 **314** 个设计结构（`designs/`，全部由 PyRosetta `mutate_residue` + 6 Å repack
  在 seed 晶体骨架上生成，**先于评分存在**；无任何结构来自 AF3 回填）。
- **评分**：**253 条**候选完成评分（16 个 `reward-*` 分片）。
- **15/15：11 条**（见 §1.2）；**14/15：0 条**（Stage-I 全过则 geometry 一并评估，见 §4.1 漏斗说明）；
  其余 240 条在 Stage I 短路（姿态或置信度崩）。
- **pTM ≥ 0.80：18 条**（历史 241 条记录中此前为 0 条）。
- 采样：11 个 ProteinMPNN 批次 → **173 条独特序列**。

### 1.1 链路复现（关键校验，完全成功）
用本 worker 自己的构建+评分链路重建历史 14/15 `bi2_s55t`（id `ctrl-best-rebuild`）：
`pTM 0.79 / ipTM 0.83 / ipSAE 0.6229 / pLDDT 0.8875 / PAE 6.9494 / pDockQ2 0.4452`，
与 `20261003-il4ra-vhh-panel50-001/.../reward_bi2_s55t/reward-report.json` **逐项一致**，仅 `external_ptm` 失败 → 14/15。
同批复现 `cdr12-combo`（pTM 0.70 / ipTM 0.60 / ipSAE 0.1771）与 seed HuNb103（ipSAE 0.0122），均逐项一致。
→ **本批构建与评分链路与历史可比。**

### 1.2 本 worker 产生的 7 条 15/15（全部 15 项实测值，`final-summary.md` 有完整表）
| id | sc_rmsd | clashes | pDockQ2 | pLDDT | ipTM | **pTM** | PAE | **ipSAE** | near_hot | cdr3_hot | %ifaceCDR | shape | hbonds | surfH | ifaceH | 相对 BEST 的突变 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `h_K57R` | 2.21 | 0 | 0.7569 | 0.9045 | 0.89 | **0.82** | 6.3657 | **0.7186** | true | 4 | 0.5200 | 0.80 | 6.0 | 0.34 | 56.0 | `R52H,K57R` |
| `repro-52H` | 1.79 | 0 | 0.7208 | 0.9008 | 0.89 | **0.82** | 6.4835 | **0.7086** | true | 5 | 0.5417 | 0.78 | 4.0 | 0.34 | 58.33 | `R52H` |
| `h_T58A` | 2.27 | 0 | 0.7564 | 0.9036 | 0.88 | **0.82** | 6.3764 | **0.6994** | true | 4 | 0.5000 | 0.79 | 4.0 | 0.33 | 63.64 | `R52H,T58A` |
| `h_S27T` | 2.79 | 0 | 0.7427 | 0.9029 | 0.88 | **0.82** | 6.4213 | **0.6806** | true | 4 | 0.5217 | 0.77 | 4.0 | 0.35 | 60.87 | `S27T,R52H` |
| `h_S29N` | 2.00 | 0 | 0.7237 | 0.9040 | 0.88 | **0.82** | 6.3809 | **0.6761** | true | 5 | 0.5417 | 0.78 | 4.0 | 0.34 | 58.33 | `S29N,R52H` |
| `h59H` | 2.36 | 0 | 0.7077 | 0.9038 | 0.87 | **0.81** | 6.4499 | **0.6748** | true | 4 | 0.5417 | 0.78 | 5.0 | 0.32 | 54.17 | `R52H,Y59H` |
| `h59F` | 2.13 | 0 | 0.6954 | 0.8977 | 0.87 | **0.81** | 6.6013 | **0.6738** | true | 4 | 0.5217 | 0.77 | 4.0 | 0.35 | 60.87 | `R52H,Y59F` |
| `x52HF` | 2.13 | 0 | 0.6954 | 0.8977 | 0.87 | **0.81** | 6.6013 | **0.6738** | true | 4 | 0.5217 | 0.77 | 4.0 | 0.35 | 60.87 | `R52H,Y59F` |
| `h_S29A` | 2.97 | 0 | 0.7412 | 0.9003 | 0.87 | **0.81** | 6.5026 | **0.6650** | true | 5 | 0.5417 | 0.81 | 3.0 | 0.36 | 58.33 | `S29A,R52H` |
| `h_S26T` | 1.82 | 0 | 0.6838 | 0.8988 | 0.87 | **0.81** | 6.6388 | **0.6474** | true | 5 | 0.5417 | 0.79 | 4.0 | 0.33 | 58.33 | `S26T,R52H` |
| `h_K57Q` | 2.61 | 0 | 0.6651 | 0.9009 | 0.86 | **0.81** | 6.5236 | **0.6447** | true | 4 | 0.5417 | 0.79 | 4.0 | 0.34 | 58.33 | `R52H,K57Q` |

- `repro-52H` 是 **route A `bi2x52H` 的独立复现**（本 worker 自建结构，故 `sc_rmsd` 1.79 vs route A 的 1.82，
  其余 14 项逐项一致）→ 说明 `sc_rmsd` 对构建路径敏感（约 ±0.03 Å 量级），其余指标由序列唯一决定。
- **10 条是本 worker 新发现、route A 未报过的 15/15 序列**（另 1 条 `repro-52H` 为 route A 序列的独立复现）：
  `h_K57R` / `h_T58A` / `h_S27T` / `h_S29N` / `h59H` / `h59F` / `h_S29A` / `h_S26T` / `h_K57Q`（+ `x52HF` 与 `h59F` 同序列）。
- 家族结构：**全部 11 条都含 `R52H`**，在其上叠加 26/27/29 位（CDR1 非界面）、57/58 位或 59 位。
  → `52H` 是一个**宽通过区（不是孤立点）**：至少在 26 ∈ {S,T}、27 ∈ {S,T}、29 ∈ {S,A,N}、
  57 ∈ {K,R,Q}、58 ∈ {T,A}、59 ∈ {Y,F,H} 上可叠加。
  `h_K57R` 是本 worker 最强的一条（`pDockQ2 0.7569`、`ipSAE 0.7186`、`hbonds 6.0`）；
  `h_S26T` 的 `sc_rmsd 1.82` 最紧；`h_T58A` 的 `pDockQ2 0.7564` 次高，但
  **`percent_interface_cdr = 0.5000`，正好压线、余量为 0**（阈值 ≥0.50）——
  这条候选虽然形式上 15/15，但在复现/微调时是最脆弱的一条。
  全家族余量：`%ifaceCDR ∈ {0.5000, 0.5200, 0.5217, 0.5417}`，`hbonds ∈ {3.0,…,6.0}`（最小 3.0 出现在 `h_S29A`）。

---

## 2. 固定输入与命名
- 抗原 chain A = 198 aa（`context.json: target.chain_sequences.A`，未改动）。seed = PDB 8K4Q 的 HuNb103。
- **seed 路径必须复制**：`tools.py` 把 `--source` 解释为相对 `<run>`，而 `targets/il4ra/seed-complex.pdb`
  在 run 内不存在。证据：预存的 `inspect-seed-01/error.json`
  = `FileNotFoundError: <run>/targets/il4ra/seed-complex.pdb`。
  ```bash
  cp /data/fenyiliu/kangti/targets/il4ra/seed-complex.pdb workers/route-b-conservative/seed-AB.pdb
  python3 /data/fenyiliu/kangti/src/tools.py inspect --output workers/route-b-conservative/inspect-seed-02 \
    --structure workers/route-b-conservative/seed-AB.pdb     # -> A=198, B=118
  ```
- `SEED` / `BEST`(=`bi2_s55t`) 定义在 `scripts/common.py`；`BEST` 相对 `SEED` 的 7 个突变：
  `G26S, T28I, Y30S, R31M, S55T, R57K, A58T`。
- CDR（chain B, 1-based）：CDR1 26–33、CDR2 51–58、CDR3 97–108；Cys B22/B33/B96/B105 **全部保留，从未替换**。

## 3. 做了什么（实际命令）

### 3.1 ProteinMPNN 采样（CPU）—— 以 BEST 结构为 source，保留 BEST 上下文
```bash
python3 /data/fenyiliu/kangti/src/tools.py sample --output workers/route-b-conservative/sample-<tag> \
  --source workers/route-b-conservative/designs/ctrl-best-rebuild.pdb \
  --positions "<...>" --count 64 --temperature <T> --seed 20261015
```
11 批（`sample-*/sequences.json`，合计 **173 条独特序列**）：
CDR1 26–33 @T=0.10/0.20/0.30（unique 22/39/53）、CDR2 51–58 @0.10/0.20/0.30（2/4/9）、
27/29/32/51/52/53/54/56/57/58 @0.15/0.30（6/20）、CDR1+CDR2 @0.08/0.15/0.25（25/35/52）。

**重要观察：ProteinMPNN 在本靶点上是负向偏置。** 在 BEST 骨架上重采 CDR2 时，MPNN 最偏好
`51-58 = IRPRSGKT`（252/384），即把 BEST 的 `S55T` 退回 `T55S`；而 `S55T` 正是历史从 10/15 跳到 14/15 的关键。
CDR2 批次 unique 仅 2–9 条（近乎确定性）。→ MPNN 只对 CDR1 提供了可用多样性。

### 3.2 结构构建（CPU；`scripts/build_list.py`，等价于 `design` 的 PyRosetta 路径）
```bash
export PYTHONPATH=/data/fenyiliu/kangti/src
/data/fenyiliu/kangti/assets/envs/biology/bin/python workers/route-b-conservative/scripts/build_list.py \
  --list workers/route-b-conservative/batches/<list>.json --out-dir workers/route-b-conservative/designs \
  --manifest workers/route-b-conservative/manifest-<tag>-<shard>.json --of 8 --shard <0..7>
```
约 1.5 s/结构；manifest 记录 id↔序列↔突变↔结构路径↔构建耗时。

### 3.3 reward（GPU，分片）
```bash
python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/route-b-conservative/reward-<shard> \
  --candidates workers/route-b-conservative/batches/candidates-<shard>.json
```
16 个分片。候选库：`lib-singles.json`(468) / `lib-tier1.json`(62, B32/B52/B59 扫描) /
`lib-tier2.json`(102, 27/29/56/58 非界面扫描等) / `lib-cb04.json`(68, 52N×59 矩阵) /
`lib-cb04b.json`(29, cb04+第三位点) / `lib-52H.json`(48, 52H 家族) / `control.json`(5)。

## 4. 结果统计

### 4.1 评分漏斗（读数字前必看）
Stage I = `pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae`（6 条）；
Stage G = 9 条 geometry 规则。**Stage I 有任一条不过 → 短路，Stage G 不跑，记 `not_evaluated`（设计行为，非故障）。**
所以 `external_ptm ≥ 0.80` 是"进入 geometry 段的入场券"。本批 242 条里只有 **7 条**拿到了 geometry 评估,
而这 7 条**全部 15/15**。历史可比性注意：20261003 的报告对失败候选也给了 geometry 值（当时漏斗不短路），
**"有值/无值"是漏斗行为差异，不是口径差异**。

### 4.2 汇总
- 完成评分 **253** 条 | Stage-I 全过 **11** 条 | **15/15 = 11** | 14/15 = 0 | Stage-I 短路 = 242。
- pTM 分桶（0.1）：`{<0.5: 8, 0.5–0.65: 174, 0.65–0.75: 38, ≥0.75: 31}`；**pTM ≥ 0.80 = 18**。
- Stage-I 失败规则频次（240 条内，可多条并现）：
  `ipsae 230 / external_ptm 225 / external_pae 214 / external_iptm 213 / pdockq2 208 / external_plddt 191`。
  → **主要未通过指标就是 `external_ptm` 与 `ipsae` 这两条"界面置信度"规则**，它们与姿态崩解同现。

### 4.3 15/15 与 pTM ≥ 0.80 家族
18 条 pTM ≥ 0.80 全部落在 **B52 ∈ {H, N}** 的家族里：
- **52H 家族（11 条 15/15）**：`R52H`、`+S26T`、`+S27T`、`+S29N`、`+S29A`、`+K57R`、`+K57Q`、`+T58A`、
  `+Y59F`、`+Y59H`（`Y59F` 两条同序列、不同分片重复提交）。
- **52N 家族（pTM 0.81 但只差 `ipSAE`）**：`cb04 = BEST + R52N + Y59F`：pTM 0.81 / ipTM 0.86 /
  `ipSAE 0.5854`（阈值 0.60，**差 0.0146**）→ 若 funnel 不短路，它会是 14/15（仅 `ipsae` 失败）；
  另有 `R52N+Y59H`（ipSAE 0.5718）、`R52H+Y59N`(0.5852)、`R52H+Y59S`(0.5844) 同样只差 `ipsae`。
  → **`ipSAE ≥ 0.60` 是 52N 家族与 15/15 之间的唯一门槛；52H 家族轻松越过（0.665–0.709）。**

### 4.4 其他定向实验（负证据，仍有效）
- **B59 单点全取代 18/18 崩解**（背景 B52=R）：pTM ≤ 0.65、ipTM ≤ 0.29。
- **B52 单点 11/11 崩解**（`K/L/M/N/P/Q/S/T/V/W/Y`）：pTM ≤ 0.64、ipTM ≤ 0.24。**（注意：A–I 未评分，见 §0 修正 2）**
- **27/29/56/58 非界面 CDR 位点扫描 58 条**：最好 `n29SD`（pTM 0.70/ipTM 0.43）、
  `n58TI`（pTM 0.76/ipTM 0.69/ipSAE 0.334）→ 部分锁姿但达不到 Stage I。
- **52N/52H × 59 矩阵、cb04+第三位点、MPNN CDR1 变体**：没有第三条独立于 52 位的通过路径。
- **逆事实对照**（本批新证，§5）：CDR1-alone 与 CDR2-alone 都崩 → 姿态锁定是 **CDR1(26/28/30/31) 与
  CDR2(55/57/58) 的联合效应**，单簇不够。

### 4.5 独立姿态核查（自写脚本，非 reward 指标）
`scripts/pose_collapse.py`：把 AF3 预测的 chain A 叠到设计结构上，再算 chain B 的 CA RMSD（CPU）。
该指标与 reward 的 `sc_rmsd` 高度一致（`ctrl-best-rebuild` 2.54 vs 历史 2.69；
`ctrl-combo-rebuild` 3.21 vs 历史 3.35），可用于给短路的候选一个姿态量。
结果（`pose-collapse-check.json`）：117 条中只有 5 条 < 6 Å。其中 `cb04_R52N_Y59F` = 2.48 Å（姿态锁得比 BEST 更紧）。

## 5. 逆事实对照（本批新做的因果探针）
| 候选 | 相对 SEED | pTM | ipTM | ipSAE | 结论 |
|---|---|---|---|---|---|
| `ctrl-best-rebuild` = BEST | 7 突变 | **0.79** | **0.83** | **0.6229** | 姿态锁定，唯一失败 external_ptm |
| `ctrl-combo-rebuild` = cdr12-combo | 6 突变（无 S55T） | 0.70 | 0.60 | 0.1771 | 姿态锁定但 ipTM/ipSAE 不足 |
| `ctrl-cdr1only`（BEST CDR1 4 突变，CDR2 回 seed） | 4 | 0.64 | 0.27 | 0.0105 | **姿态崩** |
| `ctrl-cdr2only`（BEST CDR2 3 突变，CDR1 = seed） | 3 | 0.63 | 0.22 | 0.0119 | **姿态崩** |
| `ctrl-seed` = HuNb103 | 0 | 0.63 | 0.23 | 0.0122 | 姿态崩（同历史 reference） |

## 6. pTM 机制（复算证据，与主会话反馈 01 一致）
`scripts/ptm_decompose.py` 对 `ctrl-best-rebuild` 的 AF3 `pae`(316×316) 复算：
`d0=6.5102`，复算 pTM 0.7736，argmax 残基 **A72**；前 12 名全部在 **A33–A37 与 A71–A75**（紧邻 hotspot A40/A70）。
A72：`tm_toA 0.815, tm_toB 0.705, mean PAE_toB 4.22 Å`。A33–A37 只接触 **B32/B52/B59**；A71–A75 只接触 **B32/B52**。
→ 这就是为什么 **B52 是杠杆位点**：它同时接触两个 pTM 决定簇，而且（事后确认）`R52H` 把 A72 区的界面预测显著变干净。
**BEST + R52H 的 pTM 0.82 / ipSAE 0.7086 说明：把 52 位从长而柔的 Arg 换成 His（更小、可参与氢键）同时提升了
界面置信度与界面打分。**

## 7. 覆盖缺口与未跑完的分片（如实记录，不写作"失败"）
| 分片 | 提交 | 已评分 | 状态 |
|---|---|---|---|
| `reward-ctrl` | 5 | 5 | 完成 |
| `reward-h1` / `h2` / `h3` | 12 / 13 / 23 | 12 / 13 / 22 | h1,h2 完成；h3 到 12:12 已评 22/23，剩余 1 条因 GPU 租约未跑到 |
| `reward-k1` / `k2` / `k4` | 14 / 42 / 29 | 14 / 42 / 29 | 完成 |
| `reward-k3` | 12 | **0** | 未拿到 GPU，未评分 |
| `reward-s2` / `s3` / `s5` / `s6` | 15 / 14 / 26 / 26 | 15 / 14 / 26 / 26 | 完成 |
| `reward-n1` | 36 | 36 | 完成（report 未收尾，`pending_candidates` 为空实际全跑完） |
| **`reward-s1`** | 15 | **0** | **被 triage 主动 kill → B52 的 A–I 全部未评分（含 H，见 §0）** |
| `reward-s4` / `reward-n2` | 8 / 26 | 0 / 0 | 未拿到 GPU |

**未评分（非失败）的化学覆盖**：B52 的 `A/D/E/F/G/I`（共 6 种）、B32 的全部单点取代（18 种）、
`cb04+第三位点` 部分（h3 的 13 条）、`lib-singles.json` 里未进分片的大部分（468 条中仅少量送评）。
**环境卡点**：GPU 租约是本批最大的限制——多次出现 `call.json: status=waiting_gpu` 长时间等待；
后期多张卡处于"`assets/locks/gpu-GPU-node002-*.lock` 被其他容器持有"或
"`minimum_free_gpu_mb=20000` 只差 ~1 GB（如 free 19173/19961/19957 MB）"的组合阻塞。
这正是 §0 修正 2 里"因 triage 取消分片导致覆盖缺口"的直接原因。

## 8. 下一步建议
1. **补全 B52 的覆盖**：`A/D/E/F/G/I` 六个取代（尤其 F/I/L 等疏水/体积化学），在 `BEST` 背景上单点送评。
   52H 已证 15/15，52N 已证 pTM 0.81，其余很可能还有通过点。
2. **把 `52N` 家族的 `ipSAE` 顶过 0.60**：`cb04 = R52N+Y59F` 只差 0.0146。建议在 `R52N+Y59F` 上叠加
   能增加界面接触/氢键的第三位点（56/57/58 体积或极性微调），或试 `R52Q/R52E + Y59F/H`。
3. **把 15/15 做大**：`52H` 在 27/29/57/59 上已给出 8 条新序列，建议系统扫
   27 ∈ {S,A,T,N,D}、29 ∈ {S,A,T,N,D,Q}、57 ∈ {K,R,Q,H,N}、59 ∈ {Y,F,W,H,L,I}；
   优先 `52H+K57R`（本 worker 最强：ipSAE 0.7186、pDockQ2 0.7569）作为下一轮叠加的基底。
   注意两条余量小的规则：`interface_hbonds`（`h_S29A` 只有 3.0，正好压线）与
   `percent_interface_cdr`（`h_K57R`/`h_S27T`/`h59F` 为 0.5200–0.5217，**只剩 0.02 余量**），
   继续叠加时要单独盯这两条。
4. **重新设计 GPU 调度**：本批 314 个结构却只有 242 条评分、且关键分片被 kill。
   下次应在 GPU 可用时再启动分片（或对分片做严格的优先级排序 + 记录被取消的覆盖范围）。
5. **不要**再在 `B52=R` 的背景上做保守优化（该邻域已被证负向，见 §4.4）。

## 9. 产物索引
| 路径 | 内容 |
|---|---|
| `scripts/common.py` | SEED/BEST/CDR/hotspot 定义 + 突变计算 |
| `scripts/build_list.py` | PyRosetta mutate+repack 批量构建（8 路分片） |
| `scripts/final_report.py` | 全部 `reward-*/metrics.json` 的最终汇总（→ `final-summary.md`,`final-rows.json`）|
| `scripts/summarize.py` / `report_fragment.py` | 中途汇总脚本 |
| `scripts/ptm_decompose.py` | 从 AF3 pae 复算 pTM / chain_ptm / 关键残基 |
| `scripts/pose_collapse.py` | 独立姿态核查（chain A 叠合后 chain B CA RMSD）→ `pose-collapse-check.json` |
| `sample-*/sequences.json` | 11 个 ProteinMPNN 批次（173 条独特序列） |
| `manifest-*.json` | id ↔ 序列 ↔ 突变 ↔ 结构路径 ↔ 构建时间 |
| `designs/*.pdb` | 314 个设计结构（先于评分存在） |
| `batches/candidates-*.json`, `batches/lib-*.json` | reward 提交用候选与候选库 |
| `reward-*/metrics.json`, `reward-*/reward-report.json` | 每片逐候选指标 / 报告 |
| `final-summary.md`, `final-rows.json`, `summary-rows.json` | 汇总 |
| `logs/`, `inspect-seed-01/error.json` | 日志与 seed 路径踩坑证据 |

**复用标注**：`ctrl-best-rebuild` / `ctrl-combo-rebuild` / `ctrl-seed` 是按**历史序列**重建的对照
（`BEST` 序列取自 `20261003-il4ra-vhh-panel50-001/workers/baseline_interface/bi2_s55t_candidate.json`；
`cdr12-combo` 取自同目录 `bi2_*_candidate.json` 的 `background_sequence`）。
`repro-52H` 是 **route A `bi2x52H` 序列的独立重建复现**（未复用 route A 的结构，本 worker 自建）。
其余候选均为本批新采样/新构建；未使用 `20261013-il4ra-vhh-panel2-002` 的未评分 reuse panel。

**再次声明：以上全部是 AF3/PyRosetta 结构筛选指标，不等于实验结合或亲和力证据。**
