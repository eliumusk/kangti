# il15-vhh-exploration / `ih-tri-res-001-CONSOPT-V2`

- **结论**：15/15 全部通过（run `20261015-il15-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/gen-anchored/design-ih-tri-res-001/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6585）
- **完整证据**：`runs/20261015-il15-vhh-sft-wave1b-001/workers/cons-opt/reward-r8/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGGDFSTYSLGWFRQAPGQGLEAVAAISSDGTKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCAAVKSKDIKPGVPALYKYWGQGTLVTVS
```
- 与 seed 不等长（seed 122 aa / 本条 124 aa，相似度 0.66）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.86 | lt 6.0 | +69.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7707 | gt 0.23 | +235.1% |
| `external_plddt` | 0.9118 | ge 0.8 | +14.0% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.7872 | lt 8 | +40.2% |
| `ipsae` | 0.6268 | ge 0.6 | +4.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 0.9412 | ge 0.5 | +88.2% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 52.94 | ge 45 | +17.6% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_ptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:43:11 | None | None | `workers/gen-anchored/design-ih-tri-res-001` | `None` |
| `reward` | completed | 2026-10-15T14:58:25 | None | None | `workers/cons-opt/reward-r8` | `workers/cons-opt/lane-r8.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
