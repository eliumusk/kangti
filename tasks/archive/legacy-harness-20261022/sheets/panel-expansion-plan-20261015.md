# 抗原面板扩增：候选清单与分批方案（v5 最终，含真实接触核验与交付记录）

日期：2026-10-15。目标：不动现有 56 抗原 / 57 位点，新增 **150** 个合法抗原 target。
状态：**v5，已交付（2026-10-16）**。11 个 wave 全部制备并原子发布验证记录：wave-a 13、wave-b 11、wave-c 8、wave-d 16、
wave-e 16、wave-f 16、wave-g 16、wave-h 16、wave-i 16、wave-j 16、wave-k 6，合计 **150 条**；面板从 56 抗原 / 57 位点增至
**206 抗原 / 207 位点**（`python3 -c "import sys;sys.path.insert(0,'src');import fleet;print(len(fleet.panel('.')))"` = 207 site）。
现有旧 target 未改动（唯一例外是两条 `provenance.json` 的**记录字段更正**，见下）。制备不跑 GPU/AF3/reward。

**交付期新增的处置（相对 v4 计划）**：5 个候选在真实身份／构建体复核后撤下，由真实单域抗体复合物补位——
`jun`（8SOS 的 A 链实为 CD1d，与 wave-b 的 `cd1d` 同蛋白重复）→ `plau`（5HGG，uPA 催化域 + llama VHH Nb4）；
`kras`（9I5E 的 A 链是 KRAS–工程化卷曲螺旋融合体，沉积纳米抗体 Nb26 的接触残基全部落在融合模块上、与 KRAS 本体零接触）→ `ptch1`（6RTW，PTCH1 胞外域 + NB64）；
`pdpn`（7CQC 的 A 链是细菌 S2P 的 PDZ 串联域 + 插入的 podoplanin PA14 肽标签，NZ-1 Fab 接触的是插入标签）→ `cftr-nbd1`（6GKD，NBD1 + D12）；
`acvr1b`（7MRZ 的抗原链是 ACVR2B–ACVR1B 融合胞外域、沉积 Fab 是 anti-ActRIIB，命中的其实是已有的 `acvr2b`）→ `pcsk9`（7ANQ，C 端域 + P1.40）；
`astl`（7ST8 只有 SAS1B 的 15 aa 短肽，该查询在 ColabFold UniRef 无任何同源序列，`prediction_input` 会拒绝 query-only MSA）→ `gak`（5Y7Z，GAK 激酶域 + llama 纳米抗体）。
撤下/补位后 wave-a／c／h／j 的 MSA 批**整体重新冻结**，旧批留在 `_msa/*.superseded-20261016`；已发布条目的 A3M 内容逐条比对字节不变，只更新 `msa-provenance.json` 的批次容器指针并记入 `refresh_history`。
另：`icam1`（2OZ4）在无关支架摆放上把声明位点从自动选出的 182/190/208 换成同一实验界面上同样真实的 189/190/208（原三元组下刚性支架有 48 对 <2.3 Å 冲突），逐条记录在 `provenance.json` 的 `hotspot_selection`。
另：wave-d–k 脚本把 `binder_residues_trimmed_off` 从错误的一端计算，`nectin4`（wave-d）与 `cftr-nbd1`（wave-h）两条记录已更正为实际裁掉的 C 端残基，脚本同步修正；只改记录字段，制备输入未变。

**执行中对每一条重做了伙伴链归属复核**（用真实重原子接触重判每条 T2 的"抗体伙伴"是否真的是抗体），
修正 5 处并如实记录：`crp`（9JO7 伙伴是单域 HCAb4，不是 Fab）与 `nectin4`（9UCL 伙伴是 N4 纳米抗体，以三聚化 Trimbody 形式沉积，
只留 ANARCII 可编号的 125 残基单域）**升格为真实单域复合物**；`itgb8` 把界面参考链从整合素 αV 换成真正的 130H2 Fab（H/L）；
`ncf2`（伙伴是 CYBB 膜亚基）、`cx3cl1`（伙伴是 HCMV 受体 US28）、`cd79b`（伙伴是 BCR 内 IgM Fab，轻链不接触抗原）
三条**接触界面不是抗体表位**，`hotspot_basis=experimental_partner_interface_not_antibody_epitope` 如实标注，不冒充表位。

## 一、方法（可复核）

- 源：RCSB Search/GraphQL + UniProt REST。检索 `nanobody/VHH/sdAb ∧ 人源`（2,770）与 `Fab ∧ 人源`（3,339）。
- 判读 + 去重：排除多跨膜、与现有 61 抗原 UniProt 重复、非人源、病毒、抗 kappa/轻链错判、融合/肽段、<55 aa 与 >600 aa 无可切域者；HLA 等位与同基因重复封顶。
- **逐条真实接触核验**（v2 新增）：下载 278 个源 mmCIF，用 RCSB 权威 entity→chain 映射取抗原链与 binder 链，计算重原子距离，要求 binder 与目标抗原 <4 Å 重原子接触 ≥20 对；单域 binder（95–175 aa）为 Tier 1，Fab 为 Tier 2，否则剔除。
- 结果：自动候选 150 → 核验后 40 个 Tier 1 + 130 个 Tier 2，去重后取 150（40 + 110）；随后 wave-a 交出 13、wave-b 交出 11，缺的位子按核验过的 Tier 2 备选补。**核验剔除了 14 个 binder 其实不结合该抗原的项**（如 7NVM 的 Nb18 实际结合 TRiC 而非 actin、7FIG 的 Nb35 结合受体而非 CGB3、8XFS 的 Nb52 结合 RSPO2 而非 ZNRF3）。
- 备选复核（v3）：Tier 1 已**无剩余合格备选**。余下的 T1 候选逐一重算接触后全部不达标（7JHG 0 对、7NVM 0、8EQB 4、7FIG 0、8XFS 0、9ZZ6 8、9OT6 0、9DET 0）。T2 备选经复核通过 9 个（接触 22–66 对），本计划用掉 6 个（wave-j 2 个 + wave-k 4 个），余 3 个。

