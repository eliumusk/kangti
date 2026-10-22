# 路线 C：MZB1 VHH 15/15 面板多样化

状态：r1-r9 全部完成，44 条候选均有 `reward-report.json` 终态；27 条评分记录 15/15，去重后 25 条**新增不同序列**。合并既有池的 20 条不同序列，最终面板为 **45 条不同 15/15 序列**。本目录所有数值均为 AF3 + PyRosetta **结构筛选分数，不是实验结合证据**。

## 假设与方法

H1：已过门的框架极性化可以与少量 CDR 变更共存，但 CDR 位点有选择性。H2：在不同 CDR3 家族中也能得到新 15/15。采用同 run 已完成路线 B/A 的真实 15/15 设计结构为起点；`make_panel.py` 在指定序列位置做 1-3 aa CDR 替换，以 `tools.py design` 的 PyRosetta mutate + 6 Å repack 生成评分前 A/B 结构。`provenance-r*.json` 记录父序列、源结构及突变，r8 的编号超时重评沿用既有设计结构。所有候选经过 `check_structures.py` 检查：单 model、A 链 147 aa 且序列正确、B 链与提交序列一致、无其他链/杂原子。经 `workers/reward_lane.sh` 用共享 4 槽送 AF3 + PyRosetta reward；`minimum_free_gpu_mb=12000`，原因及与默认值的偏差见 `workers/coordination-01.md`。`surface_proxy.py` 用设计结构的 PyRosetta LayerSelector 排序，代理值见 `surface-proxy.json`；正式结论仅按独立 reward。

起点来源均为本 run `20261015-mzb1-vhh-sft-wave1-002` 已评分 15/15：`rtb*`/`mpnnv26-pol*` 来自 `workers/route-b-conservative/`，`ag*` 来自 `workers/route-a-anchored-gen/`。这些起点往前可追溯到历史 run `20261013-mzb1-vhh-panel2-002` 的 `mpnnv08` / `mpnnv26`，详见对应路线 result.md 与 `workers/pools/passes-15of15.json`。没有把 AF3 预测结构作为设计输入。

## 迭代与当前证据

- Round 1：rtb01 CDR3 单点 V96I、V98I、I100V、L101I、Q111N、T112S，`candidates-r1.json` / `reward-r1/metrics.json`。
- Round 2：mpnnv26-pol5ST 的 Y98F、I100V、S111T，以及 agp05 的 V96I、Q111N，`candidates-r2.json` / `reward-r2/metrics.json`。
- Round 3：更高 ipSAE 裕量的 mpnnv26-pol7ST 和 agp19 上复测，`candidates-r3.json` / `reward-r3/metrics.json`。
- Round 4：把 V96I 移植至多种已过门框架，`candidates-r4.json` / `reward-r4/metrics.json`。
- Round 5：在已通过的 rtb01/agp05 上测双点与 CDR2 A54S，`candidates-r5.json` / `reward-r5/metrics.json`。
- Round 6：重试 V98I 编号超时，扩大第二族的单点/双点边界，`candidates-r6.json` / `reward-r6/metrics.json`。
- Round 7：三点 CDR 组合，`candidates-r7.json` / `reward-r7/metrics.json`。
- Round 8：复用原始设计结构，以新 id 重评 r1/r4/r5/r7 的编号超时条目，`retry_timeouts.py` / `candidates-r8.json` / `reward-r8/metrics.json`。
- Round 9：针对 V96I+Q111N 唯一 surface 失败，分别加框架 G65S 与 CDR2 A54S，`candidates-r9.json` / `reward-r9/metrics.json`。

最终 **27 条新增评分记录 15/15，去重后 25 条新序列**。`c21-agref54-v96i`/`c26-v96i-a54s` 与 `c29-v98i-retry`/`c39-v98i-retry2` 分别是同序列重复评分，只各计 1 条序列；其余新增通过序列均不同于历史池。七条代表序列 `c01/c04/c05/c10/c11/c12/c16` 任意两条均满足 CDR3 至少差 2 位或全链至少差 3 位；`c01` 与第二族 `c12` 全链差 15 位、CDR3 差 9 位。`c12-v267-y98f` 的 ipSAE 0.6540、surface 0.34，说明第二种 CDR3 家族能复制 15/15。下面附录列出所有新增通过项的完整 15 项值、全长序列、设计结构和来源；完整新旧合并集合的 **45×45** 全链及 CDR3 一致性矩阵见 CSV。

