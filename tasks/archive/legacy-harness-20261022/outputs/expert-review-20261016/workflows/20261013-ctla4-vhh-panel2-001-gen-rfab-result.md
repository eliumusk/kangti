# task-01 result — CTLA4 VHH seed-anchored generative redesign (RFantibody + BindCraft2 + fresh reward)

日期：2026-10-13（run `20261013-ctla4-vhh-panel2-001`，worker `gen-rfab`）。本文件记录实际执行、产物、失败与未过筛；未过筛/缺失一律如实保留。
`task-02.md`（种子共晶对照标定与筛选优先级）与 `task-03.md`（收尾节奏）为只读补充，不改变本交付物要求。

## 一句话结论

- **拿到本靶点首个 15/15 通过候选：`seedcdr3resc2_mG102A_S109A`**（15 项结构筛选全过；sc_rmsd 2.91、ipTM 0.79、ipSAE 0.6087、`interface_hydrophobicity` 50.0）。
  它来自 **seed 框架 CDR 扫描 + 定向疏水补救**（task-01 §3 允许的补充路径，**不是** RFantibody/BindCraft2 生成式产物）。
- **近通过（≥13/15）共 11 条**：7 条 14/15 + 4 条 13/15（明细见 §5.2）。
- **RFantibody 生成式主力线**端到端跑通、产出 **96 条**完整 A/B 复合物（rf-01 64 + rf-04 32，RF2 均完成），但 fresh reward 上**系统性失败**：最好 5/15
  （sc_rmsd 28–44 Å、ipTM 0.13–0.20、ipSAE 0）——默认 `single_T` 重 docking 姿态 AF3 不复现。
- **BindCraft2 生成式补充线**：`forced_targeting:true` 复现历史墙（3 条 trajectory 全卡 `i_pTM`、0 accepted、无 binder 坐标）；
  `forced_targeting:false` 对照因 GPU 被同节点其它容器占满，在预算内**未启动**（如实记录为未执行，非失败结论）。
- **关键机理发现**：`interface_hydrophobicity ≥45` 与 `ipSAE ≥0.6` 两门在本 AF3 协议下高度拮抗——早先的每个单点 Gly→Ala 都抬了 ih 却把 ipSAE 压到 0.6 以下；
  最终通过的是一个**跨区双突变 `G102A + S109A`**（CDR3 端 + CDR3 邻近），ih 50.0 且 ipSAE 0.6087 同时过门。

## 0) 交付物分账（生成式工具 vs seed 扫描补充，分开统计）

| 来源 | 产物 | 数量 | 最佳结构筛选 | 说明 |
|---|---|---|---|---|
| **RFantibody（生成式主力）** | `rf-01` 64 + `rf-04` 32 = **96** 条 A/B 复合物 | 96 | **5/15**（`rfab_samples_design_0_dldesign_0`） | RFdiffusion→ProteinMPNN→RF2 四阶段全跑通；fresh reward 系统性崩解 |
| **BindCraft2（生成式补充）** | `bindcraft-step-01`（forced_targeting:true） | 0 usable | — | 3 trajectory 全被 i_pTM 拒；0 accepted、无 binder 坐标 |
| **seed 框架 CDR 扫描（补充，非生成式）** | `design-cdr3-01` 20 条（15 unique）+ 疏水补救 batch-01/02/03 共 30 条 | 50 设计 / **有指标 37** | **15/15 × 1**、14/15 × 7、13/15 × 4 | 本批全部高分成品来自此路径 |

> 只有 seed 扫描补充路径（`sample`+`design`+定向突变）产出了近通过/通过候选；RFantibody 与 BindCraft2 的生成式产物在本靶点未进入近通过区间。

## 固定目标与约束（未改动抗原）

- 抗原 A 链 118 aa 固定；种子 `targets/ctla4/seed-complex.pdb`（A+B，来自 6RPJ）；热点 A45/A63/A81。
- RFantibody 输入：`workers/gen-rfab/inputs/ctla4-target-A.pdb`（A 链抗原）、`workers/gen-rfab/inputs/seed-B-framework-H.pdb`
  （6RPJ B 链 125 aa，重命名 H 链并加 `REMARK PDBinfo-LABEL` 标注 H1=26–33 / H2=51–58 / H3=97–115）。
- 提交坐标统一为单 model、A 链抗原在前 + B 链 binder 在后的 canonical PDB（转换脚本见 §4；A 链序列与 context 完全一致）。

## 1) RFantibody（生成式主力）

