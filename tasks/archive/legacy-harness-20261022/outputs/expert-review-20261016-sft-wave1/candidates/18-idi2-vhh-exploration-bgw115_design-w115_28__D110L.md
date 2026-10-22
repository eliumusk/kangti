# idi2-vhh-exploration / `bgw115_design-w115_28__D110L`

- **结论**：15/15 全部通过（run `20261015-idi2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `None`，详见下「生成记录」）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9701）
- **完整证据**：`runs/20261015-idi2-vhh-sft-wave1b-001/workers/route-a-anchored-gen/reward-11/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYPMGWFRQAPGKGRELVAAISSDGGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARFDGYVSSSALDLVKWFLLKPSAWDYWGQGTQVTVSS
```
- 与 seed 等长：4 处不同：D110L（CDR）, E116L（CDR）, T118P（CDR）, S120A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.15 | lt 6.0 | +64.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8544 | gt 0.23 | +271.5% |
| `external_plddt` | 0.9042 | ge 0.8 | +13.0% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 6.0488 | lt 8 | +24.4% |
| `ipsae` | 0.7585 | ge 0.6 | +26.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 12 | ge 1 | +1100.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 11.0 | ge 3 | +266.7% |
| `surface_hydrophobicity` | 0.39 | le 0.4 | +2.5% |
| `interface_hydrophobicity` | 55.0 | ge 45 | +22.2% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `external_plddt`

## 生成记录（worker 自己留的来源文件）

`runs/20261015-idi2-vhh-sft-wave1b-001/workers/route-a-anchored-gen/provenance-mut.json`：

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:25:28 | None | None | `workers/route-a-anchored-gen/designs/bgw115_design-w115_28__D110L` | `None` |
| `reward` | completed | 2026-10-15T14:45:47 | None | None | `workers/route-a-anchored-gen/reward-11` | `workers/route-a-anchored-gen/batch-11.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:30:29 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-idi2-vhh-sft-wave1b-001 && cat > workers/route-a-anchored-gen/progress.md <<'MD' # Route A progress log (route-a-anchored` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
