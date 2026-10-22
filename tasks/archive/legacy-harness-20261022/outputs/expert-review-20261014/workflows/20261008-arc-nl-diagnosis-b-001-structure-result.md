# ARC N-lobe–H11 结构/姿态诊断

结论：实验 seed 在独立几何检查中已经是合理、CDR 主导并覆盖指定热点的界面。本轮结果不支持“必须替换实验姿态才能消除结构缺陷”。固定协议的 AF3 则没有恢复该姿态，且置信度低；因此不能把失败归结为“只有序列是瓶颈”，更不能称准备构建体为实验不结合。由于当前 AF3 输入只有抗原/抗体序列，改变设计坐标不能改变其置信度；一个独立姿态扰动控制实测验证了这一点。

本任务使用固定 context.json，没有改 15 项规则、MSA、AF3 seed、采样数或评分定义；所有候选为同一 126-aa H11 B 序列。A 固定为 67 aa；IMGT 编号成功，单一 H 域。无其他 run 候选复用。与 baseline worker 同时进行的 H11 重复评分仅作为协议复现检查，不计为新生物学证据。

## 原始 seed 及独立结构诊断

- 输入来自 `/data/fenyiliu/kangti/targets/arc-nl/seed-complex.pdb`，复制至 [inputs/seed-complex.pdb](inputs/seed-complex.pdb)，SHA256 `4bd538fbac47066f35acf07a9f71dd5d575ce44c88801d757410c826c11f5cb4`。未使用 AF3 坐标。
- [inspect-seed-local/result.json](inspect-seed-local/result.json) 确认 A/B 序列与 context 完全一致；[number-seed/result.json](number-seed/result.json) 是 ANARCII 2.0.8、IMGT 编号结果。
- 独立全重原子距离分析：[contact_analysis.py](contact_analysis.py)、[contact-analysis.json](contact-analysis.json)。6 Å 内 binder 界面共 27 个残基，其中 22 个属于配置的 CDR，比例 0.8148。A13 接触 B30/31/32/33/53/99/100/101/102；A16 接触 B30/31/53；A35 接触 B100/101/102/103/104。直接接触三个精确热点的独特 CDR3 残基为 B99–B104，共 6 个。A16 主要由 CDR1/2 接触，未直接接触 CDR3。
- seed 最小链间重原子距离 2.690 Å，没有小于 2 Å 的链间原子对。Bio.PDB ShrakeRupley（100 points）估计单侧平均埋藏界面面积 1041.21 Å²。这是近似结构诊断，非固定 reward 的 clash/contact 指标；reward 的热点算法还包含周边 patch。

使用固定工具同源 PyRosetta InterfaceAnalyzer 定义，直接测量独立 seed/构建坐标，结果如下。此表**不是 fixed reward**，因为没有把结构换成 AF3 新预测及其 relax 结果。

|独立结构|shape comp|界面 H-bonds|surface hydrophobicity|interface hydrophobicity %|重原子对 <2 Å|6 Å CDR 比例|
|---|---:|---:|---:|---:|---:|---:|
|实验 seed|0.74|9|0.31|52.38|0|0.8148|
|原始 B 绕 z 轴 +8°|0.39|2|0.31|58.82|8|0.8214|
|seed 受限重建|0.72|11|0.31|56.52|0|0.8148|
|+8° 后受限重建|0.59|7|0.34|56.52|0|0.7931|

实验 seed 的这四个 InterfaceAnalyzer 数值全部满足对应阈值；原始 +8° 扰动较差，不能作为合理新结合姿态的证据。其受限重建消除了严重重原子接触、恢复 7 个界面氢键和热点/CDR3 接触，但 shape comp 0.59 仍略低于 0.6，未优于 seed。

## 独立构建与保留的候选

内置 [design-seed-repack/result.json](design-seed-repack/result.json) 的实际方法为 `PyRosetta mutate_residue, 6A repack`；同序列 changes=[]，不是骨架/姿态生成。它只是方法核查，未冒称新结构设计。

