Both subagents are completed and all reports are on disk. Here is the run summary.

**结论**
两条路线都真实送评：本 run 内 fresh AF3 + PyRosetta/ipSAE 口径下**实测 397 条 / 225 条 15/15（56.7%）**，其中**本 run 新建设计姿态 93 条 15/15**、历史候选复测 132 条 15/15（路线 A 77、路线 B 148，去重前各自 123/262 条快照）。全部数字是 15 项结构筛选的**模型评分，不是实验结合证据**；口径与 context 一致（`definition_revision=germinal-af3-live-pdl1-v1`，`reward_version=germinal-af3-arc-nl-target-msa-screening-20261003`）。

**路线 A：姿态锚定生成式**（`workers/route-a-pose-anchored/`）
- 做了：BoltzGen nanobody-anything 锚定 8QF4 H11 姿态、只重设计 CDR `26..33,51..58,97..115`（`gen-a01` 因 spec 相对路径失败，`gen-a02` 用绝对路径 271 s 出 16 个 design）；历史锚定池（pass15/fail1）复制复测；`tools.py design --source` 单点衍生 150+ 条。
- 结果：`reward-reuse-p15b` 43/43、`reward-reuse-p15a`（本 run 衍生）51/**26**、`reward-gen-a02`（本 run 新生成）16/**2**、`reward-topup-f1` 8/0、`reward-topup-p15` 5/5（仍在跑）。
- 近通过：`gen-a02_spec_a01_07` hyd 43.48（差 1.52）、`dv-mpnn-011-s2_R105F` sc_rmsd 10.59、`gen-a02_spec_a01_09/15` 双失败。

**路线 B：保守优化 + 近通过修复**（`workers/route-b-conservative/`）
- 做了：历史高命中池复测（150 条）；**seed 出发的 CDR MPNN 重采样**新建 88 条；对 fail1/fail2 母本做 `rep-ipsae`/`rep-hyd` 修复型单点重采样。
- 结果：`reward-reuse-01/02/03` 50/39、50/22、50/24；`reward-new-02` 50/**36**、`reward-new-01` 38/24（incomplete，剩 1）、`reward-new-rep` 24/3（incomplete，剩 25）。
- 关键排序（本 run 实测）：**seed CDR MPNN 重采样 88/60 = 68%** > 历史 pass15 复测 85/150 = 57% > 锚定母本单点衍生 51% > 修复型 `rep-ipsae` 16/0、`rep-hyd` 5/1 > 本 run BoltzGen 锚定 CDR 重设计 16/2 = 12%。

**未通过指标与边界（全部 397 条实测）**
- 失败规则：`ipsae` 154（首要瓶颈）> `external_ptm` 100 > `external_iptm` 93 > `pdockq2` 92 > `external_pae` 86 > `external_plddt` 59 > `interface_hydrophobicity` 10 > `sc_rmsd` 9。
- 真正 14/15（15 项指标齐全、只差 1 条）**13 条**：7 条卡 `interface_hydrophobicity` 38.1–44.0（≥45）、6 条卡 `sc_rmsd` 6.2–10.6（<6，均为姿态被打崩）。
- `stage_i` 短路 **156 条**（AF3 置信度门槛未过即不再算几何/Rosetta，属正常分阶段逻辑，非指标缺失）：其中 55 条是"只差 1 条"的 `ipsae` 0.36–0.60。
- 机制复核：单点替换保持锚定姿态仍是最稳手法；多点/错位点同时打崩 `sc_rmsd`+`ipsae`；修 `ipsae` 边界（0.45–0.60）的修复型重采样**几乎全灭**。

**证据路径**
- 跨 lane 独立汇总（主会话，脚本 `workers/shared/aggregate.py` → `workers/shared/aggregate.json`、`aggregate_table.md`；`history-inventory.json` + 两份 shortlist 为复用索引）。
- 路线 A：`workers/route-a-pose-anchored/result.md`、`summary.json`、`report_table.md`(124 行)、`near_pass.md`、`candidate-ledger.json`、`reuse/provenance.json`、`gen-a02/`(16 CIF)、`reward-*/metrics.json|reward-report.json`。
- 路线 B：`workers/route-b-conservative/result.md`、`summary.json`、`report_table.md`、`near_pass.json`、`candidate-ledger.json`、`reuse/provenance.json`、`newdesign/`、`reward-*/`。
- 可复核性：`design.pdb` mtime 早于对应评分产物（A 123/123、B 259/0 violations）；new vs reuse 分离计数。

**环境与未完成**
`GPU-node005-2404` 的 8 个 GPU lock 长期被本机其它并发 run 占满（需 ≥20 GB 空闲显存），本 run 实际只能维持 ~2 条 reward 流，路线 A 在 13:12–14:07 几乎全程 `waiting_gpu`；上限是槽位而非设计。3 条流结束时仍在跑（**未 kill**，标 running/incomplete）：`reward-topup-p15`(剩 7)、`reward-new-01`(剩 1)、`reward-new-rep`(剩 25)，结构与候选文件都在，可同 `--output` 续跑。

**下一步建议**
用同一 `--output`+候选文件续跑上述 3 条流；主攻 `ipsae`：只在**已过门母本**上"换单点不增点"（避开 T28/S52/S54/S56/R99/R108，优先 K100Y 型），并对 `ipsae` 0.575–0.60 与 hyd 44.0 的边界母本成批重采样；修 `gen-a02_spec_a01_07/_09/_15` 的界面疏水（保护 `sc_rmsd<6`）；把本批证明最有效的 **seed CDR MPNN 重采样**（68%）放大批量；历史 pass15 必须在本 run 复测后才可采信。