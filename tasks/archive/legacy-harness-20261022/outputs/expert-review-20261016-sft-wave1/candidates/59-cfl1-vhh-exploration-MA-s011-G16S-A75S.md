# cfl1-vhh-exploration / `MA-s011-G16S-A75S`

- **结论**：15/15 全部通过（run `20261015-cfl1-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（6 处突变；结构 `workers/routeA-genanchor/designs/MA-s011-G16S-A75S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9474）
- **完整证据**：`runs/20261015-cfl1-vhh-sft-wave1-002/workers/routeA-genanchor/reward-main-B/reward-report.json`

## 序列

```
QVQLVESGGGLVQAGSSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIESHGQLTWYADSVKGRFTISRDNSKNTVTLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：6 处不同：G16S, E57L（CDR）, A75S, Y80T, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.91 | lt 6.0 | +68.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.602 | gt 0.23 | +161.7% |
| `external_plddt` | 0.8905 | ge 0.8 | +11.3% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 5.7608 | lt 8 | +28.0% |
| `ipsae` | 0.6741 | ge 0.6 | +12.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.6111 | ge 0.5 | +22.2% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:40:28 | None | None | `workers/routeA-genanchor/designs/MA-s011-G16S-A75S` | `None` |
| `reward` | completed | 2026-10-15T10:43:37 | None | None | `workers/routeA-genanchor/reward-main-B` | `workers/routeA-genanchor/candidates-main-B.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T10:39:05 | `tools.py design` | `cat > /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1-002/workers/routeA-genanchor/scripts/build_main.py <<'PYEOF' """Route A main batch: proven 15/15 pa` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
