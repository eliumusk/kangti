# hnmt-vhh-exploration / `bc2-campaign-00-design_l125_1b2bacb25df1873c_candidate9`

- **结论**：15/15 全部通过（run `20261013-hnmt-vhh-panel2-003`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `workers/bc2-scale-hnmt/campaign-00/2_Refolded/Complexes/design_l125_1b2bacb25df1873c_candidate9.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.704）
- **完整证据**：`runs/20261013-hnmt-vhh-panel2-003/workers/bc2-scale-hnmt/reward/new-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQPGGSLRLSCAASGVDISKYTMYWKRQAPGKGIEWVSEISKYGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCYLETYEPIPGTRMKLRKKVWGQGTLVTVSS
```
- 与 seed 等长：75 处不同：V5L, S26G（CDR）, F27V（CDR）, P28D（CDR）, F29I（CDR）, F31K（CDR）, Y33T（CDR）, A35Y, F37K, Q43K, E44G, R45I, F47W, A49S, G50E, G53K（CDR）, N54Y（CDR）, S56K（CDR）, Y57T（CDR）, T58Y（CDR）, L59Y, Y60A, A61D, D62S, S63V, V64K, R65G, G66R, R67F, F68T, T69I, N70S, S71R, R72D, D73N, N74S, S75K, K76N, N77T, T78L, L79Y, Y80L, L81Q, Q82M, M83N, N84S, S85L, L86R, R87A, A88E, E89D, D90T, T91A, A92V, V93Y, Y95C, C96Y, A97L（CDR）, A98E（CDR）, S99T（CDR）, R100Y（CDR）, W101E（CDR）, Y102P（CDR）, N103I（CDR）, R104P（CDR）, T105G（CDR）, N106T（CDR）, P107R（CDR）, R108M（CDR）, T109K（CDR）, S110L（CDR）, D111R（CDR）, F112K（CDR）, P113K（CDR）, Y114V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.28 | lt 6.0 | +78.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7936 | gt 0.23 | +245.0% |
| `external_plddt` | 0.8999 | ge 0.8 | +12.5% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 5.3604 | lt 8 | +33.0% |
| `ipsae` | 0.6955 | ge 0.6 | +15.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.6364 | ge 0.5 | +27.3% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 20.0 | ge 3 | +566.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 45.45 | ge 45 | +1.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `external_plddt`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-hnmt-vhh-panel2-003/workers/bc2-scale-hnmt/provenance-bc2.json`：source = `workers/bc2-scale-hnmt/campaign-00/2_Refolded/Complexes/design_l125_1b2bacb25df1873c_candidate9.cif`；pdb_sha256 = `e430944732eae78254edce1b49f6d1751fb6e04223c40b9a614b7254b01abddd`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T20:02:09 | None | None | `workers/bc2-scale-hnmt/reward/new-01` | `workers/bc2-scale-hnmt/candidates/new-01.json` |
| `reward` | completed | 2026-10-13T20:59:07 | None | None | `workers/bc2-scale-hnmt/reward/new-01` | `workers/bc2-scale-hnmt/candidates/new-01.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
