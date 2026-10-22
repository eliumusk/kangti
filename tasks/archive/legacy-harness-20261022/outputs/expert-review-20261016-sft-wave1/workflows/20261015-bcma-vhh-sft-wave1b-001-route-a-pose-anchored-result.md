# route-a-pose-anchored (wave1b) — result（2026-10-15，第一轮）

**口径声明（必读）**：本文件所有数字都是**结构筛选分数**（AF3 + ipSAE + PyRosetta 几何，即
`src/biology/reward.json` 的 15 条规则），**不是实验结合证据**；本 run 未做任何湿实验。
每条候选的**设计结构都先于它的评分存在**：历史复用候选的结构来自 `$PRE` 的 BoltzGen design CIF
（2026-10-13 生成），本 run 新造候选的结构由 `tools.py design`（PyRosetta mutate + 6 Å repack，冻结母本
backbone）或 BoltzGen 自身 refold CIF 提供；AF3 预测结构从未被回填成设计结构来迎合 `sc_rmsd`。

- 工作目录 `$WS=/data/fenyiliu/kangti/runs/20261015-bcma-vhh-sft-wave1b-001`；本 lane `$MY=$WS/workers/route-a-pose-anchored`。
- 任务书：`$MY/task-01.md`。本 lane = 姿态锚定的生成式工具路线（BoltzGen `nanobody-anything`，
  热点 19,3,17 + 骨架约束），**不重做 de novo 全链姿态**。

## 1. 结论（一句话）
第一轮（A-01）：**pool 历史复用（19 条）与本次新生成的 BoltzGen design（60 条）都过不了 Stage I**；
在姿态自洽的共享母本 `02_design_07` 的冻结 backbone 上做 CDR 替换，本 lane 新造序列里实测出 25 条 15/15。

第二轮（A-02，见 §9）：把第一轮的 4 条 14/15 顶过线（**+5 条 15/15**，累计 **35 条**），并回答本批核心问题——
**gen-n2 生成线能产出"姿态自洽的新母本"（design_17，sc_rmsd 4.05），在其上重设计能让 AF3 置信度清过
Stage I（iptm 0.79–0.81 / ipsae 0.63–0.67），但这些变体与冻结的 design pose 不自洽（sc_rmsd 26–28 Å）→
这条生成线自己产出不了 15/15。**

## 2. 环境与工具（可复核）
- 评分：`python3 $ROOT/src/tools.py reward --output <dir> --candidates <json>`（一个输出目录绑定一份候选列表，
  `pending_candidates` 非空用同一文件同目录续跑）。已读 `src/biology/measure.py` 核实的漏斗语义：
  **Stage I** 6 条 inference 门（plddt/iptm/ptm/pae/pdockq2/ipsae）+ **Stage G** 9 条 PyRosetta 几何门；
  Stage I 不全过 → Stage G 短路，metrics.json 记 `short_circuited:"stage_i"`（几何记 null，不是"通过"）。
  Stage I 由序列决定（target-only MSA、templates none、seed 固定、2 samples、best）。
- 生成：`python3 $ROOT/src/generate.py --tool boltzgen --workspace $WS --output <dir> -- run <MY>/boltzgen-inputs/design.yaml --protocol nanobody-anything --num_designs 100 --budget 40 --devices 1 --num_workers 0 --steps design inverse_folding folding analysis filtering`
  （`--cache {root}/assets/models/boltzgen`、`--use_kernels false` 由入口默认注入；**不要自己再传 `--cache`**，
  自传的 `{root}` 不会被展开 → 触发 HF 离线下载失败）。
- 结构转换：`$MY/tools/convert_cif_to_pdb.py`（单 model、A 链抗原在前、B 链在后、剔除 (0,0,0) 占位原子、校验链序列）。
- 造结构：`tools.py design`（同长 mutate+repack）。编号：`tools.py number`。
- 依赖/版本：Bio.PDB、scipy 1.15.3（环境自带）；BoltzGen 版本记录在 `boltzgen/gen-n2/step.json` 的 argv。

## 3. 做了什么

### 3.1 零生成成本的历史复用（pool，必做 #1）
- 输入 `$WS/workers/shared/panel10-002-unmeasured-pool.json`（$PRE 从未评分的 BoltzGen nanobody-anything design 303 条）。
- 去重（与 $PRE 已测面板按 legacy id 与序列）→ 跳过 16 条已测 → **287 条**转 PDB，**0 例转换失败**（脚本 `make_pool.py`）。
- 评了 25 条（19 条成功 + 6 条在 s3 被中断时记 AF3 cancelled error，reward 不会重试；见 §6）。
- **结果（本 run 新计算，非历史数值）**：pool 序列**普遍不结合**——iptm 0.11–0.43、ipsae 0.000–0.029、
  plddt 0.40–0.85，**无一条清过 Stage I**。该 pool 的几何代理字段（hotspot_hits/binder_contact_res/interface_atoms）
  与 AF3 置信度**无正相关**，不能当生成质量筛子。

