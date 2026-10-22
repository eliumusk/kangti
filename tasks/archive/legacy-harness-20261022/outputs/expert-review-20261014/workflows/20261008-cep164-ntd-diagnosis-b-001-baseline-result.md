# Baseline 参考重现与固定评估诊断

本任务完成了7O0S/36Z未修改准备种子的结构检查、IMGT编号、环境doctor和一次完整固定协议reward。种子仅作为实验坐标参考，未作为新设计或实验亲和力标签。原始设计坐标在AF3调用前复制并保留，未用AF3结构回填。

## 固定协议结果

证据文件：`reward-reference-01/reward-report.json`、`reward-reference-01/metrics.json`、`reward-reference-01/candidates/reference_7O0S_36Z_unmodified/`。输入清单和hash见 `input-manifest.json`，原始坐标为 `seed-original.pdb`。

完整AF3 target-MSA（seed 20260929，2 samples，best sample）和单次Rosetta几何共15/15通过，无缺失规则或失败：

|指标|值|
|---|---:|
|sc_rmsd|2.26 Å|
|clashes|0|
|pDockQ2|0.4035|
|external_plddt|0.8819|
|external_iptm|0.86|
|external_ptm|0.87|
|external_pae|5.2027 Å|
|ipSAE|0.7702|
|binder_near_hotspot|true|
|cdr3_hotspot_contacts|4|
|percent_interface_cdr|0.6364|
|interface_shape_comp|0.63|
|interface_hbonds|15|
|surface_hydrophobicity|0.36|
|interface_hydrophobicity|45.45%|

AF3 selected sample 0 ranking为0.878388，sample 1为0.850309；按固定协议保留sample 0。上述结果证明本轮工具、链序列、IMGT编号、固定target-MSA和评分实现能够重现参考结构筛选；不构成准备构建体的实验亲和力或全长CEP164功能证据。

## 独立几何与样本诊断

`inspect-01/result.json`验证A=103 aa、B=117 aa及序列完全一致；`number-01/result.json`为单个IMGT可编号VHH且CDR位置与context一致。`doctor-01/result.json`报告AF3 CUDA、PyRosetta和ANARCII/torch环境ready。

`native-contacts.json`是全重原子诊断（非固定reward）：晶体4 Å界面26个B残基，其中17个为CDR（0.6538），直接6 Å热点相关CDR3为B98、99、100、104、106。原生锚点最短距离A1–B53=2.213 Å、A1–B51=2.558 Å、A6–B49=2.758 Å、A6–B36=2.813 Å、A21–B106=2.469 Å、A88–B102=2.757 Å。

`interface-sensitivity.json`记录native、native-relaxed、AF3 selected、selected-relaxed和未选sample1的全原子/重原子界面及锚点。固定界面统计对PDB全部原子做4 Å接触，Rosetta relaxed PDB保留氢原子；selected-relaxed全原子疏水界面为15/33=45.45%，同结构重原子诊断为11/27=40.74%。native仅作同样松弛诊断时shape=0.75、hbonds=16、全原子疏水42.86%、CDR比例0.6786；这些数字不替代固定AF3 reward。通过边界依赖固定接触定义，但不是评分程序错误。

`af3-best-diagnostic.json`、`af3-sample1-diagnostic.json`和`fixed-rmsd-crosscheck.json`显示独立A对齐全重原子B RMSD分别约2.256 Å（selected sample0）和1.344 Å（未选sample1）；未选样本更接近晶体却不能据此替代固定best。selected预测/relax丢失A1–B51/B53和A6–B36/A6–B49部分原生锚点，A21–B106仍保留，A88–B102在relax后接近6 Å边缘。宏观接口通过不意味着每个实验锚点均被重现。

`sample1-diagnostic-02/result.json`为已有未选sample1的完整独立指标，不是固定reward；除interface_hydrophobicity=43.75%外其余规则值满足门槛（pDockQ2 0.2315、ipSAE 0.74772、shape 0.71、hbonds19、CDR3热点3等）。该对照说明窄疏水门槛对AF3样本/relax接触状态敏感。

`confidence-completeness.json`中native、selected、selected-relaxed、unselected和native-relaxed均缺失0个canonical heavy atom。AF3 selected A1–22 CA对齐晶体RMSD4.19 Å、均值atom pLDDT58.7，A23–103 RMSD0.777 Å、pLDDT92.8；unselected对应3.34 Å/54.7和0.761 Å/92.4。完整复合体pLDDT/PAE仍通过，支持已知N端柔性，而非输入缺原子或编号错误。

## 代码、失败和限制

独立脚本保存在 `code/structural_diagnostics.py`、`code/native_geometry_v2.py`、`code/sample1_diagnostic_v2.py`、`code/interface_sensitivity.py`、`code/confidence_and_completeness.py`。`native-geometry-01`首次诊断仅因自写JSON未序列化numpy ndarray而失败；未影响固定reward，已在新目录`native-geometry-02`成功重试。`sample1-diagnostic`首次ipSAE因相对输出路径导致输入定位失败，已在新目录`sample1-diagnostic-02`以绝对路径成功重试；这些失败原始日志均保留。

后续候选应优先检查A21–B106等稳定锚点、避免将游离A1端点接触当作确定性约束，并把interface_hydrophobicity的窄余量解释为协议接触/样本敏感性。所有新候选的固定reward及其设计结构由其他worker独立产生；本目录不宣称任何序列的实验结合改善。
