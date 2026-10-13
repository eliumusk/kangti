# 近两年纳米抗体设计：论文、方法、靶点、指标与开放实验资源

**先读结论：**近两年最有实验支撑的路线已经从“生成很多候选”转向“结构/序列联合生成 \+ 明确表位约束 \+ 低 N 湿筛 \+ 功能复验”。开放性最好的是 RFantibody、mBER、Germinal、BoltzGen、IgGM、Virtual Lab 和 EasyNano；Chai\-2、JAM\-2、Latent 系列的结果很强，但模型权重或完整序列/原始实验矩阵不完整公开。计算分数（ipTM、pAE、pLDDT、DockQ、FoldX/Rosetta 能量）不能替代 SPR/BLI、细胞结合和功能读出。

本报告以 2024\-09\-23 至 2026\-09\-23 为主检索窗，纳入 de novo VHH/nanobody 设计、CDR/框架工程、直接服务设计的基准与数据资源。一般抗体论文只有在明确报告 VHH/sdAb 结果时才纳入。预印本、技术报告和同行评议论文分开理解；技术报告的成功率按其自身分母记录，不与论文的每个候选命中率混算。

# 执行摘要

- **最强开放实验锚点：**BoltzGen 在 9 个低同源新靶点上每靶点最多测试 15 个纳米抗体，6/9 靶点得到 nM binder；公开代码、权重、候选和 Adaptyv 原始 sensogram 数据。[BoltzGen 论文/数据说明](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697729/)

