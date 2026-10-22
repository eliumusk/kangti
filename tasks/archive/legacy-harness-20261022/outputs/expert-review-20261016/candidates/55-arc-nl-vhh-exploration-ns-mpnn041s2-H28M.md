# arc-nl-vhh-exploration / `ns-mpnn041s2-H28M`

- **结论**：15/15 全部通过（run `20261015-arc-nl-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.873）
- **完整证据**：`runs/20261015-arc-nl-vhh-sft-wave1-002/workers/route-b-conservative/reward-freshn-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSMFSSYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGAATPLYPRDISDEANYQFWGQGTQVTVSS
```
- 与 seed 等长：19 处不同：R27S（CDR）, T28M（CDR）, A31S（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, A97G（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, V105R（CDR）, K109D（CDR）, G110E（CDR）, Q111A（CDR）, D114Q（CDR）, Y115F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.68 | lt 6.0 | +55.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8382 | gt 0.23 | +264.4% |
| `external_plddt` | 0.935 | ge 0.8 | +16.9% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.1194 | lt 8 | +61.0% |
| `ipsae` | 0.7929 | ge 0.6 | +32.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.7826 | ge 0.5 | +56.5% |
| `interface_shape_comp` | 0.76 | ge 0.6 | +26.7% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | waiting_gpu | 2026-10-15T10:45:05 | None | None | `workers/route-b-conservative/reward-freshn-01` | `workers/route-b-conservative/slice-freshn-01.json` |
| `reward` | cancelled | 2026-10-15T10:56:19 | None | None | `workers/route-b-conservative/reward-freshn-01` | `workers/route-b-conservative/slice-freshn-01.json` |
| `reward` | cancelled | 2026-10-15T11:03:33 | None | None | `workers/route-b-conservative/reward-freshn-01` | `workers/route-b-conservative/slice-freshn-01.json` |
| `reward` | completed | 2026-10-15T11:09:50 | None | None | `workers/route-b-conservative/reward-freshn-01` | `workers/route-b-conservative/slices/freshn/01-n.json` |
| `reward` | waiting_gpu | 2026-10-15T11:32:25 | None | None | `workers/route-b-conservative/reward-freshn-01` | `workers/route-b-conservative/slices/freshn/02-n.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
