# egfr-vhh-exploration / `b2d-S11T-A75S`

- **结论**：15/15 全部通过（run `20261014-egfr-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/cons-opt/designs/b2d-S11T-A75S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9016）
- **完整证据**：`runs/20261014-egfr-vhh-night-r1a-001/workers/cons-opt/reward-batch6/reward-report.json`

## 序列

```
QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV
```
- 与 seed 等长：13 处不同：S11T, R27D（CDR）, S31P（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, A75S, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, Y109S（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.44 | lt 6.0 | +59.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7249 | gt 0.23 | +215.2% |
| `external_plddt` | 0.9264 | ge 0.8 | +15.8% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.5835 | lt 8 | +42.7% |
| `ipsae` | 0.6796 | ge 0.6 | +13.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.65 | ge 0.5 | +30.0% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.29 | le 0.4 | +27.5% |
| `interface_hydrophobicity` | 55.0 | ge 45 | +22.2% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T03:13:54 | None | None | `workers/cons-opt/designs/b2d-S11T-A75S` | `None` |
| `reward` | cancelled | 2026-10-14T03:15:00 | None | None | `workers/cons-opt/reward-batch6` | `workers/cons-opt/candidates-batch6.json` |
| `reward` | completed | 2026-10-14T03:22:58 | None | None | `workers/cons-opt/reward-batch6` | `workers/cons-opt/candidates-batch6.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T03:14:59 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-egfr-vhh-night-r1a-001 && python3 workers/cons-opt/scripts/validate.py 2>&1 \| grep -E 'BAD\|ALL_OK\|SOME_BAD'; python3 work` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
