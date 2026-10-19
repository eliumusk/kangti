# Panel 扩增 wave-k 输入说明（2026-10-16）

本 wave 为收尾批次（**6 条**）：只有该靶点的实验抗体/伙伴复合物，用**无关单域支架**几何摆放作为初始姿态（`seed_kind=unrelated_scaffold_unknown_binding`），**不宣称任何结合证据**。每项已真实完成全部输入验证；记录见 [原子记录](_validation/panel-extk-validation-20261016.json)。

| target | 抗原 | 基因 | 源 PDB/源链 | A 长度 | B 长度 | 位点依据 | 接触对数 | 抗原内部断裂 | MSA行数 | 缺失侧链重原子 A/B |
|---|---|---|---|---:|---:|---|---:|---|---:|---:|
| [ddr1](ddr1/target.json) | Epithelial discoidin domain-containing receptor 1 | DDR1 | 8PE9 A链 → L链 | 175 | 122 | 抗体（Fab/Fv）表位 | 55 | 2 处 | 1389 | 0/36 |
| [anxa1](anxa1/target.json) | Annexin A1 | ANXA1 | 9NP0 A链 → B链 | 304 | 115 | 抗体（Fab/Fv）表位 | 47 | 0 处 | 6903 | 0/0 |
| [angpt2](angpt2/target.json) | Angiopoietin-2 | ANGPT2 | 8VGP A链 → L链 | 218 | 122 | 抗体（Fab/Fv）表位 | 44 | 0 处 | 7677 | 0/36 |
| [iglon5](iglon5/target.json) | IgLON family member 5 | IGLON5 | 29CP A链 → D链 | 181 | 115 | 抗体（Fab/Fv）表位 | 20 | 0 处 | 6158 | 0/0 |
| [serpina1](serpina1/target.json) | Alpha-1-antitrypsin | SERPINA1 | 6I3Z A链 → H链 | 315 | 122 | 抗体（Fab/Fv）表位 | 38 | 5 处 | 5966 | 266/36 |
| [fshb](fshb/target.json) | Follitropin subunit beta | FSHB | 9YXD B链 → A链 | 106 | 115 | 非抗体实验界面（如实标注） | 373 | 0 处 | 1601 | 0/0 |

每项来源、链选择、真实接触与限制：

- **ddr1**：175-residue observed construct of Epithelial discoidin domain-containing receptor 1 (UniProt Q08345) from PDB 8PE9 auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain L, 212 aa, Fab/Fv; 55 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **anxa1**：304-residue observed construct of Annexin A1 (UniProt P04083) from PDB 9NP0 auth chain A; continuous observed chain. The deposited partner (auth chain B, 124 aa, Fab/Fv; 47 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **angpt2**：218-residue observed construct of Angiopoietin-2 (UniProt O15123) from PDB 8VGP auth chain A; continuous observed chain. The deposited partner (auth chain L, 213 aa, Fab/Fv; 44 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **iglon5**：181-residue observed construct of IgLON family member 5 (UniProt A6NGN9) from PDB 29CP auth chain A; continuous observed chain. The deposited partner (auth chain D, 228 aa, Fab/Fv; 20 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **serpina1**：315-residue observed construct of Alpha-1-antitrypsin (UniProt P01009) from PDB 6I3Z auth chain A; 5 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 202 aa, Fab/Fv; 38 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed.
- **fshb**：106-residue observed construct of Follitropin subunit beta (UniProt P01225) from PDB 9YXD auth chain B; continuous observed chain. The entry's deposited Fab is an ANTI-FSH-ALPHA antibody (title: 'human follicle stimulating hormone in complex with an anti-FSH alpha Fab'): its heavy chain (auth chain D) has zero contacts with FSH-beta and its light chain (auth chain C, 215 aa) only grazes FSH-beta with 22 heavy-atom contacts over 2 residues, so this Fab is NOT an antibody against this subunit and is not used. The interface reference is the experimentally observed obligate heterodimer interface with the glycoprotein hormone alpha subunit (CGA, auth chain A, 87 aa, 373 heavy-atom contacts <4 A over 44 antigen residues); this is a real protein-protein interface, NOT an antibody epitope. Note that free FSH-beta is not a stable isolated hormone, so the prepared A chain is the deposited beta subunit alone. The initial seed is the unrelated scaffold VHH2 placed geometrically on that patch; its binding to this antigen is unknown and is not claimed.

**本 wave 未制备/处置说明**

| 候选 | 说明 |
|---|---|
| （无） | 6 条候选全部制备成功 |

**说明与局限**

- **位点依据**：4 条为实验抗体（Fab/Fv）接触残基；`fshb`（9YXD）的沉积 Fab 是 **anti-FSH-alpha** 抗体（其重链与 FSH-β 零接触、轻链仅 22 对/2 残基擦碰），故改用 FSH **α/β 异二聚体界面**（CGA A 链，373 对/44 残基）作参考，`hotspot_basis=experimental_partner_interface_not_antibody_epitope`；游离 FSH-β 本身不是稳定单体，A 链就是沉积的 β 亚基。
- 接触数偏薄的两条：`iglon5`（29CP，20 对，抗 IgLON5 自身抗体复合物）与 `fshb` 的糖蛋白激素 α 亚基界面，已如实标注。
- 抗原按沉积观测残基取用；未观测的内部缺口保留为**显式物理断裂**（`antigen_continuity.breaks`），不填补、不重连。
- 无关支架按 `place()` 用 CDR3 朝向实验界面做**几何摆放**，只用于可继续设计的初始输入；`prepared_cross_chain_geometry` 记录初始最近重原子距离与 <2.3 Å 原子对数，**不是评分门槛**。
- 复合物所在 entry 的整体装配体（膜、糖链、额外亚基、辅因子）**未**包含；所取抗原拷贝不代表完整生理装配体。
- 缺失侧链重原子**没有静默补齐**，逐条见上表。
- `validated` 只代表工具兼容、输入检查通过，**不代表全原子完整、姿态合理或实验结合阳性**；没有赋实验阳性/阴性标签，也没有运行 AF3/reward。

