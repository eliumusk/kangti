# cep164-ntd-vhh-exploration / `ds_an4_design_19`

- **结论**：15/15 全部通过（run `20261013-cep164-ntd-vhh-night-n006-001`）
- **这个抗体是怎么产生的**：生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）
- **与已知/seed binder 的关系**：novel（相似度 0.8974）
- **完整证据**：`runs/20261013-cep164-ntd-vhh-night-n006-001/workers/boltzgen-anchor/reward-m5/reward-report.json`

## 序列

```
QVQLQESGGGLVQAGGSLNLSCTASSSVTFNYMGWYRQAPGKQRDLVADISSDGITNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCSGVLVSGRAYLYWGQGTQVTVSS
```
- 与 seed 等长：13 处不同：V23T, G26S（CDR）, S28V（CDR）, H29T（CDR）, S32Y（CDR）, N52S（CDR）, V55I（CDR）, N95S（CDR）, A96G（CDR）, A98L（CDR）, A100S（CDR）, F104Y（CDR）, S105L（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.55 | lt 6.0 | +74.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.4156 | gt 0.23 | +80.7% |
| `external_plddt` | 0.8992 | ge 0.8 | +12.4% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 4.9677 | lt 8 | +37.9% |
| `ipsae` | 0.73 | ge 0.6 | +21.7% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 4 | ge 1 | +300.0% |
| `percent_interface_cdr` | 0.6333 | ge 0.5 | +26.7% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 16.0 | ge 3 | +433.3% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`surface_hydrophobicity`, `external_ptm`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T17:00:49 | None | None | `workers/boltzgen-anchor/reward-m5` | `workers/boltzgen-anchor/batch-mut5.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T17:52:06 | `boltzgen` | `cd /data/fenyiliu/kangti/runs/20261013-cep164-ntd-vhh-night-n006-001/workers/boltzgen-anchor && cat > result.md <<'MDEOF' # 路线 A：姿态锚定的生成式 CDR 重设计 + 定向疏水化（CEP164` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
