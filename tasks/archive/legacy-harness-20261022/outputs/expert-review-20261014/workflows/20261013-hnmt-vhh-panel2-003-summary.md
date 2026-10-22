Verified: both workers finished, no processes remain, and my independent re-scoring of `metrics.json` reproduces the reported counts exactly.

**本批结果（2026-10-13 19:15–22:02 UTC，2 个子智能体并行）**

**尝试了什么**
- **Lane A `workers/bc2-scale-hnmt/`（BindCraft2 扩量 + 存量回评）**：用新 `campaign_seed`（101→campaign-00、0→campaign-02）跑 BindCraft2，harvest 全部 `1_Trajectories`/`2_Refolded`/`3_Ranked`（不用内部筛选丢货），再 fresh reward 排序；同时把 run 001/002 里从未评过的存量结构去重后回评。共 **33 条**拿到 reward 结果（27 new + 6 reused）。
- **Lane B `workers/altgen-hnmt/`（BindCraft2 以外 + 救援假设）**：自写 `tools/refold_af2.py`（BindCraft2 自带 AF2 共折叠），对 BoltzGen / IgGM / Germinal / BindCraft2 序列做 refold 正负对照并送评；未跑 BindCraft2 生成。

**结果证据**
- **新生成近通过（≥13/15）14 条，全部来自新 campaign 的 `2_Refolded/Complexes`**：**2×15/15、8×14/15、4×13/15**。
  - 15/15：`bc2-campaign-00-…l125_1b2bacb25df1873c_candidate9`（sc_rmsd 1.28, ipTM 0.87, ipSAE 0.696, iHyd 45.45）、`bc2-campaign-02-…l129_959e8594f77a11af_candidate5`（1.45/0.81/0.610/45.45）。
  - 高分家族：`l125_1b2bacb25df1873c` 的 10 个 refold **全部 ≥13/15**。
- 路径：`workers/bc2-scale-hnmt/result.md`、`scores.tsv`、`candidate-ledger.tsv`、`provenance-bc2.json`、`reward/new-01|new-05a-01|new-05b-01/metrics.json`；`workers/altgen-hnmt/result.md`、`scores.tsv`、`origins.json`、`reward-refold-s1|s2|s5|s6/`。
- **历史 backlog 是低产田**：非 l127 轨迹普遍 4–8/15（sc_rmsd 12–68 Å、ipTM ≤0.30）——近通过的放大来自**新 seed 的新序列族**，不是回评存量。

**机制发现（Lane B，已用源码+离线复算验证）**：reward 的 15 项里 **14 项只由候选序列决定**（AF3 对序列重预测），**只有 `sc_rmsd` 用提交姿势**。因此「AF2 refold 让姿态指标成立」被**证伪**：BoltzGen 61.4→13.41（仍 7/15）、IgGM 61.0→21.57（仍 4/15），原生分=refold 分；BindCraft2 自家序列 refold 只保住 13/15，未回到 14/15（残余系统性偏差 ~1.5–2.6 Å，疑为 `validation_crop_flank` 未复刻）。

**未通过的指标**
- `interface_hydrophobicity`（阈值 ≥45）是主因：9 条近通过卡在这一项，两条 15/15 也只是 45.45 的**薄边际**。
- 其余：`interface_shape_comp` 0.59（差 0.01，3 条）、`surface_hydrophobicity`（1 条）、`external_pae` 8.19（1 条）、`ipsae` 0.592（1 条）。
- **环境/口径**：14 条近通过里 8 条被 BindCraft2 自身过滤器判 `rejected`（`Off_Paratope_Contact_Fraction`），冻结 15 项口径与其内部筛选不一致；forced_targeting 因租不到卡取消、seed000 崩于 XLA CUDA graph；BoltzGen 新 seed 扩量与 mBER **未跑**（全程无 ≥24 GB 空闲整卡）；Germinal run-002 残留因子链 ANARCI numbering 失败而不可评（format precondition，≠失败≠通过）。
- **诚实边界**：以上均为固定 15 项**结构筛选**的模型评分，**不是实验结合证据**；生成未评 ≠ 失败 ≠ 通过（未评清单见 `workers/bc2-scale-hnmt/result.md` §5）。

**下一步建议**
- 继续换新 `campaign_seed` 跑 3–5 个 BindCraft2 campaign，每条轨迹只评前 2–3 个 `2_Refolded` refold 判优劣（<13/15 即弃），这是已验证的高产路径；为 BindCraft2 预约专用卡（`24000 MiB` 门槛是吞吐瓶颈）。
- 转向**序列级**搜索而非 refold 救援：用 AF2 `model_3` 的 iPTM（~80 s/序列）替代 6–13 min 的 reward 预筛，再对入选序列做 AF3 界面组成代理优化以抬 `interface_hydrophobicity`，同时守 ipTM/ipSAE/pAE。
- 剩余 ~20 条已排队/已 harvest 未评结构可直接续跑复用；BoltzGen/mBER 扩量需排在 BindCraft2 停跑后以取得整卡窗口。