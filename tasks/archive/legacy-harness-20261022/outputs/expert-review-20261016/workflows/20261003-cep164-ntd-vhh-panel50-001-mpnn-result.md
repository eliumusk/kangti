本轮完成 7 条独特新 VHH 序列的完整结构构建与固定 reward，其中 4 条通过全部 15 项。结果支持保留晶体接触残基身份的 CDR 联合改造可以维持可建模的识别模式；没有实验结合或亲和力改善证据。两个模块各自通过，联合通过不能被解释为必须的生化协同。跨背景检验进一步定位了一个只在组合背景中出现的预测失败。

工作与来源：先读取 task-01.md、prompts/worker.md、context.json 和科学工具帮助。使用 7O0S cognate 36Z 原始晶体，复制到 seed-complex.pdb，来源路径及 SHA256 见 source.json。inspect 与 ANARCII IMGT 编号确认 A=103、B=117，CDR 定义与任务一致。晶体重原子接触诊断见 seed-contact-map.json、contact_analysis.py。

ProteinMPNN v_48_020 / commit 8907e6671bfbfc92303b5f79c4b5e6ce47cdef57，以 seed 20261003、temperature 0.15 在 B27–30、32、50、52、55–56、96–100、103、105 联合采样16条，15条独特。保留 N31、S51、D53、N95、R102、F104、Y106 以及 G26/G54/G101 身份和其余框架。这里的“保留锚点”指序列身份，不保证预测中具体原子接触或氢键保持。全部提案及实际参数见 sample-anchor-t015/sequences.json 和 invocation.json；采样共识见 sample-frequency.json。

首轮选择最低采样 NLL 的012（9突变）与最少突变的014（6突变）；两者通过后做014的CDR1和CDR2/3模块拆分，并从原始提案选择CDR3最不同的007。007失败后仅做96–98三位点组合的移除与转移。依据逐轮保存于 round1-plan.json、round2-plan.json、round3-plan.json。未扩大随机采样。原始16条提案加4条派生序列共19条独特新序列，其中7条已测、12条独特提案未测，另有一个重复采样记录016=001，不算新序列。

所有 design 都用 PyRosetta mutate_residue + 6 Å repack 从原始晶体构建，seed 20261003；没有使用 AF3 输出回填或优化提交坐标。coordinate-validation.json 确认全部7条 A/B canonical 重原子齐全，A103/B117，原始主链坐标改变数为0。每条 provenance-*.json 保存设计完成时间、评分前登记时间和 SHA256；candidates.json 自动核对 design_finished_at < reward_started_at，且记录实际 IMGT 编号。完整原始结构路径与正式报告一一对应于 candidates.json / candidates.tsv，已测子集见 tested-candidates.json。

正式筛选采用任务固定协议 germinal-af3-cep164-ntd-target-msa-screening-20261003：target-only 冻结 MSA，无 binder/paired MSA/templates，seed 20260929、10 recycles、2 diffusion samples、best、single relax。7次各自新的 AF3+Rosetta reward 均完整成功执行；没有重复 baseline。

| 候选 | 突变数 | 通过项 | scRMSD Å | ipTM | ipSAE | 形状互补 | 界面疏水 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| anchor-mpnn-014 | 6 | 15/15 | 2.22 | 0.87 | 0.7851 | 0.7 | 48.39 |
| anchor-mpnn-012 | 9 | 15/15 | 1.64 | 0.83 | 0.7207 | 0.65 | 46.67 |
| module-cdr1 | 4 | 15/15 | 2.03 | 0.86 | 0.7755 | 0.63 | 46.67 |
| module-cdr23 | 2 | 15/15 | 2.49 | 0.85 | 0.7603 | 0.67 | 45.16 |
| anchor-mpnn-007 | 10 | 6/15 | 19.66 | 0.36 | 0.0133 | 0.65 | 40.0 |
| mpnn007-revert-cdr3 | 7 | 14/15 | 2.6 | 0.83 | 0.7328 | 0.75 | 43.33 |
| mpnn014-transfer-cdr3 | 9 | 14/15 | 2.27 | 0.84 | 0.7228 | 0.63 | 37.93 |

全部15项实际指标见 all-metrics.md；原始精度、失败规则、路径及序列见 candidates.json / candidates.tsv。每个 reward-*/metrics.json 保留原始测量及结构来源，reward-report.json 保留逐规则比较。未测提案的 metrics/failed_rules 为 null，不能当作通过或失败。

主要判读：

