# cfl1-vhh-exploration / `q_l11_g15_g16`

- **结论**：15/15 全部通过（run `20261014-cfl1-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/_main/panel-Q/designs/q_l11_g15_g16/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9298）
- **完整证据**：`runs/20261014-cfl1-vhh-night-r1b-001/workers/_main/panel-Q/reward-02/reward-report.json`

## 序列

```
QVQLSESGGGSVQASSSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：8 处不同：V5S, L11S, G15S, G16S, S53A（CDR）, E57L（CDR）, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.93 | lt 6.0 | +51.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6655 | gt 0.23 | +189.3% |
| `external_plddt` | 0.9053 | ge 0.8 | +13.2% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 5.2002 | lt 8 | +35.0% |
| `ipsae` | 0.7162 | ge 0.6 | +19.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.65 | ge 0.5 | +30.0% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T04:19:04 | None | None | `workers/_main/panel-Q/designs/q_l11_g15_g16` | `None` |
| `reward` | completed | 2026-10-14T04:19:19 | None | None | `workers/_main/panel-Q/reward-02` | `workers/_main/panel-Q/candidates-2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
