# il20-il20rb-site / `alt036E104Y_K105R_R73K`

- **结论**：15/15 全部通过（run `20261015-il20-il20rb-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-a-pose-anchored/designs/alt036E104Y_K105R_R73K/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6818）
- **完整证据**：`runs/20261015-il20-il20rb-sft-wave1-002/workers/route-a-pose-anchored/reward-s205/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISKDNAKRMVYLQMNSLRAEDTAVYYCARLSAPYRPGLTAEDLKEAGLLTERYFDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 127 aa / 本条 137 aa，相似度 0.68）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.94 | lt 6.0 | +51.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7448 | gt 0.23 | +223.8% |
| `external_plddt` | 0.9021 | ge 0.8 | +12.8% |
| `external_iptm` | 0.8 | ge 0.75 | +6.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.0707 | lt 8 | +36.6% |
| `ipsae` | 0.6492 | ge 0.6 | +8.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 15 | ge 1 | +1400.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 45.45 | ge 45 | +1.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_iptm`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:46:10 | None | None | `workers/route-a-pose-anchored/designs/alt036E104Y_K105R_R73K` | `None` |
| `reward` | completed | 2026-10-15T10:46:48 | None | None | `workers/route-a-pose-anchored/reward-s205` | `workers/route-a-pose-anchored/queues/batch-s205.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:14:53 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20rb-sft-wave1-002 && cat > workers/route-a-pose-anchored/result.md <<'MD' # 路线 A 结果（worker `route-a-pose-anchored` |
| 2026-10-15T11:58:10 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20rb-sft-wave1-002 && cat > workers/route-a-pose-anchored/result.md <<'MD' # 路线 A 结果（worker `route-a-pose-anchored` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
