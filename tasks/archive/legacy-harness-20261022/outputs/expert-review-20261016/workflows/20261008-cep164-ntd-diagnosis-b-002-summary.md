已完成四个互补方向的自主探索，所有设计结构均先于评分生成并保留了输入、参数、日志和失败轨迹。

- 结构/证据分析：7O0S 种子界面有 134 个重原子接触；A1 主要接触 CDR2 边缘，A21 接触 CDR3，A6 多由框架/边缘残基接近。详见 [result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-002/result.md)。
- 重建种子经新 AF3 + Rosetta 固定协议评分，15 项结构筛选全部通过：sc_rmsd 2.26 Å、clashes 0、ipTM 0.86、ipSAE 0.7702、interface shape 0.63、hbonds 15 等。证据路径为 `reward_seed/` 及 [result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-002/result.md)。
- 广泛 MPNN/突变集：6 个候选完成 AF3 评分，0/6 全部通过；主要瓶颈是 interface_hydrophobicity（30.77–41.94%，阈值 ≥45%），部分候选还未通过 ipTM/ipSAE。详见 [workers/ensemble/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-002/workers/ensemble/result.md)。
- MPNN CDR 变体：生成 8 个独立设计结构，但批量 reward 运行未产出完整指标，失败与过程日志保存在 [workers/mpnn/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-002/workers/mpnn/result.md)。
- CDR3/热点方向：生成 4 个候选并启动 AF3，结果仍在 `workers/interface/artifacts/reward_cdr3/`，未将未完成任务当作通过证据。详见 [workers/interface/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-002/workers/interface/result.md)。

当前最可靠候选是实验结构保留的 36Z 种子；其通过的是计算结构筛选，不能替代结合实验。下一步应优先完成 CDR3 reward，并针对界面疏水性瓶颈设计保守的芳香/疏水接触改造，同时保持 A1/A6/A21 接触几何和固定评分协议。