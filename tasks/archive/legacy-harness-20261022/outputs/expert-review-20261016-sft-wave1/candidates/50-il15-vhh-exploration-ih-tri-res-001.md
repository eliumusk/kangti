# il15-vhh-exploration / `ih-tri-res-001`

- **结论**：15/15 全部通过（run `20261015-il15-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/gen-anchored/design-ih-tri-res-001/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.6585）
- **完整证据**：`runs/20261015-il15-vhh-sft-wave1b-001/workers/gen-anchored/reward-rfa12b-cands-ih-tri-resamples/reward-report.json`

## 序列

```
QVQLVESGGGLVQPGGSLRLSCAASGGDFSTYSLGWFRQAPGQGLEAVAAISSDGTKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCAAVKSKDIKPGVPALYKYWGQGTLVTVS
```
- 与 seed 不等长（seed 122 aa / 本条 124 aa，相似度 0.66）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.86 | lt 6.0 | +69.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7707 | gt 0.23 | +235.1% |
| `external_plddt` | 0.9118 | ge 0.8 | +14.0% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.7872 | lt 8 | +40.2% |
| `ipsae` | 0.6268 | ge 0.6 | +4.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 0.9412 | ge 0.5 | +88.2% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 52.94 | ge 45 | +17.6% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_ptm`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:43:11 | None | None | `workers/gen-anchored/design-ih-tri-res-001` | `None` |
| `reward` | completed | 2026-10-15T14:45:14 | None | None | `workers/gen-anchored/reward-rfa12b-cands-ih-tri-resamples` | `workers/gen-anchored/cands-ih-tri-resamples.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T14:52:18 | `tools.py sample` | `cd /data/fenyiliu/kangti/runs/20261015-il15-vhh-sft-wave1b-001; cat > workers/gen-anchored/feedback-to-mainsession-05.md <<'EOF' # 路线 A → 主会话（14:52 UTC）：**本 run` |
| 2026-10-15T14:52:34 | `tools.py sample` | `cd /data/fenyiliu/kangti/runs/20261015-il15-vhh-sft-wave1b-001 && apply_patch <<'PATCH' *** Begin Patch *** Update File: workers/gen-anchored/result.md @@ -- **` |
| 2026-10-15T14:54:51 | `tools.py design` | `R=/data/fenyiliu/kangti/runs/20261015-il15-vhh-sft-wave1b-001 cat > $R/workers/cons-opt/feedback-mainsession-07.md <<'EOF' # 主会话反馈 07（14:57 UTC）——**15/15 已经做出来了` |
| 2026-10-15T14:58:06 | `tools.py sample` | `cd /data/fenyiliu/kangti/runs/20261015-il15-vhh-sft-wave1b-001 && apply_patch <<'PATCH' *** Begin Patch *** Update File: workers/gen-anchored/result.md @@ **先失败` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
