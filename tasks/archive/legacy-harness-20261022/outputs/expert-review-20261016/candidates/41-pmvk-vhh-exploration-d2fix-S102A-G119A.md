# pmvk-vhh-exploration / `d2fix-S102A-G119A`

- **结论**：15/15 全部通过（run `20261015-pmvk-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/lane-a-anchored-gen/repack/d2fix-S102A-G119A/design.pdb`）
- **与已知/seed binder 的关系**：seed_length_changed（相似度 0.8213）
- **完整证据**：`runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen/reward-d2fix-04/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGSFDFSSYTMGWFRQAPGKGRELVAAISGGSGSVTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASAIGIRSRRGAEAAAKAPAMFGYWGQGTQVTVSS
```
- 与 seed 不等长（seed 129 aa / 本条 134 aa，相似度 0.82）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.64 | lt 6.0 | +6.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8135 | gt 0.23 | +253.7% |
| `external_plddt` | 0.8983 | ge 0.8 | +12.3% |
| `external_iptm` | 0.89 | ge 0.75 | +18.7% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.5396 | lt 8 | +30.8% |
| `ipsae` | 0.7535 | ge 0.6 | +25.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`sc_rmsd`, `surface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:57:32 | None | None | `workers/lane-a-anchored-gen/repack/d2fix-S102A-G119A` | `None` |
| `reward` | completed | 2026-10-15T14:12:06 | None | None | `workers/lane-a-anchored-gen/reward-d2fix-04` | `workers/lane-a-anchored-gen/candidates/candidates-d2fix-04.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T14:13:01 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen; cat > result.md <<'EOF' # Lane A 结果（姿态锚定生成式：BoltzGen `nanobody-anythi` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
