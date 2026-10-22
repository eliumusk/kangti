# ctla4-vhh-exploration / `b1_109N_76L`

- **结论**：15/15 全部通过（run `20261014-ctla4-vhh-night-r1b-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/design-b1r1/b1_109N_76L/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.928）
- **完整证据**：`runs/20261014-ctla4-vhh-night-r1b-002/workers/routeB-conservative/reward-01/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGLNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRNPSGYSVWGQGTQVTVS
```
- 与 seed 等长：9 处不同：K76L, A98S（CDR）, G102A（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109N（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.46 | lt 6.0 | +75.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7343 | gt 0.23 | +219.3% |
| `external_plddt` | 0.8985 | ge 0.8 | +12.3% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.1737 | lt 8 | +35.3% |
| `ipsae` | 0.6546 | ge 0.6 | +9.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.8947 | ge 0.5 | +78.9% |
| `interface_shape_comp` | 0.77 | ge 0.6 | +28.3% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 47.37 | ge 45 | +5.3% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_ptm`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T05:22:07 | None | None | `workers/routeB-conservative/design-b1r1/b1_109N_76L` | `None` |
| `reward` | waiting_gpu | 2026-10-14T05:23:44 | None | None | `workers/routeB-conservative/reward-01` | `workers/routeB-conservative/batches/batch-01.json` |
| `reward` | completed | 2026-10-14T05:45:47 | None | None | `workers/routeB-conservative/reward-01` | `workers/routeB-conservative/batches/batch-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T05:27:49 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-002/workers/routeB-conservative && cat > worklog.md <<'EOF' # routeB-conservative — worklog (run 2026` |
| 2026-10-14T06:39:10 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-002 setsid nohup python3 /data/fenyiliu/kangti/src/tools.py reward --output workers/routeB-conservati` |
| 2026-10-14T07:09:51 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-002/workers/routeB-conservative && cat > scripts/make_reports.py <<'PY' import json, glob, os rows=js` |
| 2026-10-14T07:47:03 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-002/workers/routeB-conservative && cat > scripts/make_reports.py <<'PY' import json, glob, os RULES=j` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
