# Sequence worker result: ARC N-lobe / H11

本轮固定使用 `context.json` 的 15 项 live AF3 + Rosetta 协议，抗原 A 和 B 长度均保持不变。所有候选先生成独立原始设计坐标，再提交 reward；没有使用 AF3 坐标回填设计。

## 设计与可核查文件

- 输入结构副本为 [`source-seed.pdb`](source-seed.pdb)，来源 `/data/fenyiliu/kangti/targets/arc-nl/seed-complex.pdb`（8QF4 实验复合物）；SHA256 及来源记录在 [`source-provenance.json`](source-provenance.json)。
- seed 逐残基重原子接触（仅实验坐标最小重原子距离）在 [`seed_contacts.json`](seed_contacts.json)；A13/A16/A35 直接接触集中于 CDR1/2，CDR3 也有原始几何接触。
- ProteinMPNN 采样 16 条 CDR-only 序列（T=0.25，seed 20261008，v_48_020）在 [`sample-cdr-v1/sequences.json`](sample-cdr-v1/sequences.json)。这是序列提案，不是结合预测。
- 所有提案及假设在 [`selected-proposals.json`](selected-proposals.json)，全长序列在 [`selected-proposals.fasta`](selected-proposals.fasta)；所有 4 条设计均由 `design` 在实验 seed backbone 上用 PyRosetta `mutate_residue` + 6 Å repack 产生：
  - `seq-n56q`：N56Q；去除 N56-S57-T58 潜在 N-糖基化 sequon，保留中性酰胺化学性质。
  - `seq-m102l`：M102L；保留靠近 A35 的疏水侧链并测试氧化易感位点替换。
  - `seq-mpnn005`：ProteinMPNN 样本 005，14 个 CDR 突变，NLL=0.6809（16 条中最低）。
  - `seq-mpnn005-aw`：在 mpnn005 基础上将 B33R 和 B53S 回改为 seed A33/W53；这是基于原始接触/侧链设计检查的第二轮，不使用 AF3 结果坐标。
- 编号检查使用 ANARCII 2.0.8、IMGT；结构链检查和必需重原子检查结果在 [`preflight-structures.json`](preflight-structures.json)。四条均为 A=67/B=126，缺失原子为空，编号无错误。每次命令、输入和工具日志保留在对应 `number-*`, `design-*`, `inspect-*`, `reward-*` 目录。

## 固定 reward 结果

阈值仍以 `context.json` 为准；`pass` 是筛选协议通过，不是实验结合证据。

| 候选 | 状态 | sc_rmsd Å | pDockQ2 | pLDDT | ipTM / pTM | PAE Å | ipSAE | CDR3-hotspot | CDR-interface | shape / H-bond | surface / interface hydrophobicity | 失败项数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| seq-n56q | fail | 23.07 | 0.0100 | 0.4970 | 0.12 / 0.38 | 18.7024 | 0.0000 | 2 | 0.2273 | 0.60 / 7 | 0.35 / 45.45 | 9 |
| seq-m102l | fail | 42.97 | 0.0122 | 0.4927 | 0.22 / 0.44 | 17.6119 | 0.0000 | 0 | 0.1875 | 0.56 / 3 | 0.39 / 43.75 | 12 |
| seq-mpnn005 | **pass (15/15)** | **2.11** | **0.7595** | **0.9304** | **0.89 / 0.89** | **3.3373** | **0.7308** | **6** | **0.7391** | **0.67 / 12** | **0.33 / 52.17** | 0 |
| seq-mpnn005-aw | fail | 29.48 | 0.0545 | 0.7819 | 0.46 / 0.64 | 9.7934 | 0.0169 | 0 | 0.3000 | 0.71 / 11 | 0.40 / 40.00 | 11 |

完整、未编辑的 reward 报告分别在 [`reward-seq-n56q/reward-report.json`](reward-seq-n56q/reward-report.json)、[`reward-seq-m102l/reward-report.json`](reward-seq-m102l/reward-report.json)、[`reward-seq-mpnn005/reward-report.json`](reward-seq-mpnn005/reward-report.json) 和 [`reward-seq-mpnn005-aw/reward-report.json`](reward-seq-mpnn005-aw/reward-report.json)。四份使用相同 protocol SHA256 `5f4c9da90fa9e0610cebb78735c98b6d9503962cd2cfb63d99e341e76e15d7b9`，fresh AF3 均实际执行且无 unavailable rule。

