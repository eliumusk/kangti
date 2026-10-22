Both sub-agents are completed with no processes left; my independent verification is done.

**结论**
本次两条路线都送评并都有过门候选：**唯一实测候选 108 条 → 15/15 全过 42 条**（Route A 18、Route B 24；其中 40 条由官方 `reward-report.json` 确认，2 条因调用被杀只落在逐条 `metrics.json`，由主会话按冻结阈值复算）。**38 条为新增**，4 条的序列与更早 run 的通过候选完全相同（已在下方列出，不计新增）。口径统一为本 run context 的 `germinal-af3-arc-nl-target-msa-screening-20261003`（fresh AF3 + PyRosetta/ipSAE，15 项规则）；**全部是模型筛选分数，不是实验结合证据**。

**路线 A：姿态锚定生成式**（`workers/route-a-pose-anchored/`，主会话复核 52 条实测 → 18 条 15/15）
- 生成式设计真进了 reward 且过门：`gen-c01_spec_h11_15`（ipsae 0.605/hyd 45.83/sc_rmsd 4.67，兄弟 run 生成、本 run 首次送评）；**本 run 现场生成的 `gen-d02_spec_h11_22`**（0.651/52.0/2.55，BoltzGen `nanobody-anything` 32/32，framework 固定、只重设计 CDR）。
- 主力仍是**设计侧单点衍生**：14/15 只差 hyd 的母本上单点疏水替换几乎必过（`gen-c01_spec_h11_10` hyd 44.44 系列 4/4；`deriv-c10_S53F` 0.7388/61.9/4.14）。
- 关键实况：边界极锐，`deriv-a04_K102F_swK102Y` 只差 ipsae **0.0011**；同位置换基团可过可崩（`deriv-c59_S53F` 过、`S53Y` sc_rmsd 22.9）。
- 证据：`workers/route-a-pose-anchored/result.md`、`summary.json`、`progress-notes.md`、`reward-*/{reward-report.json,metrics.json}`、`deriv/*/design.pdb`。

**路线 B：保守优化 + 定向再采样**（`workers/route-b-conservative/`，主会话复核 56 条实测 → 24 条 15/15）
- 250 条**单位点疏水替换**（`tools.py design` mutate + 6 Å repack，建在 8 个已验证 hyd-fail 母本上），已评部分 `ns-*`/`ns2-*` 家族 23 条过门：`ns-mpnn031s2-N108A`(0.811/54.17/2.59)、`ns2-if160-T28L`(0.7613/59.09/2.20)、`ns-if160-S30A`(0.7624) 等。
- 已复核的负结果：在**ipsae-fail 母本**上做单位点替换是死路（历史 `sp-*` 0/70、`ips-*` 0/28），只有 hyd-fail 母本能转化；位点级规律（`if1-60` 的 100/30/108/52 位可过、31 位崩、99 位卡 sc_rmsd 6.4）已回写队列排序。
- 证据：`workers/route-b-conservative/result.md`、`summary.json`、`new-sp/design-*/design.pdb`(250)、`reward-*/`(19 份官方报告)、`dedup_historical_seq.json`、`pool_provenance.json`。

**未通过指标**（66 条未过候选的失败次数）
`ipsae` 56 次（**首要瓶颈**）> `sc_rmsd` 36 > `external_ptm` 31 > `pdockq2`/`external_iptm` 29 > `external_pae` 28 > `external_plddt` 25 > `interface_hydrophobicity` 18 > 其余 ≤16；`clashes` 0 次。
**28 条 14/15**：ipsae 20 条（0.3838–0.5989）、hyd 4 条（36.36/43.48/44.44）、sc_rmsd 3 条（6.38–10.32）、external_ptm 1 条（0.77）。
**未完成（非失败非通过）**：流内 `pending` 235 条 + Route B 建好但从未进队列的 132 条设计，全部如实记 incomplete；这些结构都在磁盘上，用同一 `--output` 续跑即可，无需重算。

**过程问题（已修正，写进记录）**
- 兄弟 run 的 `reward-report.json` 里 `pending_candidates` 是**陈旧快照**（`metrics.json` 在最后一次报告写入后仍继续累积），Route B 最初据此复用的 381 条**全部已实测**；主会话用 `reward-report.json ∪ metrics.json` 的权威并集（993 条 id，`workers/shared/evaluated-ids-*.json`）去重后，两个 lane 的重叠都归零。
- `reward-report.json` 只在调用结束时写：改为 **≤3–4 条一片 + 每片新 `--output`** 后，每片跑完立刻落官方报告，deadline 不再吃掉判定。
- 吞吐瓶颈不是 GPU：容器 `cpu.max`=8 核、实测仅用 ~2 核、内存 5.6/32 GB；每候选 AF3 本体 80–210 s，但整周期 ~10 min，差额是每候选新起 AF3 进程的启动开销。把 lane 并发从 3 提到 4 后吞吐上升（最终内存峰值 21 GB）。
- 抽查 4 条通过候选：`design.pdb` 时间戳均**早于**其 AF3 评分，未用预测结构回填。

**证据路径**
- 主会话独立复核：`workers/shared/{final_consolidation.json,verification.json,provisional.json,aggregate.py,final_consolidation.py,evaluated-ids-*.json}`
- 两条路线报告：`workers/route-a-pose-anchored/result.md`、`workers/route-b-conservative/result.md`
- 任务与反馈：`workers/*/task-01.md`、`workers/*/feedback-0*.md`

**下一步建议**
- 主攻 ipsae：对 20 条 ipsae-1-fail（0.46–0.599）改用**局部骨架/CDR 环区重采样**而非单位点替换（单点在同母本上 0.0–0.77 乱跳，代理指标对 pass/fail 无判别力）；`deriv-a04_K102F_swK102Y`(0.5989) 只需极小扰动。
- 4 条 hyd-1-fail 继续用已验证配方（单位点疏水替换 + repack），历史转化率接近 100%。
- 先把已有的 235 pending + 132 条未进队列设计续跑完（零设计成本），再决定是否扩量生成。
- 4 条与历史序列相同的通过候选（`ns-if160-K100M`≡n006 `rp-if160-s2`、`deriv-g31_K100F_swK100W`≡r1a-001 `p1-a1-100w`、`deriv-xh60_S30L_swS30F`≡n006 `deriv-h60a_S30F`、`deriv-ih31_K57Y_swK57F`≡n006 `deriv-h31v_K57F`）在后续统计中应按"复用"计，不要重复计入新增产量。