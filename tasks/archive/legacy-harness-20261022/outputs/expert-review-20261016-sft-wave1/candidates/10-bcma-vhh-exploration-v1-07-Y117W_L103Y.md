# bcma-vhh-exploration / `v1-07-Y117W_L103Y`

- **结论**：15/15 全部通过（run `20261015-bcma-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/route-a-pose-anchored/work/design-v1-07-Y117W_L103Y/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6929）
- **完整证据**：`runs/20261015-bcma-vhh-sft-wave1b-001/workers/route-a-pose-anchored/reward-v1-sh3/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASISQETFSSYGMGWFRQAPGKGRELVAAISPDGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARAKPYGEGTPEDVKPDGSWTESAFDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 119 aa / 本条 135 aa，相似度 0.69）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.17 | lt 6.0 | +13.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6491 | gt 0.23 | +182.2% |
| `external_plddt` | 0.89 | ge 0.8 | +11.2% |
| `external_iptm` | 0.75 | ge 0.75 | +0.0% |
| `external_ptm` | 0.84 | ge 0.8 | +5.0% |
| `external_pae` | 5.6813 | lt 8 | +29.0% |
| `ipsae` | 0.6134 | ge 0.6 | +2.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 11 | ge 1 | +1000.0% |
| `percent_interface_cdr` | 0.9286 | ge 0.5 | +85.7% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_iptm`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:20:24 | None | None | `workers/route-a-pose-anchored/work/design-v1-07-Y117W_L103Y` | `None` |
| `reward` | completed | 2026-10-15T13:27:00 | None | None | `workers/route-a-pose-anchored/reward-v1-sh3` | `workers/route-a-pose-anchored/candidates/v1-sh3.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
