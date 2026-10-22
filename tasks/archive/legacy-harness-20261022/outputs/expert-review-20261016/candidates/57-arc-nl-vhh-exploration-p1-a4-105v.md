# arc-nl-vhh-exploration / `p1-a4-105v`

- **结论**：15/15 全部通过（run `20261014-arc-nl-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.873）
- **完整证据**：`runs/20261014-arc-nl-vhh-night-r1a-001/workers/lane-b-cons-repair/reward-p1-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSHFSSYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGAAIPLYPVDISDEANYQFWGQGTQVTVSS
```
- 与 seed 等长：18 处不同：R27S（CDR）, T28H（CDR）, A31S（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, A97G（CDR）, R99A（CDR）, K100I（CDR）, M102L（CDR）, R104P（CDR）, K109D（CDR）, G110E（CDR）, Q111A（CDR）, D114Q（CDR）, Y115F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.57 | lt 6.0 | +57.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8346 | gt 0.23 | +262.9% |
| `external_plddt` | 0.9342 | ge 0.8 | +16.8% |
| `external_iptm` | 0.92 | ge 0.75 | +22.7% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.0904 | lt 8 | +61.4% |
| `ipsae` | 0.7865 | ge 0.6 | +31.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.7391 | ge 0.5 | +47.8% |
| `interface_shape_comp` | 0.77 | ge 0.6 | +28.3% |
| `interface_hbonds` | 13.0 | ge 3 | +333.3% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 56.52 | ge 45 | +25.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `surface_hydrophobicity`

## 生成记录（worker 自己留的来源文件）

`runs/20261014-arc-nl-vhh-night-r1a-001/workers/lane-b-cons-repair/cand_p1_01_provenance.json`：mutations = `L105V`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T02:20:05 | None | None | `workers/lane-b-cons-repair/p1/p1-a4-105v` | `None` |
| `reward` | completed | 2026-10-14T02:22:52 | None | None | `workers/lane-b-cons-repair/reward-p1-01` | `workers/lane-b-cons-repair/cand_p1_01.json` |
| `reward` | failed | 2026-10-14T03:28:06 | None | None | `workers/lane-b-cons-repair/reward-p1-01` | `workers/lane-b-cons-repair/cand_ph1_a.json` |
| `reward` | cancelled | 2026-10-14T03:33:21 | None | None | `workers/lane-b-cons-repair/reward-p1-01` | `workers/lane-b-cons-repair/cand_ph1_a.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
