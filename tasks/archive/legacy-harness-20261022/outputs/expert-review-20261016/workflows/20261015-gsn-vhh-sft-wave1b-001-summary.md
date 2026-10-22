Both workers are terminal, no processes left running. Everything is verified and consolidated. Final summary:

**本批结论（gsn / gelsolin D187N G2 + Nb11，两条路线并行）**

**做出来的 15/15：2 条不同序列，各自被独立复跑 3–5 次**
- `S53D/V56Q/R101A`（3 突变）：sc_rmsd 2.00、ipTM 0.88、ipSAE 0.7213、iphob 46.67、hbonds 12 → 本 run 4 次独立判定全 pass（主会话 `workers/main-verify/reward-01`、route-a 对照 `workers/route-a-anchored/reward-04`、route-b 独立复核 `workers/route-b-boost/reward-r6a`，及换姿态控制 `reward-08a/08b`）。
- `S53D/V56Q/R101A/D114E`（4 突变）：sc_rmsd 3.71、ipTM 0.83、ipSAE 0.6251（余量仅 0.025）、iphob 46.67 → 本 run 3 次独立判定全 pass（`reward-01`、`workers/route-b-boost/verify-pass-01`+`reward-r4c`、`reward-08a`）。
- 同序列换设计姿态（晶体姿态 vs 修复种子姿态）逐项同分（sc_rmsd 均 2.00），说明判定由序列决定、不依赖提交结构（`sc_rmsd` 是唯一用到设计结构的一项）。

**两条路线都真的送进了 reward（本 run 共 201 条候选、149 条正式判定：8 pass、141 fail、52 error）**
- A. 生成式 + 姿态锚定（`workers/route-a-anchored/result.md`）：IgGM 6 lane、272 样本、124 条唯一 B 链；BoltzGen 因 24 GB 租约饥饿零产出。过滤到 ≤3 突变窗口、落回锚定姿态后送评 58 条：**0 条 15/15**，其中 41 条 fail 且全部命中 `ipsae`。最有价值的发现：**生成式工具从不提案 `V56Q`**（56 位提案 Q×0），而 V56Q 是唯一能同时清掉 `iphob` 的残基；补完的 `S53D/V56X/R101A` 扫描里 `V56K`（ipSAE 0.7122）与 `V56Y`（0.6852）是 14/15，只差 iphob 1.25。
- B. 保守优化（`workers/route-b-boost/result.md`）：63 条正式判定、2 pass（复核题），0 条新 15/15。关键阴性实验：在两条 15/15 上各加一个**远端框架**突变（K64E/N84S/D88N/T90S）→ **8/8 崩**（ipTM 0.18–0.31），证明约束是**全局突变预算 ≈≤3–4**，而不是界面残基身份。

**没过的指标与机制**
- `ipsae` 是绝对瓶颈：141 条 fail 里出现 137 次（97%）。`iphob` 只在 4 条 14/15 上出现（43.75 vs 阈值 45）。
- `iphob` 算法（读 `src/biology/geometry.py` 核实）：AF3 预测复合物 relax 后的**整数比** `100×疏水界面残基/界面残基数`。`p4-R101A` = 7/15 = 46.67；`S53D/V56E/T57I/R101A`、`S53D/S55K/V56E/R101A`、`S53D/V56Y/R101A`、`S53D/V56K/R101A` = 7/16 = 43.75（多出的极性界面残基来自 114 或 107）。
- 已把 53/55/56/57/50/51/52/26/27/29/30/98/100/107/112/114 位与远端框架位的单点替换基本扫完：**除 `R101A`（唯一稳定 iphob 杠杆，40→46.67）与 `D114E`（仅 V56Q 背景可行）外全部被否**。
- 边界样本（保姿但 ipSAE 0.41–0.58，只差 `ipsae`）已列表：`S53D/V56R/R101A/S107L` 0.5790、`S53D/V56Q/R101A/S107L` 0.5528、`S53D/V56Q/R101A/T110A` 0.5039、`S53D/V56E/R101A` 0.4817、`S53D/V56K/R101A/S107T` 0.4630 等（见 `workers/main-verify/aggregate-15gate.tsv`）。

**环境问题（如实保留）**
- 14:00 UTC 起单批 6 条候选会让 AF3 子进程被 SIGKILL（容器 32 g 上限），造成 **52 条候选 error/未评分**；已实测**每批 ≤4 条可稳定完成**，并把受影响批次复制到新目录重跑（error 过的候选不会在同一 output 里重试）。
- 同宿主并发 run 抢占 8 把 GPU 锁导致长时间 `waiting_gpu`；BoltzGen 因此零产出。

**下一步建议**
- 不要再往"加突变"方向走（`iphob` 已够、姿态必崩）；唯一未证伪的方向是 **V56Q 核心只改 1 个残基**，但 53 位只剩 `D`、56 位只剩 `Q`，空间实质已穷尽。
- 要突破，得换口径：`ipsae ≥0.6` 是当前的硬瓶颈（97% 的失败因它），下一步应针对 PAE 界面置信度定向（例如利用靶 MSA 之外的策略、或多模型交叉筛选），而不是继续做序列微扰。
- 上述全部是**模型结构筛选结果，不是实验结合/功能证据**；`S53D/V56Q/R101A` 及其 +D114E 变体是本 run 唯一值得湿实验优先验证的对象。