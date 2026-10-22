# idi2-vhh-exploration / `bgw115_design-w115_09`

- **结论**：15/15 全部通过（run `20261014-idi2-vhh-panel2-001`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgw115`（来源 `workers/bg-scale/t-w115/intermediate_designs/design-w115_09.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9701）
- **完整证据**：`runs/20261014-idi2-vhh-panel2-001/workers/bg-scale/reward-2/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKEAAFDYWGQGTQVTVSS
```
- 与 seed 等长：4 处不同：T118E（CDR）, S119A（CDR）, S120A（CDR）, W121F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.81 | lt 6.0 | +69.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8778 | gt 0.23 | +281.7% |
| `external_plddt` | 0.9136 | ge 0.8 | +14.2% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.5624 | lt 8 | +30.5% |
| `ipsae` | 0.7811 | ge 0.6 | +30.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261014-idi2-vhh-panel2-001/workers/bg-scale/candidate-provenance-all.json`：arm = `bgw115`；source = `workers/bg-scale/t-w115/intermediate_designs/design-w115_09.cif`；mutations = `T118E, S119A, S120A, W121F`；pdb_sha256 = `bd9ac1ae3d2571fbfe45d534186c7d3c61a62f8eb6d2e3c8bc1cdca7a66b1efe`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | cancelled | 2026-10-14T01:57:01 | None | None | `workers/bg-scale/reward-2` | `workers/bg-scale/batch-2.json` |
| `reward` | completed | 2026-10-14T02:52:08 | None | None | `workers/bg-scale/reward-2` | `workers/bg-scale/batch-2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