相对未改 H11 基线（`workers/baseline/reward_h11/reward-report.json`）：基线通过 5/15 项、整体 fail，sc_rmsd 41.43 Å、pDockQ2 0.0257、pLDDT 0.5651、ipTM/pTM 0.46/0.57、PAE 12.5971 Å、ipSAE 0.0134；通过项为 clashes、binder_near_hotspot、shape=0.60、H-bond=10、surface hydrophobicity=0.37。该基线失败是预测筛选结果，不是实验阴性。四条新候选 clashes 均为 0；只有 mpnn005 的 binder_near_hotspot=true，其余为 false。表中 surface hydrophobicity 是比例，interface hydrophobicity 是百分数。

## 设计坐标与 AF3 预测的关系

- 四条局部/重设计都保留 seed 的 A/B backbone 坐标（最大 backbone 位移 0）；实验 seed 原始坐标中，A13/A16/A35 热点接触是可复核几何事实。局部 Rosetta 总能量为 seed −328.4、N56Q −332.0、M102L −324.7；mpnn005 为 **+326.8**，主要是固定 seed backbone 上 B33R 与 A13H 的严重 `fa_rep`（加权 `fa_rep` 815，seed 127）。这些重读设计 PDB 后的诊断值见 [`design-diagnostics.json`](design-diagnostics.json)；与建模内存 pose 的末位能量差来自 PDB 坐标精度。因此 mpnn005 通过不能被解释为其提交设计坐标物理上已解决该局部冲突：除设计相符性 sc_rmsd 外的几何/置信度指标不检查该原始设计冲突，主要评估 AF3 预测及其 relaxed 结构。
- 回改 B33R→A、B53S→W 后（mpnn005-aw）局部总能量降至 −247.9，但 AF3 预测回到低置信度/错姿态（ipTM 0.46、sc_rmsd 29.48、ipSAE 0.0169、hotspot=false），说明仅保留两个 seed 接触不足以重现 mpnn005 的 AF3 姿态；这区分了“实验坐标接触保留”和“预测复合物姿态重现”。
- 只改 N56Q 或 M102L 的保守候选没有改变 AF3 的根本失败：分别仅 6/15、3/15 通过。AF3 诊断在 [`prediction-diagnostics.json`](prediction-diagnostics.json)：seed binder 自对齐 CA RMSD 17.69 Å（框架拟合后 16.02 Å），mpnn005 为 0.50 Å（框架拟合 0.41 Å、CDR3 0.47 Å），mpnn005-aw 为 6.42 Å（框架拟合 6.50 Å、CDR3 4.76 Å）。这些是 fresh AF3 样本诊断，不是设计坐标。
- ProteinMPNN 的 M102L/R104P/G110P 等共识不能单独证明功能收益；mpnn005 的 15/15 通过只说明在本次冻结结构筛选中同时满足规则。

## 下一步最值得验证

优先围绕 mpnn005 做“最小回溯面板”：逐步回改 B33R、B53S、以及 CDR3 中的 R104P/G110P（每次保持其余序列不变），并用同一固定协议 fresh AF3；目标是定位通过所依赖的关键序列模块，同时避免用预测坐标重新设计。对任何入选序列，应先在独立 backbone/侧链优化中解决固定 seed 上的 B33R–A13H 冲突，再把通过结果视为待实验表达/结合验证的筛选线索。

局限：本轮仅对 4 条序列做 reward；AF3 无 binder MSA/template，协议是 target-MSA structural screen；Rosetta 能量是设计结构诊断，不是实验稳定性。双位点回改无法分辨 A33/W53 各自因果作用；糖基化/氧化只是设计假设，未作实验测定。其余 15 条 ProteinMPNN 序列完整保留但未编号、建模或 reward，不能视为通过或失败。无历史候选复用；使用的是本 run 其他 worker 新测 H11 基线。所有科学工具调用完成，无环境失败。mpnn005 的筛选通过和 H11 基线失败均不能替代 ARC N-lobe 结合实验。
