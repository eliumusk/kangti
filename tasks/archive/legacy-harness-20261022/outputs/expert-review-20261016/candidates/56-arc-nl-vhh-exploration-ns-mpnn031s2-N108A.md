# arc-nl-vhh-exploration / `ns-mpnn031s2-N108A`

- **结论**：15/15 全部通过（run `20261014-arc-nl-vhh-night-r1a-002`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.881）
- **完整证据**：`runs/20261014-arc-nl-vhh-night-r1a-002/workers/route-b-conservative/reward-cand-m3_01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGDSFSAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGAATPLYPRDIANPENYEYWGQGTQVTVSS
```
- 与 seed 等长：18 处不同：R27D（CDR）, T28S（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, A97G（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, V105R（CDR）, S108A（CDR）, K109N（CDR）, G110P（CDR）, Q111E（CDR）, D114E（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.59 | lt 6.0 | +56.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8601 | gt 0.23 | +274.0% |
| `external_plddt` | 0.9328 | ge 0.8 | +16.6% |
| `external_iptm` | 0.92 | ge 0.75 | +22.7% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.2014 | lt 8 | +60.0% |
| `ipsae` | 0.811 | ge 0.6 | +35.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.7917 | ge 0.5 | +58.3% |
| `interface_shape_comp` | 0.78 | ge 0.6 | +30.0% |
| `interface_hbonds` | 19.0 | ge 3 | +533.3% |
| `surface_hydrophobicity` | 0.31 | le 0.4 | +22.5% |
| `interface_hydrophobicity` | 54.17 | ge 45 | +20.4% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `interface_hydrophobicity`

## 生成记录（worker 自己留的来源文件）

`runs/20261014-arc-nl-vhh-night-r1a-002/workers/route-b-conservative/newsp_provenance.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T05:37:38 | None | None | `workers/route-b-conservative/new-sp/design-ns-mpnn031s2-N108A` | `None` |
| `reward` | completed | 2026-10-14T06:44:24 | None | None | `workers/route-b-conservative/reward-cand-m3_01` | `workers/route-b-conservative/cand-m3_01.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
