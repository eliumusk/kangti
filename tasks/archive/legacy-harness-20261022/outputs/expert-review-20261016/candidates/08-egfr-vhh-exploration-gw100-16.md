# egfr-vhh-exploration / `gw100-16`

- **结论**：15/15 全部通过（run `20261015-egfr-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.8934）
- **完整证据**：`runs/20261015-egfr-vhh-sft-wave1b-001/workers/route-a-anchored-gen/reward-r2-raw/reward-report.json`

## 序列

```
QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAYGTGYYSTTSDYDYWGEGTQVTV
```
- 与 seed 等长：16 处不同：R27D（CDR）, S31P（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, A97G（CDR）, A98L（CDR）, A100Y（CDR）, S102T（CDR）, A103G（CDR）, W104Y（CDR）, G106S（CDR）, L108T（CDR）, Y109S（CDR）, E110D（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.08 | lt 6.0 | +15.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7292 | gt 0.23 | +217.0% |
| `external_plddt` | 0.9304 | ge 0.8 | +16.3% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.5454 | lt 8 | +43.2% |
| `ipsae` | 0.6826 | ge 0.6 | +13.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.5455 | ge 0.5 | +9.1% |
| `interface_shape_comp` | 0.6 | ge 0.6 | +0.0% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.27 | le 0.4 | +32.5% |
| `interface_hydrophobicity` | 45.45 | ge 45 | +1.0% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `interface_hydrophobicity`, `percent_interface_cdr`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | waiting_gpu | 2026-10-15T13:28:21 | None | None | `workers/route-a-anchored-gen/reward-r2-raw` | `workers/route-a-anchored-gen/candidates-r2-raw.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:15:31 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-egfr-vhh-sft-wave1b-001/workers/route-a-anchored-gen && cat > result.md <<'MD' # result.md — route A (anchored-gen), run ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
