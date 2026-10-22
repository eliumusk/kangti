# ctla4-vhh-exploration / `ctrl_r6_109W_31A_30A`

- **结论**：15/15 全部通过（run `20261014-ctla4-vhh-night-r1a-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.928）
- **完整证据**：`runs/20261014-ctla4-vhh-night-r1a-002/workers/routeB-conservative/reward-07/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANAATCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRWPSGYSVWGQGTQVTVS
```
- 与 seed 等长：9 处不同：S30A（CDR）, N31A（CDR）, A98S（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109W（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.4 | lt 6.0 | +76.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.706 | gt 0.23 | +207.0% |
| `external_plddt` | 0.8973 | ge 0.8 | +12.2% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 5.2069 | lt 8 | +34.9% |
| `ipsae` | 0.6332 | ge 0.6 | +5.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.8095 | ge 0.5 | +61.9% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 52.38 | ge 45 | +16.4% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T05:57:04 | None | None | `workers/routeB-conservative/reward-07` | `workers/routeB-conservative/batch-07.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T06:41:41 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1a-002/workers/routeB-conservative && cat > result.md <<'MD' # 路线 B（保守序列/局部骨架优化）— result.md - run：`20261` |
| 2026-10-14T06:49:43 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1a-002/workers/routeB-conservative && cat > result.md <<'MD' # 路线 B（保守序列 / 局部骨架优化）— result.md - run：`202` |
| 2026-10-14T07:46:23 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1a-002/workers/routeB-conservative && cat > result.md <<'MD' # 路线 B（保守序列 / 局部骨架优化）— result.md - run：`202` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
