# cfl1-vhh-exploration / `hist_q_l11_g15_g16__G55S`

- **结论**：15/15 全部通过（run `20261015-cfl1-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/designs/hist_q_l11_g15_g16__G55S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9211）
- **完整证据**：`runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeB-conservative/reward-s5a/reward-report.json`

## 序列

```
QVQLSESGGGSVQASSSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHSQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：9 处不同：V5S, L11S, G15S, G16S, S53A（CDR）, G55S（CDR）, E57L（CDR）, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.12 | lt 6.0 | +48.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6939 | gt 0.23 | +201.7% |
| `external_plddt` | 0.9079 | ge 0.8 | +13.5% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.0414 | lt 8 | +37.0% |
| `ipsae` | 0.728 | ge 0.6 | +21.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.619 | ge 0.5 | +23.8% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 52.38 | ge 45 | +16.4% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:34:20 | None | None | `workers/routeB-conservative/designs/hist_q_l11_g15_g16__G55S` | `None` |
| `reward` | completed | 2026-10-15T14:34:48 | None | None | `workers/routeB-conservative/reward-s5a` | `workers/routeB-conservative/candidates-s5a.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
