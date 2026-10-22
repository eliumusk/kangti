# arc-nl-vhh-exploration / `seed-s03-mpnn-037`

- **结论**：15/15 全部通过（run `20261015-arc-nl-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（16 处突变；结构 `workers/route-b-conservative/newdesign/seed-s03-mpnn-037/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8889）
- **完整证据**：`runs/20261015-arc-nl-vhh-sft-wave1b-001/workers/route-b-conservative/reward-new-02/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSHFSAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPRDISDPANYSYWGQGTQVTVSS
```
- 与 seed 等长：16 处不同：R27S（CDR）, T28H（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, V105R（CDR）, K109D（CDR）, G110P（CDR）, Q111A（CDR）, D114S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.17 | lt 6.0 | +63.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8091 | gt 0.23 | +251.8% |
| `external_plddt` | 0.9372 | ge 0.8 | +17.1% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.0517 | lt 8 | +61.9% |
| `ipsae` | 0.7872 | ge 0.6 | +31.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.7391 | ge 0.5 | +47.8% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 12.0 | ge 3 | +300.0% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:21:23 | None | None | `workers/route-b-conservative/newdesign/seed-s03-mpnn-037` | `None` |
| `reward` | completed | 2026-10-15T14:14:03 | None | None | `workers/route-b-conservative/reward-new-02` | `workers/route-b-conservative/candidates-new-02.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
