# idi2-vhh-exploration / `bgw114_design-w114_06`

- **结论**：15/15 全部通过（run `20261013-idi2-vhh-panel2-003`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgw114`（来源 `workers/bg-win/t-w114/intermediate_designs/design-w114_06.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9851）
- **完整证据**：`runs/20261013-idi2-vhh-panel2-003/workers/bg-win/reward-2/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKPSAWDYWGQGTQVTVSS
```
- 与 seed 等长：2 处不同：T118P（CDR）, S120A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.13 | lt 6.0 | +64.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.871 | gt 0.23 | +278.7% |
| `external_plddt` | 0.9119 | ge 0.8 | +14.0% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.6137 | lt 8 | +29.8% |
| `ipsae` | 0.7639 | ge 0.6 | +27.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-idi2-vhh-panel2-003/workers/bg-win/candidate-provenance-all.json`：arm = `bgw114`；source = `workers/bg-win/t-w114/intermediate_designs/design-w114_06.cif`；mutations = `T118P, S120A`；pdb_sha256 = `3c6360729ab3628a8d1e654ed9495fbf3bd2649f03354bba9182fbae3158b832`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T19:50:09 | None | None | `workers/bg-win/reward-2` | `workers/bg-win/batch-2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
