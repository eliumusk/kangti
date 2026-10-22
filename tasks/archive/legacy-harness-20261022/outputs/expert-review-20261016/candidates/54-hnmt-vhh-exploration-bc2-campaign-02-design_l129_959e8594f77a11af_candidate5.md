# hnmt-vhh-exploration / `bc2-campaign-02-design_l129_959e8594f77a11af_candidate5`

- **结论**：15/15 全部通过（run `20261013-hnmt-vhh-panel2-003`）
- **这个抗体是怎么产生的**：worker 自写脚本，arm `None`（来源 `workers/bc2-scale-hnmt/campaign-02/2_Refolded/Complexes/design_l129_959e8594f77a11af_candidate5.cif`，详见下「生成记录」）
- **与已知/seed binder 的关系**：novel（相似度 0.6772）
- **完整证据**：`runs/20261013-hnmt-vhh-panel2-003/workers/bc2-scale-hnmt/reward/new-05b-01/reward-report.json`

## 序列

```
EVQLLESGGGLVQPGGSLRLSCAASGLPENVEKMEWRRQAPGKGFELVSVIERENNKTTYADSVKGRFTISRDNSKNTLYLQMNSLRAEDTAVYYCKLISNMYEKVGDEDIIVGKMIKWGQGTLVTVSS
```
- 与 seed 不等长（seed 125 aa / 本条 129 aa，相似度 0.68）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.45 | lt 6.0 | +75.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.5731 | gt 0.23 | +149.2% |
| `external_plddt` | 0.8684 | ge 0.8 | +8.5% |
| `external_iptm` | 0.81 | ge 0.75 | +8.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 7.0648 | lt 8 | +11.7% |
| `ipsae` | 0.6096 | ge 0.6 | +1.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 6 | ge 1 | +500.0% |
| `percent_interface_cdr` | 0.5909 | ge 0.5 | +18.2% |
| `interface_shape_comp` | 0.66 | ge 0.6 | +10.0% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.38 | le 0.4 | +5.0% |
| `interface_hydrophobicity` | 45.45 | ge 45 | +1.0% |

**最脆弱的三条**（余量最小）：`interface_hydrophobicity`, `ipsae`, `surface_hydrophobicity`

## 生成记录（worker 自己留的来源文件）

`runs/20261013-hnmt-vhh-panel2-003/workers/bc2-scale-hnmt/provenance-bc2.json`：source = `workers/bc2-scale-hnmt/campaign-02/2_Refolded/Complexes/design_l129_959e8594f77a11af_candidate5.cif`；pdb_sha256 = `9fb9cf37027eea23774fb3fb146caed0b02d30a45e314b2549361f6128124875`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | completed | 2026-10-13T21:28:58 | None | None | `workers/bc2-scale-hnmt/reward/new-05b-01` | `workers/bc2-scale-hnmt/candidates/new-05b.json` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
