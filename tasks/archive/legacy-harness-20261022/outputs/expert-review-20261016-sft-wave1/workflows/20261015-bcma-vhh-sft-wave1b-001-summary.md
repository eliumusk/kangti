两个子智能体均已进入终态（completed）。以下是本次 run 的总结。

**本批做了什么**
- 原生多智能体、`fork_context=false`、无嵌套：2 条路线并行，各跑 2 轮（`task-01.md`/`task-02.md`），任务文件先写后不改，反馈用追加文件下发。
- 路线 A（姿态锚定生成式，`workers/route-a-pose-anchored/`）：BoltzGen `nanobody-anything`（热点 19,3,17＋骨架约束）本 run 新生成 100 designs；历史复用上一批从未评分的 303 条 BoltzGen design；并在冻结姿态上做 CDR 重设计（v1–v4 共 270+ 条）。
- 路线 B（保守优化，`workers/route-b-conservative/`）：以 `02_design_07/97` 与本批候选为起点，PyRosetta `mutate_residue`+6 Å repack 冻结 backbone，做单点效应图、双/三/四点组合、97 迁移与 seed 负对照。
- 主会话只做分派/反馈/独立复评，不当场代劳；所有计算、结构、日志留在工作目录。
- 规模：主会话汇总 **521 条 reward 记录 / 28 个 reward 目录**；路线 A 自记 360 条进过 reward，路线 B 143 条。

**结果证据**
- **15/15 = 74 行 / 63 条不同序列**（A 线 35 条、B 线 38 条，10 条两线重合）；其中 6 条与并行 sibling run 的通过集重合，**≥57 条为本 run 新增序列**。分布：14/15 = 15 行、13/15 = 1 行。
- 汇总表（主会话独立脚本从真实 `metrics.json` 生成）：`workers/coordinator/all_results.tsv`、脚本 `workers/coordinator/collect.py`。
- 独立复评（不采信汇报）：`workers/coordinator/VERIFICATION.md` + `workers/coordinator/verify-01/` —— 新目录、新候选列表对 B 线 5 条 15/15 做 fresh AF3+ipSAE+PyRosetta，**5/5 复现，15 项逐位一致**（ipsae 到 6 位小数）。
- A 线：`workers/route-a-pose-anchored/{result.md,PASSES.json,ledger.tsv,analysis/boltzgen-line.md}`。
- B 线：`workers/route-b-conservative/{result.md,PASSES.json,ledger.tsv,analysis/single-point-effect.tsv,analysis/hyd-pairs.tsv}`。
- 共享情报与复用清单：`workers/shared/EVIDENCE.md`、`workers/shared/poses/`、`workers/shared/panel10-002-unmeasured-pool.json`。

**两条边界的可复核因果**
- `interface_hydrophobicity`（≥45）的杠杆就是界面芳香/疏水残基数：同 backbone 只差一点时，加 `V111Y/S58W/G104Y/T59Y/P108Y/E66L` **升 6–11**，加极性 `P55N` **降 7–11**（87 组配对，`analysis/hyd-pairs.tsv`）。典型 14/15：`rb-07-L103N_E105K_P55N` 唯一挂 hyd 39.29。
- 边界互斥：`cb-07-S58W_D123Y_T59Y` 14/15，只挂 `surface_hydrophobicity = 0.41`（阈值 ≤0.4），与 hyd 拉升方向相反。
- 新正杠杆（此前家族没用过的位点）：`L49W`(iptm 0.79/ipsae 0.692)、`Y124L`、`T118F`、`D123Y` 单点即 15/15。姿态杀手：`P113/D114/G115/Y117/E119/S120` 的芳香替换，以及 `S58W` 叠在 `G104Y+V111Y` 上。

**未通过指标与明确负结论**
- Stage I 仍是主漏斗：`external_iptm`(≥0.75) 与 `ipsae`(≥0.6) 挂 427/422 条；没清 Stage I 时 geometry 9 条记 `null`+`short_circuited`。
- 生成式线没能自己产出 15/15（负结论）：pool 历史复用实评 56 条、gen-n2 新生成实评 60 条，**Stage I 清过 0**；gen-n2 仅 8/60 姿态自洽（均值 sc_rmsd 17.5 Å）。最佳新母本 `bg-n2-design_17` 重设计后 `S58R_D55W` 达 iptm 0.81/ipsae 0.674，但 **sc_rmsd 26.1–28.5 Å**，只能算 13–14/15。
- `02_design_97` 迁移 14 条 0 通过（最好 0.72/0.569）；seed 119 aa 线 8/8 在 Stage I 崩（iptm 0.14–0.22），AF3 不复现共晶姿态。
- 未收干：`workers/route-a-pose-anchored/reward-v2b` 仍在跑（25/56，部分结果已落盘）、`reward-pool-s4` 33 pending、`reward-v3-sh2/sh3` 部分中断；均可用同一候选文件同目录续跑。
- 声明：15/15 是**结构筛选分数**（AF3+ipSAE+PyRosetta），**不是实验结合证据**；本 run 无任何湿实验，未测结合不代表实验阴性。

**下一步建议**
- 继续在 `02_design_07` 冻结姿态上叠新杠杆（49/118/123/124）与已知正杠杆，产出更多 15/15 并做单点效应可加性检验。
- 生成式线要过门，先解决"设计姿态＝AF3 姿态"：优先筛 sc_rmsd<6 的生成母本（gen-n2 只有 8/60，且改界面后姿态即换），或换带姿态约束的骨架重设计而非 de novo。
- 把 14/15 的 15 条（尤其 hyd 44.0、surface 0.41 两类边界）作为下一批定向重采样输入；每个 15/15 与 14/15 的结构与指标已在 `PASSES.json`/`ledger.tsv` 中可复核。