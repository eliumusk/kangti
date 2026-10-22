# mzb1-vhh-exploration / `c15-agp19-v96i`

- **结论**：15/15 全部通过（run `20261015-mzb1-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `workers/route-a-anchored-gen/reward-peripheral-low3/candidates/agp_design-rtb01-peripheral_19/design.pdb`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.7903）
- **完整证据**：`runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/reward-r3/reward-report.json`

## 序列

```
EVQLTESGGGSVQPGGSLRLSCTASGFNLSDAAVLWYRQSPGKGRELVAGISATGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS
```
- 与 seed 等长：34 处不同：V5T, L11S, A23T, L27F（CDR）, S28N（CDR）, S29L（CDR）, T30S（CDR）, F31D（CDR）, S32A（CDR）, V33A（CDR）, M34V, A35L, A40S, T52S（CDR）, S53A（CDR）, S54T（CDR）, S58F, A74S, V92T, A96I（CDR）, V97A（CDR）, D99K（CDR）, L100I（CDR）, S101L（CDR）, D103N（CDR）, G104S（CDR）, P105S（CDR）, A106G（CDR）, G107A（CDR）, P108L（CDR）, G110V（CDR）, F111Q（CDR）, Q112T（CDR）, L119K

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.77 | lt 6.0 | +37.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8187 | gt 0.23 | +256.0% |
| `external_plddt` | 0.874 | ge 0.8 | +9.2% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 6.9575 | lt 8 | +13.0% |
| `ipsae` | 0.7278 | ge 0.6 | +21.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.7778 | ge 0.5 | +55.6% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 55.56 | ge 45 | +23.5% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `interface_shape_comp`

## 生成记录（worker 自己留的来源文件）

`runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/provenance-r3.json`：source = `workers/route-a-anchored-gen/reward-peripheral-low3/candidates/agp_design-rtb01-peripheral_19/design.pdb`；mutations = `{'96': 'I'}`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T12:57:24 | None | None | `workers/route-c-panel/designs/c15-agp19-v96i` | `None` |
| `reward` | completed | 2026-10-15T13:00:44 | None | None | `workers/route-c-panel/reward-r3` | `workers/route-c-panel/candidates-r3.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
