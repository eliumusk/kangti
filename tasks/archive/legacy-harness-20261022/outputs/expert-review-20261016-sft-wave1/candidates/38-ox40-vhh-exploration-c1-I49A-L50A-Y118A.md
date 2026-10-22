# ox40-vhh-exploration / `c1-I49A-L50A-Y118A`

- **结论**：15/15 全部通过（run `20261015-ox40-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（3 处突变；结构 `workers/route-b-conservative/designs/c1-I49A-L50A-Y118A/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.4856）
- **完整证据**：`runs/20261015-ox40-vhh-sft-wave1-002/workers/route-b-conservative/reward/r13-combos/reward-report.json`

## 序列

```
TVQITESGGGTVKPGGSVTLHCKLSNVNNSPTICNVFAWLRQAPGKPMAAVSALSCCPRQQWYHRSVKGRFTISFDSSTNTLTLKMNNLRPEDTATYYCVYSEYNLENGEWKLKSTYAGEGTQLVVSA
```
- 与 seed 不等长（seed 115 aa / 本条 128 aa，相似度 0.49）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.55 | lt 6.0 | +40.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7163 | gt 0.23 | +211.4% |
| `external_plddt` | 0.9036 | ge 0.8 | +12.9% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.84 | ge 0.8 | +5.0% |
| `external_pae` | 5.3222 | lt 8 | +33.5% |
| `ipsae` | 0.6826 | ge 0.6 | +13.8% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.5417 | ge 0.5 | +8.3% |
| `interface_shape_comp` | 0.61 | ge 0.6 | +1.7% |
| `interface_hbonds` | 3.0 | ge 3 | +0.0% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 70.83 | ge 45 | +57.4% |

**最脆弱的三条**（余量最小）：`interface_hbonds`, `interface_shape_comp`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:48:12 | None | None | `workers/route-b-conservative/designs/c1-I49A-L50A-Y118A` | `None` |
| `reward` | completed | 2026-10-15T13:49:18 | None | None | `workers/route-b-conservative/reward/r13-combos` | `workers/route-b-conservative/reward/candidates-r13-combos.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T14:14:48 | `tools.py design` | `cd /tmp && python3 - <<'PY' # ---- partA2: 4th 15/15 in the headline table ---- a=open("/tmp/partA2.md").read() a=a.replace("1. **已拿到 3 条 15/15 全过候选**","1. **已拿` |
| 2026-10-15T14:15:48 | `tools.py design` | `cd /tmp && python3 - <<'PY' d=open("/tmp/partD.md").read() s=d.index("### 9.1 15/15 全过候选"); e=d.index("#### 9.1.1") new = """### 9.1 15/15 全过候选（**8 条**，两条独立机制） ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