计数口径：**分母固定 15**，`not_evaluated` 一律算未通过；AF3 家族 stage I 失败时后 9 项短路，绝不当成通过。44 条中 27 条 pass、13 条 fail、4 条原始编号超时 incomplete。`c03-i100v` ipSAE 0.0101、`c06-t112s` 0.0163，均严重崩溃；第二族 pol5ST 的 Y98F/I100V/S111T 分别 ipSAE 0.5954/0.5764/0.5614，均差阈值 0.6。pol7ST 中 I100V/S111T 为 0.5990/0.5960，Y98F+I100V 为 0.5468，三点 V96I+Y98F+Q112N 为 0.5812。`c22-v267-v96i` AF3 六项全过，但 `interface_shape_comp=0.58`（需 ≥0.60）；`c34-rtb05-l101i` 虽测满 15 项，却因 `sc_rmsd=7.53 Å`（需 <6）失败。编号超时是工具错误；相同设计结构用新 id 重评后分别给出 pass/fail，原始 incomplete 记录仍保留。

## 矩阵与限制

`analyze_panel.py` 汇总原始 reward，生成 `panel-analysis.json`、`metrics-table.csv`、`pairwise-identity.csv`（全链）和 `pairwise-cdr3-identity.csv`（B96–113）；矩阵只保留**不同序列**，行列 id 的新生成/复用标注在 `panel-analysis.json`。`render_evidence.py` 把所有已确认新通过项的原始指标和来源嵌入本报告末尾。

容差边界有背景依赖。rtb01 的单点 V96I/V98I/L101I/Q111N 全过，I100V/T112S 则在 ipSAE 失败；V96I+L101I、L101I+Q111N 双点和 V96I+L101I+Q111N、V96I+L101I+A54S 三点仍全过。V96I+Q111N 双点 ipSAE 0.6707 通过但 surface 0.41 失败；加非界面框架 G65S 后 surface 0.39、ipSAE 0.6472，全过；加 CDR2 A54S 后 surface 0.38、ipSAE 0.6981，也全过。agp05 上 V96I/Q111N 单点、V96I+Q111N/V96I+L101I 双点、V96I+L101I+Q111N 三点均全过。mpnnv26-pol7ST 可容纳 Y98F/Q112N、Y98F+V96I、Y98F+Q112N；但 V96I 单点挂形状互补，I100V/S111T、Y98F+I100V、三点组合挂 ipSAE。由此不能把一个背景的可动位点外推至另一背景，也不能把设计位姿低表面疏水代理当作 AF3 通过证据。

## 下一步

所有车道 `pending_candidates` 为空；r1/r4/r5/r7 因各有一条原始编号超时而 `complete_batch=false`，这些条目保留为 incomplete，未计入 15/15。通过项 surface 为 0.34–0.40，部分擦线；优先选择余量较大的不同 CDR3 家族进行独立实验表达与结合测定。该 reward 是结构筛选，不证明结合、亲和力或表达性能。

## Full Evidence

Confirmed new 15/15: **27 scored records / 25 distinct sequences** of 44 new candidates with started reward lanes.
Only `reward-report.json` status `pass` with all 15 measured checks is counted.
All scores are structural screening results, not experimental binding evidence.

### Sequence and provenance

Source ids are from this run `20261015-mzb1-vhh-sft-wave1-002`; the rtb/mpnnv anchors trace to historical run `20261013-mzb1-vhh-panel2-002`.

