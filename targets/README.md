# 抗原输入清单

当前 **206 种不同人源抗原、207 个 site**：2026-10-02 分两批新增 12 种和 8 种，2026-10-03 再新增 26 种，2026-10-12 为 BoltzGen 论文基准再加入 pmvk／rfk／idi2 三种（见 [验证记录](_validation/boltzgen-paper-validation-20261012.json)），2026-10-13 再加 hnmt／mzb1 两种（见 [第二批验证记录](_validation/boltzgen-paper-validation-2-20261013.json)）和 phhy 一种（见 [第三批验证记录](_validation/boltzgen-paper-validation-3-20261013.json)），2026-10-15 起按 wave 分 11 批扩增 **150 种**（wave-a 13／wave-b 11／wave-c 8／wave-d 16／wave-e 16／wave-f 16／wave-g 16／wave-h 16／wave-i 16／wave-j 16／wave-k 6；每批一条脚本、一个独立冻结 MSA 批、一份独立验证记录与说明，见下表），候选清单与分批方案见 [panel-expansion-plan-20261015](../tasks/sheets/panel-expansion-plan-20261015.md)。IL20 的两个受体位点不能当作两种抗原。site id 不都等于 `<target>-vhh-exploration`（il3、il4、il20 共 4 个例外），批量派发一律以各目录 `target.json` 为准，不要按名字猜。所有输入已经准备为当前工具支持的抗原 A / 单域抗体 B；没有拼接内部缺口（hnmt 的 unobserved 缺口保留为显式断裂）。选取的单链或独立域不代表完整生理装配体，省略的膜、糖链、伙伴和辅因子逐项记录，hnmt／mzb1 的种子 binder 只有论文的外部实测亲和力、没有实验复合物结构。CD40 的 binder 是人源单重链域 dAb，不能归为 camelid VHH。

[验证记录](_validation/panel-validation-20261002.json)包含 12 组真实 inspect / ANARCII 调用，以及全部 16 种抗原、17 个位点的独立序列、几何、热点、MSA 和来源哈希核对。[第二批验证记录](_validation/extension-validation-20261002.json)包含另 8 组实际编号/inspect调用及逐项 `validated` 状态；记录通过临时文件替换原子发布，供夜间队列读取。这里验证的是输入制备；准备脚本不运行AF3或reward，后续研究运行另存于runs。

新增 26 项分为 [表面受体/域 14 项](_notes/panel50-surface-notes-20261003.md) 和 [可溶蛋白/域 12 项](_notes/panel50-soluble-notes-20261003.md)，分别附完整来源表、构建体局限、缺失原子和替换原因。发布记录为 [surface](_validation/panel50-surface-validation-20261003.json) 与 [soluble](_validation/panel50-soluble-validation-20261003.json)；跨分支复核见 [input-audit.json](../runs/archive/studies/20261003-panel50-study/input-audit.json)。**validated 表示工具兼容、序列/编号/骨架/MSA和来源检查通过，不代表全原子完整、姿态合理或实验结合阳性。** 输入准备没有运行AF3/reward。

扩增 wave 与既有 56 抗原按 UniProt／同源／同一蛋白的不同 PDB 去重，并逐条核验 binder 真实接触（重原子 <4 Å 接触 ≥20 对才保留；多亚基装配体里 binder 其实结合别的亚基的一律剔除）。wave-a／wave-b 用的都是**该抗原已有实验单域抗体（VHH/dAb）复合物**的沉积 A/B 姿态（`seed_kind=experimental_cognate_single_domain_complex`）。计划里还有大量只有 Fab 复合物的抗原，将按既有无关支架约定（7D12／VHH2／KN035）制备并明确标注“无结合证据”，不宣称结合。批次脚本 `_prep/prepare_exta.py`／`_prep/prepare_extb.py` 沿用 wave 模板：`--msa` 只取/冻结本 wave 的 ColabFold target-only UniRef 批次（[a](_msa/msa-panel-exta-20261015.tar.gz)／[b](_msa/msa-panel-extb-20261015.tar.gz)），只准备尚未发布的 target，验证记录用临时文件原子发布。wave-b 的冻结批次含 15 条 query，其中 4 条（il2rb／tgfb2／ddr2／icoslg）因沉积 binder 有内部缺口或不是 VHH 而未制备，原因逐条写在 wave-b 说明里；归档按 sha256 固定，未改写。

