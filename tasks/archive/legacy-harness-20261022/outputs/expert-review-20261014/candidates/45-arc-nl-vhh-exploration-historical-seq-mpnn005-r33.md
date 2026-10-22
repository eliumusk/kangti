# arc-nl-vhh-exploration / `historical-seq-mpnn005-r33`

- **结论**：15/15 全部通过（run `20261009-arc-nl-vhh-gentools-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9127）
- **完整证据**：`runs/20261009-arc-nl-vhh-gentools-001/workers/coordinator/historical/reward-r33/reward-report.json`

## 序列

```
EVQLLESGGGLVQAGDSLRLSCAASGSHFSAYAMGWFRQAPGKEREFVAAISSDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAARTPLYPVDISNPANYQYWGQGTQVTVSS
```
- 与 seed 等长：13 处不同：R27S（CDR）, T28H（CDR）, W53S（CDR）, S54D（CDR）, N56S（CDR）, S57K（CDR）, K100T（CDR）, M102L（CDR）, R104P（CDR）, K109N（CDR）, G110P（CDR）, Q111A（CDR）, D114Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.14 | lt 6.0 | +64.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8275 | gt 0.23 | +259.8% |
| `external_plddt` | 0.9382 | ge 0.8 | +17.3% |
| `external_iptm` | 0.91 | ge 0.75 | +21.3% |
| `external_ptm` | 0.91 | ge 0.8 | +13.7% |
| `external_pae` | 3.0232 | lt 8 | +62.2% |
| `ipsae` | 0.7879 | ge 0.6 | +31.3% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.8 | ge 0.5 | +60.0% |
| `interface_shape_comp` | 0.75 | ge 0.6 | +25.0% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 52.0 | ge 45 | +15.6% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-09T01:27:07 | 124.978 | 0 | `workers/coordinator/historical/reward-r33` | `workers/coordinator/historical/candidates.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-09T01:27:07 | `tools.py reward` | `cat > workers/coordinator/historical/candidates.json <<'EOF' [{\"id\":\"historical-seq-mpnn005-r33\",\"sequence\":\"EVQLLESGGGLVQAGDSLRLSCAASGSHFSAYAMGWFRQAPGKE` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
