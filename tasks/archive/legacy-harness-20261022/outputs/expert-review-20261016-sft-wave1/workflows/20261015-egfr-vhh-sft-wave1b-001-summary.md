All work is complete and both sub-agents are in terminal state. Final verification: main-session audit recomputed all 15 rules from raw metrics — 435 scored records, **0 flags** (provenance hashes re-derived from `context.json` match byte-for-byte; every submitted structure is single-model, chain A first = 205 aa antigen, chain B = the submitted sequence, no HETATM), and `pending_candidates` is empty in every reward directory.

**结果：本 run 产出 75 条唯一 15/15 序列（44 条为此前任何 EGFR run 都没出现过的序列）**

- 路线 A 姿态锚定生成式：**19 条唯一 15/15**（11 条全新 + 8 条历史提案重测），其中 **4 条是纯 BoltzGen 生成式直接过线**（`gw100-16/45/55/57`，窗口 100–113，48 条里过 4 条 ≈8.3%）——这推翻了此前"纯生成式天花板 14/15、必卡 `ipsae`"的结论；另 15 条为生成式骨架上的定向芳香族修复（`gf-16-110Y/110F`、`gf-18-103G`、`g3-00/45/66`、`ra2-s042-102Y`、`ra9-s042-104W-102Y` 等）。223 条评分里 181 条 `fail_stage_i`（AF3 置信整体垮掉，9 项几何规则从未评估）。
- 路线 B 保守优化：**56 条唯一 15/15（53 new + 3 reuse）**，是命中率最高的路线；框架单位点臂约 28/41 过线（`S7T/S11T/T14S/R19K/D62E/A69S` 类、`A61S/D80E/I70V/Y60F/D90E/G42A/M83L/V64I/A23S/A24S/E6Q/M34L/R38K/S49T` 等），CDR3-only MPNN 收敛到 `W104Y+G106D/S109K+E110Y+Y113F` 家族。

**关键证据与卡点**

- 阴性对照：**实验种子 7D12 原序列只有 9/15**（ipTM 0.16、ipSAE 0.00、pDockQ2 0.011，AF3 不能复现其晶体姿态）——该协议不认这个已知结合体的姿态。
- 近通过卡点可复核：`interface_hydrophobicity` 是路线 B 的主要近通过规则（13 条近通过里 12 条），`reuse-nb-s11t-q82e-p2m` 实测 43.48（差 1.52）；路线 A 的 ipsae-only 簇廉价转换点是 `ra9-s042-104W-110E` 与 `gf-16-110W`（ih 44.44，差 0.56）。
- 全批失败频次：`ipsae` 277、`external_iptm` 187、`pdockq2` 159、`ptm` 147、`pae` 145、`plddt` 66、`interface_hydrophobicity` 21、`interface_shape_comp` 12。
- 环境：GPU 锁竞争严重（生成步骤 waiting_gpu 10–20 min），两 lane 都用了只改 `host` 的 `context-local.json`，哈希三段核对一致；路线 A 曾用一次越界 `pkill` 误杀路线 B 的在飞 reward 调用（未改文件，相关候选记为 error 后在 `reward-b13` 重跑成功）。9 条 `Sequence numbering failed`（anarcii 超时）与 1 条 `AF3 cancelled` 为工具失败，未计通过也未计失败。

**主要产物**

- `workers/route-a-anchored-gen/result.md`、`workers/route-a-anchored-gen/scores.tsv`、`workers/route-a-anchored-gen/near-miss-margins.tsv`、`workers/route-a-anchored-gen/reward-*/metrics.json`、`workers/route-a-anchored-gen/gen-w100a/`
- `workers/route-b-conservative/result.md`、`workers/route-b-conservative/scores.tsv`、`workers/route-b-conservative/near-miss-margins.tsv`、`workers/route-b-conservative/reward-*/metrics.json`
- 主会话独立审计：`workers/coordination/audit_scores.py`、`workers/coordination/audit_scores.json`、`workers/coordination/audit_scores.tsv`、`workers/coordination/novelty_check.py`、`workers/coordination/novelty.json`、`workers/coordination/registry-15of15.tsv`（49 条历史已验证序列）与 `registry-near-miss.tsv`

**下一步建议**

- 先把 4 条有明确正余量的近通过做 1 位修正（`ra9-s042-104W-110E`、`gf-16-110W` 的 ih −0.56；`ra3-s042-100W-110Y` 的 shape −0.03），这是最便宜的新 15/15。
- 把 `103G` 这个因果开关逐条施加到剩余 `gw100-*` 母体上（实测 5/16 会崩，必须逐条测），并继续扩窗口采样——纯生成式 8% 直接过线是新颖度最高的产能来源。
- 修 numberer 超时（串行化或换版本），否则多 lane 并发下会持续丢失可评分候选。
- 全部 15/15 与近通过都只是 **AF3 + PyRosetta 结构筛选**结果，本 run 无任何实验结合数据；表达/单体性/稳定性与 SPR-BLI 之前不应称其为结合体。