### 3.2 本 run 新生成的 BoltzGen design（必做 #2）
- 复制 `$WS/workers/shared/boltzgen-inputs/` → `$MY/boltzgen-inputs/`，绝对路径改本 run；`gen-n2` 100 designs 跑通
  （`design→inverse_folding→folding→analysis→filtering`，约 32 min / 1 卡，13:19–13:51 完成）。
- 按 BoltzGen 自身 refolded 指标（`design_to_target_iptm`→hbonds→SASA）选 60 条，转 PDB（0 失败），送 reward。
- **结果**：已评 37 条，iptm 0.12–0.67，**无一条清过 Stage I**（`bg-n2-design_60` 最高 0.43 / ipsae 0.054）。
  与 pool 同源同协议，生成质量同样偏低。
- 踩坑：`boltzgen run` 的 cwd = 输出目录，`design.yaml` 必须传**绝对路径**（相对路径 → FileNotFoundError）。

### 3.3 姿态锚定的 CDR 变体（本 lane 自造序列，正结果）
- 母本 `$WS/workers/shared/poses/02_design_07.refold.pdb`（135 aa，姿态 AF3 自洽 sc_rmsd 2.23）。
- `make_v1.py` 在**冻结 backbone** 上做 CDR 单点/双点/三点替换，112 条（0 失败），分 3 片送 reward。
- **定向反馈迭代**：已知 14/15 near-miss `a3-07-L103N_E105K`（唯一挂 `interface_hydrophobicity=44.44<45`）
  + 一个界面疏水替换 → 修复成功并保持其余门：`L103N_E105K_V111Y`（iptm 0.78 / ipsae 0.702 / hyd 50.0 / sc_rmsd 3.95）= **15/15**。

## 4. 结果（reward 实测汇总，截至 14:17Z）

| 来源 | 进 reward 条数 | Stage I 清过 | 15/15 | 备注 |
|---|---:|---:|---:|---|
| `pool-*`（历史复用） | 56（+6 error） | 0 | 0 | iptm 0.11–0.43，ipsae≤0.029 |
| `bg-n2-*`（本 run 新生成 BoltzGen） | 60 | 0 | 0 | iptm 0.12–0.67；8/60 姿态自洽 |
| `v1-*`（第一轮 07 家族变体） | 112 | 35 | **30** | 母本 02_design_07 冻结 backbone |
| `v2-*`（第二轮 14/15 修复） | 14（running） | 8 | **5** | 在 14/15 上叠一个界面芳香/疏水点 |
| `v3-*`（第二轮 design_17 母本变体） | 94 | 0 | 0 | 新母本单点/双点，最高 iptm 0.76（S58R） |
| `v4-*`（第二轮 design_17 = S58R+X） | 24 | 3 | 0 | 清了 Stage I 但 sc_rmsd 26–28 Å |
| 合计 | 360（+6 error） | 46 | **35** | |

**35 条 15/15**：30 条来自 v1（07 家族），5 条来自 v2（14/15 修复）。完整 15 项值见 `PASSES.json`。

**14/15（单列）**：10 条清了 Stage I 但差一条规则——
- 6 条挂在 `interface_hydrophobicity`（≈44.0，差 ≥45）：`v1-07-{L103N_E105K_P55N, V111Y_P55N_Y34W, P55N_Y117W, V111Y_P108Y_P55N, P108Y_E105K_P55N}`、
  `v2-07-{P55N_Y117W_V111Y, P55N_Y117W_V111F, P55N_Y117W_P108Y}`（V2 里加 V111Y/V111F/P108Y 恰好停在 44.0）；
- 2 条挂在 `sc_rmsd`：`v4-d17-S58R_S103F`、`v4-d17-S58R_L107Y`（新母本家族，见 §9）。

## 5. 未通过指标及原因（诚实记录）
- **Stage I 是主漏斗**：全 lane `failed_rules` 直方图（已评 360 条，不含 6 条 error）：
  `ipsae 314 / external_iptm 313 / external_ptm 256 / pdockq2 246 / external_pae 233 / external_plddt 131 /
  interface_hydrophobicity 9 / sc_rmsd 3`。绝大多数候选过不了 Stage I，此时**几何 9 条根本不评估**
  （记 null + short_circuited）。
