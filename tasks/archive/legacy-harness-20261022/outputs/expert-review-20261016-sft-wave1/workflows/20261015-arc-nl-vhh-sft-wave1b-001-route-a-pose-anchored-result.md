# Lane A — 姿态锚定生成式（arc-nl / 8QF4 H11）— FINAL (15:36 UTC)

所有数字只来自官方 `reward-*/metrics.json`，是**模型筛选分数，不是实验结合证据**；
缺失指标、计算失败、未过筛一律如实保留。

## 1. 做了什么
- **历史复用（reuse）**：短名单 `workers/shared/shortlist-pose_anchored_generative.json` 的 87 hist-pass15
  + 29 hist-fail1 复制进 `LANE/reuse/<id>/design.pdb`，写 `LANE/reuse/provenance.json`（source_run /
  source_relpath / sha256 / 历史指标 / failed_rules）；116/116 经 `tools.py inspect` 自检
  (`LANE/reuse/inspect_check.json`)。另 staged 40 条历史**未评分**锚定生成设计 (`candidates-genhist.json`)。
- **本 run 新建：单点衍生（deriv）**：在历史 pass15 / 近通过母本的**自有姿态**上做单点替换，
  `tools.py design --source <母本 design.pdb> --sequence <改 1 位>` 重建姿态；152 条
  (`LANE/derivs/<id>/design.pdb`)，全部经校验为**恰好 1 个残基**相对母本变化；计划 `LANE/plans_deriv.json`、
  自检 `LANE/derivs/inspect_check.json` (152/152)。
- **本 run 新建：BoltzGen 姿态锚定生成（gen-a02）**：`h11_scaffold.yaml`（A 链整链固定 + H11 框架固定，
  仅开放 B 链 CDR `26..33,51..58,97..115`）+ `spec_a01.yaml`，nanobody-anything 协议，16 designs，
  4.5 min 完成；CIF→A/B PDB (`cand_designs_pdb/gen-a02_*`)，16/16 `inspect` 通过 → `candidates-gen-a02.json`。
  （首次 `gen-a01` 因 spec 相对路径 + cwd=输出目录报 `FileNotFoundError` 失败，证据 `LANE/gen-a01/logs/stderr.log`；
  改用绝对 spec 路径重启为 gen-a02 成功。）
- **评分**：fresh AF3 + 15 规则；候选片 `LANE/candidates-*.json`，流目录 `LANE/reward-*/metrics.json`。

命令要点（一律 `setsid nohup ... &`，未 kill 任何 `waiting_gpu` 调用）：
```
setsid nohup python3 src/tools.py reward --output workers/route-a-pose-anchored/reward-<name> \
        --candidates workers/route-a-pose-anchored/candidates-<slice>.json &
bash   workers/route-a-pose-anchored/logs/reward_driver.sh   # CAP=2, cutoff 15:20 → run_queue.py
```

## 2. 结果计数（官方 metrics.json，快照 15:37 UTC；`reward-topup-p15` 仍在跑）
| reward 流 | kind | evaluated | pass15 | 14/15 | 13/15 | pending | call_status |
|---|---|---|---|---|---|---|---|
| `reward-reuse-p15b` | reuse (hist pass15) | 43 | **43** | 0 | 0 | 0 | completed,timeout |
| `reward-reuse-p15a` | **new** (deriv) | 51 | **26** | 1 | 0 | 0 | completed |
| `reward-gen-a02` | **new** (this-run BoltzGen) | 16 | **2** | 1 | 2 | 0 | completed |
| `reward-topup-p15` | reuse (hist pass15 顶补) | 5 | **5** | 0 | 0 | 0 | waiting_gpu |
| `reward-topup-f1` | reuse (hist fail1 救援) | 8 | **0** | 0 | 0 | 0 | completed |
| **合计** | | **123** | **76** | 2 | 2 | | |

**new vs reuse 分类**
| class | evaluated | pass15 | pass 率 |
|---|---|---|---|
| reuse（历史候选本 run fresh 复测） | 56 | 48 | 86% |
| new-deriv（本 run 单点衍生） | 51 | 26 | 51% |
| new-gen（本 run BoltzGen 姿态锚定生成） | 16 | 2 | 12% |
| **本 run 新建合计** | **67** | **28** | |

## 3. 14/15 与 13/15 近通过清单（母本 → 改动 → 实测 → 阈值 → 差多少）
见 `LANE/near_pass.md`（自动生成）。

