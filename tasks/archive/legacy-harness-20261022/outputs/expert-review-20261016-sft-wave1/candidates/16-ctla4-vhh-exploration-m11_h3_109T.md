# ctla4-vhh-exploration / `m11_h3_109T`

- **结论**：15/15 全部通过（run `20261015-ctla4-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/design-g4/m11_h3_109T/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.936）
- **完整证据**：`runs/20261015-ctla4-vhh-sft-wave1b-001/workers/routeB-conservative/reward-04/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGAGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRTPSGYSVWGQGTQVTVS
```
- 与 seed 等长：8 处不同：T56A（CDR）, A98S（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109T（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.54 | lt 6.0 | +74.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7109 | gt 0.23 | +209.1% |
| `external_plddt` | 0.9052 | ge 0.8 | +13.1% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.2195 | lt 8 | +34.8% |
| `ipsae` | 0.6134 | ge 0.6 | +2.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.8 | ge 0.5 | +60.0% |
| `interface_shape_comp` | 0.76 | ge 0.6 | +26.7% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:33:17 | None | None | `workers/routeB-conservative/design-g4/m11_h3_109T` | `None` |
| `reward` | completed | 2026-10-15T13:35:14 | None | None | `workers/routeB-conservative/reward-04` | `workers/routeB-conservative/usage-batch-04.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
