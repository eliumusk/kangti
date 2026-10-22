# epo-vhh-exploration / `lB-R1-T56V-S30A`

- **结论**：15/15 全部通过（run `20261015-epo-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/laneB-conservative/designs/lB-R1-T56V-S30A/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.7288）
- **完整证据**：`runs/20261015-epo-vhh-sft-wave1-002/workers/laneB-conservative/reward-r1-wave3a/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFADYAMGWFRQAPGKGRELVAAIYGSTVYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASPYTNFTDTSDYKYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 121 aa，相似度 0.73）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.96 | lt 6.0 | +34.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8169 | gt 0.23 | +255.2% |
| `external_plddt` | 0.8844 | ge 0.8 | +10.5% |
| `external_iptm` | 0.85 | ge 0.75 | +13.3% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 5.539 | lt 8 | +30.8% |
| `ipsae` | 0.6875 | ge 0.6 | +14.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.8 | ge 0.5 | +60.0% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 13.0 | ge 3 | +333.3% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:55:03 | None | None | `workers/laneB-conservative/designs/lB-R1-T56V-S30A` | `None` |
| `reward` | completed | 2026-10-15T10:59:41 | None | None | `workers/laneB-conservative/reward-r1-wave3a` | `workers/laneB-conservative/batches/batch-r1-wave3a.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:25:13 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1-002/workers/laneB-conservative && cat > result.md <<'MD' # Lane B (conservative optimisation, EPO VHH) ` |
| 2026-10-15T11:45:42 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1-002/workers/laneB-conservative && cat > result.md <<'MD' # Lane B (conservative optimisation, EPO VHH) ` |
| 2026-10-15T12:03:09 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1-002 && cat > workers/laneB-conservative/task-02.md <<'TASK' # Task 02 — Lane B 收尾：把账本/表格与最终状态对齐，补齐第 7 条` |
| 2026-10-15T12:08:44 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-epo-vhh-sft-wave1-002/workers/laneB-conservative && cat > /tmp/new_result.md <<'MD' # Lane B (conservative optimisation, ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
