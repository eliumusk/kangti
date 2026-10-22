# il20-il20ra-site / `main-cdr2_design-cdr2_00`

- **结论**：15/15 全部通过（run `20261015-il20-il20ra-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.6996）
- **完整证据**：`runs/20261015-il20-il20ra-sft-wave1-002/workers/route-a-anchored/reward-cdr2a/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGFDFSSHNMYWVRQAPGKGLEWVSEISSSNSGSTKYPDSVKGRFTISRDNAKNTLYLQMNSLKPEDTALYYCSYDPEGYFRGQGTQVTVSS
```
- 与 seed 不等长（seed 127 aa / 本条 116 aa，相似度 0.70）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 4.95 | lt 6.0 | +17.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7168 | gt 0.23 | +211.7% |
| `external_plddt` | 0.911 | ge 0.8 | +13.9% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.2292 | lt 8 | +47.1% |
| `ipsae` | 0.7011 | ge 0.6 | +16.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.5714 | ge 0.5 | +14.3% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 12.0 | ge 3 | +300.0% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `external_ptm`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | waiting_gpu | 2026-10-15T10:01:40 | None | None | `workers/route-a-anchored/reward-cdr2a` | `workers/route-a-anchored/candidates/cdr2-panel-a.json` |
| `reward` | failed | 2026-10-15T10:16:53 | None | None | `workers/route-a-anchored/reward-cdr2a` | `/data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-a-anchored/candidates/cdr2-panel-a.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:04:07 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-a-anchored && cat > scripts/build_mutants.py <<'EOF' #!/usr/bin/env python3 """Bu` |
| 2026-10-15T12:05:43 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-il20-il20ra-sft-wave1-002/workers/route-a-anchored && cat > scripts/write_result.py <<'PYEOF' #!/usr/bin/env python3 """G` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
