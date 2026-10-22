# egfr-vhh-exploration / `b2t-S11T-A75S-K87R`

- **结论**：15/15 全部通过（run `20261014-egfr-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/cons-opt/designs/b2t-S11T-A75S-K87R/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8934）
- **完整证据**：`runs/20261014-egfr-vhh-night-r1a-001/workers/cons-opt/reward-batch9/reward-report.json`

## 序列

```
QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV
```
- 与 seed 等长：14 处不同：S11T, R27D（CDR）, S31P（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, A75S, K87R, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, Y109S（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.43 | lt 6.0 | +59.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7383 | gt 0.23 | +221.0% |
| `external_plddt` | 0.9276 | ge 0.8 | +15.9% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.4681 | lt 8 | +44.1% |
| `ipsae` | 0.696 | ge 0.6 | +16.0% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.7 | ge 0.5 | +40.0% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.27 | le 0.4 | +32.5% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_ptm`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:34:22 | None | None | `workers/cons-opt/designs/b2t-S11T-A75S-K87R` | `None` |
| `reward` | completed | 2026-10-14T03:35:07 | None | None | `workers/cons-opt/reward-batch9` | `workers/cons-opt/candidates-batch9.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
