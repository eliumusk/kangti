# hsa-d2-vhh-exploration / `R3_ctrl012_S100A_N74A`

- **结论**：15/15 全部通过（run `20261015-hsa-d2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/track-b-conservative/designs/R3_ctrl012_S100A_N74A/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.8689）
- **完整证据**：`runs/20261015-hsa-d2-vhh-sft-wave1b-001/workers/track-b-conservative/reward-13/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGYTNYADSVKGRFTISRDAAKNTLYLQMNSLKPEDTARYYCALGATASSDPSKYRYWGQGTLVTVSS
```
- 与 seed 等长：16 处不同：Y27P（CDR）, M28D（CDR）, S29A（CDR）, S30A（CDR）, Y54L（CDR）, A57Y（CDR）, N74A, A98L（CDR）, S100A（CDR）, L102A（CDR）, T103S（CDR）, M104S（CDR）, V105D（CDR）, V106P（CDR）, A107S（CDR）, N108K（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.87 | lt 6.0 | +68.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7632 | gt 0.23 | +231.8% |
| `external_plddt` | 0.9049 | ge 0.8 | +13.1% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 5.0504 | lt 8 | +36.9% |
| `ipsae` | 0.738 | ge 0.6 | +23.0% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 5 | ge 1 | +400.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 8.0 | ge 3 | +166.7% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 47.37 | ge 45 | +5.3% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:54:21 | None | None | `workers/track-b-conservative/designs/R3_ctrl012_S100A_N74A` | `None` |
| `reward` | completed | 2026-10-15T15:05:28 | None | None | `workers/track-b-conservative/reward-13` | `workers/track-b-conservative/batches/13.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T15:05:10 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-001; python3 - <<'EOF' import json,os W='/data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-` |
| 2026-10-15T15:33:10 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-001; cat > workers/track-b-conservative/result.md <<'MDEOF' # track-b-conservative (route B, 保守优化) ` |
| 2026-10-15T15:50:01 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-hsa-d2-vhh-sft-wave1b-001; cat > workers/track-b-conservative/result.md <<'MDEOF' # track-b-conservative (route B, 保守优化) ` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
