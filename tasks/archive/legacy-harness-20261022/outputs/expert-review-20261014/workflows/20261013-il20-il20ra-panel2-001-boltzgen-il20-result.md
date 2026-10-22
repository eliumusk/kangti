# IL20–IL20RA 位点：Worker A（BoltzGen 主线，task-01）result

作者：本 run 的子智能体 A。所有产物在 `workers/boltzgen-il20/`。未启动任何下级智能体；
未修改其它任务/旧 run/`assets/`/凭证/原生会话日志；`--output`/`--candidates` 一律相对 run 根。

## 0. 结论速览
- **本靶点历史上第一条 15/15 由本 worker 产出**：`repose_histfix` = 历史 14/15 序列
  （`iface_r1_k31s`）+ **BoltzGen 生成式 co-folding 姿态**，sequence 逐字未改。
  `sc_rmsd 3.11`（历史原姿态 26.28，本靶点瓶颈）**✅**，其余 14 项与 AF3 对同序列的预测一致：
  ipTM 0.84、pTM 0.89、plddt 0.9125、PAE 4.13、ipSAE 0.7224、pDockQ2 0.7058、clashes 0、
  热点 4 项全过、shape_comp 0.60、hbonds 9、surface_hydro 0.35、iface_hydro 50.0。
  证据：`reward-repose/metrics.json`、`submitted/reward-repose-metrics.json`、`campaign-repose/pdbs/design-histfix.pdb`。
  **性质说明**：这是**历史序列复用 + 新增自洽姿态证据**，不是新序列，也不是实验结合/亲和力证据。
- **campaign B（历史家族骨架 + CDR 重设计 + BoltzGen 自 folding）** 冒烟 4 条全部完整评分：
  最好 `Bsm_design-b_0` **12/15**（只差 `ipsae 0.58683` / `shape_comp 0.56` / `iface_hydro 44.0`，三项都极近），
  其余 8/15、4/15、4/15。这是本靶点第一次出现 `sc_rmsd<6`（1.77–3.12）**且**界面项（ipTM/pDockQ2/热点）同时过关的路线。
- **完整评分候选 5 条**（repose 1 + B 冒烟 4）；其中 **15/15 一条、12/15 一条**。
- **campaign B 扩量（48 条）与 campaign B2（13 条）因容器级 CUDA 故障未获评分**：见 §6。
  这些是**环境失败/未评分**，不是"未过筛"（AF3 在 4–18 秒内启动即失败，`metrics` 为空）。

## 1. 固定输入与核对
| 输入 | 路径（run 内副本） | sha256 |
|---|---|---|
| 种子复合物 A=IL20(152aa)/B=KN035 支架 | `workers/boltzgen-il20/seed-complex.pdb` | `3544939a…f94528`（与 context `seed_sha256` 一致）|
| caplacizumab 通用 VHH 骨架（campaign A/C 用）| `workers/boltzgen-il20/7eow.cif` | `c642dd35…dcbea` |
| 历史 14/15 设计 PDB（`iface_r1_k31s`，只读复制）| `workers/boltzgen-il20/hist14.pdb` | `e81bd3cd…4af368` |
| 历史设计 chain B（scaffold 用）| `workers/boltzgen-il20/hist-binder.pdb` | 由 `hist14.pdb` 提取 |

- A 链序列与 context/FASTA **逐字一致（152 aa）**；热点 A36/A39/A43；接触半径 5.3 Å。
- 历史 14/15 序列（逐字，用于 repose）：
  `QVQLVESGGGLVQPGGSLRLSCAASGFDFSSHNMYWVRQAPGKGLEWVSEISTDGKTTKYPDSVKGRFTISRDNAKNTLYLQMNSLKPEDTALYYCSYDPEGYFRGQGTQVTVSS`
  （115 aa；`hist-binder.pdb` chain B 前 115 位逐字相同）。

## 2. 工具与调用形态
- 生成：`python3 /data/fenyiliu/kangti/src/generate.py --tool boltzgen --workspace <run> --output <step> --gpus 0..7 --timeout 9000 -- run <design.yaml> --protocol nanobody-anything --output <abs gen dir> --num_designs N --budget 16 --devices 1 --num_workers 0 --steps <...>`。
  入口自动补 `--cache assets/models/boltzgen` 与 `--use_kernels false`（未出现下载行为）。
  注意：内层 `--output` 必须写**绝对路径**（入口把 cwd 固定到 step 目录，相对路径会在 step 下嵌套）。
