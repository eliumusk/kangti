# cfl1-vhh-exploration / `s001fix_003`

- **结论**：15/15 全部通过（run `20261014-cfl1-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9649）
- **完整证据**：`runs/20261014-cfl1-vhh-night-r1a-001/workers/routeA-generative/reward-08/reward-report.json`

## 序列

```
QVQLVESGGGQVQAGGSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：4 处不同：L11Q, E57L（CDR）, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.84 | lt 6.0 | +69.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6466 | gt 0.23 | +181.1% |
| `external_plddt` | 0.8998 | ge 0.8 | +12.5% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.3006 | lt 8 | +33.7% |
| `ipsae` | 0.711 | ge 0.6 | +18.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.5714 | ge 0.5 | +14.3% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 47.62 | ge 45 | +5.8% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T03:07:14 | None | None | `workers/routeA-generative/reward-08` | `workers/routeA-generative/candidates-batch-08.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