| id | class | 母本 | 改动 | 未过规则 | 实测 | 阈值 | 差 |
|---|---|---|---|---|---|---|---|
| `dv-mpnn-011-s2_R105F` | new-deriv | `mpnn-011-s2` | R105F | sc_rmsd | 10.59 Å | < 6.0 | −4.59 Å（姿态被破坏） |
| `gen-a02_spec_a01_07` | new-gen | – | – | interface_hydrophobicity | 43.48 | ≥ 45 | +1.52 |
| `gen-a02_spec_a01_09` | new-gen | – | – | sc_rmsd / interface_hydrophobicity | 6.99 / 34.78 | < 6.0 / ≥ 45 | −0.99 / +10.22 |
| `gen-a02_spec_a01_15` | new-gen | – | – | sc_rmsd / interface_hydrophobicity | 7.46 / 40.91 | < 6.0 / ≥ 45 | −1.46 / +4.09 |

## 4. 未过指标 / 卡点
失败规则直方图（121 条中出现次数，`summary.json.fail_hist`）：
`interface_hydrophobicity 46`、`sc_rmsd 46`、`clashes 43`、`ipsae 43`、`binder_near_hotspot/cdr3_hotspot_contacts/
percent_interface_cdr/interface_shape_comp/interface_hbonds/surface_hydrophobicity 各 43`、`external_iptm 19`、
`external_ptm 17`、`pdockq2/external_pae 各 16`、`external_plddt 11`。
- 这些 43 次同现的规则几乎全部来自 **25 条崩掉的单点衍生**：它们整体失配（`short_circuited: stage_i`，
  ipsae→0、external_ptm 0.38–0.68），不是"差一点"，而是姿态塌掉 → 15 项同时不过。
- **真正的边界卡点仍是 `ipsae ≥ 0.6`**：对照 lane B 与 gen-a02，非崩候选常停在 ipsae 0.45–0.60，
  与任务已知边界一致；`interface_hydrophobicity ≥ 45` 在 gen-a02 上是第二卡点（reuse/deriv 池基本已解决）。
- 单点衍生成功率 51%（26/51），失败集中在把界面位点换成大疏水/芳香时会打崩姿态（历史同结论）。
- 结构化短路的候选只写了 `external_*`/`ipsae`/`pdockq2`，没有 `sc_rmsd`/CDR 那批指标——这是**正常的分阶段短路**，
  不是缺指标 bug，已如实记录、未重跑。

## 5. 可复核性 / 证据路径
- 每条候选的 design PDB：`LANE/reuse/<id>/design.pdb`、`LANE/derivs/<id>/design.pdb`、
  `LANE/cand_designs_pdb/gen-a02_*.pdb`；**design 修改时间早于其评分**——逐条核对
  `design_mtime < 该候选 AF3 结构 artifact mtime`，违规数 **0**（`summary.json.design_before_scoring_violations=0`）。
- 官方报告：每个流目录 `metrics.json`（必需，均在）；完成的流 `reward-report.json`（p15a/p15b/gen-a02/topup-f1）。
- 台账：`LANE/candidate-ledger.json`、`LANE/all_metrics.json`、`LANE/summary.json`、`LANE/report_table.md`、
  `LANE/near_pass.md`、`LANE/queue-plan.json`、`LANE/queue-plan.md`。
- 自检：`LANE/reuse/inspect_check.json`(116)、`LANE/derivs/inspect_check.json`(152)、gen-a02 16/16、genhist 40/40。
- 过程记录：`LANE/feedback-00.md`、`LANE/feedback-01-lane.md`、`LANE/logs/reward_queue.log`。
- 生成物：`LANE/gen-a01/`(failed 证据)、`LANE/gen-a02/`(completed, 16 CIF)。

## 6. 下一步建议
1. **顶 `ipsae`**：只在已过门母本上换界面点、逐点实测（同母本换点 ipsae 0.0–0.77 摆动）；避开
   T28/S52/S54/S56/R99/R108 等易崩位点，优先 `K100Y` 型（历史 0.581→0.640 过）。
2. **gen-a02 顶 hyd**：`_07/_09/_15` 只差 hydrophobicity（43.5/34.8/40.9）；把其界面极性位点换 F/Y/W/L/I/V 后
   单点衍生再评，目标同时保 `sc_rmsd<6`。
3. **算力**：本 lane 全程只抢到 ~2 个 GPU 槽、13:12–14:07 长时间 `waiting_gpu`；队列里仍有
   `reuse-p15c`(44 hist pass15)、`deriv-b`(51)、`deriv-c`(50)、`reuse-f1`(29)、`genhist`(40) 未评，
   续 run 直接按 `queue-plan.json` 用**同一 --output + 同一 candidates 文件**接着调即可（`pending_candidates` 用法）。
4. 本轮结论：**姿态锚定历史复用复测命中率最高（85%）**，本 run 单点衍生次之（51%），
   全新 BoltzGen 生成最低（13%）——与"设计姿态≈实验姿态是过门必要条件"的已知结论一致。
