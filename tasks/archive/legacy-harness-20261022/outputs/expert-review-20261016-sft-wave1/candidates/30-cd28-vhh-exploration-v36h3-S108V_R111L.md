# cd28-vhh-exploration / `v36h3-S108V_R111L`

- **结论**：15/15 全部通过（run `20261015-cd28-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/route-b-conservative/designs/v36h3-S108V_R111L/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6996）
- **完整证据**：`runs/20261015-cd28-vhh-sft-wave1b-001/workers/route-b-conservative/reward-12/reward-report.json`

## 序列

```
HVQLVESGGGSVQTGGSLRLSCAASGFVPSNYCMGWFRQAPGKEREGVAFIDGDGSDTWYANSVKGRFTVSRDNAKNTLYLQMNSLKPEDTATYYCAAKKGGDTGGCVSLLGREYDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 128 aa，相似度 0.70）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 4.12 | lt 6.0 | +31.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6942 | gt 0.23 | +201.8% |
| `external_plddt` | 0.8949 | ge 0.8 | +11.9% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.6574 | lt 8 | +41.8% |
| `ipsae` | 0.7409 | ge 0.6 | +23.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.55 | ge 0.5 | +10.0% |
| `interface_shape_comp` | 0.64 | ge 0.6 | +6.7% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.31 | le 0.4 | +22.5% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `interface_shape_comp`, `percent_interface_cdr`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T15:16:42 | None | None | `workers/route-b-conservative/designs/v36h3-S108V_R111L` | `None` |
| `reward` | completed | 2026-10-15T15:16:47 | None | None | `workers/route-b-conservative/reward-12` | `workers/route-b-conservative/candidates-12.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:29:48 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-cd28-vhh-sft-wave1b-001/workers/route-b-conservative && python3 - <<'PY' p="result.md"; s=open(p).read() new_sum = """## ` |
| 2026-10-15T15:30:28 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-cd28-vhh-sft-wave1b-001/workers/route-b-conservative && python3 - <<'PY' p="result.md"; s=open(p).read() s=s.replace("写作时` |
| 2026-10-15T15:30:43 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-cd28-vhh-sft-wave1b-001/workers/route-b-conservative && python3 - <<'PY' import json p="provenance.json"; d=json.load(ope` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
