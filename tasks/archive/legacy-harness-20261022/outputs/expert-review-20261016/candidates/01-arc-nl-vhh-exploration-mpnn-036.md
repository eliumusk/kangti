# arc-nl-vhh-exploration / `mpnn-036`

- **结论**：15/15 全部通过（run `20261013-arc-nl-vhh-panel10-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（17 处突变；结构 `workers/gen-boltzgen/mpnn-design-mpnn-036/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.873）
- **完整证据**：`runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/reward-A01/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSHFAAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPVDISNPENYQFWGQGTQVTVSS
```
- 与 seed 等长：17 处不同：R27S（CDR）, T28H（CDR）, S30A（CDR）, A33R（CDR）, W53N（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, R99A（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, K109N（CDR）, G110P（CDR）, Q111E（CDR）, D114Q（CDR）, Y115F（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.13 | lt 6.0 | +47.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8741 | gt 0.23 | +280.0% |
| `external_plddt` | 0.937 | ge 0.8 | +17.1% |
| `external_iptm` | 0.92 | ge 0.75 | +22.7% |
| `external_ptm` | 0.92 | ge 0.8 | +15.0% |
| `external_pae` | 3.0705 | lt 8 | +61.6% |
| `ipsae` | 0.8144 | ge 0.6 | +35.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 0.75 | ge 0.5 | +50.0% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.33 | le 0.4 | +17.5% |
| `interface_hydrophobicity` | 54.17 | ge 45 | +20.4% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_plddt`, `surface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-13T12:27:42 | None | None | `workers/gen-boltzgen/mpnn-design-mpnn-036` | `None` |
| `reward` | completed | 2026-10-13T12:28:32 | None | None | `workers/gen-boltzgen/reward-A01` | `workers/gen-boltzgen/cand_a_mpnn_01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T13:36:14 | `boltzgen` | `cat > /data/fenyiliu/kangti/runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/result.md <<'MD' # ARC N-lobe VHH · BoltzGen 生成式扩量 lane（第 1 轮）— result > *` |
| 2026-10-13T14:05:28 | `boltzgen` | `cat > /data/fenyiliu/kangti/runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/result.md <<'MD' # ARC N-lobe VHH · BoltzGen 生成式扩量 lane（第 1 轮）— result > *` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
