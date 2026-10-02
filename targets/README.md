# 抗原输入清单

当前 **16 种不同人源抗原、17 个 site**；其中 12 种于 2026-10-02 新增。IL20 的两个受体位点不能当作两种抗原。所有输入已经准备为当前工具支持的抗原 A / 单域抗体 B；新增输入没有拼接内部断裂残基，也没有为了数量拆开生理必需的二/三聚体。

[验证记录](panel-validation-20261002.json)包含 12 组真实 inspect / ANARCII 调用，以及全部 16 种抗原、17 个位点的独立序列、几何、热点、MSA 和来源哈希核对。这里验证输入制备，尚未为新增目标运行 AF3 或 reward。

`--target` 使用下表目录名；完整 site id、固定构建体、序列、协议和热点位于各自 `target.json`。所有16种均使用各自冻结的真实 target-only UniRef MSA；没有 binder MSA、配对 MSA或模板。MSA行数含query，只表示alignment规模。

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

只有 PD-L1/KN035 和 EGFR/7D12 保留对应抗原的实验VHH复合物。EGFR原晶体保留一对2.2746 Å的短原子接触（A49 ASP OD2—B30 ARG NH1），不把它当作初始化造成的碰撞或改写原实验坐标。其余是有公开结构来源的**无关支架**，摆放姿态仅用于可继续设计的初始输入，没有结合证据；agent可以更换序列、骨架和姿态。IL21起点没有CDR3—热点接触，明确留给探索处理，输入准备不冒充已完成结合设计。表中的“已知binder”也不等于现有AF3筛选协议已被校准为实验结合判别器。

新增支架来源：7D12 = 4KRL B（122 aa / 2 Cys）；VHH2 = 5M2J D（115 aa / 2 Cys）；KN035 = 既有5JDS准备结构（127 aa / 4 Cys）。5M2J的标题与原论文 [DOI:10.3389/fimmu.2017.00867](https://doi.org/10.3389/fimmu.2017.00867) 确认为llama VHH2，但RCSB entity文字误称human Anti-(ED-B) scFV；该元数据矛盾明确保存在使用它的provenance中，不能据其推断对新抗原的结合。

每个新增目录保留 `antigen.fasta`、`target.pdb`、`seed-complex.pdb`、`target.json`、`provenance.json`、`target.a3m`、`msa-provenance.json`、实际ANARCII编号结果 `numbering/` 和原始 mmCIF `sources/`。provenance包含原chain/model、原label/auth序号到新A链的逐残基映射、热点接触依据、初始摆放、URL及SHA256。NMR只选已公开的model 1；首尾未解析残基可以作为明确缩短的构建体省略，内部缺口不直接删除后重新拼链。

从另一实验结构转移的热点是**按序列对应的受体接触残基**，并不保证NMR构象中的原子接触或结合能力相同。局部编号统一从1开始；不要将原PDB author编号直接用于工具。GM-CSF的热点单独标为暴露表面假设。

复现本次12种输入准备（不运行预测或reward）：

```bash
assets/envs/biology/bin/python targets/prepare_panel.py
```

可在命令末尾附target名字，只重建指定输入。脚本保留已存在的冻结MSA，校验MSA hash和query；不会把target-MSA协议静默降成no-MSA。若从未提供MSA，会使用明确独立版本的no-MSA协议。原始12-query ColabFold批次保存于 [msa-panel-20261002.tar.gz](msa-panel-20261002.tar.gz) 与 [msa-panel-20261002.json](msa-panel-20261002.json)，各输入的MSA provenance记录对应query和原始archive hash。当前全部12个新增输入都已得到真实MSA。

后续比较按抗原/构建体、实验复合物或无关支架、支架类型/Cys数、晶体或NMR、位点来源、协议版本分层。候选数、完整评分数、全指标通过数分别计数；17个site和16种抗原不能替换这些分母。跨抗原仍沿用既有15项结构筛选规则，其阈值未逐靶点实验校准。
