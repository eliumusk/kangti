已完成四路并行探索，并等待所有子智能体正常收尾。

- **种子成熟化**：8 个 ProteinMPNN 变体、5 个独立结构设计并评分。5 个候选的 sc_rmsd 为 1.64–2.68 Å，pDockQ2 最高 0.602，ipTM 最高 0.87；主要失败是 interface_hydrophobicity（34.48–44.83%）。证据见 [task-01/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-01/result.md) 和 [reward1/result.json](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-01/reward1/result.json)。

- **疏水性修复迭代**：3 个变体均达到 interface_hydrophobicity 51.61–58.82%，但分别失败于 shape、surface_hydrophobicity 或构象崩塌/sc_rmsd 35.69 Å。见 [followup_result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-01/followup_result.md)。

- **去 novo CDR3**：6 个候选均未全通过；最佳候选除 interface_hydrophobicity 41.38% 外其余指标通过。见 [task-02/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-02/result.md)。

- **结构接触重设计**：基于 A1/A21/A6 接触分析设计 5 个候选；固定种子通过全部规则，其余主要只差 interface_hydrophobicity，A98N/A100S 组合还导致 AF3 界面置信度显著下降。见 [task-03/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-03/result.md) 和 [reward-1/result.json](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-03/reward-1/result.json)。

- **多样化验证**：生成 8 个序列、4 个预 AF3 结构并保留失败调用；部分候选 AF3 ipTM 0.82–0.84、pTM 0.85，但完整 15 项结果未全部完成。见 [task-04/result.md](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-a-002/workers/task-04/result.md)。

当前最可靠的结构筛选阳性是保留的 36Z 种子；新设计尚未获得同时满足全部规则的候选。下一步应围绕保持已验证姿态和界面疏水比例，进行单点或双点保守替换，并重点监测 shape、surface hydrophobicity 与 sc_rmsd 的耦合。所有结果均为 AF3/Rosetta 结构筛选证据，不代表实验结合。