# cfl1-vhh-exploration / `c10_e101q`

- **结论**：15/15 全部通过（run `20261014-cfl1-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/conservative-opt/designs/c10_e101q/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6695）
- **完整证据**：`runs/20261014-cfl1-vhh-night-r1b-001/workers/conservative-opt/reward-ipsae-01-alt/reward-report.json`

## 序列

```
EVQLLESGGGLVQPGGSLRLSCAASGDTSQYNFMVWERQAPGKGREIVSYITSEGMTDYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCVLLKSQQVVDYLENPETAVWGQGTLVTVSS
```
- 与 seed 不等长（seed 114 aa / 本条 125 aa，相似度 0.67）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.89 | lt 6.0 | +35.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5606 | gt 0.23 | +143.7% |
| `external_plddt` | 0.885 | ge 0.8 | +10.6% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 6.2818 | lt 8 | +21.5% |
| `ipsae` | 0.7125 | ge 0.6 | +18.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.6364 | ge 0.5 | +27.3% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T02:26:31 | None | None | `workers/conservative-opt/designs/c10_e101q` | `None` |
| `reward` | cancelled | 2026-10-14T02:48:56 | None | None | `workers/conservative-opt/reward-ipsae-01-alt` | `workers/conservative-opt/candidates-reward-ipsae-01.json` |
| `reward` | cancelled | 2026-10-14T03:39:32 | None | None | `workers/conservative-opt/reward-ipsae-01-alt` | `workers/conservative-opt/candidates-reward-ipsae-01.json` |
| `reward` | completed | 2026-10-14T04:20:01 | None | None | `workers/conservative-opt/reward-ipsae-01-alt` | `workers/conservative-opt/candidates-reward-ipsae-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T02:21:01 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1b-001/workers/conservative-opt && cat > panels.py <<'PYEOF' """Panel definitions for route-B conservativ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
