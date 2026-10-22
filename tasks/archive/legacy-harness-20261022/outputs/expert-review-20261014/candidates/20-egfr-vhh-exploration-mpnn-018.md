# egfr-vhh-exploration / `mpnn-018`

- **结论**：15/15 全部通过（run `20261002-egfr-vhh-prompt-a-001`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.5902）
- **完整证据**：`runs/20261002-egfr-vhh-prompt-a-001/workers/task04_mpnn_sequence/reward_batch8/reward-report.json`

## 序列

```
MVTLTESGGGEVKPGGSTTLSCAASGDIDRPFGYGWWRQKPGQEEEYVAGISWDGARTDVHPSFKGRASISTDRAAKTTTLTLRDLTPEDTAVYYCGAAAGEDLYSNSQYYDFWGQGTQLTV
```
- 与 seed 等长：54 处不同：Q1M, K3T, E5T, S11E, Q13K, T14P, L18T, R19T, T21S, R27D（CDR）, T28I（CDR）, S29D（CDR）, S31P（CDR）, Y32F（CDR）, M34Y, F37W, A40K, K43Q, R45E, F47Y, S49A, R54D（CDR）, D56A（CDR）, S57R（CDR）, G59D, Y60V, A61H, D62P, V64F, F68A, T69S, R72T, N74R, K76A, N77K, V79T, D80T, Q82T, M83L, N84R, S85D, K87T, I93V, A97G（CDR）, S102E（CDR）, A103D（CDR）, W104L（CDR）, G106S（CDR）, T107N（CDR）, L108S（CDR）, Y109Q（CDR）, E110Y（CDR）, Y113F（CDR）, V120L

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.01 | lt 6.0 | +49.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.635 | gt 0.23 | +176.1% |
| `external_plddt` | 0.9202 | ge 0.8 | +15.0% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.9503 | lt 8 | +38.1% |
| `ipsae` | 0.6456 | ge 0.6 | +7.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.625 | ge 0.5 | +25.0% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 45.83 | ge 45 | +1.8% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `ipsae`, `external_iptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261002-egfr-vhh-prompt-a-001/workers/task04_mpnn_sequence/design-provenance.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-02T18:04:53 | 5.746 | None | `workers/task04_mpnn_sequence/design_mpnn-018` | `None` |
| `reward` | completed | 2026-10-02T18:06:20 | 1723.354 | 4 | `workers/task04_mpnn_sequence/reward_batch8` | `workers/task04_mpnn_sequence/candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
