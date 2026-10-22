# result.md — 路线 A：姿态锚定的固化生成式工具 + 界面定向修复（EGFR domain III）

> 时间窗：2026-10-15 09:58–12:30 UTC（截止 `deadline_unix=1792068191` = 12:43:11 UTC）。
> **口径**：模型评分（AF3 fresh 推理 + PyRosetta 15 项规则，reward 版本 `germinal-af3-egfr-target-msa-screening-20261002`）**只是结构筛选依据，不是实验结合证据**。本 lane **无任何实验结合证据**。缺失/失败/超时/`pending` 一律如实记录；设计结构一律**先于**评分存在（生成 → 落地 → PyRosetta mutate+repack → reward），**未用任何 AF3 预测结构回填设计**。
> 本文件在 12:30 前定稿；尾部 §11 记录当时仍在跑的调用状态。

---

## 0. 结论速览

**本批新增 15/15 = 10 条**（全部新序列，reward 实测 15 项全过；`scores.tsv` 为准）：

| id | reward dir | sc_rmsd | clashes | pdockq2 | plddt | iptm | ptm | pae | ipsae | hotspot | cdr3_contacts | %cdr | shape | hbonds | surf_hyd | **iface_hyd** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `crD2-M3-19K` | reward-b2-2 | 2.34 | 0 | 0.7559 | 0.9298 | 0.86 | 0.89 | 4.385 | **0.7121** | True | 9 | 0.7222 | 0.68 | 9 | 0.28 | 55.56 |
| `crD2-M1-14S` | reward-b2-1 | 2.15 | 0 | 0.7160 | 0.9297 | 0.85 | 0.89 | 4.582 | 0.6740 | True | 9 | 0.8235 | 0.75 | 12 | 0.28 | 52.94 |
| `crC-109Y-84D` | reward-b1-1 | 2.32 | 0 | 0.7152 | 0.9282 | 0.84 | 0.89 | 4.657 | 0.6535 | True | 9 | 0.7222 | 0.66 | 10 | 0.28 | **55.56** |
| `crD2-M3-121S` | reward-b2-2 | 2.76 | 0 | 0.7030 | 0.9259 | 0.84 | 0.88 | 4.586 | 0.6643 | True | 9 | 0.6667 | 0.69 | 8 | 0.27 | 61.11 |
| `crD-109Y110E-17T-84D-75S` | reward-b2-1 | 2.60 | 0 | 0.7203 | 0.9202 | 0.84 | 0.88 | 4.741 | 0.6769 | True | 8 | 0.6190 | 0.64 | 12 | 0.26 | 47.62 |
| `crC-109Y110E-75S` | reward-b1-2 | 2.52 | 0 | 0.6562 | 0.9198 | 0.83 | 0.88 | 4.811 | 0.6553 | True | 8 | 0.6500 | 0.67 | 9 | 0.26 | 45.00 |
| `crA-042-109Y-110E-17T-84D` | reward-b1-1 | 3.45 | 0 | 0.6588 | 0.9211 | 0.84 | 0.89 | 4.594 | 0.6509 | True | 8 | 0.6190 | 0.60 | 10 | 0.27 | 47.62 |
| `crD-109Y-17T` | reward-b2-1 | 2.24 | 0 | 0.6786 | 0.9281 | 0.83 | 0.88 | 4.731 | 0.6400 | True | 8 | 0.6316 | 0.60 | 10 | 0.27 | 47.37 |
| `crD2-M1-71T` | reward-b2-1 | 3.59 | 0 | 0.6046 | 0.9140 | 0.82 | 0.88 | 4.911 | 0.6151 | True | 9 | 0.6842 | 0.62 | 7 | 0.27 | 47.37 |
| `crD2-M1-62E` | reward-b2-1 | 2.41 | 0 | 0.6725 | 0.9265 | 0.83 | 0.88 | 4.881 | 0.6030 | True | 9 | 0.7222 | 0.68 | 8 | 0.28 | 50.00 |

- 逐项 15 指标原始值见 `passes_table.md` / `scores.tsv`；原始产物 `reward-b{1,2,3}-*/{metrics.json,reward-report.json,request.json,attempt-01/...,candidates/<id>/}`。
- **生成式（纯 BoltzGen 锚定 inverse folding，未做定向修复）本批最好 14/15**：`design-winmix_02`、`design-winmix_04`、`design-win100_00` 只差 `ipsae`（0.47–0.58）。⇒ 与历史一致：**纯生成式天花板 14/15，卡在 `ipsae`**。
- **15/15 全部来自「生成式谱系骨架 + 界面定向芳香族修复 / 已验证母体 + 单框架位点枚举」**。
- 本批最强母体：`M1 = 042-CDR3 + S109Y + N84D`（15/15, ih 55.56, ipsae 0.653）；对它做 **+1 框架位点枚举**又拿到 3 条 15/15（`+T14S`、`+D62E`、`+S71T`）。