- 评分：`python3 /data/fenyiliu/kangti/src/tools.py reward --output <rel> --candidates <rel>`。
- 版本：BoltzGen 0.3.2（`assets/envs/boltzgen`）；reward 协议 `germinal-af3-il20-target-msa-screening-20260930`，
  AF3 commit `a66cc522…`，PyRosetta `2026.29+releasequarterly.80a0635615`（见各 `metrics.json` provenance）。

## 3. 生成尝试（逐条如实）
### 3.1 campaign A（7eow 通用骨架，任务要求）
`design-a.yaml` + `scaffold-7eow.yaml`（target 只 include chain A，`binding '36,39,43'`；第二 entity=7eow VHH，CDR 26..34/52..59/98..118 design + 长度可变）。
**结果：没有产出结构。** 3 次入队（`campaign-a/gen-step`, `-02`, `-03`）全部停在 `status=waiting_gpu` 直至被杀（`-03` 记为 cancelled）。
`_locks` 无本 worker 持有的锁；未能租到 GPU 的日志见 `launcher-logs/gpu-watch.log`、各 `step.json`。诚实记录为**未完成**。

### 3.2 campaign B（历史家族骨架 + 全 CDR 重设计，本批关键假设）
`design-b.yaml` + `scaffold-hist.yaml`（scaffold = `hist-binder.pdb` chain B，design `26..34,51..58,97..104` + 插入 1..3/1..3/1..10）。
- **冒烟**（`--num_designs 4`，`campaign-b/smoke`）✅ 全链路通：design→inverse_folding→folding，95–319 s/批。
  产物链 A=IL20(152aa)、B=设计 VHH(120–127 aa)，`cif_to_pdb(drop_zero=True)` 转换 + 自校验通过。
- **扩量**（`--num_designs 48`，`campaign-b/generation`）：design 48/48 ✅、inverse_folding 48/48 ✅、
  folding 8/48（**驱动故障中断**，step 记为 failed）。48 条序列唯一，全部通过 A/B 链序+序列自校验（`selfcheck-all.json`）。
  产物：`intermediate_designs_inverse_folded/design-b_*.cif`（CDR 侧链为 0,0,0 占位，
  转 PDB 时 `drop_zero=True` 剔除，Rosetta 侧链理想化）、`refold_cif/`（8 条完整坐标）。

### 3.3 campaign B2 / campaign C（历史家族骨架，**冻结 CDR3**，只 design CDR1/CDR2）
按协调者 feedback-04：scaffold 仍为历史家族骨架，design 收窄到 `26..34,51..58`，**CDR3(97..104) 冻结**，
以保住决定 `ipsae/shape_comp/iface_hydrophobicity` 的家族 CDR3 化学。
`design-c.yaml` + `scaffold-hist-cdr12.yaml`。**结果：design 13/48 后因驱动故障中断，inverse_folding 未运行**
（设计区无序列，故这 13 条不能直接送评）。记为**未完成**。

### 3.4 repose（历史序列逐字 + BoltzGen co-folding 重摆姿态，最高优先）
`design-histfix.yaml` + `scaffold-hist-fixed.yaml`（scaffold=历史 chain B，**无 design 区 / 无插入**），
`--only_inverse_fold --steps inverse_folding folding`。design 掩码全 0（`data/parse/schema.py`：`design is None → mask 全 0`），
因此序列被完整保留，只有 folding 重新 co-fold 姿态。
- 命令：`generate.py --tool boltzgen … -- run …/design-histfix.yaml --protocol nanobody-anything --output …/campaign-repose/generation --num_designs 4 --budget 16 --devices 1 --num_workers 0 --only_inverse_fold --steps inverse_folding folding`
- 结果 ✅：`inverse_folding 22.3s` + `folding 60.0s`，共 95 s；输出 chain B 序列与历史 115 aa 序列**逐字相同**。

## 4. 结构自校验（脚本 + 结果）
`scripts/selfcheck.py` 独立复核每条候选：单 model、链序 A 后 B、A 链 = 固定 IL20、B 链 = 候选 JSON `sequence`、
连续编号、canonical、N/CA/C/O 齐全、无 (0,0,0)。
- B 冒烟 4/4 通过（`campaign-b/smoke-selfcheck.json`）；repose 1/1 通过（`campaign-repose/selfcheck.json`）；
  B 扩量 48/48 通过（`campaign-b/selfcheck-all.json`）。