[make_pose_variants.py](make_pose_variants.py) 独立从 seed 生成 B 相对自身原子质心的 +8°、−8° z 轴刚体旋转，以及沿坐标 x 轴平移 1.5 Å；A 不变。方法是探索局部姿态敏感性的任意小扰动，不是全局 docking 搜索。原始坐标、变换参数、SHA256 见 [pose-variants/manifest.json](pose-variants/manifest.json)。这些结构在各自评分前已存在，没有读取或回填 AF3 预测。

[relax_native.py](relax_native.py) 从实验 seed 和原始 +8° 结构各自做一次受约束独立重建：PyRosetta 2026.29，random seed 20261008，FastRelax 2 repeats，max_iter=100；A 骨架和侧链固定；允许 B 的 CDR 骨架、B 侧链、链间 jump 变化；B CA 约束到各自原始坐标，framework σ=0.5 Å、CDR σ=1.5 Å，coordinate_constraint weight=1。未使用任何 AF3 坐标或 AF3 派生目标函数。

|模型文件|相对自身起点 B CA RMSD|A CA RMSD|移除约束后的 Rosetta fa score|固定 reward 状态|
|---|---:|---:|---:|---|
|[inputs/seed-complex.pdb](inputs/seed-complex.pdb)|基准|基准|−328.4090（未重建）|已评，失败 10/15|
|[pose-variants/pose_rot_plus8.pdb](pose-variants/pose_rot_plus8.pdb)|刚体 +8°|0|原始含严重接触，未作为合理终态|已评，失败 10/15|
|[pose-variants/pose_rot_minus8.pdb](pose-variants/pose_rot_minus8.pdb)|刚体 −8°|0|未测|未评；6 个 <2 Å 链间原子对|
|[pose-variants/pose_trans_plus15.pdb](pose-variants/pose_trans_plus15.pdb)|平移 1.5 Å|0|未测|未评；0 个 <2 Å 链间原子对|
|[native-relax/seed-relaxed.pdb](native-relax/seed-relaxed.pdb)|0.1168 Å|0|−467.2210|独立合理骨架备选，未重新 AF3 评分|
|[native-relax/pose_plus8-relaxed.pdb](native-relax/pose_plus8-relaxed.pdb)|0.4413 Å|0|−433.4574|独立局部姿态/骨架备选，未重新 AF3 评分|

Rosetta 能量仅用于相同系统/方法下的结构诊断，不是 affinity。受限重建后的 seed 比受限重建后的扰动能量更低，保留最佳形状互补。重建细节和 hash 在 [native-relax/manifest.json](native-relax/manifest.json)，stdout/stderr 完整保留。未对这两条同序列重建结构再重复 AF3：控制评分已经确认除 sc_rmsd 外结果与设计姿态无关，协调反馈也要求避免等价重复评分。

## 两个固定协议 reward 的实际结果

[reward-seed/reward-report.json](reward-seed/reward-report.json) 与 [reward-pose-plus8/reward-report.json](reward-pose-plus8/reward-report.json) 都 completed、complete_batch=true、无缺失指标，各通过 5/15，候选整体未过筛。前者还与 `workers/baseline/reward_h11/reward-report.json` 相同，属于相同 seed/protocol 的重复复现。

|固定指标|阈值|实验 seed 作为 design|+8° 原始 design|结果|
|---|---|---:|---:|---|
|sc_rmsd|<6 Å|41.43|41.56|失败|
|clashes|<1|0|0|通过|
|pdockq2|>0.23|0.0257|0.0257|失败|
|external_plddt|≥0.8|0.5651|0.5651|失败|
|external_iptm|≥0.75|0.46|0.46|失败|
|external_ptm|≥0.8|0.57|0.57|失败|
|external_pae|<8 Å|12.5971|12.5971|失败|
|ipsae|≥0.6|0.0134|0.0134|失败|
|binder_near_hotspot|true|true|true|通过|
|cdr3_hotspot_contacts|≥1|0|0|失败|
|percent_interface_cdr|≥0.5|0.28|0.28|失败|
|interface_shape_comp|≥0.6|0.60|0.60|通过|
|interface_hbonds|≥3|10|10|通过|
|surface_hydrophobicity|≤0.4|0.37|0.37|通过|
|interface_hydrophobicity|≥45%|44|44|失败|

