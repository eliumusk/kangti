**本批总结（EPO VHH，run `20261015-epo-vhh-sft-wave1b-001`）**

**做了什么**
- 2 个原生并行子智能体、两条路线各送一批进 `reward`（fresh AF3 + ipSAE + PyRosetta 15 项规则，`src/biology/reward.json`）。
- Lane A `workers/laneA-anchored-gen/`（姿态锚定生成式）：BoltzGen `nanobody-anything` 锚定 + ProteinMPNN，锚点用**唯一被 AF3 稳定复现的姿态** R1（`d01_spec-epo-denovo_31` 的复合物姿态），而不是无关 VHH2 seed 姿态；31 个新设计，32 条评完。
- Lane B `workers/laneB-conservative/`（保守优化）：以 R1（历史 14/15，只差 `interface_hydrophobicity` 40.91）为基座做界面极性→疏水替换、未测组合、R2 谱系 `percent_interface_cdr` 修复；108 个设计，34 条送评、30 条评完。
- 合计 **67 条送评 / 62 条评完 / 10 条 15/15 = 9 条本批新序列 + 1 条历史候选复测**。

**9 条新的 15/15（`failed_rules=[]`, `unavailable_rules=[]`）**
- Lane B：`lB-R1-S97L-D60V`（ipTM 0.87 / ipSAE 0.738 / pDockQ2 0.843 / iHyd 47.83）、`lB-R1-S97L-S30A`（0.87 / 0.716 / 0.835 / **iHyd 50.0**）、`lB-R1-T56L-D60V`、`lB-R1-T56V-D60V-S97V`（**iHyd 57.14**）— `workers/laneB-conservative/reward-b1|b2/reward-report.json`
- Lane A：`lA-safe-K109Q`、`lA-tip-T105L`、`lA-tip-Y108W`、`lA-cmb-105L-108W`、`lA-cmb-105L-109Q`（iHyd 47.8–52.4，ipTM 0.82–0.86）— `workers/laneA-anchored-gen/reward-a3|a7/reward-report.json`
- 复测对照：`lA-ctl-R1-T56V-D60V` 数值与上一 run 完全一致、`lA-ctl-R1-base` 仍是 14/15（iHyd 40.91）→ **协议可复现**。历史 7 条计为复用，R1 家族累计 11 条 15/15。

**关键结论（本批最有价值的部分）**
- 姿态锚定**不能照搬无关 VHH2 seed**；BoltzGen `structure_groups` 锚定只锁 fold 不锁 A/B 姿态（30 条里 15 条抗原被移了约 23.6 Å）。
- CDR 大范围生成式重设计在 EPO 上**系统性塌方**：22 条 Stage-I 短路（ipTM 0.08–0.64、ipSAE≈0），AF3 要么换表位（43–52 Å）要么保住姿态但界面置信度崩掉。
- 可用的改动邻域很小：通过态基线 `R1+T56V+D60V` 上**容忍位点只有 2/30 个既暴露又离抗原 >8 Å**，且容忍改动**最多叠加 2 个**（第 3 个 ipSAE 掉到 0.525，第 4 个 ipTM 掉到 0.72）。
- 预筛代理失效（阴性结果）：设计姿态疏水比例与 ProteinMPNN 似然都无法区分通过/塌方，只有 AF3 界面置信度能排序。

**未通过的指标 / 未完成**
- 主瓶颈仍是界面置信：`external_iptm`、`ipsae`（含 `external_ptm`/`external_pae`/`pdockq2`）。
- 近通过（只差一条）：`interface_shape_comp` 0.58–0.59（`lB-R1-S97I`、`lA-cmb-109Q-108W`）；`interface_hydrophobicity` 39.1–43.5（T56M/S97M/S30A/T56A/T56L/S54A）。
- R2 谱系 15/15 **未达成**：`percent_interface_cdr` 最高 0.4706 且换回 iHyd 41.18，最好 `lB-R2-Q112T` 14/15（%CDR 0.308）→ 属姿态/界面构成问题，点突变改不动（`blocker-table.md` §5.2）。
- 未评分：Lane B 4 条（编号子进程 120 s 超时，非否决）、Lane A A4(6)+A5(4) 已设计未评，均在各自 `result.md` 列明。
- 环境：宿主 `GPU-node002` 的 8 把 GPU lease 锁长期被其它 run 占满，单次 reward 调用含排队 **20–40 分钟**，这是本批真正的预算瓶颈；期间 Lane B 一度用了私有锁命名空间，已回退并记录（`notes-failures.md` §5.1）。

**证据路径**
- `workers/laneA-anchored-gen/result.md`（543 行，含 F1–F4 方法学结论、`batches/reward-table.tsv`、`batches/af3-prediction-analysis.json`、`scripts/verify_claims.py`）
- `workers/laneB-conservative/result.md`、`blocker-table.md`（16 行 14/15、13/15 卡点）、`ledger-results.tsv`、`notes-failures.md`
- 各批原始报告：`workers/*/reward-*/{reward-report.json,metrics.json,candidates/}`；设计先于评分审计：Lane B 34/34 无违规。

**下一步建议**
1. 继续用 `R1+T56V+D60V` 的「≤2 个容忍替换」邻域加余量（位点集 {T105L, Y108W, K109Q} × {S97L/S97V, S30A}），这是当前唯一稳定过门的空间。
2. Route A 要真正过门，需要有 EPO 特异的 binder 姿态/实验复合物做锚点，或改成固定姿态的局部扩散并把 reward 放进循环；在无关 seed 姿态上做 CDR 重设计已可判死。
3. R2 的 `percent_interface_cdr` 需要骨架级改动（界面构成），不是序列级点突变能解决。
4. 计算规划以 GPU 租约为准：每 lane 1 条流、小批次（4–8 条）、绝不 kill 等待中的 reward 调用，未评候选用**新输出目录**重跑（续跑逻辑会把已记录的错误当已完成）。

所有分数仅为模型结构筛选依据，本构建体无实验结合数据；未测候选不是实验阴性。