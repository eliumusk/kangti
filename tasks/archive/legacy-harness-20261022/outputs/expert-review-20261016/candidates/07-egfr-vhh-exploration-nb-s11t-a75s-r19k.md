# egfr-vhh-exploration / `nb-s11t-a75s-r19k`

- **结论**：15/15 全部通过（run `20261015-egfr-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/route-b-conservative/designs/nb-s11t-a75s-r19k/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8934）
- **完整证据**：`runs/20261015-egfr-vhh-sft-wave1-002/workers/route-b-conservative/reward-batchB-b3/reward-report.json`

## 序列

```
QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV
```
- 与 seed 等长：14 处不同：S11T, R19K, R27D（CDR）, S31P（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, A75S, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, Y109S（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.93 | lt 6.0 | +67.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7772 | gt 0.23 | +237.9% |
| `external_plddt` | 0.9348 | ge 0.8 | +16.8% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.2035 | lt 8 | +47.5% |
| `ipsae` | 0.7447 | ge 0.6 | +24.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.7647 | ge 0.5 | +52.9% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.29 | le 0.4 | +27.5% |
| `interface_hydrophobicity` | 52.94 | ge 45 | +17.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | waiting_gpu | 2026-10-15T10:22:56 | None | None | `workers/route-b-conservative/designs/nb-s11t-a75s-r19k` | `None` |
| `reward` | cancelled | 2026-10-15T10:46:10 | None | None | `workers/route-b-conservative/reward-batchB-b3` | `workers/route-b-conservative/candidates-batchB-b3.json` |
| `reward` | completed | 2026-10-15T10:58:11 | None | None | `workers/route-b-conservative/reward-batchB-b3` | `workers/route-b-conservative/candidates-batchB-b3.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