---

## 1. 固定输入与合规
- 抗原 A 链 **205 aa（4KRL chain A，source 307–511）** 全程未改；送评 PDB 断言 `chain A == context.target.chain_sequences.A`（205 aa）、`chain B == 候选 JSON 序列`、**单 model**、无氢/水/额外链、无 (0,0,0) 占位原子（`biology.structures.cif_to_pdb(drop_zero=True)` / `pdb_sequences` 强校验）。上批主会话独立结构审计：**0 flag**。
- 热点 A44/A47/A49（A 链 1-based）；CDR 26–33 / 51–58 / 97–113。
- B 链骨架 = **D29S 谱系 B 链**（`asset/complex-d29s.pdb`，122 aa，与实验种子 7D12 Cα 重合），即「姿态锚定」= 固定实验/设计姿态骨架，只改序列。
- 未启动任何子智能体/嵌套 Codex；历史 run 只读 `cp`，未改旧 run/凭证/会话/元数据；未改本 run `context.json` 的 `reward`/`target`/`calculator` 三段（本 lane 未新建 `context-local.json`，直接用 `KANGTI_HOST=GPU-node003` 的 run context）。

## 2. 命令与产物

| 步骤 | 命令要点 | 产物 |
|---|---|---|
| 锚定生成 ×4 | `python3 src/generate.py --tool boltzgen --workspace <run> --output workers/route-a-anchored-gen/gen-<w> -- run generation-configs/design-<w>.yaml --protocol nanobody-anything --output <dir> --only_inverse_fold --inverse_fold_num_sequences 96 --devices 1 --num_workers 0 --steps inverse_folding` | `gen-win100/`,`gen-winmix/`,`gen-win1109/`,`gen-d29swinb2/` + `genlogs/*` |
| 落地（生成→送评结构） | `biology/bin/python scripts/convert_designs.py --design-dir gen-<w>/intermediate_designs --out-dir structures-gen-<w> --manifest candidates-gen-<w>.manifest.json` | `structures-gen-*/`（96 条/窗口） |
| 定向修复/枚举（CPU） | `biology/bin/python scripts/build_batch.py asset/complex-d29s.pdb build-pairs-<g>.json structures-<g> 20260929`（= `biology.repack.build`：PyRosetta `mutate_residue` + 6 Å repack） | `structures-crD/`,`-crD2/`,`-crD3/`,`-genrep/`,`-gen109rep/` |
| 评分 | `python3 src/tools.py reward --output workers/route-a-anchored-gen/reward-b<k>-<n> --candidates .../candidates-batch-<k>-<n>.json` | `reward-b{1,2,3}-*/` |

工具版本：BoltzGen 0.3.2（`--use_kernels false`，`--cache assets/models/boltzgen`）；PyRosetta `2026.29+releasequarterly.80a0635615`；AF3 commit `a66cc522…`、weights sha256 `74d02586…`（取自 context，未改）。

## 3. 姿态锚定生成（本批真跑，生成式证据）

| 窗口（B 链 1-based） | scaffold | 命令返回 | 耗时 | 设计数 | 唯一序列 | 唯一 CDR3(97–113) |
|---|---|---|---|---|---|---|
| `100..113` | 042 设计骨架 B 链 | rc 0 | 72.6 s | 96 | 52 | 52 |
| `99..103,109..113` | 042 设计骨架 B 链 | rc 0 | 72.6 s | 96 | 23 | 23 |
| `109..113` | 042 设计骨架 B 链 | rc 0 | 88.5 s | 96 | **5** | 5 |
| `109..113` | D29S B 链 | rc 0 | 88.5 s | 96 | **6** | 6 |