2026-10-16 起扩增批次改为**每 wave 一条脚本 + 一个冻结 MSA 批 + 一份验证记录**，脚本模板统一为「entries 带 `binder` 键＝该抗原真实实验单域抗体（VHH/dAb）复合物，A/B 用沉积姿态；否则＝只有抗体（Fab/Fv）表位的抗原，B 链用既有无关支架（7D12＝4KRL B／VHH2＝5M2J D）几何摆在实验界面上，不宣称结合」。每条 `target.json` 的 `input_provenance.hotspot_basis` 明确写出位点依据：`experimental_cognate_single_domain_complex`／`experimental_antibody_complex`／`experimental_partner_interface_not_antibody_epitope`（最后一类是复合物里接触抗原的伙伴**不是抗体**，如实标注不是抗体表位，例如 NCF2–CYBB、CX3CL1–US78/US28、CD79b–BCR 内 IgM Fab）。wave-c 8 条全是真实单域复合物；wave-d 16 条中有 2 条（crp＝9JO7 HCAb4、nectin4＝9UCL N4 纳米抗体，C 端三聚化尾按 ANARCII 可编号边界裁掉）是真实单域复合物，其余 14 条用无关支架；wave-e／f／g／i／k（各 16／16／16／16／6 条）全部用无关支架；wave-h 16 条中 2 条（cftr-nbd1＝6GKD D12、pcsk9＝7ANQ P1.40）是真实单域复合物，其余 14 条用无关支架；wave-j 16 条中 1 条（gak＝5Y7Z llama 纳米抗体）是真实单域复合物，其余 15 条用无关支架。150 条合计：**37 条真实单域抗体（VHH/dAb）复合物**（沉积姿态）、**108 条实验抗体（Fab/Fv）表位的无关支架摆放**、**5 条非抗体实验界面**（ncf2–CYBB、cx3cl1–US28、cd79b–BCR 内 IgM、il17rc–anti-APP-tag 结晶伴侣 Fab、fshb–FSH α/β 亚基界面，如实标注不是抗体表位）。批次表见下，逐条来源与局限见各 wave 说明。

扩增过程中有 5 个候选在真实身份／构建体复核后**撤下**并由真实单域抗体复合物**补位**（撤下原因逐条写在对应 wave 说明的“未制备/处置说明”表里）：`jun`（8SOS 的 A 链实为 CD1d，与 wave-b 的 `cd1d` 同蛋白重复）→ `plau`（5HGG）；`kras`（9I5E 的 A 链是 KRAS–工程化卷曲螺旋融合体，沉积纳米抗体 Nb26 的接触残基全部落在融合模块上）→ `ptch1`（6RTW）；`pdpn`（7CQC 的 A 链是细菌 S2P 的 PDZ 串联域 + 插入的 podoplanin PA14 肽标签，Fab 接触的是插入标签）→ `cftr-nbd1`（6GKD）；`acvr1b`（7MRZ 的抗原链是 ACVR2B–ACVR1B 融合胞外域、沉积 Fab 是 anti-ActRIIB，命中的其实是已有的 `acvr2b`）→ `pcsk9`（7ANQ）；`astl`（7ST8 只有 SAS1B 的 15 aa 短肽，该查询在 ColabFold UniRef 无任何同源序列，无法冻结合法 MSA）→ `gak`（5Y7Z）。因此 wave-a／c／h／j 的 MSA 批**整体重新冻结**（每批仍是一个批次一个归档），被替换的旧批次保存在 `_msa/*.superseded-20261016` 作为审计证据；已发布条目的 A3M 内容逐条比对**字节不变**，仅其 `msa-provenance.json` 的批次容器指针按新归档更新，并在 `refresh_history` 里留痕（旧归档 hash／旧 ticket／旧时间）。

