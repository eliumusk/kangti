# Panel 扩增 wave-i 输入说明（2026-10-16）

本 wave 新增 **16 种人源抗原** target：全部只有该靶点的实验抗体/伙伴复合物，用**无关单域支架**几何摆放作为初始姿态（`seed_kind=unrelated_scaffold_unknown_binding`），**不宣称任何结合证据**。每项已真实完成全部输入验证；记录见 [原子记录](_validation/panel-exti-validation-20261016.json)。

| target | 抗原 | 基因 | 源 PDB/源链 | A 长度 | B 长度 | 位点依据 | 接触对数 | 抗原内部断裂 | MSA行数 | 缺失侧链重原子 A/B |
|---|---|---|---|---:|---:|---|---:|---|---:|---:|
| [btn2a1](btn2a1/target.json) | Butyrophilin subfamily 2 member A1 | BTN2A1 | 9DPE A链 → H链 | 214 | 122 | 抗体（Fab/Fv）表位 | 96 | 0 处 | 7554 | 0/36 |
| [pthlh](pthlh/target.json) | Parathyroid hormone-related protein | PTHLH | 3FFD P链 → A链 | 18 | 115 | 抗体（Fab/Fv）表位 | 95 | 0 处 | 34 | 0/0 |
| [ncr1](ncr1/target.json) | Natural cytotoxicity triggering receptor 1 | NCR1 | 6IAP A链 → H链 | 182 | 122 | 抗体（Fab/Fv）表位 | 94 | 0 处 | 5560 | 13/36 |
| [arg2](arg2/target.json) | Arginase-2, mitochondrial | ARG2 | 6SS2 AAA链 → HHH链 | 319 | 115 | 抗体（Fab/Fv）表位 | 94 | 1 处 | 5184 | 0/0 |
| [asgr2](asgr2/target.json) | Asialoglycoprotein receptor 2 | ASGR2 | 8URF A链 → H链 | 128 | 122 | 抗体（Fab/Fv）表位 | 93 | 0 处 | 8361 | 0/36 |
| [arrb1](arrb1/target.json) | Beta-arrestin-1 | ARRB1 | 9ZZO C链 → H链 | 351 | 115 | 抗体（Fab/Fv）表位 | 92 | 0 处 | 2862 | 86/0 |
| [fcgrt](fcgrt/target.json) | IgG receptor FcRn large subunit p51 | FCGRT | 6NHA A链 → H链 | 256 | 122 | 抗体（Fab/Fv）表位 | 90 | 2 处 | 6225 | 0/36 |
| [acvr2b](acvr2b/target.json) | Activin receptor type-2B | ACVR2B | 7OLY C链 → H链 | 95 | 115 | 抗体（Fab/Fv）表位 | 88 | 0 处 | 1572 | 0/0 |
| [cd27](cd27/target.json) | CD27 antigen | CD27 | 8DS5 A链 → C链 | 96 | 122 | 抗体（Fab/Fv）表位 | 88 | 0 处 | 3438 | 0/36 |
| [grem1](grem1/target.json) | Gremlin-1 | GREM1 | 8B7H A链 → H链 | 74 | 115 | 抗体（Fab/Fv）表位 | 87 | 3 处 | 1208 | 0/0 |
| [ereg](ereg/target.json) | Proepiregulin | EREG | 5E8D A链 → H链 | 43 | 122 | 抗体（Fab/Fv）表位 | 87 | 0 处 | 8217 | 0/36 |
| [stub1](stub1/target.json) | E3 ubiquitin-protein ligase CHIP | STUB1 | 9O7G B链 → C链 | 72 | 115 | 抗体（Fab/Fv）表位 | 85 | 0 处 | 4963 | 0/0 |
| [cd33](cd33/target.json) | Myeloid cell surface antigen CD33 | - | 9VL2 D链 → E链 | 214 | 122 | 抗体（Fab/Fv）表位 | 44 | 0 处 | 3916 | 7/36 |
| [kdr](kdr/target.json) | Vascular endothelial growth factor receptor 2 | KDR | 3S35 X链 → H链 | 112 | 115 | 抗体（Fab/Fv）表位 | 84 | 0 处 | 2835 | 0/0 |
| [cdca8](cdca8/target.json) | Borealin | CDCA8 | 9D41 A链 → H链 | 55 | 122 | 抗体（Fab/Fv）表位 | 83 | 0 处 | 898 | 0/36 |
| [azgp1](azgp1/target.json) | Zinc-alpha-2-glycoprotein | AZGP1 | 13BR A链 → H链 | 160 | 115 | 抗体（Fab/Fv）表位 | 81 | 3 处 | 4781 | 57/0 |

每项来源、链选择、真实接触与限制：

