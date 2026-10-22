# cfl1-vhh-exploration / `k43m_g16s__G15S__L11S`

- **结论**：15/15 全部通过（run `20261015-cfl1-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/designs/k43m_g16s__G15S__L11S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9298）
- **完整证据**：`runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeB-conservative/reward-s2a/reward-report.json`

## 序列

```
QVQLVESGGGSVQASSSLRLSCAASGFPVNHRTMAWYRQAPGMEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：8 处不同：L11S, G15S, G16S, K43M, E57L（CDR）, A75S, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.93 | lt 6.0 | +67.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6478 | gt 0.23 | +181.7% |
| `external_plddt` | 0.9005 | ge 0.8 | +12.6% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.3999 | lt 8 | +32.5% |
| `ipsae` | 0.715 | ge 0.6 | +19.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.6111 | ge 0.5 | +22.2% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:00:06 | None | None | `workers/routeB-conservative/designs/k43m_g16s__G15S__L11S` | `None` |
| `reward` | completed | 2026-10-15T14:02:30 | None | None | `workers/routeB-conservative/reward-s2a` | `workers/routeB-conservative/candidates-s2a.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
