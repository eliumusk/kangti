# 50抗原面板：可溶蛋白/独立域输入分支（2026-10-03）

已发布12种新的人源抗原、12个site，状态与三个启动必需哈希见 [panel50-soluble-validation-20261003.json](_validation/panel50-soluble-validation-20261003.json)。11项保留来源晶体的对应抗原/VHH蛋白原子对，CFL1为跨结构移植起点。没有运行AF3或reward，没有分配任何实验阳性、阴性、亲和力或功能成功标签。

**这里的validated只表示当前工具可解析、序列一致、骨架连续、单域ANARCII编号及冻结MSA校验通过；不代表物理合理、全重原子完整、完整生理装配体或实验正对照。** 三项有未解析侧链原子；CFL1移植姿态有严重碰撞。这些局限不是制备时补坐标或删除内部缺口所掩盖的，也不应直接纳入未经修复的全原子参考评分。

| target / site前缀 | 来源抗原链；对应VHH链 | 抗原/binder长度 | MSA行数含query | 构建体与局限 | 缺失重原子 A/B |
|---|---|---:|---:|---|---:|
| lyz | 1OP9 B；A/HL6 | 130/121 | 3797 | 人成熟LYZ，UniProt P61626 19–148；来源蛋白对 | 0/0 |
| cep164-ntd | 7O0S B；A/36Z | 103/117 | 6790 | Q9UPV0 2–104；独立N端域；原晶体短接触见下 | 0/0 |
| fxn | 9HO4 A；C/6B1 | 114/122 | 2553 | Q16595 93–206；成熟frataxin部分构建体；非铁硫装配体系 | 0/0 |
| mphosph8-cd | 9H77 C；A/3A02 | 59/118 | 6424 | Q99549 57–115；独立MPP8 chromodomain；非完整HUSH复合物 | 35/12 |
| arc-nl | 8QF4 A；E/H11 | 67/126 | 3351 | Q7LC44 211–277；独立ARC N-lobe；非全长/双叶CTD/衣壳 | 0/0 |
| cfh | 7WKI A；B/anti-CFH VHH | 127/132 | 6234 | P08603 1105–1231，C端CCP19–20；非20-CCP全长factor H | 0/0 |
| isg15 | 9NN9 A；B | 153/120 | 2399 | P05161 3–155，**C78S**；保留两个ubiquitin-like域 | 0/0 |
| cdkn2a | 7OZT BBB；AAA/NB09 | 125/122 | 4429 | P42771 10–134，选中序列为WT；不套用论文整体癌变体救援结论 | 0/0 |
| cd9-ec2 | 6Z1V A；B/4E8 | 80/123 | 1557 | GS表达残基＋P21926 114–191；来源已单独结晶的EC2域；非膜上CD9 | 12/10 |
| gsn | 6H1F B；A/Nb11 | 102/126 | 5244 | P06396 184–285，**D214N=作者D187N**；独立第二域，源结构无Ca | 0/6 |
| cfl1 | 1Q8G A；9H1F B/Sybody B12移植 | 166/114 | 3727 | P23528 1–166，NMR model1；**移植构建体结合未知，需修复姿态** | 0/0 |
| il4ra | 8K4Q A；B/HuNb103 | 198/118 | 1120 | 源Q53EP8 28–225；两胞外子域；省略源糖链、另一蛋白对与膜/信号伙伴 | 0/0 |

各site完整id均为`<target>-vhh-exploration`。全部target-only UniRef MSA来自一次真实12-query ColabFold批次，原始tar包、ticket和查询序列冻结在 [msa-panel50-soluble-20261003.json](_msa/msa-panel50-soluble-20261003.json) 与相邻 `.tar.gz`。数据库实时版本未公开，因而用原始返回及逐文件SHA256固定本次证据。没有binder/paired MSA或预测模板。

## 必须保留的解释边界

