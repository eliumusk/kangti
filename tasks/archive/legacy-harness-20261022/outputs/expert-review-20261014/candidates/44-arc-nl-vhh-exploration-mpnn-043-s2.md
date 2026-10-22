# arc-nl-vhh-exploration / `mpnn-043-s2`

- **结论**：15/15 全部通过（run `20261013-arc-nl-vhh-panel10-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（15 处突变；结构 `workers/gen-boltzgen/mpnn2-design-mpnn-043/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8889）
- **完整证据**：`runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/reward-H03/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGDHFSAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAASTPLYPVDISNPENYQYWGQGTQVTVSS
```
- 与 seed 等长：15 处不同：R27D（CDR）, T28H（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, R99S（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, K109N（CDR）, G110P（CDR）, Q111E（CDR）, D114Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.24 | lt 6.0 | +62.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8216 | gt 0.23 | +257.2% |
| `external_plddt` | 0.9366 | ge 0.8 | +17.1% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.0734 | lt 8 | +61.6% |
| `ipsae` | 0.7671 | ge 0.6 | +27.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.7391 | ge 0.5 | +47.8% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-13T12:57:39 | None | None | `workers/gen-boltzgen/mpnn2-design-mpnn-043` | `None` |
| `reward` | waiting_gpu | 2026-10-13T12:59:49 | None | None | `workers/gen-boltzgen/reward-H03` | `workers/gen-boltzgen/cand_h_mpnn2_03.json` |
| `reward` | completed | 2026-10-13T13:23:40 | None | None | `workers/gen-boltzgen/reward-H03` | `workers/gen-boltzgen/cand_h_mpnn2_03.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
