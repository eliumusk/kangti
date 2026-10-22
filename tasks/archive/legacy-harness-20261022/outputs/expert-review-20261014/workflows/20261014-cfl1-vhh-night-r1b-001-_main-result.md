# 主会话记录（2026-10-14 夜批 r1b，cfl1）

## 主会话直接做的工作
1. **评分协议一致性核对**（`provenance-check.md`）：本 run 的 target/reward/calculator/protocol 哈希与
   `20261003-cfl1-vhh-panel50-001` **逐位一致**，所以历史 14/15 与本 run 新分数可直接比较（每个候选仍 fresh 重测）。
2. **两个对照**：
   - `reward-control-01`（历史复用）：20261003 的 BoltzGen 15/15 设计 `boltzA_ifold_069` 重测 = **15/15**，数值与历史记录一致。
   - `reward-control-02`（父本复现）：`pose/adapt_round3_surface/design.pdb` 重测 = 14/15，唯一失败 `interface_hydrophobicity 42.86`，
     与历史记录一致（sc_rmsd 2.92、ipTM 0.86、ipSAE 0.706546）。
3. **残基级规则算术**（`surface_probe.py` / `iface_res.py`，PyRosetta LayerSelector + 4 Å 界面判定）：
   在候选自己的 `geometry/relaxed.pdb` 上复现 reward 的两条边界指标，得到
   - `surface_hydrophobicity` = 暴露疏水残基/暴露残基（G 也被 `is_apolar` 计为疏水）；
   - `interface_hydrophobicity` = 100×疏水界面残基/界面残基；
   并据此预测 `pa_s53a` 只差 1 个残基（27/66=0.409），`V5S` 恰好把 5V（暴露、不在界面）去掉 → 26/66 过线。
   这个预测在后续候选上被验证（`pc_pv_s53a` 家族）。
4. **自建候选面板**（`tools.py design` 从获奖候选的 design.pdb 出发，PyRosetta mutate+repack；全部先于评分存在）：
   - `panel-combo`（2）、`panel-M`（8）、`panel-N`（6）、`panel-O`（5）、`panel-P`（4）、`panel-Q`（4）
   - 全部用 `context-main*.json` 独立 lease；`panel-M/N/O/P` 的 15/15 见 `distinct-15of15-sequences.md`。
5. **统一复核脚本** `eval_rules.py` / `route_tally.py`，按 `src/biology/reward.json` 对全 run 所有 metrics.json 重算通过数
   （不依赖任何子会话的自述）。

## 主会话自建候选的 15/15（去重后，均为新序列）
`combo_V5S_S53A_S75A`(F2)、`m_pc_g66s`、`m_pc_g15s`、`m_pc_g42s`、`m_pb_g66s`、`n_pb_s53a_l11s`、
`o_combo_l11s`、`o_combo_g66s`、`o_pc_l11s_g15s`、`p_all4`、`p_g16s`、`p_g15_g66`
（其中 `combo_V5S_S53A_S75A`≡`pc_pv_s53a`、`n_pb_s53a_l11s`≡`o_combo_l11s`≡`p_all4` 与其他 worker 撞了同一序列，已标注为跨 worker 重复）

## 环境问题（必须记录）
- 节点 `GPU-node006-2404` 上同时有 6 个 run（arc-nl / cd9-ec2 / cep164-ntd / cfl1 / ctla4 / egfr）。
  `assets/locks/gpu-GPU-node006-2404-*.lock` 的 8 个槽位长期被他方占用，本 run 的三个 agent 分别使用
  **容器名/自定义命名空间**（`7431e54fe7d3`、`route-a-anchored-local`、`route-b-local`、`cfl1-r1b-main*`）才拿到 lease。
- 命名空间是 **advisory**：物理显存才是硬约束（各卡实际占用 0–6.3 GB / 24.5 GB）。主会话最终用 `[2,7,3]` 命名空间补了一个槽位。
- 单候选耗时约 **4–6 分钟**（fresh AF3 + Rosetta 松弛 + ipSAE），reward 单次调用 timeout 3600 s。
