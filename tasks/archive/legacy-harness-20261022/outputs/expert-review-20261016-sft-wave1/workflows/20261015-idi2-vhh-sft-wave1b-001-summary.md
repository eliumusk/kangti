Both routes are terminal, no orphan processes, no OOM. Final verification passed. Here is the run summary.

**本批结论（IDI2 / VHH，模型结构筛选，非实验结合证据）**

两条路线都交了候选，并且都做出了 15/15。全 run 合并（主会话从各 `reward-*/reward-report.json` 独立复算）：**127 条独特候选完成 fresh AF3 + 15 项规则评分 → 48 条 15/15、18 条只差 1 条规则的近通过**。48 条中 **17 条是历史库存复用、31 条是本批新构建**，两条路线的 15/15 集合无重叠。

- Route A（姿态锚定生成式 + 库存 + 母本迭代）：73 条已评 → **26×15/15**、14×14/15
- Route B（保守优化：母本迭代 / 组合重设计 / `D110L` 定向复制）：送评 54 → 48 条完整评分 → **22×15/15**、4 条近通过

**最有效的配方（两条路线独立复现）**
- `D110L` 单点（有时配 `S120A`，或换成 `S119A`）：本批最强杠杆，Route B 的 `reward-r7` **8/8 全过**；把 14/15 母本的 ihb 从 44.4 顶到 47–58%，同时保住 ipsae/ipTM。
- seed 骨架**逐字**组合 `T28D,S30A,D54S,G56S,T118P,S120A,W121F` → ihb 50.0、ipsae 0.769、sc_rmsd 2.06。
- 48 条 15/15 的区间：ihb 46.67–58.82、ipsae 0.625–0.808、sc_rmsd 1.26–2.84、ipTM 0.81–0.90、surface_hydrophobicity 0.33–0.39。

**关键负结论 / 未过指标**
- **99–104 是禁区**：`D100V` 单点或组合共 8 条全塌（ipTM 0.08–0.18、ipsae 0），唯一例外是 `w115_10` 母本。
- **组合必须逐字复刻**：在 `r35_*` 上只动一处（去掉 `W121F`、`T118P→T118D`、加 `S53P`）7 条全塌。
- 仍未过的主要是 `interface_hydrophobicity ≥45`（12 条近通过，值 38.89–44.44）；其余边界：`ipsae` 2 条（0.575/0.595）、`interface_shape_comp` 3 条（0.55–0.57）、`surface_hydrophobicity ≤0.40` 1 条（0.41，与 ihb 存在张力，修法是把一个**非界面**暴露疏水残基改成极性）。
- 口径：reward 早期 AF3 规则 fail 会让后面 7 条 PyRosetta 规则标 `not_evaluated`（**≠ fail**），报告里已分开统计。
- 8 条因 `ValueError: Sequence numbering failed`（IMGT 编号步）无指标，如实保留；**无 OOM**（`oom_kill` 0），额外损失来自主机级 GPU flock 排队。

**证据路径**
- 合并汇总：`workers/_main/aggregate-now.json`、复算脚本 `workers/_main/aggregate.py`
- 母本/库存索引：`workers/_main/parents-index.json`（106 条 14/15 母本含 design.pdb）、`reuse-fresh-unscored.json`（203 条未评分库存）
- Route A：`workers/route-a-anchored-gen/result.md`、`progress.md`、`reuse/`、`designs/`、`reward-*/`
- Route B：`workers/route-b-cons-opt/result.md`、`progress.md`、`designs/`、`parents/`、`reward-*/`
- 主会话三轮反馈：`workers/{route-a-anchored-gen,route-b-cons-opt}/feedback-0{1,2,3}.md`
- 抽检 3 条 15/15 的 `design.pdb`：单 model、A=抗原 233 aa 在前、B=binder 在后且与候选 JSON 序列一致；provenance `evaluator=germinal-af3-live`、`prediction_executed=true`。

**下一步建议**
1. 直接续跑已备好未评的存货（零生成成本）：Route A 的 T2 库存 **97 条已过契约校验但 0 条评分**；Route B `batch-r9.json` 的 11 条 `D110L+S120A`/`S119A` 结构已建好。
2. 把 18 条近通过定向顶过线：ihb 44.44 只差 9/18 的 1 个疏水界面替换；`ipsae` 0.575/0.595 的两条各只改 1 处。
3. 不要再对已证窗口（`115..121`）用默认采样重跑 BoltzGen —— Route A 实测 16 条里 11 条复现了已评分序列。
4. 修 IMGT 编号失败（8 条），否则这类序列永远拿不到指标。