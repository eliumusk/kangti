# idi2-vhh-exploration / `r8_w116_13_D110L`

- **结论**：15/15 全部通过（run `20261015-idi2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-cons-opt/designs/r8_w116_13_D110L/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9701）
- **完整证据**：`runs/20261015-idi2-vhh-sft-wave1b-001/workers/route-b-cons-opt/reward-r8/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDLVKWFLEKESGFDYWGQGTQVTVSS
```
- 与 seed 等长：4 处不同：D110L（CDR）, T118E（CDR）, S120G（CDR）, W121F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.2 | lt 6.0 | +63.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8466 | gt 0.23 | +268.1% |
| `external_plddt` | 0.9113 | ge 0.8 | +13.9% |
| `external_iptm` | 0.89 | ge 0.75 | +18.7% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.5103 | lt 8 | +31.1% |
| `ipsae` | 0.7786 | ge 0.6 | +29.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 52.63 | ge 45 | +17.0% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:05:14 | None | None | `workers/route-b-cons-opt/designs/r8_w116_13_D110L` | `None` |
| `reward` | completed | 2026-10-15T14:27:14 | None | None | `workers/route-b-cons-opt/reward-r8` | `workers/route-b-cons-opt/batch-r8.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
