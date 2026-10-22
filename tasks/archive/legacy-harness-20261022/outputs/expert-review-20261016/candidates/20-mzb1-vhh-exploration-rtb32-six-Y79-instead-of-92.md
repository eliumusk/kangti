# mzb1-vhh-exploration / `rtb32-six-Y79-instead-of-92`

- **结论**：15/15 全部通过（run `20261015-mzb1-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（24 处突变；结构 `workers/route-b-conservative/designs/rtb32-six-Y79-instead-of-92/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.7984）
- **完整证据**：`runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-b-conservative/reward-h1d1/reward-report.json`

## 序列

```
EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTAVYYCVAVKILINSSGALDVQTYWGQGTKVTVSS
```
- 与 seed 等长：33 处不同：L11S, A23T, L27F（CDR）, S28A（CDR）, S29L（CDR）, T30S（CDR）, F31D（CDR）, S32A（CDR）, V33A（CDR）, M34V, A35L, A40S, T52S（CDR）, S53A（CDR）, S54A（CDR）, S58F, A74S, Y79S, A96V（CDR）, V97A（CDR）, D99K（CDR）, L100I（CDR）, S101L（CDR）, D103N（CDR）, G104S（CDR）, P105S（CDR）, A106G（CDR）, G107A（CDR）, P108L（CDR）, G110V（CDR）, F111Q（CDR）, Q112T（CDR）, L119K

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.98 | lt 6.0 | +67.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7953 | gt 0.23 | +245.8% |
| `external_plddt` | 0.8717 | ge 0.8 | +9.0% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 7.2057 | lt 8 | +9.9% |
| `ipsae` | 0.6702 | ge 0.6 | +11.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.8148 | ge 0.5 | +63.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 59.26 | ge 45 | +31.7% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T12:41:41 | None | None | `workers/route-b-conservative/designs/rtb32-six-Y79-instead-of-92` | `None` |
| `reward` | completed | 2026-10-15T12:42:00 | None | None | `workers/route-b-conservative/reward-h1d1` | `workers/route-b-conservative/candidates/round4a.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
