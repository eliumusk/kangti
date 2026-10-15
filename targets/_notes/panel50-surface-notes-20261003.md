# Panel50：surface 分支输入说明（2026-10-03）

本分支新增14种不同人源抗原/构建体；每项均已真实完成 `load_context`、`inspect`、ANARCII `number`、`validate_design` 和冻结MSA的 `prediction_input` 验证。可用清单由 [原子验证记录](_validation/panel50-surface-validation-20261003.json) 发布，供研究队列读取。输入制备没有运行AF3/reward，也没有赋实验结合阳性或阴性标签。

骨架连续只表示没有拼接内部缺失残基且主链原子/肽键齐全；**不等于所有侧链重原子完整**。下表缺失数按标准20种氨基酸侧链重原子统计，排除H、OXT、糖链与非蛋白辅因子；没有静默补原子。逐残基名单在各 `provenance.json.sidechain_completeness`，缺失侧链必须作为后续agent的显式修复过程记录。

| target | 实验来源/链 | A/B长度 | 初始binder证据/格式 | A/B缺失侧链重原子 | MSA行数 |
|---|---|---:|---|---:|---:|
| [pd1](pd1/target.json) | 5B8C C | 116/122 | 无关VHH支架；结合未知 | 9/36 | 3382 |
| [tigit](tigit/target.json) | 3UDW A | 105/115 | 无关VHH支架；结合未知 | 0/0 | 3364 |
| [lag3-d34](lag3-d34/target.json) | 7TZH B | 173/122 | 无关VHH支架；结合未知 | 44/36 | 1553 |
| [tim3](tim3/target.json) | 6TXZ A | 109/115 | 无关VHH支架；结合未知 | 0/0 | 3251 |
| [her2-d4-fragment](her2-d4-fragment/target.json) | 6LBX B | 72/122 | 无关VHH支架；结合未知 | 0/36 | 4927 |
| [ox40](ox40/target.json) | 8AG1 A | 138/115 | 无关VHH支架；结合未知 | 52/0 | 3763 |
| [4-1bb](4-1bb/target.json) | 7D4B A | 139/125 | 直接晶体VHH | 0/0 | 3938 |
| [caix-catalytic](caix-catalytic/target.json) | 5DVX A | 260/122 | 无关VHH支架；结合未知 | 0/36 | 5410 |
| [bace1](bace1/target.json) | 1FKN A | 391/115 | 无关VHH支架；结合未知 | 0/0 | 1552 |
| [cd16a](cd16a/target.json) | 5ML9 A | 172/122 | 无关VHH支架；结合未知 | 39/36 | 3347 |
| [cd28](cd28/target.json) | 1YJD C | 118/115 | 无关VHH支架；结合未知 | 0/0 | 925 |
| [cd80](cd80/target.json) | 1I8L A | 199/122 | 无关VHH支架；结合未知 | 24/36 | 1811 |
| [cd40](cd40/target.json) | 5IHL D | 165/116 | 直接晶体人源heavy-domain dAb（非camelid VHH） | 128/28 | 4332 |
| [cd86](cd86/target.json) | 1I85 A | 110/115 | 无关VHH支架；结合未知 | 0/0 | 3804 |

4-1BB保留原实验抗原/VHH的坐标，按ANARCII覆盖边界去掉binder末端一个Leu，保留125-aa完整重链变量域。CD40使用实验人源单heavy-domain dAb，按ANARCII去掉N端ST后为116 aa；`binder_format=human_single_heavy_domain_dAb`，不能将它归为camelid VHH。两项都保留原始来源和裁去残基的编号依据；晶体结构支持相应结构相互作用，不代表我们重新测量了亲和力或功能。CD40缺失侧链较多，不能把该原始PDB当作全重原子完整的评分参照。

每项范围与局限：

