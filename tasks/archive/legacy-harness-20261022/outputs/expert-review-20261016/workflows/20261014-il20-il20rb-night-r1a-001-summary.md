Both subagents are completed and closed. Writing the final summary.

**本批结果：产出本靶点历史首个 15/15**

**头条证据**
- `Q35M_S105A` = **15/15 全通过**（本 run 新候选，非历史复用）：`interface_hydrophobicity` 35.71% → **46.67%**、`ipsae` 0.6556、`surface_hydrophobicity` 0.38、`sc_rmsd` 2.25、`pDockQ2` 0.789、`ipTM` 0.82、`pTM` 0.87、`pAE` 4.8684、`shape_comp` 0.66、`hbonds` 5、CDR3 热点接触 7、`percent_interface_cdr` 1.0。相对 14/15 母本 `if306_S34M_E35Q` 仅 **Q35M + S105A** 两点。
- 独立重复：`workers/cons-b-repair/reward-13/reward-report.json`（新目录、同协议，15 项数值与 `reward-08` 完全一致）。我另行核验 PDB 单结构、A 链 152 aa == 固定抗原、B 链 129 aa == 候选序列。提交件 `workers/cons-b-repair/submissions/Q35M_S105A.design.pdb`，设计 sha256 `e62bb12f…`。

**两条路线都真实送评（各送多批）**
- 路线 B（保守优化，`workers/cons-b-repair/`）：从 14/15 母本出发表面/界面算术分解 → `Q35M`（hyd 40.0，其余全过）→ 叠加 1 个**埋藏**位点 `S105A` → 15/15。反例并存：`Q35M_N110L` = 14/15（hyd 50.0 达标但 `surface_hydrophobicity` 0.42 超限），证明**埋藏 vs 暴露是成败分水岭**。共 38 条唯一候选有 fresh 评分，1× 15/15、3× 14/15。
- 路线 A（姿态锚定生成，`workers/gen-a-pose-anchored/`）：BoltzGen `nanobody-anything` 新生成 24 条姿态锚定设计（7EOW 骨架固定、热点 A83/A86/A90、只重设计 CDR）**24/24 全部实测**，最好 8/15，22/24 `sc_rmsd > 20 Å`；历史复用 panel2 的 281 条备好候选评了 34 条，最好 10/15，`pdockq2/ipTM/pTM/pAE/ipSAE` 几乎全灭；单点修复得到 `alt_design-alt_036_E104Y` = **13/15**（hyd 47.37 过线，仅 `ipsae` 0.494、`shape_comp` 0.56 未过，姿态保住 sc_rmsd 2.78）。

**汇总（我独立复算，非子会话自述）**
- 两路线合并 **114 条唯一候选**有完整 fresh 15 项 metrics：**15/15 = 1、14/15 = 3、13/15 = 1**，其余 ≤11。`reward_version = germinal-af3-il20-target-msa-screening-20260930`，与本 run context 一致。
- 卡住的指标：3 条 14/15 的单一失败分别是 `interface_hydrophobicity`（40.0 / 35.71）与 `surface_hydrophobicity`（0.42）；13/15 卡 `ipsae`(0.494) + `interface_shape_comp`(0.56)。系统性瓶颈仍是 `pdockq2/ipTM/pTM/pAE/ipSAE` 这一组“AF3 不认同界面姿态”。

**未通过/未完成（如实保留）**
- `incomplete`（`pending_candidates` 非空，**不等于阴性**）：路线 B `reward-04/05/08/09/12/14/15`；路线 A `repair-02`(5)、`repair-03`(6)、`reward-batch-09`、247 条复用候选未测。
- 环境：GPU 租约是 host 级 `flock` 文件、跨会话长期占满，`nvidia-smi` 空卡仍会 `waiting_gpu`（`GPU wait cancelled` 多次）；`OMP_NUM_THREADS=4` 多流并发曾把 8 CPU 的 load 顶到 ~42。吞吐约 30–45 条/h，与流数无关。

**下一步建议**
- 沿 `Q35M_S105A` 做**埋藏位点**单点扩展（S105 邻位、界面内侧），保持 `surface_hydrophobicity ≤0.40` 预筛后再送评；`S105A` 与 `S105V/L/I/M/C` 的差异说明该位点对姿态极其敏感，必须逐点单测。
- 攻 `alt_design-alt_036_E104Y` 的 `ipsae` 0.494 → 0.6（同为保姿态单点）。
- 所有结论仅为固定 15 项结构筛选的模型评分，**不是实验结合证据**；下一步需表达/单体性与 IL20 结合、IL20RB 竞争实验。