# arc-nl-vhh-exploration / `seed-s02-mpnn-051`

- **结论**：15/15 全部通过（run `20261015-arc-nl-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（16 处突变；结构 `workers/route-b-conservative/newdesign/seed-s02-mpnn-051/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8968）
- **完整证据**：`runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-new-02/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSHFSAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGAATPLYPRDISNPANYDYWGQGTQVTVSS
```
- 与 seed 等长：16 处不同：R27S（CDR）, T28H（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, A97G（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, V105R（CDR）, K109N（CDR）, G110P（CDR）, Q111A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.22 | lt 6.0 | +63.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8087 | gt 0.23 | +251.6% |
| `external_plddt` | 0.9352 | ge 0.8 | +16.9% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.0707 | lt 8 | +61.6% |
| `ipsae` | 0.7855 | ge 0.6 | +30.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.7826 | ge 0.5 | +56.5% |
| `interface_shape_comp` | 0.76 | ge 0.6 | +26.7% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:17:21 | None | None | `workers/route-b-conservative/newdesign/seed-s02-mpnn-051` | `None` |
| `reward` | completed | 2026-10-15T14:14:03 | None | None | `workers/route-b-conservative/reward-new-02` | `workers/route-b-conservative/candidates-new-02.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
