# il20-il20ra-site / `repose_histfix`

- **结论**：15/15 全部通过（run `20261013-il20-il20ra-panel2-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.686）
- **完整证据**：`runs/20261013-il20-il20ra-panel2-001/workers/boltzgen-il20/reward-repose/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGFDFSSHNMYWVRQAPGKGLEWVSEISTDGKTTKYPDSVKGRFTISRDNAKNTLYLQMNSLKPEDTALYYCSYDPEGYFRGQGTQVTVSS
```
- 与 seed 不等长（seed 127 aa / 本条 115 aa，相似度 0.69）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.11 | lt 6.0 | +48.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7058 | gt 0.23 | +206.9% |
| `external_plddt` | 0.9125 | ge 0.8 | +14.1% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.1299 | lt 8 | +48.4% |
| `ipsae` | 0.7224 | ge 0.6 | +20.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.5714 | ge 0.5 | +14.3% |
| `interface_shape_comp` | 0.6 | ge 0.6 | +0.0% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `interface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T15:26:53 | None | None | `workers/boltzgen-il20/reward-repose` | `workers/boltzgen-il20/campaign-repose/candidates.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T15:26:53 | `boltzgen` | `cd /data/fenyiliu/kangti/runs/20261013-il20-il20ra-panel2-001 W=workers/boltzgen-il20 python3 - <<'PY' import json, os WS="/data/fenyiliu/kangti/runs/20261013-i` |
| 2026-10-13T16:04:21 | `boltzgen` | `cat > /data/fenyiliu/kangti/runs/20261013-il20-il20ra-panel2-001/workers/boltzgen-il20/result.md <<'MD' # IL20–IL20RA 位点：Worker A（BoltzGen 主线，task-01）result 作者：` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
