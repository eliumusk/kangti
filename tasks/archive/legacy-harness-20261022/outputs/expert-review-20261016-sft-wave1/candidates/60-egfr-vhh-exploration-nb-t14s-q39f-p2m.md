# egfr-vhh-exploration / `nb-t14s-q39f-p2m`

- **结论**：15/15 全部通过（run `20261015-egfr-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（7 处突变；结构 `workers/route-b-conservative/designs/nb-t14s-q39f-p2m/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8525）
- **完整证据**：`runs/20261015-egfr-vhh-sft-wave1-002/workers/route-b-conservative/reward-batchB-b2/reward-report.json`

## 序列

```
QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV
```
- 与 seed 等长：18 处不同：T14S, R27D（CDR）, S31P（CDR）, Q39F, R54D（CDR）, D56S（CDR）, S57K（CDR）, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, W104Y（CDR）, G106S（CDR）, L108E（CDR）, Y109S（CDR）, E110H（CDR）, Y113F（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.73 | lt 6.0 | +71.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8096 | gt 0.23 | +252.0% |
| `external_plddt` | 0.9308 | ge 0.8 | +16.3% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.2647 | lt 8 | +46.7% |
| `ipsae` | 0.7645 | ge 0.6 | +27.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.7647 | ge 0.5 | +52.9% |
| `interface_shape_comp` | 0.74 | ge 0.6 | +23.3% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.27 | le 0.4 | +32.5% |
| `interface_hydrophobicity` | 52.94 | ge 45 | +17.6% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:26:44 | None | None | `workers/route-b-conservative/designs/nb-t14s-q39f-p2m` | `None` |
| `reward` | completed | 2026-10-15T10:38:01 | None | None | `workers/route-b-conservative/reward-batchB-b2` | `workers/route-b-conservative/candidates-batchB-b2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