- 014较012具有更高 ipSAE（0.7851 对0.7207）和形状互补（0.70 对0.65），尽管012的 MPNN NLL 更低（0.8301 对0.9177）。MPNN用于提出和挑选结构条件序列，不是正式评分或亲和力排序。
- CDR1四突变模块与N52K/V99L双突变模块均15/15，后者界面疏水45.16%仅略高于45%阈值。014组合的形状互补0.70高于两个模块0.63/0.67，但一个固定预测不能证明真实结合协同，也没有本路线逐一单突变的对照。
- 007失败9项：sc_rmsd、pdockq2、external_plddt、external_iptm、external_ptm、external_pae、ipsae、percent_interface_cdr、interface_hydrophobicity。它的B链平均原子pLDDT49.94显著低于其余已测设计约89.53–92.03；这是辅助诊断，正式 external_plddt 仍为全复合物值。
- 007移除A96I/V97T/A98Q后，全局预测恢复（scRMSD2.60、ipTM0.83），仅界面疏水43.33%未过；将相同三联加到014，亦保持可建模姿态（2.27、0.84），仅界面疏水37.93%未过。014与007背景差异恰为B28 F/V、B32 H/Y、B55 V/N。结果支持这两个三位点模块在当前固定预测中有背景依赖，排除了“96–98三联在任何背景都会破坏VHH预测”的简单解释；没有分离三个位置中各自因果贡献。
- 固定热点区域通过不代表逐个原始热点接触保持。007虽然全局失败，binder_near_hotspot与cdr3_hotspot_contacts仍通过，说明这些局部门槛不能单独识别正确全局姿态。具体氢键保留未由本轮逐一证明。
- 正式界面疏水比例来自含H的relaxed预测和上游4Å全部原子集合。014为15/31、012为14/30、CDR1为14/30、CDR23为14/31、007为10/25、移除三联为13/30、转移三联为11/29。比例包含分子和接触集合分母效应，不能由本地heavy-only图替代。post-reward-diagnostics.json保存这些实际集合。
- 007与转移三联候选新增N95-I96-T97潜在N连接糖基化sequon，参考及其余均已有N19-L20-S21。此为序列注释，未测占据、无糖链模型，也不是当前失败的糖基化机制证据。

突变（连续B编号）：

- anchor-mpnn-007: S28V, H29S, F30A, S32Y, N52K, V55N, A96I, V97T, A98Q, V99L.
- anchor-mpnn-012: S28F, H29S, F30A, S32Y, N52K, V55T, V99L, A100S, S105L.
- anchor-mpnn-014: S28F, H29S, F30A, S32H, N52K, V99L.
- module-cdr1: S28F, H29S, F30A, S32H.
- module-cdr23: N52K, V99L.
- mpnn007-revert-cdr3: S28V, H29S, F30A, S32Y, N52K, V55N, V99L.
- mpnn014-transfer-cdr3: S28F, H29S, F30A, S32H, N52K, A96I, V97T, A98Q, V99L.

参考比较仅复用本run的 workers/reference/reward-reference-01/reward-report.json，不是本路线新结果。其15/15、scRMSD2.26、ipTM0.86、ipSAE0.7702、形状0.63、表面疏水0.36、界面疏水45.45%。本轮通过不等于优于参考的亲和力或功能；未通过候选均是模型筛选未通过，不是实验阴性。

失败与复现记录：一次 inspect 直接使用绝对artifact路径被工具拒绝，保存在 inspect-seed；复制原始结构并记录来源后，inspect-seed-retry成功。一次脱离会话的设计启动器没有创建科学调用目录或结果，日志及 failure-detached-design-launch.json保留，改用受管理直接会话后全部成功。sample、7次design、7次正式reward无后续工具错误；没有缺失指标、没有重评分、没有已构建未测的最终候选。共享源码、环境、context和评分定义未修改。

下一步最有信息的是先核对已保存的两份diffusion结构的姿态和逐热点重原子接触，尤其014、两个模块及007/转移三联，区分全局可建模与晶体接触机制保留。diffusion-sample-diagnostics.json已记录两份原生样本的置信度：007两份ipTM为0.35/0.36，转移三联为0.83/0.84；它们是同一固定seed调用内样本，不是独立重复实验。后续实验优先比较参考、014与两个模块，兼顾表达/单分散性及结合读出；012可作较多CDR变化的备选。若进一步定位背景效应，最小信息增益实验是在三联存在时逐一转换B28、B32、B55，当前尚未提出或构建具体新序列。按照主会话 feedback-05，本轮在完成这组有依据的机制检验后结束。
