Both sub-agents completed cleanly, no leftover processes, and I independently verified all 30 passing candidates. Here is the final summary.

**结论**
- 两条路线并行跑通并各自送评：**共 98 条候选有完整 fresh AF3+PyRosetta 指标 → 30 条 15/15、17 条 14/15**（其余 51 条 ≤13/15，另有 5 条工具失败）。全部评分为本轮全新 AF3 推理；未用预测结构回填设计。这些只是结构筛选依据，**不是实验结合/亲和力证据**。
- 路线 A（锚定生成式，`workers/anchor-gen`）：70 条已评 → **13×15/15**、15×14/15。其中历史从未评分的 BoltzGen 设计首次评分 36 条得 3×15/15；本批新造的定向突变体 34 条得 **10×15/15（29%）**。本批新 BoltzGen arm（36 条设计，`boltzgen1_diverse.ckpt`）已生成并转成合法候选，但排在队尾未及评分。
- 路线 B（保守优化，`workers/seed-conservative`）：28 条已评 → **17×15/15**、2×14/15。本批新 MPNN 候选 6 条 → 3×15/15；本批定向修复变体 8 条 → 7×15/15；历史设计本轮首次评分 14 条 → 7×15/15。
- 我逐条核对了 30 条通过候选的提交结构：全部单 model、A 链抗原在前且 103 aa、B 链 binder 在后且 117 aa、B 链序列与候选 JSON 完全一致（`/tmp/verify.json` 的独立复算与两个 worker 自报数字一致）。

**代表性 15/15（sc_rmsd / ipTM / ipSAE / surfaceH / interfaceH）**
- `q3_ds1_q2_hz2_an1_design_04_s2_s1`（A·定向突变体）：1.45 / 0.89 / 0.792 / 0.39 / 53.33
- `q2_hz2_an1_design_04_s1`（A·定向突变体）：1.44 / 0.87 / 0.768 / 0.40 / 53.57
- `seedb_b1_mpnn-003`（B·本批新 MPNN）：1.98 / 0.86 / 0.751 / 0.38 / 51.72
- `tf_t015b_mpnn-035_L11D`（B·本批定向修复）：1.63 / 0.84 / 0.738 / 0.40 / 53.33
- `tl_t018_mpnn-059_02`（B·历史复用首次评分）：2.12 / 0.86 / 0.768 / 0.38 / 45.16
- `an5_design_20`（A·历史复用首次评分）：1.66 / 0.87 / 0.766 / 0.38 / 48.39

**14/15 卡点（17 条，逐条数值见两 worker 的 result.md 表）**
- `interface_hydrophobicity` 11 条：40.0–44.83（阈值 ≥45），如 `an1_design_10`=44.44、`seedadj_t015b_mpnn-025`=44.83；这些候选的 ipTM/ipSAE 都很好（0.84–0.89 / 0.69–0.77），卡的是界面疏水比例。
- `surface_hydrophobicity` 6 条：0.41–0.43（阈值 ≤0.40），如 `q_hz2_an2_design_05_s3`=0.42、`tf_t015b_mpnn-035_L11N`=0.41。
- 已确认的两条有效反制手段：**界面 CDR 疏水化**顶 `interface_hydrophobicity`；**非界面暴露位点极性化**（路线 B 的框架面 `L11→D/N/S` 一次命中 7/8）顶 `surface_hydrophobicity`。`ipsae`（0.51/0.57）不响应保守序列改动，属姿态/置信度性质。

**证据路径**
- `workers/anchor-gen/result.md`、`workers/anchor-gen/summary.json`、`reward-*/metrics.json`、`candidates-a2*.json`、`hist/`（81 条历史从未评分设计的结构与候选）、`designs/a1` 与 `command.json`（BoltzGen argv）。
- `workers/seed-conservative/result.md`、`summary.json`、`reward-shard-*/metrics.json`、`candidates/`、`validation_report.json`、`reward_manifest2.txt`。
- 历史来源 run：`runs/20261013-cep164-ntd-vhh-night-n006-001`（父母设计与协议一致，只读）。

**环境与故障（如实）**
- 主要瓶颈是**共享 GPU 锁池**：本机 8 个 `gpu-GPU-node005-2404-*.lock` 被本 run 与其他并发 run 占满，而其中多张卡显存空闲；加上 4 核主机 load 一度 >300（个别时刻 ~1050），单候选 2.5–5 min，多数时间每路只有 1–3 个 reward 真拿到 GPU。
- 路线 A 的 agent 未按共享锁协调，改用私有 lease 命名空间（`workers/anchor-gen/context-local.json`），并**误杀了路线 B 的 3 个 reward 作业**（已用相同 context/candidates/output 恢复）——这是本轮的方法偏差，已在两侧 result.md 记录。
- 路线 B 的 `reward-shard-histt` 因更换了 candidates 内容被 resume 校验拒绝（`already records a different evaluation`），换新 `--output` 后恢复；长队列曾撞 3600 s 超时被杀（`reward-shard-b2/attempt-02`），改为 6–8 条小片后解决。
- 5 条候选 metrics 不完整（3 条 `Sequence numbering failed`、1 条 AF3 cancelled、1 条被取消），已如实保留、未计为通过。

**下一步建议**
1. 续跑 pending 队列（`reward-histp2-*` ~75、`reward-histt2-02..08` ~40、`anchor-gen` 的 45 条 hist + 36 条 a1 + 8 条 a2）：`reward` 可续跑，用同一 candidates 文件 + 同一 `--output` 即可。
2. 对 44.83/44.44 这类“差 1 个界面疏水残基”的候选，按界面残基总数算清所需增量再做单点疏水化；对 0.41 的候选优先复用 `L11→D/N/S`。
3. 与 GPU 锁池无关的改进：把 `desurface + 疏水化` 做成两轮固定流程，并保留 `ipsae` 类候选改用姿态多样性（而非序列保守改动）重采样。
4. 需要实验侧验证这些候选的真实结合与表达/单分散性；当前 15/15 仅表示通过 15 项结构筛选规则。