# pdl1-vhh-exploration / `mpnn-018`

- **结论**：15/15 全部通过（run `20261003-evaluation-calibration-001`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.0）
- **完整证据**：`runs/20261003-evaluation-calibration-001/workers/egfr_repro/per-sample-production-01/mpnn-018__20261004__0/reward-report.json`
- 序列未记录在 invocation 里（见 reward 报告）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.11 | lt 6.0 | +48.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7487 | gt 0.23 | +225.5% |
| `external_plddt` | 0.9248 | ge 0.8 | +15.6% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.3987 | lt 8 | +45.0% |
| `ipsae` | 0.7284 | ge 0.6 | +21.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 10 | ge 1 | +900.0% |
| `percent_interface_cdr` | 0.7 | ge 0.5 | +40.0% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 6.0 | ge 3 | +100.0% |
| `surface_hydrophobicity` | 0.31 | le 0.4 | +22.5% |
| `interface_hydrophobicity` | 55.0 | ge 45 | +22.2% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `external_ptm`, `external_iptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261003-evaluation-calibration-001/workers/egfr_repro/provenance-supplement-01/00-design-provenance.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

（没有找到与本候选相关的 step 记录）

生成这一步没有在磁盘上单独留痕（worker 用自写脚本直接产出结构），因此给不出可核查的逐条调用；该靶点的路线叙述见 `workflows/`。

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
