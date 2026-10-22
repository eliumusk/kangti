**两条路线都真跑了并各送出 reward 批量；本批把 15/15 做出来了：156 条有效评分里 25 条 15/15（24 个唯一序列），全部来自保守优化路线；姿态锚定生成式路线 0 条 15/15、天花板 13/15。**

**路线产出**
- 路线 B 保守优化（`workers/cons-opt/`，1 个子智能体，82 条测完、`pending=0`）：**25×15/15、6×14/15、4×13/15**。高产方向是 D29S 通过骨架上的**框架（paratope 外、溶剂暴露）保守点突变**及其双/三点组合，以及「CDR3 × 高余量框架」组合。代表：`b2-D62E`（sc_rmsd 1.98、ipSAE 0.734、ipTM 0.86、界面疏水 56.25）、`b5-S11T-p2m009`（1.75 / 0.753 / 0.87 / 50.00）、`b2t-D62E-A75S-K87R`（2.15 / 0.758）。
- 路线 A 姿态锚定生成式（`workers/gen-anchored/`，1 个子智能体，74 条实测、48 条 `pending` 如实未计）：**BoltzGen** `nanobody-anything` + D29S scaffold，CDR3-only（39 序列）与 micro-CDR3 100–113（39 序列）均 completed；**BindCraft2** `binder_scaffold=D29S-binder` + `mutate_positions=B97-113` + forced-targeting 44/47/49，4 个窗口 16 条轨迹、**0 条被其自身接受**（13 条轨迹设计仍送评）；IgGM `not_run`。最好 **13/15**：`design-d29s-cdr3_32`（只差 `interface_shape_comp` 0.58、`interface_hydrophobicity` 38.10）、`fix32-G110H-S109A`（只差 `ipsae` 0.447、界面疏水 42.86）。
- **姿态锚定本身是成立的、但仍不够**：BoltzGen 设计框架序列 100% 等于 D29S、框架 Cα 0.058–0.161 Å；BindCraft2 框架保留 105/105、Cα 0.257–0.401 Å。真正卡住生成式的是**界面组成**——生成式 CDR3 富集极性残基，界面疏水掉到 35–43，且**把界面极性位点改成疏水会直接把 ipTM 打到 0.20–0.30**（AF3 眼里这些极性位点是承重位点），所以「补疏水」与「保姿态」在本靶点直接冲突。

**未通过指标（可复核）**
- 全批 156 条实测的失败频次：`ipsae` 123、`external_iptm` 118、`pdockq2` 116、`external_ptm`/`external_pae` 114、`sc_rmsd` 113、`interface_hydrophobicity` 102、`interface_shape_comp` 64——失败基本成组出现，本质是**预测姿态被打崩**。
- 仅差一条的 14/15（6 条，全在保守路线）：`b1-E44W`（`ipsae` 0.582，差 0.018）、`b1-Q39F`（疏水 42.86）、`b3-108E_L-39Q_F`（`shape` 0.59）、`b5-T14S-p2m009`、`b5-T69S-D62E-p2m009`（疏水 39.13）、`b6-E44W-D62E`（`ipsae` 0.476）。
- 已证伪方向：界面/CDR3 极性→疏水替换（sc_rmsd 9–25、ipSAE≈0）、CDR1/CDR2 重采、de novo 姿态；生成式整段 CDR3 重设计在本靶点天花板 13/15。

**证据路径**
- 两个子智能体主报告：`workers/cons-opt/result.md`、`workers/gen-anchored/result.md`（含逐条 15 项指标、命令、失败码、历史复用标注）；中间记录 `workers/*/progress.md`；`workers/gen-anchored/scores.tsv`、`bindcraft-anchoring-evidence.json`。
- 原始评分与产物：`workers/cons-opt/reward-batch*/metrics.json`、`workers/gen-anchored/reward-*/metrics.json`（均含 AF3/ipSAE/geometry 产物与 `pending_candidates`）；生成侧 `generation-d29s-cdr3*/`、`structures-*/`、`a2-repack|a2c-repack|fix32-repack/`。
- 主会话独立复算：`workers/coordination/audit_scores.py` → `workers/coordination/audit_scores.json`；两 lane 的 `context-local.json` 与 `context.json` 差异经比对**只有 `.host` 与 `.gpu_ids`**，`target`/`reward`/`calculator` 逐字节相同，全部 records 无 provenance 漂移；通过候选最小 `sc_rmsd` = 1.75（无 AF3 回填）。

**下一步建议**
1. 做大数量仍靠保守路线：在已验证框架旋钮（D62E/S11T/A75S/K87R/K76R/N84D/T69S + n006 位点）上继续组合，并与「框架 × panel2-mpnn009 CDR3」系统互配；`interface_hydrophobicity` 缺口优先用 D62E 补（+8.6 点），`ipsae` 缺口换框架位点而不要再叠 D62E/K87R。
2. 生成式路线要冲 15/15，须把可动区收窄到 3–6 个位点（整段 CDR3 已到 13/15 上限），或先在 `fix32-G110H-S109A` 上做「保 ipTM + 补 2 个界面疏水」的 1–2 残基搜索；48 条 `pending` 可用同候选文件 + 同 `--output` 续跑。
3. 任何进一步的表述/单体性/SPR-BLI 之前都不应称结合：**25 条 15/15 只是固定协议的结构筛选结果**，且大多是 D29S 近邻（+1–4 个框架替换），不代表候选间功能等价，本批**没有任何实验结合证据**。