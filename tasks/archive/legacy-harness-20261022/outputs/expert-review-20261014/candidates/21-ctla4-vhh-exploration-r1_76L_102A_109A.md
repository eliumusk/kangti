# ctla4-vhh-exploration / `r1_76L_102A_109A`

- **结论**：15/15 全部通过（run `20261014-ctla4-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/routeB-conservative/design-r1/r1_76L_102A_109A/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.92）
- **完整证据**：`runs/20261014-ctla4-vhh-night-r1b-001/workers/routeB-conservative/reward-01/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGLNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRAPSGYSVWGQGTQVTVS
```
- 与 seed 等长：9 处不同：K76L, A98S（CDR）, G102A（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109A（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.38 | lt 6.0 | +77.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7205 | gt 0.23 | +213.3% |
| `external_plddt` | 0.8998 | ge 0.8 | +12.5% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.1905 | lt 8 | +35.1% |
| `ipsae` | 0.6463 | ge 0.6 | +7.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.8889 | ge 0.5 | +77.8% |
| `interface_shape_comp` | 0.78 | ge 0.6 | +30.0% |
| `interface_hbonds` | 12.0 | ge 3 | +300.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 55.56 | ge 45 | +23.5% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T02:17:10 | None | None | `workers/routeB-conservative/design-r1/r1_76L_102A_109A` | `None` |
| `reward` | waiting_gpu | 2026-10-14T02:17:47 | None | None | `workers/routeB-conservative/reward-01` | `workers/routeB-conservative/batch-01.json` |
| `reward` | completed | 2026-10-14T02:18:52 | None | None | `workers/routeB-conservative/reward-01` | `workers/routeB-conservative/batch-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T02:26:25 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-001 && date -u && cat > workers/routeB-conservative/result.md <<'EOF' # 路线 B（保守优化）— result **口径声明**：本` |
| 2026-10-14T04:24:15 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-001 && cat > workers/routeB-conservative/result.md <<'MD' # 路线 B（保守优化）— result **口径声明（必读）**：本文件所有分数都来` |
| 2026-10-14T04:24:44 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-001 && python3 - <<'PY' import json,os W='workers/routeB-conservative' t=open(f'{W}/result.md').read(` |
| 2026-10-14T04:26:06 | `ProteinMPNN` | `cd /data/fenyiliu/kangti/runs/20261014-ctla4-vhh-night-r1b-001 && cat > workers/routeB-conservative/task-02.md <<'TASKEOF' # task-02 — 路线 B 第二轮：扩大"独立 15/15 序列"的` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
