# Panel 扩增 wave-c 输入说明（2026-10-16）

本 wave 新增 **8 种人源抗原** target，全部是**真实实验复合物**：抗原 A 链 + 该抗原的实验单域抗体（VHH/dAb）B 链，取自同一 PDB entry 的沉积坐标（`seed_kind=experimental_cognate_single_domain_complex`）。每项已真实完成 `load_context`、`inspect`、ANARCII `number`、`validate_design` 和 `prediction_input`（MSA hash/query）验证；验证结果由 [原子记录](_validation/panel-extc-validation-20261016.json) 发布。输入制备**没有运行 AF3/reward**，也没有赋实验阳性/阴性标签。

| target | 抗原 | 基因 | 源 PDB/源链 | A 长度 | B 长度 | 位点依据 | 接触对数 | 抗原内部断裂 | MSA行数 | 缺失侧链重原子 A/B |
|---|---|---|---|---:|---:|---|---:|---|---:|---:|
| [il2rg](il2rg/target.json) | Cytokine receptor common subunit gamma | IL2RG | 7S2R A链 → B链 | 197 | 133 | 真实单域抗体（VHH/dAb）复合物 | 101 | 0 处 | 1780 | 26/16 |
| [ptch1](ptch1/target.json) | Protein patched homolog 1 (ectodomain) | - | 6RTW A链 → B链 | 277 | 120 | 真实单域抗体（VHH/dAb）复合物 | 85 | 0 处 | 1260 | 0/0 |
| [tp53](tp53/target.json) | Cellular tumor antigen p53 | TP53 | 4QO1 B链 → A链 | 199 | 122 | 真实单域抗体（VHH/dAb）复合物 | 88 | 0 处 | 2090 | 10/51 |
| [sod1](sod1/target.json) | Superoxide dismutase [Cu-Zn] | SOD1 | 7NXX A链 → B链 | 153 | 130 | 真实单域抗体（VHH/dAb）复合物 | 86 | 0 处 | 7565 | 0/0 |
| [tor1a](tor1a/target.json) | Torsin-1A | TOR1A | 5J1T A链 → C链 | 277 | 121 | 真实单域抗体（VHH/dAb）复合物 | 69 | 0 处 | 2441 | 6/4 |
| [cavin1](cavin1/target.json) | Caveolae-associated protein 1 | CAVIN1 | 9EGN A链 → B链 | 42 | 115 | 真实单域抗体（VHH/dAb）复合物 | 64 | 0 处 | 1253 | 0/0 |
| [cfp](cfp/target.json) | Properdin | CFP | 7NOZ D链 → R链 | 207 | 124 | 真实单域抗体（VHH/dAb）复合物 | 56 | 0 处 | 7679 | 4/0 |
| [nudt16l1](nudt16l1/target.json) | Tudor-interacting repair regulator protein | NUDT16L1 | 8U3S A链 → B链 | 196 | 119 | 真实单域抗体（VHH/dAb）复合物 | 56 | 1 处 | 805 | 17/0 |

每项来源、链选择、真实接触与限制：

- **il2rg**：197-residue observed construct of Cytokine receptor common subunit gamma (UniProt P31785) from PDB 7S2R auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain B, 136 aa, 101 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **ptch1**：277-residue observed construct of Protein patched homolog 1 (UniProt Q13635) from PDB 6RTW auth chain A; continuous observed chain, the PTCH1 ectodomain observed in this entry. The transmembrane helices and the intracellular domains of the 1447-residue receptor are not part of this construct and are NOT included (no membrane segment, no lipid, no cofactor); the cholesterol hemisuccinate molecule present in the entry is also omitted. The experimentally deposited single-domain binder (auth chain B, 124 aa llama nanobody NB64; 85 heavy-atom contacts <4 A with the antigen, minimum heavy-atom distance 2.50 A) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **tp53**：199-residue observed construct of Cellular tumor antigen p53 (UniProt P04637) from PDB 4QO1 auth chain B; continuous observed chain. The experimentally deposited single-domain binder (auth chain A, 127 aa, 88 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **sod1**：153-residue observed construct of Superoxide dismutase [Cu-Zn] (UniProt P00441) from PDB 7NXX auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain B, 136 aa, 86 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement. The deposited binder construct has a two-residue cloning leader (MA) and ends in HHHH, and its FWR4 is WGPG rather than the usual WGQG; the domain boundary was taken with an explicit motif override and the two N-terminal residues removed (recorded in provenance).
- **tor1a**：277-residue observed construct of Torsin-1A (UniProt O14656) from PDB 5J1T auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain C, 121 aa, 69 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **cavin1**：42-residue observed construct of Caveolae-associated protein 1 (UniProt Q6NZI2) from PDB 9EGN auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain B, 115 aa, 64 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **cfp**：207-residue observed construct of Properdin (UniProt P27918) from PDB 7NOZ auth chain D; continuous observed chain. The experimentally deposited single-domain binder (auth chain R, 124 aa, 56 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **nudt16l1**：196-residue observed construct of Tudor-interacting repair regulator protein (UniProt Q9BRJ7) from PDB 8U3S auth chain A; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain B, 119 aa, 56 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.

**本 wave 未制备/处置说明**

| 候选 | 说明 |
|---|---|
| `kras`（原 9I5E 条目） | **复核后撤下**：9I5E 的 A 链是 KRAS **与工程化卷曲螺旋模块的融合体**（构建体 165–204 位即 CC 模块），沉积纳米抗体 Nb26 的 9 个接触残基（181–196）**全部落在 CC 模块上、与 KRAS 本体零接触**；即该结构里的表位不是 KRAS 表面，且 A 链含外源融合模块，不符合“单链/独立域”约定。位子由 `ptch1` 补上（见下）。 |
| `ptch1`（新补位） | **新补位**：6RTW，抗原 = PTCH1 胞外域（UniProt Q13635，A 链 277 aa，连续链），binder = 沉积的 llama 纳米抗体 NB64（B 链沉积 124 aa，裁去 C 端 HHHH 后 120 aa），85 对 <4 Å 重原子接触、最近重原子距离 2.50 Å，保留沉积姿态；跨膜段与胞内域不在该构建体内、未包含。 |

**说明与局限**

- 本 wave 全部使用**真实 A/B 实验姿态**，不是几何摆放、不是预测姿态。
- 抗原按沉积观测残基取用；未观测的内部缺口保留为**显式物理断裂**，不填补、不重连。
- B 链按 ANARCII 可完整覆盖的单域边界裁去表达标签/多余末端，裁掉的残基记在各自 `provenance.json` 的 `binder_residues_trimmed_off`。
- 复合物所在 entry 的整体装配体（膜、糖链、额外亚基、辅因子）**未**包含。
- `validated` 只代表工具兼容、输入检查通过，**不代表全原子完整、姿态合理或实验结合阳性**。
- 因条目发生更替，本 wave 的 MSA 批次**整体重新冻结**（ColabFold 公共 API，`mode=all`，target-only UniRef）：[归档](_msa/msa-panel-extc-20261016.tar.gz)／[批次记录](_msa/msa-panel-extc-20261016.json)；更替前的旧批次保存在 `_msa/*.superseded-20261016`。
