# rfk-vhh-exploration / `b6-T28S-b`

- **结论**：15/15 全部通过（run `20261015-rfk-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（6 处突变；结构 `workers/route-b-conservative/design-b6-T28S-b/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8115）
- **完整证据**：`runs/20261015-rfk-vhh-sft-wave1-002/workers/route-b-conservative/reward-06/reward-report.json`

## 序列

```
EVQLVESGGSSVQPSGSLRLSCAASGLSLGIEEMAWYRQAPSKGRELVAGINQAGNTSYADSVKSRFTISRDNAKNTLSLQMNSLRPEDTAVYYCQVTAAPNPGFAYKLVRWGQGTLVTVSS
```
- 与 seed 等长：23 处不同：G10S, L11S, G15S, Q28S（CDR）, D30G（CDR）, D32E（CDR）, Y33E（CDR）, G42S, W52N（CDR）, Y53Q（CDR）, G54A（CDR）, G65S, Y79S, A96Q（CDR）, T99A（CDR）, S100A（CDR）, L101P（CDR）, S102N（CDR）, S105F（CDR）, F107Y（CDR）, I109L（CDR）, T110V（CDR）, Y111R（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.55 | lt 6.0 | +57.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6385 | gt 0.23 | +177.6% |
| `external_plddt` | 0.9011 | ge 0.8 | +12.6% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.7653 | lt 8 | +40.4% |
| `ipsae` | 0.7644 | ge 0.6 | +27.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 10 | ge 1 | +900.0% |
| `percent_interface_cdr` | 0.9167 | ge 0.5 | +83.3% |
| `interface_shape_comp` | 0.64 | ge 0.6 | +6.7% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 54.17 | ge 45 | +20.4% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `external_ptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T16:20:14 | None | None | `workers/route-b-conservative/design-b6-T28S-b` | `None` |
| `reward` | waiting_gpu | 2026-10-15T16:32:35 | None | None | `workers/route-b-conservative/reward-06` | `workers/route-b-conservative/slice-06.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T16:59:29 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002/workers/route-b-conservative && cat > result.md <<'MD' # route-b-conservative — lane B 结果（接替 worker` |
| 2026-10-15T17:00:29 | `tools.py predict` | `cd /data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002/workers/route-b-conservative && cat >> result.md <<'MD' ## 5. 异常：塌缩的 AF3 预测（结论：序列性质，不是基础设施/输入问题） **` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