入口：`python3 /data/fenyiliu/kangti/src/generate.py --tool rfantibody --stage <stage> ...`；四阶段全部实跑（rfdiffusion → proteinmpnn → rf2 → qvextract/qvscorefile）。
权重 `assets/models/rfantibody`；脚本与日志保留在 `workers/gen-rfab/{rfd-01,rfd-04,rf-01,rf-04}` 与 `workers/gen-rfab/scripts/`。

### 1.1 跑通过程中的真实坑与修复（均有证据）
- **`-e` 覆盖吞掉默认 hydra.run.dir**：入口只在“用户未传 `-e`”时才补 `hydra.run.dir`。首次 smoke 传了 `-e antibody.T_scheme=...`，
  默认被跳过，hydra 写 `./outputs` 到只读 assets → `OSError: Read-only file system: 'outputs'`。修复：自己显式传 `-e hydra.run.dir=<绝对路径>`。
  （证据 `workers/gen-rfab/rfd-smoke-01/logs/stderr.log`）
- **相对路径不可用**：rfantibody CLI 的 `-t/-f/-q` 经 click 按进程 cwd（step 目录）解析，必须给绝对路径。
- **proteinmpnn 只读挂载**：`proteinmpnn_interface_design.py` 往 `cwd = PathConfig.PROJECT_ROOT`（只读 assets）写硬编码 `temp.pdb`。
  修复：建可写 overlay `workers/gen-rfab/rfab-root/`（symlink `scripts/ src/ include/`），并 `export RFANTIBODY_ROOT=<overlay>`（入口 `environment()` 会透传该变量）。
  证据：`workers/gen-rfab/test-01/mpnn/logs/stderr.log`（修复前）与 `rf-01/mpnn/step.json`（修复后 completed）。
- **非默认 `--diffuser-t` 需要写 schedule 缓存**：T=8 触发 `OSError: Read-only file system: './T_8_...pkl'`；设 `RFANTIBODY_ROOT=overlay` 后写进 overlay。且 T<15 被 assert 拒绝（`With discrete time and T < 15 ...`）。
- **rf2 只能给一个输出**：`-o`（pdb_dir）与 `--output-quiver` 同时给会 `ValueError: Exactly one of output.pdb_dir or output.quiver must be specified`（首次 test-01/rf2 失败）。
- **`antibody.*` 覆盖被 checkpoint 覆盖**：`assemble_config_from_chk` 只用 checkpoint 的 `antibody.T_scheme`，且 re-apply 列表里**不含 `antibody`**，
  所以 `-e antibody.T_scheme=fixed_dock` 被静默忽略（运行时 featurize 打印 `single_T_correct_selfcond`）。
  `-e diffuser.partial_T=10` 又被 `Partial diffusion is only supported when using inference.input_pdb` assert 挡住，而 CLI 强制要求 `-t/-f`。
  → **本任务无法从 CLI 得到 fixed-dock / partial-diffusion 的近天然姿态锚定**，只能用默认 `single_T`（框架序列固定、姿态由模型重 docking）。这是本线全部崩解的根因。

### 1.2 各阶段实际尝试与状态
| campaign / stage | 设置 | 实际产出 | 状态 |
|---|---|---|---|
| `rfd-01` rfdiffusion | 默认 T=50；`-l "H1:6-9,H2:6-8,H3:7-15"`；热点 A45,A63,A81 | **16 骨架**（`-n 220`，预算内主动停止，记录为 `cancelled`） | completed，quiver 完整 |
| `rfd-04` rfdiffusion | `--diffuser-t 15`；`-l "H1:8,H2:8,H3:19"` | **8 骨架** | completed |
| `rfd-02` rfdiffusion | `-e diffuser.partial_T=10` | 0 | **failed**（`Partial diffusion ... only supported with inference.input_pdb`） |
| `rfd-03`/`03b` rfdiffusion | `--diffuser-t 8` | 0 | **failed**（先只读 schedule 写失败；修好后 `T>=15` assert） |
| `rf-01` proteinmpnn | `-n 4 -t 0.2 -l "H1,H2,H3"` | **64 序列** → `2_proteinmpnn.qv` | completed |
| `rf-01` rf2 | `-r 10` | **64 复合物** → `3_rf2.qv` + `.sc` | completed |
| `rf-04` proteinmpnn | 同上 | **32 序列** → `2_proteinmpnn.qv` | completed |
| `rf-04` rf2 | `-r 10` | **32 复合物** → `3_rf2.qv`（`rf-04/rf2/step.json` completed） | completed |
| qvextract → canonical | `scripts/build_candidates.sh` | **96 条** canonical A/B PDB（rf-01/canonical 64 + rf-04/canonical 32） | completed |

