# il4ra-vhh-exploration / `an3_design-e3_03`

- **结论**：15/15 全部通过（run `20261015-il4ra-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：BoltzGen，arm `e3`（来源 `workers/route-a-boltzgen-anchor/e3/boltzgen/intermediate_designs/design-e3_03.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.8644）
- **完整证据**：`runs/20261015-il4ra-vhh-sft-wave1-001/workers/route-a-boltzgen-anchor/reward-r5/reward-report.json`

## 序列

```
EVQLQESGGGLVQPGGSLRLSCAASSPLSTLYAMAWFRQAPGKGLEAVASIRSSSGSTYYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAMYYCAASPLSDTSKWYWGKGTLVTVS
```
- 与 seed 等长：18 处不同：G26S（CDR）, S27P（CDR）, T28L（CDR）, Y30T（CDR）, R31L（CDR）, C33A（CDR）, P53S（CDR）, R54S（CDR）, R57S（CDR）, A58T（CDR）, D100P（CDR）, N101L（CDR）, D102S（CDR）, G103D（CDR）, N104T（CDR）, C105S（CDR）, Q106K（CDR）, D107W（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.56 | lt 6.0 | +57.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6545 | gt 0.23 | +184.6% |
| `external_plddt` | 0.9013 | ge 0.8 | +12.7% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.83 | ge 0.8 | +3.7% |
| `external_pae` | 6.2426 | lt 8 | +22.0% |
| `ipsae` | 0.738 | ge 0.6 | +23.0% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 0.5 | ge 0.5 | +0.0% |
| `interface_shape_comp` | 0.78 | ge 0.6 | +30.0% |
| `interface_hbonds` | 4.0 | ge 3 | +33.3% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 65.0 | ge 45 | +44.4% |

**最脆弱的三条**（余量最小）：`percent_interface_cdr`, `surface_hydrophobicity`, `external_ptm`

## 生成记录（worker 自己留的来源文件）

`runs/20261015-il4ra-vhh-sft-wave1-001/workers/route-a-boltzgen-anchor/candidates-e3-provenance.json`：arm = `e3`；source = `workers/route-a-boltzgen-anchor/e3/boltzgen/intermediate_designs/design-e3_03.cif`；pdb_sha256 = `857e4c50ec5cf7a91d04f89990cf768b172d6278261652615d71cf89e7625927`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T11:05:51 | None | None | `workers/route-a-boltzgen-anchor/reward-r5` | `workers/route-a-boltzgen-anchor/batch-r5.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:42:21 | `boltzgen` | `cd /data/fenyiliu/kangti/runs/20261015-il4ra-vhh-sft-wave1-001/workers/route-a-boltzgen-anchor cat > result.md <<'MD' # 路线 A（固化生成式工具 + 姿态锚定）— IL4Rα VHH，2026-10-` |
| 2026-10-15T12:01:26 | `boltzgen` | `cd /data/fenyiliu/kangti/runs/20261015-il4ra-vhh-sft-wave1-001/workers/route-a-boltzgen-anchor/; cp result.md result-11h45-backup.md; cat > result.md <<'MD' # 路` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
