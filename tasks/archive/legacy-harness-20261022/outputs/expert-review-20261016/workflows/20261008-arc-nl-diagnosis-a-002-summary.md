本次探索已完成，所有子智能体均已正常收尾。

- 热点定向 ProteinMPNN：8 个候选中 3 个通过全部 15 项结构筛选（mpnn-003/004/007）；保守复核 6 个变体中再有 4 个通过。最佳指标见 [task-01 reward metrics](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-01/metrics.json>) 和 [follow-up metrics](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-01/reward-followup/metrics.json>)；通过者 sc_rmsd 约 1.86–2.66 Å、ipSAE 0.631–0.763、ipTM 0.86–0.91。
- 独立广谱探索：8 个候选中 6 个通过；详见 [task-04 result](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/result.md>) 和 [metrics](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-04/reward1/metrics.json>)。
- CDR3/几何方向：初始 3 个及复核 3 个均未通过，主要失败为 sc_rmsd 约 23–41 Å、ipSAE/pDockQ2 接近零、CDR3 热点接触不足；证据见 [task-03 result](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-03/result.md>) 和 [follow-up](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-03/result-followup.md>)。
- 低突变序列方向：3 个候选均未通过，详见 [task-02 follow-up](</data/fenyiliu/kangti/runs/20261008-arc-nl-diagnosis-a-002/workers/task-02/result-followup.md>)。

目前最有依据的后续候选是 task-01 的 robust-003a、robust-004a、robust-004b、robust-007a，以及 task-04 的 vhh04-01/03/04/05/06/07。它们仅代表冻结 AF3/PyRosetta 结构筛选通过；本次没有实验结合或功能测量，不能视为实验阳性。