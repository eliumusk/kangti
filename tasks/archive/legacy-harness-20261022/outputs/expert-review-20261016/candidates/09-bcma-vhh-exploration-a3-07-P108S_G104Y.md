# bcma-vhh-exploration / `a3-07-P108S_G104Y`

- **结论**：15/15 全部通过（run `20261015-bcma-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/route-a-pose-anchored/work/design-a3-07-P108S+G104Y/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6929）
- **完整证据**：`runs/20261015-bcma-vhh-sft-wave1-002/workers/route-a-pose-anchored/reward-a3-b1/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASISQETFSSYGMGWFRQAPGKGRELVAAISPDGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARAKPLYEGTSEDVKPDGSYTESAFDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 119 aa / 本条 135 aa，相似度 0.69）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.67 | lt 6.0 | +55.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6205 | gt 0.23 | +169.8% |
| `external_plddt` | 0.892 | ge 0.8 | +11.5% |
| `external_iptm` | 0.81 | ge 0.75 | +8.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.4043 | lt 8 | +32.4% |
| `ipsae` | 0.7222 | ge 0.6 | +20.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 11 | ge 1 | +1000.0% |
| `percent_interface_cdr` | 0.8846 | ge 0.5 | +76.9% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:37:55 | None | None | `workers/route-a-pose-anchored/work/design-a3-07-P108S+G104Y` | `None` |
| `reward` | completed | 2026-10-15T10:49:35 | None | None | `workers/route-a-pose-anchored/reward-a3-b1` | `workers/route-a-pose-anchored/candidates/a3-b1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
