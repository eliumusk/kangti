# idi2-vhh-exploration / `bgw115r2_design-w115r2_05`

- **结论**：15/15 全部通过（run `20261013-idi2-vhh-panel2-004`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgw115r2`（来源 `workers/bg-scale/t-w115r2/intermediate_designs/design-w115r2_05.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9627）
- **完整证据**：`runs/20261013-idi2-vhh-panel2-004/workers/bg-scale/reward-95/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLKKDAAFDYWGQGTQVTVSS
```
- 与 seed 等长：5 处不同：E116K（CDR）, T118D（CDR）, S119A（CDR）, S120A（CDR）, W121F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.63 | lt 6.0 | +56.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8716 | gt 0.23 | +279.0% |
| `external_plddt` | 0.9135 | ge 0.8 | +14.2% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.6066 | lt 8 | +29.9% |
| `ipsae` | 0.7762 | ge 0.6 | +29.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 13 | ge 1 | +1200.0% |
| `percent_interface_cdr` | 0.9524 | ge 0.5 | +90.5% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 52.38 | ge 45 | +16.4% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `external_plddt`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-idi2-vhh-panel2-004/workers/bg-scale/candidate-provenance-all.json`：arm = `bgw115r2`；source = `workers/bg-scale/t-w115r2/intermediate_designs/design-w115r2_05.cif`；mutations = `E116K, T118D, S119A, S120A, W121F`；pdb_sha256 = `a590cf38c95417ed9d1bea541956246d9c63e9c9db2fb116236fefa587212a76`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T00:32:21 | None | None | `workers/bg-scale/reward-95` | `workers/bg-scale/batch-95.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
