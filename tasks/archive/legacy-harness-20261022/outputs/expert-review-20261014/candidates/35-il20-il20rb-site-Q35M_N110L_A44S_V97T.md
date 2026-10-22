# il20-il20rb-site / `Q35M_N110L_A44S_V97T`

- **结论**：15/15 全部通过（run `20261014-il20-il20rb-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/route-b-conservative/designs-b1/Q35M_N110L_A44S_V97T/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6719）
- **完整证据**：`runs/20261014-il20-il20rb-night-r1b-001/workers/route-b-conservative/reward-04/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGDISSHPLMMYSLGWFRQSPGQGLEAVAAIDGDGSKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTATYYCAAKKSYINVLPFDPSEYEYWGQGTLVTVS
```
- 与 seed 不等长（seed 127 aa / 本条 129 aa，相似度 0.67）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.34 | lt 6.0 | +61.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8013 | gt 0.23 | +248.4% |
| `external_plddt` | 0.9054 | ge 0.8 | +13.2% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 4.9465 | lt 8 | +38.2% |
| `ipsae` | 0.6628 | ge 0.6 | +10.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 46.67 | ge 45 | +3.7% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T05:25:26 | None | None | `workers/route-b-conservative/designs-b1/Q35M_N110L_A44S_V97T` | `None` |
| `reward` | waiting_gpu | 2026-10-14T05:55:11 | None | None | `workers/route-b-conservative/reward-04` | `workers/route-b-conservative/queues/q-b1b.json` |
| `reward` | completed | 2026-10-14T06:06:13 | None | None | `workers/route-b-conservative/reward-04` | `workers/route-b-conservative/queues/q-b1b.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T05:26:43 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && python3 - <<'PY' import json from pathlib import Path HERE = Path("workers/route-b-conservat` |
| 2026-10-14T07:02:53 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && cat > workers/route-b-conservative/analysis/compose_result.py <<'PYEOF' """Compose result.md` |
| 2026-10-14T07:11:55 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && cat > workers/route-b-conservative/analysis/compose_result.py <<'PYEOF' """Compose result.md` |
| 2026-10-14T07:16:52 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1b-001 && python3 - <<'PY' from pathlib import Path p=Path('workers/route-b-conservative/result.md') t` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