## 二、分层

| 层 | 含义 | 初始姿态/seed | 数量 |
|---|---|---|---:|
| Tier 1 | 该抗原已有实验单域抗体（VHH/dAb）复合物，且核验真实接触 | 真实 A/B 复合物姿态；hotspot=真实接触残基 | 40 |
| Tier 2 | 该抗原已有实验 Fab 复合物，且核验真实接触 | 无关支架（7D12/VHH2/KN035）轮转；hotspot=Fab 接触残基按序列转移 | 110 |

诚实说明：人源**单域抗体**复合物（Tier 1）经核验只有 40 个独特抗原；再挖也只得到同蛋白的不同 PDB。其中 wave-a 换下 2 个（syt1/smad4）、wave-b 换下 4 个（il2rb/tgfb2/ddr2 的沉积 binder 有内部缺口，icoslg 的 binder 是 VNAR），**Tier 1 已无合格备选**，缺的位子全部由 Tier 2 备选补。

**实际交付构成（按各条 `seed_kind`／`hotspot_basis` 统计）**：**37 条真实单域抗体（VHH/dAb）复合物**（wave-a 13／b 11／c 8／d 2／h 2／j 1，沉积 A/B 姿态）＋ **113 条无关支架摆放**，其中 **108 条**位点依据是该靶点实验抗体（Fab/Fv）接触残基（`experimental_antibody_complex`），另有 **5 条**接触界面其实不是抗体表位（`experimental_partner_interface_not_antibody_epitope`：ncf2–CYBB、cx3cl1–US28、cd79b–BCR 内 IgM、il17rc–anti-APP-tag 结晶伴侣 Fab、fshb–FSH α/β 亚基界面），如实标注、不冒充表位。

## 三、分批

一批（delivery batch）= 45–50 个；一个 wave 名义 15 个，实际交付 wave-a 13、wave-b 11、wave-c 8、wave-d 16、wave-e–j 各 16、wave-k 6，各带独立 ColabFold target-only UniRef MSA 批次与独立原子发布 `_validation`。150 合计：13 + 11 + 8 + 16×7 + 6 = **150**。

| 批 | wave | 制备脚本 | 验证记录 | 说明 | 条目 |
|---|---|---|---|---|---:|
| batch-1 | wave-a | `targets/_prep/prepare_exta.py` | `targets/_validation/panel-exta-validation-20261015.json` | `targets/_notes/panel-exta-notes-20261015.md` | **13**（已交付） |
| batch-1 | wave-b | `targets/_prep/prepare_extb.py` | `targets/_validation/panel-extb-validation-20261015.json` | `targets/_notes/panel-extb-notes-20261015.md` | **11**（已交付；4 条候选构建体不可用） |
| batch-1 | wave-c | `targets/_prep/prepare_extc.py` | `targets/_validation/panel-extc-validation-20261016.json` | `targets/_notes/panel-extc-notes-20261016.md` | **8**（已交付；全部真实单域复合物） |
| batch-2 | wave-d | `targets/_prep/prepare_extd.py` | `targets/_validation/panel-extd-validation-20261016.json` | `targets/_notes/panel-extd-notes-20261016.md` | **16**（已交付；2 真实单域复合物 + 14 抗体表位／无关支架） |
| batch-2 | wave-e | `targets/_prep/prepare_exte.py` | `targets/_validation/panel-exte-validation-20261016.json` | `targets/_notes/panel-exte-notes-20261016.md` | 16 |
| batch-2 | wave-f | `targets/_prep/prepare_extf.py` | `targets/_validation/panel-extf-validation-20261016.json` | `targets/_notes/panel-extf-notes-20261016.md` | 16 |
| batch-2 | wave-g | `targets/_prep/prepare_extg.py` | `targets/_validation/panel-extg-validation-20261016.json` | `targets/_notes/panel-extg-notes-20261016.md` | 16 |
| batch-3 | wave-h | `targets/_prep/prepare_exth.py` | `targets/_validation/panel-exth-validation-20261016.json` | `targets/_notes/panel-exth-notes-20261016.md` | 16 |
| batch-3 | wave-i | `targets/_prep/prepare_exti.py` | `targets/_validation/panel-exti-validation-20261016.json` | `targets/_notes/panel-exti-notes-20261016.md` | 16 |
| batch-3 | wave-j | `targets/_prep/prepare_extj.py` | `targets/_validation/panel-extj-validation-20261016.json` | `targets/_notes/panel-extj-notes-20261016.md` | 16 |
| batch-3 | wave-k | `targets/_prep/prepare_extk.py` | `targets/_validation/panel-extk-validation-20261016.json` | `targets/_notes/panel-extk-notes-20261016.md` | 6 |

合计 13 + 11 + 8 + 16 + 16×6 + 6 = **150**。每个 wave 一条脚本、一批独立冻结 MSA（`_msa/msa-panel-ext<w>-20261016.*`）、一份原子发布验证记录；
脚本模板对带 `binder` 键的条目走真实复合物分支（沉积 A/B 姿态），其余走无关支架分支（`place()` 几何摆放 + Fab 接触残基转移 hotspot）。

### wave-d–k 分组（T2，含逐条处置）