（生成吞吐 ~80–100 s/骨架，受同节点其它 run 抢占影响。）

### 1.3 姿态检查（设计坐标 vs 种子，先于评分存在）
对 `rfd-04` extract 后叠合靶点、比较 binder CA：framework RMSD **1.7–7.6 Å**、loop RMSD 1.9–4.5 Å。
即默认 `single_T` 只是轻微重 docking，并未复现 6RPJ 实验姿态；脚本 `workers/gen-rfab/scripts/pose_check.py`。

### 1.4 内部筛选
RF2 内部评分（`qvscorefile`）确实产生：`framework_aligned_antibody_rmsd ~0.7–0.9 Å`（CDR 几何复现好），但 `target_aligned_antibody_rmsd 31–51 Å`（RF2 自己也重 docking），`pae 8–10`。
→ RF2 不能当作本靶点的姿态初筛；只用于排序与抽样。**设计坐标 = ProteinMPNN 输出（RFdiffusion 骨架 + 设计序列），不是 RF2 预测结构**；未把预测结构回填设计。

## 2) BindCraft2（生成式补充）

settings 由 `assets/sources/bindcraft2/settings.vhh.template.json` 复制，只填 `<>` 占位；`modality: VHH`、`targets[].chains: "A"`、`hotspots: "45,63,81"`、
target 绝对路径 = 抗原 A 链 PDB。**未加** BindCraft1 风格字段。（模板不支持 `binder_scaffold`，故 BindCraft2 为 de novo，不是 seed 骨架。）

- **`forced_targeting: true`（`settings-forced.json`，`bindcraft-step-01`，max_trajectories 12）**：
  跑到 3 条 trajectory 后由我主动终止（预算/GPU）。
  实际结果：`1_Trajectories/{138fd70ba52656d6, 3a17e846e01dba74, 654eadf410ad4a8c}`；`.campaign_state.json`: `accepted 0, trajectories 3, terminated {anneal:1, harden:1}`；
  日志 `passed refine i_pTM=0.13 pLDDT=0.89 → rejected at anneal due to [i_pTM]`；forced targeting 用多聚赖氨酸表位（`epitope=53 lysinated=57`）。
  与历史一致：**系统性卡 i_pTM、不产 binder 坐标（0 usable designs）**。
- **`forced_targeting: false` + `save_design_trajectory: true`（`settings-free.json`，`campaign-free`）**：**未启动**。原因是 GPU 资源被同节点其它 run/容器占满
  （BindCraft2 要求 ~24 GB 空闲；收尾时 `assets/locks/gpu-GPU-node005-2404-{0..7}.lock` 全部被别的容器 flock 持有），且剩余预算优先保证 reward 落盘与收尾。如实记录为未执行，而非失败。

## 3) 补充：seed 框架 CDR 扫描 + 定向疏水补救（贡献了全部高分成品）

> 以下**不是** RFantibody / BindCraft2 产物；是 task-01 §3 允许的“seed 框架 CDR 序列扫描”证据驱动补充。所有设计坐标由 `tools.py design`（PyRosetta mutate+repack）在建库时生成，**先于任何评分**。

### 3.1 CDR3 扫描（ProteinMPNN on 6RPJ 姿态）
- `tools.py sample --source workers/gen-rfab/inputs/seed-AB.pdb --positions 97-115 --count 20 -t 0.2 --seed 20260929` → 20 条（15 unique）。证据 `workers/gen-rfab/sample-cdr3-01/`。
- 每条用 `tools.py design` 在种子姿态上建结构 → `workers/gen-rfab/design-cdr3-01/`；候选 `candidates-seedcdr3-01u.json`。
- 结果：只有 `seedcdr3_mpnn-001` 保住姿态（sc_rmsd 1.81，14/15），其余 AF3 下界面崩解（sc_rmsd 24–35 Å、ipSAE 0）；
  其中数条天然 `ih≥45`（mpnn-002 47.6、mpnn-005 45.0、mpnn-008 55.0、mpnn-020 50.0）→ 高疏水界面可由序列获得，难点在同时保住姿态。

