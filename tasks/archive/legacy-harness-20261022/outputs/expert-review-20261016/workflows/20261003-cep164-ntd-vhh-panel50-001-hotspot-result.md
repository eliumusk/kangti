本轮构建 10 条独特新序列，完成 7 条独特序列的固定正式 reward；1 条通过全部 15 项，其余逐项结果保存在 candidate-ledger.json/tsv。另有 3 条仅完成原始设计与本地诊断，未正式评分。参考 36Z 的正式结果从 reference worker 只读复用作比较，本 worker 未重复评分参考。没有任何实验结合、亲和力或功能结论。

本轮问题是晶体接触提示的局部极性/疏水改变，能否在新预测中维持原识别姿态并满足固定规则。第一组为 A98V、A100S、F104Y、S28Y、S51T、A103V；根据固定骨架排斥诊断，选 A100S/F104Y/S51T 进入正式评分。随后依据已通过 anchor-mpnn-012 中的改变，依次隔离 S105L、A100S/S105L、V99L 与 V99L/A100S/S105L，检验 CDR3 模块的背景依赖。

全部原始结构来自 seed-complex.pdb（7O0S 完整重原子晶体参考）的 PyRosetta mutate_residue + 6 Å 邻域侧链重排，未使用任何 AF3 输出建模或回填。参数、生成时间、源结构及每次原始设计 SHA256 均保留于 probes.json、followup-probes.json、cdr3-probes.json、各 design_*/ 与 candidate-ledger.json。structure-validations.json 验证全部10份原始结构的 A 序列固定、B序列匹配、全部 canonical 重原子完整；7条正式测量均通过工具的 IMGT 编号，numbering.json 路径写入 ledger。所有已测条目均通过“design结束时间早于reward启动”和“原始设计hash与reward实际使用hash一致”核查。

下表采用正式 reward 的 gate 值；疏水比例分子/分母来自同一正式含氢 relaxed 结构的界面残基集合，不以本地重原子诊断替换。

| 变体 | 通过项 | sc_rmsd Å | ipTM | ipSAE | shape | 氢键 | 表面疏水 | 界面疏水 | 失败规则 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 参考36Z（复用） | 15/15 | 2.26 | 0.86 | 0.7702 | 0.63 | 15 | 0.36 | 45.45% (15/33) | 无 |
| A100S | 14/15 | 2.05 | 0.86 | 0.7651 | 0.65 | 14.0 | 0.37 | 38.71% (12/31) | interface_hydrophobicity |
| F104Y | 13/15 | 1.54 | 0.84 | 0.7351 | 0.57 | 14.0 | 0.37 | 41.38% (12/29) | interface_shape_comp, interface_hydrophobicity |
| S51T | 14/15 | 2.02 | 0.86 | 0.7705 | 0.65 | 13.0 | 0.38 | 41.38% (12/29) | interface_hydrophobicity |
| S105L | 14/15 | 2.64 | 0.83 | 0.7246 | 0.67 | 19.0 | 0.37 | 43.33% (13/30) | interface_hydrophobicity |
| A100S/S105L | 14/15 | 1.76 | 0.84 | 0.7483 | 0.63 | 15.0 | 0.38 | 44.83% (13/29) | interface_hydrophobicity |
| V99L | 15/15 | 1.42 | 0.86 | 0.767 | 0.68 | 14.0 | 0.39 | 45.16% (14/31) | 无 |
| V99L/A100S/S105L | 14/15 | 1.45 | 0.84 | 0.7372 | 0.68 | 17.0 | 0.38 | 43.33% (13/30) | interface_hydrophobicity |

V99L 是本轮唯一15/15的新序列，也是一个已测的最小单点候选：QVQLQESGGGLVQAGGSLNLSCVASGSSHFNSMGWYRQAPGKQRDLVADISNDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALAGRAFSYWGQGTQVTVSS。它可作为后续实验候选，但界面疏水45.16及表面疏水0.39均接近各自阈值。它的通过说明其他模块改变（例如N52K）并非通过固定规则的必要条件，不证明V99L增强真实结合。

