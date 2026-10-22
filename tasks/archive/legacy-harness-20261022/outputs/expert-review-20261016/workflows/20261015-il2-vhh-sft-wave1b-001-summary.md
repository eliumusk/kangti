Both sub-agents are in terminal states (lane B completed; lane A errored on a platform API fault after its work was on disk), no GPU processes remain. Writing the final summary.

**本次 run 总结（2026-10-15，IL2 F42A VHH，2 个并发子智能体：lane-a-pose-gen / lane-b-cons-repose）**

**结果：4 条候选 15/15 全过（IL2 历史上首次；历史最好 10/15）**
- `m5_N109F`（lane A，`rw2-m5_b09mut_01`）：`iptm 0.80 / ptm 0.85 / pae 6.12 / ipsae 0.6130 / pdockq2 0.7188 / plddt 0.8819 / sc_rmsd 1.72 / hbonds 3 / hyd 50.0 / pic 0.938`
- `p18-I104N`（lane B，`reward-p18-01`）：`ipsae 0.6318 / iptm 0.81 / ptm 0.85 / pae 6.06 / pdockq2 0.6952 / sc_rmsd 2.40 / hbonds 4`
- `p10-r3b-mpnn-013`（`reward-p10-05`）：`ipsae 0.6067 / iptm 0.80 / pae 6.18 / sc_rmsd 2.07 / hbonds 3`
- `p12-015-N109Y`（`reward-p12-02`）：`ipsae 0.6015 / iptm 0.80 / hbonds 4 / hyd 66.67`
- 另有 5 条 14/15（唯一未过 `interface_hbonds`，实测 1–2 个 H 键；最高 `p12-E-mpnn-026` ipsae 0.6474/iptm 0.81）。

**尝试了什么**
- 两条路线并行，共实测 **535 条候选**（lane A 309 / lane B 226）fresh AF3 + 15 项规则；**93 条已建结构但未测完**（GPU 竞争，非阴性）。全部为同一协议 `germinal-af3-il2-target-msa-screening-20261002`。
- Route A：BoltzGen `nanobody-anything` 姿态锚定、只重设计 CDR，换了 5 个锚定姿态家族（7D12 seed 几何姿态 / 自建 2B5I IL-2Rβ 真实姿态 / panel2 母本姿态 / lane B 最强候选姿态），再叠加"换锚定骨架 + ProteinMPNN 重采样"。
- Route B：历史候选复用（上一段被截断 run 的 16 条未评分设计、panel2 母本）+ ProteinMPNN/PyRosetta design（mutate+6 Å repack）保守优化 + 单点衍生 + 文献/PDB 检索。
- 分派/反馈共 5 轮文字反馈（每 lane `feedback-01..05.md`），每轮都由真实 reward 真值驱动。

**独立复核（主会话）**
- `workers/main-audit/pass-verification.json`：4 条通过候选全部通过完整性检查——单 model、链序 A/B、A 链=目标序列、B 链=提交序列、设计落盘时间**早于**对应 reward 调用、reward 内 design 副本 sha256 一致、存在 `tools.py design` 记录（未用 AF3 预测回填）。
- `workers/main-audit/summary.json` + `aggregate.py`（只读工具产物、不重算）。

**关键机制发现（可复核）**
- **Stage I 只取决于 B 链序列**：AF3 输入只有 sequences+MSA、无坐标/template；同一序列换姿态六项 Stage I 数值**逐位相同**（`lane-a-pose-gen/reward-01c` vs seed 姿态）。
- **几何 9 项只在 Stage I 全过后才计算**（`src/biology/measure.py::assemble_candidate`，该文件今天 07:40 被改）：本 run 526/535 是 `short_circuit`，几何项是 `not_evaluated` 而非阴性 → 因此"只差 interface_hydrophobicity 的 14/15"在当前口径下不可出现；旧批次（10-14 及更早）几何始终计算，跨批比较需注意。
- **表位诊断**：panel2 家族的 AF3 预测界面正落在热点斑块（E15 3.19 Å / D20 2.84 Å，B 侧 92% 在 CDR）；历史最佳 ipTM 0.68 的 `h3core8` 家族落在 site I（CD25 表位，离热点 13–23 Å），结构上不可能过热点三闸；伪造 seed 姿态 ipTM 0.12/ipSAE 0.0（0/15）。
- 纯 BoltzGen 锚定生成的序列绝大多数 AF3 不认可（ipTM 0.07–0.16），但 `gen-c01_spec_il2_fixed_14` 以 `iptm 0.78 / ipsae 0.6038` 仅差 `pae 8.18` 一条；**真正过门的链路是"锚定在 AF3 自洽的 panel2 家族姿态 + ProteinMPNN CDR 重采样 + 单点界面修饰"**。
- PDB 中不存在真实 VHH×IL-2 复合物（38 个 IL-2 条目 ∩ 85 个纳米抗体条目 = ∅），无实验姿态可用。

**未通过指标（535 条实测的失败次数）**
`ipsae` 525 > `external_iptm` 491 > `external_ptm` 473 > `external_pae` 447 > `pdockq2` 437 > `external_plddt` 278；几何类只有 `interface_hbonds` 由 5 条候选触发（1–2 vs ≥3）。40 条"只差一条"里 34 条卡 `ipsae`（0.46–0.60，0.58–0.60 近乎空档），5 条卡 `interface_hbonds`，1 条卡 `external_pae`。

**证据路径**
- `workers/main-audit/{summary.json,pass-verification.json,aggregate.py,verify_passes.py}`
- lane A：`workers/lane-a-pose-gen/{result.md,scores.tsv,gen-c01..c07,repose/,rw2-*,deriv/}`（⚠️ 其 `result.md` 为 15:05 版本，此后它的子会话因平台 API 错误终止；15:05 之后的真值在该 lane 的 `rw2-*/{metrics.json,reward-report.json}` 与我的 `main-audit/summary.json` 里）
- lane B：`workers/lane-b-cons-repose/{result.md,scores.tsv,direction-table.json,reward-*,lit/,reuse/sha256-ledger.txt}`

**下一步建议**
1. 已在 15:30 前停 GPU；**93 条已落盘但未测的结构**（两 lane 的 pending 清单）用同一 `--output` 续跑即可，无需重算。
2. 主攻 `ipsae`：在已验证的 `p10-r3b / p12 / p18` 线上做环区重采样（单点优先；本 run 记录显示叠点会同时打崩 `ipsae` 与 `sc_rmsd`），并对 5 条 `interface_hbonds` 1-fail 做氢键补齐型单点。
3. 结果均为**模型结构筛选分数，不构成实验结合或不结合证据**；4 条通过候选的序列与设计坐标已落盘，可优先送实验验证（结合位点为 IL-2 site II：E15/D20/S87 斑块）。