# il2-vhh-exploration / `p18-I104N`

- **结论**：15/15 全部通过（run `20261015-il2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/lane-b-cons-repose/p18-design/I104N/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.5976）
- **完整证据**：`runs/20261015-il2-vhh-sft-wave1b-001/workers/lane-b-cons-repose/reward-p18-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQPGGSLRLSCAASGTIPDDKFMAWWRQAPGKGKELVSAIPSPLYTFYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCVLMSVRQFNDYKFNGINDESNVVWGQGTLVTVSS
```
- 与 seed 不等长（seed 122 aa / 本条 129 aa，相似度 0.60）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.4 | lt 6.0 | +60.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6952 | gt 0.23 | +202.3% |
| `external_plddt` | 0.8817 | ge 0.8 | +10.2% |
| `external_iptm` | 0.81 | ge 0.75 | +8.0% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 6.0637 | lt 8 | +24.2% |
| `ipsae` | 0.6318 | ge 0.6 | +5.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.9231 | ge 0.5 | +84.6% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 4.0 | ge 3 | +33.3% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 53.85 | ge 45 | +19.7% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_ptm`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T15:16:15 | None | None | `workers/lane-b-cons-repose/p18-design/I104N` | `None` |
| `reward` | completed | 2026-10-15T15:16:22 | None | None | `workers/lane-b-cons-repose/reward-p18-01` | `workers/lane-b-cons-repose/p18-shards/candidates-p18-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:23:17 | `tools.py sample` | `cd /data/fenyiliu/kangti/runs/20261015-il2-vhh-sft-wave1b-001/workers/lane-b-cons-repose/ && cat > result.md <<'MDEOF' # lane-b-cons-repose — Route B (conservat` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
