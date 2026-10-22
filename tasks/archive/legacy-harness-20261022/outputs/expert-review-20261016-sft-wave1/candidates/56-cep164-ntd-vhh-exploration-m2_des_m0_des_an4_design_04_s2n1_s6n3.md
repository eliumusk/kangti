# cep164-ntd-vhh-exploration / `m2_des_m0_des_an4_design_04_s2n1_s6n3`

- **结论**：15/15 全部通过（run `20261015-cep164-ntd-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.8547）
- **完整证据**：`runs/20261015-cep164-ntd-vhh-sft-wave1-002/workers/route-a-anchored/reward-rs-00/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCVASDEVTFNVMGWYRQSPGKQRDLVADISSAGITNYADSVKDRFTISTNNAKNAVTLQMNNLKSEDTATYYCYGVVLSGRAFLYWGQGTQVTVSS
```
- 与 seed 等长：18 处不同：G26D（CDR）, S27E（CDR）, S28V（CDR）, H29T（CDR）, S32V（CDR）, A39S, N52S（CDR）, D53A（CDR）, V55I（CDR）, Y78T, P86S, V91T, N95Y（CDR）, A96G（CDR）, A98V（CDR）, V99L（CDR）, A100S（CDR）, S105L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.64 | lt 6.0 | +56.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.361 | gt 0.23 | +57.0% |
| `external_plddt` | 0.8873 | ge 0.8 | +10.9% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.3136 | lt 8 | +33.6% |
| `ipsae` | 0.695 | ge 0.6 | +15.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 0.6207 | ge 0.5 | +24.1% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.36 | le 0.4 | +10.0% |
| `interface_hydrophobicity` | 51.72 | ge 45 | +14.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T11:11:46 | None | None | `workers/route-a-anchored/reward-rs-00` | `workers/route-a-anchored/batches/rs-00.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
