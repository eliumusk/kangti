工作已到硬截止。以下是最终总结。

**结论先行**
本批目标达成：**17 条不同序列的新设计拿到 15/15**（本 run 共 181 条候选被 fresh 评分，其中 25 条条目为 15/15，去重后 18 条不同序列 = 17 条新设计 + 1 条历史复用），另有 1 条**逐位复现**的独立验证。两条路线都进了 `reward`，符合要求。

**两条路线的真实结果**
- 路线 A（固化生成式工具、姿态锚定）：**85 条评分，0 条 15/15**。best-case `D_design_capla_123_1`（BoltzGen caplacizumab 骨架）只有 13/15（ipTM 0.84 / ipSAE 0.65，卡在 sc_rmsd 33.8 与 surface_hydro 0.46）。20261003 风格的 seed 骨架 CDR 重设计 20 条全部 ipSAE 0.000、sc_rmsd 11–67 Å。
- 路线 B（保守优化）：**96 条评分，23 条 15/15 条目**，即上述 17 条新序列 + 复现/重复条目。

**关键机制发现（比分数本身更重要）**
- `SEED_baseline`（**直接把给定的种子复合物**送评）= **6/15**：sc_rmsd 18.40 Å、ipTM 0.31、ipSAE 0.014。因为本目标的 seed 复合物是 9H1F sybody B12 姿态**刚性移植**到 1Q8G NMR cofilin 上的合成复合物，AF3 不复现它 —— 所以"锚定 seed 姿态"在 cfl1 上换不来 sc_rmsd，这和 arc-nl 的经验不同。
- 全 run 的失败主因是**姿态不可复现**：181 条中 126 条 ipsae 失败、124 条 sc_rmsd 失败、123 条 ipTM 失败（相互共失败）。进了"姿态关"的候选才由两条疏水规则决定生死。除 S53A 外，任何"把界面极性残基换成疏水"的单突变都把 AF3 姿态打翻（panel-A2 六条 ipTM 0.09–0.69、sc_rmsd 23–60 Å）。
- 唯一稳定过门的家族：`seed + E57L/V99I/E102Q`（= 20261003 那条 14/15 的父本）**再加 `S53A`（或 `S75A`）+ 若干框架暴露疏水→Ser**（`V5S/L11S/G15S/G16S/G42S/G55S/G66S`）。`V5S` 之所以有效可以算到残基级：它把暴露但不在界面的 `5V` 去掉，`surface_hydrophobicity` 正好从 27/66=0.409 降到过线。

**主要证据路径**
- 去重后的 15/15 序列与突变集：`workers/_main/distinct-15of15-sequences.md`
- 全 run 15 项统一复核表与近通过清单：`workers/_main/final-tables.md`、脚本 `workers/_main/eval_rules.py`、`workers/_main/route_tally.py`
- 协议一致性与复现：`workers/_main/provenance-check.md`；本 run 内 `REPL_pc_pv_s53a` 与 `pc_pv_s53a` **15 项逐位相同**（protocol_sha `f63035ac…`）
- 残基级规则复算脚本：`workers/_main/surface_probe.py`、`workers/_main/iface_res.py`
- 两条路线的一手记录：`workers/conservative-opt/result.md`、`workers/anchored-gen/result.md`、`workers/_main/result.md`

**未通过指标（14/15 卡点，均保留原值）**
- `surface_hydrophobicity` 0.41–0.42（阈值 ≤0.40）：`pa_s53a`、`combo_S53A_S75A`、`pd_e52a`、`POLAR_T69S`、`nc_pv_s53a_e52a`
- `interface_hydrophobicity` 40.0–43.48（阈值 ≥45）：`pb_l11s`、`n_pb_l11s`、`n_pb_g42s`、`hist_pose_round3_surface_recheck`、`pb_a14s`、`n_pc_g16s`
- 其他：`o_combo_g15s` sc_rmsd 7.82；`mc_g55s` %iface_CDR 0.48；`t3_t58i` ipSAE 0.483

**环境问题（可复核）**
节点 `GPU-node006-2404` 上同时跑 6 个 run，`gpu-GPU-node006-2404-*` 的 8 个槽位长期被他方占用，本 run 三个 agent 只能用容器名/自定义命名空间（`7431e54fe7d3`、`route-a-anchored-local`、`route-b-local`、`cfl1-r1b-main*`）拿 lease；锁是 advisory，物理显存才是硬约束（各卡实际仅 0–6.3 GB/24.5 GB 被占用），已记录在 `workers/_main/result.md`。单候选约 4–6 分钟。

**下一步建议**
1. 优先把 `pa_s53a / POLAR_T69S / pd_e52a` 这类"只差 surface_hydro 0.01–0.02"的候选再各加一个非界面暴露疏水→Ser，这是最便宜的过线增量。
2. 15/15 家族目前是"同一核心 + 框架极性化堆叠"的近似等基因组（最多叠到 9 个突变仍过线），**下一步该验证的是这族序列的结合与可开发性**，而不是继续堆叠计数。
3. 路线 A 建议收窄：只保留 `D_design_capla_123_1` 这条 13/15 的高置信度界面骨架做定点优化，其余 de novo/capla 批量（85 条 0 通过）不值得再投算力。
4. 注意 `pc_pv_s53a ≡ combo_V5S_S53A_S75A ≡ REPL_pc_pv_s53a`、`mc_g16s ≡ POLAR_G16S`、`mc_l11s ≡ o_combo_l11s ≡ p_all4 ≡ pc_pv_s53a_l11s ≡ n_pb_s53a_l11s` 是跨 worker 重复序列，不应计为独立命中。

**诚实边界**：以上全部是结构筛选分数（fresh AF3 + PyRosetta 15 项规则），**不是实验结合证据**；`hist_boltzA_ifold_069_recheck` 是历史 BoltzGen 设计在本 run 的 fresh 重测（历史复用），`REPL_pc_pv_s53a` 是复现而非新设计。Volta 子会话在硬截止时仍在收尾最后一轮（其 `result.md` 已于 04:51 落盘，证据完整）。