# Panel 扩增 wave-b 输入说明（2026-10-15）

本 wave 新增 **11 种人源抗原** target，全部是**真实实验复合物**：抗原 A 链 + 该抗原的实验单域抗体（VHH）B 链，取自同一 PDB entry 的沉积坐标。每项已真实完成 `load_context`、`inspect`、ANARCII `number`、`validate_design` 和 `prediction_input`（MSA hash/query）验证；验证结果由 [原子记录](_validation/panel-extb-validation-20261015.json) 发布。输入制备**没有运行 AF3/reward**，也没有赋实验阳性/阴性标签。

**先选源、后核验**：候选来自 RCSB 自动挖掘，逐条用真实重原子距离核验 binder 是否接触目标抗原（<4 Å 接触 ≥20 对才保留）；多亚基 entry 里先选与冻结 MSA query 序列一致的抗原拷贝，再在 binder 的多个拷贝里取接触最多的那个。数量不足 15 是因为 4 条候选在制备时被判定构建体不可用（见下），没有硬凑。

| target | 抗原 | 基因 | 源 PDB/链 | A/B 长度 | binder（实验单域抗体） | 接触对数 | 抗原内部断裂 | MSA行数 | 缺失侧链重原子 A/B |
|---|---|---|---|---:|---|---:|---|---:|---:|
| [cpb2](cpb2/target.json) | Carboxypeptidase B2 | CPB2 | 5HVH A链 A | 401/118 | 5HVH C 链（118 aa） | 210 | 连续 | 6404 | 0/0 |
| [mr1](mr1/target.json) | MHC class I-related protein 1 | MR1 | 45AR A链 A | 259/119 | 45AR C 链（121 aa→119） | 193 | 2 处 | 9192 | 48/7 |
| [nup35](nup35/target.json) | Nucleoporin NUP35 | NUP35 | 8OZB A链 E | 76/117 | 8OZB C 链（117 aa） | 186 | 连续 | 1809 | 0/0 |
| [serpine1](serpine1/target.json) | Plasminogen activator inhibitor 1 | SERPINE1 | 6ZRV A链 A | 371/123 | 6ZRV B 链（123 aa） | 174 | 1 处 | 4326 | 95/4 |
| [mageb1](mageb1/target.json) | Melanoma-associated antigen B1 | MAGEB1 | 6R7T A链 B | 180/120 | 6R7T A 链（123 aa→120） | 166 | 4 处 | 3656 | 21/4 |
| [pcolce](pcolce/target.json) | Procollagen C-endopeptidase enhancer 1 | PCOLCE | 9EN2 A链 A | 241/121 | 9EN2 B 链（121 aa） | 139 | 1 处 | 4885 | 0/0 |
| [cd8a](cd8a/target.json) | T-cell surface glycoprotein CD8 alpha chain | CD8A | 8EW6 A链 W | 107/123 | 8EW6 V 链（123 aa） | 135 | 1 处 | 4131 | 5/24 |
| [cd1d](cd1d/target.json) | Antigen-presenting glycoprotein CD1d | CD1D | 6V7Y A链 A | 270/126 | 6V7Y F 链（126 aa） | 133 | 3 处 | 5084 | 54/6 |
| [prnp](prnp/target.json) | Major prion protein | PRNP | 4N9O A链 A | 107/124 | 4N9O B 链（124 aa） | 103 | 连续 | 830 | 0/0 |
| [tnfrsf1b](tnfrsf1b/target.json) | TNF receptor superfamily member 1B | TNFRSF1B | 9LQI A链 C | 169/120 | 9LQI A 链（120 aa） | 100 | 连续 | 4437 | 3/0 |
| [dcx](dcx/target.json) | Neuronal migration protein doublecortin | DCX | 5IP4 A链 D | 80/110 | 5IP4 B 链（110 aa） | 94 | 连续 | 3132 | 0/0 |

每项来源、链选择、真实接触与限制：

