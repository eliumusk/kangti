# cfl1-vhh-exploration / `t2_e44q_h31y_t58v_a75s`

- **结论**：15/15 全部通过（run `20261008-cfl1-diagnosis-a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（4 处突变；结构 `workers/interface_analysis/task02/designs/t2_e44q_h31y_t58v_a75s/fixed_antigen_design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9649）
- **完整证据**：`runs/20261008-cfl1-diagnosis-a-001/workers/interface_analysis/task02/reward_batch_2/reward-report.json`

## 序列

```
QVQLVESGGGLVQAGGSLRLSCAASGFPVNYRTMAWYRQAPGKQREWVAAIESHGQEVWYADSVKGRFTISRDNSKNTVYLQMNSLKPEDTAVYYCVRVGAEYVGQGTQVTVSA
```
- 与 seed 等长：4 处不同：H31Y（CDR）, E44Q, T58V（CDR）, A75S

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.04 | lt 6.0 | +66.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5401 | gt 0.23 | +134.8% |
| `external_plddt` | 0.8829 | ge 0.8 | +10.4% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.9429 | lt 8 | +25.7% |
| `ipsae` | 0.668 | ge 0.6 | +11.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 1 | ge 1 | +0.0% |
| `percent_interface_cdr` | 0.6 | ge 0.5 | +20.0% |
| `interface_shape_comp` | 0.64 | ge 0.6 | +6.7% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 55.0 | ge 45 | +22.2% |

**最脆弱的三条**（余量最小）：`cdr3_hotspot_contacts`, `surface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-08T06:41:00 | 3.858 | None | `workers/interface_analysis/task02/designs/t2_e44q_h31y_t58v_a75s` | `None` |
| `reward` | completed | 2026-10-08T06:44:38 | 698.094 | 0 | `workers/interface_analysis/task02/reward_batch_2` | `workers/interface_analysis/task02/candidates_batch_2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
