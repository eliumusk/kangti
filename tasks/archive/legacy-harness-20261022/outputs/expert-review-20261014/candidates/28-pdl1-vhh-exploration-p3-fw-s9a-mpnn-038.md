# pdl1-vhh-exploration / `p3-fw-s9a-mpnn-038`

- **结论**：15/15 全部通过（run `20261013-pdl1-vhh-panel2-002`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.6378）
- **完整证据**：`runs/20261013-pdl1-vhh-panel2-002/workers/iggm-designer/reward-r0/reward-report.json`

## 序列

```
GVTLTESGGGTVAPGGSVTLSCAVSGPFSARRCLAWYRQAPGEEPKLIAKIDLATGTTAYSDSVKGRFTISSDSSKTTVYLHMNNLKPEDTATYYCAANSMQLPACLLVDHPGAYEHWGQGTQVTVA
```
- 与 seed 等长：48 处不同：Q1G, Q3T, Q5T, L11T, Q13A, L18V, R19T, A24V, K27P（CDR）, M28F（CDR）, S30A（CDR）, M34L, F37Y, K43E, R45P, E46K, R47L, V48I, L51I（CDR）, L52D（CDR）, T53L（CDR）, T54A（CDR）, S55T（CDR）, S57T（CDR）, Y59A, L60Y, A61S, Q72S, N73D, N74S, A75S, S77T, Q82H, S85N, M93T, D99N（CDR）, F101M（CDR）, E102Q（CDR）, D103L（CDR）, T105A（CDR）, T107L（CDR）, T110D（CDR）, S111H（CDR）, S112P（CDR）, F115Y（CDR）, Q116E（CDR）, Y117H（CDR）, S127A

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.83 | lt 6.0 | +69.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8188 | gt 0.23 | +256.0% |
| `external_plddt` | 0.9359 | ge 0.8 | +17.0% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 3.5722 | lt 8 | +55.3% |
| `ipsae` | 0.6836 | ge 0.6 | +13.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.62 | ge 0.6 | +3.3% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 47.06 | ge 45 | +4.6% |

**最脆弱的三条**（余量最小）：`interface_shape_comp`, `interface_hydrophobicity`, `surface_hydrophobicity`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-pdl1-vhh-panel2-002/workers/iggm-designer/provenance-p3.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T20:30:23 | None | None | `workers/iggm-designer/reward-r0` | `workers/iggm-designer/candidates-r0.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T21:45:09 | `iggm` | `cat > /data/fenyiliu/kangti/runs/20261013-pdl1-vhh-panel2-002/workers/iggm-designer/result.md <<'MD' # worker iggm-designer — result (task-01 + task-02 + task-0` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