- 姿态锚定成立：只放开 CDR 窗口，框架序列与 scaffold 逐字相同（`build-*` 之外的位点零变化）。
- **收窄窗口 ⇒ 多样性崩塌**：`109..113`（5 个位点）96 条设计收敛到 5–6 条唯一序列；`win109` 84/96 条都是尾部 `TTDYYDY`（即 `S109D + D110Y`），并**重新生成出与母本完全相同的 `GLAAGEDYYGTTSDYDY`**。
- **生成式的真实短板**（本批 raw 送评实测）：`design-winmix_02`/`winmix_04`/`win100_00` 只差 `ipsae`（0.47–0.58）⇒ **14/15 天花板，卡 `ipsae`**；`design-win100_18`/`winmix_01` 更差（`pdockq2`+`iptm` 崩）。生成式 CDR3 富集极性残基 ⇒ `interface_hydrophobicity` 掉到 38–43（见 §5）。
- `gen-d29swin*` 第 1 次启动因 `--output` 目录已存在被 `generate.py` 拒绝（`FileExistsError`），用新目录重跑成功（详见 §7）。

## 4. 定向修复与枚举（15/15 的来源）

三类母体，全部落在锚定 D29S 骨架上 PyRosetta mutate+repack：

- **`crA/crC` 组（26 条）**：把历史 042 谱系 15/15 配方（`S109Y` 单点最强；`+D110E`/`+D110Y`；`+A100Y`）与新生成的 `A75S`/`N84D`/`S17T` 组合。
- **`crD/crD2` 组（24 条）**：对三条新 15/15 母体做**成分重组**与**+1 框架位点单变量枚举**（`D62E,S71T,S11T,T14S,R19K,T69S,Q82E,A75S,S17T,T121S`，避开 feedback 点名已崩的 `Q13E/K65R/K87R/E89D/S63T/K76R`）。
- **`crD3` 组（8 条）**：对 14/15 近失 `crC-A100Y-E110Y-84D`（只差 `interface_shape_comp` 0.58）做 1 点微调，**不动 ih**（已 50.0）。
- **`GR/gR109` 组（20+10 条）**：对本批真跑的生成设计做芳香族修复（`109→Y`；`109→Y + 110→E`）——「生成 → 落地 → 定向修复」链路。

### 4.1 可复核规律（从本 lane raw `failed_rules` 直接读出）
1. **框架嫁接是逐条翻转的，不可外推**：同在 `042-109Y-110E` 上，`N84D` 单点崩（ipTM 0.18），`S17T+N84D` 过（0.84）、`A75S` 过（0.83）；`S11T+N84D` 只到 0.72；`Q13E`/`T14S+Q82E`/`D62E`/`S71T` 崩。
2. **`N84D` 是条件位点**：与 `110E` 同用崩；与 `110D`（即 `M1 = 109Y+84D`）同用**极稳**（15/15，ih 55.56），且在该母体上再加 `T14S`/`D62E`/`S71T` 全部仍 15/15。
3. **`109Y` 是主力**；`110E` 提 ipSAE（`v109Y-110E` 系最强），`110D` 提 `interface_hydrophobicity`/`shape`。
4. **`mix028` 谱系嫁接框架位点（`11T/17T/71T±84D`）全不给 `ipsae`**（0.476–0.582），与 feedback-01 一致 ⇒ 已停投。
5. 生成设计的 109/110 芳香族修复**没有**修好 `ipsae`（`gR-*` 全卡 `ipsae`）⇒ 生成式 CDR3 的 ipSAE 短板不在 109/110 两点上。

## 5. 未通过规则（如实）

- 全批次失败规则频次（以 `scores.tsv` 为准）集中在 **`ipsae`**、**`external_iptm`**、**`pdockq2`**，其次是 `interface_hydrophobicity`（生成式设计 38–43）与 `interface_shape_comp`。`clashes`、`interface_hbonds`、`surface_hydrophobicity` **从未失败**。
- `stage_i` 直落（`iptm` 0.17–0.56、`ipsae≈0`）：`13E/14S/19K/62E/71T/82E/84D(单)/11T` 等绝大多数「CDR3 母体 × 框架位」组合；`pae` 同步涨到 12–15 Å。
- **`interface_hydrophobicity` 与「保姿态」在本靶点确有冲突**：生成式 CDR3 偏极性 ⇒ ih 38–43（差 2–7 个百分点）；但把承重极性位点直接改疏水又会把 ipTM 打到 0.2–0.3。可行区间只有「芳香族替换 + 逐条实测」。
- 环境性失败（非规则失败，已如实标注）：
  - `reward-b1-3` 整批 6 条 `error`：AF3 进程 `returncode -9`（SIGKILL）= **cgroup 32 GiB OOM**（`memory.events: oom_kill 1`）。根因并发：本 lane 4 个 reward + route-b 4 个 reward + boltzgen 同处一个 32 GiB cgroup。
  - `crD-109Y-84D-11T`、`crD2-M1-121S`、`crD2-M3-14S` 3 条 `error`：`Sequence numbering failed`（anarcii 步 `status=timeout`, elapsed 276 s）——宿主机 load average ~66 / 4 CPU 的 CPU 饥饿，非序列问题。

