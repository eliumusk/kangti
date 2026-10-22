# pdl1-vhh-exploration / `r1a-p2-hT10-s32-027-m3`

- **结论**：15/15 全部通过（run `20261014-pdl1-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（6 处突变；结构 `workers/conservative-opt/designs/r1a-p2-hT10-s32-027-m3/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.5591）
- **完整证据**：`runs/20261014-pdl1-vhh-night-r1a-001/workers/conservative-opt/reward-T-p2-fresh027/reward-report.json`

## 序列

```
GVTLTESGGSTVSPGGSLTLSCSLSGPFSARRCVAWYRQSPGQSLTLVAKIDLATGTTSISPSVASRFSISSNSSKTTVYLNMSNLTPEDTATYYCAANSMQLPACLLVDHPGAYEHWGQSTQVTVS
```
- 与 seed 等长：55 处不同：Q1G, Q3T, Q5T, G10S, L11T, Q13S, R19T, A23S, A24L, K27P（CDR）, M28F（CDR）, S30A（CDR）, M34V, F37Y, A40S, K43Q, E44S, R45L, E46T, R47L, L51I（CDR）, L52D（CDR）, T53L（CDR）, T54A（CDR）, S55T（CDR）, S57T（CDR）, Y59S, L60I, A61S, D62P, K65A, G66S, T69S, Q72S, N74S, A75S, S77T, Q82N, N84S, S85N, K87T, M93T, D99N（CDR）, F101M（CDR）, E102Q（CDR）, D103L（CDR）, T105A（CDR）, T107L（CDR）, T110D（CDR）, S111H（CDR）, S112P（CDR）, F115Y（CDR）, Q116E（CDR）, Y117H（CDR）, G121S

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.92 | lt 6.0 | +68.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7606 | gt 0.23 | +230.7% |
| `external_plddt` | 0.929 | ge 0.8 | +16.1% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 3.8759 | lt 8 | +51.6% |
| `ipsae` | 0.6409 | ge 0.6 | +6.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.95 | ge 0.5 | +90.0% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 4.0 | ge 3 | +33.3% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 55.0 | ge 45 | +22.2% |

**最脆弱的三条**（余量最小）：`ipsae`, `interface_shape_comp`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:00:58 | None | None | `workers/conservative-opt/designs/r1a-p2-hT10-s32-027-m3` | `None` |
| `reward` | completed | 2026-10-14T03:16:01 | None | None | `workers/conservative-opt/reward-T-p2-fresh027` | `workers/conservative-opt/batches/p2-fresh-027.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
