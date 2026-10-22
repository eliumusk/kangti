# pmvk-vhh-exploration / `d2fix-G119A`

- **结论**：15/15 全部通过（run `20261015-pmvk-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/lane-a-anchored-gen/repack/d2fix-G119A/design.pdb`）
- **与已知/seed binder 的关系**：seed_length_changed（相似度 0.8213）
- **完整证据**：`runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen/reward-d2fix-00/reward-report.json`

## 序列

```
EVQLVESGGGLVQPGGSLRLSCAASGSFDFSSYTMGWFRQAPGKGRELVAAISGGSGSVTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASSIGIRSRRGAEAAAKAPAMFGYWGQGTQVTVSS
```
- 与 seed 不等长（seed 129 aa / 本条 134 aa，相似度 0.82）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 5.68 | lt 6.0 | +5.3% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6693 | gt 0.23 | +191.0% |
| `external_plddt` | 0.8898 | ge 0.8 | +11.2% |
| `external_iptm` | 0.82 | ge 0.75 | +9.3% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 6.0738 | lt 8 | +24.1% |
| `ipsae` | 0.625 | ge 0.6 | +4.2% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 3 | ge 1 | +200.0% |
| `percent_interface_cdr` | 1.0 | ge 0.5 | +100.0% |
| `interface_shape_comp` | 0.7 | ge 0.6 | +16.7% |
| `interface_hbonds` | 13.0 | ge 3 | +333.3% |
| `surface_hydrophobicity` | 0.39 | le 0.4 | +2.5% |
| `interface_hydrophobicity` | 45.0 | ge 45 | +0.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `surface_hydrophobicity`, `ipsae`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T13:06:24 | None | None | `workers/lane-a-anchored-gen/repack/d2fix-G119A` | `None` |
| `reward` | completed | 2026-10-15T13:09:40 | None | None | `workers/lane-a-anchored-gen/reward-d2fix-00` | `workers/lane-a-anchored-gen/candidates/candidates-d2fix-00.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T13:34:08 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen; cat > report-08.md <<'EOF' # Lane A report 08 (13:35Z) — **本 lane 首个 ` |
| 2026-10-15T13:42:20 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen; cat > result.md <<'EOF' # Lane A — 姿态锚定生成式（BoltzGen nanobody-anything` |
| 2026-10-15T13:56:45 | `tools.py design` | `cd /data/fenyiliu/kangti/runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen; python3 - <<'PY' import pathlib p=pathlib.Path('result.md'); t=p.read` |
| 2026-10-15T14:13:01 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261015-pmvk-vhh-sft-wave1-002/workers/lane-a-anchored-gen; cat > result.md <<'EOF' # Lane A 结果（姿态锚定生成式：BoltzGen `nanobody-anythi` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
