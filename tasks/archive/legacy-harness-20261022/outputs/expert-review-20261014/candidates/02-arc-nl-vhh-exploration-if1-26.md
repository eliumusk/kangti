# arc-nl-vhh-exploration / `if1-26`

- **结论**：15/15 全部通过（run `20261013-arc-nl-vhh-panel10-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（15 处突变；结构 `workers/gen-boltzgen/if1-design-26/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8968）
- **完整证据**：`runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/reward-C01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSTFSSYWMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCARRKPLYPVNIADESNYDYWGQGTQVTVSS
```
- 与 seed 等长：15 处不同：R27S（CDR）, A31S（CDR）, A33W（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, A98R（CDR）, M102L（CDR）, R104P（CDR）, D106N（CDR）, S108A（CDR）, K109D（CDR）, G110E（CDR）, Q111S（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.25 | lt 6.0 | +62.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6766 | gt 0.23 | +194.2% |
| `external_plddt` | 0.9212 | ge 0.8 | +15.1% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.87 | ge 0.8 | +8.7% |
| `external_pae` | 3.9222 | lt 8 | +51.0% |
| `ipsae` | 0.6004 | ge 0.6 | +0.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.75 | ge 0.5 | +50.0% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.34 | le 0.4 | +15.0% |
| `interface_hydrophobicity` | 54.17 | ge 45 | +20.4% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_ptm`, `external_iptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-13T12:15:25 | None | None | `workers/gen-boltzgen/if1-design-26` | `None` |
| `reward` | cancelled | 2026-10-13T12:37:08 | None | None | `workers/gen-boltzgen/reward-C01` | `workers/gen-boltzgen/cand_c_if1_01.json` |
| `reward` | completed | 2026-10-13T13:32:20 | None | None | `workers/gen-boltzgen/reward-C01` | `workers/gen-boltzgen/cand_c_if1_01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T14:05:28 | `boltzgen` | `cat > /data/fenyiliu/kangti/runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/result.md <<'MD' # ARC N-lobe VHH · BoltzGen 生成式扩量 lane（第 1 轮）— result > *` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
