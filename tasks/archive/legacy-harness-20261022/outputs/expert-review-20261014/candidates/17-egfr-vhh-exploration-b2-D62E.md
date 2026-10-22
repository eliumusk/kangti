# egfr-vhh-exploration / `b2-D62E`

- **结论**：15/15 全部通过（run `20261014-egfr-vhh-night-r1a-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（1 处突变；结构 `workers/cons-opt/designs/b2-D62E/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.9098）
- **完整证据**：`runs/20261014-egfr-vhh-night-r1a-001/workers/cons-opt/reward-batch2a/reward-report.json`

## 序列

```
QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV
```
- 与 seed 等长：12 处不同：R27D（CDR）, S31P（CDR）, R54D（CDR）, D56S（CDR）, S57K（CDR）, D62E, A97G（CDR）, A98L（CDR）, S102E（CDR）, A103D（CDR）, Y109S（CDR）, Q116E

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 1.98 | lt 6.0 | +67.0% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7611 | gt 0.23 | +230.9% |
| `external_plddt` | 0.9318 | ge 0.8 | +16.5% |
| `external_iptm` | 0.86 | ge 0.75 | +14.7% |
| `external_ptm` | 0.9 | ge 0.8 | +12.5% |
| `external_pae` | 4.3272 | lt 8 | +45.9% |
| `ipsae` | 0.7342 | ge 0.6 | +22.4% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 9 | ge 1 | +800.0% |
| `percent_interface_cdr` | 0.75 | ge 0.5 | +50.0% |
| `interface_shape_comp` | 0.73 | ge 0.6 | +21.7% |
| `interface_hbonds` | 10.0 | ge 3 | +233.3% |
| `surface_hydrophobicity` | 0.3 | le 0.4 | +25.0% |
| `interface_hydrophobicity` | 56.25 | ge 45 | +25.0% |

**最脆弱的三条**（余量最小）：`external_ptm`, `external_iptm`, `external_plddt`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `reward` | failed | 2026-10-14T02:30:11 | None | None | `workers/cons-opt/reward-batch2a` | `workers/cons-opt/candidates-batch2a.json` |
| `design` | completed | 2026-10-14T02:31:32 | None | None | `workers/cons-opt/designs/b2-D62E` | `None` |
| `reward` | waiting_gpu | 2026-10-14T02:32:14 | None | None | `workers/cons-opt/reward-batch2a` | `workers/cons-opt/candidates-batch2a.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-14T03:11:45 | `BoltzGen` | `cd /data/fenyiliu/kangti/runs/20261014-egfr-vhh-night-r1a-001 && apply_patch <<'PATCH' *** Begin Patch *** Add File: workers/cons-opt/feedback-03.md +# feedback` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