- **缺侧链**：`mphosph8-cd`、`cd9-ec2`、`gsn`的缺失原子逐残基列在provenance的`heavy_atom_completeness`；`ready_as_unmodified_full_atom_scoring_reference=false`。制备没有补原子。探索agent应另存修复、独立检查后才能把修复模型作为全原子设计输入，原始seed不可覆盖。未修复seed的sc_rmsd与完整参考模型结果不能混同。
- **CFL1姿态**：9H1F抗原存在内部缺口，所以选完整1Q8G NMR构建体，并按共同相同残基Cα转移同源目标的Sybody B12。Cα RMSD为2.18237 Å；未变换/移植来源原子以外的内容。所得起点有22对跨链重原子距离<2.3 Å，最短0.2491 Å。它是需要重新对接/局部重排的探索输入，**不能算实验正对照或现成可行设计**。完整重原子并不等于姿态合理。
- **CEP164短接触**：来源晶体自身保留一对约2.2129 Å短接触，准备后PDB精度下约2.2126 Å，为新编号A1主链N—B53 ASP OD1。其他原始蛋白对没有<2.3 Å跨链重原子接触。短接触仅作诊断，非新增评分门槛。
- **IL4RA装配体**：8K4Q提交的biological assembly是两抗原/两VHH的四聚体。这里取A/B蛋白对，来源没有跨蛋白链二硫键；省略其余蛋白对与糖链，因此不重现整套装配体、糖基化或潜在avidity，不能据此推断功能抑制。
- **GSN**：明确选择无沉积Ca离子的D187N第二域6H1F，不把4S10的含Ca WT相关背景静默降为apo。6H1F的硫氰酸根为结晶组分，已省略并记录。这里没有重现Ca依赖actin-severing功能。
- **来源证据与实验标签**：晶体中的对应蛋白相互作用支持来源特定构建体/条件的结构关系。末端未解析残基、省略糖链/结晶物/装配伙伴、显式单域标签裁截及跨构象移植均有记录；没有将结构证据自动转换成精确制备构建体的实验binding二分类标签。

## 单域、来源与坐标记录

每项目录保留来源mmCIF、RCSB entry/polymer entity JSON、UniProt JSON、原始已观察binder序列的ANARCII结果。`provenance.json`包含source model、label/auth到新局部编号映射、UniProt逐残基对应/变体、source citation/assembly/covalent metadata、初始热点依据、所有来源哈希和坐标变换。

FXN的6B1删去原始观察链尾部6个非编号标签残基；ARC-H11删去观察链首部1个非编号Ser；GSN-Nb11删去观察链末端1个非编号Leu。边界由真实ANARCII结果确定，并以显式source label范围固定。裁截后又实际调用现有`number`工具，12个提交binder都被单个IMGT H域完整覆盖，没有拼接内部缺口或补造序列。所有selected altloc先转换为普通Atom，再整体变换，避免仅移动一个alternate conformer。

12项都实际通过`load_context`、`inspect`、`number`、`validate_design`与`prediction_input`。后两者校验的是坐标序列与MSA，而不是全原子完整性/生物合理性，因此另做了显式重原子清单诊断。发布后独立逐个验证target.json/seed/MSA及每个source文件哈希，全部一致；还将源原子（CFL1应用记录的刚性变换）逐个与最终PDB核对，没有无意增加或丢失所选原子，最大坐标舍入差0.000501 Å，符合PDB三位小数精度。

## 未采用候选

- KRAS/RHOA/RAB6A初始池涉及核苷酸/活化态，部分命中并非目标或非人源，不为凑数省略决定构象的条件。
- PCSK9 7ANQ抗原、MAGEB1 6R7T抗原、TRIB2 7UPM VHH存在内部坐标缺口；不删除缺口后拼链。多个PAI-1/VHH候选也有内部缺口，未纳入。
- β2M 2X89的源biological assemblies将截短抗原列为二聚体、VHH列为单独单体；虽然晶体存在接触，其关系不适合直接登记为明确单链cognate对，改用6Z1V中已单独结晶的CD9 EC2域。没有发布b2m输入。

复现准备：`assets/envs/biology/bin/python targets/_prep/prepare_panel50_soluble.py`。脚本默认不改写已经发布的输入；`--msa`只用于取得/解析这次固定查询批次。运行研究另存runs，输入准备不包含预测或reward计算。
