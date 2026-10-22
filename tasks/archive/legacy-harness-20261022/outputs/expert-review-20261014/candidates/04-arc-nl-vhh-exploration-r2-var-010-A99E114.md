# arc-nl-vhh-exploration / `r2-var-010-A99E114`

- **结论**：15/15 全部通过（run `20261003-arc-nl-vhh-panel50-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（15 处突变；结构 `design-r2-var-010-A99E114/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8889）
- **完整证据**：`runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGDTFAAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPVDISNPENYEYWGQGTQVTVSS
```
- 与 seed 等长：15 处不同：R27D（CDR）, S30A（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, K109N（CDR）, G110P（CDR）, Q111E（CDR）, D114E（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.83 | lt 6.0 | +52.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8429 | gt 0.23 | +266.5% |
| `external_plddt` | 0.9369 | ge 0.8 | +17.1% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.1829 | lt 8 | +60.2% |
| `ipsae` | 0.7699 | ge 0.6 | +28.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.76 | ge 0.5 | +52.0% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 52.0 | ge 45 | +15.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-03T11:42:01 | 3.849 | None | `design-r2-var-010-A99E114` | `None` |
| `reward` | completed | 2026-10-03T11:42:26 | 872.342 | 4 | `reward-panel2` | `round2-candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
