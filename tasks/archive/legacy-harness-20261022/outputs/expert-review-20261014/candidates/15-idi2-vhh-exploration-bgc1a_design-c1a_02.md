# idi2-vhh-exploration / `bgc1a_design-c1a_02`

- **结论**：15/15 全部通过（run `20261013-idi2-vhh-panel2-004`）
- **这个抗体是怎么产生的**：BoltzGen，arm `bgc1a`（来源 `workers/alt-gen2/t-c1a/intermediate_designs/design-c1a_02.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9851）
- **完整证据**：`runs/20261013-idi2-vhh-panel2-004/workers/alt-gen2/reward-c1a/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFDFTSYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDDVKWFLEKTSSWDYWGQGTQVTVSS
```
- 与 seed 等长：3 处不同：T28D（CDR）, S30T（CDR）, N31S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.71 | lt 6.0 | +71.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8522 | gt 0.23 | +270.5% |
| `external_plddt` | 0.9073 | ge 0.8 | +13.4% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.8883 | lt 8 | +26.4% |
| `ipsae` | 0.7499 | ge 0.6 | +25.0% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `external_plddt`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-idi2-vhh-panel2-004/workers/alt-gen2/candidate-provenance-bgc1a.json`：arm = `bgc1a`；source = `workers/alt-gen2/t-c1a/intermediate_designs/design-c1a_02.cif`；mutations = `T28D, S30T, N31S`；pdb_sha256 = `55081f1b581c59759382fd80dd3c816b5bda38dcec728afaff9bff3654ec8b12`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T23:32:46 | None | None | `workers/alt-gen2/reward-c1a` | `workers/alt-gen2/bgc1a-candidates.json` |
| `reward` | completed | 2026-10-14T00:25:59 | None | None | `workers/alt-gen2/reward-c1a` | `workers/alt-gen2/bgc1a-candidates.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
