# 抗原输入清单

当前 **56 种不同人源抗原、57 个 site**：2026-10-02 分两批新增 12 种和 8 种，2026-10-03 再新增 26 种，2026-10-12 为 BoltzGen 论文基准再加入 pmvk／rfk／idi2 三种（见 [验证记录](_validation/boltzgen-paper-validation-20261012.json)），2026-10-13 再加 hnmt／mzb1 两种（见 [第二批验证记录](_validation/boltzgen-paper-validation-2-20261013.json)）和 phhy 一种（见 [第三批验证记录](_validation/boltzgen-paper-validation-3-20261013.json)）。IL20 的两个受体位点不能当作两种抗原。site id 不都等于 `<target>-vhh-exploration`（il3、il4、il20 共 4 个例外），批量派发一律以各目录 `target.json` 为准，不要按名字猜。所有输入已经准备为当前工具支持的抗原 A / 单域抗体 B；没有拼接内部缺口（hnmt 的 unobserved 缺口保留为显式断裂）。选取的单链或独立域不代表完整生理装配体，省略的膜、糖链、伙伴和辅因子逐项记录，hnmt／mzb1 的种子 binder 只有论文的外部实测亲和力、没有实验复合物结构。CD40 的 binder 是人源单重链域 dAb，不能归为 camelid VHH。

[验证记录](_validation/panel-validation-20261002.json)包含 12 组真实 inspect / ANARCII 调用，以及全部 16 种抗原、17 个位点的独立序列、几何、热点、MSA 和来源哈希核对。[第二批验证记录](_validation/extension-validation-20261002.json)包含另 8 组实际编号/inspect调用及逐项 `validated` 状态；记录通过临时文件替换原子发布，供夜间队列读取。这里验证的是输入制备；准备脚本不运行AF3或reward，后续研究运行另存于runs。

新增 26 项分为 [表面受体/域 14 项](_notes/panel50-surface-notes-20261003.md) 和 [可溶蛋白/域 12 项](_notes/panel50-soluble-notes-20261003.md)，分别附完整来源表、构建体局限、缺失原子和替换原因。发布记录为 [surface](_validation/panel50-surface-validation-20261003.json) 与 [soluble](_validation/panel50-soluble-validation-20261003.json)；跨分支复核见 [input-audit.json](../runs/archive/studies/20261003-panel50-study/input-audit.json)。**validated 表示工具兼容、序列/编号/骨架/MSA和来源检查通过，不代表全原子完整、姿态合理或实验结合阳性。** 输入准备没有运行AF3/reward。

`--target` 使用目录名；完整 site id、固定构建体、序列、协议和热点位于各自 `target.json`。所有50种均使用各自冻结的真实 target-only UniRef MSA；没有 binder MSA、配对 MSA或模板。MSA行数含query，只表示alignment规模。下表保留前24种输入，新增26种的逐项表见上述分支说明。