- IMGT：`tools.py number` 对 B 设计返回 `ANARCII 2.0.8`、`chain_type H`、`error: null`（`number-check-01`）。
- CIF→PDB：`scripts/convert_designs.py`（用 run 官方 `biology.structures.cif_to_pdb`，`drop_zero=True`；只剔除占位原子，不改真实坐标）。

## 5. reward 评分（真实结果）
### 5.1 完整评分候选（15 项全部有真实值）：共 **5 条**
| panel | id | sc_rmsd | ipTM | pTM | PAE | ipSAE | pDockQ2 | plddt | 通过 | 未过指标 |
|---|---|---|---|---|---|---|---|---|---|---|
| reward-repose | repose_histfix | 3.11 | 0.84 | 0.89 | 4.13 | 0.7224 | 0.7058 | 0.9125 | **15/15** | — |
| reward-bsmoke | Bsm_design-b_0 | 3.12 | 0.80 | 0.86 | 5.36 | 0.58683 | 0.4713 | 0.8779 | 12/15 | ipsae、shape_comp(0.56)、iface_hydro(44.0) |
| reward-bsmoke | Bsm_design-b_1 | 1.77 | 0.21 | 0.57 | 13.87 | 0.0 | 0.0113 | 0.8261 | 8/15 | pdockq2/ipTM/pTM/PAE/ipsae/shape_comp/iface_hydro |
| reward-bsmoke | Bsm_design-b_2 | 失败 | 0.10 | 0.49 | 17.6 | 0.0 | 0.010 | 0.812 | 4/15 | sc_rmsd+多项 |
| reward-bsmoke | Bsm_design-b_3 | 失败 | 0.09 | 0.47 | 18.6 | 0.0 | 0.010 | — | 4/15 | sc_rmsd+多项 |

逐项完整指标见 `reward-repose/metrics.json`、`reward-bsmoke/metrics.json`、`submitted/reward-summary.json`。
- 送评分 4 张、结构均先于评分存在（BoltzGen inverse_folded/refold），**未用 AF3 输出回填设计**。
- 候选结构来源：`repose` 用 folding 后的 `refold_cif`；B 冒烟用 `refold_cif`；B 扩量用 refold（有则）否则 inverse_folded。

#### 5.1.1 `repose_histfix` 逐项（15/15，门槛见括号）
| 规则 | 值 | 判定 |
|---|---|---|
| sc_rmsd (<6) | 3.11 | ✅ |
| clashes (<1) | 0 | ✅ |
| pdockq2 (>0.23) | 0.7058 | ✅ |
| external_plddt (≥0.8) | 0.91251 | ✅ |
| external_iptm (≥0.75) | 0.84 | ✅ |
| external_ptm (≥0.8) | 0.89 | ✅ |
| external_pae (<8) | 4.12994 | ✅ |
| ipsae (≥0.6) | 0.722403 | ✅ |
| binder_near_hotspot (True) | True | ✅ |
| cdr3_hotspot_contacts (≥1) | 6 | ✅ |
| percent_interface_cdr (≥0.5) | 0.571429 | ✅ |
| interface_shape_comp (≥0.6) | 0.60 | ✅ |
| interface_hbonds (≥3) | 9.0 | ✅ |
| surface_hydrophobicity (≤0.4) | 0.35 | ✅ |
| interface_hydrophobicity (≥45) | 50.0 | ✅ |

#### 5.1.2 `Bsm_design-b_0` 逐项（12/15；新序列，campaign B 冒烟）
| 规则 | 值 | 判定 |
|---|---|---|
| sc_rmsd (<6) | 3.12 | ✅ |
| clashes (<1) | 0 | ✅ |
| pdockq2 (>0.23) | 0.4713 | ✅ |
| external_plddt (≥0.8) | 0.877865 | ✅ |
| external_iptm (≥0.75) | 0.80 | ✅ |
| external_ptm (≥0.8) | 0.86 | ✅ |
| external_pae (<8) | 5.35648 | ✅ |
| **ipsae (≥0.6)** | **0.58683** | ❌ |
| binder_near_hotspot (True) | True | ✅ |
| cdr3_hotspot_contacts (≥1) | 10 | ✅ |
| percent_interface_cdr (≥0.5) | 0.68 | ✅ |
| **interface_shape_comp (≥0.6)** | **0.56** | ❌ |
| interface_hbonds (≥3) | 15.0 | ✅ |
| surface_hydrophobicity (≤0.4) | 0.36 | ✅ |
| **interface_hydrophobicity (≥45)** | **44.0** | ❌ |

