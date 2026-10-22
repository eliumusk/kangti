# cfh-vhh-exploration / `c32kA-seed_311`

- **结论**：15/15 全部通过（run `20261015-cfh-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.7059）
- **完整证据**：`runs/20261015-cfh-vhh-sft-wave1b-001/workers/route-a-pose-anchored/reward-c32kA-s311/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGVSDFSKYSLGWFRQAPGQGLEAVAAISADGKETYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVWYCAAGEGEASMNPESYLYWGQGTLVTVS
```
- 与 seed 不等长（seed 132 aa / 本条 123 aa，相似度 0.71）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.59 | lt 6.0 | +6.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8032 | gt 0.23 | +249.2% |
| `external_plddt` | 0.9267 | ge 0.8 | +15.8% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.83 | ge 0.8 | +3.7% |
| `external_pae` | 4.9771 | lt 8 | +37.8% |
| `ipsae` | 0.7743 | ge 0.6 | +29.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.6842 | ge 0.5 | +36.8% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 52.63 | ge 45 | +17.0% |

**最脆弱的三条**（余量最小）：`external_ptm`, `sc_rmsd`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T15:45:28 | None | None | `workers/route-a-pose-anchored/reward-c32kA-s311` | `workers/route-a-pose-anchored/candidates-c32kA-s311.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
