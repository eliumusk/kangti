# rfk-vhh-exploration / `ts-4a`

- **结论**：15/15 全部通过（run `20261015-rfk-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（4 处突变；结构 `workers/route-a-anchored-gen/designs/ts-4a/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8279）
- **完整证据**：`runs/20261015-rfk-vhh-sft-wave1-002/workers/route-a-anchored-gen/reward-p1/reward-report.json`

## 序列

```
EVQLVESGGSSVQPSGSLRLSCSASGLSLGIEEMAWYRQAPGKGRELVAGINQAGNTSYADSVKGRFTISRDNAKNTLYLQMNSLRPEDTAVYYCQVTAAPNPGFAYKLVRWGQGTLVTVSS
```
- 与 seed 等长：21 处不同：G10S, L11S, G15S, A23S, Q28S（CDR）, D30G（CDR）, D32E（CDR）, Y33E（CDR）, W52N（CDR）, Y53Q（CDR）, G54A（CDR）, A96Q（CDR）, T99A（CDR）, S100A（CDR）, L101P（CDR）, S102N（CDR）, S105F（CDR）, F107Y（CDR）, I109L（CDR）, T110V（CDR）, Y111R（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.67 | lt 6.0 | +72.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.3318 | gt 0.23 | +44.3% |
| `external_plddt` | 0.8695 | ge 0.8 | +8.7% |
| `external_iptm` | 0.79 | ge 0.75 | +5.3% |
| `external_ptm` | 0.8 | ge 0.8 | +0.0% |
| `external_pae` | 6.4885 | lt 8 | +18.9% |
| `ipsae` | 0.6195 | ge 0.6 | +3.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 10 | ge 1 | +900.0% |
| `percent_interface_cdr` | 0.913 | ge 0.5 | +82.6% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.39 | le 0.4 | +2.5% |
| `interface_hydrophobicity` | 47.83 | ge 45 | +6.3% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T15:05:25 | None | None | `workers/route-a-anchored-gen/designs/ts-4a` | `None` |
| `reward` | completed | 2026-10-15T15:08:41 | None | None | `workers/route-a-anchored-gen/reward-p1` | `workers/route-a-anchored-gen/slices/slice-panel1.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:05:09 | `ProteinMPNN` | `cat > /data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002/workers/route-a-anchored-gen/scripts/make_panel.py <<'PY' #!/usr/bin/env python3 """In-lane pose` |
| 2026-10-15T15:40:07 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002 L=$PWD/workers/route-a-anchored-gen ( setsid python3 /data/fenyiliu/kangti/src/tools.py reward --ou` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