| wave | 条目 |
|---|---|
| d | mica ifna2 bmpr1a tpsab1 **nectin4** st14 **crp** htra1 il2ra klrk1 ngf erbb3 tapbp fgfr2 il9 hla-dqb1 |
| e | fgfr4 ca12 itgal **ncf2** klk5 cxcl8 tgfb3 cd3e lamp1 **itgb8** mstn il7r jag1 met il5 f7 |
| f | cd40lg lep sirpa hpn il17f bak1 cfd mpig6b lepr cdh6 il13ra1 thpo tek **cx3cl1** f10 cxcl13 |
| g | tnfrsf10b fgfr3 il1rl2 tgfb1 chi3l1 cxcl12 **cd79b** tfpi f3 mcam hla-e hla-cw il3ra mcl1 apol1 il6r |
| h | hars1 tslp fas tnfrsf8 il17rc icam1 igf2 acvr1b pdpn cd22 rbp4 cdh3 asgr1 icos qsox1 bax |
| i | btn2a1 **pthlh** ncr1 arg2 asgr2 arrb1 fcgrt acvr2b cd27 grem1 ereg stub1 cd33 kdr cdca8 azgp1 |
| j | btla il36rn hla-b usp30 bsg cntfr adam10 vegfa cdh1 hla-g **astl** cd19 epha2 ntrk2 cxcl2 insr |
| k | ddr1 anxa1 angpt2 **iglon5** serpina1 **fshb** |

加粗＝需要特别说明的条目：`crp`／`nectin4` 真实单域复合物；`ncf2`／`cx3cl1`／`cd79b` 界面参考不是抗体；
`itgb8` 伙伴链改用 Fab H/L；`pthlh`（18 aa）／`astl`（15 aa）抗原链只是沉积观测到的短肽段，构建体极短；
`iglon5`（20 对）／`fshb`（22 对）接触对数刚过 ≥20 阈值，位点较薄。各条限制逐条写在对应 wave 说明里。

`pthlh`／`astl` 两条虽然过接触阈值（95／72 对），但抗原 A 链只有 18／15 个观测残基（其余未建模），
位点意义接近线性肽；保留但明确标注。T2 里没有出现"抗体其实结合别的亚基"的条目（逐条用选定拷贝重算过）。

## 四、候选清单（150，已逐条核验真实接触）

> **本节是执行前的候选清单，不是交付清单。** 各 wave 小节标题里的“15 项”等是当时的计划条数；**实际交付条数与逐条来源、构建体局限、撤下/补位原因**以第三节的批表、`targets/_validation/panel-ext*-validation-*.json` 与 `targets/_notes/panel-ext*-notes-*.md` 为准（a 13／b 11／c 8／d–j 各 16／k 6）。

字段：目录 id / 抗原 / 基因 / UniProt / tm / 层 / 源 PDB / 抗原链(观测残基) / binder 实体 / binder 链(每链残基) / 接触原子对数。

### wave-a（batch-1，实际 13 项，已交付）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `tnf` | Tumor necrosis factor | TNF | P01375 | 1 | 1 | 5M2M | ['A'](150) | F | 132 |
| `il23r` | Interleukin-23 receptor | IL23R | Q5VWK5 | 1 | 1 | 9MFG | ['A'](284) | G | 175 |
| `clc` | Galectin-10 | CLC | Q05315 | 0 | 1 | 9UBR | ['M'](140) | G | 73 |
| `rhob` | Rho-related GTP-binding protein RhoB | RHOB | P62745 | 0 | 1 | 6SGE | ['A'](178) | D | 127 |
| `il12b` | Interleukin-12 subunit beta | IL12B | P29460 | 0 | 1 | 4GRW | ['B'](293) | H | 115 |
| `gp6` | Platelet glycoprotein VI | GP6 | Q9HCN6 | 1 | 1 | 7NMU | ['AAA'](174) | CCC | 131 |
| `tmprss2` | Transmembrane protease serine 2 | TMPRSS2 | O15393 | 1 | 1 | 9JD0 | ['C'](238) | E | 129 |
| `itgam` | Integrin alpha-M | ITGAM | P11215 | 1 | 1 | 9GMU | ['A'](184) | D | 123 |
| `c1qb` | Complement C1q subcomponent subunit B | C1QB | P02746 | 0 | 1 | 6Z6V | ['B'](133) | G | 118 |
| `jun` | Transcription factor Jun | JUN | P05412 | 0 | 1 | 8SOS | ['A'](271) | D | 121 |
| `tcn2` | Transcobalamin-2 | TCN2 | P20062 | 0 | 1 | 7QBE | ['A'](394) | E | 120 |
| `tor1aip1` | Torsin-1A-interacting protein 1 | TOR1AIP1 | Q5JTV8 | 1 | 1 | 4TVS | ['A'](224) | a | 101 |
| `cdk7` | Cyclin-dependent kinase 7 | CDK7 | P50613 | 0 | 1 | 8PYR | ['A'](264) | D | 114 |

（上表为实际交付的 13 条。原清单里的 `syt1`（8B8I，抗原链只有 17 aa 的碎片）与 `smad4`（9QE6，binder 含内部缺口）制备时构建体不可用，已换下；Tier 1 无合格备选，缺的 2 个位子由 Tier 2 备选补入 wave-j。）

