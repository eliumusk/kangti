# cfl1-vhh-exploration / `p_g16s`

- **结论**：15/15 全部通过（run `20261014-cfl1-vhh-night-r1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/_main/panel-P/designs/p_g16s/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9386）
- **完整证据**：`runs/20261014-cfl1-vhh-night-r1b-001/workers/_main/panel-P/reward-01/reward-report.json`

## 序列

```
QVQLSESGGGSVQAGSSLRLSCAASGFPVNHRTMAWYRQAPGKEREWVAAIEAHGQLTWYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCVRIGAQYVGQGTQVTVSA
```
- 与 seed 等长：7 处不同：V5S, L11S, G16S, S53A（CDR）, E57L（CDR）, V99I（CDR）, E102Q（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.2 | lt 6.0 | +46.7% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6476 | gt 0.23 | +181.6% |
| `external_plddt` | 0.9042 | ge 0.8 | +13.0% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.1343 | lt 8 | +35.8% |
| `ipsae` | 0.7203 | ge 0.6 | +20.1% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 2 | ge 1 | +100.0% |
| `percent_interface_cdr` | 0.6 | ge 0.5 | +20.0% |
| `interface_shape_comp` | 0.68 | ge 0.6 | +13.3% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `interface_hydrophobicity`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-14T04:07:43 | None | None | `workers/_main/panel-P/designs/p_g16s` | `None` |
| `reward` | completed | 2026-10-14T04:08:01 | None | None | `workers/_main/panel-P/reward-01` | `workers/_main/panel-P/candidates-1.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T04:19:57 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261014-cfl1-vhh-night-r1b-001 && cat > workers/_main/result.md <<'EOF' # 主会话记录（2026-10-14 夜批 r1b，cfl1） ## 主会话直接做的工作 1. **评分协议一致性` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
