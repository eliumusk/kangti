# cfl1-vhh-exploration / `rb2_p3_l11s__A114S__G66S`

- **结论**：15/15 全部通过（run `20261015-cfl1-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/designs/rb2_p3_l11s__A114S__G66S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9211）
- **完整证据**：`runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeB-conservative/reward-s2b/reward-report.json`

## 序列

```
QVQLSESGGGSVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHGQLTWYADSVKSRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSS
```
- 与 seed 等长：9 处不同：V5S, L11S, S53A（CDR）, E57L（CDR）, G66S, A75S, V99I（CDR）, E102Q（CDR）, A114S

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.03 | lt 6.0 | +49.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6858 | gt 0.23 | +198.2% |
| `external_plddt` | 0.908 | ge 0.8 | +13.5% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.198 | lt 8 | +35.0% |
| `ipsae` | 0.7292 | ge 0.6 | +21.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.6 | ge 0.5 | +20.0% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:01:23 | None | None | `workers/routeB-conservative/designs/rb2_p3_l11s__A114S__G66S` | `None` |
| `reward` | completed | 2026-10-15T14:02:30 | None | None | `workers/routeB-conservative/reward-s2b` | `workers/routeB-conservative/candidates-s2b.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
