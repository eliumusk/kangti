## 本批做了什么

2 个原生原子智能体（并发 2，无嵌套 Codex/无下级派发），全部经 `src/generate.py` 入口调用固化生成式工具，候选"先设计、后评分"，评分统一走 fresh `reward`（新 AF3 + ipSAE + PyRosetta，15 项规则 + IL20 target-MSA 协议）。

- Worker A（`workers/boltzgen-il20/`）：**BoltzGen nanobody-anything** 四条 campaign——A 通用 7eow 骨架（3 次入队始终 `waiting_gpu`，未产结构）、B 历史家族骨架+全 CDR 重设计（48 条）、B2 保 CDR3、C 通用骨架（13/48 被杀）、repose 零设计区 co-folding 重摆姿态。
- Worker B（`workers/rfantibody-il20/`）：**RFantibody** 全链路真正跑通（rfdiffusion→proteinmpnn→rf2→qvextract 全 rc=0，修好了历史 `OSError`：`RFANTIBODY_ROOT` 改指可写目录），38 条 RF2 复折候选；随后按证据转向 **BoltzGen** campaign C/C2（KN035 骨架 16 条）、D（冻结 CDR3 保家族化学 8 条）、E（仅重设计 CDR3 12 条）。
- 我（协调者）跑了 2 条 control、写了内存/并发实测反馈与 6 份 `workers/coordinator/feedback-*.md`，并用独立脚本复核全部候选格式（`verify_submitted.py`）。

## 结果证据

- **本靶点历史上第一条 15/15**：`repose_histfix` —— 历史 14/15 序列（`iface_r1_k31s`）逐字不变、由 **BoltzGen co-folding 重摆姿态**：`sc_rmsd 3.11 ✅`（历史姿态 26.28 是唯一失败项）、ipTM 0.84、pTM 0.89、pLDDT 0.9125、PAE 4.13、ipSAE 0.7224、pDockQ2 0.7058、clashes 0、热点/CDR 相关 4 项全过、shape 0.60、hbonds 9、iface_hydro 50.0。证据：`workers/boltzgen-il20/reward-repose/metrics.json`。
- **新序列最好 12/15**：`Bsm_design-b_0`（历史家族骨架 + CDR 重设计，BoltzGen 自折叠姿态）`sc_rmsd 3.12`、ipTM 0.80、pDockQ2 0.4713，只差 `ipsae 0.58683`、`shape_comp 0.56`、`iface_hydro 44.0`。证据：`workers/boltzgen-il20/reward-bsmoke/metrics.json`。
- Control 复现：历史家族重评**精确复现 14/15、sc_rmsd 26.28**；种子 KN035 支架 4/15。证据：`workers/coordinator/control/reward-01/`。
- 汇总表：`workers/coordinator/all_results.tsv`、`summary.json`；子智能体完整记录：`workers/boltzgen-il20/result.md`、`workers/rfantibody-il20/result.md`。

## 未通过 / 未解决

- 评分口径（互斥）：**完整评分 13 条新设计 + 2 条对照**；通过分布 15/15×1、12/15×1、8/15×1、6/15×3、5/15×2、4/15×4、3/15×1。**环境失败未评分 57 条**，另有 **59 条已生成未尝试**（共 125 个唯一候选、124 条唯一序列，全部通过格式校验）。
- RFantibody 路线在 IL20 系统性失败：8 条 `sc_rmsd 19.05–57.01`、ipTM 0.11–0.19、ipSAE 0.0（该路线在其它靶点可用，本靶点不成立）。
- 3 项顽固门槛：`ipsae ≥0.6`、`interface_shape_comp ≥0.6`、`interface_hydrophobicity ≥45`——AF3 侧基本由序列决定，CDR 重设计会把它们压到门槛下（44.0/0.56/0.587）。
- **决定性环境故障**：15:53 UTC 起本容器 CUDA 整体失效（GPU0 掉总线 `0000:16:00.0: Unknown Error`，`cuInit(0)=999`，`torch.cuda.is_available()=False`，JAX 只剩 cpu/tpu），持续到收尾未恢复；uid=1013 无法复位。它不是"未过筛"，48 条 campaign B、8 条 campaign D 等因此完全没有指标（`workers/*/ENV-ALERT.md`、`STATUS-BLOCKER-cuda.md`）。IgGM 确认不可用（坏符号链接）；Germinal、mBER 本批未启动。

## 下一步建议

- **恢复后先补评、不要重跑生成**：reward 会跳过已记录 id（**含 error 记录**），必须换新输出目录：`python3 src/tools.py --context workers/boltzgen-il20/context-local.json reward --output workers/boltzgen-il20/reward-B-all2 --candidates workers/boltzgen-il20/campaign-b/candidates-all.json`；Worker B 同款命令见其 result.md（`reward-04/05` + `candidates-{family,c}-pool.json`）。
- **优先"保 CDR3 家族化学"的窄设计**（campaign B2/D 假设）：B2 只 design CDR1/CDR2、冻结 SYDPEGYF，是当前最高命中率方向；已就绪待评。
- **不要用 Boltz-2 内部界面置信预筛**：`repose_histfix` 的 Boltz-2 指标 iptm 0.15/`design_to_target_iptm 0`，AF3 却给 0.84——两者不相关，应靠序列多样性 + reward 判定；同一序列的多个姿态不要重复计为多个候选。
- 本批 15/15 是**历史序列复用 + 新增生成式姿态**：`sc_rmsd` 由 Boltz-2 族 co-folding 提供、AF3 独立复现，两模型同族**可能偏乐观**；全部指标只是模型结构筛选，**不是实验结合或 IL20RA 阻断证据**。