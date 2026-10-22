# ox40-vhh-exploration / `s055-G10N-G15N`

- **结论**：15/15 全部通过（run `20261015-ox40-vhh-sft-wave1-002`）
- **这个抗体是怎么产生的**：PyRosetta mutate_residue, 6A repack（2 处突变；结构 `workers/route-b-conservative/designs/s055-G10N-G15N/design.pdb`）
- **与已知/seed binder 的关系**：novel（相似度 0.4691）
- **完整证据**：`runs/20261015-ox40-vhh-sft-wave1-002/workers/route-b-conservative/reward/r16a-s055/reward-report.json`

## 序列

```
PVVLTESGGNRVAPNGSVTLSCTLSHVDRSPDICNLFSWLRQAPGQPWVLVSSLSCCPPQTYYHPSVKGRFTISFDESTNTLYLHMSNLTPADTAVYYCVYSQFRLENGKWQLLSTYFGEGTLLTVEA
```
- 与 seed 不等长（seed 115 aa / 本条 128 aa，相似度 0.47）

## 15 项指标 vs 门槛
| 规则 | 实测 | 门槛 | 余量 |
|---|---:|---:|---:|
| `sc_rmsd` | 3.31 | lt 6.0 | +44.8% |
| `clashes` | 0 | lt 1 | +100.0% |
| `pdockq2` | 0.7311 | gt 0.23 | +217.9% |
| `external_plddt` | 0.9039 | ge 0.8 | +13.0% |
| `external_iptm` | 0.84 | ge 0.75 | +12.0% |
| `external_ptm` | 0.86 | ge 0.8 | +7.5% |
| `external_pae` | 5.3112 | lt 8 | +33.6% |
| `ipsae` | 0.6996 | ge 0.6 | +16.6% |
| `binder_near_hotspot` | true | eq True | — |
| `cdr3_hotspot_contacts` | 7 | ge 1 | +600.0% |
| `percent_interface_cdr` | 0.5625 | ge 0.5 | +12.5% |
| `interface_shape_comp` | 0.65 | ge 0.6 | +8.3% |
| `interface_hbonds` | 9.0 | ge 3 | +200.0% |
| `surface_hydrophobicity` | 0.37 | le 0.4 | +7.5% |
| `interface_hydrophobicity` | 53.12 | ge 45 | +18.0% |

**最脆弱的三条**（余量最小）：`external_ptm`, `surface_hydrophobicity`, `interface_shape_comp`

## 这个抗体对应的工具调用

工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：

| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |
|---|---|---|---|---|---|---|
| `design` | completed | 2026-10-15T14:02:14 | None | None | `workers/route-b-conservative/designs/s055-G10N-G15N` | `None` |
| `reward` | completed | 2026-10-15T14:03:22 | None | None | `workers/route-b-conservative/reward/r16a-s055` | `workers/route-b-conservative/reward/candidates-r16a-s055.json` |

worker 会话里直接跑过的工具命令：

| 时间 | 工具 | 命令（截断） |
|---|---|---|
| 2026-10-15T14:15:48 | `tools.py design` | `cd /tmp && python3 - <<'PY' d=open("/tmp/partD.md").read() s=d.index("### 9.1 15/15 全过候选"); e=d.index("#### 9.1.1") new = """### 9.1 15/15 全过候选（**8 条**，两条独立机制） ` |
| 2026-10-15T14:16:00 | `tools.py design` | `cd /tmp && python3 - <<'PY' a=open("/tmp/partA2.md").read() a=a.replace("""1. **已拿到 8 条 15/15 全过候选**（两条独立机制），都来自同一条母本的 **`I49A + L50{x}` 双点**（母本 `reuse2-mpnnall` |

## 边界

这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。