未通过的三项都是 AF3 对**该序列**的预测性质（与提交姿态无关），且都只差一点点；这提示
"保留历史 CDR3 芳香/酸性化学"（campaign B2/C）是继续提高命中率的方向。

### 5.2 环境失败 / 未评分（**不是未过筛**）
- `reward-B-all`：**48 条全部尝试，0 条有指标**，48 条 `error: RuntimeError: AF3 failed …`
  （每条 AF3 在 4–18 s 内失败，`metrics` 为空；`pending=0`）。合计 **48 条不同序列 0 条评分**。
  （故障刚发生时该目录快照为 28 条 error + 20 条 pending，随后队列把所有 48 条都记为 error；末期快照 `reward-B-all/metrics.json` 为 48 error / 0 pending。）
- 失败根因见 §6（CUDA 驱动故障导出 `cuInit=999`），**不是**候选或协议问题。证据：
  `reward-B-all/candidates/*/af3/process/stderr.log`。

### 5.3 无 GPU 的内部指标（仅留存，未用于筛选取舍）
`campaign-b/internal-ranking.json`（BoltzGen folding 的 `design_to_target_iptm/ipsae/pae`）。
协调者 feedback-04 指出：**Boltz-2 内部界面置信与 AF3 结果不相关甚至反向**（repose 的 BoltzGen 内部 iptm≈0.15–0.31，
AF3 给 ipTM 0.84），故本批**未用内部指标预筛**，按序列多样性直接送评。

## 6. 环境问题（决定性，如实记录）
1. **BoltzGen 的 GPU lease 门槛=24000 MB**（`tool_registry`，总显存 24564 MB）。容器内多 worker 共享 8 卡时，
   几乎任何卡被占用 0.5 GB 以上就 `free<24000`，导致 campaign A/B 长期 `waiting_gpu`（`launcher-logs/gpu-watch.log`
   显示 15:10–15:26 各卡 free 约 9–23.6 GB，仅偶发 24089/24091 达标）。这是"GPU 不是被算力占满、而是被显存阈值卡死"。
2. **容器级 CUDA 故障（~15:53 UTC 起）**：
   - `nvidia-smi`：`Unable to determine the device handle for GPU0: 0000:16:00.0: Unknown Error`（GPU0 掉总线，UUID `GPU-35f19243-…`）。
   - `python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"` → **999**；torch `cuda.is_available()=False`；
     JAX/AF3 `cuInit(0) failed: CUDA_ERROR_UNKNOWN`、`Backend 'cuda' is not in the list of known backends`。
   - 因为 `cuInit(0)` 初始化整块驱动，**换 CUDA_VISIBLE_DEVICES 无效**；GPU1–7 显示 1–4 MiB/0% 仍不能算。
   - 影响：本 run 15:53 后**所有新的 AF3 reward 与 BoltzGen/RFdiffusion 进程**启动即失败；
     本 worker 的 B 扩量 folding、C generation 均被中断；`reward-B-all` 全部候选为空指标。
   - 证据：`ENV-ALERT.md`、`launcher-logs/cuda-resume.log`、`reward-B-all/candidates/B_design-b_00/af3/process/stderr.log`。
   - **故障窗口与最终探测**：约 15:53 UTC 起失效；本 worker 与协调者每 5 min 各自 `cuInit` 探测，
     **最终探测 2026-10-13T17:07:10Z 仍为 `cuInit=999`**，`nvidia-smi -L` 仍报 GPU0（0000:16:00.0）Unknown Error。
     判定为本 run 内不会恢复（约 74 min 持续故障）。完整探测序列见 `launcher-logs/cuda-resume.log`、`launcher-logs/gpu-watch.log`。
3. 其它：BoltzGen 的 `analysis/filtering` 在本容器 4 CPU 下曾反复 `POOL BROKEN`（历史教训），本批直接只跑
   `design inverse_folding folding`，未触发。

## 7. 计数口径（严格分开）
两类**互斥**，按唯一序列计：
- **A. 完整评分候选（15 项指标全部有真实值）＝ 5 条**
  = `repose_histfix`（历史序列复用，15/15）+ `Bsm_design-b_0/1/2/3`（campaign B 冒烟新序列，12/15、8/15、4/15、4/15）。
  其中**新序列 4 条、历史序列复用 1 条**。
- **B. 环境失败 / 未评分（AF3 启动即失败，`metrics` 为空）＝ 48 条**
  = `reward-B-all` 中全部 48 条 `error: RuntimeError: AF3 failed`（即 campaign B 扩量的全部 48 条不同序列；末期快照 pending=0）。
  这些**不是"未过筛"**，`metrics` 无任何真实值，不得计入分母。