### wave-b（batch-1，实际 11 项，已交付）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `tnfrsf1b` | Tumor necrosis factor receptor superfami | TNFRSF1B | P20333 | 1 | 1 | 9LQI | ['C'](169) | A(120) | 100 |
| `cpb2` | Carboxypeptidase B2 | CPB2 | Q96IY4 | 0 | 1 | 5HVH | ['A'](401) | C(118) | 210 |
| `mr1` | Major histocompatibility complex class I | MR1 | Q95460 | 1 | 1 | 45AR | ['A'](259) | C(121) | 193 |
| ~~`il2rb`~~ | Interleukin-2 receptor subunit beta | IL2RB | P14784 | 1 | 1 | 7S2S | — | — | 未制备 |
| `nup35` | Nucleoporin NUP35 | NUP35 | Q8NFH5 | 0 | 1 | 8OZB | ['E'](76) | C(117) | 186 |
| `dcx` | Neuronal migration protein doublecortin | DCX | O43602 | 0 | 1 | 5IP4 | ['D'](80) | B(110) | 94 |
| `serpine1` | Plasminogen activator inhibitor 1 | SERPINE1 | P05121 | 0 | 1 | 6ZRV | ['A'](371) | B(123) | 174 |
| ~~`tgfb2`~~ | Transforming growth factor beta-2 propro | TGFB2 | P61812 | 0 | 1 | 8FXV | — | — | 未制备 |
| `mageb1` | Melanoma-associated antigen B1 | MAGEB1 | P43366 | 0 | 1 | 6R7T | ['B'](180) | A(123→120) | 166 |
| `pcolce` | Procollagen C-endopeptidase enhancer 1 | PCOLCE | Q15113 | 0 | 1 | 9EN2 | ['A'](241) | B(121) | 139 |
| `cd8a` | T-cell surface glycoprotein CD8 alpha ch | CD8A | P01732 | 1 | 1 | 8EW6 | ['W'](107) | V(123) | 135 |
| `cd1d` | Antigen-presenting glycoprotein CD1d | CD1D | P15813 | 1 | 1 | 6V7Y | ['A'](270) | F(126) | 133 |
| ~~`ddr2`~~ | Discoidin domain-containing receptor 2 | DDR2 | Q16832 | 1 | 1 | 7AZB | — | — | 未制备 |
| ~~`icoslg`~~ | ICOS ligand | ICOSLG | O75144 | 1 | 1 | 6X4G | — | — | 未制备 |
| `prnp` | Major prion protein | PRNP | P04156 | 0 | 1 | 4N9O | ['A'](107) | B(124) | 103 |

（表内接触对数按最终选定的抗原/binder 链重算，不是实体级粗算。划线 4 条未制备：`il2rb`／`tgfb2`／`ddr2` 的沉积 binder 有内部缺口（不补不接，拿不到连续单域），`icoslg` 的 binder 是 VNAR 不是 IMGT 可整链编号的 VHH；逐条来源见 [`../_notes/panel-extb-notes-20261015.md`](../_notes/panel-extb-notes-20261015.md)。）

### wave-c（batch-1，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `il2rg` | Cytokine receptor common subunit gamma | IL2RG | P31785 | 1 | 1 | 7S2R | ['A'](197) | ['B'](136.0) | 101 |
| `kras` | GTPase KRas | KRAS | P01116 | 0 | 1 | 9I5E | ['A', 'B'](408) | ['M', 'N'](122.0) | 95 |
| `tp53` | Cellular tumor antigen p53 | TP53 | P04637 | 0 | 1 | 4QO1 | ['B'](199) | ['A'](127.0) | 88 |
| `sod1` | Superoxide dismutase [Cu-Zn] | SOD1 | P00441 | 0 | 1 | 7NXX | ['A'](153) | ['B'](136.0) | 86 |
| `tor1a` | Torsin-1A | TOR1A | O14656 | 0 | 1 | 5J1T | ['A'](277) | ['C'](121.0) | 69 |
| `cavin1` | Caveolae-associated protein 1 | CAVIN1 | Q6NZI2 | 0 | 1 | 9EGN | ['A'](42) | ['B'](115.0) | 64 |
| `cfp` | Properdin | CFP | P27918 | 0 | 1 | 7NOZ | ['D'](207) | ['R'](124.0) | 56 |
| `nudt16l1` | Tudor-interacting repair regulator prote | NUDT16L1 | Q9BRJ7 | 0 | 1 | 8U3S | ['A'](196) | ['B'](119.0) | 56 |
| `trib2` | Tribbles homolog 2 | TRIB2 | Q92519 | 0 | 1 | 7UPM | ['A'](258) | ['B'](111.0) | 55 |
| `pycard` | Apoptosis-associated speck-like protein  | PYCARD | Q9ULZ3 | 0 | 1 | 5H8O | ['B'](74) | ['A'](107.0) | 22 |
| `mica` | MHC class I chain-related protein A | MICA | H9CTV0 | 1 | 2 | 7S7I | ['A', 'B', 'C', 'D', 'E', 'F'](563) | ['H', 'I', 'J', 'U', 'W', 'Y'](213.7) | 789 |
| `ifna2` | Interferon alpha-2 | IFNA2 | P01563 | 0 | 2 | 4Z5R | ['D', 'E', 'F', 'G', 'H', 'I', 'N', 'X'](1117) | ['B', 'K', 'M', 'Q', 'S', 'U', 'W', 'Z'](201.0) | 560 |
| `bmpr1a` | Bone morphogenetic protein receptor type | BMPR1A | P36894 | 1 | 2 | 3NH7 | ['A', 'B', 'C', 'D'](340) | ['H', 'I', 'J', 'K'](214.5) | 466 |
| `tpsab1` | Tryptase alpha/beta-1 | TPSAB1 | Q15661 | 0 | 2 | 6VVU | ['A', 'B', 'C', 'D'](971) | ['E', 'G', 'H', 'J'](217.0) | 419 |
| `nectin4` | Nectin-4 | NECTIN4 | Q96NY8 | 1 | 2 | 9UCL | ['G', 'H', 'I'](348) | ['D', 'E', 'F'](242.0) | 386 |