| id | parent | mutations vs parent | retry of | duplicate of | reward lane | design.pdb | sequence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c01-v96i` | `rtb01-six-polar-small` | V96I | - | - | `workers/route-c-panel/reward-r1/metrics.json` | `workers/route-c-panel/designs/c01-v96i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c04-l101i` | `rtb01-six-polar-small` | L101I | - | - | `workers/route-c-panel/reward-r1/metrics.json` | `workers/route-c-panel/designs/c04-l101i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKIIINSSGALDVQTYWGQGTKVTVSS` |
| `c05-q111n` | `rtb01-six-polar-small` | Q111N | - | - | `workers/route-c-panel/reward-r1/metrics.json` | `workers/route-c-panel/designs/c05-q111n/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVNTYWGQGTKVTVSS` |
| `c10-agp-v96i` | `agp_design-rtb01-peripheral_05` | V96I | - | - | `workers/route-c-panel/reward-r2/metrics.json` | `workers/route-c-panel/designs/c10-agp-v96i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFSLSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c11-agp-q111n` | `agp_design-rtb01-peripheral_05` | Q111N | - | - | `workers/route-c-panel/reward-r2/metrics.json` | `workers/route-c-panel/designs/c11-agp-q111n/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFSLSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVNTYWGQGTKVTVSS` |
| `c12-v267-y98f` | `mpnnv26-pol7ST` | Y98F | - | - | `workers/route-c-panel/reward-r3/metrics.json` | `workers/route-c-panel/designs/c12-v267-y98f/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAFKITIRADGTLDVSQYWGQGTKVTVSS` |
| `c15-agp19-v96i` | `agp_design-rtb01-peripheral_19` | V96I | - | - | `workers/route-c-panel/reward-r3/metrics.json` | `workers/route-c-panel/designs/c15-agp19-v96i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFNLSDAAVLWYRQSPGKGRELVAGISATGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c16-agp19-v98i` | `agp_design-rtb01-peripheral_19` | V98I | - | - | `workers/route-c-panel/reward-r3/metrics.json` | `workers/route-c-panel/designs/c16-agp19-v98i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFNLSDAAVLWYRQSPGKGRELVAGISATGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAIKILINSSGALDVQTYWGQGTKVTVSS` |
| `c17-agp19-q111n` | `agp_design-rtb01-peripheral_19` | Q111N | - | - | `workers/route-c-panel/reward-r3/metrics.json` | `workers/route-c-panel/designs/c17-agp19-q111n/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFNLSDAAVLWYRQSPGKGRELVAGISATGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKILINSSGALDVNTYWGQGTKVTVSS` |
| `c18-rtb05-v96i` | `rtb05-six-secondset` | V96I | - | - | `workers/route-c-panel/reward-r4/metrics.json` | `workers/route-c-panel/designs/c18-rtb05-v96i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTAVYNCIAVKILINSSGALDVQTYWGQGTLVTVSS` |
| `c20-rtb29-v96i` | `rtb29-six-no40` | V96I | - | - | `workers/route-c-panel/reward-r4/metrics.json` | `workers/route-c-panel/designs/c20-rtb29-v96i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQAPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLSLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c21-agref54-v96i` | `ag-ref-54s` | V96I | - | - | `workers/route-c-panel/reward-r4/metrics.json` | `workers/route-c-panel/designs/c21-agref54-v96i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c23-v96i-l101i` | `c01-v96i` | L101I | - | - | `workers/route-c-panel/reward-r5/metrics.json` | `workers/route-c-panel/designs/c23-v96i-l101i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKIIINSSGALDVQTYWGQGTKVTVSS` |
| `c25-l101i-q111n` | `c04-l101i` | Q111N | - | - | `workers/route-c-panel/reward-r5/metrics.json` | `workers/route-c-panel/designs/c25-l101i-q111n/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAVKIIINSSGALDVNTYWGQGTKVTVSS` |
| `c26-v96i-a54s` | `c01-v96i` | A54S | - | `c21-agref54-v96i` | `workers/route-c-panel/reward-r5/metrics.json` | `workers/route-c-panel/designs/c26-v96i-a54s/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVQTYWGQGTKVTVSS` |
| `c27-agp-v96i-q111n` | `c10-agp-v96i` | Q111N | - | - | `workers/route-c-panel/reward-r5/metrics.json` | `workers/route-c-panel/designs/c27-agp-v96i-q111n/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFSLSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVNTYWGQGTKVTVSS` |
| `c28-agp-v96i-l101i` | `c10-agp-v96i` | L101I | - | - | `workers/route-c-panel/reward-r5/metrics.json` | `workers/route-c-panel/designs/c28-agp-v96i-l101i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFSLSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKIIINSSGALDVQTYWGQGTKVTVSS` |
| `c29-v98i-retry` | `rtb01-six-polar-small` | V98I | - | - | `workers/route-c-panel/reward-r6/metrics.json` | `workers/route-c-panel/designs/c29-v98i-retry/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAIKILINSSGALDVQTYWGQGTKVTVSS` |
| `c30-v267-y98f-v96i` | `c12-v267-y98f` | V96I | - | - | `workers/route-c-panel/reward-r6/metrics.json` | `workers/route-c-panel/designs/c30-v267-y98f-v96i/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAFKITIRADGTLDVSQYWGQGTKVTVSS` |
| `c32-v267-q112n` | `mpnnv26-pol7ST` | Q112N | - | - | `workers/route-c-panel/reward-r6/metrics.json` | `workers/route-c-panel/designs/c32-v267-q112n/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAYKITIRADGTLDVSNYWGQGTKVTVSS` |
| `c33-v267-y98f-q112n` | `c12-v267-y98f` | Q112N | - | - | `workers/route-c-panel/reward-r6/metrics.json` | `workers/route-c-panel/designs/c33-v267-y98f-q112n/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFALSDAAVAWYRQSPGKGREFVAGITASGRTYYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAFKITIRADGTLDVSNYWGQGTKVTVSS` |
| `c35-v96i-l101i-q111n` | `c23-v96i-l101i` | Q111N | - | - | `workers/route-c-panel/reward-r7/metrics.json` | `workers/route-c-panel/designs/c35-v96i-l101i-q111n/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKIIINSSGALDVNTYWGQGTKVTVSS` |
| `c37-agp-triple-cdr3` | `agp_design-rtb01-peripheral_05` | V96I, L101I, Q111N | - | - | `workers/route-c-panel/reward-r7/metrics.json` | `workers/route-c-panel/designs/c37-agp-triple-cdr3/design.pdb` | `EVQLTESGGGSVQPGGSLRLSCTASGFSLSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKIIINSSGALDVNTYWGQGTKVTVSS` |
| `c39-v98i-retry2` | `rtb01-six-polar-small` | V98I | `c02-v98i` | `c29-v98i-retry` | `workers/route-c-panel/reward-r8/metrics.json` | `workers/route-c-panel/designs/c02-v98i/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCVAIKILINSSGALDVQTYWGQGTKVTVSS` |
| `c42-v96i-l101i-a54s-retry` | `c23-v96i-l101i` | A54S | `c36-v96i-l101i-a54s` | - | `workers/route-c-panel/reward-r8/metrics.json` | `workers/route-c-panel/designs/c36-v96i-l101i-a54s/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKIIINSSGALDVQTYWGQGTKVTVSS` |
| `c43-v96i-q111n-g65s` | `c24-v96i-q111n` | G65S | - | - | `workers/route-c-panel/reward-r9/metrics.json` | `workers/route-c-panel/designs/c43-v96i-q111n-g65s/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISAAGRTFYADSVKSRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVNTYWGQGTKVTVSS` |
| `c44-v96i-q111n-a54s` | `c24-v96i-q111n` | A54S | - | - | `workers/route-c-panel/reward-r9/metrics.json` | `workers/route-c-panel/designs/c44-v96i-q111n-a54s/design.pdb` | `EVQLVESGGGSVQPGGSLRLSCTASGFALSDAAVLWYRQSPGKGRELVAGISASGRTFYADSVKGRFTISRDNSKNTLYLQMNSLRPEDTATYYCIAVKILINSSGALDVNTYWGQGTKVTVSS` |

### All 15 measured rules

Values are taken from each lane's `metrics.json`; rule thresholds are in `/data/fenyiliu/kangti/src/biology/reward.json`. No missing value is included in a pass.

| id | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c01-v96i` | 2.79 | 0 | 0.7061 | 0.868367 | 0.84 | 0.84 | 7.263892 | 0.668208 |
| `c04-l101i` | 2.52 | 0 | 0.7059 | 0.869483 | 0.84 | 0.84 | 7.211808 | 0.672892 |
| `c05-q111n` | 2.56 | 0 | 0.658 | 0.866584 | 0.81 | 0.82 | 7.427975 | 0.602623 |
| `c10-agp-v96i` | 2.52 | 0 | 0.7778 | 0.870208 | 0.85 | 0.84 | 7.166087 | 0.690012 |
| `c11-agp-q111n` | 2.41 | 0 | 0.7549 | 0.870583 | 0.84 | 0.84 | 7.269887 | 0.675314 |
| `c12-v267-y98f` | 3.3 | 0 | 0.7294 | 0.871599 | 0.84 | 0.84 | 7.040326 | 0.654027 |
| `c15-agp19-v96i` | 3.77 | 0 | 0.8187 | 0.873999 | 0.86 | 0.85 | 6.957491 | 0.727768 |
| `c16-agp19-v98i` | 3.83 | 0 | 0.8196 | 0.874595 | 0.86 | 0.85 | 6.982182 | 0.717529 |
| `c17-agp19-q111n` | 3.81 | 0 | 0.7992 | 0.873264 | 0.86 | 0.85 | 7.054369 | 0.702489 |
| `c18-rtb05-v96i` | 3.15 | 0 | 0.6933 | 0.868287 | 0.85 | 0.84 | 7.251701 | 0.691399 |
| `c20-rtb29-v96i` | 1.98 | 0 | 0.7967 | 0.871723 | 0.85 | 0.85 | 7.093916 | 0.695827 |
| `c21-agref54-v96i` | 2.57 | 0 | 0.7126 | 0.869651 | 0.85 | 0.84 | 7.150323 | 0.701086 |
| `c23-v96i-l101i` | 2.61 | 0 | 0.7176 | 0.86909 | 0.85 | 0.84 | 7.178934 | 0.6968 |
| `c25-l101i-q111n` | 2.53 | 0 | 0.689 | 0.869506 | 0.83 | 0.83 | 7.281956 | 0.641614 |
| `c26-v96i-a54s` | 2.56 | 0 | 0.7126 | 0.869651 | 0.85 | 0.84 | 7.150323 | 0.701086 |
| `c27-agp-v96i-q111n` | 3.77 | 0 | 0.7043 | 0.868214 | 0.84 | 0.84 | 7.270917 | 0.677731 |
| `c28-agp-v96i-l101i` | 3.12 | 0 | 0.751 | 0.870544 | 0.85 | 0.85 | 7.101618 | 0.702229 |
| `c29-v98i-retry` | 1.94 | 0 | 0.7997 | 0.874254 | 0.85 | 0.85 | 7.030616 | 0.696896 |
| `c30-v267-y98f-v96i` | 3.45 | 0 | 0.6983 | 0.86835 | 0.82 | 0.83 | 7.213344 | 0.613128 |
| `c32-v267-q112n` | 3.39 | 0 | 0.6677 | 0.869125 | 0.83 | 0.84 | 7.100511 | 0.635158 |
| `c33-v267-y98f-q112n` | 3.44 | 0 | 0.6403 | 0.868377 | 0.82 | 0.83 | 7.213149 | 0.622729 |
| `c35-v96i-l101i-q111n` | 1.98 | 0 | 0.7927 | 0.872874 | 0.85 | 0.84 | 7.09344 | 0.69941 |
| `c37-agp-triple-cdr3` | 2.6 | 0 | 0.7608 | 0.871113 | 0.85 | 0.84 | 7.188301 | 0.701327 |
| `c39-v98i-retry2` | 1.94 | 0 | 0.7997 | 0.874254 | 0.85 | 0.85 | 7.030616 | 0.696896 |
| `c42-v96i-l101i-a54s-retry` | 1.97 | 0 | 0.7635 | 0.872628 | 0.85 | 0.84 | 7.106566 | 0.707175 |
| `c43-v96i-q111n-g65s` | 2.6 | 0 | 0.7109 | 0.869831 | 0.84 | 0.84 | 7.232332 | 0.647188 |
| `c44-v96i-q111n-a54s` | 1.89 | 0 | 0.7664 | 0.87186 | 0.85 | 0.84 | 7.125164 | 0.698115 |

