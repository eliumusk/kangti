# 近两年纳米抗体设计：论文、方法、靶点、指标与开放实验资源（专家分享文档留档）

来源：飞书 wiki/XIN7wvFfViuYLdkJg2wcB2vjnOb，2026-10-12 经公开权限抓取正文。

近两年纳米抗体设计：论文、方法、靶点、指标与开放实验资源 副本
先读结论：近两年最有实验支撑的路线已经从“生成很多候选”转向“结构/序列联合生成 + 明确表位约束 + 低 N 湿筛 + 功能复验”。开放性最好的是 RFantibody、mBER、Germinal、BoltzGen、IgGM、Virtual Lab 和 EasyNano；Chai-2、JAM-2、Latent 系列的结果很强，但模型权重或完整序列/原始实验矩阵不完整公开。计算分数（ipTM、pAE、pLDDT、DockQ、FoldX/Rosetta 能量）不能替代 SPR/BLI、细胞结合和功能读出。
本报告以 2024-09-23 至 2026-09-23 为主检索窗，纳入 de novo VHH/nanobody 设计、CDR/框架工程、直接服务设计的基准与数据资源。一般抗体论文只有在明确报告 VHH/sdAb 结果时才纳入。预印本、技术报告和同行评议论文分开理解；技术报告的成功率按其自身分母记录，不与论文的每个候选命中率混算。
执行摘要
最强开放实验锚点：BoltzGen 在 9 个低同源新靶点上每靶点最多测试 15 个纳米抗体，6/9 靶点得到 nM binder；公开代码、权重、候选和 Adaptyv 原始 sensogram 数据。BoltzGen 论文/数据说明
原子级结构证据：RFdiffusion/RFantibody 用 YSD、SPR、OrthoRep 和 cryo-EM 验证 VHH；部分 CDR 达到亚埃级设计-实验一致性，但也有 RBD 设计在正确表位上采用了不同结合姿态，说明“绑定”不等于“按设计姿态绑定”。Nature 2025
最大规模筛选：mBER 设计超过 115 万个 VHH，针对 145 个靶点测量超过 1 亿次相互作用，65/145 靶点出现显著特异性结合；方法和代码开放，但完整矩阵/序列的可下载性需逐项核验。mBER 预印本
低 N 实验：Chai-2 在 52 个无已知 PDB binder 的靶点上每格式最多 20 个候选，26/52 靶点有 hit，VHH 平均命中率 20.0%；模型与完整候选序列未全面开放。Chai-2 技术报告
真正的功能读出：Virtual Lab 的 SARS-CoV-2 设计有跨变体 ELISA；MRGPRX2 研究有细胞信号功能；AWS DSRCT 研究将 YSD/FACS 与 SPR 串起来。只有这些功能/细胞层结果，才能支持“具有作用机制”的表述。
检索方法与证据分级
检索来源包括 PubMed/PMC、Nature/Nature Communications/Nature Biotechnology、bioRxiv/arXiv/OpenReview、作者技术报告、GitHub、Zenodo 和 Hugging Face。每条记录保留目标、设计输入、生成/筛选方法、计算指标、湿实验读出、序列/代码状态与原始链接。证据级别使用：A＝公开序列/代码且有湿实验；B＝有湿实验但序列或原始数据不完整公开；C＝只有计算评测；D＝数据集/综述，不能当作新设计成功。
“开放序列”只表示能从作者仓库、Zenodo、Hugging Face 或补充材料定位到序列文件；论文里出现一条示例序列不等于全套候选开放。“命中率”保留原作者分母，例如“6/9 targets”是靶点级成功率，不是 6/9 个候选。
论文与技术报告总表
工作（年份）
靶点/范围
核心方法
计算指标
湿实验与结果
开放性
IgGM（ICLR 2025）
PD-L1、Protein A、TNF-α、IL-33、SARS-CoV-2 RBD
PPSM + Sgformer；CDR/框架条件生成；频率筛选
AAR、骨架 RMSD；PD-L1 7/60，K
SPR、ELISA/BLI；Protein A 2/10（387/384 nM）；PD-L1 阻断
A：代码开放；全套序列需按补充材料核验
NanoAbLLaMA（Front Chem 2025）
IGHV3-3*01、IGHV3S53*01 生成库
LLaMA2-LoRA，12 万 VHH 序列
生殖系生成 100%/95.5%；pLDDT 90.32±10.13；>99.9% humanization
无新湿实验；ImmuneBuilder/Foldseek 结构评估
A/C：代码、数据、模型开放；不是结合验证
NanoDesigner（J Cheminform 2025）
纳米抗体-抗原复合物基准；de novo/优化
IgFold + docking + DiffAb/ADesigner + Rosetta；EM 迭代
DockQ、RMSD、AAR、FoldX ΔG；DiffAb 最高 57%
无湿实验
A/C：代码和数据开放
Virtual Lab（Nature 2025）
SARS-CoV-2 RBD：祖先株、JN.1、KP.3
LLM 研究代理 + ESM + AlphaFold-Multimer + Rosetta；92 条设计
结构/能量评分与跨变体比较
ELISA；2 条设计改善 JN.1 或 KP.3 且保留祖先株结合
A：代码、Zenodo 计算结果/ELISA、设计标识和序列入口公开
RFdiffusion/RFantibody（Nature 2025）
RSV、流感 HA、SARS-CoV-2 RBD、TcdB；VHH/scFv
抗体微调 RFdiffusion + ProteinMPNN + RF2；OrthoRep 成熟
pAE、RMSD、YSD/SPR 命中；cryo-EM CDR RMSD 0.2–1.1 Å
YSD、SPR、OrthoRep、cryo-EM；初始十至百 nM，成熟后单数 nM；一项 RBD 姿态被判设计失败
A/B：代码、框架开放；序列在论文补充/战役文件中分散
mBER（bioRxiv 2025）
436 个受体设计，145 个靶点实验
AlphaFold-Multimer 反向优化 + ESM/AbLang 序列先验
1,153,241 VHH；>100M 相互作用；65/145 靶点显著结合；过滤后最高 38%
大规模 multiplex binding/selection
A/B：MIT 代码开放；全实验矩阵和序列需逐项核验
Chai-2（bioRxiv 2025）
52 个无已知 PDB binder 的多样靶点
闭源多模态生成；VHH/scFv 低 N 设计
26/52 靶点有 hit；平均 15.5%，VHH 20.0%；≤20/靶点/格式
BLI；两周内完成设计到实验
B：报告/靶点面板公开；权重、全序列、原始矩阵未完整开放
BoltzGen（bioRxiv/PMC 2025）
9 个低同源新靶点；PD-L1、TNF-α、PDGFR、IL-7RA、Insulin 等基准
全原子生成，CDR/骨架/表位约束，Boltz-2 过滤
每新靶点约 60,000 设计，最多测 15；6/9 靶点 nM binder
SPR/BLI、表达、HSA 特异性、YSD；原始 sensogram 可下载
A：MIT 代码/权重/设计，Hugging Face 原始数据
Germinal（Nature Biotech 2026）
PD-L1、IL-3、IL-20、BHRF1
ColabDesign hallucination + AbMPNN + cofolding；热点约束
通过轨迹 1,584/1,379/739/1,456；湿命中 7/101、2/46、4/43、11/52
荧光/YSD、BLI；表达问题、parent/sister 对照
A：代码和计算/实验协议开放；序列按补充材料/仓库定位
TFDesign-sdAb（Cell Discovery 2025）
Protein A 功能化；VHH3（TNF-α）保留原抗原结合
IgGM 生成 + A2Binder 排序；框架介导功能工程
每 scaffold 1,000 变体取前 5；VHH3 Protein A K
表达、Protein A 结合/纯化、抗原结合、1.49/2.0 Å X-ray
B：方法公开；完整序列表需查补充材料
AF-M MRGPRX2（Nat Commun 2026）
MRGPRX2；GPCR/可溶蛋白基准
10,000 VHH 虚拟筛选，ipTM/pTM/PAE/接触特征排名
GPCR AUC
细胞结合、TRUPATH 信号、拮抗功能和突变支持
A/B：分析代码与论文源数据；全库序列未集中发布
AWS Agent-Guided（bioRxiv/OpenReview 2026）
新 DSRCT 肿瘤细胞表面靶点
热点 agent + RFantibody/IgGM/mBER + Boltz-2 + Pareto 过滤
288,000 设计；100,000 YSD；SPR 46/116，K
YSD/FACS、SPR、off-target；热稳定性/多反应性待后续
B：预印本和流程公开；全序列/NGS/SPR 原始表未确认
EasyNano（arXiv 2026）
RBD、PD-L1、AQP4、TNF-α
ESMFold2-Fast 可微 distogram + CDR logits + 全模型复核
Ty1 ipTM 0.143→0.702；KN035 0.251→0.459；AQP4 0.117→0.538
无湿实验
A/C：MIT 代码、测试结构、脚本、随机基线公开
NbBench（arXiv 2025）
结合、亲和力、热稳定性、多反应性等基准
ESM2、AbLang、NanoBERT、VHHBert 等模型比较
任务特定分类/回归指标；无新设计战役
复用公开实验标签
A/D：Apache-2.0 代码、模型和 HF 数据集
Unified antibody/nanobody dataset（Scientific Data 2026）
资源汇总
检索、去重、亲和力标准化和验证工作流
48,683 序列；24,941 结构；9,557 亲和力对；1,817 条四类信息齐全
汇总已有实验，无新实验
D：数据与处理流程公开
关键计算指标汇总：BoltzGen 与 Germinal
按论文原意，把两条路线在生成后筛序阶段实际考虑的计算指标（评分项）并列。BoltzGen 以“置信度 + 相互作用 + 自洽 RMSD + 多样性”做过滤与排序；Germinal 以“AF3 置信度 + 界面几何 + 自洽 RMSD + 序列自然度”做通过/淘汰过滤，阈值按 AF3 标定。
指标类别
BoltzGen（过滤 / 排序）
Germinal（AF3 阈值过滤）
结构自洽一致性
复折叠 RMSD < 2.5 Å（设计结构 vs Boltz-2 重构）；球状蛋白另做“单体复折叠 RMSD”判断能否独立折叠/表达
sc_rmsd < 6.0；clashes < 1
结构预测置信度
Boltz-2 置信度：pTM、pAE
pdockq2 > 0.23；external_plddt ≥ 0.80；external_iptm ≥ 0.75；external_ptm ≥ 0.8；external_pae < 8；ipsae ≥ 0.6
表位 / 热点约束
设计规格语言指定 CDR/骨架与结合位点约束（生成阶段）