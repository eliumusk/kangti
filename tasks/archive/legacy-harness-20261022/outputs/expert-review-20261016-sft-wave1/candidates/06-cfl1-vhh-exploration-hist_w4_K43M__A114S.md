# cfl1-vhh-exploration / `hist_w4_K43M__A114S`

- **结论**：15/15 全部通过（run `20261015-cfl1-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/designs/hist_w4_K43M__A114S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9474）
- **完整证据**：`runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeB-conservative/reward-s1b/reward-report.json`

## 序列

```
QVQLVESGGGLVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGMEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSS
```
- 与 seed 等长：6 处不同：K43M, E57L（CDR）, A75S, V99I（CDR）, E102Q（CDR）, A114S

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.42 | lt 6.0 | +76.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6548 | gt 0.23 | +184.7% |
| `external_plddt` | 0.9006 | ge 0.8 | +12.6% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 5.4359 | lt 8 | +32.1% |
| `ipsae` | 0.7087 | ge 0.6 | +18.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 1 | ge 1 | +0.0% |
| `percent_interface_cdr` | 0.5789 | ge 0.5 | +15.8% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 47.37 | ge 45 | +5.3% |

**最脆弱的三条**（余量最小）：`cdr3_hotspot_contacts`, `surface_hydrophobicity`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:20:05 | None | None | `workers/routeB-conservative/designs/hist_w4_K43M__A114S` | `None` |
| `reward` | waiting_gpu | 2026-10-15T13:32:28 | None | None | `workers/routeB-conservative/reward-s1b` | `workers/routeB-conservative/candidates-s1b.json` |
| `reward` | cancelled | 2026-10-15T13:38:26 | None | None | `workers/routeB-conservative/reward-s1b` | `workers/routeB-conservative/candidates-s1b.json` |
| `reward` | completed | 2026-10-15T13:41:13 | None | None | `workers/routeB-conservative/reward-s1b` | `workers/routeB-conservative/candidates-s1b.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
