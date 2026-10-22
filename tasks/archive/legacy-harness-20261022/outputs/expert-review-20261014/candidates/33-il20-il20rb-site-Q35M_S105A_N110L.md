# il20-il20rb-site / `Q35M_S105A_N110L`

- **结论**：15/15 全部通过（run `20261014-il20-il20rb-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/designs-b1/Q35M_S105A_N110L/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6719）
- **完整证据**：`runs/20261014-il20-il20rb-night-r1b-001/workers/route-b-conservative/reward-04/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGDISSHPLMMYSLGWFRQAPGQGLEAVAAIDGDGSKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCAAKKAYINVLPFDPSEYEYWGQGTLVTVS
```
- 与 seed 不等长（seed 127 aa / 本条 129 aa，相似度 0.67）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.15 | lt 6.0 | +64.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8608 | gt 0.23 | +274.3% |
| `external_plddt` | 0.9099 | ge 0.8 | +13.7% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.4556 | lt 8 | +44.3% |
| `ipsae` | 0.7316 | ge 0.6 | +21.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 53.33 | ge 45 | +18.5% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_shape_comp`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T05:25:38 | None | None | `workers/route-b-conservative/designs-b1/Q35M_S105A_N110L` | `None` |
| `reward` | waiting_gpu | 2026-10-14T05:55:11 | None | None | `workers/route-b-conservative/reward-04` | `workers/route-b-conservative/queues/q-b1b.json` |
| `reward` | completed | 2026-10-14T06:06:13 | None | None | `workers/route-b-conservative/reward-04` | `workers/route-b-conservative/queues/q-b1b.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T05:11:58 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001; cat > workers/route-b-conservative/task-01.md <<'TASK' # Task-01（路线 B）：保守优化 —— 从 15/15 与 14/15` |
| 2026-10-14T05:26:43 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && python3 - <<'PY' import json from pathlib import Path HERE = Path("workers/route-b-conservat` |
| 2026-10-14T05:42:38 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && cat > workers/route-b-conservative/result.md <<'MD' # 路线 B（route-b-conservative）结果：IL20 / IL` |
| 2026-10-14T07:02:53 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && cat > workers/route-b-conservative/analysis/compose_result.py <<'PYEOF' """Compose result.md` |
| 2026-10-14T07:11:55 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && cat > workers/route-b-conservative/analysis/compose_result.py <<'PYEOF' """Compose result.md` |
| 2026-10-14T07:16:52 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && python3 - <<'PY' from pathlib import Path p=Path('workers/route-b-conservative/result.md') t` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
