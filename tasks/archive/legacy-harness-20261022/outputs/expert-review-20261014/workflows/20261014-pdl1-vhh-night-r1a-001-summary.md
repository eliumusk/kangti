**本批结果（2026-10-14 夜批，PD-L1 / KN035，2 条路线并行）**

**做了什么**
- 两条路线各起一个原生子智能体，都真送了候选进 `reward`（本 run fresh AF3 + PyRosetta，`germinal-af3-live-pdl1-v1`，15 项规则未改）：A 路线 `workers/pose-anchored-gen`（RFantibody 姿态锚定 + CDR 重设计，含 128 条历史生成物 fresh 复评），B 路线 `workers/conservative-opt`（框架 only ProteinMPNN 保守优化 + 定向改造）。
- 本 run 共 **189 条候选完成 15 项评分**（unique id），**37 条 pending 到点被正常收尾 kill**，0 条指标缺失。通过数分布：`15/15×8、14/15×28、13/15×39、12/15×28、…`。
- 我先读历史证据（`20261013-pdl1-vhh-panel2-002/workers/iggam-designer|rfab-anchored/result.md`、`night-n006-001/workers/conservative/result.md`、`night-n006-002/workers/shared-inputs/PROVENANCE.md`）再分派，两轮反馈写入 `workers/*/feedback-01.md`（未改 task 文件）。

**8 条新 15/15（全部本 run fresh 实测）**
- P1 直接采样：`r1a-hT10-s32-mpnn-023`、`r1a-hT10-s32-mpnn-044`（T=0.10 框架 only、新 seed）。
- P2 定向改造：`r1a-p2-hT10-s32-026-m3`（余量最宽 ipsae 0.721、sc_rmsd 1.53）、`-027-m3`、`-031-m1`、`-031-m2`、`r1a-p2-s9a-mpnn-006-v1`、`r1a-p2-s9a-mpnn-029-v2`。
- 证据：`workers/conservative-opt/result.md`、`workers/conservative-opt/reward-*/metrics.json`。**P2 配方**：在非 CDR、离界面 >12 Å 的框架外露疏水位点做 3–6 个疏水→极性替换，把 `surface_hydrophobicity` 从 0.42–0.51 压到 0.32–0.40，同时保住 `interface_hydrophobicity ≥45`（变体级 15/15 命中 ≈28%）。

**A 路线（生成式姿态锚定）**
- 74 条 fresh 评分，**15/15 = 0，最好 3 条 14/15**：`d2-…design_2_dldesign_39`（ipsae 0.629）、`d39d-d3_E44L_K57L_T58V_T109V`（if_hydro 44.0，**差 1.0**）、`d39d-d5_E44L_T58V_T109V`，全部**只差 `interface_hydrophobicity`**。证据 `workers/pose-anchored-gen/result.md`、`aggregate.json`。
- 关键结论：旧两轮 rfdiffusion 骨架不复现姿态（sc_rmsd 16.8–48 Å）；命中血统 `rfd-mpnn008-a` 的 `design_2` 骨架加密 MPNN 才有效，但该族 14 条里只有 1 条过 ipsae，**极稀疏**；`E44L` 是姿态关键位（去掉即崩 sc 26.6），`T105` 任何疏水替换都崩姿态；`interface_hydrophobicity` 与 `ipsae` 存在明确权衡（+6~8 hydro ≈ −0.05~−0.30 ipsae）。

**未通过的指标（189 条计数）**
`ipsae 165`（主卡点）、`external_iptm 111`、`external_ptm 87`、`surface_hydrophobicity 82`、`pdockq2 67`、`interface_hydrophobicity 58`、`external_pae 58`、`interface_shape_comp 41`、`sc_rmsd 36`。这些是结构筛选输出，**不是实验结合证据**；未评分项（hT05 大部、hT10 余批、pool 174 条、A 路线 mp8hi 余量、d39e 4 条）在 result.md 中标注为「未评分/未完成」，非阴性。

**下一步建议**
- A 路线最短路径：在 `design_2` 骨架继续加密枚举，先挑 `ipsae ≥0.72` 的序列，再做 2 处界面疏水化（E44/K57 或 T105/K107）；补完 `d39e` 的 `K107V/L/M/F` 4 条 pending。
- B 路线：把 P2 配方系统叠加到每一条 14/15 上；对「只差 ipsae」的 14/15 做小批 CDR3 尾（B114/B115）保守换位（CDR1 26–33 禁碰）。
- 未评队列可直接续跑：`workers/conservative-opt/batches/`、`workers/pose-anchored-gen/batches/`（同候选文件 + 同 `--output` 续跑）。