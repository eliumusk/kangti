# cep164-ntd-vhh-exploration / `u024-arc-nl`

- **结论**：15/15 全部通过（run `20261008-frozen-candidates-replication-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.7243）
- **完整证据**：`runs/20261008-frozen-candidates-replication-001/workers/primary_arc/reward/u024-arc-nl-seed-20261009-attempt-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGDHFAAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPTDISNPENYQYWGQGTQVTVSS
```
- 与 seed 不等长（seed 117 aa / 本条 126 aa，相似度 0.72）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.58 | lt 6.0 | +57.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.853 | gt 0.23 | +270.9% |
| `external_plddt` | 0.9405 | ge 0.8 | +17.6% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.92 | ge 0.8 | +15.0% |
| `external_pae` | 2.9872 | lt 8 | +62.7% |
| `ipsae` | 0.783 | ge 0.6 | +30.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.7826 | ge 0.5 | +56.5% |
| `interface_shape_comp` | 0.75 | ge 0.6 | +25.0% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-08T03:48:31 | 116.231 | 6 | `workers/primary_arc/reward/u024-arc-nl-seed-20261009-attempt-01` | `workers/primary_arc/inputs/u024-arc-nl/candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
