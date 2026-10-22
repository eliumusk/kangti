# gsn-vhh-exploration / `p4-R101A`

- **结论**：15/15 全部通过（run `20261013-gsn-vhh-panel2-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9762）
- **完整证据**：`runs/20261013-gsn-vhh-panel2-001/workers/gen-iggm-rfab/reward-01/reward-report.json`

## 序列

```
VQLQESGGGLVQAGGSLRLSCAASGRTFSSFVMGWFRQAPGKEREFVASISRDGSQTRYADSAKGRFTISKDNAKNTVSLQMDNLNPDDTAVYYCAADLHAPYGPGSQRTDDYDTWGQGTQVTVSS
```
- 与 seed 等长：3 处不同：S53D（CDR）, V56Q（CDR）, R101A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.0 | lt 6.0 | +66.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8473 | gt 0.23 | +268.4% |
| `external_plddt` | 0.9368 | ge 0.8 | +17.1% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 3.7261 | lt 8 | +53.4% |
| `ipsae` | 0.7213 | ge 0.6 | +20.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.9333 | ge 0.5 | +86.7% |
| `interface_shape_comp` | 0.79 | ge 0.6 | +31.7% |
| `interface_hbonds` | 12.0 | ge 3 | +300.0% |
| `surface_hydrophobicity` | 0.29 | le 0.4 | +27.5% |
| `interface_hydrophobicity` | 46.67 | ge 45 | +3.7% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T15:14:51 | None | None | `workers/gen-iggm-rfab/reward-01` | `workers/gen-iggm-rfab/candidates-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T15:14:05 | `iggm` | `cd /data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001 && python3 - <<'PY' import json panel=json.load(open("workers/gen-iggm-rfab/validated-panel.json")) by` |
| 2026-10-13T15:44:00 | `iggm` | `cd /data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001 && cat > workers/gen-iggm-rfab/result.md <<'MD' # IgGM + RFantibody 臂 result（gsn-vhh-panel2-001） 工作目录：` |
| 2026-10-13T16:24:37 | `iggm` | `cd /data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001/workers/gen-iggm-rfab && cat > result.md <<'MDEOF' # IgGM + RFantibody 臂 result（gsn-vhh-panel2-001） 工作` |
| 2026-10-13T17:05:32 | `iggm` | `cd /data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001/workers/gen-iggm-rfab && cat > result.md <<'MDEOF' # IgGM + RFantibody 臂 result（gsn-vhh-panel2-001） 工作` |
| 2026-10-13T17:27:48 | `boltzgen` | `cat > /data/fenyiliu/kangti/runs/20261013-gsn-vhh-panel2-001/workers/gen-boltzgen/result.md <<'MDEOF' # GSN D187N 第二域 · VHH · BoltzGen 姿态锚定臂 — result（task-01/02` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
