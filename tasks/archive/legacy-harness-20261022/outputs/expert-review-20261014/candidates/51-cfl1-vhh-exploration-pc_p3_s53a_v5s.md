# cfl1-vhh-exploration / `pc_p3_s53a_v5s`

- **结论**：15/15 全部通过（run `20261014-cfl1-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/conservative-opt/designs/pc_p3_s53a_v5s/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9474）
- **完整证据**：`runs/20261014-cfl1-vhh-night-r1b-001/workers/conservative-opt/reward-panel-C2/reward-report.json`

## 序列

```
QVQLSESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：6 处不同：V5S, S53A（CDR）, E57L（CDR）, A75S, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.01 | lt 6.0 | +49.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6648 | gt 0.23 | +189.0% |
| `external_plddt` | 0.9001 | ge 0.8 | +12.5% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 5.2774 | lt 8 | +34.0% |
| `ipsae` | 0.7092 | ge 0.6 | +18.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.6316 | ge 0.5 | +26.3% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 52.63 | ge 45 | +17.0% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_shape_comp`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:18:47 | None | None | `workers/conservative-opt/designs/pc_p3_s53a_v5s` | `None` |
| `reward` | cancelled | 2026-10-14T03:19:22 | None | None | `workers/conservative-opt/reward-panel-C2` | `workers/conservative-opt/candidates-panel-C2.json` |
| `reward` | completed | 2026-10-14T04:16:53 | None | None | `workers/conservative-opt/reward-panel-C2` | `workers/conservative-opt/candidates-panel-C2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
