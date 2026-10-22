全部子智能体已进入终态（`wait_agent` 对两个会话均返回 `completed`），两条路线的 `result.md` 已落盘。以下是本批总结。

**结果：该靶点首次拿到 15/15**
- 共 **389 条候选完成 fresh reward**（新 AF3 + ipSAE + PyRosetta，协议 `germinal-af3-il4ra-target-msa-screening-20261003`，与历史可比）。
- **25 次测量级 15/15 全通过 → 16 条独立序列**；**35 条观测的 `external_ptm ≥ 0.80**`。此前 241 条历史记录的 `external_ptm` 最大只有 0.79（0.8 桶为 0）。
- 最佳：`an3_design-e3_03`（**纯 BoltzGen 姿态锚定 CDR 重设计**）pTM 0.83 / ipTM 0.88 / ipSAE 0.738 / sc_rmsd 2.56；`h_K57R` ipSAE 0.7186 / pDockQ2 0.7569；`bi2x52H` sc_rmsd 1.82 / ipTM 0.89。

**两条路线都交了货**
- 路线 A（姿态锚定生成式）：BoltzGen `nanobody-anything`，scaffold = `seed-complex.pdb` chain B、只设计 CDR、抗原带 hotspot 40/64/70 → 生成 55 条设计，最佳为 15/15 的 `an3_design-e3_03`；另在 seed 骨架上做 B32/B52/B59 定向饱和突变，命中 `bi2x52H`（B52 R→H）与 `bi2c51V`。
- 路线 B（保守优化）：seed/`bi2_s55t` 骨架 + ProteinMPNN + PyRosetta repack → 253 条评分、11 条 15/15，并用**独立构建管线**复现了 `bi2x52H`（`repro-52H`，sc_rmsd 1.79 vs 1.82，其余 14 项一致）。
- 链路校验：`ctrl-best-rebuild` 逐项复现历史 14/15 的 `bi2_s55t`，证明与历史直接可比。

**机制与一处更正**
- pTM 是「最优单残基」统计量（d0=6.51，316 token），由抗原链 A33–A37 / A71–A75 与 **B32/B52/B59** 的界面预测置信度决定。
- 姿态是「刀锋」：CDR1 四突变与 CDR2 三突变**必须联合**才锁住姿态；B32=Y 是硬性要求（13/13 取代丢姿态）。
- 我 11:20 前写的「0.79 是结构性天花板」**已被推翻并更正**：route B 的 B52 扫描库 18 种里只评了 11 种，缺口恰好是唯一可行的 H。更正记录在 `workers/_coordinator/correction-01-ptm-ceiling-refuted.md`。

**未通过 / 未完成（如实保留）**
- 失败频次最高：`ipsae` 345、`external_ptm` 340、`external_iptm` 328、`external_pae` 327、`pdockq2` 322、`external_plddt` 291（Stage I 不过即短路，Stage G 记 `not_evaluated`，属设计行为非故障）。
- 5 个 route-B 分片（`reward-s1/s4/n2/k3/h3`）没有最终 `reward-report.json`：`s1` 在 GPU 调度时被取消（B52 的 A–I 子集恰在其中），其余为未跑完；已测结果保留在各 `metrics.json`，通过项已由此补齐。`reward-h3` 尚有 1–2 条候选在 deadline 前未收尾。
- GPU lease 竞争是全程瓶颈（`waiting_gpu`、`minimum_free_gpu_mb=20000` 差约 1 GB）。
- 两条余量极窄：`h_T58A` 的 `percent_interface_cdr = 0.5000`、`h_S29A` 的 `interface_hbonds = 3.0`。

**证据路径**
- `workers/route-a-boltzgen-anchor/result.md`（253 行，含 15 项指标表与 B52 化学对照）、`workers/route-b-conservative/result.md`
- 15/15 报告：`workers/route-a-boltzgen-anchor/reward-r1, r5, r7, r8/reward-report.json`、`workers/route-b-conservative/reward-h1/reward-report.json`
- 汇总与复核：`workers/_coordinator/summarize_rewards.py`、`workers/_coordinator/all-records.json`、`workers/_coordinator/correction-01-ptm-ceiling-refuted.md`

**下一步建议**
1. 优先做实验验证（表达 / SPR / BLI / 功能抑制），候选顺序：`an3_design-e3_03`、`h_K57R`、`bi2x52H`、`bi2c51V`。
2. 补跑未完成分片；对 B52H 背景做 52×32×59 联合扫描以扩大通过集合，并盯住上面两条窄余量规则。
3. 全部数字仅为结构筛选结果，不是实验结合证据；糖链、膜锚与第二个 A–B 拷贝均未建模。