# gsn-vhh-exploration / `probe-h1d-r101a-d114e`

- **结论**：15/15 全部通过（run `20261015-gsn-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/main-probe/probe-h1d-r101a-d114e/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9683）
- **完整证据**：`runs/20261015-gsn-vhh-sft-wave1-001/workers/main-probe/reward-01/reward-report.json`

## 序列

```
VQLQESGGGLVQAGGSLRLSCAASGRTFSSFVMGWFRQAPGKEREFVASISRDGSQTRYADSAKGRFTISKDNAKNTVSLQMDNLNPDDTAVYYCAADLHAPYGPGSQRTDDYETWGQGTQVTVSS
```
- 与 seed 等长：4 处不同：S53D（CDR）, V56Q（CDR）, R101A（CDR）, D114E（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.71 | lt 6.0 | +38.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5913 | gt 0.23 | +157.1% |
| `external_plddt` | 0.9161 | ge 0.8 | +14.5% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 4.5847 | lt 8 | +42.7% |
| `ipsae` | 0.6251 | ge 0.6 | +4.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 10 | ge 1 | +900.0% |
| `percent_interface_cdr` | 0.9333 | ge 0.5 | +86.7% |
| `interface_shape_comp` | 0.77 | ge 0.6 | +28.3% |
| `interface_hbonds` | 7.0 | ge 3 | +133.3% |
| `surface_hydrophobicity` | 0.3 | le 0.4 | +25.0% |
| `interface_hydrophobicity` | 46.67 | ge 45 | +3.7% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T09:27:00 | None | None | `workers/main-probe/probe-h1d-r101a-d114e` | `None` |
| `reward` | waiting_gpu | 2026-10-15T09:27:17 | None | None | `workers/main-probe/reward-01` | `workers/main-probe/candidates-probe-01.json` |
| `reward` | completed | 2026-10-15T09:32:46 | None | None | `workers/main-probe/reward-01` | `workers/main-probe/candidates-probe-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T09:37:17 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-gsn-vhh-sft-wave1-001 && cat > workers/coordination/feedback-01-route-b.md <<'EOF' # 反馈 01（给 conservative 路线子智能体）—— 主会话 p` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