- **`sc_rmsd` 只在"清了 Stage I 的新生成线变体"上出现（3 条，26–28 Å）**：这是本批唯一让几何门
  （而非 inference 门）成为墙的案例，也是新生成线无法产出 15/15 的直接原因。
- **pool / gen-n2 原始 design 为什么过不去**：二者都是同一 BoltzGen `nanobody-anything` 协议产物，
  其 design 序列在 AF3 下要么不选该构象、要么界面化学不支持（iptm/ipsae 极低）；只有少数姿态自洽的
  母本（历史 02_design_07, 新生成 design_17）可有意义地重设计。
- 本 lane 未做：任何实验验证；de novo 全链姿态生成（历史已判负）。

## 6. reward 目录状态（第一轮快照；第二轮见 §9.5）

> 第二轮新增目录：`reward-v2b`(14/62 running)、`reward-v4`(24 done)、`reward-v3-sh{1,2,3}`(50/19/25 done)、
> `reward-pool-s4`(37 done, 33 pending)。下表为第一轮快照，保留以便对照。

| 目录 | 已评 | pending | 状态 |
|---|---:|---:|---|
| `reward-pool-s3` | 19 | 70 | 被本 lane 主动中断（GPU 让位给更可能出 15/15 的批次）；可同文件同目录续跑 |
| `reward-v1-sh1` | 38 | 0 | 完成 |
| `reward-v1-sh2` | 37 | 0 | 完成 |
| `reward-v1-sh3` | 21 | 6 | 进行中 |
| `reward-bg-n2` | 60 | 0 | 完成 |

- 6 条 `pool` 候选在中断时记 `AF3 cancelled` error（reward 不重试，已如实计入 errors）。
- GPU 说明：宿主 8 张卡长期被**其它并发 run** 占满（lease 锁全 Held），本 lane 多数时间只有 1–3 条流在跑；
  `waiting_gpu` 期间本 lane 全部用来做 CPU 活（转 PDB、接触图、造变体、编号、台账）。

## 7. 交付物清单
- `result.md`（本文件）、`PASSES.json`（35 条 15/15）、`ledger.tsv`（360 行全指标 + failed_rules）、`analysis/boltzgen-line.md`
- 脚本：`make_pool.py`、`make_v1.py`、`make_variants.py`（通用母本变体）、`make_bg.py`、`make_ledger.py`、
  `contact_map.py`、`lane.py`、`score.py`
- 产物：`pool/pdb/`（287 design PDB）、`pool/contact-map.json`、`boltzgen/gen-n2/`（生成输出与 step.json）、
  `boltzgen/pdb/`、`work/design-*`（112 变体结构）、`candidates/*.json`、`logs/`

## 8. 下一步建议（第二轮）
1. 把 §4 的 4 条 14/15 各再叠一个界面芳香替换，冲 15/15（最直接）。
2. gen-n2 的 100 条里 `design_to_target_iptm` 最高的几条，做**姿态自洽性检验**：若某条 sc_rmsd 小，
   在其 backbone 上迁移已验证的替换簇（104/105/108/111/55/58/34），可能得到新骨架的 15/15。
3. 不要再把算力投在 pool / gen-n2 原始 design 的直接评分上（已证负）；GPU 应集中给 07 家族变体与
   "新母本 + 变体"路线。
4. 若续跑：`reward-pool-s3` 用同一 `candidates/pool-s3.json` 同目录续跑；`reward-v1-sh3`、`reward-bg-n2`
   同目录同文件续跑即可。

## 9. 第二轮（A-02）追加结果

### 9.1 收尾欠账
- `reward-v1-sh3`：续跑完成（**37/37**，0 error）。
- `reward-pool-s3` 中断后有 6 条 `AF3 cancelled` error + 70 条 pending。**已修**：把 6 条 error + 70 条 pending
  重新放进新目录 `reward-pool-s4`（新候选文件 `candidates/pool-s4.json`），实评 **37 条**后又被主动中断（33 pending）。
  → pool 累计实评 **56 条（+6 error）**，**Stage I 清过 0**，与第一轮的负结论一致。
- **6 条 error 的根因**：不是结构/链序问题，是我在 14:22 主动 `kill` 掉 `reward-pool-s3` 的 dispatch 进程时，
  正在跑的 AF3 批次（6 条）被 SIGTERM → 记 `RuntimeError: AF3 cancelled`。reward 契约规定 error 不重试，
  所以改用新目录重评（见上），不是"坏数据"。

### 9.2 14/15 → 15/15 的定向修复（V2，成功）
在 4 条 14/15 上各叠一个界面芳香/疏水点（冻结 backbone，PyRosetta mutate+repack，先造结构后评分）：

