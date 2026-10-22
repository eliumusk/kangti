# pdl1-vhh-exploration / `r1a-p2-hT10-s32-031-m2`

- **结论**：15/15 全部通过（run `20261014-pdl1-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（6 处突变；结构 `workers/conservative-opt/designs/r1a-p2-hT10-s32-031-m2/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.5906）
- **完整证据**：`runs/20261014-pdl1-vhh-night-r1a-001/workers/conservative-opt/reward-U-p2-fresh031/reward-report.json`

## 序列

```
GVTLTESGGSTVAPSGSVTLSCQVSGPFSARRCMAWYRQASGGPLTRVASIDLATGTTSIASSVASRFTISSNSSKSVVYLHMNNLQPADTATYYCAANSMQLPACLLVDHPGAYEHWGQGTEVTVA
```
- 与 seed 等长：55 处不同：Q1G, Q3T, Q5T, G10S, L11T, Q13A, G15S, L18V, R19T, A23Q, A24V, K27P（CDR）, M28F（CDR）, S30A（CDR）, F37Y, P41S, K43G, E44P, R45L, E46T, K50S, L51I（CDR）, L52D（CDR）, T53L（CDR）, T54A（CDR）, S55T（CDR）, S57T（CDR）, Y59S, L60I, D62S, K65A, G66S, Q72S, N74S, A75S, T78V, Q82H, S85N, K87Q, E89A, M93T, D99N（CDR）, F101M（CDR）, E102Q（CDR）, D103L（CDR）, T105A（CDR）, T107L（CDR）, T110D（CDR）, S111H（CDR）, S112P（CDR）, F115Y（CDR）, Q116E（CDR）, Y117H（CDR）, Q123E, S127A

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.7 | lt 6.0 | +71.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7718 | gt 0.23 | +235.6% |
| `external_plddt` | 0.9327 | ge 0.8 | +16.6% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 3.7552 | lt 8 | +53.1% |
| `ipsae` | 0.6646 | ge 0.6 | +10.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.6 | ge 0.6 | +0.0% |
| `interface_hbonds` | 4.0 | ge 3 | +33.3% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 47.06 | ge 45 | +4.6% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:14:20 | None | None | `workers/conservative-opt/designs/r1a-p2-hT10-s32-031-m2` | `None` |
| `reward` | completed | 2026-10-14T03:18:41 | None | None | `workers/conservative-opt/reward-U-p2-fresh031` | `workers/conservative-opt/batches/p2-fresh-031.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T04:00:07 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1a-001 python3 - <<'PY' from pathlib import Path head=Path("workers/conservative-opt/.dump_head.txt").rea` |
| 2026-10-14T04:00:34 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-pdl1-vhh-night-r1a-001 cat > /tmp/mk_result.py <<'PYEOF' from pathlib import Path head=Path("workers/conservative-opt/.du` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