- **C. 已生成结构但未获序列 / 未评分**：campaign C 13 条（design 完成、inverse_folding 未运行，设计区无序列）；
  campaign B 另有 40 条 inverse_folded 已得序列但未完成 folding（不额外计为候选）。
- **D. 零产出**：campaign A（3 次入队均 `waiting_gpu`，未租到 GPU）。
- 以上不把任何环境失败当作"未过筛"，不把筛选分称为实验结合能力。互斥关系：A、B 无交集；
  C/D 为生成/工具状态，不与 A、B 的序列计数重叠。

恢复后待评的候选池就是 B 的 48 条序列（`campaign-b/candidates-all.json`，已自校验、无重复）。

## 8. 下一步建议
1. **优先等 CUDA 恢复**：`scripts/cuda_watch_and_resume.sh` 每 5 min 探测 `cuInit`，返回 0 则用**同一候选文件**
   `campaign-b/candidates-all.json`、但**新输出目录 `reward-B-all2`** 续跑。（`biology/measure.py` 明确：已记录的 error
   候选**永不重试**，所以在被污染的 `reward-B-all` 目录里续跑会跳过这 28 条环境失败候选，必须换新目录。）
2. 恢复后先补完 campaign B 的 40 条 folding，再对 48 条不同序列按**多样性**批量送评（不要用 Boltz-2 内部指标筛）。
3. **campaign B2（冻结 CDR3）是最高价值扩量**：B 冒烟已显示"保 CDR3 化学"能同时顶住 `ipsae/shape_comp/iface_hydro`；
   CDR3 冻结版预计更容易把这三项稳在门槛上。恢复后把 `design-c.yaml` 跑满 48–150 条。
4. **repose 路线的含义**：对高 ipTM 家族序列，用 BoltzGen co-folding 重摆姿态即把 `sc_rmsd` 从 26.28 降到 3.11；
   后续可对少数"14/15 只差 sc_rmsd"的强序列重复此法（但同一序列多姿态不得重复计数）。
5. `sc_rmsd` 的姿态来自 **BoltzGen/生成式 co-folding（Boltz-2 族）**，AF3 只是独立复现；两者同族，
   该一致性**可能偏乐观**，不等于实验结合、亲和力或受体阻断证据。

### 恢复后在同一（健康）宿主上续跑 reward 的确切命令
```bash
cd /data/fenyiliu/kangti/runs/20261013-il20-il20ra-panel2-001

# 0) 确认 CUDA 真的回来了（返回 0）
python3 -c "import ctypes;print(ctypes.CDLL('libcuda.so.1').cuInit(0))"

# 1) 直接用同一份候选文件续跑 reward（已算过的不重算；pending 非空就重复这一条）
python3 /data/fenyiliu/kangti/src/tools.py \
  --context workers/boltzgen-il20/context-local.json reward \
  --output workers/boltzgen-il20/reward-B-all2 \
  --candidates workers/boltzgen-il20/campaign-b/candidates-all.json
```
说明：换用**新目录 `reward-B-all2`**（而非被污染的 `reward-B-all`）是因为 `src/biology/measure.py` 规定
"记录为 error 的候选永不重试"——在同一目录续跑会跳过那 28 条环境失败候选。候选文件与生成产物完全复用，**不重跑生成**。
GPU0 若仍掉总线，`context-local.json` 已把 `gpu_ids` 设为 `[1,2,3,4,5,6,7]`；若健康宿主上 0 号可用，可恢复为 `[0..7]`。
若要连自动恢复：`bash workers/boltzgen-il20/scripts/cuda_watch_and_resume.sh`（每 5 min 探测）。

## 附：关键文件
- 配置：`design-a.yaml`/`scaffold-7eow.yaml`、`design-b.yaml`/`scaffold-hist.yaml`、
  `design-c.yaml`/`scaffold-hist-cdr12.yaml`、`design-histfix.yaml`/`scaffold-hist-fixed.yaml`
- 脚本：`scripts/convert_designs.py`、`scripts/selfcheck.py`、`scripts/rank_internal.py`、
  `scripts/build_panel.py`、`scripts/summarize.py`、`scripts/cuda_watch_and_resume.sh`、`scripts/boltz_waiters.sh`
- 证据：`reward-repose/`、`reward-bsmoke/`、`reward-B-all/`、`reward-summary.json`、`ENV-ALERT.md`、
  `launcher-logs/`、`campaign-*/`、`submitted/`