| target | 抗原 | 实验来源/构建体 | seed / Cys数；是否已知该靶点binder | MSA行数 | 主要局限/位点依据 |
|---|---|---|---|---:|---|
| [pdl1](pdl1/target.json) | PD-L1 | 5JDS A；115 aa | KN035 / 4 Cys；是 | 4370 | 实验胞外域复合物；4-Cys支架；无糖链/膜 |
| [il3](il3/target.json) | IL3 | Germinal 固定commit；112 aa | KN035 / 4 Cys；否 | 89 | UniProt 29–140；上游PDB不声称实验来源 |
| [il4](il4/target.json) | IL4 | 1IAR A；129 aa | KN035 / 4 Cys；否 | 163 | 成熟构建体；IL4RA受体接触位点 |
| [il20](il20/target.json) | IL20 | 4DOH A；152 aa | KN035 / 4 Cys；否 | 1067 | IL20RA与IL20RB两个site；算一种抗原 |
| [egfr](egfr/target.json) | EGFR domain III | 4KRL A；205 aa | 7D12 / 2 Cys；是 | 3287 | 原307–511连续独立域；非全长受体；原VHH姿态 |
| [il6](il6/target.json) | IL6 | 1IL6 A；166 aa | VHH2 / 2 Cys；否 | 621 | NMR连续构建体；1P9M B/C受体界面映射 |
| [il2](il2/target.json) | IL2 F42A | 1IRL A；133 aa | 7D12 / 2 Cys；否 | 144 | F42A实验变体，非WT；NMR model 1；2B5I A/B界面映射 |
| [il13](il13/target.json) | IL13 | 1IJZ A；113 aa | KN035 / 4 Cys；否 | 147 | 表达Met + UniProt 21–132；NMR model 1；3BPO A/B界面映射 |
| [il1b](il1b/target.json) | IL1B | 1ITB A；153 aa | VHH2 / 2 Cys；否 | 1162 | 成熟蛋白；同晶体A/B受体界面 |
| [gmcsf](gmcsf/target.json) | GM-CSF | 1CSG A；120 aa | 7D12 / 2 Cys；否 | 125 | 原5–124连续构建体；位点是几何表面假设，非已验证表位 |
| [il18](il18/target.json) | IL18 | 3WO3 A；156 aa | VHH2 / 2 Cys；否 | 479 | 同晶体A/B人IL18R1界面 |
| [lif](lif/target.json) | LIF | 2Q7N B；180 aa | 7D12 / 2 Cys；否 | 201 | 人LIF；位点来自小鼠LIFR（chain A），跨物种参考 |
| [il21](il21/target.json) | IL21 | 2OQP A；134 aa | VHH2 / 2 Cys；否 | 483 | N端表达Met + UniProt 23–155；NMR；3TGX B/A界面映射；初始CDR3尚未接触热点 |
| [il22](il22/target.json) | IL22 | 1M4R A；142 aa | VHH2 / 2 Cys；否 | 391 | WT连续构建体；3DGC L/R界面映射 |
| [il33](il33/target.json) | IL33 | 2KLL A；161 aa | 7D12 / 2 Cys；否 | 201 | 表达Gly + UniProt 111–270；NMR；4KC3 A/B界面映射 |
| [cd47](cd47/target.json) | CD47 C15G胞外域 | 2JJT C；114 aa | VHH2 / 2 Cys；否 | 1619 | C15G = UniProt C33G；同晶体C/A SIRPα界面；无膜/糖链 |
| [ctla4](ctla4/target.json) | CTLA4胞外Ig域 | 6RPJ A/B；118 aa | nonblocking VHH / 4 Cys；直接结构证据 | 877 | 保留晶体对；无膜/糖链/二聚体背景；不能据结合宣称阻断功能 |
| [bcma](bcma/target.json) | BCMA胞外域 | 8HXQ D/B；45 aa | Nb1 / 2 Cys；直接结构证据 | 878 | 合成人源胞外构建体，非全长膜蛋白；无未解析末端 |
| [vwf-a1](vwf-a1/target.json) | vWF A1域 | 7EOW A/B；202 aa | caplacizumab VHH / 2 Cys；直接结构证据 | 1004 | 单个128-aa VHH，非临床双价药物；非完整多聚vWF；原晶体一对2.2871 Å短接触 |
| [hsa-d2](hsa-d2/target.json) | 白蛋白domain II | 8Y9S A196–383/B；188 aa | MY6321 / 2 Cys；原全长蛋白有结构证据，裁域未知 | 1663 | 完整连续domain II；原4.5 Å内界面均在域内，但孤立域折叠/结合未经测量 |
| [cd38](cd38/target.json) | CD38胞外域 | 1YH3 A + 5F1K C；252 aa | MU1053 / 2 Cys；移植构建体未知 | 1256 | 抗原含N100D/N164A/N209D/N219D；跨结构移植初始pose存在碰撞，需修复；不是实验正对照 |
| [fgf2](fgf2/target.json) | FGF2变体 | 1CVS A；129 aa | 7D12 / 2 Cys；未知 | 2982 | 原作者编号C69S/C87S；受体C接触位点；未保留FGFR/肝素硫酸信号复合物 |
| [epo](epo/target.json) | EPO变体 | 1EER A；166 aa | VHH2 / 2 Cys；未知 | 344 | N24K/N38K/N83K/P121N/P122S；非WT糖基化EPO；受体B接触位点 |
| [il15](il15/target.json) | IL15 | 2Z3Q C；117 aa | 7D12 / 2 Cys；未知 | 654 | 含原表达标签；使用连续C链，未选内部缺口的A链；受体D接触位点 |

