两条路线都完成了收尾，`metrics.json` 里 `pending_candidates` 全为空；我已用 `src/biology/reward.json` 独立复算过全部评分。

**结论（本 run 独立 reward 记录）**
- 共 **38 条候选拿到完整 15 项判定**（其余 133 条只跑完 AF3 推理阶段就被 stage-I 短路，几何项记 `not_evaluated`）：
  **21 条 15/15、16 条 14/15、1 条 13/15**。首次在本靶点把"生成式工具必须用"和"保守优化"两条路线都真实送进 reward。
- 路线 B（保守爬坡，`workers/lane-b-climb/`）：**16 条唯一 15/15**，含 r1b 复用与本次新造。
- 路线 A（姿态锚定，`workers/lane-a-posegen/`）：**5 条唯一 15/15**，但**全部来自"在已验证姿态上重设计 CDR"**，原始生成式产出 0 条过门。

**路线 A：原始生成全灭，锚定 CDR 重设计有效**
- BoltzGen nanobody-anything（锚定 spec，4 shard × 48 → 191 条去重设计）已评 28 条；IgGM 直接设计已评 21 条：`ipTM 0.10–0.28`、`ipsae≈0`、`external_pae 13–16`，**全部 stage-I 短路**（`src/biology/measure.py:131` 的短路逻辑，几何项因此为 `NA`，不是评分失败）。唯一补救方向是用同一 spec 的 inverse-folding 阶段。
- 有效的做法：拿 lane B 已验证的对接姿态当 scaffold，只重设计 26..33/51..58/97..112。新设计过门的两条是 `itg33-e-G103P`（IgGM CDR3 族，sc_rmsd 3.99 / ipTM 0.82 / ipsae 0.685）与 `q025-parent-surf`（sc_rmsd 3.39 / ipTM 0.76 / ipsae 0.607）；`q025-combo14-control`、`q025w4-p-combo14` 是已知 15/15 序列的重复复测（15 项逐位相同 → 管线确定性确认）。

**路线 B：唯一还卡人的规则是 `interface_shape_comp`**
- 配方：`all-t01-s17__mpnn-025` 骨架上 `E100D` + 框架表面极性化（`G10S/A13S/A14S/G15S/A65S/G66S`），再叠加单点表面替换（44S/76S/123S/15N/65T/114S/114T/123T）或多点组合即保持 15/15。
- 14/15 里 **11 条卡 `interface_shape_comp`**（0.54–0.59，阈值 ≥0.6，如 `combo-05 0.56`、`combo-09 0.54`、`nb-122S 0.59`）；其余单条卡点各一：`interface_hbonds=2`、`surface_hydrophobicity=0.41`、`sc_rmsd 8.13`/`46.41`。13/15 的 `combo-03` 同时卡 `shape_comp 0.57` 与 `surface_hydrophobicity 0.42`。
- 有价值的张力记录：`g7-safe-044S-076S-122S-123S-114S-118S` 把 `shape_comp` 推到 0.69，但 `interface_hydrophobicity` 掉到 41.18（阈值 ≥45）——这两条规则在当前配方上互相拉扯。

**证据路径**
- 路线 B：`workers/lane-b-climb/result.md`、`reward-wave1..5/reward-wave7/metrics.json`、`designs/`+`reused-r1b/`、`screen-wave*/screen.json`、`local_full_judge.py`（用 reward 自己的测量代码复算，与官方判定逐位一致）、`precheck_numbering.py`。
- 路线 A：`workers/lane-a-posegen/result.md`、`reward-summary.tsv`（124 行 × 15 项）、`reward-mix-b1/`、`reward-iter3-*/`、`reward-iter5-1/`、`gen-shard1..4/`、`iggm-*/`。
- 溯源抽查（我做的）：`itg33-e-G103P`、`q025-parent-surf`、`g6-safe-…`、`combo-14` 的设计 PDB 均为单 model、A 链在前 B 链在后、B 链序列与 `sequence` 一致，且文件时间**早于**对应 reward 调用开始时间。

**未解决 / 下一步**
- `interface_shape_comp` 0.54–0.59 → ≥0.60：定向单点微调会把 `ipTM/ipsae` 打掉（iter7 0/8、iter8 `ipsae` 全 <0.6），目前结论是"顶过线靠重采样"，还没有稳定配方。
- 非规则门：所有第 4 位替换（`L4S/T/N`）都被 IMGT 编号门挡在 reward 之前（13 条序列，`precheck_numbering.py` 约 4 秒复现）；另一条候选因编号 390 s 超时丢失、后在 `reward-wave7` 找回。
- 收尾缺口：`reward-wave6`（6 条）因输入校验 `Duplicate candidate sequences` 被拒、按 14:00Z 停止线未重发；路线 A 的 `reward-iter6-1`/`reward-iter8` 排到 13:30Z 后 8 卡被其它 run 占满，只有排队没有结果（续跑命令写在各自 result.md）。
- 所有数字都是**结构筛选分数，不是实验结合证据**；没有任何 AF3 预测被回填成设计结构。

**我作为主会话做的事**：读 `context.json`/`worker.md`/工具清单，确认本 run 与 r1b 的 `target_sha256`、`seed_sha256`、MSA 哈希与测量协议逐字段相同；写 `workers/lane-b-climb/task-01.md`、`workers/lane-a-posegen/task-01.md` 两份自包含任务并各派一个子智能体；按真实结果写了 4 份反馈（`feedback-01/02.md`：复算出 5 条 15/15 与 shape_comp 卡点；对路线 A 给出"转到已验证姿态 + 生成式 CDR 重设计"的方向）；最后独立复算全部 `metrics.json` 并核对溯源。