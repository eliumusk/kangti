两条路线都已收尾，子智能体全部 completed、进程清零（`ps` 检查为 0），结果文件已落盘。

**结论**
本批两条路线都送评，**fresh reward 实测 221 条 → 83 条 15/15 全过**（路线 A 24 条、路线 B 59 条），另有 46 条 14/15、19 条多规则失败、**456 条 pending 记为 incomplete**（结构已落盘，非失败非通过）。口径统一为本 run context 的 `germinal-af3-arc-nl-target-msa-screening-20261003`（fresh AF3 + PyRosetta/ipSAE，15 项规则），全部是**模型筛选分数，不是实验结合证据**。

**路线 A：姿态锚定生成式**（`workers/route-a-pose-anchored/`）
- 做了：BoltzGen nanobody-anything 锚定 8QF4 H11 姿态、只重设计 CDR `26..33,51..58,97..115`（2 个 shard → 128 CIF → 94 条 A/B design）；历史姿态锚定池（126 条 design + 16 个 near-pass 母本）复用；187 条 CPU 预筛；131 条设计侧**单点**疏水衍生（`tools.py design --source <母本姿态>`）；3 条并行 reward 流并做「换点不增点」迭代。
- 结果：72 条实测 → **24 条 15/15**。例：`deriv-xh60_S53Y`(ipsae 0.773/hyd 61.9/sc_rmsd 2.60)、`deriv-h60_G108A`(0.771/48.1/2.17)、`deriv-h31_K102F`(0.673/48.2/2.87)。
- 迭代确证：`deriv-h31_T28F` sc_rmsd 10.63 崩 → 换点 `ih31_T28V`/`T28I` 直接过；`K100F`(ipsae 0.581) → `K100Y`(0.640) 过。
- **如实缺口**：本 run 新生成的 94 条 design 只做了预筛、**0 条进 reward**（GPU 全给了衍生迭代），过门候选的母本都来自历史姿态锚定池。

**路线 B：保守优化 + 近通过修复**（`workers/route-b-conservative/`）
- 做了：先把 n006 的 35 条 pending 近通过候选（结构已存在、零设计成本）送评；再在 8 个 hyd-fail 母本上做 200 条**单点**疏水再采样（`psp-*`）；对 5 条 ipsae-1-fail 母本做 MPNN CDR 重采样；119+60 条再采样队列排序备用；3 条并行 reward 流续跑。
- 结果：149 条实测 → **59 条 15/15**，其中 52 条来自本 run 新建的 `psp-*` 家族（单点再采样），7 条来自历史复用。例：`psp-mpnn031s2-S57I`(0.777/57.1/2.41)、`psp-if160-P108A`(0.771/48.1/2.17)、`rp-mpnn041s2-t2`(0.770/58.3/2.53)。

**未通过指标（221 条实测的失败次数）**
`ipsae` 120 次（首要瓶颈）> `sc_rmsd` 87 > `external_ptm` 79 > `pdockq2` 76 > `external_iptm` 72 > `external_pae` 71 > `external_plddt` 48 > `interface_hydrophobicity` 36；`binder_near_hotspot` 21、`percent_interface_cdr` 17、`interface_shape_comp` 16、`cdr3_hotspot_contacts` 14、`surface_hydrophobicity` 10、`interface_hbonds` 3；`clashes` 0 次失败。
46 条 14/15 里：**ipsae 31 条（0.46–0.59）、sc_rmsd 8 条（6.2–10.6）、interface_hydrophobicity 6 条（40.0–42.9）、external_ptm 1 条** — 本批主攻的 hyd 已从瓶颈首位降到第 8 位，卡点整体转移到 ipsae。
失效机制已复核清楚：**叠点/错位点会同时打崩 `sc_rmsd` 与 `ipsae`**（如 `P109L`、`P106L`、`S52L` 系变体 sc_rmsd 25–47 Å 且 ipsae→0），而**单点替换保持锚定姿态**是唯一稳定顶线手法。

**证据路径**
- 跨 lane 官方汇总（主会话独立复核，只引用不重算）：`workers/shared/aggregate.json`、脚本 `workers/shared/aggregate.py`
- 路线 A：`workers/route-a-pose-anchored/result.md`、`summary.json`、`evaluated_table.md`、`reward-1/reward-report.json`、`reward-1|2|3/metrics.json`
- 路线 B：`workers/route-b-conservative/result.md`、`summary.json`、`report_table.md`、`reward-{reuse-1,reuse-2,reuse-3,q1,q2,q3}/`
- 候选结构：`workers/route-a-pose-anchored/deriv-*/design.pdb`(131)、`workers/route-b-conservative/{reuse,parent-sp,sp-designs,ipsae-designs}/`
- 任务文件：`workers/route-a-pose-anchored/task-01.md`、`workers/route-b-conservative/task-01.md`；反馈记录 `workers/*/feedback-0*.md`

**环境与卡点**
8 张卡由本 run 两个 lane 与并发 run `20261014-arc-nl-vhh-night-r1a-001` 共享，lane A 全程多数时段只稳定拿到 1 张卡（3 条流常有 2 条 `waiting_gpu`），这是 456 条未测完的主因；deadline 05:08 UTC 到达时 lane B 的 q1/q2/q3 仍在跑，其已完成候选逐条落盘保留，剩余记 incomplete。

**下一步建议**
- 用同一 `--output` 续跑（结构都在）：`reward-reuse-*` 已空，`route-b` 的 q1/q2/q3 各剩约 100 条，`route-a` 的 `reward-3` 剩 102 条。
- 主攻 `ipsae`：对 31 条 ipsae 0.46–0.59 的 1-fail 在**已过门母本**上继续「换单点不增点」（`ih31_*`/`xg31_*`/`psp-*`），避开 T28/S52/S54/S56/R99/R108 等易崩位点；同一母本换点可在 0.0–0.77 剧烈摆动，只能实测。
- 把本 run 已生成但未测的 94 条新 BoltzGen design（`candidates_gen.json`）补测，验证「新生成 + 单点衍生」这条完整链路。