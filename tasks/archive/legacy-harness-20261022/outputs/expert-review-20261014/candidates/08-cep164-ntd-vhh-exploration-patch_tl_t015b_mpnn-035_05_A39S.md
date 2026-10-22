# cep164-ntd-vhh-exploration / `patch_tl_t015b_mpnn-035_05_A39S`

- **结论**：15/15 全部通过（run `20261014-cep164-ntd-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9316）
- **完整证据**：`runs/20261014-cep164-ntd-vhh-night-r1b-001/workers/route-b-conservative/reward-patch/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCVASGDFSANYMGWYRQSPGKQRDLVADISKDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALAGRAFEYWGQGTQVTVSS
```
- 与 seed 等长：9 处不同：S27D（CDR）, S28F（CDR）, H29S（CDR）, F30A（CDR）, S32Y（CDR）, A39S, N52K（CDR）, V99L（CDR）, S105E（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.32 | lt 6.0 | +61.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5371 | gt 0.23 | +133.5% |
| `external_plddt` | 0.9077 | ge 0.8 | +13.5% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.6291 | lt 8 | +42.1% |
| `ipsae` | 0.778 | ge 0.6 | +29.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 0.6923 | ge 0.5 | +38.5% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 17.0 | ge 3 | +466.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T03:17:23 | None | None | `workers/route-b-conservative/reward-patch` | `workers/route-b-conservative/batches/patch-1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