| 新候选 | 父本 | iptm | ipsae | sc_rmsd | iface_hyd | 结果 |
|---|---|---:|---:|---:|---:|---|
| `v2-07-P55N_Y117W_S58F` | v1-07-P55N_Y117W | 0.83 | 0.767 | 4.62 | 48.15 | **15/15** |
| `v2-07-P55N_Y117W_S58W` | v1-07-P55N_Y117W | 0.83 | 0.747 | 5.39 | 48.00 | **15/15** |
| `v2-07-P55N_Y117W_Y34F` | v1-07-P55N_Y117W | 0.81 | 0.739 | 5.00 | 51.85 | **15/15** |
| `v2-07-P55N_Y117W_I53Y` | v1-07-P55N_Y117W | 0.76 | 0.648 | 4.80 | 46.15 | **15/15** |
| `v2-07-P55N_Y117W_V111Y/F`、`_P108Y` | 同上 | 0.79–0.80 | 0.70–0.71 | 3.3–4.4 | **44.00** | 14/15（差 1.0） |
| `v2-07-P55N_Y117W_Y34W`、`_G104Y/F`、`_A100W`、`_D110Y`、`_I53F` | 同上 | 0.2–0.70 | ≤0.51 | — | — | Stage I 塌 |

**结论**：**`S58W/F`、`Y34F`、`I53Y` 是有效的"补疏水"杠杆**（把 hyd 从 44.0 抬到 46–52）；
`V111Y/F`、`P108Y` 在**这个父本上**只到 44.00（恰好差分 1.0，不可用）；`G104Y/F`、`A100W`、`Y34W` 等直接塌 Stage I。
"一条 14/15 只改一版、读回数值再决定"的做法在本批得到 **4 条 15/15**。

### 9.3 本批核心问题：gen-n2 生成线能不能自己产出 15/15？
- **姿态自洽的一部分**：60 条 gen-n2 里 **8 条 sc_rmsd<6**（自洽），最佳母本 `bg-n2-design_17`
  （iptm 0.63 / ipsae 0.384 / plddt 0.873 / **sc_rmsd 4.05**）。任务点名的三条里只有 design_17 自洽
  （design_61 sc_rmsd 24.57、design_83 sc_rmsd 8.54 都不自洽）。详见 `analysis/boltzgen-line.md`。
- **在其上重设计（V3，94 条 + V4，24 条）**：
  - V3 单点里 `v3-d17-S58R`（电荷翻转）**iptm 0.760 / ipsae 0.529**（清 iptm 门、差 ipsae）；
    其余单点最高 ~0.67。
  - V4 = `S58R` + 第二个接触位编辑：出现 **3 条清过 Stage I**——
    `v4-d17-S58R_D55W`（**0.81 / 0.674**）、`v4-d17-S58R_L107Y`（**0.80 / 0.665**）、
    `v4-d17-S58R_S103F`（**0.79 / 0.627**）。
  - **但这 3 条全部挂在 `sc_rmsd`：26.1–28.5 Å**——即 AF3 对变体预测出了**完全不同的结合姿态**，
    与冻结的 design_17 pose 不自洽（design_17 本身 sc_rmsd 4.05，但界面一改，AF3 就换姿态）。
- **负结论（明确）**：**这条新生成线自己产出不了 15/15。** 它能给出高的 AF3 置信度（0.79–0.81 iptm、
  0.63–0.67 ipsae）却无法把姿态锚死在设计 pose 上——正是 `sc_rmsd` 门存在的意义。
  按任务要求**不硬修**（不允许把 AF3 预测回填成设计结构来迎合 sc_rmsd）。

### 9.4 gen-n2 vs 02_design_07 的差异（见 `analysis/boltzgen-line.md` Q3）
gen-n2（60 条）iptm 均值 0.290（0.11–0.67）、ipsae 均值 0.044、plddt 均值 0.707、sc_rmsd 均值 17.53 Å；
02_design_07 新管线 iptm 0.68 / ipsae 0.496、sc_rmsd 2.23 Å。差异不在姿态本身（8/60 自洽），
而在**界面化学/接触位数量**（design_17 只有 20 个 <5 Å 接触位，07 有 32 个）与 CDR 组合的发散度。

### 9.5 仍未过门的（第二轮收尾时）
- `reward-v2b`：13/62 已评（还在跑，非新起）；pool-s4 33 pending；v3-sh2/sh3 各 ~19/25 条被中断（可同目录续跑）。
- v4 的 3 条"清 Stage I 但 sc_rmsd 27±1 Å"是最有价值的后续线索：若要继续，只能换**新母本骨架**或
  接受"AF3 自选姿态、重新设计一圈 CDR"（等于放弃姿态锚定，回到历史已判负的 de novo 路线）。
