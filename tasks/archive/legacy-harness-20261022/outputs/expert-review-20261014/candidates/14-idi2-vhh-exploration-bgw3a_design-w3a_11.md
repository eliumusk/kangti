# idi2-vhh-exploration / `bgw3a_design-w3a_11`

- **结论**：15/15 全部通过（run `20261014-idi2-vhh-panel2-001`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgw3a`（来源 `workers/alt-gen/t-w3a/intermediate_designs/design-w3a_11.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9552）
- **完整证据**：`runs/20261014-idi2-vhh-panel2-001/workers/alt-gen/reward-s5b/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSAMADIASYLEKTSSWDYWGQGTQVTVSS
```
- 与 seed 等长：6 处不同：L108M（CDR）, D109A（CDR）, V111I（CDR）, K112A（CDR）, W113S（CDR）, F114Y（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.21 | lt 6.0 | +63.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7512 | gt 0.23 | +226.6% |
| `external_plddt` | 0.9021 | ge 0.8 | +12.8% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 6.1076 | lt 8 | +23.7% |
| `ipsae` | 0.694 | ge 0.6 | +15.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.63 | ge 0.6 | +5.0% |
| `interface_hbonds` | 13.0 | ge 3 | +333.3% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `interface_shape_comp`, `external_ptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261014-idi2-vhh-panel2-001/workers/alt-gen/candidate-provenance-bgw3a.json`：arm = `bgw3a`；source = `workers/alt-gen/t-w3a/intermediate_designs/design-w3a_11.cif`；mutations = `L108M, D109A, V111I, K112A, W113S, F114Y`；pdb_sha256 = `5732843e7fae86c1f47015579c9a9725c826323b5b1e4310973241a5afe2821e`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T03:39:42 | None | None | `workers/alt-gen/reward-s5b` | `workers/alt-gen/batch-5.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