### wave-d（batch-2，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `st14` | Suppressor of tumorigenicity 14 protein | ST14 | Q9Y5Y6 | 1 | 2 | 3BN9 | ['A', 'B'](482) | ['D', 'F'](217.5) | 370 |
| `crp` | C-reactive protein | CRP | P02741 | 0 | 2 | 9JO7 | ['A', 'B', 'D', 'F', 'H'](1030) | ['C', 'E', 'G', 'I', 'J'](115.0) | 355 |
| `htra1` | Serine protease HTRA1 | HTRA1 | Q92743 | 0 | 2 | 7SJN | ['A', 'B', 'C'](582) | ['D', 'F', 'H'](117.0) | 324 |
| `il2ra` | Interleukin-2 receptor subunit alpha | IL2RA | P01589 | 1 | 2 | 3IU3 | ['I', 'J', 'K'](349) | ['A', 'C', 'H'](215.0) | 306 |
| `klrk1` | NKG2-D type II integral membrane protein | KLRK1 | P26718 | 1 | 2 | 9DH2 | ['M', 'R', 'S', 'T'](494) | ['D', 'H', 'L', 'Q'](211.0) | 298 |
| `ngf` | Beta-nerve growth factor | NGF | P01138 | 0 | 2 | 4EDX | ['V', 'W'](203) | ['B', 'H'](216.0) | 269 |
| `erbb3` | Receptor tyrosine-protein kinase erbB-3 | ERBB3 | P21860 | 1 | 2 | 7D85 | ['A', 'D'](386) | ['B', 'E'](217.5) | 262 |
| `tapbp` | Tapasin | TAPBP | O15533 | 1 | 2 | 7TUF | ['C', 'D'](687) | ['A', 'H'](221.0) | 258 |
| `fgfr2` | Fibroblast growth factor receptor 2 | FGFR2 | P21802 | 1 | 2 | 4WV1 | ['C', 'F'](196) | ['B', 'E'](224.0) | 257 |
| `il9` | Interleukin-9 | IL9 | P15248 | 0 | 2 | 7OX1 | ['G', 'X', 'Y', 'Z'](446) | ['B', 'D', 'F', 'L'](204.8) | 257 |
| `hla-dqb1` | MHC class II HLA-DQ-beta-1 | HLA-DQB1 | O19712 | 1 | 2 | 8W83 | ['D', 'H', 'L', 'P'](724) | ['A', 'E', 'I', 'M'](214.8) | 257 |
| `fgfr4` | Fibroblast growth factor receptor 4 | FGFR4 | P22455 | 1 | 2 | 9TVR | ['C', 'F', 'I', 'L'](372) | ['B', 'E', 'H', 'K'](214.8) | 244 |
| `ca12` | Carbonic anhydrase 12 | CA12 | O43570 | 1 | 2 | 6RPS | ['A', 'B'](524) | ['H', 'N'](217.0) | 237 |
| `itgal` | Integrin alpha-L | ITGAL | P20701 | 1 | 2 | 3HI6 | ['A', 'B'](360) | ['H', 'X'](215.0) | 227 |
| `ncf2` | Neutrophil cytosol factor 2 | NCF2 | P19878 | 0 | 2 | 8WEJ | ['D'](219) | ['B'](569.0) | 226 |

### wave-e（batch-2，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `klk5` | Kallikrein-5 | KLK5 | Q9Y337 | 0 | 2 | 7U5B | ['I', 'J'](312) | ['A', 'H'](216.0) | 222 |
| `cxcl8` | Interleukin-8 | CXCL8 | P10145 | 0 | 2 | 6WZM | ['E', 'F'](129) | ['A', 'C'](223.0) | 222 |
| `tgfb3` | Transforming growth factor beta-3 propro | TGFB3 | P10600 | 0 | 2 | 3EO1 | ['C', 'F', 'I', 'L'](448) | ['B', 'E', 'H', 'K'](216.0) | 220 |
| `cd3e` | T-cell surface glycoprotein CD3 epsilon  | CD3E | P07766 | 1 | 2 | 1XIW | ['A', 'E'](178) | ['D', 'H'](122.0) | 218 |
| `lamp1` | Lysosome-associated membrane glycoprotei | LAMP1 | P11279 | 1 | 2 | 8ATH | ['A', 'B'](330) | ['E', 'H'](208.0) | 216 |
| `itgb8` | Integrin beta-8 | ITGB8 | P26012 | 1 | 2 | 9IND | ['B'](347) | ['A'](440.0) | 208 |
| `mstn` | Growth/differentiation factor 8 | MSTN | O14793 | 0 | 2 | 6UMX | ['A', 'B'](552) | ['H', 'h'](225.5) | 203 |
| `il7r` | Interleukin-7 receptor subunit alpha | IL7R | P16871 | 1 | 2 | 6P67 | ['G', 'I', 'J', 'K'](771) | ['B', 'D', 'F', 'L'](213.0) | 203 |
| `jag1` | Protein jagged-1 | JAG1 | P78504 | 1 | 2 | 5BO1 | ['A', 'B'](300) | ['H', 'I'](213.0) | 194 |
| `met` | Hepatocyte growth factor receptor | MET | P08581 | 1 | 2 | 5LSP | ['A', 'P'](444) | ['H', 'S'](216.0) | 192 |
| `il5` | Interleukin-5 | IL5 | P05113 | 0 | 2 | 9GVN | ['A', 'B'](223) | ['C', 'E'](215.5) | 192 |
| `f7` | Coagulation factor VII | F7 | P08709 | 0 | 2 | 8CN9 | ['C', 'H', 'M', 'R'](1006) | ['B', 'G', 'L', 'Q'](216.2) | 188 |
| `cd40lg` | CD40 ligand | CD40LG | P29965 | 1 | 2 | 6W9G | ['A', 'B', 'C'](413) | ['H', 'K', 'X'](212.0) | 187 |
| `lep` | Leptin | LEP | P41159 | 0 | 2 | 9PUO | ['C', 'F'](234) | ['B', 'E'](211.0) | 185 |
| `sirpa` | Tyrosine-protein phosphatase non-recepto | SIRPA | P78324 | 1 | 2 | 6BIT | ['G', 'H'](230) | ['I', 'J'](210.0) | 185 |

