# cep164-ntd-vhh-exploration / `m2_des_m0_des_an1_design_04_s1n1_s4n3`

- **结论**：15/15 全部通过（run `20261015-cep164-ntd-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.8462）
- **完整证据**：`runs/20261015-cep164-ntd-vhh-sft-wave1-002/workers/route-a-anchored/reward-hs-m02/reward-report.json`

## 序列

```
QVQLQESGGGLVQSGGSLNLSCTASSGYAFSMMGWYRQAPGKQRDLVADLSSSGLTNYADSVKDRFTISTNNAKNSVTLQMNNLKPEDTAVYYCHGVLLSGRAFLYWGQGTQVTVSS
```
- 与 seed 等长：20 处不同：A14S, V23T, G26S（CDR）, S27G（CDR）, S28Y（CDR）, H29A（CDR）, N31S（CDR）, S32M（CDR）, I50L（CDR）, N52S（CDR）, D53S（CDR）, V55L（CDR）, A76S, Y78T, N95H（CDR）, A96G（CDR）, A98L（CDR）, V99L（CDR）, A100S（CDR）, S105L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.15 | lt 6.0 | +64.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.4142 | gt 0.23 | +80.1% |
| `external_plddt` | 0.8943 | ge 0.8 | +11.8% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.9907 | lt 8 | +37.6% |
| `ipsae` | 0.694 | ge 0.6 | +15.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.6333 | ge 0.5 | +26.7% |
| `interface_shape_comp` | 0.67 | ge 0.6 | +11.7% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T10:09:22 | None | None | `workers/route-a-anchored/reward-hs-m02` | `workers/route-a-anchored/batches/hs-m-02.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
