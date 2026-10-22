# cd86-vhh-exploration / `r3-A98V`

- **结论**：15/15 全部通过（run `20261015-cd86-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/designs-final/r3-A98V/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.719）
- **完整证据**：`runs/20261015-cd86-vhh-sft-wave1-001/workers/route-b-conservative/reward-3/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGGTFSSYSMGWFRQAPGKGRELVAAIDSSGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAVSTADLPASLLRDTSYWDYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 127 aa，相似度 0.72）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.32 | lt 6.0 | +11.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7097 | gt 0.23 | +208.6% |
| `external_plddt` | 0.9196 | ge 0.8 | +14.9% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 4.324 | lt 8 | +46.0% |
| `ipsae` | 0.6538 | ge 0.6 | +9.0% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.9286 | ge 0.5 | +85.7% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `ipsae`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | failed | 2026-10-15T10:38:49 | None | None | `workers/route-b-conservative/reward-3` | `workers/route-b-conservative/candidates-reward-3.json` |
| `design` | completed | 2026-10-15T10:53:53 | None | None | `workers/route-b-conservative/designs-final/r3-A98V` | `None` |
| `reward` | completed | 2026-10-15T10:56:12 | None | None | `workers/route-b-conservative/reward-3` | `workers/route-b-conservative/candidates-reward-3.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:13:48 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-cd86-vhh-sft-wave1-001/workers/route-b-conservative && cat > scripts/write_result.py <<'PYEOF' """Assemble result.md from` |
| 2026-10-15T11:25:39 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-cd86-vhh-sft-wave1-001/workers/route-b-conservative && python3 - <<'EOF' from pathlib import Path p = Path("scripts/write` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