### wave-f（batch-2，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `hpn` | Serine protease hepsin | HPN | P05981 | 1 | 2 | 3T2N | ['A', 'B'](674) | ['L', 'M'](211.5) | 184 |
| `il17f` | Interleukin-17F | IL17F | Q96PD4 | 0 | 2 | 6PPG | ['F', 'G'](226) | ['B', 'H'](224.5) | 183 |
| `bak1` | Bcl-2 homologous antagonist/killer | BAK1 | Q16611 | 1 | 2 | 8UKY | ['C', 'D'](301) | ['B', 'H'](215.5) | 182 |
| `cfd` | Complement factor D | CFD | P00746 | 0 | 2 | 4D9R | ['A', 'B'](456) | ['E', 'H'](217.0) | 177 |
| `mpig6b` | Megakaryocyte and platelet inhibitory re | MPIG6B | O95866 | 1 | 2 | 6R0X | ['E', 'F'](197) | ['A', 'C'](212.5) | 174 |
| `lepr` | Leptin receptor | LEPR | P48357 | 1 | 2 | 3V6O | ['A', 'B'](365) | ['C', 'D'](217.5) | 174 |
| `cdh6` | Cadherin-6 | CDH6 | P55285 | 1 | 2 | 5VEB | ['X', 'Y'](212) | ['B', 'L'](215.0) | 174 |
| `il13ra1` | Interleukin-13 receptor subunit alpha-1 | IL13RA1 | P78552 | 1 | 2 | 4HWB | ['A'](111) | ['H'](216.0) | 174 |
| `thpo` | Thrombopoietin | THPO | P40225 | 0 | 2 | 1V7M | ['V', 'X'](290) | ['H', 'I'](217.0) | 171 |
| `tek` | Angiopoietin-1 receptor | TEK | Q02763 | 1 | 2 | 7E72 | ['E', 'F'](392) | ['A', 'C'](218.0) | 169 |
| `cx3cl1` | Fractalkine | CX3CL1 | P78423 | 1 | 2 | 5WB2 | ['B'](73) | ['A'](419.0) | 169 |
| `f10` | Coagulation factor X | F10 | P00742 | 0 | 2 | 7AHU | ['C', 'E'](468) | ['B', 'H'](222.0) | 166 |
| `cxcl13` | C-X-C motif chemokine 13 | CXCL13 | O43927 | 0 | 2 | 5CBA | ['E', 'F'](125) | ['A', 'C'](127.0) | 163 |
| `tnfrsf10b` | Tumor necrosis factor receptor superfami | TNFRSF10B | O14763 | 1 | 2 | 1ZA3 | ['R', 'S'](197) | ['B', 'H'](224.0) | 163 |
| `fgfr3` | Fibroblast growth factor receptor 3 | FGFR3 | Q8NI16 | 1 | 2 | 3GRW | ['A'](206) | ['H'](230.0) | 162 |

### wave-g（batch-2，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `il1rl2` | Interleukin-1 receptor-like 2 | IL1RL2 | Q9HB29 | 1 | 2 | 6U6U | ['R'](197) | ['H'](221.0) | 159 |
| `tgfb1` | Transforming growth factor beta-1 propro | TGFB1 | P01137 | 0 | 2 | 13FJ | ['A', 'B'](224) | ['L', 'M'](212.0) | 154 |
| `chi3l1` | Chitinase-3-like protein 1 | CHI3L1 | P36222 | 0 | 2 | 7CJ2 | ['A', 'B'](722) | ['D', 'L'](209.5) | 153 |
| `cxcl12` | Stromal cell-derived factor 1 | CXCL12 | P48061 | 0 | 2 | 4LMQ | ['D', 'F'](113) | ['E', 'H'](207.5) | 147 |
| `cd79b` | B-cell antigen receptor complex-associat | CD79B | P40259 | 1 | 2 | 7XQ8 | ['B'](140) | ['C', 'v'](595.0) | 145 |
| `tfpi` | Tissue factor pathway inhibitor | TFPI | P10646 | 0 | 2 | 5NMV | ['K'](63) | ['H'](221.0) | 136 |
| `f3` | Tissue factor | F3 | P13726 | 1 | 2 | 1UJ3 | ['C'](205) | ['B'](217.0) | 132 |
| `mcam` | Cell surface glycoprotein MUC18 | MCAM | P43121 | 1 | 2 | 6LYN | ['C', 'D'](365) | ['A', 'H'](212.0) | 128 |
| `hla-e` | HLA class I histocompatibility antigen,  | HLA-E | P13747 | 1 | 2 | 7BH8 | ['A', 'C'](537) | ['E', 'G'](221.5) | 125 |
| `hla-cw` | HLA class I antigen | HLA-Cw | C1K0Y1 | 1 | 2 | 9WJ6 | ['E', 'M'](546) | ['B', 'L'](223.0) | 121 |
| `il3ra` | Interleukin-3 receptor subunit alpha | IL3RA | P26951 | 1 | 2 | 4JZJ | ['C', 'D'](501) | ['A', 'H'](214.5) | 121 |
| `mcl1` | Induced myeloid leukemia cell differenti | MCL1 | Q07820 | 1 | 2 | 6FS0 | ['A'](156) | ['H'](208.0) | 116 |
| `apol1` | Apolipoprotein L1 | APOL1 | O14791 | 0 | 2 | 7LF7 | ['K', 'M'](155) | ['B', 'L'](213.5) | 116 |
| `il6r` | Interleukin-6 receptor subunit alpha | IL6R | P08887 | 1 | 2 | 7DC8 | ['C', 'F'](370) | ['A', 'D'](212.0) | 116 |
| `hars1` | Histidine--tRNA ligase, cytoplasmic | HARS1 | P12081 | 0 | 2 | 8YOR | ['E', 'F'](82) | ['B', 'D'](224.5) | 115 |

