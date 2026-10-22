# cep164-ntd-vhh-exploration / `p2_patch_tl_t015b_mpnn-035_02_T56V__A39S`

- **结论**：15/15 全部通过（run `20261015-cep164-ntd-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9231）
- **完整证据**：`runs/20261015-cep164-ntd-vhh-sft-wave1-002/workers/route-b-seed-patch/reward-p0b/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCVASGDFSANYMGWYRQSPGKQRDLVADISKDGVVNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALAGRAFNYWGQGTQVTVSS
```
- 与 seed 等长：10 处不同：S27D（CDR）, S28F（CDR）, H29S（CDR）, F30A（CDR）, S32Y（CDR）, A39S, N52K（CDR）, T56V（CDR）, V99L（CDR）, S105N（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.12 | lt 6.0 | +64.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.556 | gt 0.23 | +141.7% |
| `external_plddt` | 0.9035 | ge 0.8 | +12.9% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 4.8224 | lt 8 | +39.7% |
| `ipsae` | 0.7912 | ge 0.6 | +31.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 0.6786 | ge 0.5 | +35.7% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 18.0 | ge 3 | +500.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T10:07:24 | None | None | `workers/route-b-seed-patch/reward-p0b` | `workers/route-b-seed-patch/candidates/p0b.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
