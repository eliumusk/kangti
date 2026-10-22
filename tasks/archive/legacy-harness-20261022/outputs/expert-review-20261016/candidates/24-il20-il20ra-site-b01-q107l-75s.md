# il20-il20ra-site / `b01-q107l-75s`

- **结论**：15/15 全部通过（run `20261015-il20-il20ra-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/designs/b01-q107l-75s/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6446）
- **完整证据**：`runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative/reward-rb01/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGFDFASHNMYWVRQAPGKGLEWVSEISPDGKTTKYPDSVKGRFTISRDNSKNTLYLQMNSLKPEDTALYYCSYDPEGYFRGLGTQVTVSA
```
- 与 seed 不等长（seed 127 aa / 本条 115 aa，相似度 0.64）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.62 | lt 6.0 | +56.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6987 | gt 0.23 | +203.8% |
| `external_plddt` | 0.9128 | ge 0.8 | +14.1% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.1306 | lt 8 | +48.4% |
| `ipsae` | 0.7172 | ge 0.6 | +19.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.5333 | ge 0.5 | +6.7% |
| `interface_shape_comp` | 0.62 | ge 0.6 | +3.3% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 53.33 | ge 45 | +18.5% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_shape_comp`, `percent_interface_cdr`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:12:22 | None | None | `workers/route-b-conservative/designs/b01-q107l-75s` | `None` |
| `reward` | waiting_gpu | 2026-10-15T10:18:07 | None | None | `workers/route-b-conservative/reward-rb01` | `workers/route-b-conservative/candidates/batch-b01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:12:07 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative && cat > result.md <<'MD' # 路线 B（route-b-conservative）result.md — ` |
| 2026-10-15T12:08:23 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-b-conservative && cat > /tmp/res_head.md <<'MD' # 路线 B（route-b-conservative）resul` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