### 3.2 定向疏水补救（batch-01/02/03）
`interface_hydrophobicity = 100 * |{界面残基 ∈ ACFILMPVWY}| / |界面|`（源码 `src/biology/geometry.py:89`）。
`mpnn-001` 界面 20 残基中 8 个疏水（=40.0%），B55/B57/B102 是 Gly（不在疏水集合内）→ 单个 Gly→Ala 即可 +1。

| batch | 设计数 | 内容 | 脚本 / 候选 |
|---|---|---|---|
| 01 | 10 | `G55A, G57A, G102A` 单/双/三，`N74L, R108L, N29Y` | `scripts/build_mutants.py` → `candidates-mutants-01.json` |
| 02 | 12 | 其余非疏水界面位点单突变（`S52A,S109A,T56A,T56V,N31Y,N74Y,R47L,K76L`）+ 4 双突变 | `scripts/build_mutants2.py` → `candidates-mutants-02.json` |
| 03 | 8 | 框架/外周界面组合（`G55A+R47L, G102A+K76L, G102A+R108L, G55A+N74L, G57A+K76L, G57A+R47L, G102A+K76L+S109A, G55A+G102A+S109A`） | `scripts/build_mutants3.py` → `candidates-mutants-03.json` |

## 4) 候选转 PDB 与自检

- 转换脚本 `workers/gen-rfab/scripts/rfab_to_canonical.py`：读 qvextract 的 `H`(binder)+`T`(target) PDB，输出单 model **A 链在前 + B 链在后**、
  从 1 重新编号、只保留 N/CA/C/O 的 canonical PDB；并校验 A 链 = 固定抗原、链序 = ["A","B"]。
- `scripts/build_candidates.sh` = qvextract + 转换 + 生成候选 JSON。
- 自检：`tools.py inspect` 通过（`inspect-test-02`，链序 A/B 与序列正确）；`tools.py number` 通过（ANARCII 2.0.8 IMGT）。
- 候选 JSON 均为数组 `[{"id","sequence","structure_file"}]`，路径相对 run 根。

## 5) Fresh reward（唯一评分入口）

入口：`python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/gen-rfab/<r> --candidates <json>`；每批 ≤12，pending 非空则用同一文件同 `--output` 续跑。
15 项规则/阈值取自 `context.json`；**以下均为结构筛选分数，不是实验结合证据**。

| reward 目录 | 内容（来源） | 提交 | 状态 |
|---|---|---|---|
| `reward-01` | RFab（rfd-01 前 4 backbone）**生成式** | 4 | complete, pending=[] |
| `reward-02` | seed-CDR3 扫描（15 unique）**补充** | 15 | complete, pending=[]；13 有指标，2 计算失败 |
| `reward-04` | 疏水补救 batch-01（10）**补充** | 10 | complete, pending=[]；9 有指标，1 计算失败 |
| `reward-05` | RFab batch-02（7）**生成式** | 7 | complete, pending=[]；4 有指标（6–7/15），3 计算失败（未重试） |
| `reward-06` | 疏水补救 batch-02（12）**补充** | 12 | complete, pending=[]；10 有指标，2 计算失败；**含 1 条 15/15** |
| `reward-07` | 疏水补救 batch-03（8）**补充** | 8 | 按 task-03 收尾要求**主动停止**（未启动评分，无 metrics.json），候选 JSON 已落盘 |
| `reward-08` | AF3 失败一次性重试（5） | 5 | complete, pending=[]；5 条全部测得，含 `mS109A` 13/15 |

### 5.1 🏆 通过候选（15/15）

| id | 通过 | sc_rmsd | clashes | pDockQ2 | pLDDT | ipTM | pTM | PAE | ipSAE | near_hotspot | cdr3_contacts | %iface_cdr | shape_comp | hbonds | surf_hydro | **ih** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `seedcdr3resc2_mG102A_S109A` | **15/15** | 2.91 | 0 | 0.6416 | 0.8916 | 0.79 | 0.85 | 5.112 | 0.6087 | true | 8 | 0.80 | 0.69 | 15 | 0.37 | **50.0** |

- B 链序列（125 aa）：`QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRAPSGYSVWGQGTQVTVS`
- 相对种子 WT B 链的突变：`A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115V`（= `mpnn-001` 的 6 个 CDR3 突变 + 定向疏水补救 `G102A` 与 `S109A`）。
- 设计坐标：`workers/gen-rfab/design-mut-02/mG102A_S109A/design.pdb`（`tools.py design` 在 mpnn-001 姿态上重设计，早于评分）。
- `reward-report.json` 该条 `status: pass`、`failed_rules: []`。