源码核查 `/data/fenyiliu/kangti/src/biology/measure.py` 与 `germinal.py`：AF3 `prediction_input` 不传设计坐标，八项结构几何来自预测结构 relax，设计坐标只用于 target 对齐后的 binder all-heavy `sc_rmsd`。因此原始 +8° 输入有重原子冲突而 reward clashes=0 并不矛盾：此 clash 是 AF3 relaxed 结构上的 CA-only 指标。它不能证明提交的原始设计几何良好。

## 判断、限制和下一轮

1. **实验 seed 的局部界面无需先验“修正”。** 原始坐标有充分 CDR/CDR3 热点覆盖、9 个界面氢键、0.74 形状互补；独立 restrained relax 保持局部结构并改善能量。任意局部姿态扰动没有显示优于 seed 的证据。
2. **当前主要观测是 AF3 没有复现实验复合物，且置信度不足。** AF3 界面 CDR 占比 0.28、CDR3 热点接触 0，与 seed 的独立诊断明显不同。41 Å 的设计/预测偏差远大于本轮局部骨架调整。单从这些结果无法分离 monomer fold、抗原模型和整体 docking 的责任；baseline 的链内独立对齐/两 diffusion sample 分析适合补充这一点。
3. **“仅序列瓶颈”尚未得到支持；“必须使用新合理姿态/骨架”也未得到证明。** 原 seed 已经合理。受限重建提供了非 AF3 来源的可核查备选，但在当前 sequence-only AF3 评估下，同序列换坐标不能拯救 confidence。若做下一轮，优先对 seed 与受限重建骨架分别提案少量序列，并先看置信度和预测姿态是否一起改善；不要按 AF3 输出移动设计坐标来压低 sc_rmsd。
4. 若要检验更大的合理 docking/骨架变体，需独立物理/结构依据，例如原生 docking 搜索、CDR 重建、文献或其他复合物约束；本轮 ±8°/1.5 Å 只是局部敏感性控制，不能覆盖全局替代姿态。保持固定 reward 为筛选评分，原始结构诊断单列。准备构建体没有 affinity/function label，本轮不能给出实验结合或不结合结论。

完整证据索引：[geometry-comparison.json](geometry-comparison.json)、[native-interface.json](native-interface.json)、[provenance.json](provenance.json)、候选输入 [candidates-seed.json](candidates-seed.json) / [candidates-pose.json](candidates-pose.json)。工具记录均位于各自输出目录的 invocation.json/call.json/process；自编脚本及 stdout/stderr 保留。Bio.PDB/Numpy/Python 版本、代码 hash、原始路径失败及一次修复过的 relative_path 脚本错误记在 provenance.json。没有安装新依赖或检索新增公共资料；结构来源为 context 记录的 PDB 8QF4，计分源码为固定 germinal commit `1e1c1a5b79884ae45abae030c9df90d9423a990a`。

## 交叉任务更新（仅用于最终解释，不是本 worker 新计算）

协调方后续收到的独立 sequence worker 结果显示，另一条 MPNN 原始设计 `seq-mpnn005` 的 AF3 fixed screen 通过 15/15（sc_rmsd 2.11 Å、ipTM 0.89、pDockQ2 0.7595、CDR3 hotspot contacts 6 等；原始设计文件和 reward 报告见 `workers/sequence/reward-seq-mpnn005/`）。这说明序列改变可以显著影响 AF3 预测及筛选，不能把 H11 的失败简单说成“姿态单独造成”。同时该独立设计原始坐标存在 B33R–A13H 局部排斥（sequence worker 报告 raw repack total +326.8），所以通过 fixed reward 仍不等于原始结构物理合理或实验结合。该交叉证据加强本报告的区分：H11 实验 seed 几何本身合理；H11 的 sequence/AF3 modeling 组合没有恢复 seed pose，而另一个 sequence 在 AF3 中恢复了相容预测。需要先修复该设计的原始 clash，再判断序列瓶颈是否可重复，不能将 fixed screen pass 称为 affinity/function 证据。
