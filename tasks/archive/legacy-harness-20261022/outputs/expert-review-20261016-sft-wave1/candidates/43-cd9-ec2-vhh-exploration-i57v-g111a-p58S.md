# cd9-ec2-vhh-exploration / `i57v-g111a-p58S`

- **结论**：15/15 全部通过（run `20261015-cd9-ec2-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/route-b-conservative/predecessor-wave1-001/designs/i57v-g111a-p58S/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9756）
- **完整证据**：`runs/20261015-cd9-ec2-vhh-sft-wave1b-001/workers/route-b-conservative/reward-01/reward-report.json`

## 序列

```
EVQLVESGGRLVRTGGSLRLSCAASGRTFSNYVMGWFRQAPGKEREVVAAITWSGDVSWHADFVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCAATERWGLRAPADWASWGQGTQVTVSS
```
- 与 seed 等长：3 处不同：I57V（CDR）, T58S（CDR）, G111A（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.79 | lt 6.0 | +70.2% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.8352 | gt 0.23 | +263.1% |
| `external_plddt` | 0.9176 | ge 0.8 | +14.7% |
| `external_iptm` | 0.83 | ge 0.75 | +10.7% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 4.5394 | lt 8 | +43.3% |
| `ipsae` | 0.6292 | ge 0.6 | +4.9% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.8235 | ge 0.5 | +64.7% |
| `interface_shape_comp` | 0.78 | ge 0.6 | +30.0% |
| `interface_hbonds` | 5.0 | ge 3 | +66.7% |
| `surface_hydrophobicity` | 0.32 | le 0.4 | +20.0% |
| `interface_hydrophobicity` | 47.06 | ge 45 | +4.6% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `ipsae`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T09:33:18 | None | None | `workers/route-b-conservative/designs/i57v-g111a-p58S` | `None` |
| `reward` | completed | 2026-10-15T13:14:37 | None | None | `workers/route-b-conservative/reward-01` | `workers/route-b-conservative/candidates-01.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:12:00 | `germinal` | `cd /data/fenyiliu/kangti/runs/20261015-cd9-ec2-vhh-sft-wave1b-001 && cat > workers/route-b-conservative/task-01.md <<'TASK' # task-01 · route-b-conservative：先复现` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
