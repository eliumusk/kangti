# egfr-vhh-exploration / `b6-Q39F-K87R`

- **结论**：15/15 全部通过（run `20261014-egfr-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/cons-opt/designs/b6-Q39F-K87R/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9016）
- **完整证据**：`runs/20261014-egfr-vhh-night-r1a-001/workers/cons-opt/reward-batch9/reward-report.json`

## 序列

```
QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV
```
- 与 seed 等长：13 处不同：R27D（CDR）, S31P（CDR）, Q39F, R54D（CDR）, D56S（CDR）, S57K（CDR）, K87R, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, Y109S（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.2 | lt 6.0 | +63.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7687 | gt 0.23 | +234.2% |
| `external_plddt` | 0.926 | ge 0.8 | +15.8% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.3422 | lt 8 | +45.7% |
| `ipsae` | 0.7384 | ge 0.6 | +23.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.8235 | ge 0.5 | +64.7% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.31 | le 0.4 | +22.5% |
| `interface_hydrophobicity` | 52.94 | ge 45 | +17.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:34:54 | None | None | `workers/cons-opt/designs/b6-Q39F-K87R` | `None` |
| `reward` | completed | 2026-10-14T03:35:07 | None | None | `workers/cons-opt/reward-batch9` | `workers/cons-opt/candidates-batch9.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