- **cpb2**：401-residue observed construct of Carboxypeptidase B2 (UniProt Q96IY4) from PDB 5HVH auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain C, 118 aa, 210 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.
- **mr1**：259-residue observed construct of Major histocompatibility complex class I-related protein 1 (UniProt Q95460) from PDB 45AR auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain C, 121 aa, 193 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose. C-terminal `LE` outside the VH domain boundary removed.
- **nup35**：76-residue observed construct of Nucleoporin NUP35 (UniProt Q8NFH5) from PDB 8OZB auth chain E; continuous observed chain. The experimentally deposited single-domain binder (auth chain C, 117 aa, 186 heavy-atom contacts <4 A) is retained in its deposited pose.
- **serpine1**：371-residue observed construct of Plasminogen activator inhibitor 1 (UniProt P05121) from PDB 6ZRV auth chain A; 1 unobserved internal gap kept as an explicit physical break. The experimentally deposited single-domain binder (auth chain B, 123 aa, 174 heavy-atom contacts <4 A) is retained in its deposited pose.
- **mageb1**：180-residue observed construct of Melanoma-associated antigen B1 (UniProt P43366) from PDB 6R7T auth chain B; 4 unobserved internal gaps kept as explicit physical breaks. The experimentally deposited single-domain binder (auth chain A, 123 aa, 166 heavy-atom contacts <4 A) is retained in its deposited pose. The deposited binder construct carries three C-terminal residues (`SKG`) outside the VH domain boundary: the construct lacks the FWR4 tryptophan, so the boundary was taken from the ANARCII-covered range instead of the motif, and the three residues were removed (`trim_c=3`, recorded in `provenance.json`).
- **pcolce**：241-residue observed construct of Procollagen C-endopeptidase enhancer 1 (UniProt Q15113) from PDB 9EN2 auth chain A; 1 unobserved internal gap kept as an explicit physical break. The experimentally deposited single-domain binder (auth chain B, 121 aa, 139 heavy-atom contacts <4 A) is retained in its deposited pose.
- **cd8a**：107-residue observed construct of T-cell surface glycoprotein CD8 alpha chain (UniProt P01732) from PDB 8EW6 auth chain W; 1 unobserved internal gap kept as an explicit physical break. The experimentally deposited single-domain binder (auth chain V, 123 aa, 135 heavy-atom contacts <4 A) is retained in its deposited pose.
- **cd1d**：270-residue observed construct of Antigen-presenting glycoprotein CD1d (UniProt P15813) from PDB 6V7Y auth chain A; 3 unobserved internal gaps kept as explicit physical breaks. The experimentally deposited single-domain binder (auth chain F, 126 aa, 133 heavy-atom contacts <4 A) is retained in its deposited pose.
- **prnp**：107-residue observed construct of Major prion protein (UniProt P04156) from PDB 4N9O auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain B, 124 aa, 103 heavy-atom contacts <4 A) is retained in its deposited pose.
- **tnfrsf1b**：169-residue observed construct of Tumor necrosis factor receptor superfamily member 1B (UniProt P20333) from PDB 9LQI auth chain C; continuous observed chain. The experimentally deposited single-domain binder (auth chain A, 120 aa, 100 heavy-atom contacts <4 A) is retained in its deposited pose.
- **dcx**：80-residue observed construct of Neuronal migration protein doublecortin (UniProt O43602) from PDB 5IP4 auth chain D; continuous observed chain. The experimentally deposited single-domain binder (auth chain B, 110 aa, 94 heavy-atom contacts <4 A) is retained in its deposited pose.

**本 wave 未制备的 4 条候选（如实记录）**

| 候选 | 源 PDB | 剔除原因 |
|---|---|---|
| `il2rb` | 7S2S | 两个 binder 拷贝（A/C）的沉积坐标都缺第 71 位残基；内部缺口不补不接，拿不到连续单域 |
| `tgfb2` | 8FXV | binder 链 B 缺第 101 位；同抗原另一 entry 8FXS 的 Nb9（D/E 链）另有 3 处内部缺口，同样不可用 |
| `ddr2` | 7AZB | binder 链 B 缺 47–52、76–77 两段 |
| `icoslg` | 6X4G | 该 entry 的 binder（链 N，实体 6X4G_3）是 **VNAR**（鲨鱼 IgNAR 单域，C 端为 `…GGGTVVTVN`、缺典型 FWR4），不是 IMGT 可整链编号的 VHH，ANARCII 编号覆盖不了整链 |

**说明与局限**

- 本 wave 全部使用**真实 A/B 实验姿态**（`seed_kind=experimental_cognate_single_domain_complex`），不是几何摆放、不是预测姿态。
- 抗原按沉积观测残基取用；未观测的内部缺口保留为**显式物理断裂**（`antigen_continuity.breaks`），不填补、不重连（mr1 2 处，serpine1/pcolce/cd8a 各 1 处，mageb1 4 处，cd1d 3 处）。
- B 链按 ANARCII 覆盖的单域边界裁去表达标签/多余末端：mr1 去 C 端 `LE`、mageb1 去 C 端 `SKG`；其余各条无裁除。裁掉残基记在各自 `provenance.json` 的 `binder_residues_trimmed_off`。
- 复合物所在 entry 的整体装配体（膜、糖链、额外亚基、辅因子）**未**包含；所取的抗原拷贝不代表完整生理装配体。tnfrsf1b 用的是单拷贝（169 aa 观测链），entry 里另一拷贝未被取用。
- `validated` 只代表工具兼容、输入检查通过，**不代表全原子完整、姿态合理或实验结合阳性**。缺失侧链重原子数见验证记录 `missing_sidechain_heavy_atoms`，没有静默补原子。
- 全部使用各自冻结的 target-only UniRef MSA（ColabFold 公共 API，`mode=all`，无配对 MSA/模板）；原始返回存 `_msa/msa-panel-extb-20261015.tar.gz`，批次记录 `_msa/msa-panel-extb-20261015.json`。该批次按 15 条 query 冻结（含上面 4 条未制备的候选），归档按 sha256 固定、未改写。
