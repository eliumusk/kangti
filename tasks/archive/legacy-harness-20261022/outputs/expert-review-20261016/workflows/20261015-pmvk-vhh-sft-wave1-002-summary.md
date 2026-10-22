Both lanes are in terminal state and all key artifacts verified. Final summary:

**本批结果（2026-10-15 12:00–14:50Z，2 并发子智能体，两条路线并行）**

**做了什么**
- Lane A（姿态锚定生成式，`workers/lane-a-anchored-gen/`）：BoltzGen `nanobody-anything` 共生成 **690 条设计**——g1/g2 = 7EOW 骨架 + 热点 A164/A171/A174（150+150）、g3 = seed-complex 骨架（120）、d1 = `design_025` 复合物骨架 + CDR1/2/3 重设计（150）、d2 = d025 骨架 + CDR3 重设计（120；h1 因 spec 区间报错 0 条）。送评 ~77 条，另复用 20261013 run 的未评分历史库存（id 前缀 `hist-`，明确标记历史复用）。
- Lane B（保守优化，`workers/lane-b-conservative/`）：seed-as-is 与 `hist-bgp2D_s2_design_025` 控制探针、d025 单点/双点扫描、ProteinMPNN 采样、C 端末位酸化迁移臂；57 条唯一候选。
- 主会话：读 context/worker.md/`tools.py --help`/`generate.py --list`/`reward.json`，统计历史 82 条评分，派发两条 lane 并写 6 份反馈（`workers/coordinator/feedback-01..06.md`），聚合账本 `workers/coordinator/aggregate.py` + `aggregate.json`。

**结果：5 条独立序列 15/15（6 条通过记录），全部规则实测通过**
- `d2fix-S102A` iptm 0.90 / ipsae 0.7770 / pdockq2 0.8221 / sc_rmsd 5.49 → `workers/lane-a-anchored-gen/reward-d2fix-01/reward-report.json`，结构 `repack/d2fix-S102A/design.pdb`
- `d2fix-S101A` 0.89 / 0.7635 / 0.8192 / 5.11 → `reward-d2fix-02/reward-report.json`
- `d2fix-S102A-G119A` 0.89 / 0.7535 / 0.8135 / 5.64 → `reward-d2fix-04/reward-report.json`
- `d2fix-G119A` 0.82 / 0.6250 / 0.6693 / 5.68 → `reward-d2fix-00/reward-report.json`
- `d025_S133D` 0.83 / 0.6255 / 0.7504 / 5.16 → `workers/lane-b-conservative/reward-06/reward-report.json`（独立复测逐位一致：`reward-20/`，`hit-15of15-d025_S133D/`）
- 规模：**24 份 reward-report、132 条记录、125 个唯一候选**；114 条在阶段 I 短路，**11 条进入几何阶段，其中 6 条 0 failed_rules**；14/15 ×5（072 系 iface_hydro 40.91、S56A 44.44、G55A 0.41、S102A-S134D 0.42、072wt）、13/15 ×3。证据：Lane A `result.md`(180 行)、Lane B `result.md`(161 行)、`workers/coordinator/aggregate.json`。

**关键机制与未通过指标**
- 本 run 的 reward 是**阶段 I 短路漏斗**（6 项置信度不全过 → 9 项几何记 `not_evaluated`），故历史"13/15/14/15"与本次不可比；失败频次：`ipsae` 114、`external_iptm` 110、`external_ptm` 101、`external_pae` 101、`pdockq2` 95、`external_plddt` 36；几何阶段内卡点仅 `interface_hydrophobicity`×3、`surface_hydrophobicity`×2。
- AF3 输入只有序列（A 链 target MSA、B 链空 MSA、无模板），**reward 对同序列确定性**（`d025_S133D` 复测逐位一致）。
- 种子姿态是死线：seed-as-is 6 项全灭（iptm 0.15 / ipsae 0）。
- 突破口是"近通过母本的**局部**修正"：d025 家族（BoltzGen 在 d025 复合物骨架上重设计 CDR3）的 `lana_d2_design-d025-cdr3_072` 得 iptm 0.85/ipsae 0.6768，只差 `interface_hydrophobicity`（9/22 疏水，差 1 个）→ 单点 S102A/S101A/G119A 各补 1 个疏水界面残基即 15/15（15 个变体出 4 条，≈1/4）；Lane B 的 C 端 S133D 把 iptm 0.74→0.83、ipsae 0.49→0.6255，且只在 d025 骨架有效（S133E 仅 11/15；迁移到 rfab-h12/seed 全崩，rfab-h12 反被拉低到 0.63/0.3473）。
- 环境：未再出现 cgroup OOM（每 lane 同时只跑一个 reward 调用），但 **GPU 租约饥饿**导致 `d2fix-04` 等 23 分钟、Lane B `reward-21` 取消、`reward-23` 跳过（对应候选与结构已就绪，可用同一 `--output` 续跑，均记为未评分而非失败）。

**下一步建议**
1. 对 4 条未复测的 15/15 做独立复测，并加固 `sc_rmsd` 余量（当前 5.11–5.68，阈 6，余量仅 0.3–0.9 Å）。
2. d2 家族命中率（≈1/4）值得扩量：Lane A 备好的 `rfabhist` 101 条与 `d2-lott` 池；`h1` spec 的 CDR3 区间需改 1-indexed。
3. Lane B 的 `reward-21/23` 设计已就绪，续跑即可补数据。
4. 口径提醒：以上全部是 AF3 + PyRosetta 结构筛选证据，不等同实验结合证据；母本 `3ch4nano_17324` 有外部 SPR 实测（5.79/6.48 nM），本轮新变体没有实验数据，需 SPR/BLI 才能确认。

无遗留 running 子智能体、无孤儿 GPU 进程；历史 run 与凭证未改动。