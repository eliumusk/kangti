# idi2-vhh-exploration / `bgw115_design-w115_4`

- **结论**：15/15 全部通过（run `20261014-idi2-vhh-panel2-001`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgw115`（来源 `workers/bg-scale/t-smoke/intermediate_designs/design-w115_4.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9701）
- **完整证据**：`runs/20261014-idi2-vhh-panel2-001/workers/bg-scale/reward-90/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLSRPSAFDYWGQGTQVTVSS
```
- 与 seed 等长：5 处不同：E116S（CDR）, K117R（CDR）, T118P（CDR）, S120A（CDR）, W121F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.0 | lt 6.0 | +66.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8754 | gt 0.23 | +280.6% |
| `external_plddt` | 0.9142 | ge 0.8 | +14.3% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.3355 | lt 8 | +33.3% |
| `ipsae` | 0.807 | ge 0.6 | +34.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 12.0 | ge 3 | +300.0% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `interface_hydrophobicity`, `external_ptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261014-idi2-vhh-panel2-001/workers/bg-scale/candidate-provenance-all.json`：arm = `bgw115`；source = `workers/bg-scale/t-smoke/intermediate_designs/design-w115_4.cif`；mutations = `E116S, K117R, T118P, S120A, W121F`；pdb_sha256 = `4f5c7d130b131ffb171c51b167b7022036acdfc939aae9c6ee0e611ea35e1284`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T02:10:56 | None | None | `workers/bg-scale/reward-90` | `workers/bg-scale/batch-90.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
