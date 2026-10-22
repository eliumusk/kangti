# phhy-vhh-exploration / `g5-safe-114S-076S-123S`

- **结论**：15/15 全部通过（run `20261015-phhy-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/lane-b-climb/designs/g5-safe-114S-076S-123S/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6098）
- **完整证据**：`runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b-climb/reward-wave3/reward-report.json`

## 序列

```
ALKLTESGGSSVSSSGSVTLTCTSSSPLAKYYSKAWWRQAPGKGRELVAAISPDGSSTSYPSSVSSRFTISTDNASRTTTLTMTSLTAADTATYYCAAGDGGLSTDEKNFFDWSEGTPLTVGS
```
- 与 seed 等长：47 处不同：E1A, V2L, Q3K, V5T, G10S, L11S, Q13S, P14S, G15S, L18V, R19T, S21T, A23T, A24S, S27P（CDR）, F29A（CDR）, S30K（CDR）, A33S（CDR）, M34K, G35A, F37W, S54D（CDR）, G56S（CDR）, Y59S, D62S, E65S, G66S, R72T, K76S, M78T, V79T, Y80T, Q82T, N84T, R87T, E89A, V93T, Y102G（CDR）, T107E（CDR）, S108K（CDR）, Y111F（CDR）, Y112D（CDR）, G114S, Q115E, Q118P, V119L, S122G

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.6 | lt 6.0 | +40.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6882 | gt 0.23 | +199.2% |
| `external_plddt` | 0.8945 | ge 0.8 | +11.8% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.8963 | lt 8 | +26.3% |
| `ipsae` | 0.7352 | ge 0.6 | +22.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.8571 | ge 0.5 | +71.4% |
| `interface_shape_comp` | 0.6 | ge 0.6 | +0.0% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.29 | le 0.4 | +27.5% |
| `interface_hydrophobicity` | 57.14 | ge 45 | +27.0% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T12:46:01 | None | None | `workers/lane-b-climb/designs/g5-safe-114S-076S-123S` | `None` |
| `reward` | completed | 2026-10-15T12:55:40 | None | None | `workers/lane-b-climb/reward-wave3` | `workers/lane-b-climb/cand-wave3-reward.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T12:45:54 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002 && python3 - <<'EOF' import json from pathlib import Path C14 = "ALKLTESGGSSVSSSGSVTLTCTSSSPLAKYYS` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
