本轮围绕 EGFR domain III 进行了界面定点、ProteinMPNN、框架/表面改造和独立 CDR3 backbone/pose 探索，并根据首轮结果追加两轮定向组合。共完成 38 次固定 reward 评估（均有效、无缺失指标），包含 36 个独特 B 序列；其中 35 个为新序列，另含 7D12 seed 参考和重复序列控制。

最终有 2 个候选通过全部 15 项模型筛选：

- `bb3_control_mpnn1_f47y`：sc_rmsd 2.08 Å、pDockQ2 0.779、pLDDT 0.9344、ipTM 0.88、PAE 4.17 Å、ipSAE 0.7575。
- `bb3_combo_mpnn1_f47y_y60t`：sc_rmsd 2.20 Å、pDockQ2 0.7672、pLDDT 0.9338、ipTM 0.88、PAE 4.25 Å、ipSAE 0.7354。

两者均满足热点接触、CDR3 接触、界面形状、氢键和疏水性门槛。完整原始证据见 [reward-report.json](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/backbone/reward_final3/reward-report.json) 和 [backbone/result.md](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/backbone/result.md)。

在其余 36 个未通过条目中，sc_rmsd、external_iptm、ipSAE 各失败 36 次；pDockQ2 和 external_pae 各失败 35 次；external_plddt 失败 32 次、external_ptm 失败 33 次。clashes 和 interface_hbonds 在 38 次评估中均通过。各方向的完整结果保存在 [interface](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/interface/result.md)、[mpnn](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/mpnn/result.md) 和 [framework](/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/framework/result.md) 目录。

7D12 是已有晶体实验结合物，但在本次 target-only MSA 协议下 seed 本身也未通过，说明该协议尚未被实验校准。两个最终候选只是计算筛选通过，不代表实验结合或亲和力；下一步应优先复核冻结序列/结构并进行湿实验验证。