# ctla4-vhh-exploration / `w1bmpnn_f1a_p54_56_006`

- **结论**：15/15 全部通过（run `20261015-ctla4-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.92）
- **完整证据**：`runs/20261015-ctla4-vhh-sft-wave1b-001/workers/routeA-anchored-gen/reward-w1b-20/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGSGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRAPSGYSVWGQGTQVTVS
```
- 与 seed 等长：9 处不同：T56S（CDR）, A98S（CDR）, G102A（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109A（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 0.99 | lt 6.0 | +83.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7668 | gt 0.23 | +233.4% |
| `external_plddt` | 0.9061 | ge 0.8 | +13.3% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.9191 | lt 8 | +38.5% |
| `ipsae` | 0.6692 | ge 0.6 | +11.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.85 | ge 0.5 | +70.0% |
| `interface_shape_comp` | 0.79 | ge 0.6 | +31.7% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `external_iptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261015-ctla4-vhh-sft-wave1b-001/workers/routeA-anchored-gen/provenance-all3.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T15:18:56 | None | None | `workers/routeA-anchored-gen/reward-w1b-20` | `workers/routeA-anchored-gen/candidates-b08.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
