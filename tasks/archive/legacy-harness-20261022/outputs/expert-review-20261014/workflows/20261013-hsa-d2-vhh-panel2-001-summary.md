两个子智能体均已正常结束（无 running 状态、无遗留生成/评分进程），关键结果我已逐条独立复核。

**本批做了什么**
- 并发 2 个原生子智能体：A = 种子条件化重设计，B = de novo 生成式。全程用 `src/generate.py` / `src/tools.py` 入口，reward 用 `flock` 双槽串行（含 cgroup 内存护栏），未跑嵌套 Codex。
- 生成式工具实际状态：**IgGM 跑通**（`inverse_design`，CDRall/CDR3/narrow-CDR3/CDR1+2，送评 27 条）；**Germinal 跑通**（先修掉 4 个错误，关键根因是漏传 `af_params_dir` 导致 40/40 `IndexError`）；**RFantibody / BoltzGen / BindCraft2 / mber 本批未试**（GPU lease 长期 `waiting_gpu`，时间窗优先保已跑通的臂），已在各自 result.md 如实记录。
- 协议自证：4 条历史候选重评，与 `20261003-hsa-d2-vhh-panel50-001` **逐项完全一致**（1×15/15、3×14/15），说明评分链路无漂移。

**结果证据（本次 fresh AF3 15 项规则，32 条完整评分 + 2 条流程失败）**
- 本批新设计 15/15：`mp_hotspot_y32_s30v__mpnn-004`（ipTM 0.84、sc_rmsd 1.80、ipSAE 0.706、hyd 47.62）；`m2_m004__m004b__mpnn-004`（ipTM 0.90、sc_rmsd 1.94、ipSAE 0.815、hyd 47.83）。
- 本批新设计 14/15：`mp_hotspot_y32_s30v__mpnn-024`、`m2_m004__m004b__mpnn-027`，唯一未过项都是 `interface_hydrophobicity`。
- de novo 最好：Germinal `germ-run5-hsa-d2_nb_s378562` **12/15**，只差 `external_iptm 0.67 / external_ptm 0.77 / ipsae 0.43`。
- 明细：`workers/gen-a-seed-redesign/scored-candidates.csv`、`workers/gen-b-denovo/scored-candidates.csv`、`workers/orchestration/scored-candidates.csv`；完整报告 `workers/gen-a-seed-redesign/result.md`、`workers/gen-b-denovo/result.md`。

**未通过的指标（都如实保留）**
- 生成式臂全灭：IgGM 11 条已评分候选 **`ipSAE = 0.000` 全部**、`ipTM 0.07–0.53`、`sc_rmsd 18.7–61.4 Å`；失败在 IgGM 给出的 CDR 序列本身（同一线程流程用历史序列可复现 15/15）。
- de novo Germinal 的瓶颈同样是 AF3 界面置信度（`ipTM/pTM/PAE/ipSAE/pDockQ2`），不是 clash 或几何。
- 关键负结论：**Chai/AF2 置信度不能外推到本靶点 AF3 口径**（`s964300` AF2 iPtm 0.605 → AF3 ipTM 0.16；15/15 与 14/15 谱系全部来自"种子框架 + ≤5 位 CDR 改动"）。
- 流程失败保留：`germ-run5-hsa-d2_nb_s161138`、`ig_s15_narrowCDR3_22` 记为流程失败，不是未通过。
- 瓶颈事实：reward 单条约 5–6 分钟，GPU lease 等待可达 20–25 分钟；IgGM 的 `reward-03`（11 条）因同家族已 2/2 硬失败且时间不足被主动取消，记为未评分。

**下一步建议**
- 对两条新 15/15 用**独立 AF3 seeds 复跑**，排除单 seed 依赖（本批已有"窄最优"证据：近变体一半保折叠、一半 `ipSAE=0`）。
- 继续针对 `interface_hydrophobicity` 定向设计（CDR3 104–108 + CDR2 57），这是本靶点唯一稳定的"14/15 → 15/15"增量点。
- 若还要打生成式，给 RFantibody/BoltzGen 单独时窗并先做 AF3 early filter；Germinal 侧需压低单轨迹耗时（~18 min）、加可编号性过滤。
- 所有分数是**结构筛选证据，不是实验结合证据**。