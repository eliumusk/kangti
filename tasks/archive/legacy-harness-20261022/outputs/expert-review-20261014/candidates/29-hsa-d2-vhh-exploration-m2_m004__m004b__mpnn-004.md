# hsa-d2-vhh-exploration / `m2_m004__m004b__mpnn-004`

- **结论**：15/15 全部通过（run `20261013-hsa-d2-vhh-panel2-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（4 处突变；结构 `workers/gen-a-seed-redesign/threadMPNN2/m004__m004b__mpnn-004/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9016）
- **完整证据**：`runs/20261013-hsa-d2-vhh-panel2-001/workers/gen-a-seed-redesign/reward-05-mpnn2/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTMGSDASSYRYWGQGTLVTVSS
```
- 与 seed 等长：14 处不同：Y27P（CDR）, M28D（CDR）, S29A（CDR）, S30A（CDR）, Y54L（CDR）, T58V（CDR）, A98L（CDR）, L102M（CDR）, T103G（CDR）, M104S（CDR）, V105D（CDR）, V106A（CDR）, A107S（CDR）, N108S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.94 | lt 6.0 | +67.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8408 | gt 0.23 | +265.6% |
| `external_plddt` | 0.9157 | ge 0.8 | +14.5% |
| `external_iptm` | 0.9 | ge 0.75 | +20.0% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 4.4787 | lt 8 | +44.0% |
| `ipsae` | 0.8146 | ge 0.6 | +35.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.8261 | ge 0.5 | +65.2% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 14.0 | ge 3 | +366.7% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 47.83 | ge 45 | +6.3% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `interface_shape_comp`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-13T16:50:10 | None | None | `workers/gen-a-seed-redesign/threadMPNN2/m004__m004b__mpnn-004` | `None` |
| `reward` | completed | 2026-10-13T16:55:02 | None | None | `workers/gen-a-seed-redesign/reward-05-mpnn2` | `workers/gen-a-seed-redesign/candidates-05-mpnn2.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
