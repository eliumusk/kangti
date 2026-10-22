# phhy-vhh-exploration / `main-nb14-nb-15N`

- **结论**：15/15 全部通过（run `20261015-phhy-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（7 处突变；结构 `workers/lane-b-climb/reused-r1b/neighbors/main-nb14-nb-15N/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6341）
- **完整证据**：`runs/20261015-phhy-vhh-sft-wave1-002/workers/lane-b-climb/reward-wave5/reward-report.json`

## 序列

```
ALKLTESGGSSVSSNGSVTLTCTSSSPLAKYYSKAWWRQAPGKGRELVAAISPDGSSTSYPSSVSSRFTISTDNAARTTTLTMTSLTAADTATYYCAAGDGGLSTDEKNFFDWGEGTPLTVGA
```
- 与 seed 等长：47 处不同：E1A, V2L, Q3K, V5T, G10S, L11S, Q13S, P14S, G15N, L18V, R19T, S21T, A23T, A24S, S27P（CDR）, F29A（CDR）, S30K（CDR）, A33S（CDR）, M34K, G35A, F37W, S54D（CDR）, G56S（CDR）, Y59S, D62S, E65S, G66S, R72T, K76A, M78T, V79T, Y80T, Q82T, N84T, R87T, E89A, V93T, Y102G（CDR）, T107E（CDR）, S108K（CDR）, Y111F（CDR）, Y112D（CDR）, Q115E, Q118P, V119L, S122G, S123A

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.81 | lt 6.0 | +36.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.748 | gt 0.23 | +225.2% |
| `external_plddt` | 0.9049 | ge 0.8 | +13.1% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 5.2641 | lt 8 | +34.2% |
| `ipsae` | 0.7714 | ge 0.6 | +28.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.8889 | ge 0.5 | +77.8% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_plddt`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T09:36:29 | None | None | `workers/shared/neighbors/main-nb14-nb-15N` | `None` |
| `reward` | cancelled | 2026-10-15T13:06:44 | None | None | `workers/lane-b-climb/reward-wave5` | `workers/lane-b-climb/cand-wave5-reward.json` |
| `reward` | completed | 2026-10-15T13:07:18 | None | None | `workers/lane-b-climb/reward-wave5` | `workers/lane-b-climb/cand-wave5-reward.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:06:44 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-phhy-vhh-sft-wave1-002 && python3 - <<'EOF' import json sel=["main-nb14-nb-15N","main-nb14-nb-65T","main-nb14-nb-14N","ma` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
