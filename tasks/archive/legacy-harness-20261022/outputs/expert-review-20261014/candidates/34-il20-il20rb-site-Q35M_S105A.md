# il20-il20rb-site / `Q35M_S105A`

- **结论**：15/15 全部通过（run `20261014-il20-il20rb-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/cons-b-repair/designs/Q35M_S105A/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6719）
- **完整证据**：`runs/20261014-il20-il20rb-night-r1a-001/workers/cons-b-repair/reward-13/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGDISSHPLMMYSLGWFRQAPGQGLEAVAAIDGDGSKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCAAKKAYINVNPFDPSEYEYWGQGTLVTVS
```
- 与 seed 不等长（seed 127 aa / 本条 129 aa，相似度 0.67）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.25 | lt 6.0 | +62.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.789 | gt 0.23 | +243.0% |
| `external_plddt` | 0.8995 | ge 0.8 | +12.4% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 4.8684 | lt 8 | +39.1% |
| `ipsae` | 0.6556 | ge 0.6 | +9.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 46.67 | ge 45 | +3.7% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T02:44:39 | None | None | `workers/cons-b-repair/designs/Q35M_S105A` | `None` |
| `reward` | completed | 2026-10-14T04:04:31 | None | None | `workers/cons-b-repair/reward-13` | `workers/cons-b-repair/panels/report-Q35M_S105A.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T04:03:52 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1a-001 ps -ef \| grep -E "reward-08" \| grep -v grep \| awk '{print $2}' \| xargs -r kill sleep 2; ps -ef ` |
| 2026-10-14T04:04:30 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1a-001 ps -ef \| grep "[r]eward --output workers/cons-b-repair/reward-08" \| awk '{print $2}' \| xargs -r` |
| 2026-10-14T04:32:27 | `germinal` | `cat > /data/fenyiliu/kangti/runs/20261014-il20-il20rb-night-r1a-001/workers/gen-a-pose-anchored/result.md <<'MD' # 路线 A 结果：姿态锚定生成式 + 历史复用评分（worker `gen-a-pose-a` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