### 5.2 近通过候选（≥13/15）

| id | 通过 | 未过项 | sc_rmsd | ipTM | ipSAE | ih |
|---|---|---|---|---|---|---|
| `seedcdr3_mpnn-001` | 14/15 | `interface_hydrophobicity 40.0` | 1.81 | 0.82 | 0.6070 | 40.00 |
| `seedcdr3resc_mG55A` | 14/15 | `ipsae 0.5833` | 1.32 | 0.81 | 0.5833 | 45.00 |
| `seedcdr3resc_mG102A` | 14/15 | `ipsae 0.5706` | 0.87 | 0.81 | 0.5706 | 45.00 |
| `seedcdr3resc_mG55A_G102A` | 14/15 | `ipsae 0.5717` | 2.31 | 0.81 | 0.5717 | 50.00 |
| `seedcdr3resc_mG55A_G57A` | 14/15 | `ipsae 0.5569` | 1.79 | 0.80 | 0.5569 | 50.00 |
| `seedcdr3resc_mG57A_G102A` | 14/15 | `ipsae 0.4926` | 2.64 | 0.78 | 0.4926 | 45.45 |
| `seedcdr3resc_mG55A_G57A_G102A` | 14/15 | `ipsae 0.4809` | 1.57 | 0.78 | 0.4809 | 57.89 |
| `seedcdr3resc_mG57A` | 13/15 | `ipsae 0.5110`、`ih 42.86` | 2.44 | 0.79 | 0.5110 | 42.86 |
| `seedcdr3resc2_mK76L` | 13/15 | `ipsae 0.5636`、`ih 38.10` | 1.49 | 0.81 | 0.5636 | 38.10 |
| `seedcdr3resc2_mG55A_K76L` | 13/15 | `ipsae 0.3942`、`external_iptm 0.74` | 1.17 | 0.74 | 0.3942 | 50.00 |
| `seedcdr3resc2_mS109A` | 13/15 | `ipsae 0.5743`、`ih 42.86` | 1.78 | 0.82 | 0.5743 | 42.86 |

（`seedcdr3_mpnn-001` 完整指标：pLDDT 0.9042、PAE 5.2236、pTM 0.86、pDockQ2 0.7208、shape_comp 0.78、hbonds 16、surface_hydrophobicity 0.31、clashes 0、percent_interface_cdr 0.80、binder_near_hotspot true、cdr3_hotspot_contacts 7、sc_rmsd 1.81；未过项仅 `ih 40.0`。）

### 5.3 其余已评分候选（低分/崩解，如实保留）
`mpnn-011`(8/15)、`mpnn-020`(8/15)、`mpnn-005`(7/15)、`mpnn-009`(7/15)、`mpnn-002/003/004/008/015/017`(6/15)、`mpnn-012`(5/15)、`mpnn-013`(5/15)；
`mN74L`(10/15)、`mN74Y`(10/15)、`mT56A`(10/15)、`mN29Y`(8/15)、`mT56V`(6/15)、`mR47L`(6/15)、`mN31Y`(4/15)、`mG55A_S109A`(7/15)、`mG57A_S52A`(7/15)；
RFab：`rfab_samples_design_0_dldesign_0`(5/15)、`_2`(4/15)、`_3`(4/15)、`_1`(2/15)。
共性：`sc_rmsd` 23–55 Å、ipTM 0.13–0.33（`mN74L`/`mN74Y`/`mT56A` 例外：sc_rmsd 2.5–3.2 Å 但 ipSAE 直接为 0）。
与 task-02 标定对照一致：原始 6RPJ 晶体对本身只过 8/15（sc_rmsd 14.74、ipTM 0.22、ipSAE 0.0101、ih 35.29）→ 门衡量的是“**设计坐标本身是否 AF3 可高置信复现**”。

### 5.4 收尾状态（pending / incomplete，如实记录）

- **pending 全部清空**：`reward-01/02/04/05/06/08` 均 `pending_candidates = []`。唯一例外是 `reward-07`。
- **`reward-07`（batch-03，8 条组合突变）**：按 task-03「停止新扫描、优先收尾」主动停止，**未启动评分**（无 `metrics.json`）。
  候选 JSON（`candidates-mutants-03.json`）与设计坐标（`design-mut-03/`）已落盘 → 状态为**未测量**，不是通过也不是阴性。