- **原子级结构证据：**RFdiffusion/RFantibody 用 YSD、SPR、OrthoRep 和 cryo\-EM 验证 VHH；部分 CDR 达到亚埃级设计\-实验一致性，但也有 RBD 设计在正确表位上采用了不同结合姿态，说明“绑定”不等于“按设计姿态绑定”。[Nature 2025](https://doi.org/10.1038/s41586-025-09721-5)

- **最大规模筛选：**mBER 设计超过 115 万个 VHH，针对 145 个靶点测量超过 1 亿次相互作用，65/145 靶点出现显著特异性结合；方法和代码开放，但完整矩阵/序列的可下载性需逐项核验。[mBER 预印本](https://www.biorxiv.org/content/10.1101/2025.09.26.678877v1)

- **低 N 实验：**Chai\-2 在 52 个无已知 PDB binder 的靶点上每格式最多 20 个候选，26/52 靶点有 hit，VHH 平均命中率 20\.0%；模型与完整候选序列未全面开放。[Chai\-2 技术报告](https://doi.org/10.1101/2025.07.05.663018)

- **真正的功能读出：**Virtual Lab 的 SARS\-CoV\-2 设计有跨变体 ELISA；MRGPRX2 研究有细胞信号功能；AWS DSRCT 研究将 YSD/FACS 与 SPR 串起来。只有这些功能/细胞层结果，才能支持“具有作用机制”的表述。

# 检索方法与证据分级

检索来源包括 PubMed/PMC、Nature/Nature Communications/Nature Biotechnology、bioRxiv/arXiv/OpenReview、作者技术报告、GitHub、Zenodo 和 Hugging Face。每条记录保留目标、设计输入、生成/筛选方法、计算指标、湿实验读出、序列/代码状态与原始链接。证据级别使用：**A**＝公开序列/代码且有湿实验；**B**＝有湿实验但序列或原始数据不完整公开；**C**＝只有计算评测；**D**＝数据集/综述，不能当作新设计成功。

“开放序列”只表示能从作者仓库、Zenodo、Hugging Face 或补充材料定位到序列文件；论文里出现一条示例序列不等于全套候选开放。“命中率”保留原作者分母，例如“6/9 targets”是靶点级成功率，不是 6/9 个候选。

# 论文与技术报告总表

|工作（年份）|靶点/范围|核心方法|计算指标|湿实验与结果|开放性|
|---|---|---|---|---|---|
|IgGM（ICLR 2025）|PD\-L1、Protein A、TNF\-α、IL\-33、SARS\-CoV\-2 RBD|PPSM \+ Sgformer；CDR/框架条件生成；频率筛选|AAR、骨架 RMSD；PD\-L1 7/60，K${}_{D}$ 0\.084–2\.89 nM|SPR、ELISA/BLI；Protein A 2/10（387/384 nM）；PD\-L1 阻断|A：代码开放；全套序列需按补充材料核验|
|NanoAbLLaMA（Front Chem 2025）|IGHV3\-3\*01、IGHV3S53\*01 生成库|LLaMA2\-LoRA，12 万 VHH 序列|生殖系生成 100%/95\.5%；pLDDT 90\.32±10\.13；\>99\.9% humanization|无新湿实验；ImmuneBuilder/Foldseek 结构评估|A/C：代码、数据、模型开放；不是结合验证|
|NanoDesigner（J Cheminform 2025）|纳米抗体\-抗原复合物基准；de novo/优化|IgFold \+ docking \+ DiffAb/ADesigner \+ Rosetta；EM 迭代|DockQ、RMSD、AAR、FoldX ΔG；DiffAb 最高 57%|无湿实验|A/C：代码和数据开放|
|Virtual Lab（Nature 2025）|SARS\-CoV\-2 RBD：祖先株、JN\.1、KP\.3|LLM 研究代理 \+ ESM \+ AlphaFold\-Multimer \+ Rosetta；92 条设计|结构/能量评分与跨变体比较|ELISA；2 条设计改善 JN\.1 或 KP\.3 且保留祖先株结合|A：代码、Zenodo 计算结果/ELISA、设计标识和序列入口公开|
|RFdiffusion/RFantibody（Nature 2025）<br>|RSV、流感 HA、SARS\-CoV\-2 RBD、TcdB；VHH/scFv|抗体微调 RFdiffusion \+ ProteinMPNN \+ RF2；OrthoRep 成熟|pAE、RMSD、YSD/SPR 命中；cryo\-EM CDR RMSD 0\.2–1\.1 Å|YSD、SPR、OrthoRep、cryo\-EM；初始十至百 nM，成熟后单数 nM；一项 RBD 姿态被判设计失败|A/B：代码、框架开放；序列在论文补充/战役文件中分散|
|mBER（bioRxiv 2025）|436 个受体设计，145 个靶点实验|AlphaFold\-Multimer 反向优化 \+ ESM/AbLang 序列先验|1,153,241 VHH；\>100M 相互作用；65/145 靶点显著结合；过滤后最高 38%|大规模 multiplex binding/selection|A/B：MIT 代码开放；全实验矩阵和序列需逐项核验|
|Chai\-2（bioRxiv 2025）|52 个无已知 PDB binder 的多样靶点|闭源多模态生成；VHH/scFv 低 N 设计|26/52 靶点有 hit；平均 15\.5%，VHH 20\.0%；≤20/靶点/格式|BLI；两周内完成设计到实验|B：报告/靶点面板公开；权重、全序列、原始矩阵未完整开放|
|BoltzGen（bioRxiv/PMC 2025）<br>|9 个低同源新靶点；PD\-L1、TNF\-α、PDGFR、IL\-7RA、Insulin 等基准<br>|全原子生成，CDR/骨架/表位约束，Boltz\-2 过滤|每新靶点约 60,000 设计，最多测 15；6/9 靶点 nM binder|SPR/BLI、表达、HSA 特异性、YSD；原始 sensogram 可下载|A：MIT 代码/权重/设计，Hugging Face 原始数据|
|Germinal（Nature Biotech 2026）|PD\-L1、IL\-3、IL\-20、BHRF1|ColabDesign hallucination \+ AbMPNN \+ cofolding；热点约束|通过轨迹 1,584/1,379/739/1,456；湿命中 7/101、2/46、4/43、11/52|荧光/YSD、BLI；表达问题、parent/sister 对照|A：代码和计算/实验协议开放；序列按补充材料/仓库定位|
|TFDesign\-sdAb（Cell Discovery 2025）|Protein A 功能化；VHH3（TNF\-α）保留原抗原结合|IgGM 生成 \+ A2Binder 排序；框架介导功能工程|每 scaffold 1,000 变体取前 5；VHH3 Protein A K${}_{D}$ 504/451 nM|表达、Protein A 结合/纯化、抗原结合、1\.49/2\.0 Å X\-ray|B：方法公开；完整序列表需查补充材料|
|AF\-M MRGPRX2（Nat Commun 2026）|MRGPRX2；GPCR/可溶蛋白基准|10,000 VHH 虚拟筛选，ipTM/pTM/PAE/接触特征排名<br>|GPCR AUC${}_{5\%}$ 0\.93–1；非 GPCR ≤0\.22；3 条 20–200 nM|细胞结合、TRUPATH 信号、拮抗功能和突变支持|A/B：分析代码与论文源数据；全库序列未集中发布|
|AWS Agent\-Guided（bioRxiv/OpenReview 2026）|新 DSRCT 肿瘤细胞表面靶点|热点 agent \+ RFantibody/IgGM/mBER \+ Boltz\-2 \+ Pareto 过滤|288,000 设计；100,000 YSD；SPR 46/116，K${}_{D}$ 0\.66–305 nM，中位 31\.7 nM|YSD/FACS、SPR、off\-target；热稳定性/多反应性待后续|B：预印本和流程公开；全序列/NGS/SPR 原始表未确认|
|EasyNano（arXiv 2026）|RBD、PD\-L1、AQP4、TNF\-α|ESMFold2\-Fast 可微 distogram \+ CDR logits \+ 全模型复核|Ty1 ipTM 0\.143→0\.702；KN035 0\.251→0\.459；AQP4 0\.117→0\.538|无湿实验|A/C：MIT 代码、测试结构、脚本、随机基线公开|
|NbBench（arXiv 2025）|结合、亲和力、热稳定性、多反应性等基准|ESM2、AbLang、NanoBERT、VHHBert 等模型比较|任务特定分类/回归指标；无新设计战役|复用公开实验标签|A/D：Apache\-2\.0 代码、模型和 HF 数据集|
|Unified antibody/nanobody dataset（Scientific Data 2026）|资源汇总|检索、去重、亲和力标准化和验证工作流<br>|48,683 序列；24,941 结构；9,557 亲和力对；1,817 条四类信息齐全|汇总已有实验，无新实验|D：数据与处理流程公开|

## 关键计算指标汇总：BoltzGen 与 Germinal

按论文原意，把两条路线在**生成后筛序阶段实际考虑的计算指标（评分项）**并列。BoltzGen 以“置信度 \+ 相互作用 \+ 自洽 RMSD \+ 多样性”做过滤与排序；Germinal 以“AF3 置信度 \+ 界面几何 \+ 自洽 RMSD \+ 序列自然度”做通过/淘汰过滤，阈值按 AF3 标定。

|指标类别|BoltzGen（过滤 / 排序）|Germinal（AF3 阈值过滤）|
|---|---|---|
|结构自洽一致性|复折叠 RMSD \< 2\.5 Å（设计结构 vs Boltz\-2 重构）；球状蛋白另做“单体复折叠 RMSD”判断能否独立折叠/表达|sc\_rmsd \< 6\.0；clashes \< 1|
|结构预测置信度|Boltz\-2 置信度：pTM、pAE|pdockq2 \> 0\.23；external\_plddt ≥ 0\.80；external\_iptm ≥ 0\.75；external\_ptm ≥ 0\.8；external\_pae \< 8；ipsae ≥ 0\.6|
|表位 / 热点约束|设计规格语言指定 CDR/骨架与结合位点约束（生成阶段）<br>|binder\_near\_hotspot == true；cdr3\_hotspot\_contacts ≥ 1（初筛 \>0）；percent\_interface\_cdr ≥ 0\.5|
|界面相互作用|氢键数、盐桥数、埋藏表面积（接触面积与形状互补）|interface\_shape\_comp ≥ 0\.6；interface\_hbonds ≥ 3|
|疏水 / 可表达|序列可溶性得分、最大疏水斑块面积|surface\_hydrophobicity ≤ 0\.4；interface\_hydrophobicity ≥ 45|
|序列自然度 / 能量|（仅小分子靶点）额外亲和力估计；未把序列 LLM 分数列为主过滤|lm\_ll（AbLang 伪似然，越高越自然，用于后排序）；binder\_score（PyRosetta FastRelax REU，越负越好）|
|排序 / 多样性|综合质量分 q＝各指标**最差排名**聚合（权重按实测 binder 基准校准）；Vendi 多样性（TM\-score＋序列相似度核）贪心选择|无显式多样性项；从 ≥1000 个通过设计中按 in silico 指标综合取 top 40–50 送实验|

**口径与出处：**Germinal 的阈值取自其公开 filter 配置（AF3 结构模型，PD\-L1/IL\-3 案例一致）；BoltzGen 指标取自论文 Ranking/Filter 段的默认过滤与 Algorithm 2。两套指标体系统不同：不能把 Germinal 的 external\_iptm/pdockq2 与 BoltzGen 的 Boltz\-2 pTM/pAE 当作可互换的同一尺度。生成/送实验/命中的漏斗统计见主总表对应行。

# 靶点与实验证据索引

|靶点/类别|涉及工作|最高层级读出|开放资源判断|
|---|---|---|---|
|SARS\-CoV\-2 RBD/变体|Virtual Lab；RFantibody；EasyNano；部分 IgGM|ELISA、SPR/YSD、cryo\-EM；跨变体结合|Virtual Lab 的 Zenodo 最完整；RFantibody 代码/框架开放|
|PD\-L1|IgGM、Germinal、BoltzGen、Chai\-2、EasyNano|SPR/BLI、ELISA/阻断；多模型计算对照|Germinal/BoltzGen/IgGM 代码开放；Chai\-2 序列不全|
|GPCR（MRGPRX2、CXCR4、CXCR7 等）|AF\-M；JAM/JAM\-2；Chai\-2 及综述<br>|细胞结合、TRUPATH/趋化/信号、拮抗或激动；pM–nM 报道|AF\-M 分析代码开放；JAM/Chai 主要闭源，不能假设序列可得|
|新靶点/低同源蛋白|BoltzGen；Chai\-2；AWS DSRCT；mBER|SPR/BLI/YSD；BoltzGen 和 AWS 有明确 nM 结果|BoltzGen 开放性最好；AWS 候选完整性待核|
|Protein A/框架功能|IgGM；TFDesign\-sdAb|Protein A 结合/纯化、抗原结合保持、X\-ray|适合做“可制造性/纯化标签”工程，不等于新靶点发现|

# 开放序列、代码和湿实验数据

|项目|序列|湿实验数据|可复用入口|
|---|---|---|---|
|BoltzGen|设计和筛选结果随项目/数据集发布，逐项核对 target、binder modality 和版本|SPR/BLI sensogram、测量点、表达状态、Kd|[GitHub](https://github.com/HannesStark/boltzgen)；[Hugging Face 数据](https://huggingface.co/datasets/boltzgen/adaptyv_data1)|
|Virtual Lab|92 个设计以编号/补充材料/Zenodo 定位|ELISA 及跨变体结果|[GitHub](https://github.com/zou-group/virtual_lab)；[Zenodo](https://doi.org/10.5281/zenodo.15331308)|
|RFantibody|VHH framework、示例 PDB 和部分 campaign 设计|YSD、SPR、cryo\-EM 和 OrthoRep 结果在论文/补充|[GitHub](https://github.com/RosettaCommons/RFantibody)|
|mBER|模型、CLI 和示例序列开放；百万级完整矩阵要按数据说明核验|大规模 binding/selection 结果公开程度分层|[GitHub](https://github.com/manifoldbio/mber-open)|
|Germinal|代码、配置和示例可复跑；论文补充/仓库中定位候选序列|YSD/荧光、BLI、表达和 parent/sister 对照<br>|[GitHub](https://github.com/SantiagoMille/germinal)<br>|
|IgGM|代码、示例和模型公开；论文具体设计需从补充材料抽取|PD\-L1 SPR/ELISA、Protein A BLI 等报告|[GitHub](https://github.com/TencentAI4S/IgGM)|
|EasyNano/NbBench/NanoAbLLaMA|代码、测试序列/数据或模型开放|主要是计算基准；不能当作湿实验命中|[EasyNano](https://github.com/YueHuLab/EasyNano)；[NbBench](https://github.com/ZHymLumine/NbBench)；[NanoAbLLaMA](https://github.com/WangLabforComputationalBiology/NanoAbLLaMA)|
|Chai\-2/JAM/JAM\-2/Latent 系列|报告或网页有案例/指标；完整模型和全候选序列不保证公开|低 N BLI、SPR、细胞功能等有报道|作为性能参考；复现必须先核实授权和序列可得性|

# 对后续纳米抗体设计的建议

1. **目标定义：**先确定抗原构象、链、表位残基和目标读出（单纯结合、阻断、拮抗、激动或跨变体）。GPCR 或构象敏感靶点至少准备 2–3 个结构状态，不把单一 AlphaFold 姿态当作真值。

2. **首轮设计：**开放可复现实验路线优先 BoltzGen（全原子约束）或 RFantibody（框架/CDR、结构姿态）；有现成复合物/框架时可用 Germinal、IgGM 或 EasyNano 做 CDR 局部优化。mBER 适合大规模、表位明确且有高通量筛选条件的项目。

3. **筛选指标：**至少同时报告 ipTM/pTM、界面 PAE、CDR pLDDT、界面接触/氢键、结构 clash、DockQ 或 RMSD、序列先验/困惑度、聚集/疏水性/非特异性风险；任何单一 ipTM 阈值都不应直接转成湿实验结论。

4. **实验闭环：**先表达量/单体性，再 YSD 或细胞结合筛选，再用 SPR/BLI 得到 K${}_{D}$、k${}_{on}$、k${}_{off}$；若目标是功能抗体，增加细胞信号/阻断/激动及 off\-target。结构验证（cryo\-EM/X\-ray）应作为高价值候选的姿态核验，而不是所有候选的前置门槛。

5. **序列策略：**保留至少 3 个 VHH framework、CDR 长度和二硫键策略的多样性；给每个候选绑定唯一 ID、完整氨基酸序列、DNA 序列、设计模型哈希和随机种子。亲和力与可制造性分开打分，避免用高疏水界面“买”到虚假的计算高分。

6. **建议的最小可审计批次：**每个表位 24–48 个候选；计算阶段保留全部候选和失败原因；湿实验先做表达/单浓度结合，再将通过者全部进入动力学测定。对照至少包括已知 binder、无关 VHH、未设计 framework 和关键界面突变。

# 限制、缺口与下一步

- “最近两年”内的项目更新很快；部分 2026 论文/报告仍是预印本或技术报告，后续版本可能改写分母、靶点数和数据开放状态。

- 很多工作只公开 top candidates 或汇总命中率，没有公开完整阴性集合、表达失败、筛选门槛和原始时间序列；因此不能从成功率推断每个新靶点都容易设计。

- mBER、Chai\-2、JAM\-2、Latent\-Y/Latent\-X2 等规模/性能强的结果，开放性和可独立复现程度不同，报告中的公司/平台声明应与可下载证据分开。

- 当前综述未替代目标特异性的结构审阅、序列合成、蛋白表达和生物安全评估。任何候选进入湿实验前，应保存原始结构、序列、评分、随机种子、构建信息和阴性结果。

**推荐下一轮：**从一个用户指定靶点开始，先登记抗原序列/结构、表位和功能读出；用 BoltzGen 或 RFantibody 生成一小批多样 VHH，再用 IgGM/Germinal/EasyNano 作为独立序列或 CDR 复核；最后把计算排名和实验结果放进同一张候选审计表。这样可以把本综述直接转成可执行的设计\-验证闭环。

# 参考链接

- [RFdiffusion antibody design, Nature 2025](https://doi.org/10.1038/s41586-025-09721-5)

- [BoltzGen, PMC/bioRxiv 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697729/)

- [Virtual Lab, Nature 2025](https://www.nature.com/articles/s41586-025-09442-9)

- [Germinal, Nature Biotechnology 2026](https://www.nature.com/articles/s41587-026-03187-0)

- [AlphaFold\-Multimer MRGPRX2, Nature Communications 2026](https://www.nature.com/articles/s41467-026-72093-5)

- 其余论文、预印本和技术报告的可定位入口已放在上方逐条记录中；预印本版本和开放状态应以链接当前版本为准。

- [RFantibody code](https://github.com/RosettaCommons/RFantibody)；[mBER code](https://github.com/manifoldbio/mber-open)；[Germinal code](https://github.com/SantiagoMille/germinal)；[IgGM code](https://github.com/TencentAI4S/IgGM)

# 补充：易漏的 2025–2026 技术报告与平台

这一节补充第一版总表之后检索到的四项平台级报告。它们的成功率定义不同，仍按原报告的分母保留。

|项目|靶点与方法|指标与湿实验|序列/开放性|
|---|---|---|---|
|JAM\-2（Nabla Bio，2025）|16 个 unseen soluble targets；10 靶点×20 表位 breadth；原生 CXCR4/CXCR7 on\-cell。模型、权重和训练数据未公开。|VHH\-Fc 平均 target binding 39%，mAb 18%；pM binder 2/16、single\-digit nM 7/16、double\-digit nM 11/16。CXCR4 86/736、CXCR7 28/728 on\-cell binders；tightest K${}_{D}$ 1\.4/23 nM。另有表达、SEC、HIC、ELISA、DSF developability panel。|报告公开；完整候选序列与权重未确认开放。[JAM\-2 PDF](https://nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf)|
|GeoFlow\-V3（2025）|TSLP、IL\-33、IL\-13、CCR8、PD\-1 等八个表位条件 VHH campaign；使用 h\-NbBcII10\_FGLA framework 和 in\-silico evolution。|每个 campaign 至少 1 个 binder；除初步 PD\-1 外平均 hit rate 15\.5%，常见每靶点不超过 50 条；多浓度 BLI 给出 nM binder。|报告、framework 序列和 Table S1 公开；权重/全候选序列未确认。[技术报告](https://open-res.biogeom.com/2025/geoflowv3/GeoFlow_V3_report.pdf)|
|BoltzProt\-1（2026）|BoltzGen 生成 \+ BoltzPPI 排序 \+ developability 筛选；10 个低同源新靶点与 10 个 benchmark。|确认 binder rate 8\.0% vs BoltzGen 3\.3%；固定池比较 12/150 confirmed vs 5/150；额外 benchmark 7/10 靶点有 screening hit；58% confirmed binders 通过稳定性、聚集、纯度、多特异性和疏水性全套标准。|预印本公开；代码/数据开放范围需随仓库版本复核。[BoltzProt\-1](https://doi.org/10.64898/2026.06.23.733997)|
|Latent\-X2 / Latent\-Y（2025–2026）|专有生成模型和 agent workflow；Latent\-Y 覆盖文献、靶点/表位、设计、计算验证和实验选择。|Latent\-X2：18 靶点中 9 个 target\-level success，4–24 条/靶点/格式，pM–nM 和 donor\-panel immunogenicity 报告。Latent\-Y：9 靶点中 6 个有实验 binder（67%），报道 single\-digit nM。|公开报告/论文；模型、全序列和原始 assay 未确认开放。[Latent\-X2](https://arxiv.org/abs/2512.20263)；[Latent\-Y](https://arxiv.org/abs/2603.29727)|

**解释限制：**JAM\-2 的 39% 是 VHH\-Fc 设计的平均 target\-level binding rate；Chai\-2 的 20\.0% 是 VHH 候选命中率；BoltzProt\-1 的 8\.0% 是确认 binder rate。三者分母、表达格式和确认层级不同，不能直接排成单一排行榜。

# 补充二：计算设计、人源化与单域双特异工程

这一节加入检索窗口内的三类补充证据：全计算 nanobody 设计、人源化后仍有实验活性的模型，以及不依赖 CDR 的单 VHH 双特异工程。没有湿实验的条目明确标为计算证据。

|项目|靶点与方法|指标与湿实验|序列/开放性|
|---|---|---|---|
|NanoDeNovo（IJMS，2025）|Poliovirus I Sabin VP3；Ig\-VAE 生成 1,000 个 scaffold，ProteinMPNN 采样，RFantibody 做 CDR，tFold\-Ab/Ag、Rosetta3、ClusPro2、ReplicaDock、MD/MM\-PBSA 和 AbNatiV 人源化组成半自动流水线。|结构筛选阈值含 LDDT\-Cα\>0\.90、pTM\>0\.85、RMSD\<2 Å、TM\-score\>0\.90；三个人源化设计的 MM\-PBSA 为 −37\.66±10\.35、−40\.11±20\.01、−48\.62±11\.21 kcal/mol。未做结合/中和湿实验，作者明确要求后续表达、ELISA/SPR 和体内验证。|GitHub 提供流程和中间报告，生产结果公开；完整大数据集需索取。[代码](https://github.com/danilkotelnikov/NanoDeNovo)；[论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12524548/)|
|HuDiff（Nature Machine Intelligence，2025）|自适应自回归扩散的人源化；覆盖 SARS\-CoV\-2 RBD nanobody、C3 C345c nanobody 和一个小鼠抗体，约束 humanness、结构和序列特征。|两种 alpaca nanobody 均保留抗原结合；最优人源化 nanobody 的 BLI K${}_{D}$ 为 2\.52 nM，对照亲本 5\.47 nM（改善 54%）；RBD 抗体为 0\.15 vs 0\.12 nM。另有中和实验支持 RBD 变体的功能保持。|代码和 nanobody checkpoint 公开；完整人源化 benchmark 矩阵未确认。[代码](https://github.com/TencentAI4S/HuDiff)；[论文](https://www.nature.com/articles/s42256-025-01120-9)|
|单 VHH β\-sheet 双特异工程（ACS Synthetic Biology，2026）|在 VHH 的 β\-sheet（而非原生 CDR paratope）工程第二结合面；验证 EGFR/PD\-L1 和 HER2/TfR，并把位点移植到 VHH、scFv 和 IgG。|v6 对 PD\-L1 的 K${}_{D}$ 1\.7 nM、对 EGFR 3\.6 nM；移植构建体仍为 single\-digit nM 双结合。做了表达、DSF、SEC、产率、细胞表面受体重构和结合实验。|文章与补充材料提供构建设计和实验方法；完整序列表需从 supplement 核对。[论文](https://doi.org/10.1021/acssynbio.6c00034)|
|tFold System（Nature Communications，2026）|tFold\-Ab/Ag 结构与复合物预测、表位条件生成、phage display 和 SPR；目标为 Flu A、PD\-1、PD\-L1、SARS\-CoV\-2 RBD，同时在 73 个单链 nanobody 复合物上评测结构预测。|抗体 campaign 的最佳 SPR K${}_{D}$ 为 3\.22 nM、81\.6 nM、0\.045 nM 和 2\.0 nM；实验 binder yield 约 1\.5–4\.4%。本文的 VHH 贡献主要是结构/复合物预测，不应误读成独立 VHH 湿实验 campaign。|tFold 代码开源；候选库与选中序列按论文 supplement 提供。[代码](https://github.com/TencentAI4S/tfold)；[论文](https://www.nature.com/articles/s41467-025-67361-9)|
|FoldCraft（bioRxiv，2025）|以接触图相似性损失约束 AF2\-Multimer hallucination 的 fold\-conditioned VHH 设计；对比 RFantibody，目标为 PD\-1、PD\-L1、IFNR2、EGFR。|在 pLDDT、ipAE、ipTM 结构筛选下，四个靶点的 in\-silico success rate 为 0\.5–19\.5%；当前预印本未报告湿实验亲和力。|CC\-BY 预印本公开；代码/数据仓库状态需在实际下单前复核。[预印本](https://www.biorxiv.org/content/10.1101/2025.07.02.662497v1)|
|nanoFOLD（bioRxiv，2025）|面向 nanobody 的 inverse\-folding 序列模型；用结构到序列恢复支持 NGS binder 富集和 novel binder design。|报告 sequence\-recovery 与设计 benchmark；当前预印本没有可独立核验的新湿实验亲和力命中率，不能与 BoltzGen/IgGM 的实验 rate 直接比较。|CC\-BY 预印本及其代码/数据入口公开；生产使用前需核对仓库当前版本。[预印本](https://www.biorxiv.org/content/10.1101/2025.04.29.651236v1)|

**新增判断：**HuDiff 和 β\-sheet 工程属于“已有 VHH 的功能/可开发性改造”，NanoDeNovo、FoldCraft 属于计算设计；tFold 虽有 nanobody 结构评测和强的抗体湿验证，但本节保留边界，避免把 antibody campaign 的实验数字误写成 VHH 设计命中率。

# 补充三：开放论文中的正、负和变体更新证据

这组记录把“能做出 binder”和“设计失败但保留了实验审计信息”同时列出，并加入针对病毒逃逸变体的结构引导更新策略。

|项目|靶点与方法|指标与湿实验|开放性|
|---|---|---|---|
|CDR\-grafting RBD nanobody（PLOS Computational Biology，2025）|CabBCII\-10 universal VHH framework；增强采样 MD/alanine scanning 做 hotspot mapping；约 80,000 条 CDR\-grafted synthetic Nb，Rosetta redesign \+ ML 过滤。|最终 Nb Ab\.2 的 MST K${}_{D}$：纯化 RBD 9 nM、VLP 60 nM；CD 证明折叠/结构完整。做了 E\. coli 表达纯化，但没有把结果扩写成中和或体内疗效。|脚本、输入数据、数据集和模型入口公开。[代码](https://github.com/mvfferraz/NbDesign)；[论文](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1012921)|
|4\-1BB de novo VHH（Scientific Reports，2025）|RFdiffusion CDR backbone \+ ProteinMPNN；限制 CDR 氨基酸分布，并按 Rosetta interaction score、interface area 和 AF2 interaction PAE 迭代。|18,000 初始候选、749 优化变体、80 条送实验；65 个基因组装、35 条测序确认。仅 10 个克隆有明显表达，VHH\_11 只有弱 4\-1BB ELISA 信号且伴随 BSA/S100P 非特异性；没有高亲和特异 binder 和 K${}_{D}$。|CC\-BY；Supplementary Data 1 提供 80 条候选序列，负结果可复核。[论文/补充材料](https://pmc.ncbi.nlm.nih.gov/articles/PMC12259950/)|
|AiCDR（Computational and Structural Biotechnology Journal，2025）|深生成 CDR3 \+ HDOCK 表位景观 \+ Rosetta interface 分析/全局 docking；覆盖 TNF\-α、EGFR、HER2、HER3、TL1A 和 Omicron spike/RBD。|生成 5,194 条 Nb，六个靶点做接触频率分析，保留 2,783 个 CDR3\-target 复合物；界面阈值含 dG\-separated/dSASAx100\<−1\.5、packstat\>0\.65。选出的两条 Omicron\-RBD Nb 有中和活性，但效力有限，作者把 CDR1/2 优化列为下一步。|开放论文和补充方法/数据入口；模型和完整代码状态需复核。[论文](https://doi.org/10.1016/j.csbj.2025.07.052)|
|Nanosota\-9A/9B update\-and\-reuse（PLOS Pathogens，2026）|从 JN\.1 结构定位 Q493E 逃逸冲突，随机化 Nanosota\-9A 的四个邻近位点，KP\.3 RBD 噬菌体展示筛选，得到 9B，再与 9A 做双特异 Fc。|9B SPR K${}_{D}$：KP\.3 55\.8 nM、JN\.1 1\.59 μM；9A 对 JN\.1 为 8\.01 nM、对 KP\.3 过弱。9A/9B\-Fc 对 JN\.1/KP\.2/KP\.3 假病毒 IC${}_{50}$ 0\.007/0\.003/0\.026 μg/mL，真实病毒 0\.111/0\.080/0\.133 μg/mL；小鼠肺病毒滴度降低 10${}^{3}$–10${}^{5}$ 倍。|文章开放；PDB 9Z1M/9Z1N、EMDB\-73749/73750 可下载，实验与结构链路完整。[论文](https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1014223)|

**解释限制：**4\-1BB 案例的失败不是“没有价值”，而是直接显示表达、非特异性和计算分数到真正 binder 之间的断点；Nanosota 的成功是已有 nanobody 的结构引导变体更新，不应当归类为从零 de novo 命中率。



# 补充四：Mosaic 框架与 ESMFold2 的 VHH 用法

补充两条与生成后优化/结构预测相关的工具证据：Escalante Bio 的 Mosaic 组合目标设计框架，以及 ESMFold2 结构预测模型在 VHH CDR 设计中的落地。两者都不是专门的 VHH 方法——Mosaic 是通用框架，VHH 用途靠仓库示例和社区管线；ESMFold2 的 VHH 用途集中在 EasyNano 和 Mosaic 的一个示例。

|项目|是什么|VHH 用途|证据等级 / 开放性|
|---|---|---|---|
|**Mosaic**（Escalante Bio，2025）<br>|JAX 组合目标蛋白设计框架：把 Boltz\-1/2、BoltzGen、AlphaFold2/OpenFold3、ESMFold2、Protenix、ProteinMPNN、ESM\-C、AbLang/AbLang2、稳定性预测器统一到连续松弛序列空间的梯度优化（ColabDesign 一脉）。|官方示例 examples/esmfold\_vhh\.py（ESMFold2\-Experimental\-Fast \+ ESMC\-6B 伪困惑度，对 PD\-L1 做 VHH CDR 设计）、examples/protenij\_vhh\.py（Protenix v1 \+ AbMPNN/AbLang/ESM\-C）；社区管线 NanoCDR3Gen 在其上做 h\-NbBCII10 骨架的 de novo VHH CDR1/2/3 优化（Protenix v2 \+ AbLang2/AbNatiV2/OmniLib，探索批次 AF3 iPTM≥0\.80 仅 2/10）。|框架/示例级（C）；MIT 开源，无正式同行评议论文；官方湿实验用例是 minibinder（PD\-L1 8/10、IL7Ra 7/10），**无 VHH 湿实验命中**。|
|**ESMFold2**（ESM\-C 世界模型）|ESM\-C/ESMFold2 结构预测模型；其通用 binder 设计算法是 ESMFold2 折叠 binder\+target 复合物并加 ESM\-C 伪困惑度。<br>|EasyNano（可微 ESMFold2\-Fast distogram 做表位定向 VHH CDR 设计，见本表 easynano 条目）；Mosaic 的 esmfold\_vhh\.py 把该算法直接移植到 VHH。|模型/算法级（C）；权重开放；两条 VHH 路线均**无湿实验验证**。|

**口径：**这两条不改变主总表的命中率图景——Mosaic 与 ESMFold2 提供的是生成后优化/评分的基础设施，尚未产生可复用的 VHH 湿实验命中率；NanoCDR3Gen 是开发期快照而非基准。ESMFold2 的 VHH 数值（EasyNano 的 ipTM 提升）见主总表对应条目。

