# cd86-vhh-exploration / `r1-p102DY-retry`

- **结论**：15/15 全部通过（run `20261015-cd86-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/designs-final/r1-p102DY/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.719）
- **完整证据**：`runs/20261015-cd86-vhh-sft-wave1-001/workers/route-b-conservative/reward-4/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGGTFSSYSMGWFRQAPGKGRELVAAIDSSGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASTAYLPASLLRDTSYWDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 127 aa，相似度 0.72）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.43 | lt 6.0 | +9.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.705 | gt 0.23 | +206.5% |
| `external_plddt` | 0.9159 | ge 0.8 | +14.5% |
| `external_iptm` | 0.81 | ge 0.75 | +8.0% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 4.6291 | lt 8 | +42.1% |
| `ipsae` | 0.603 | ge 0.6 | +0.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 64.29 | ge 45 | +42.9% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_ptm`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:35:32 | None | None | `workers/route-b-conservative/designs-final/r1-p102DY` | `None` |
| `reward` | completed | 2026-10-15T11:07:49 | None | None | `workers/route-b-conservative/reward-4` | `workers/route-b-conservative/candidates-reward-4.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:07:03 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-cd86-vhh-sft-wave1-001 && python3 -c " import json seq=json.load(open('workers/route-b-conservative/r1-all.json')) s=[r f` |
| 2026-10-15T11:25:39 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-cd86-vhh-sft-wave1-001/workers/route-b-conservative && python3 - <<'EOF' from pathlib import Path p = Path("scripts/write` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
