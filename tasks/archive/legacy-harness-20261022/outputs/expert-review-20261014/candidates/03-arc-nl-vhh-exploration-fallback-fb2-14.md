# arc-nl-vhh-exploration / `fallback-fb2-14`

- **结论**：15/15 全部通过（run `20261013-arc-nl-vhh-panel10-002`）
- **这个抗体是怎么产生的**：`proteinmpnn_cdr_sample_seedrepack`
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9048）
- **完整证据**：`runs/20261013-arc-nl-vhh-panel10-002/workers/gen-iggm-rfab/reward-fallback-02/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGTNFSAYRMGWFRQAPGKEREFVAAISNDGSRTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPRDISNPANYDYWGQGTQVTVSS
```
- 与 seed 等长：15 处不同：R27T（CDR）, T28N（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57R（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, V105R（CDR）, K109N（CDR）, G110P（CDR）, Q111A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.54 | lt 6.0 | +57.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8211 | gt 0.23 | +257.0% |
| `external_plddt` | 0.9369 | ge 0.8 | +17.1% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.1049 | lt 8 | +61.2% |
| `ipsae` | 0.788 | ge 0.6 | +31.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.7826 | ge 0.5 | +56.5% |
| `interface_shape_comp` | 0.75 | ge 0.6 | +25.0% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 52.17 | ge 45 | +15.9% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_hydrophobicity`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T13:04:34 | None | None | `workers/gen-iggm-rfab/reward-fallback-02` | `workers/gen-iggm-rfab/fallback2-batchA.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
