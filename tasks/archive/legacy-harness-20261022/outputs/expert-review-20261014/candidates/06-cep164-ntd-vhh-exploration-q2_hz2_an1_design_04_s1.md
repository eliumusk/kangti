# cep164-ntd-vhh-exploration / `q2_hz2_an1_design_04_s1`

- **结论**：15/15 全部通过（run `20261014-cep164-ntd-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9231）
- **完整证据**：`runs/20261014-cep164-ntd-vhh-night-r1a-001/workers/anchor-gen/reward-a2t-1/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCVASSSITFSMMGWYRQAPGKQRDLVADISSSGSTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCAGVVLAGRAFLYWGQGTQVTVSS
```
- 与 seed 等长：13 处不同：G26S（CDR）, S28I（CDR）, H29T（CDR）, N31S（CDR）, S32M（CDR）, N52S（CDR）, D53S（CDR）, V55S（CDR）, N95A（CDR）, A96G（CDR）, A98V（CDR）, V99L（CDR）, S105L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.44 | lt 6.0 | +76.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5503 | gt 0.23 | +139.3% |
| `external_plddt` | 0.9158 | ge 0.8 | +14.5% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.4038 | lt 8 | +45.0% |
| `ipsae` | 0.7675 | ge 0.6 | +27.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.6429 | ge 0.5 | +28.6% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 53.57 | ge 45 | +19.0% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-14T03:17:15 | None | None | `workers/anchor-gen/reward-a2t-1` | `workers/anchor-gen/candidates-a2t-1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
