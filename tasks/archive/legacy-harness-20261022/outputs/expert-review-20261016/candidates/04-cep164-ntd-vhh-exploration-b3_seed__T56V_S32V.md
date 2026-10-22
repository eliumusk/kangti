# cep164-ntd-vhh-exploration / `b3_seed__T56V_S32V`

- **结论**：15/15 全部通过（run `20261015-cep164-ntd-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9829）
- **完整证据**：`runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed-patch/reward-r02/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCVASGSSHFNVMGWYRQAPGKQRDLVADISNDGVVNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVAVAGRAFSYWGQGTQVTVSS
```
- 与 seed 等长：2 处不同：S32V（CDR）, T56V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.38 | lt 6.0 | +77.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5715 | gt 0.23 | +148.5% |
| `external_plddt` | 0.91 | ge 0.8 | +13.7% |
| `external_iptm` | 0.88 | ge 0.75 | +17.3% |
| `external_ptm` | 0.89 | ge 0.8 | +11.2% |
| `external_pae` | 4.3016 | lt 8 | +46.2% |
| `ipsae` | 0.8036 | ge 0.6 | +33.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.6562 | ge 0.5 | +31.2% |
| `interface_shape_comp` | 0.71 | ge 0.6 | +18.3% |
| `interface_hbonds` | 21.0 | ge 3 | +600.0% |
| `surface_hydrophobicity` | 0.4 | le 0.4 | +0.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `interface_hydrophobicity`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-15T14:50:55 | None | None | `workers/route-b-seed-patch/reward-r02` | `workers/route-b-seed-patch/batches/r02.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:50:49 | `ProteinMPNN` | `cd /data/fenyiliu/kangti/runs/20261015-cep164-ntd-vhh-sft-wave1b-001/workers/route-b-seed-patch && python3 - <<'EOF' from pathlib import Path p=Path("scripts/ma` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
