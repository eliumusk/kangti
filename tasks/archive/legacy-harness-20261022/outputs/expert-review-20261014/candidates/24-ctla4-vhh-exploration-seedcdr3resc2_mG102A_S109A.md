# ctla4-vhh-exploration / `seedcdr3resc2_mG102A_S109A`

- **结论**：15/15 全部通过（run `20261013-ctla4-vhh-panel2-001`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/gen-rfab/design-mut-02/mG102A_S109A/design.pdb`）
- **与已知/seed binder 的关系**：seed_relative（相似度 0.928）
- **完整证据**：`runs/20261013-ctla4-vhh-panel2-001/workers/gen-rfab/reward-06/reward-report.json`

## 序列

```
QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEAVAYCPRAPSGYSVWGQGTQVTVS
```
- 与 seed 等长：8 处不同：A98S（CDR）, G102A（CDR）, R103V（CDR）, W105Y（CDR）, S107P（CDR）, D109A（CDR）, N114S（CDR）, Y115V（CDR）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 2.91 | lt 6.0 | +51.5% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.6416 | gt 0.23 | +179.0% |
| `external_plddt` | 0.8916 | ge 0.8 | +11.4% |
| `external_iptm` | 0.79 | ge 0.75 | +5.3% |
| `external_ptm` | 0.85 | ge 0.8 | +6.2% |
| `external_pae` | 5.112 | lt 8 | +36.1% |
| `ipsae` | 0.6087 | ge 0.6 | +1.5% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 8 | ge 1 | +700.0% |
| `percent_interface_cdr` | 0.8 | ge 0.5 | +60.0% |
| `interface_shape_comp` | 0.69 | ge 0.6 | +15.0% |
| `interface_hbonds` | 15.0 | ge 3 | +400.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 50.0 | ge 45 | +11.1% |

**最脆弱的三条**（余量最小）：`ipsae`, `external_iptm`, `external_ptm`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-13T16:04:13 | None | None | `workers/gen-rfab/design-mut-02/mG102A_S109A` | `None` |
| `reward` | completed | 2026-10-13T16:05:07 | None | None | `workers/gen-rfab/reward-06` | `workers/gen-rfab/candidates-mutants-02.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-13T17:01:56 | `RFantibody` | `cd /data/fenyiliu/kangti/runs/20261013-ctla4-vhh-panel2-001/workers/gen-rfab; cat > /tmp/result_v2.md <<'MDEOF' # task-01 result — CTLA4 VHH seed-anchored gener` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
