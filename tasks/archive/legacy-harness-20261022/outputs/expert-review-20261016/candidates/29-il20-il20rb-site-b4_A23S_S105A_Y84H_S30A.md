# il20-il20rb-site / `b4_A23S_S105A_Y84H_S30A`

- **结论**：15/15 全部通过（run `20261015-il20-il20rb-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.6484）
- **完整证据**：`runs/20261015-il20-il20rb-sft-wave1-002/workers/route-b-conservative/reward-b4c/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCSASGDISAHPLMMYSLGWFRQAPGQGLEAVAAIDGDGSKTYYADSVKGRFTISRDNSKNTLHLQMNSLRAEDTAVYYCAAKKAYINVNPFDPSEYEYWGQGTLVTVS
```
- 与 seed 不等长（seed 127 aa / 本条 129 aa，相似度 0.65）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.22 | lt 6.0 | +63.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8493 | gt 0.23 | +269.3% |
| `external_plddt` | 0.9084 | ge 0.8 | +13.5% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.4585 | lt 8 | +44.3% |
| `ipsae` | 0.7372 | ge 0.6 | +22.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 53.33 | ge 45 | +18.5% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `external_ptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T11:04:19 | None | None | `workers/route-b-conservative/reward-b4c` | `workers/route-b-conservative/b4c-candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