- **pd1**：116-aa continuous observed PD1 IgV construct, including deposited expression-tag residues and C93S (author numbering), not wild-type full-length PD1. Site is the pembrolizumab heavy-variable-domain contact patch; its Fab/Fv is not a VHH and is not used as the seed. Light chain, membrane and glycans omitted; initial 7D12 has unknown PD1 binding.
- **tigit**：105-aa continuous observed human TIGIT IgV domain, author23-127. Site from human CD155/PVR domain C; the receptor name does not imply a viral protein input. Membrane, glycans and TIGIT cis-dimer/ligand-assembly context omitted. This is an independently folded IgV domain for binding exploration, not a model of intact cellular signaling.
- **lag3-d34**：173-aa continuous observed LAG3 D3-D4 construct, author262-434; source independently expressed D3-D4, no arbitrary internal-gap deletion. Other chains in the same entry have gaps and are excluded. Site from scFvF7 A, not a VHH. D1/D2, membrane and glycans omitted; findings cannot establish blockade of the absent D1 ligand site.
- **tim3**：109-aa continuous observed human HAVCR2/TIM3 IgV, author22-130; human checkpoint protein, not a viral protein despite its historical name. Site from M6903 Fab heavy chain H. Fab light chain, mucin/stalk region, membrane and glycans omitted; unrelated scaffold binding is unknown.
- **her2-d4-fragment**：72-aa observed continuous part (author530-601, including N-terminal expression Gln) of the separately expressed 96-aa HER2 domain-IV fragment in 6LBX. Five deposited intrafragment disulfides remain wholly present. This is not complete domain IV or full HER2; unobserved terminal construct residues are explicitly omitted. Repebody Rb-H2 chain A defines the contact patch; it is not an antibody or the new VHH seed. Exact truncated-construct binding is unmeasured.
- **ox40**：138-aa continuous observed human OX40 chain A, with deposited M52L sequence conflict (author numbering). Chain a has internal gaps and is not used. Site from cognate Fab heavy chain H; membrane, glycans, light chain and trimeric-ligand signaling context omitted. Unrelated VHH binding is unknown.
- **4-1bb**：139-aa continuous observed human 4-1BB ectodomain with 125-aa IMGT-covered experimentally paired VHH B; retain source pose. One deposited C-terminal Leu outside the ANARCII domain boundary is omitted and mapped explicitly. Includes observed deposited expression-tag residues. Glycans, membrane and multivalent receptor/ligand signaling context omitted. The source complex supplies structural evidence, not a recreated affinity or agonism measurement.
- **caix-catalytic**：260-aa continuous independently expressed catalytic-domain solubility variant. Exact source sequence-difference table identifies C174S/L183S/A213K/A258K/F259Y/M350S (author numbering); entity mutation text uses conflicting numbers and raw records are preserved. C174S removes the native intermolecular-disulfide cysteine. Zinc, other ligands, glycans, proteoglycan domain and membrane are omitted by the protein-only A/B protocol, so catalytic competence/metal-dependent geometry is not tested. Hotspots are a geometric surface hypothesis, not a validated epitope.
- **bace1**：391-aa continuous observed soluble human BACE1 catalytic construct, deposited UniProt46-436 mapping retained. Synthetic inhibitor, glycans, transmembrane helix and cellular pH context omitted. The full deposited continuous protein is retained; no arbitrary lobes or gap concatenation. Hotspots are a geometric surface hypothesis, not inhibitor or experimentally validated antibody contacts. Unrelated VHH binding is unknown.
- **cd16a**：172-aa continuous observed CD16A ectodomain, author3-174; F158V allele difference in deposited sequence record. Affimer F4 chain B supplies a measured structural contact patch but is not a VHH and is not used as the seed. Glycans and membrane omitted; Fc-glycan-dependent binding cannot be inferred from the protein-only model.
- **cd28**：118-aa continuous observed independently folded CD28 extracellular Ig-like domain from antibody complex. Site from Fab heavy chain H. Membrane, glycans and physiological disulfide-linked CD28 dimer context omitted; this input does not test signaling or agonism. Unrelated VHH binding is unknown.
- **cd80**：199-aa continuous observed soluble human CD80 two-Ig-domain construct. Site from the corresponding CTLA4 domain in the same crystal; confirm partner C in contact audit. Membrane, glycans and oligomeric cell-surface arrangement omitted. A single independently folded receptor chain is studied, not a complete cellular signaling assembly.
- **cd40**：165-aa continuous observed human CD40 D paired with a 116-aa IMGT-covered single heavy-chain domain antibody E. Two deposited N-terminal residues ST outside the ANARCII heavy-domain boundary are omitted with residue mapping retained. This is a human dAb, not a camelid VHH; the shared tool supports a complete IMGT-numberable heavy domain. PNGase F deglycosylation converts source Asn153/180 to Asp where deposited; preserve exact observed sequence. Membrane, glycans and multivalent ligand signaling context omitted. Structural support does not recreate measured affinity or functional outcome.
- **cd86**：110-aa continuous observed independently expressed human CD86 receptor-binding IgV domain. Site transferred by sequence identity from same-crystal CD86 B / CTLA4 D contact pair to the complete 110-aa observed chain A; A itself is not directly adjacent to CTLA4 in the asymmetric unit. CTLA4 is not an antibody. Membrane-proximal domain, glycans and cell-surface assembly omitted; VHH binding and immunological function remain unmeasured.