### wave-h（batch-3，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `tslp` | Thymic stromal lymphopoietin | TSLP | Q969D9 | 0 | 2 | 5J13 | ['A'](109) | ['C'](209.0) | 115 |
| `fas` | Tumor necrosis factor receptor superfami | FAS | P25445 | 1 | 2 | 3THM | ['F'](77) | ['H'](228.0) | 113 |
| `tnfrsf8` | Tumor necrosis factor receptor superfami | TNFRSF8 | P28908 | 1 | 2 | 13HA | ['A'](84) | ['B'](222.0) | 111 |
| `il17rc` | Interleukin-17 receptor C | IL17RC | Q8NAC3 | 1 | 2 | 6HGA | ['B'](263) | ['L'](219.0) | 110 |
| `icam1` | Intercellular adhesion molecule 1 | ICAM1 | P05362 | 1 | 2 | 2OZ4 | ['A'](265) | ['H'](208.0) | 107 |
| `igf2` | Insulin-like growth factor 2 | IGF2 | P01344 | 0 | 2 | 3KR3 | ['D'](60) | ['H'](218.0) | 106 |
| `acvr1b` | Activin receptor type-1B | ACVR1B | P36896 | 1 | 2 | 7MRZ | ['C'](171) | ['X'](222.0) | 105 |
| `pdpn` | Podoplanin | PDPN | Q86YL7 | 1 | 2 | 7CQC | ['A'](186) | ['H'](212.0) | 102 |
| `cd22` | B-cell receptor CD22 | CD22 | P20273 | 1 | 2 | 7O52 | ['U'](162) | ['H'](227.0) | 102 |
| `rbp4` | Retinol-binding protein 4 | RBP4 | P02753 | 0 | 2 | 3BSZ | ['E', 'F'](348) | ['H', 'N'](215.0) | 102 |
| `cdh3` | Cadherin-3 | CDH3 | P22223 | 1 | 2 | 6ZTR | ['I', 'J'](427) | ['B', 'L'](210.0) | 102 |
| `asgr1` | Asialoglycoprotein receptor 1 | ASGR1 | P07306 | 1 | 2 | 8TS0 | ['A'](129) | ['H'](215.0) | 102 |
| `icos` | Inducible T-cell costimulator | ICOS | Q9Y6W8 | 1 | 2 | 7JOO | ['C'](109) | ['H'](218.0) | 100 |
| `qsox1` | Sulfhydryl oxidase 1 | QSOX1 | O00391 | 1 | 2 | 4IJ3 | ['A'](237) | ['C'](220.0) | 99 |
| `bax` | Apoptosis regulator BAX | BAX | Q07812 | 1 | 2 | 5W5Z | ['A'](109) | ['H'](209.0) | 97 |

### wave-i（batch-3，15 项）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `btn2a1` | Butyrophilin subfamily 2 member A1 | BTN2A1 | Q7KYR7 | 1 | 2 | 9DPE | ['A'](214) | ['H'](230.0) | 96 |
| `pthlh` | Parathyroid hormone-related protein | PTHLH | P12272 | 0 | 2 | 3FFD | ['P'](18) | ['A'](210.0) | 95 |
| `ncr1` | Natural cytotoxicity triggering receptor | NCR1 | O76036 | 1 | 2 | 6IAP | ['A'](182) | ['H'](220.0) | 94 |
| `arg2` | Arginase-2, mitochondrial | ARG2 | P78540 | 0 | 2 | 6SS2 | ['AAA'](319) | ['HHH'](222.0) | 94 |
| `asgr2` | Asialoglycoprotein receptor 2 | ASGR2 | P07307 | 1 | 2 | 8URF | ['A'](128) | ['H'](211.0) | 93 |
| `arrb1` | Beta-arrestin-1 | ARRB1 | P49407 | 0 | 2 | 9ZZO | ['C'](351) | ['H'](207.0) | 92 |
| `fcgrt` | IgG receptor FcRn large subunit p51 | FCGRT | P55899 | 1 | 2 | 6NHA | ['A'](256) | ['H'](211.0) | 90 |
| `acvr2b` | Activin receptor type-2B | ACVR2B | Q13705 | 1 | 2 | 7OLY | ['C'](95) | ['H'](219.0) | 88 |
| `cd27` | CD27 antigen | CD27 | P26842 | 1 | 2 | 8DS5 | ['A'](96) | ['C'](212.0) | 88 |
| `grem1` | Gremlin-1 | GREM1 | O60565 | 0 | 2 | 8B7H | ['A'](74) | ['H'](221.0) | 87 |
| `ereg` | Proepiregulin | EREG | O14944 | 1 | 2 | 5E8D | ['A'](43) | ['H'](216.0) | 87 |
| `stub1` | E3 ubiquitin-protein ligase CHIP | STUB1 | Q9UNE7 | 0 | 2 | 9O7G | ['B'](72) | ['C'](121.0) | 85 |
| `cd33` | Myeloid cell surface antigen CD33 | CD33 | P20138 | 1 | 2 | 9VL2 | ['A', 'D'](428) | ['B', 'E'](213.0) | 84 |
| `kdr` | Vascular endothelial growth factor recep | KDR | P35968 | 1 | 2 | 3S35 | ['X'](112) | ['H'](211.0) | 84 |
| `cdca8` | Borealin | CDCA8 | Q53HL2 | 0 | 2 | 9D41 | ['A'](55) | ['H'](224.0) | 83 |

