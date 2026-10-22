# hsa-d2-vhh-exploration / `cdr3_m004`

- **结论**：15/15 全部通过（run `20261002-hsa-d2-vhh-expand-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（6 处突变；结构 `workers/cdr3/design_m004/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.959）
- **完整证据**：`runs/20261002-hsa-d2-vhh-expand-001/workers/cdr3/reward_m004/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCTASGYMSSTYYMAWFRQPPGKGLEGVALISPYGGATNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCAMGSTLSNSASNYRYWGQGTLVTVSS
```
- 与 seed 等长：6 处不同：A98M（CDR）, T103S（CDR）, M104N（CDR）, V105S（CDR）, V106A（CDR）, A107S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.62 | lt 6.0 | +73.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8524 | gt 0.23 | +270.6% |
| `external_plddt` | 0.9147 | ge 0.8 | +14.3% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 4.3355 | lt 8 | +45.8% |
| `ipsae` | 0.8265 | ge 0.6 | +37.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-02T22:59:38 | 4.047 | None | `workers/cdr3/design_m004` | `None` |
| `reward` | completed | 2026-10-02T23:00:00 | 190.583 | 6 | `workers/cdr3/reward_m004` | `workers/cdr3/candidates_round1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
