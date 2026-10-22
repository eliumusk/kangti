# 热点机制路线首轮结果

本次提出并构建 5 条完整 122 aa 单 VHH 新序列，全部可由 ANARCII 2.0.8 完整 IMGT 编号（H，query 0–121）。对 S52T、A57V、S30N 完成 3 次固定 fresh AF3 reward，**0/3 通过全部 15 项**。T31V、M28L 已构建并编号，保留为未正式评分提案。所有工具正常完成；没有技术失败。原 MY6321 参考直接读取 reference 任务结果，没有重复评分，也不计为新设计。

## 设计依据与实际检验

原始晶体热点重原子接触为 B52 Ser–A113 Asp 2.5683 Å、B32 Tyr–A32 Glu 2.7554 Å、B33 Tyr–A138 Glu 2.9074 Å。保留双 Tyr 锚点、P53/G55/G56 环几何和双 Cys 骨架；没有根据酸性热点盲目堆正电。全部原始设计由 seed 上的 `design` / PyRosetta 6 Å repack 先行构建，未用 AF3 输出回填、拟合或重建设计。

- **S52T**：检验保留羟基、增加甲基包装。设计局部 Rosetta 分析保留 Thr52→Asp113 氢键，但接口能量相对 matched native 未改善，正式结果亦未恢复折叠。
- **A57V**：检验靠近抗原 Pro108 / Ala112 的脂肪族包装。出现 2.836 Å 的 C–C 近接与较大局部能量代价；正式 hotspot 接触门槛虽通过，但表面疏水与接口指标恶化。
- **S30N**：检验中性极性侧链接近 Glu126。设计 ND2–OE2 缩至 3.472 Å，但局部 Rosetta 未识别新增氢键；正式预测氢键数增加，仍未改善主要折叠瓶颈。
- **T31V、M28L**：局部重排诊断没有支持其包装优势；考虑三个代表性正式变体均有严重 binder 折叠问题，未继续盲目评分。

说明：evidence-01 及最初 proposals-01 的 A57V 文字曾误将 A108 写成 Leu，已在 evidence-02 和最终候选表更正为 **Pro**；原始位置/距离计算无误。早期记录保留。

## 固定 15 项实测指标

| 指标 | MY6321参考 | S52T | A57V | S30N |
|---|---:|---:|---:|---:|
| sc_rmsd (Å, <6) | 26.86 | 22.95 | 24.90 | 24.21 |
| clashes (<1) | 0 | 0 | 0 | 0 |
| pDockQ2 (>0.23) | 0.0104 | 0.0098 | 0.0100 | 0.0097 |
| external_pLDDT (≥0.8) | 0.6251 | 0.6148 | 0.6256 | 0.6217 |
| ipTM (≥0.75) | 0.16 | 0.14 | 0.14 | 0.14 |
| pTM (≥0.8) | 0.60 | 0.59 | 0.60 | 0.59 |
| PAE (Å, <8) | 16.2749 | 16.9798 | 16.6693 | 16.9213 |
| ipSAE (≥0.6) | 0 | 0 | 0 | 0 |
| binder_near_hotspot | false | false | true | true |
| CDR3 hotspot contacts (≥1) | 2 | 2 | 3 | 3 |
| percent_interface_CDR (≥0.5) | 0.3000 | 0.4500 | 0.4167 | 0.4091 |
| shape complementarity (≥0.6) | 0.64 | 0.56 | 0.56 | 0.52 |
| interface Hbonds (≥3) | 7 | 5 | 8 | 11 |
| surface hydrophobicity (≤0.4) | 0.40 | 0.44 | 0.46 | 0.41 |
| interface hydrophobicity % (≥45) | 60.0 | 45.0 | 37.5 | 50.0 |
| 通过规则数 | 6/15 | 4/15 | 4/15 | 5/15 |

三个新变体共同失败于 sc_rmsd、pDockQ2、pLDDT、ipTM、pTM、PAE、ipSAE、CDR 接口占比、shape、表面疏水性；S52T 另失败 hotspot gate，A57V 另失败接口疏水比例。完整逐项状态和 raw values 在机器表与原始 reward-report 中。

## 机制解释、限制与停止依据

额外链内 CA 自对齐分析显示：S52T/A57V/S30N 的 binder 内部 RMSD 分别 14.37/15.66/14.56 Å，抗原仅 0.79/0.73/0.74 Å；binder chain pTM 为 0.23/0.27/0.24，CA 平均 pLDDT 为 33.67/37.74/36.11。主要问题是预测 binder 内部折叠与整体结合姿态不稳定，不能仅靠局部相互作用解释。诊断只比较内存坐标，未产生用于提交的对齐结构。

S30N/A57V 局部 gate 的改善不等于成功设计；不同序列共享一个固定 seed、两 diffusion samples，并不构成独立重复性证据。PyRosetta 的未松弛局部能量仅为额外排序/机制诊断，不能混入正式通过数，更不能当亲和力。

按实际结果及主会话 cross-feedback-03 收束首轮。后续优先与框架/CDR 路线的实测折叠救援结果结合，再考虑保留 Tyr/Ser 热点锚点的组合；目前没有数据支持继续枚举更多细微包装突变。未穷尽设计空间，也未取得实验结合证据。裁切 HSA DII 的折叠、亲和力和功能仍未知，不能称为实验阴性。

## 可追溯产物

- `candidate_results.json`、`candidate_results.tsv`：1 reference + 5 new，完整序列、状态、结构/评分/编号路径、15 项指标与失败项；未评分值为 null。
- `summary.json`：计数；`compile_results.py`：汇编脚本。
- `proposals-01.json`、`build-01.py`、`design-*-01/`：五条提案、构建参数与原始结构。
- `reward-s52t-01/`、`reward-a57v-01/`、`reward-s30n-01/`：新 AF3 推理、编号、固定几何、metrics、reward-report 和完整 provenance。
- `analysis-01/contacts.py` 与 contact JSON：晶体热点接触。
- `analysis-01/local_scan.py` / `.json`：matched native–mutant repack 与显式氢键诊断，额外分析。
- `analysis-01/fold_diagnostic.py` / `.json`：额外链内结构差异诊断。
- `evidence-01.md`、`evidence-02.md`、`evidence-03.md`：阶段发现及纠正。

## 收尾时交叉反馈更新

已读取主会话 `workers/main/cross-feedback-04.md` 与 CDR 路线阶段证据：cdr-broad-005 的广泛 CDR 改造已恢复较高 binder 折叠置信度（chain B pTM 0.88，binder CA RMSD 0.67 Å）及 ipTM 0.77；阶段 ipSAE 0.584215 仍略低于 0.6，完整 15 项当时尚未完成。这是后续有依据的序列背景，不能把本路线 MY6321 单点失败推广成所有 VHH 都无法预测。本轮保存并结束原背景单点机制测试，后续可在 broad-005 上验证新的局部机制；CDR 路线已承担 A32Y/L54Y 回变，应避免重复。