- **btn2a1**：214-residue observed construct of Butyrophilin subfamily 2 member A1 (UniProt Q7KYR7) from PDB 9DPE auth chain A; continuous observed chain. The deposited partner (auth chain H, 230 aa, Fab/Fv; 96 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **pthlh**：18-residue observed construct of Parathyroid hormone-related protein (UniProt P12272) from PDB 3FFD auth chain P; continuous observed chain. The deposited partner (auth chain A, 210 aa, Fab/Fv; 95 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (18 aa); the rest of the protein is not modelled in this entry.
- **ncr1**：182-residue observed construct of Natural cytotoxicity triggering receptor 1 (UniProt O76036) from PDB 6IAP auth chain A; continuous observed chain. The deposited partner (auth chain H, 220 aa, Fab/Fv; 94 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **arg2**：319-residue observed construct of Arginase-2, mitochondrial (UniProt P78540) from PDB 6SS2 auth chain AAA; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain HHH, 222 aa, Fab/Fv; 94 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **asgr2**：128-residue observed construct of Asialoglycoprotein receptor 2 (UniProt P07307) from PDB 8URF auth chain A; continuous observed chain. The deposited partner (auth chain H, 211 aa, Fab/Fv; 93 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **arrb1**：351-residue observed construct of Beta-arrestin-1 (UniProt P49407) from PDB 9ZZO auth chain C; continuous observed chain. The deposited partner (auth chain H, 207 aa, Fab/Fv; 92 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **fcgrt**：256-residue observed construct of IgG receptor FcRn large subunit p51 (UniProt P55899) from PDB 6NHA auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 211 aa, Fab/Fv; 90 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **acvr2b**：95-residue observed construct of Activin receptor type-2B (UniProt Q13705) from PDB 7OLY auth chain C; continuous observed chain. The deposited partner (auth chain H, 219 aa, Fab/Fv; 88 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **cd27**：96-residue observed construct of CD27 antigen (UniProt P26842) from PDB 8DS5 auth chain A; continuous observed chain. The deposited partner (auth chain C, 212 aa, Fab/Fv; 88 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **grem1**：74-residue observed construct of Gremlin-1 (UniProt O60565) from PDB 8B7H auth chain A; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 221 aa, Fab/Fv; 87 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **ereg**：43-residue observed construct of Proepiregulin (UniProt O14944) from PDB 5E8D auth chain A; continuous observed chain. The deposited partner (auth chain H, 216 aa, Fab/Fv; 87 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (43 aa); the rest of the protein is not modelled in this entry.
- **stub1**：72-residue observed construct of E3 ubiquitin-protein ligase CHIP (UniProt Q9UNE7) from PDB 9O7G auth chain B; continuous observed chain. The deposited partner (auth chain C, 121 aa, Fab/Fv; 85 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **cd33**：214-residue observed construct of Myeloid cell surface antigen CD33 (UniProt P20138) from PDB 9VL2 auth chain D; continuous observed chain. The deposited partner (auth chain E, 213 aa, Fab/Fv; 44 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **kdr**：112-residue observed construct of Vascular endothelial growth factor receptor 2 (UniProt P35968) from PDB 3S35 auth chain X; continuous observed chain. The deposited partner (auth chain H, 211 aa, Fab/Fv; 84 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **cdca8**：55-residue observed construct of Borealin (UniProt Q53HL2) from PDB 9D41 auth chain A; continuous observed chain. The deposited partner (auth chain H, 224 aa, Fab/Fv; 83 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (55 aa); the rest of the protein is not modelled in this entry.
- **azgp1**：160-residue observed construct of Zinc-alpha-2-glycoprotein (UniProt P25311) from PDB 13BR auth chain A; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 121 aa, Fab/Fv; 81 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.

**本 wave 未制备/处置说明**

| 候选 | 说明 |
|---|---|
| （无） | 16 条候选全部制备成功 |

**说明与局限**

- **位点依据**：16 条均为实验抗体（Fab/Fv）接触残基（`experimental_antibody_complex`）。
- `pthlh`（3FFD）抗原 A 链只有 18 个观测残基（PTHrP 14–31，其余未建模），位点意义接近**线性肽表位**；`hars1`（8YOR）A 链 40 aa、`ereg`（5E8D）43 aa、`cdca8`（9D41）55 aa 同为短构建体，保留但如实标注。
- 抗原按沉积观测残基取用；未观测的内部缺口保留为**显式物理断裂**（`antigen_continuity.breaks`），不填补、不重连。
- 无关支架按 `place()` 用 CDR3 朝向实验界面做**几何摆放**，只用于可继续设计的初始输入；`prepared_cross_chain_geometry` 记录初始最近重原子距离与 <2.3 Å 原子对数，**不是评分门槛**。
- 复合物所在 entry 的整体装配体（膜、糖链、额外亚基、辅因子）**未**包含；所取抗原拷贝不代表完整生理装配体。
- 缺失侧链重原子**没有静默补齐**，逐条见上表。
- `validated` 只代表工具兼容、输入检查通过，**不代表全原子完整、姿态合理或实验结合阳性**；没有赋实验阳性/阴性标签，也没有运行 AF3/reward。

