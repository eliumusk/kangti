# cfh-vhh-exploration / `k95wC-seed_57`

- **结论**：15/15 全部通过（run `20261015-cfh-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.7137）
- **完整证据**：`runs/20261015-cfh-vhh-sft-wave1b-001/workers/route-a-pose-anchored/reward-k95wC-s57/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGVSDFSTYSLGWFRQAPGQGLEAVAAISADGKETYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVWYCAAGEGEVSMNPESYLYWGQGTLVTVS
```
- 与 seed 不等长（seed 132 aa / 本条 123 aa，相似度 0.71）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.52 | lt 6.0 | +8.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7292 | gt 0.23 | +217.0% |
| `external_plddt` | 0.9183 | ge 0.8 | +14.8% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.82 | ge 0.8 | +2.5% |
| `external_pae` | 5.3566 | lt 8 | +33.0% |
| `ipsae` | 0.711 | ge 0.6 | +18.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.7222 | ge 0.5 | +44.4% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `sc_rmsd`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T15:07:33 | None | None | `workers/route-a-pose-anchored/reward-k95wC-s57` | `workers/route-a-pose-anchored/candidates-k95wC-s57.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