- **incomplete（计算失败，非通过/非阴性）共 8 条**：`reward-02` 的 `seedcdr3_mpnn-018/019`、`reward-04` 的 `mR108L`、
  `reward-05` 的 3 条 RFab、`reward-06` 的 `mS52A/mS109A`。`reward-report.json` 记为 `status: incomplete`、`unavailable_rules: 全部 15 项`（`missing_or_invalid_value`）。
- **原因**：容器内存 cgroup 32 GB，多流 AF3 并发被 OOM-kill（AF3 进程 `returncode -9`，每条约 128 s 被杀；`/sys/fs/cgroup/memory.events: oom_kill 15`）。
- **按 task-03 做了一次重试（`reward-08`）**：上述 5 条（mpnn-018/019、mR108L、mS52A、mS109A）重跑成功——前 4 条确认为崩解（5/15），
  `mS109A` 为 **13/15**（新增一条近通过）。`reward-05` 的 3 条 RFab 因价值低/时间不足**未重试**，保持 incomplete。

## 6) 环境问题

- **GPU 严重抢占**：同节点其它 run/容器长期持有 `assets/locks/gpu-GPU-node005-2404-{0..7}.lock`（本容器内无对应进程，`nvidia-smi` 显存却可能是空的）；
  本 run 的 `gen-boltzgen` 亦同时开多条 reward 流。导致 reward 长时间只能 1–2 流并行，`reward-07/08` 一度拿不到卡。
- **容器内存 OOM**：cgroup 上限 32 GB；≥4 条 AF3 并发即触发 OOM-kill（`oom_kill 15`），是 §5.4 失败的直接原因；降并发到 2–3 流后不再发生。
- 我自己的 `pkill -f` 与 shell 命令行自匹配导致几次自杀（exit 143），不影响已落盘产物；后续改用按 PID 精确 kill。
- 硬截止 2026-10-13T17:51Z；所有 reward 进程在收尾时正常 exit 并释放 GPU lease。

## 7) 下一步建议

1. **`G102A+S109A` 是唯一同时过 `ih`（50.0）与 `ipSAE`（0.6087）的组合**：下一步应围绕它做局部饱和突变/邻近位点扫描（保持 CDR3 骨架），而不是继续在单点 Gly→Ala 上堆叠。
2. 本靶点 `interface_hydrophobicity` 与 `ipSAE` 高度拮抗；若允许，建议在 AF3 **多重采样**下取满足两门的样本，或修 RFantibody CLI 的 `antibody.T_scheme` 覆盖限制以启用 `fixed_dock`。
3. `reward-07`（batch-03 的 8 条组合，未启动）与 `reward-05` 的 3 条 RFab incomplete 应在有卡时补跑，彻底清空未测量项。
4. BindCraft2 `forced_targeting:false` + `save_design_trajectory:true` 对照仍值得在空闲 GPU（≥24 GB）上补做（历史 BCMA 线上它才是产出候选的那一支）。
5. **报奖口径**：通过（15/15）**1 条**、近通过（≥13/15）**11 条**；全部为结构筛选分数，**不能**当作结合/阻断实验证据（本批无 wet-lab 数据）。

## 收尾快照（最终，2026-10-13T17:37Z）

| reward 目录 | submitted | evaluated | incomplete | pending | 备注 |
|---|---|---|---|---|---|
| `reward-01` | 4 | 4 | 0 | **0** | RFab（生成式） |
| `reward-02` | 15 | 13 | 2 | **0** | seed-CDR3 扫描；含 14/15 |
| `reward-04` | 10 | 9 | 1 | **0** | 疏水补救 batch-01；含 6 条 14/15 |
| `reward-05` | 7 | 4 | 3 | **0** | RFab batch-02（生成式），4 条均 ≤7/15 |
| `reward-06` | 12 | 10 | 2 | **0** | 疏水补救 batch-02；**含 15/15** |
| `reward-07` | 8 | 0 | 0 | 8（未启动） | 按 task-03 主动停止 |
| `reward-08` | 5 | 5 | 0 | **0** | AF3 失败一次性重试；含 13/15 |

- 去重后共 **40 条候选被测**（45 次评分含 5 次重试）。**通过 15/15 = 1 条；近通过 ≥13/15 = 11 条**（7×14/15 + 4×13/15）。
- 进程：所有 `tools.py reward` 进程已正常退出；本 worker 的 GPU lease 已释放（收尾时容器内仅剩 `gen-boltzgen` 的 reward 占用）。
- 未完成项：`reward-07` 的 8 条未测量；`reward-05` 的 3 条 RFab incomplete——均如实记录，未当作通过或阴性。
