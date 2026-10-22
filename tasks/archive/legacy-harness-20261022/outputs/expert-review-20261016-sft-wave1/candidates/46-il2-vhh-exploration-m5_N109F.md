# il2-vhh-exploration / `m5_N109F`

- **结论**：15/15 全部通过（run `20261015-il2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.5896）
- **完整证据**：`runs/20261015-il2-vhh-sft-wave1b-001/workers/lane-a-pose-gen/rw2-m5_b09mut_01/reward-report.json`

## 序列

```
EVQLLESGGGLVQPGGSLRLSCAASGSIPEDKFMAWWRQAPGKGKELVSAIPSDLISFYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCVLMSVKQFIDYVFFGIDDTTNVIWGQGTLVTVSS
```
- 与 seed 不等长（seed 122 aa / 本条 129 aa，相似度 0.59）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.72 | lt 6.0 | +71.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7188 | gt 0.23 | +212.5% |
| `external_plddt` | 0.8819 | ge 0.8 | +10.2% |
| `external_iptm` | 0.8 | ge 0.75 | +6.7% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 6.1197 | lt 8 | +23.5% |
| `ipsae` | 0.613 | ge 0.6 | +2.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.9375 | ge 0.5 | +87.5% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 3.0 | ge 3 | +0.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`interface_hbonds`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T14:55:07 | None | None | `workers/lane-a-pose-gen/rw2-m5_b09mut_01` | `workers/lane-a-pose-gen/shards/flt/m5_b09mut_01.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
