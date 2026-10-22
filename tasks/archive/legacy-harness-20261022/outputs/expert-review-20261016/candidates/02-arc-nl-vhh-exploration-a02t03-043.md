# arc-nl-vhh-exploration / `a02t03-043`

- **结论**：15/15 全部通过（run `20261015-arc-nl-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.873）
- **完整证据**：`runs/20261015-arc-nl-vhh-sft-wave1-001/workers/route-b-conservative/reward-q07/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGAPFGAYRMGWFRQAPGKEREFVAAISGNGKYTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAASRPMYPFNYSDPQSYDYWGQGTQVTVSS
```
- 与 seed 等长：17 处不同：R27A（CDR）, T28P（CDR）, S30G（CDR）, A33R（CDR）, W53G（CDR）, S54N（CDR）, N56K（CDR）, S57Y（CDR）, R99S（CDR）, K100R（CDR）, R104P（CDR）, V105F（CDR）, D106N（CDR）, I107Y（CDR）, K109D（CDR）, G110P（CDR）, N112S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.48 | lt 6.0 | +42.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7092 | gt 0.23 | +208.3% |
| `external_plddt` | 0.9255 | ge 0.8 | +15.7% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 3.4725 | lt 8 | +56.6% |
| `ipsae` | 0.7253 | ge 0.6 | +20.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.76 | ge 0.5 | +52.0% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 56.0 | ge 45 | +24.4% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T10:04:42 | None | None | `workers/route-b-conservative/reward-q07` | `workers/route-b-conservative/slices/q-slice-07.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
