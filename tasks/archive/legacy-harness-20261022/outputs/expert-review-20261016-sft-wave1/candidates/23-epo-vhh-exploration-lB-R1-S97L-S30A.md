# epo-vhh-exploration / `lB-R1-S97L-S30A`

- **结论**：15/15 全部通过（run `20261015-epo-vhh-sft-wave1b-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/laneB-conservative/designs/lB-R1-S97L-S30A/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.7203）
- **完整证据**：`runs/20261015-epo-vhh-sft-wave1b-001/workers/laneB-conservative/reward-b1/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGFTFADYAMGWFRQAPGKGRELVAAIYGSTTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAALPYTNFTDTSDYKYWGQGTQVTVSS
```
- 与 seed 不等长（seed 115 aa / 本条 121 aa，相似度 0.72）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 4.39 | lt 6.0 | +26.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.835 | gt 0.23 | +263.0% |
| `external_plddt` | 0.8867 | ge 0.8 | +10.8% |
| `external_iptm` | 0.87 | ge 0.75 | +16.0% |
| `external_ptm` | 0.88 | ge 0.8 | +10.0% |
| `external_pae` | 5.4989 | lt 8 | +31.3% |
| `ipsae` | 0.7164 | ge 0.6 | +19.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.7727 | ge 0.5 | +54.5% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.35 | le 0.4 | +12.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`external_ptm`, `interface_shape_comp`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:17:26 | None | None | `workers/laneB-conservative/designs/lB-R1-S97L-S30A` | `None` |
| `reward` | waiting_gpu | 2026-10-15T13:19:52 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | cancelled | 2026-10-15T13:27:18 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | cancelled | 2026-10-15T13:30:52 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | cancelled | 2026-10-15T13:31:22 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | cancelled | 2026-10-15T13:45:24 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | completed | 2026-10-15T13:54:57 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |
| `reward` | completed | 2026-10-15T15:07:03 | None | None | `workers/laneB-conservative/reward-b1` | `workers/laneB-conservative/batches/batch-b1.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
