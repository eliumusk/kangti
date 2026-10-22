# cep164-ntd-vhh-exploration / `u017-arc-nl`

- **结论**：15/15 全部通过（run `20261008-frozen-candidates-replication-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.716）
- **完整证据**：`runs/20261008-frozen-candidates-replication-001/workers/primary_arc/reward/u017-arc-nl-seed-20261008-attempt-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSNFAAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGARTPLYPVDISNPANYQYWGQGTQVTVSS
```
- 与 seed 不等长（seed 117 aa / 本条 126 aa，相似度 0.72）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.67 | lt 6.0 | +72.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8171 | gt 0.23 | +255.3% |
| `external_plddt` | 0.9388 | ge 0.8 | +17.3% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 3.1178 | lt 8 | +61.0% |
| `ipsae` | 0.7816 | ge 0.6 | +30.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.7917 | ge 0.5 | +58.3% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 54.17 | ge 45 | +20.4% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-08T03:38:09 | 138.169 | 0 | `workers/primary_arc/reward/u017-arc-nl-seed-20261008-attempt-01` | `workers/primary_arc/inputs/u017-arc-nl/candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