前16项中，PD-L1/KN035 和 EGFR/7D12 保留对应抗原的实验VHH复合物。EGFR原晶体保留一对2.2746 Å的短原子接触（A49 ASP OD2—B30 ARG NH1），不把它当作初始化造成的碰撞或改写原实验坐标。前16项中其余输入是有公开结构来源的**无关支架**，摆放姿态仅用于可继续设计的初始输入，没有结合证据；agent可以更换序列、骨架和姿态。IL21起点没有CDR3—热点接触，明确留给探索处理，输入准备不冒充已完成结合设计。表中的“否”仅指不是该靶点已有的对应binder，**不表示实验阴性**；未知结合不能填成negative。表中的“已知binder”也不等于现有AF3筛选协议已被校准为实验结合判别器。

新增支架来源：7D12 = 4KRL B（122 aa / 2 Cys）；VHH2 = 5M2J D（115 aa / 2 Cys）；KN035 = 既有5JDS准备结构（127 aa / 4 Cys）。5M2J的标题与原论文 [DOI:10.3389/fimmu.2017.00867](https://doi.org/10.3389/fimmu.2017.00867) 确认为llama VHH2，但RCSB entity文字误称human Anti-(ED-B) scFV；该元数据矛盾明确保存在使用它的provenance中，不能据其推断对新抗原的结合。

每个新增目录保留 `antigen.fasta`、`target.pdb`、`seed-complex.pdb`、`target.json`、`provenance.json`、`target.a3m`、`msa-provenance.json`、实际ANARCII编号结果 `numbering/` 和原始 mmCIF `sources/`。provenance包含原chain/model、原label/auth序号到新A链的逐残基映射、热点接触依据、初始摆放、URL及SHA256。NMR只选已公开的model 1；首尾未解析残基可以作为明确缩短的构建体省略，内部缺口不直接删除后重新拼链。

从另一实验结构转移的热点是**按序列对应的受体接触残基**，并不保证NMR构象中的原子接触或结合能力相同。局部编号统一从1开始；不要将原PDB author编号直接用于工具。GM-CSF的热点单独标为暴露表面假设。

复现第一批12种输入准备（不运行预测或reward）：

```bash
assets/envs/biology/bin/python targets/_prep/prepare_panel.py
```

可在命令末尾附target名字，只重建指定输入。脚本保留已存在的冻结MSA，校验MSA hash和query；不会把target-MSA协议静默降成no-MSA。若从未提供MSA，会使用明确独立版本的no-MSA协议。原始12-query ColabFold批次保存于 [msa-panel-20261002.tar.gz](_msa/msa-panel-20261002.tar.gz) 与 [msa-panel-20261002.json](_msa/msa-panel-20261002.json)，各输入的MSA provenance记录对应query和原始archive hash。当前全部12个新增输入都已得到真实MSA。

第二批8项使用 [prepare_extension.py](_prep/prepare_extension.py)，仅准备尚未发布为validated的输入；它不会改写已发布的输入。真实8-query MSA原始返回保存于 [msa-extension-20261002.tar.gz](_msa/msa-extension-20261002.tar.gz) 和 [批次记录](_msa/msa-extension-20261002.json)。每项保存 `structural_evidence` 与 `measurement_evidence`，没有凭晶体结构编造亲和力/功能测量，也没有赋实验阳性或阴性标签。

CD38采用1YH3连续抗原与5F1K MU1053做243个相同残基Cα刚性对齐，RMSD为1.0970 Å；移植起点有6对小于2.3 Å的原子接触，最短1.1382 Å。它需要探索agent先诊断、重排或修正姿态，不能当成原实验复合物或成熟设计。vWF-A1的一对2.2871 Å短接触来自原晶体坐标，与移植引入的碰撞分开记录。HSA域裁截、CD38跨结构移植、三个无关支架的结合状态均为未知。

后续比较按抗原/构建体、直接实验复合物/裁域/移植/无关支架、支架类型/Cys数、晶体或NMR、位点来源、协议版本分层。候选数、完整评分数、全指标通过数分别计数；25个site和24种抗原不能替换这些分母。跨抗原仍沿用既有15项结构筛选规则，其阈值未逐靶点实验校准。