TIGIT/HAVCR2的历史蛋白名称包含“poliovirus receptor”或“hepatitis A virus cellular receptor”，实际输入均是核实过的人源受体，不是病原体蛋白。除两项直接单域抗体对外，Fab/scFv/affimer/repebody/天然受体只用于定义真实接触位点，没有被当成VHH。CAIX与BACE1使用明确标注的几何暴露表面假设，排除构建体首尾10个残基后选择，不冒称实验表位。

本分支的替换/未采用依据：

- **PSMA / 9HVL**：有连续695-aa亚基和VHH，但原结构为多亚基酶背景；本轮未证明将其约简成一个A链仍代表所需装配体/表位。因此暂不加入单A/单B输入，替换为CD80。不是因为计算费用或人为时间预算。 原始公开[mmCIF](https://files.rcsb.org/download/9HVL.cif)，本次读取SHA256 `070761b11dc00d9bfae46d2926eed551efc8b48a50136668c4629897659ab7dd`。
- **GPC3 / 9NTQ**：抗原多个内部缺口，不能删除缺口后拼成连续链；替换为CD40。 原始公开[mmCIF](https://files.rcsb.org/download/9NTQ.cif)，本次读取SHA256 `721051fd3781ceeaab579f5dbbcc61fe4e5ad524bd1062a875faef4411a5316c`。
- **MET / 5LSP**：A584与独立MET N端肽X26存在2.005 Å跨链二硫键；只留A会破坏真实共价连接。其他SEMA结构亦有缺口，未用任意连续窗口冒充完整MET；本轮替换为CD28。 原始公开[mmCIF](https://files.rcsb.org/download/5LSP.cif)，本次读取SHA256 `dd99ceaa0b9fb376b578490b78873360108d06794bc1a906563ca0e325d7554d`。
- **CD73 / 6VC9**：完整结构为二聚酶相关背景，本轮没有将单链protein-only评分解释为完整CD73装配体，也没有确认独立亚基设计的适用性；暂不接入，替换为明确实验IgV构建体CD86。 原始公开[mmCIF](https://files.rcsb.org/download/6VC9.cif)，本次读取SHA256 `fdef0bf5c426b0e1f73020b1db510b9d471f34d5a28cbec1139fc1918387dde1`。

HER2没有使用旧5MY6缺口结构。本次6LBX是实验者独立表达的96-aa domain-IV片段；只保留其已经解析、连续的72 aa，5对源二硫键均在保留范围内。此范围及省略的未解析末端明确写入输入，它不是随意从完整受体选出的连续窗口，也不能代表完整domain IV或HER2功能。

来源与复核：原始mmCIF及RCSB entry/polymer-entity元数据在各目录 `sources/`，原子/链编号映射和hash在 `provenance.json`。14个MSA来自同一次真实ColabFold UniRef批次，完整返回存于 [msa-panel50-surface-20261003.tar.gz](_msa/msa-panel50-surface-20261003.tar.gz)，query/ticket/polls存于 [批次记录](_msa/msa-panel50-surface-20261003.json)。独立复核逐字匹配原始MSA块，并检查全部来源/产物hash、实际完成的工具记录、序列/完整编号/主链肽键/AF3 bucket；结果在验证清单的 `independent_audit`。

```bash
assets/envs/biology/bin/python targets/_prep/prepare_panel50_surface.py
```

制备脚本会跳过已经发布为validated的输入，避免改写研究运行已使用的定义。可在命令末尾指定待准备target。骨架或位点可用性、侧链完整性、源实验结构证据、真实实验测量、AF3筛选结果是不同层面的事实，后续比较应分别统计。
