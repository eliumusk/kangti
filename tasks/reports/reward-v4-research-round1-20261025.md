# Reward V4 校准研究 · Round 1 档案（2026-10-25）

目标：从第一性原理审计 15 条规则——每条的出处、生物物理含义、已知失效模式，
以及数据资产盘点。后续轮次基于此设计实验。

## 逐条审计（provenance + 第一性原理评估）

| 规则 | V2 阈值 | 出处（文献核实） | 第一性原理评估 |
|---|---|---|---|
| ipsae | ≥0.60 | 与 AFDB 规模基准的"high-confidence"定义一致（ipSAE_max≥0.60 + pDockQ2_max≥0.23） | **最佳单判别指标**（DTU Overath 博士论文：ipSAE 比 ipAE/ipTM 平均精度高 1.4 倍）但**精度随靶点变化 10 倍（0.1-1.0）**→ 靶点锚定有文献支持 |
| pdockq2 | ≥0.23 | 0.23 = DockQ"acceptable"档**下限**（0.49=medium，0.8=high） | 作为门是**最宽松档**；合理做法：0.23 做地板 + L4 厚/薄分层（已在做） |
| external_iptm | ≥0.75 | AF2/AF3 multimer 惯例（0.8+ = high confidence） | 合理的置信信号但**界面尺寸依赖**（小界面天花板低）；Overath：判别力弱于 ipSAE |
| external_pae | <8 | 无统一标准 | 尺度靶点相关，全局 8Å 无依据 → 锚定候选 |
| external_plddt/ptm | ≥0.8 | AF 惯例 | 折叠自检，无异议 |
| **interface_hydrophobicity** | **≥45** | 未找到任何文献支持作为硬门 | **第一性原理不支持**：文献共识=抗体 paratope 富集 TYR（其余任何残基 2 倍），但 SER/GLY/THR/ASP/ASN 靠界面水介导氢键同样是真实界面的主要组成；我们的 11 参考面板实测 26-58% 且**错杀真实 binder（isg15 26.09=实验值、idi2 38.89、cfl1 参照 39.13）**；极性表位结构上封顶（gsn 刚性界面数学） |
| surface_hydrophobicity | ≤0.4 | 可开发性文献（疏水表面斑块→自聚集） | 方向正确；0.4 数值需数据集接地，属可开发性门，保留 |
| interface_shape_comp | ≥0.6 | Lawrence-Colman Sc（经典） | 蛋白界面 Sc 典型 0.44-0.77；Ab-Ag 界面常偏低（0.5-0.65）→ 0.6 硬门偏激进，锚定候选 |
| interface_hbonds | ≥3 | 常识 | 小表位 1-2 条也合法 → 靶点锚定候选 |
| percent_interface_cdr | ≥0.5 | VHH 设计启发式 | 合理保留 |
| sc_rmsd / clashes / hotspot 规则 | — | 自定义/标准 | 门健康检查，保留 |

**实现审计**（src/biology/geometry.py）：iphob = 界面残基中 ∈{A,C,F,I,L,M,P,V,W,Y}
的百分比（含芳香 Y/W）；Rosetta InterfaceAnalyzerMover 供 Sc/hbonds/dSASA。
表面疏水性 = 暴露残基中 apolar+PHE/TRP/TYR 占比。

## 数据资产盘点

| 资产 | 内容 | 状态 |
|---|---|---|
| **SAbDab** | 周更结构抗体数据库（全部 Ab-Ag 复合物） | **主机 curl 可达（HTTP 200）** |
| SKEMPI v2 | 结构-亲和力突变数据 | 服务器可达，正确 URL 待定位 |
| PACA-Affinity 基准 | SAbDab/AB-Bind/SKEMPI/PADDLE 标准切分（Zenodo） | 可下载 |
| calibration/data/adaptyv-* | 湿实验 14 靶点 195 设计 37 正 150 负 | 已有（弱证据，n 小） |
| calibration/data/avida-hil6, igdesign-tslp | AVIDa-hIL6 / IgDesign-tezepelumab | 已有 |
| **calibration/data/decoy-complexes-20261018** | **65 靶点 × 2 无关骨架 decoy（7D12/VHH2）**+ contacts | **已有，V4 零分布的现成起点** |
| 50-batch 历史 | 963 评估 × 50 靶点的全指标值 | 已有（V2/V4 重判对比用） |
| threshold-evidence-20261014 | 11 参考实验 binder 的全指标值 | 已有 |

## Round 1 结论 → V4 决策输入

1. **iphob 硬门降级**证据链完整：文献（paratope 组成无此要求）+ 实测（错杀真
   binder）+ 结构（极性表位封顶）。降级为 advisory 或靶点锚定软分。
2. **ipsae/ipTM 靶点锚定**有独立文献支持（Overath：精度跨靶点 10 倍差异）。
3. **pDockQ2-0.23** 是最宽松档地板——保留但厚/薄分层升级为正式交付语言。
4. 大部分完整性规则（clashes/rmsd/motif/surface）第一性原理站得住，保留。

## Round 2 计划

1. 下载 SAbDab（结构+注释）与 SKEMPI v2；组装"已知亲和力复合物面板"
2. 跑面板过我们的协议 → **指标 × log(Kd) 相关性矩阵**（第一性原理的定量接地）
3. 扩 decoy 库到 30-50/靶点（CDR 打乱 + 姿态错配，工具全现成）
4. 设计并实现 anchors/<target>.json 推导器（冻结公式版）
5. 对 10 靶点组合产出锚定卡草案

## 引用

- AFDB 基准（ipSAE≥0.60/pDockQ2≥0.23 定义）：bioRxiv 2026.03.27.714458
- Overath 博士论文（DTU）：ipSAE 判别力与跨靶点精度差异
- DockQ 档位（0.23/0.49/0.8）：Basu & Wallner 2016 及后续
- Ag-Ab 界面组成（53 结构研究）：Sinha 等 2012；phage 展示 PCS TYR 优势
- 界面疏水富集（Jones & Thornton / Marin & Thornton 综述）