| id | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c01-v96i` | True | 7 | 0.833333 | 0.64 | 10 | 0.4 | 54.17 |
| `c04-l101i` | True | 8 | 0.846154 | 0.69 | 10 | 0.4 | 53.85 |
| `c05-q111n` | True | 8 | 0.8 | 0.66 | 11 | 0.39 | 60 |
| `c10-agp-v96i` | True | 9 | 0.769231 | 0.66 | 8 | 0.35 | 57.69 |
| `c11-agp-q111n` | True | 8 | 0.807692 | 0.65 | 10 | 0.36 | 50 |
| `c12-v267-y98f` | True | 9 | 0.785714 | 0.62 | 4 | 0.34 | 53.57 |
| `c15-agp19-v96i` | True | 9 | 0.777778 | 0.66 | 11 | 0.36 | 55.56 |
| `c16-agp19-v98i` | True | 9 | 0.814815 | 0.61 | 11 | 0.35 | 51.85 |
| `c17-agp19-q111n` | True | 9 | 0.782609 | 0.68 | 12 | 0.36 | 52.17 |
| `c18-rtb05-v96i` | True | 9 | 0.730769 | 0.64 | 10 | 0.39 | 65.38 |
| `c20-rtb29-v96i` | True | 9 | 0.785714 | 0.68 | 11 | 0.39 | 57.14 |
| `c21-agref54-v96i` | True | 9 | 0.807692 | 0.66 | 12 | 0.39 | 53.85 |
| `c23-v96i-l101i` | True | 8 | 0.846154 | 0.64 | 12 | 0.4 | 53.85 |
| `c25-l101i-q111n` | True | 9 | 0.807692 | 0.65 | 10 | 0.4 | 57.69 |
| `c26-v96i-a54s` | True | 9 | 0.807692 | 0.66 | 12 | 0.39 | 53.85 |
| `c27-agp-v96i-q111n` | True | 9 | 0.76 | 0.69 | 11 | 0.37 | 64 |
| `c28-agp-v96i-l101i` | True | 9 | 0.777778 | 0.64 | 10 | 0.36 | 55.56 |
| `c29-v98i-retry` | True | 9 | 0.8 | 0.67 | 12 | 0.39 | 56 |
| `c30-v267-y98f-v96i` | True | 9 | 0.724138 | 0.61 | 5 | 0.35 | 55.17 |
| `c32-v267-q112n` | True | 10 | 0.703704 | 0.65 | 6 | 0.35 | 55.56 |
| `c33-v267-y98f-q112n` | True | 10 | 0.8 | 0.66 | 4 | 0.35 | 56 |
| `c35-v96i-l101i-q111n` | True | 8 | 0.791667 | 0.69 | 10 | 0.4 | 58.33 |
| `c37-agp-triple-cdr3` | True | 9 | 0.84 | 0.67 | 11 | 0.36 | 48 |
| `c39-v98i-retry2` | True | 9 | 0.8 | 0.67 | 12 | 0.39 | 56 |
| `c42-v96i-l101i-a54s-retry` | True | 8 | 0.777778 | 0.65 | 11 | 0.37 | 51.85 |
| `c43-v96i-q111n-g65s` | True | 9 | 0.833333 | 0.63 | 10 | 0.39 | 54.17 |
| `c44-v96i-q111n-a54s` | True | 9 | 0.769231 | 0.68 | 12 | 0.38 | 53.85 |

### CDR tolerance and non-passes

For every row the denominator is 15. Stage I failures short-circuit the remaining 9 rules; their `not_evaluated` checks count as unpassed. Numbering errors are unavailable measurements, not negative sequence evidence.

| id | parent | status | passed | failed rules | not evaluated | tool error |
| --- | --- | --- | --- | --- | --- | --- |
| `c02-v98i` | `rtb01-six-polar-small` | incomplete | 0/15 | none | 0 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/reward-r1/candidates/c02-v98i/numbering-process |
| `c03-i100v` | `rtb01-six-polar-small` | fail | 0/15 | pdockq2=0.0155, external_plddt=0.7696, external_iptm=0.25, external_ptm=0.55, external_pae=14.8103, ipsae=0.0101 | 9 | none |
| `c06-t112s` | `rtb01-six-polar-small` | fail | 0/15 | pdockq2=0.0189, external_plddt=0.7776, external_iptm=0.37, external_ptm=0.61, external_pae=13.8856, ipsae=0.0163 | 9 | none |
| `c07-v26-y98f` | `mpnnv26-pol5ST` | fail | 5/15 | ipsae=0.5954 | 9 | none |
| `c08-v26-i100v` | `mpnnv26-pol5ST` | fail | 5/15 | ipsae=0.5764 | 9 | none |
| `c09-v26-s111t` | `mpnnv26-pol5ST` | fail | 5/15 | ipsae=0.5614 | 9 | none |
| `c13-v267-i100v` | `mpnnv26-pol7ST` | fail | 5/15 | ipsae=0.599 | 9 | none |
| `c14-v267-s111t` | `mpnnv26-pol7ST` | fail | 5/15 | ipsae=0.596 | 9 | none |
| `c19-rtb14-v96i` | `rtb14-amide-seven` | incomplete | 0/15 | none | 0 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/reward-r4/candidates/c19-rtb14-v96i/numbering-process |
| `c22-v267-v96i` | `mpnnv26-pol7ST` | fail | 14/15 | interface_shape_comp=0.58 | 0 | none |
| `c24-v96i-q111n` | `c01-v96i` | incomplete | 0/15 | none | 0 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/reward-r5/candidates/c24-v96i-q111n/numbering-process |
| `c31-v267-y98f-i100v` | `c12-v267-y98f` | fail | 5/15 | ipsae=0.5468 | 9 | none |
| `c34-rtb05-l101i` | `rtb05-six-secondset` | fail | 14/15 | sc_rmsd=7.53 | 0 | none |
| `c36-v96i-l101i-a54s` | `c23-v96i-l101i` | incomplete | 0/15 | none | 0 | ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-mzb1-vhh-sft-wave1-002/workers/route-c-panel/reward-r7/candidates/c36-v96i-l101i-a54s/numbering-process |
| `c38-v267-triple-cdr3` | `mpnnv26-pol7ST` | fail | 5/15 | ipsae=0.5812 | 9 | none |
| `c40-rtb14-v96i-retry` | `rtb14-amide-seven` | fail | 5/15 | ipsae=0.5742 | 9 | none |
| `c41-v96i-q111n-retry` | `c01-v96i` | fail | 14/15 | surface_hydrophobicity=0.41 | 0 | none |

### Pairwise identity

The complete all-pass matrix (new plus reused, with source annotation in `panel-analysis.json`) is `pairwise-identity.csv`; the corresponding B96-113 matrix is `pairwise-cdr3-identity.csv`. Rows and columns use exact candidate ids. The matrix below shows a seven-sequence panel spanning three sequence backgrounds.

| id | c01-v96i | c04-l101i | c05-q111n | c10-agp-v96i | c11-agp-q111n | c12-v267-y98f | c16-agp19-v98i |
| --- | --- | --- | --- | --- | --- | --- | --- |
| c01-v96i | 100.00% | 98.39% | 98.39% | 97.58% | 95.97% | 87.90% | 95.97% |
| c04-l101i | 98.39% | 100.00% | 98.39% | 95.97% | 95.97% | 88.71% | 95.97% |
| c05-q111n | 98.39% | 98.39% | 100.00% | 95.97% | 97.58% | 88.71% | 95.97% |
| c10-agp-v96i | 97.58% | 95.97% | 95.97% | 100.00% | 98.39% | 88.71% | 96.77% |
| c11-agp-q111n | 95.97% | 95.97% | 97.58% | 98.39% | 100.00% | 89.52% | 96.77% |
| c12-v267-y98f | 87.90% | 88.71% | 88.71% | 88.71% | 89.52% | 100.00% | 88.71% |
| c16-agp19-v98i | 95.97% | 95.97% | 95.97% | 96.77% | 96.77% | 88.71% | 100.00% |

Design-time surface proxy: `surface-proxy.json` (PyRosetta LayerSelector on original designs). Original design structures precede reward evaluation. Raw AF3/geometry artifacts and full failed-rule checks are retained under each `reward-r*/candidates/<id>/` and `reward-r*/reward-report.json`.