机制解释及边界：

- A100S 并未实现初始设想的 A21 羰基极性锚点。晶体 B100–A21 最近重原子距离3.69 Å；A100S正式松弛结构为5.83 Å，且事后氢键诊断未识别新增的B100跨界面氢键。高ipTM及shape并不等于预期机制实现。
- F104Y 在设计中使OH接近A53 O（2.51 Å），但设计与正式结构均未提供该指定新增氢键的诊断证据；正式最近距离3.18 Å，shape下降到0.57。短距离本身不能作为氢键改进证据。
- S51T 未保留初始针对A1的极性接触。晶体A1–B51/B53为2.56/2.21 Å；参考正式预测变为15.76/11.69 Å；S51T为15.98/13.25 Å。固定热点区域gate通过不等于逐一指定残基接触或原晶体氢键网络保留。A1在真实CEP164中对应残基2，本次结论仅限103 aa准备输入，不推及完整构建体、全长或细胞功能。
- A100S/S105L达到44.83%，严格按45阈值仍失败。单加疏水残基不能保证比例上升到阈值；接触集合同时改变。首轮三者都失去外围Y58/A59接触，F104Y和S51T还失去F30。详见interface-changes-01.json。
- V99L/A100S/S105L完整CDR3模块的shape0.68、氢键17、RMSD1.45与ipTM0.84支持维持可建模识别姿态；疏水比例43.33仍失败，故仅此CDR3模块不足以复现anchor-mpnn-012的全部固定筛选结果。不能进一步归因于某个尚未隔离的CDR1/CDR2位点，也不能由此断言生物物理负效应。
- 固定骨架局部能量是提案诊断，不能代替正式reward。A98V、S28Y、A103V的fa_rep分别420.86、1776.67、596.90（参考303.59），因此暂缓；其status是untested，绝非正式fail或实验阴性。S105L虽然局部repack能量很差，但经新预测仍保留整体识别，说明局部骨架可适应性不能用一次固定骨架能量排除。

完整证据路径（均相对本run）：

- 汇总：workers/hotspot/candidate-ledger.json、candidate-ledger.tsv；完整15项原始实际数值、gate值、失败规则、序列、结构、时间与hash均在JSON中；TSV每项独立列。参考单列于reference-comparison.json，避免新序列混计。
- 原子接触与本地诊断：seed-contacts.json、local-diagnostics.json、local-diagnostics.py、posthoc-diagnostics.json/.py、contact-retention.json/.py。posthoc只读正式结构，未参与原始design。
- 正式测量：各workers/hotspot/reward_<variant>_01/reward-report.json、metrics.json、candidates/<id>/中的AF3双样本、编号与relax结构。
- 构建脚本：build-probes.py、build-followup.py、build-cdr3.py；汇总验证脚本：finalize.py、write-result.py。
- 唯一工具失败：inspect_seed/以绝对路径调用被拒绝。seed-provenance.json记录复制来源与SHA256，inspect_seed_retry/以相对路径重试成功。全部正式reward成功执行，无缺失正式指标，无重复同序列reward，无安装或共享源码改动。

下一步最有信息的检验是只读比较现有每条正式候选的两个原始diffusion样本，量化直接A1/A6/A21接触与CDR3姿态的样本间稳定性；这可区分参考接触网络不确定性和单一best样本的阈值波动。若需要新的机制测量，应依据跨路线已测通过模块做明确的背景交叉，而非继续为接近45%的比例随机加疏水性。后续实验可同时纳入正式通过候选与A100S/S105L等仅比例失败的可建模探针，检验固定规则是否真的对应本靶点结合；任何此类实验建议目前均未执行。

本轮正常结束，运行中的计算已全部完成。
