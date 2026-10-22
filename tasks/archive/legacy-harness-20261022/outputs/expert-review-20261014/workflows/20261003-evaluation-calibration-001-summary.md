研究已完成，四个子智能体均正常收尾。完整证据见[校准报告](/data/fenyiliu/kangti/runs/20261003-evaluation-calibration-001/reports/calibration-report.md)。

本轮冻结14个输入，使用预指定的两个新seed、每seed两个样本，共生成56个AF3样本；未扩量设计或修改生产评分。

- **实验复合物恢复**：五个参考的20个样本均未通过六项置信联合条件，也均未通过实验参照 `sc_rmsd` 门槛。CTLA4保留框架/CDR3却未恢复结合姿态，说明自身折叠与对接必须分别判断。
- **EGFR复现**：四条历史全过候选仅保持 **4/8** 次全过，只有 `mpnn-018` 两个新seed均通过。失败涉及疏水比例、ipSAE、结构一致性及界面置信。
- **HSA-DII复现**：四个冻结输入为 **0/8**，其中m004为 **0/2**；其置信指标通过，但疏水比例及一次 `sc_rmsd=7.01 Å` 未过。
- **追加因果诊断**：[固定AF3结构、改变Rosetta seed的九条件实验](/data/fenyiliu/kangti/runs/20261003-evaluation-calibration-001/workers/hsa_repro/result-02.md)出现两个输入的门槛翻转；其中一次仅因界面分母21→20，使42.86%→45.00%。

全部样本、原排名、缺失指标和纠错记录均保留，[最终核验](/data/fenyiliu/kangti/runs/20261003-evaluation-calibration-001/reports/final-verification-01/checks.json)通过。历史Germinal非结合误放反例仍成立。

当前指标可用于**匹配构建体下的结构诊断和设计一致性筛查**，不能作为实验结合证据。已有充分理由另立重复性诊断研究，尚不足以替换reward或调整阈值。下一步应优先开展构建体匹配的正负结合验证；完整白蛋白效应及筛选对真实结合的区分能力仍未知。