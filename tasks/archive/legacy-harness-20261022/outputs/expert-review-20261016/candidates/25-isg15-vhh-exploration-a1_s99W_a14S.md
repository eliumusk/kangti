# isg15-vhh-exploration / `a1_s99W_a14S`

- **结论**：15/15 全部通过（run `20261015-isg15-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/routeA-gen-anchored/designs/a1/a1_s99W_a14S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9167）
- **完整证据**：`runs/20261015-isg15-vhh-sft-wave1-002/workers/routeA-gen-anchored/reward-A2b/reward-report.json`

## 序列

```
QLQLVETGGGQVQSGGSLRLSCAASGRTFAGLSVKWFRQPPGAEREWVAHISSDGKTTHYADSVKGRFTISRDYDRNMVYLQMSSLKPEDTAVYYCHAWTLWPEPPQLYWGQGIQVTVSS
```
- 与 seed 等长：10 处不同：L11Q, A14S, T52S（CDR）, T54D（CDR）, S56K（CDR）, S57T（CDR）, S99W（CDR）, K105P（CDR）, H106P（CDR）, D108L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 4.26 | lt 6.0 | +29.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7613 | gt 0.23 | +231.0% |
| `external_plddt` | 0.8996 | ge 0.8 | +12.4% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.84 | ge 0.8 | +5.0% |
| `external_pae` | 5.7232 | lt 8 | +28.5% |
| `ipsae` | 0.6869 | ge 0.6 | +14.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.619 | ge 0.5 | +23.8% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 47.62 | ge 45 | +5.8% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T12:11:00 | None | None | `workers/routeA-gen-anchored/designs/a1/a1_s99W_a14S` | `None` |
| `reward` | completed | 2026-10-15T12:34:45 | None | None | `workers/routeA-gen-anchored/reward-A2b` | `workers/routeA-gen-anchored/cands/a2b.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:15:12 | `IgGM` | `cd /data/fenyiliu/kangti/runs/20261015-isg15-vhh-sft-wave1-002/workers/routeA-gen-anchored && cat > result.md <<'EOF' # result.md — 路线 A：姿态锚定的生成式 CDR 重设计（`worke` |
| 2026-10-15T14:11:12 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-isg15-vhh-sft-wave1-002/workers/routeA-gen-anchored; cat >> result.md <<'MD' ## 追加轮（task-02，13:28–14:25 UTC） **范围**：只用 ta` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
