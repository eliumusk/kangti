# Lane B — 保守优化 + 近通过修复（arc-nl / 8QF4 H11 纳米抗体）

生成时间 2026-10-15T15:34:34Z；口径 `frozen 15 rules of src/biology/reward.json (definition_revision germinal-af3-live-pdl1-v1); historical metrics quoted verbatim, NOT re-measured by this run`。
所有数字为 fresh AF3 + 15 条固定规则（`src/biology/reward.json`）的**模型筛选分数，不是实验结合证据**。

## 1. 做了什么

- **复用（reuse）**：从历史 `20261014-arc-nl-vhh-night-r1b-001` 的 `reward-q1/q2/q3` 历史 15/15
  候选里按 `n_failed` 升序取 388 条有结构者，复制进 `workers/route-b-conservative/reuse/<id>/design.pdb`
  并写 `reuse/provenance.json`（source_run / relpath / sha256），在本 run fresh AF3 下复测。
- **新建（new，本 run 新建设计姿态）**：
  - `seed_mpnn`：`tools.py sample --source inputs/seed-complex.pdb --positions 26-33,51-58,97-115`
    （T=0.2 与 T=0.1 各 64 条 CDR 重采样）→ 逐条 `tools.py design`，共 128 条。
  - `rep-*`（近通过修复）：以 `shortlist-conservative.json` 中 n_failed=1/2 的母本为起点，用 PyRosetta
    取真实界面残基（重原子 5 Å），单点换成 F/Y 等界面疏水残基，`tools.py design` 重建姿态，共 68 条。
- CPU 预筛（不抢 GPU）排序后送评；预筛只排序、不当评分。reward 用 `setsid nohup` 脱离 shell 起，`supervisor.py` 管理并发。

## 2. 计数（new / reuse 分开）

| category | evaluated | pass15 | pass rate |
|---|---|---|---|
| new | 112 | 63 | 56.2% |
| reuse | 150 | 85 | 56.7% |
| **合计** | **262** | **148** | **56.5%** |

- 本 run 新建设计姿态 `reward-new-0x`（第一批真实证据）：`reward-new-01` 24/38，`reward-new-02` 36/50，`reward-new-rep` 3/24
- 其中 **新建 15/15 = 63 条**（目标 ≥15 已达成）。

## 3. 失败规则直方图

- `ipsae`: 101
- `external_ptm`: 74
- `pdockq2`: 68
- `external_iptm`: 65
- `external_pae`: 63
- `external_plddt`: 43
- `sc_rmsd`: 6
- `interface_hydrophobicity`: 6

共 69 条被判 `short_circuited: stage_i`（AF3 置信度门槛未过即短路，不再计算几何/Rosetta 指标）——按真实失败计入，不算指标缺失。

## 4. 14/15 与 13/15 近通过清单（母本 → 改动 → 实测 → 阈值 → 差多少）

共 44 条恰好 1–2 条规则不过；失败规则分布：{'external_ptm': 4, 'ipsae': 31, 'sc_rmsd': 6, 'interface_hydrophobicity': 6}。
完整逐行表见 `report_table.md` 的 “Never-pass” 小节。要点：
- `ipsae` 边界（阈值 ≥0.6）：实测集中在 0.45–0.60，最接近的是 `psp-if131-P65M` 0.5944（差 0.0062）、`psp-if160-P54V` 0.582（差 0.018）、`psp-gen2b01spech1131-P54I` 0.581（差 0.0194）。
- `interface_hydrophobicity` 边界（阈值 ≥45）：`psp-if160-S52L` 与 `psp-gen2b01spech1131-P52V` 均 44.0（差 1.0），`psp-gen2b01spech1131-S28V` 42.31（差 2.69）。
- `sc_rmsd` 边界（阈值 <6.0 Å）：`psp-gen2b01spech1131-P33L` 6.92、`psp-gen2b01spech1131-P30V` 6.93、`psp-if160-P53V` 7.17。

### 边界实测分布

ipsae 0.45–0.65：{"0.45-0.475": 4, "0.475-0.5": 5, "0.5-0.525": 5, "0.525-0.55": 4, "0.55-0.575": 10, "0.575-0.6": 4, "0.6-0.625": 7, "0.625-0.65": 14, "all_scored": 259, "below_lo": 69, "above_hi": 137}（其中 all_scored 为已算 ipsae 的候选数）

interface_hydrophobicity 38–52：{"38-40": 1, "40-42": 0, "42-44": 3, "44-46": 13, "46-48": 21, "48-50": 16, "50-52": 32, "all_scored": 156, "below_lo": 0, "above_hi": 70}

## 5. 机制观察

- 历史 15/15 在本 run fresh AF3 下复现率 ≈ 59–60%（reuse）。失败多为整复合物采崩：`ipsae=0` + `pdockq2≈0` + `external_ptm≈0.6–0.7`（AF3 采样方差），并非设计性质；`sc_rmsd` 单卡失败少。
- seed CDR MPNN 重采样（本 run 新建）通过率更高（本批 69%），是本 run 最稳的新建姿态来源。
- **修复型（rep-*）通过率低的如实记录**：`reward-new-rep` 对 fail1/fail2 母本做单点界面替换（多为极性→F），实测 21 条仅 2 条过门。失败集中：`ipsae` 18、整复合物采崩（`pdockq2`+`external_*` 同时挂，stage_i 短路）8、`interface_hydrophobicity` 1。原因：母本本身已卡在 `ipsae` 0.45–0.60，单点替换既没把界面接触做够，又在部分点上打崩 AF3 置信度；只有落在最强母本 `psp-gen2b01spech1131-P112L` 上的 2 条（S30F / P57I-S30F）过门。
- **新建 seed MPNN CDR 重采样（reward-new-01/02）实测通过率 68%（60/88）**，是本 run 最稳的新建姿态来源；相比之下复测历史 15/15 只有 57%（85/150）。
- `design.pdb` 修改时间均早于对应评分产物（`candidates/<id>/prediction.pdb`）：checked=259, violations=0, unknown=3。

## 6. 证据路径

- `workers/route-b-conservative/summary.json`、`report_table.md`、`candidate-ledger.json`、`rows_flat.json`、`near_pass.json`
- 官方报告：`workers/route-b-conservative/reward-*/reward-report.json`（跑完的流）、`reward-*/metrics.json`（累积）
- 复用来源：`workers/route-b-conservative/reuse/provenance.json`；新建预筛：`newdesign/prescreened_new.json`
- 候选清单：`candidates-reuse-0*.json`、`candidates-new-0*.json`；日志：`supervisor.log`、`reward-*.out`

## 7. 未完成 / 仍在跑

- `reward-new-01`：running/incomplete，已评 38，pass15 24，剩余 `pending_candidates` 1（未 kill）。
- `reward-new-rep`：running/incomplete，已评 24，pass15 3，剩余 `pending_candidates` 37（未 kill）。
- `reward-new-03`：未开始（队列中）。
- `reward-reuse-04`：未开始（队列中）。

## 8. 下一步建议

- 继续跑完 `reward-new-03/04`（含 `rep-*` 近通过修复单点衍生），验证 `ipsae`/`interface_hydrophobicity` 边界能否过门。
- 对 `ipsae` 0.57–0.60 的复测近通过母本做“同一母本换单点”的重采样，实测摆动大，需成批试。
- `interface_hydrophobicity` 44.0 的候选只差 1.0，可在其界面上再换 1 个极性位点为 F/Y/L。
- 复用复现率提示：历史 pass15 不宜直接当结论，需本 run 复测；建议以本 run fresh 结果为准。
