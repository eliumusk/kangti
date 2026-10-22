已完成四路并行探索、两轮反馈迭代和全部评分进程，63 次完整评估、60 个独特序列，所有指标均有实际输出。

固定 15 项结构筛选中唯一全通过候选为 `t2_e44q_h31y_t58v_a75s`（突变均在 VHH B 链，抗原 A 链保持不变）：

`QVQLVESGGGLVQAGGSLRLSCAASGFPVNYRTMAWYRQAPGKQREWVAAIESHGQEVWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA`

证据：

- 结构：[fixed_antigen_design.pdb](/data/fenyiliu/kangti/runs/20261008-cfl1-diagnosis-a-001/workers/interface_analysis/task02/designs/t2_e44q_h31y_t58v_a75s/fixed_antigen_design.pdb)
- 完整报告：[result-task02.md](/data/fenyiliu/kangti/runs/20261008-cfl1-diagnosis-a-001/workers/interface_analysis/task02/result-task02.md)
- sc_rmsd 2.04 Å、pDockQ2 0.5401、ipTM/pTM 0.84/0.86、ipSAE 0.6680、PAE 5.9429 Å、界面疏水性 55%、表面疏水性 0.40；其余热点、CDR、形状和氢键规则也全部通过。

其他方向中，保守单点和 MPNN 候选多次达到 14/15，主要失败界面疏水性；物理修复的 cdr3-mpnn-006 形成了 2.024 Å 的建模二硫键并消除严重跨链重叠，但仍为 14/15。相关完整结果见 [MPNN 报告](/data/fenyiliu/kangti/runs/20261008-cfl1-diagnosis-a-001/workers/mpnn_sequence/result-task02.md)、[姿态报告](/data/fenyiliu/kangti/runs/20261008-cfl1-diagnosis-a-001/workers/pose_refine/result-task02.md) 和 [保守变体报告](/data/fenyiliu/kangti/runs/20261008-cfl1-diagnosis-a-001/workers/conservative_cdr/result.md)。

这些是固定 AF3/Rosetta 结构筛选结果，不是实验结合证据。提交结构仍有转移复合体遗留的物理构建限制，Cys 氧化状态未知；下一步应先独立审查该全通过候选的构建与表达稳定性，再进行结合、竞争和功能实验。