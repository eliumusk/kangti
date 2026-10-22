# cep164-ntd-vhh-exploration / `b1_tl_t015b_mpnn-035_05__L11T_A14S_A39S`

- **结论**：15/15 全部通过（run `20261015-cep164-ntd-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9145）
- **完整证据**：`runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed-patch/reward-rescue1-1/reward-report.json`

## 序列

```
QVQLQESGGGTVQSGGSLNLSCVASGDFSANYMGWYRQSPGKQRDLVADISKDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALAGRAFEYWGQGTQVTVSS
```
- 与 seed 等长：11 处不同：L11T, A14S, S27D（CDR）, S28F（CDR）, H29S（CDR）, F30A（CDR）, S32Y（CDR）, A39S, N52K（CDR）, V99L（CDR）, S105E（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.18 | lt 6.0 | +63.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5234 | gt 0.23 | +127.6% |
| `external_plddt` | 0.9078 | ge 0.8 | +13.5% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.667 | lt 8 | +41.7% |
| `ipsae` | 0.7764 | ge 0.6 | +29.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 0.6667 | ge 0.5 | +33.3% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 51.85 | ge 45 | +15.2% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | waiting_gpu | 2026-10-15T13:45:42 | None | None | `workers/route-b-seed-patch/reward-rescue1-1` | `workers/route-b-seed-patch/batches/rescue1-1.json` |
| `reward` | completed | 2026-10-15T13:46:37 | None | None | `workers/route-b-seed-patch/reward-rescue1-1` | `workers/route-b-seed-patch/batches/rescue1-1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
