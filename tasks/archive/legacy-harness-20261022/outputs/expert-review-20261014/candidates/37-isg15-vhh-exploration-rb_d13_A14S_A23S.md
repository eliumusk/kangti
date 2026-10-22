# isg15-vhh-exploration / `rb_d13_A14S_A23S`

- **结论**：15/15 全部通过（run `20261014-isg15-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（9 处突变；结构 `workers/routeB/designs/rb_d13_A14S_A23S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.925）
- **完整证据**：`runs/20261014-isg15-vhh-night-r1a-001/workers/routeB/reward-v1/reward-report.json`

## 序列

```
QLQLVETGGGQVQSGGSLRLSCSASGRTFAGLSVKWFRQPPGAEREWVAHISSTGTSTHYADSVKGRFTISRDYDRNMVYLQMSSLKPEDTAVYYCHALTLWPEPPQLYWGQGIQVTVSS
```
- 与 seed 等长：9 处不同：L11Q, A14S, A23S, T52S（CDR）, S56T（CDR）, S99L（CDR）, K105P（CDR）, H106P（CDR）, D108L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 4.38 | lt 6.0 | +27.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7764 | gt 0.23 | +237.6% |
| `external_plddt` | 0.8998 | ge 0.8 | +12.5% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.84 | ge 0.8 | +5.0% |
| `external_pae` | 5.8114 | lt 8 | +27.4% |
| `ipsae` | 0.6735 | ge 0.6 | +12.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.5909 | ge 0.5 | +18.2% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 45.45 | ge 45 | +1.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_ptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T02:18:47 | None | None | `workers/routeB/designs/rb_d13_A14S_A23S` | `None` |
| `reward` | completed | 2026-10-14T04:11:55 | None | None | `workers/routeB/reward-v1` | `workers/routeB/candidates-v1.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T02:56:46 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-isg15-vhh-night-r1a-001/workers/routeB; cat > result.md <<'MD' # routeB result — Human ISG15 C78S / VHH 保守优化 worker: rout` |
| 2026-10-14T03:35:51 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-isg15-vhh-night-r1a-001/workers/routeB; cat > result.md <<'MD' # routeB result — Human ISG15 C78S / VHH 保守优化（seed 起点 + 局部` |
| 2026-10-14T04:10:15 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261014-isg15-vhh-night-r1a-001/workers/routeB; cat > result.md <<'MD' # routeB result — Human ISG15 C78S / VHH 保守优化（seed 起点 + 局部` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
