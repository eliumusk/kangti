# egfr-vhh-exploration / `bb3_combo_mpnn1_f47y_y60t`

- **结论**：15/15 全部通过（run `20261002-egfr-vhh-prompt-a-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.8443）
- **完整证据**：`runs/20261002-egfr-vhh-prompt-a-002/workers/backbone/reward_final3/reward-report.json`

## 序列

```
QVKLEESGGGSVQTGGSLRLTCAASGDTNRPFGMGWFRQAPGKEREYVSGISYDGSKTGTADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGDDFYSTPSQYDFWGQGTQVTV
```
- 与 seed 等长：20 处不同：R27D（CDR）, S29N（CDR）, S31P（CDR）, Y32F（CDR）, F47Y, W53Y（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, Y60T, A97G（CDR）, A98L（CDR）, S102D（CDR）, A103D（CDR）, W104F（CDR）, G106S（CDR）, L108P（CDR）, Y109S（CDR）, E110Q（CDR）, Y113F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.2 | lt 6.0 | +63.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7672 | gt 0.23 | +233.6% |
| `external_plddt` | 0.9338 | ge 0.8 | +16.7% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.2502 | lt 8 | +46.9% |
| `ipsae` | 0.7354 | ge 0.6 | +22.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.5714 | ge 0.5 | +14.3% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.26 | le 0.4 | +35.0% |
| `interface_hydrophobicity` | 47.62 | ge 45 | +5.8% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `interface_shape_comp`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-03T02:12:10 | 412.593 | 0 | `workers/backbone/reward_final3` | `workers/backbone/candidates_final3.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
