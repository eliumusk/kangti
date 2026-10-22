Both sub-agents completed. Writing the final summary now.

**本次做了什么**

在 `workers/` 下用 2 个原生子智能体并行探索，两条路线都基于「cognate 36Z 骨架 + 生成式重设计」这一假设（上一批用 7EOW 异源骨架 60 条 0 通过）：

- **BoltzGen（`workers/boltzgen-seed/`）**：用 `seed-complex.pdb` B 链当 scaffold（`scaffold-seed.yaml`），设计区 `26..32,50..56,95..106`，A 链热点 `1,21,6`，5 步全流程（design→inverse_folding→folding→analysis→filtering）跑通。臂：`t24y` 24 条、`t60a` 57 条（全 CDR）、`t24b` 24 条（仅 CDR3）、`t20c` 20 条（CDR3 中间段）、`s60/r60` 扩量批。
- **RFantibody（`workers/rfantibody/`）**：把 36Z 转成 Chothia/HLT 骨架（`inputs/36Z-H_hlt.pdb`），跑通 rfdiffusion→proteinmpnn→rf2→reward；臂：全 CDR（`s10/s11`）、H3-only（`s12/s14`）、以及 seed 骨架 + 设计 CDR 序列的杂交臂（`seed-designs/seedadj_*`）。
- 期间向两个子会话下发了 4 份反馈（`feedback-01.md`/`feedback-02.md`），关键一次是「缩小设计区只动 CDR3」——**被实测否定**，已如实记录。

**结果证据**

- 汇总：`workers/final-aggregate.json`、`workers/boltzgen-seed/result.md`、`workers/rfantibody/result.md`。
- **159 条完成 fresh AF3+Rosetta 评分：12 条 15/15 通过，30 条 14/15，52 条 ≥13/15**（上一批同靶点 0）。
  - BoltzGen 纯生成式臂贡献 **6 条 15/15**：`bgdiff_design_03/05/10/18`、`bg60_design_04/07`（ipTM 0.80–0.85、ipSAE 0.65–0.75、sc_rmsd 1.6–3.8），结构在 `workers/boltzgen-seed/designs/*.pdb`，reward 在 `reward-0/1/3`、`reward-s60-0`、`reward-r60-0`。
  - RFantibody 的 `seedadj_*` 杂交臂 6 条 15/15（ipTM 0.83–0.87、sc_rmsd 1.7–2.3）；**它不是 RFantibody 生成链原生结果**，是 36Z 晶体骨架 + 重新设计的 CDR 序列，两个子智能体的 result.md 已分开标注。
  - 纯 RFantibody 生成链：全 CDR 臂 3 条仅 5–6/15；H3-only 臂已评 15 条里 **3×14/15、2×13/15**（卡 ipsae/pdockq2），16 条仍在 pending。
- 我逐条核对了 12 条通过候选的提交结构：均为单 model、A 链抗原在前（103 aa 完全一致）、B 链 binder 在后且序列与候选一致。

**未通过指标**

- 近通过候选几乎全部只差 `interface_hydrophobicity ≥45`（30 条 14/15 中 25 条，另 4 条差 `surface_hydrophobicity`）；越接近 cognate 的界面越偏亲水，与通过阈值形成张力。
- 缩小设计自由度（只动 CDR3 或 CDR3 中间段）反而更差：`t24b` 0/24、`t20c` 0/19，AF3 置信度整组失败。

**环境/过程问题（如实记录）**

- `assets/envs/iggm`、`assets/envs/mber` 的 `bin/python` 是断链（指向不存在的 `/home/fenyi/...`，宿主无 python3.10/3.11），本环境不可用；Germinal 本轮未尝试，BindCraft2 未再跑（上一批 0 accepted）。
- 关键技术诊断：上一批 sc_rmsd 全灭是提交了 `before_refolding/inverse_folded` 侧链置 0 的结构导致的假象，送评必须用 `intermediate_designs/` 的 diffusion 全原子产物。
- 结束时仍有 4 个 reward 进程在自然续跑（43 条 pending，会自行落盘）；所有评分都是结构筛选计算，**不是实验结合证据**。

**下一步建议**

1. 用同一 `--output`+candidates 续跑未完成的 reward，把 43 条 pending 补齐后重新统计（近通过里有 25 条只差界面疏水性）。
2. 沿 BoltzGen「36Z scaffold 全 CDR」配置继续扩量（t24y 4/24、t60a 2/57，是最稳的通过来源），并针对 `interface_hydrophobicity` 做定向筛选/重设计。
3. `seedadj_*` 6 条通过候选应作为「36Z 骨架 + 新 CDR 序列」单独一栏提交实验，与纯生成式候选分开。
4. 若要继续用纯 RFantibody 生成链，H3-only 臂（已有 3×14/15）值得优先补齐 reward 或做定向优化，而不是回到全 CDR 设计。