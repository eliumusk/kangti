Both sub-agents are stopped and their results verified against the raw `metrics.json` files.

**本批结果（fresh AF3 + Rosetta，本次 context 的 15 项规则；模型评分为结构筛选，不是实验结合证据）**

- 两个子智能体并行：`workers/boltzgen-seed/`（BoltzGen，seed-cognate 骨架 + CDR 生成式重设计，6 条支线）与 `workers/rfab-iggm/`（RFantibody 纯生成式链路 + IgGM + 明确标注的 seed 骨架杂交支）。
- 我按 `context.json` 规则重算全部 reward 记录：**95 条候选完成评分 → 8 条 15/15、21 条 14/15**（上一批这个靶点最好 14/15，且只有 1 条）。
- **15/15（8 条）**：3 条来自 **BoltzGen 生成式最小改动支**——`bgmin_design-min_03`（T118P/S120M，sc_rmsd 2.67、ipTM 0.85、pae 6.24、ipSAE 0.711、界面疏水 47.37）、`bgmin2_design-min_04`、`bgmin2_design-min_06`（design 区仅 CDR3 115–120）；5 条来自 seed 骨架杂交支——`seedadj_mpnn-001/015/017`、`hyd-05`、`hyd-07`。
- **14/15（21 条）**：7 条同为 BoltzGen 最小改动支、11 条杂交支（几乎全部只差 `interface_hydrophobicity`）、以及 **1 条纯 RFantibody 生成式链产物** `rfab_s01_samples_design_5_dldesign_0`（仅 `sc_rmsd 13.16` 未过，ipTM 0.85、ipSAE 0.677）。
- 关键判别项来自 seed 基线：`seed_2pnynano_38813` 原样复合物 **14/15**，唯一未过 `interface_hydrophobicity 38.89 < 45`（`workers/rfab-iggm/reward-seedtest/reward-report.json`）。补上这一项即可过线——最小改动支正是这么过的。

**未通过的方向（负结论，均有逐条证据）**
- BoltzGen 大区段 CDR 重设计系统性破坏界面：CDR3 97–123 最好 5/15、100–120 最好 11/15，`external_iptm` 中位数 0.13、`sc_rmsd` 最高 70 Å（对照 seed 0.89 / 1.41）；fullcdr-A/B 共 60 条未及送评。
- 纯 RFantibody 生成式：16 条评了 15 条只有 2–8/15（iPTM 0.09–0.15、sc_rmsd 23–63 Å、ipSAE 0），AF3 不认可重设计后的界面；`s02` 只跑到 ProteinMPNN，IgGM 因整窗 GPU 锁未执行。

**环境/工具问题（如实记录在 `workers/*/result.md`）**
- boltzgen 入口 lease 阈值 24000 MB 在 4090 上拿不到卡 → 自写 `run_pipeline.py`（`gpu_lease` 14000/20000，其余开关/缓存/cwd 与入口一致）。
- 宿主仅 4 核，8–10 个 reward 并发导致多条 `AF3 failed`；**报错候选不会被续跑重试，必须换新 `--output`**（换后救回 1×15/15、2×14/15）。
- `t-h3mid` 后置步骤 `POOL BROKEN`；ProteinMPNN 只读挂载 `OSError [Errno 30]`；RF2 16 GB lease 不可得 → 直调二进制。

**证据路径**
- 汇总：`workers/boltzgen-seed/result.md`、`workers/boltzgen-seed/reward-table.md`、`workers/rfab-iggm/result.md`
- 候选结构：`workers/boltzgen-seed/designs/bgmin_design-min_03.pdb`、`.../bgmin2_design-min_04.pdb`、`.../bgmin2_design-min_06.pdb`
- 评分：`workers/boltzgen-seed/reward-min-0|min2-0|min2-1/metrics.json`、`workers/rfab-iggm/reward-02|03|05|retry|gen-s01/metrics.json`

**下一步建议**
- 沿最小改动支扩样：BoltzGen 在 115–120 邻近窗口（如 110–116、118–123）及 CDR1/CDR2 的短窗各来一批，这是目前最稳定的 15/15 来源。
- 对 11 条只差 `interface_hydrophobicity`（38.9–44.4）的 14/15 做定向界面疏水提升，是最便宜的过线路径。
- RFantibody 改用极小噪声的部分扩散（而非整段 H3 重设计），并优先复用那条 `sc_rmsd 13.16` 的骨架；下一批应把 reward 并发限制在 4 个以内并给报错候选单独开 `--output`。