## 6. 交付物索引（均在 `workers/route-a-anchored-gen/`）
`candidates-batch-{1,2,3}-*.json`（送评候选，含 `source` 标注）；`reward-b{1,2,3}-*/{metrics.json,reward-report.json,request.json,attempt-01/...}`；`scores.tsv`；`passes_table.md`；`generation-configs/`；`gen-*/`（原始 BoltzGen 输出）；`structures-gen-*/`、`structures-{crD,crD2,crD3,genrep,gen109rep,mine}/`（落地/修复结构）；`scripts/{build_batch,convert_designs,interface_analysis,build_scores,make_mine}.py`；`feedback-01/02.md`。

## 7. 环境与并发（如实）
- 本 lane **未新建 `context-local.json`**：沿用 run context（`host=GPU-node003`, `gpu_ids 0..7`）。`generate.py`/`reward` 自带租约与超时。
- 实测宿主机 GPU 空闲但 **CPU 严重超售**：`load average 66`、`nproc=4` ⇒ 所有 AF3/编号步变慢，编号步出现超时失败（§5）。
- cgroup `memory.max = 32 GiB`（`memory.events: oom 10, oom_kill 1`）⇒ 并发 reward 被压到 ≤3；仍与 route-b 的 4 个 reward 互相挤占。
- `assets/locks/gpu-GPU-node003-{0..7}.lock` 长期全被持有（同 run 的 route-b + 本 lane + 其它 lane）⇒ 部分 reward 调用长时间 `waiting_gpu`（如 `reward-b2-3` 等 ~25 min 才起跑）。
- 并发轨迹：`reward-b1-{1..4}`（4 并发，10:17 投，10:34 完）→ `reward-b2-{1,2,3}`（3 并发，10:41 投）→ `reward-b3-1`（11:08 投）。

## 8. 历史复用标注（只读复制，未改原件）
| 复用物 | 来源（只读） | 用途 |
|---|---|---|
| `structures-batchA/*`,`structures-batchB/*`（16 条已构建结构，源 run 未评分） | `20261015-egfr-vhh-sft-wave1-001/workers/route-a-anchored-gen/` | 直接送评（本批首次评分）；`source` 标 REUSE |
| `asset/design-d29s-cdr3b_042.pdb`、`asset/cands-042lineage/*`、`asset/complex-d29s.pdb`、`asset/scaffold-042-B.pdb` | r1b-001 / r1b-002 | 骨架/母体参照（**结构为设计/repack，非 AF3 回填**） |
| `scripts/{build_batch,convert_designs,interface_analysis}.py`、`asset/make_batches.py` | r1b-001 / wave1-001 | 工具复用（脚本原件未改） |

## 9. 下一步建议
1. **最强母体是 `M1 = 042-CDR3 + S109Y + N84D`**（ih 55.56 / ipsae 0.653 / shape 0.66，余量最足）；它已消化 `T14S`/`D62E`/`S71T` 三个 +1 框架位点。**建议继续在 M1 上做 +1 枚举**（`T69S`、`R19K`、`S11T`、`T121S`、`S17T` 与双点组合），这是当前性价比最高的路径。
2. **别再把算力投在**：`mix028` 系框架嫁接（已证否）、`N84D×110E`、生成设计的 109/110 二点芳香修复（修不动 `ipsae`）。
3. **生成式要突破必须换 scaffold/窗口**：`109..113` 窗口多样性崩塌到 5–6 条唯一序列；建议只在 `100..113`（52 条唯一）或更宽的 CDR3 生成，并对 raw 设计先做 `ipsae` 预筛（raw 天花板 14/15）。
4. **送评前置闸**：本地先用 Rosetta 几何（clash/ih/CDR3 热点接触）预筛，减少 AF3 队列压力；`interface_hydrophobicity` 可用 `scripts/interface_analysis.py` 从设计结构直接估计。
5. 未跑完/需续跑：`reward-b1-3` 的 6 条 OOM 候选、3 条编号超时候选、`candidates-batch-3-2.json`（10 条）——用同一候选文件 + 新 `--output` 续跑。

## 10. 工具未跑项
- `bindcraft2`、`iggm`：**not_run**（时间预算全部给了 BoltzGen 锚定生成 + 定向修复/枚举）。
