# isg15-vhh-exploration / `k01`

- **结论**：15/15 全部通过（run `20261015-isg15-vhh-sft-wave1-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/routeb-conservative-repair/designs/n02_m2-011_S99L_H50A/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9167）
- **完整证据**：`runs/20261015-isg15-vhh-sft-wave1-001/workers/routeb-conservative-repair/reward-K3/reward-report.json`

## 序列

```
QLQLVETGGGQVQAGGSLRLSCAASGRTFAGLSVKWFRQPPGAEREWVAAISSDGKTTHYADSVKGRFTISRDYDRNMVYLQMSSLKPEDTAVYYCHALTLWPEPPQLYWGQGIQVTVSS
```
- 与 seed 等长：10 处不同：L11Q, H50A, T52S（CDR）, T54D（CDR）, S56K（CDR）, S57T（CDR）, S99L（CDR）, K105P（CDR）, H106P（CDR）, D108L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.2 | lt 6.0 | +13.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8315 | gt 0.23 | +261.5% |
| `external_plddt` | 0.9092 | ge 0.8 | +13.6% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.2712 | lt 8 | +34.1% |
| `ipsae` | 0.7493 | ge 0.6 | +24.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.6087 | ge 0.5 | +21.7% |
| `interface_shape_comp` | 0.72 | ge 0.6 | +20.0% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 47.83 | ge 45 | +6.3% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T10:37:58 | None | None | `workers/routeb-conservative-repair/designs/n02_m2-011_S99L_H50A` | `None` |
| `reward` | completed | 2026-10-15T11:23:26 | None | None | `workers/routeb-conservative-repair/reward-K3` | `workers/routeb-conservative-repair/cands/K2a.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T11:09:09 | `tools.py reward` | `cd /data/fenyiliu/kangti/runs/20261015-isg15-vhh-sft-wave1-001 && python3 - <<'EOF' import json rows={r['id']:r for r in json.load(open('workers/routeb-conserva` |
| 2026-10-15T11:35:16 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261015-isg15-vhh-sft-wave1-001/workers/routeb-conservative-repair && cat > result.md <<'MDEOF' # route B result — Human ISG15 C7` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
