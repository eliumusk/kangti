# ctla4-vhh-exploration / `r8_109I_31A_114N`

- **结论**：15/15 全部通过（run `20261014-ctla4-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/routeB-conservative/design-r8_109I_31A_114N/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.944）
- **完整证据**：`runs/20261014-ctla4-vhh-night-r1a-001/workers/routeB-conservative/reward-49/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSATCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRIPSGYNVWGQGTQVTVS
```
- 与 seed 等长：7 处不同：N31A（CDR）, A98S（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109I（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.76 | lt 6.0 | +70.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7214 | gt 0.23 | +213.7% |
| `external_plddt` | 0.9015 | ge 0.8 | +12.7% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.9394 | lt 8 | +38.3% |
| `ipsae` | 0.6755 | ge 0.6 | +12.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.75 | ge 0.5 | +50.0% |
| `interface_shape_comp` | 0.75 | ge 0.6 | +25.0% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:57:05 | None | None | `workers/routeB-conservative/design-r8_109I_31A_114N` | `None` |
| `reward` | completed | 2026-10-14T04:11:47 | None | None | `workers/routeB-conservative/reward-49` | `workers/routeB-conservative/batch-49.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T03:56:48 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1a-001/workers/routeB-conservative python3 - <<'EOF' import json,glob W="/data/fenyiliu/kangti/runs/2026` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