### wave-j（batch-3，17 项，含 2 条 wave-a 替补）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `azgp1` | Zinc-alpha-2-glycoprotein | AZGP1 | P25311 | 0 | 2 | 13BR | ['A'](160) | ['H'](121.0) | 81 |
| `btla` | B- and T-lymphocyte attenuator | BTLA | Q7Z6A9 | 1 | 2 | 8F6L | ['C'](104) | ['A'](216.0) | 79 |
| `il36rn` | Interleukin-36 receptor antagonist prote | IL36RN | Q9UBH0 | 0 | 2 | 13BS | ['A'](145) | ['H'](222.0) | 79 |
| `hla-b` | MHC class I antigen | HLA-B | Q860B7 | 0 | 2 | 6UJ9 | ['A'](277) | ['H'](218.0) | 78 |
| `usp30` | Ubiquitin carboxyl-terminal hydrolase 30 | USP30 | Q70CQ3 | 1 | 2 | 8D0A | ['A'](322) | ['L'](199.0) | 77 |
| `bsg` | Basigin | BSG | P35613 | 1 | 2 | 7DAA | ['A'](86) | ['L'](217.0) | 77 |
| `cntfr` | Ciliary neurotrophic factor receptor sub | CNTFR | P26992 | 0 | 2 | 8D7E | ['C'](282) | ['D'](214.0) | 77 |
| `adam10` | Disintegrin and metalloproteinase domain | ADAM10 | O14672 | 1 | 2 | 6BDZ | ['A'](421) | ['H'](219.0) | 76 |
| `vegfa` | Vascular endothelial growth factor A, lo | VEGFA | P15692 | 0 | 2 | 7KEZ | ['V'](94) | ['L'](216.0) | 76 |
| `cdh1` | Cadherin-1 | CDH1 | P12830 | 1 | 2 | 6VEL | ['C'](209) | ['H'](211.0) | 76 |
| `hla-g` | HLA class I histocompatibility antigen,  | HLA-G | P17693 | 1 | 2 | 9RWI | ['A'](269) | ['L'](213.0) | 76 |
| `astl` | Astacin-like metalloendopeptidase | ASTL | Q6HA08 | 0 | 2 | 7ST8 | ['S'](15) | ['H'](223.0) | 72 |
| `cd19` | B-lymphocyte antigen CD19 | CD19 | P15391 | 1 | 2 | 7URX | ['C'](218) | ['H'](222.0) | 70 |
| `epha2` | Ephrin type-A receptor 2 | EPHA2 | P29317 | 1 | 2 | 8TRS | ['D'](131) | ['A'](216.0) | 68 |
| `ntrk2` | BDNF/NT-3 growth factors receptor | NTRK2 | Q16620 | 1 | 2 | 5MO9 | ['X'](102) | ['L'](219.0) | 67 |
| `cxcl2` | C-X-C motif chemokine 2 | CXCL2 | P19875 | 0 | 2 | 5OB5 | ['A'](63) | ['H'](220.0) | 66 |
| `insr` | Insulin receptor | INSR | P06213 | 1 | 2 | 3W12 | ['E'](288) | ['C'](116.0) | 63 |

末两行是补 wave-a 两个空缺的 Tier 2 备选（同批重算接触：cxcl2 66 对 / insr 63 对，min_d < 4 Å）。

**T2 备选池余量**（复核通过，未进 wave-j 的）：`ddr1` 55、`anxa1` 47、`angpt2` 44、`iglon5` 39、`serpina1` 38、`fshb` 22、`a0a3g8ge10` 50（HLA-A 等位，暂不用）。

### wave-k（batch-3，4 项，wave-a/b 换下 6 条的补位）

| id | 抗原 | 基因 | UniProt | tm | tier | 源 PDB | 抗原链(残基) | binder | 接触对数 |
|---|---|---|---|---:|---:|---|---|---|---:|
| `ddr1` | Epithelial discoidin domain-containing receptor 1 | DDR1 | Q08345 | 1 | 2 | 8PE9 | ['A'](175) | ['L'](212.0) | 55 |
| `anxa1` | Annexin A1 | ANXA1 | P04083 | 0 | 2 | 9NP0 | ['A'](304) | ['B'](124.0) | 47 |
| `angpt2` | Angiopoietin-2 | ANGPT2 | O15123 | 0 | 2 | 8VGP | ['A'](218) | ['L'](213.0) | 44 |
| `iglon5` | IgLON family member 5 | IGLON5 | A6NGN9 | 0 | 2 | 29CP | ['A', 'B'](362) | ['D', 'H'](228.0) | 39 |

`ddr1` 是在 `ddr2`（7AZB）因 binder 缺口换下之后才取用的，面板里已无同源 DDR2。

## 五、确认后每个 target 的产物

按现有输入契约：`antigen.fasta`、`target.pdb`、`seed-complex.pdb`、`target.json`、`provenance.json`、`target.a3m`、`msa-provenance.json`、`sources/`（原始 mmCIF + sha256）、`numbering/`（真实 ANARCII 结果）。`target.json` 的 `reward_version`/`measurement_protocol`/15 条阈值原样复制现有条目。

## 六、缺口与风险（如实）

- Tier 2 的 116 个只有 Fab 复合物，无单域抗体实验结构；Fab→VHH 位点转移仅供初始探索，不保证 VHH 可达。T2 备选池余 3 个（复核通过 9 个，接触 22–66 对），不足时按同一流程继续挖。
- 部分抗原需在制备时把观测链切成“连续单链或独立域”；有内部缺口的保留为显式断裂（不补不接），切不出独立域的按同 wave 备选替换并记录原因。
- 非实验表位 hotspot 标注“几何表面假设”；不赋阳性/阴性标签，不运行 AF3/reward。

## 七、验收自测（不跑 GPU）

- `prepare_ext*.py` 可重复运行不报错（已复跑）；`--msa` 只取/冻结本 wave。
- 逐个新 `target.json` 可 `json.load`（150 条全部通过）；`fleet.panel('.')` 返回 207 site / 206 抗原。
- 全量自测脚本 `accept.py`：`wave-added targets checked: 150`、`not yet prepared: 0`、`problems: 0`（逐条核对协议字段与 15 条阈值同 pdl1、A/B 链长与 `seed-complex.pdb` 一致、MSA 三处 sha256 一致）。
- 未改 `src/`（本轮只改 `targets/`）；`unittest discover` 未触发。

