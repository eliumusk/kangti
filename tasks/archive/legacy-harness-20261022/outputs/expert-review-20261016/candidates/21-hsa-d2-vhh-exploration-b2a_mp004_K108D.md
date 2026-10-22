# hsa-d2-vhh-exploration / `b2a_mp004_K108D`

- **结论**：15/15 全部通过（run `20261015-hsa-d2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9016）
- **完整证据**：`runs/20261015-hsa-d2-vhh-sft-wave1b-001/workers/track-b-conservative/reward-07/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTLSSDVSDYRYWGQGTLVTVSS
```
- 与 seed 等长：12 处不同：Y27P（CDR）, M28D（CDR）, S29A（CDR）, S30A（CDR）, Y54L（CDR）, T58V（CDR）, A98L（CDR）, T103S（CDR）, M104S（CDR）, V105D（CDR）, A107S（CDR）, N108D（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.12 | lt 6.0 | +64.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.836 | gt 0.23 | +263.5% |
| `external_plddt` | 0.9161 | ge 0.8 | +14.5% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 4.4935 | lt 8 | +43.8% |
| `ipsae` | 0.8141 | ge 0.6 | +35.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.8333 | ge 0.5 | +66.7% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T13:53:36 | None | None | `workers/track-b-conservative/reward-07` | `workers/track-b-conservative/batches/07.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:33:10 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-001; cat > workers/track-b-conservative/result.md <<'MDEOF' # track-b-conservative (route B, 保守优化) ` |
| 2026-10-15T15:50:01 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-001; cat > workers/track-b-conservative/result.md <<'MDEOF' # track-b-conservative (route B, 保守优化) ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
