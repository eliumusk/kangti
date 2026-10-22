# cd9-ec2-vhh-exploration / `r10-v48i`

- **结论**：15/15 全部通过（run `20261015-cd9-ec2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/designs/r10-v48i/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9675）
- **完整证据**：`runs/20261015-cd9-ec2-vhh-sft-wave1b-001/workers/route-b-conservative/reward-06/reward-report.json`

## 序列

```
EVQLVESGGRLVRTGGSLRLSCAASGRTFSNYVMGWFRQAPGKEREVIAAITWSGDVSWHADFVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCAATERWGLRAPADWASWGQGTQVTVSS
```
- 与 seed 等长：4 处不同：V48I, I57V（CDR）, T58S（CDR）, G111A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.57 | lt 6.0 | +73.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8006 | gt 0.23 | +248.1% |
| `external_plddt` | 0.9141 | ge 0.8 | +14.3% |
| `external_iptm` | 0.81 | ge 0.75 | +8.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.649 | lt 8 | +41.9% |
| `ipsae` | 0.6251 | ge 0.6 | +4.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.8125 | ge 0.5 | +62.5% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_iptm`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T15:04:27 | None | None | `workers/route-b-conservative/designs/r10-v48i` | `None` |
| `reward` | completed | 2026-10-15T15:05:05 | None | None | `workers/route-b-conservative/reward-06` | `workers/route-b-conservative/candidates-06.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:17:30 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-cd9-ec2-vhh-sft-wave1b-001; python3 - <<'PY' from pathlib import Path WD=Path('workers/route-b-conservative') p=WD/'mkpar` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