另有一处**记录字段更正**：wave-d–k 的脚本把 `binder_residues_trimmed_off` 从错误的一端计算，`nectin4`（wave-d）与 `cftr-nbd1`（wave-h）两条因此记错，已更正为实际裁掉的 C 端残基（脚本同步修正）；**只改这一记录字段**，制备的 seed 序列／`target.json`／结构与 MSA 均未变动，说明写在两份 `provenance.json` 的 `binder_residues_trimmed_off_note` 与对应 wave 说明里。

| wave | 日期 | 条数 | 位点依据 | 脚本 | 验证记录 | 说明 |
|---|---|---:|---|---|---|---|
| a | 2026-10-15 | 13 | 真实单域抗体复合物 | `_prep/prepare_exta.py` | [记录](_validation/panel-exta-validation-20261015.json) | [说明](_notes/panel-exta-notes-20261015.md) |
| b | 2026-10-15 | 11 | 真实单域抗体复合物 | `_prep/prepare_extb.py` | [记录](_validation/panel-extb-validation-20261015.json) | [说明](_notes/panel-extb-notes-20261015.md) |
| c | 2026-10-16 | 8 | 真实单域抗体复合物 | `_prep/prepare_extc.py` | [记录](_validation/panel-extc-validation-20261016.json) | [说明](_notes/panel-extc-notes-20261016.md) |
| d | 2026-10-16 | 16 | 2 真实单域复合物 + 14 抗体表位／无关支架 | `_prep/prepare_extd.py` | [记录](_validation/panel-extd-validation-20261016.json) | [说明](_notes/panel-extd-notes-20261016.md) |
| e | 2026-10-16 | 16 | 抗体表位／无关支架 | `_prep/prepare_exte.py` | [记录](_validation/panel-exte-validation-20261016.json) | [说明](_notes/panel-exte-notes-20261016.md) |
| f | 2026-10-16 | 16 | 抗体表位／无关支架 | `_prep/prepare_extf.py` | [记录](_validation/panel-extf-validation-20261016.json) | [说明](_notes/panel-extf-notes-20261016.md) |
| g | 2026-10-16 | 16 | 抗体表位／无关支架 | `_prep/prepare_extg.py` | [记录](_validation/panel-extg-validation-20261016.json) | [说明](_notes/panel-extg-notes-20261016.md) |
| h | 2026-10-16 | 16 | 2 真实单域复合物 + 14 抗体表位／无关支架 | `_prep/prepare_exth.py` | [记录](_validation/panel-exth-validation-20261016.json) | [说明](_notes/panel-exth-notes-20261016.md) |
| i | 2026-10-16 | 16 | 抗体表位／无关支架 | `_prep/prepare_exti.py` | [记录](_validation/panel-exti-validation-20261016.json) | [说明](_notes/panel-exti-notes-20261016.md) |
| j | 2026-10-16 | 16 | 1 真实单域复合物 + 15 抗体表位／无关支架 | `_prep/prepare_extj.py` | [记录](_validation/panel-extj-validation-20261016.json) | [说明](_notes/panel-extj-notes-20261016.md) |
| k | 2026-10-16 | 6 | 抗体表位／无关支架 | `_prep/prepare_extk.py` | [记录](_validation/panel-extk-validation-20261016.json) | [说明](_notes/panel-extk-notes-20261016.md) |

`--target` 使用目录名；完整 site id、固定构建体、序列、协议和热点位于各自 `target.json`。全部 206 种均使用各自冻结的真实 target-only UniRef MSA；没有 binder MSA、配对 MSA或模板。MSA行数含query，只表示alignment规模。下表保留前24种输入，新增26种的逐项表见上述分支说明。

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

后续比较按抗原/构建体、直接实验复合物/裁域/移植/无关支架、支架类型/Cys数、晶体或NMR、位点来源、协议版本分层。候选数、完整评分数、全指标通过数分别计数；206 种抗原和 207 个 site 不能替换这些分母。跨抗原仍沿用既有15项结构筛选规则，其阈值未逐靶点实验校准。
