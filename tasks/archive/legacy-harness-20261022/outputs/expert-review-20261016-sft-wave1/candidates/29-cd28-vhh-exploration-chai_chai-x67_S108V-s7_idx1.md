# cd28-vhh-exploration / `chai_chai-x67_S108V-s7_idx1`

- **结论**：15/15 全部通过（run `20261015-cd28-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.6914）
- **完整证据**：`runs/20261015-cd28-vhh-sft-wave1b-001/workers/route-a-pose-gen/reward-27/reward-report.json`

## 序列

```
HVQLVESGGGSVQTGGSLRLSCAASGPASSLGCMGWFRQAPGKEREGVAFVDSSGGGGWYANSVKGRFTVSRDNAKNTLYLQMNSLKPEDTATYYCAAGSRISPYGCVSLRGREYDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 128 aa，相似度 0.69）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.51 | lt 6.0 | +8.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6654 | gt 0.23 | +189.3% |
| `external_plddt` | 0.8904 | ge 0.8 | +11.3% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.9758 | lt 8 | +37.8% |
| `ipsae` | 0.6575 | ge 0.6 | +9.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.5652 | ge 0.5 | +13.0% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 13.0 | ge 3 | +333.3% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 47.83 | ge 45 | +6.3% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `sc_rmsd`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

（没有找到与本候选相关的 step 记录）

生成这一步没有在磁盘上单独留痕（worker 用自写脚本直接产出结构），因此给不出可核查的逐条调用；该靶点的路线叙述见 `workflows/`。

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
