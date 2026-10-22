# il4ra-vhh-exploration / `repro-52H`

- **结论**：15/15 全部通过（run `20261015-il4ra-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9322）
- **完整证据**：`runs/20261015-il4ra-vhh-sft-wave1-001/workers/route-b-conservative/reward-h1/reward-report.json`

## 序列

```
EVQLQESGGGLVQPGGSLRLSCAASSSISSMYCMAWFRQAPGKGLEAVASIHPRTGKTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASDNDGNCQDYWGKGTLVTVS
```
- 与 seed 等长：8 处不同：G26S（CDR）, T28I（CDR）, Y30S（CDR）, R31M（CDR）, R52H（CDR）, S55T（CDR）, R57K（CDR）, A58T（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.79 | lt 6.0 | +70.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7208 | gt 0.23 | +213.4% |
| `external_plddt` | 0.9008 | ge 0.8 | +12.6% |
| `external_iptm` | 0.89 | ge 0.75 | +18.7% |
| `external_ptm` | 0.82 | ge 0.8 | +2.5% |
| `external_pae` | 6.4835 | lt 8 | +19.0% |
| `ipsae` | 0.7086 | ge 0.6 | +18.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.5417 | ge 0.5 | +8.3% |
| `interface_shape_comp` | 0.78 | ge 0.6 | +30.0% |
| `interface_hbonds` | 4.0 | ge 3 | +33.3% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 58.33 | ge 45 | +29.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `percent_interface_cdr`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T11:24:57 | None | None | `workers/route-b-conservative/reward-h1` | `workers/route-b-conservative/batches/candidates-h1.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:59:10 | `ProteinMPNN` | `cd /data/fenyiliu/kangti/runs/20261015-il4ra-vhh-sft-wave1-001 && cat > workers/route-b-conservative/result.md <<'MD' # 路线 B（保守优化：seed/BEST 骨架 + ProteinMPNN + P` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
