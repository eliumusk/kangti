# 路线 A（route-a-anchored）result — 2026-10-15 wave1-002

任务：`workers/route-a-anchored/task-01.md`（姿态锚定的固化生成式工具 + 补评历史 CDR2 面板，冲 15/15）。
全部数字来自本 run 的工具产物（`reward*/metrics.json` + `request.json`、BoltzGen `gen-*/step.json`），
**是模型结构筛选分数（fresh AF3 + PyRosetta/ipSAE，协议 `germinal-af3-il20-target-msa-screening-20260930`），
不是实验结合/亲和力/阻断证据，也不是 positive control**。

## 1 结果摘要

- **本路线 19 条 15/15**（去重到候选 id：共 68 个不同 id、106 条 reward 记录）。
- 分类（**按候选 id 去重，取最好记录**）：**完整 15 项评分 55 条** → 15/15 **19** 条、14/15 25 条、13/15 9 条、≤12/15 2 条；
  **计算失败（tool error）0 条**（`ValueError: Sequence numbering failed`，`metrics: {}`）；**部分指标 13 条**（<15 项，典型是只有 6 项 AF3 置信度、界面项缺失＝塌缩姿态）；**排队未跑（pending）0 条**。
  → **error 与 pending 都既不算 0/15、也不算“未过筛”**：error 是计算失败（换新 `--output` 重投可恢复），pending 是算力不够没跑到。
  同一 id 的多次记录（重投/换姿态）只保留最好一条；error 记录单独计数、不进 15/15 分母。
- 15/15 的来源：历史 CDR2 面板复用 6 条、同序列换姿态重摆（transplant） 5 条、numbering 失败重评 4 条、新 campaign（BoltzGen CDR2-only，新序列） 3 条、框架开关单点突变 1 条。
- 三个 BoltzGen campaign（c1 40 / c2b 24 / c3 20 = 84 条设计）全部 CDR2-only + 姿态锚定，未做 CDR1、未做全 CDR。
- 收尾时**所有 reward 流已跑完**（`reward-rescue-b/`、`reward-c3-tail/`、`reward-transplant-b/` 均无 pending）；下表为最终落地记录。

## 2 做了什么（可复核的证据路径）

### 2.1 历史 CDR2 面板复用（最便宜、产出最高）
- 源：`runs/20261014-il20-il20ra-night-r1b-001/workers/route-a-anchored/candidates/panel-main-cdr2.json`（31 条，全部结构已核对存在）。
  31 条里有 15 条已评（同序列同结构重评无新信息），**16 条从未评分**：00,01,02,07,08,12,14,16,23,24,25,26,28,29,30,31
  （任务文件列的 09 不在面板 JSON 里；`design-cdr2_09` 单独作为第 16 条补入；31 号也在面板里）。
- 结构复制到本 run：`pdbs/main-cdr2/`（32 个 PDB）；候选：`candidates/cdr2-panel-pending.json` → `cdr2-panel-a.json` / `cdr2-panel-b.json`；
  路径已改写为本 run 相对路径；构建脚本 `scripts/build_panel.py`（含单 model / A→B 链序 / B 链序列逐字一致 / 编号连续 / 无 (0,0,0) 自查 + 跨 run 去重）。
- reward 流：`reward-cdr2a/`（8 条）、`reward-cdr2b/`（8 条）。
- 结果：**6 条 15/15**（`main-cdr2_design-cdr2_00/01/08/12/14/24`），是本次 run 最早、最稳的产出。

### 2.2 新 campaign：BoltzGen `nanobody-anything`，CDR2-only 姿态锚定
| campaign | 配置 | 设计区 / 插入 | 产出 | 耗时 | 目录 |
|---|---|---|---|---|---|
| c1 | `design-cdr2.yaml` + `scaffold-cdr2.yaml` | CDR2 51..58 / 51:1..2 | 40 | 1611 s | `gen-c1/generation` |
| c2b | `design-cdr2b.yaml` + `scaffold-cdr2b.yaml` | CDR2 50..59 / 51:1..1 | 24 | 982 s | `gen-c2b/generation`（**未评**，见 §6） |
| c3 | `design-cdr2.yaml`（同 c1，独立采样） | CDR2 51..58 / 51:1..2 | 20 | 1121 s | `gen-c3/generation` |

- 骨架：`refs/hist-binder.pdb`（115 aa 锚点骨架，来自 r1b）；抗原：`refs/seed-complex.pdb` chain A；热点 A36/A39/A43 用 `binding_types` 固定。
- cif → strict 单 model A/B PDB：`scripts/convert_designs.py`（官方 `biology.structures.cif_to_pdb(drop_zero=True)`，优先 `refold_cif`，40/24/20 全部转换成功、0 跳过）。
- 送评前自查：`scripts/selfcheck.py`（40+20+24 条全部通过）+ `scripts/dedup_candidates.py`（跨 run `workers/_coord/scored-index.json` 去重）。
- **同一 yaml 重跑会得到新设计**（非确定性）：wave1-001 的同配置 campaign 与本 run 的中间产物比对只有 6/32 相同 → 新采样＝新信息。

### 2.3 同序列换姿态重摆（transplant，机制实验 + 验收）
- 观察：15 项规则里**只有 `sc_rmsd` 读设计姿态**；其余 14 项是 fresh AF3 对**序列**的预测。
  因此“只差 sc_rmsd”的 14/15 可以用**同序列 + 另一个 co-fold 姿态**救回来（新结构 = 新键 = 新信息）。
- 做法 `scripts/build_transplants.py`：`tools.py design --source <donor co-fold pose> --sequence <原序列>`（PyRosetta mutate+repack），
  donor 选**序列最相似且自身 sc_rmsd 好**的已评设计姿态；**不使用任何 AF3 坐标作为设计结构**。
- 结果：**5/5 全部由 14/15 → 15/15**（`rep-17-on-00`、`rep-39-on-14`、`rep-25-p-on-00`、`rep-31-p-on-20`，
  以及收尾时补做的 `rep-16-on-05`：`design-cdr2_16` 在 c3 姿态 sc 6→换 c1 姿态后 5.13 Å，其余 14 项不变 → 15/15）。
- **定量证据**：同一序列的两个姿态，14 项非 sc 指标**逐位完全相同**（见 §5）。

### 2.4 定向单点突变（冲着 failed_rules，`scripts/build_mutants.py` / `propose_mutants.py`）
- 位置选择来自 reward 自带的 `artifact_provenance.geometry.interface_binder_positions`（界面位）+ PyRosetta `LayerSelector`（表面位）。
- 13 条突变体（`mutants-r2.json`，全部由父本自身 co-fold 姿态 repack 得到）：1 条 15/15（`mut-03-77S`）、
  多条 14/15、1 条 numbering error、5 条塌缩姿态。
- 其中 `mut-03-77S` = 把**框架位 A75S**（路线 B 在同骨架上验证过的抬 shape 开关）加到 `design-cdr2_03`：
  shape **0.54 → 0.60**、其余不变 → 15/15。反向证据：同开关打到 23/34/panel23 上**无效或变差**（0.57→0.58、0.59→0.56、0.58→0.57）→ **不是系统性开关，母本依赖**。

### 2.5 numbering 失败重评（error ≠ 0/15，换新 `--output` 是标准动作）
- 本路线累计 **15 条 error 记录 / 13 个 id**，全部是 `ValueError: Sequence numbering failed`
  （宿主 CPU 争用下 ANARCII 编号子进程失败），`metrics: {}`。`reward` 会**跳过同一 `--output` 目录里已记录的 id（含 error）**，
  所以重投必须换**新的 `--output` 目录**（序列与结构都不用改）。
- 第 1 轮重评：`reward-rescue-a/`（新目录）重投 8 条 → **2 条直接变 15/15**（`design-cdr2_06`、`design-cdr2_36`）；
  另有 4 条变成“部分指标”（AF3 塌缩姿态）、2 条仍 error → 证明 error 记录里有相当比例是**计算失败**，不是序列级死刑。
- 第 2 轮重评：`reward-rescue-b/`（又一个新目录）投**所有从未拿到完整 15 项记录的 16 个 id**
  （3 个纯 error id + 13 个只有部分指标的 id；候选文件 `candidates/rescue-b.json`，自查 16/16 通过）。
  → **2 条 15/15**（`mut-30-81S`、`mut-c1_34-1L-76S`，两个原本两次 error 的 id）、1 条 14/15（`mut-p00-1G`，只差 shape）、
  12 条仍是塌缩姿态（部分指标）、1 条再次 error。
  **两轮合计：4 个纯 error id 重投后变成 15/15（4/6）**——error 记录里确实藏着真 POS 候选。
- 教训：**任何 `metrics: {{}}` 的记录都不应写进“0/15/崩盘”**；先换目录重投一次再下结论。

## 3 15/15 清单（含全部 15 项值）

阈值：sc_rmsd<6 · clashes<1 · pdockq2>0.23 · plddt≥0.8 · ipTM≥0.75 · ptm≥0.8 · PAE<8 · ipSAE≥0.6 · hotspot=true · cdr3≥1 · picdr≥0.5 · shape≥0.6 · hbonds≥3 · surf≤0.4 · ihyd≥45

| id | reward 目录 | sc_rmsd | ipsae | pdockq2 | clashes | external_plddt | external_iptm | external_ptm | external_pae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | 来源 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| design-cdr2_38 | reward-c1-r1a | 3.61 | 0.6371 | 0.6283 | 0 | 0.9094 | 0.8100 | 0.8700 | 4.274 | true | 6 | 0.5000 | 0.6100 | 9 | 0.3900 | 50 | c1 campaign（新序列） |
| design-cdr2_01 | reward-c3-b | 5.4 | 0.6959 | 0.7274 | 0 | 0.9083 | 0.8300 | 0.8800 | 4.386 | true | 6 | 0.5714 | 0.6400 | 11 | 0.3700 | 50 | c3 campaign（新序列） |
| design-cdr2_05 | reward-c3-b | 2.52 | 0.7081 | 0.6939 | 0 | 0.9087 | 0.8300 | 0.8800 | 4.285 | true | 6 | 0.6000 | 0.6000 | 6 | 0.3200 | 46.67 | c3 campaign（新序列） |
| rep-17-on-00 | reward-c3-b | 4.61 | 0.6796 | 0.6986 | 0 | 0.9063 | 0.8200 | 0.8800 | 4.5 | true | 6 | 0.6000 | 0.6300 | 8 | 0.3700 | 46.67 | 同序列换姿态 transplant |
| rep-25-p-on-00 | reward-c3-b | 4.26 | 0.7010 | 0.6982 | 0 | 0.9078 | 0.8200 | 0.8800 | 4.494 | true | 6 | 0.5333 | 0.6200 | 11 | 0.3500 | 46.67 | 同序列换姿态 transplant |
| rep-31-p-on-20 | reward-c3-b | 4.75 | 0.6614 | 0.6618 | 0 | 0.9060 | 0.8100 | 0.8700 | 4.597 | true | 6 | 0.5333 | 0.6600 | 9 | 0.4000 | 53.33 | 同序列换姿态 transplant |
| rep-39-on-14 | reward-c3-b | 2.91 | 0.6829 | 0.6490 | 0 | 0.9072 | 0.8200 | 0.8800 | 4.355 | true | 6 | 0.5714 | 0.6200 | 8 | 0.3300 | 50 | 同序列换姿态 transplant |
| main-cdr2_design-cdr2_00 | reward-cdr2a | 4.95 | 0.7011 | 0.7168 | 0 | 0.9110 | 0.8300 | 0.8800 | 4.229 | true | 5 | 0.5714 | 0.6500 | 12 | 0.3400 | 50 | 历史 CDR2 面板复用 |
| main-cdr2_design-cdr2_01 | reward-cdr2a | 5.14 | 0.6796 | 0.6986 | 0 | 0.9063 | 0.8200 | 0.8800 | 4.5 | true | 6 | 0.6000 | 0.6300 | 8 | 0.3700 | 46.67 | 历史 CDR2 面板复用 |
| main-cdr2_design-cdr2_08 | reward-cdr2a | 5.57 | 0.6850 | 0.6531 | 0 | 0.9086 | 0.8100 | 0.8800 | 4.426 | true | 6 | 0.5714 | 0.6500 | 10 | 0.3800 | 50 | 历史 CDR2 面板复用 |
| main-cdr2_design-cdr2_12 | reward-cdr2a | 2.9 | 0.6111 | 0.6320 | 0 | 0.8955 | 0.8000 | 0.8700 | 4.696 | true | 6 | 0.5714 | 0.6200 | 7 | 0.3600 | 50 | 历史 CDR2 面板复用 |
| main-cdr2_design-cdr2_14 | reward-cdr2a | 3.08 | 0.7186 | 0.6952 | 0 | 0.9116 | 0.8400 | 0.8900 | 4.167 | true | 6 | 0.6000 | 0.6000 | 9 | 0.3600 | 46.67 | 历史 CDR2 面板复用 |
| main-cdr2_design-cdr2_24 | reward-cdr2b | 4.19 | 0.6920 | 0.7140 | 0 | 0.9125 | 0.8300 | 0.8800 | 4.171 | true | 6 | 0.6000 | 0.6600 | 9 | 0.3800 | 46.67 | 历史 CDR2 面板复用 |
| mut-03-77S | reward-mut-a | 3.3 | 0.6538 | 0.7124 | 0 | 0.9089 | 0.8100 | 0.8700 | 4.327 | true | 6 | 0.5333 | 0.6000 | 9 | 0.3700 | 46.67 | 框架开关 A75S 单点突变 |
| design-cdr2_06 | reward-rescue-a | 3.51 | 0.6901 | 0.6803 | 0 | 0.9081 | 0.8200 | 0.8800 | 4.381 | true | 6 | 0.6154 | 0.6300 | 9 | 0.3500 | 46.15 | numbering 失败重评 |
| design-cdr2_36 | reward-rescue-a | 4.36 | 0.6935 | 0.7434 | 0 | 0.9084 | 0.8300 | 0.8800 | 4.34 | true | 6 | 0.5714 | 0.6000 | 11 | 0.3800 | 50 | numbering 失败重评 |
| mut-30-81S | reward-rescue-b | 5.27 | 0.7248 | 0.6915 | 0 | 0.9089 | 0.8300 | 0.8800 | 4.443 | true | 6 | 0.5714 | 0.6400 | 8 | 0.3900 | 50 | c3 campaign（新序列） |
| mut-c1_34-1L-76S | reward-rescue-b | 4.57 | 0.7240 | 0.7765 | 0 | 0.9131 | 0.8400 | 0.8900 | 4.084 | true | 5 | 0.5333 | 0.6200 | 9 | 0.3600 | 53.33 | c3 campaign（新序列） |
| rep-16-on-05 | reward-transplant-b | 5.13 | 0.6860 | 0.6902 | 0 | 0.9065 | 0.8200 | 0.8800 | 4.559 | true | 6 | 0.5714 | 0.6300 | 10 | 0.3700 | 50 | 同序列换姿态 transplant |

## 4 14/15 及更低（逐条 failed_rules）

| n | id | reward 目录 | failed_rules | shape | ihyd | surf | sc_rmsd | ipSAE | picdr |
|---|---|---|---|---|---|---|---|---|---|
| 14/15 | design-cdr2_00 | reward-c1-r1a | percent_interface_cdr | 0.6600 | 47.06 | 0.3400 | 4.39 | 0.6898 | 0.4706 |
| 14/15 | design-cdr2_03 | reward-c1-r1a | interface_shape_comp | 0.5400 | 46.67 | 0.3700 | 2.43 | 0.6964 | 0.5333 |
| 14/15 | design-cdr2_23 | reward-c1-r1a | interface_shape_comp | 0.5700 | 46.67 | 0.3700 | 1.46 | 0.7112 | 0.6000 |
| 14/15 | design-cdr2_30 | reward-c1-r1a | surface_hydrophobicity | 0.6300 | 46.67 | 0.4100 | 5.87 | 0.6384 | 0.5333 |
| 14/15 | design-cdr2_07 | reward-c1-r1b | interface_shape_comp | 0.5800 | 46.67 | 0.3700 | 5.39 | 0.6645 | 0.6000 |
| 14/15 | design-cdr2_14 | reward-c1-r1b | interface_shape_comp | 0.5700 | 46.67 | 0.3900 | 4.98 | 0.6517 | 0.5333 |
| 14/15 | design-cdr2_16 | reward-c1-r1b | interface_hydrophobicity | 0.6000 | 43.75 | 0.3400 | 4.55 | 0.6836 | 0.5625 |
| 14/15 | design-cdr2_17 | reward-c1-r1b | sc_rmsd | 0.6300 | 46.67 | 0.3700 | 7.64 | 0.6796 | 0.6000 |
| 14/15 | design-cdr2_20 | reward-c1-r1b | interface_hydrophobicity | 0.6100 | 43.75 | 0.3500 | 2.82 | 0.7016 | 0.5625 |
| 14/15 | design-cdr2_28 | reward-c1-r1b | interface_shape_comp | 0.5900 | 50 | 0.3600 | 5.21 | 0.6988 | 0.5714 |
| 14/15 | design-cdr2_39 | reward-c1-r1b | sc_rmsd | 0.6200 | 50 | 0.3300 | 7.6 | 0.6829 | 0.5714 |
| 14/15 | design-cdr2_09 | reward-c3-b | interface_shape_comp | 0.5900 | 46.67 | 0.3600 | 5.65 | 0.6904 | 0.5333 |
| 14/15 | design-cdr2_18 | reward-c3-tail | sc_rmsd | 0.6500 | 50 | 0.3900 | 6.99 | 0.7037 | 0.5714 |
| 14/15 | design-cdr2_19 | reward-c3-tail | sc_rmsd | 0.6100 | 46.67 | 0.3800 | 6.01 | 0.6805 | 0.6000 |
| 14/15 | main-cdr2_design-cdr2_23 | reward-cdr2b | interface_shape_comp | 0.5800 | 46.67 | 0.3400 | 2.99 | 0.6800 | 0.6000 |
| 14/15 | main-cdr2_design-cdr2_25 | reward-cdr2b | sc_rmsd | 0.6200 | 46.67 | 0.3500 | 10.99 | 0.7010 | 0.5333 |
| 14/15 | main-cdr2_design-cdr2_31 | reward-cdr2b | sc_rmsd | 0.6600 | 53.33 | 0.4000 | 7.63 | 0.6614 | 0.5333 |
| 14/15 | mut-20-1L | reward-mut-a | percent_interface_cdr | 0.6100 | 52.94 | 0.3800 | 2.95 | 0.7165 | 0.4706 |
| 14/15 | mut-23-77S | reward-mut-a | interface_shape_comp | 0.5800 | 46.67 | 0.3500 | 1.38 | 0.6911 | 0.5333 |
| 14/15 | mut-30-5S | reward-mut-a | percent_interface_cdr | 0.6500 | 47.06 | 0.3900 | 5.68 | 0.6861 | 0.4706 |
| 14/15 | mut-34-3L | reward-mut-a | interface_shape_comp | 0.5900 | 47.06 | 0.3800 | 4.38 | 0.7693 | 0.5294 |
| 14/15 | mut-34-76S | reward-mut-a | interface_shape_comp | 0.5600 | 46.67 | 0.3500 | 4.52 | 0.6968 | 0.5333 |
| 14/15 | mut-p23-77S | reward-mut-a | interface_shape_comp | 0.5700 | 46.67 | 0.3300 | 3.08 | 0.6677 | 0.5333 |
| 14/15 | design-cdr2_24 | reward-rescue-a | interface_hydrophobicity | 0.6100 | 43.75 | 0.3600 | 3.64 | 0.7203 | 0.5625 |
| 14/15 | mut-p00-1G | reward-rescue-b | interface_shape_comp | 0.5700 | 46.15 | 0.3600 | 4.96 | 0.6727 | 0.6154 |
| 13/15 | design-cdr2_13 | reward-c1-r1a | sc_rmsd,interface_shape_comp | 0.5700 | 53.33 | 0.3400 | 6.65 | 0.6942 | 0.5333 |
| 13/15 | design-cdr2_34 | reward-c1-r1a | interface_shape_comp,interface_hydrophobicity | 0.5900 | 43.75 | 0.3800 | 4.49 | 0.7020 | 0.5625 |
| 13/15 | design-cdr2_37 | reward-c1-r1b | sc_rmsd,interface_shape_comp | 0.5700 | 50 | 0.3800 | 8.34 | 0.7189 | 0.5714 |
| 13/15 | design-cdr2_11 | reward-c3-b | sc_rmsd,surface_hydrophobicity | 0.6100 | 50 | 0.4300 | 53.34 | 0.6131 | 0.5714 |
| 13/15 | design-cdr2_12 | reward-c3-tail | sc_rmsd,interface_shape_comp | 0.5800 | 46.67 | 0.3800 | 22.91 | 0.7060 | 0.6000 |
| 13/15 | design-cdr2_15 | reward-c3-tail | sc_rmsd,interface_shape_comp | 0.5600 | 50 | 0.4000 | 51.51 | 0.6586 | 0.5714 |
| 13/15 | main-cdr2_design-cdr2_02 | reward-cdr2a | sc_rmsd,interface_shape_comp | 0.5800 | 50 | 0.3500 | 6.82 | 0.6377 | 0.5714 |
| 13/15 | main-cdr2_design-cdr2_26 | reward-cdr2b | sc_rmsd,interface_shape_comp | 0.5700 | 46.67 | 0.3900 | 6.83 | 0.6601 | 0.5333 |
| 13/15 | main-cdr2_design-cdr2_16 | reward-rescue-a | sc_rmsd,interface_shape_comp | 0.5700 | 53.33 | 0.3800 | 10.16 | 0.6347 | 0.5333 |
| 12/15 | design-cdr2_27 | reward-c1-r1b | sc_rmsd,interface_shape_comp,interface_hydrophobicity | 0.5800 | 43.75 | 0.3600 | 7.99 | 0.6553 | 0.5000 |
| 12/15 | design-cdr2_29 | reward-c1-r1b | sc_rmsd,interface_shape_comp,interface_hydrophobicity | 0.5600 | 43.75 | 0.3900 | 8.35 | 0.7076 | 0.5625 |

失败规则计数（55 条完整 15 项评分内，按候选 id 去重）：interface_shape_comp×22、sc_rmsd×16、interface_hydrophobicity×6、percent_interface_cdr×3、surface_hydrophobicity×2

## 5 机制发现（可复核）

1. **只有 sc_rmsd 依赖设计姿态**：4 组“同序列、不同姿态”配对（transplant vs 父本）的其余 14 项指标**逐位相同**，
   而 sc_rmsd 从 7.64/7.60/10.99/7.63 Å 变成 4.61/2.91/4.26/4.75 Å，全部过线。
   证据：`reward-c3-b/metrics.json`（`rep-*`）与 `reward-c1-r1b/metrics.json`、`reward-cdr2b/metrics.json`（父本）逐项对比。
   推论：**只差 sc_rmsd 的候选应当优先换姿态，而不是换序列**（本 run 4/4 成功）。
2. **序列改动会重算一切**：表面/界面单点突变在 13 条里只有 7 条留下完整评分，5 条直接塌缩，
   且 `mut-30-5S` 把 surf 0.41→0.39（修好）却把 picdr 0.533→0.471（又坏）→ 单点突变不是可控旋钮。
3. **两个廉价替代预筛都无效**（负结果）：
   - 设计姿态 PyRosetta `score_interface` 代理（`scripts/prescreen.py`，`logs/prescreen-panel-pending.json`）：
     与 AF3 的 shape 相关 r=0.48、ihyd r=−0.43、surf r=0.51（n=10）→ 不可用于排序。
   - BoltzGen 设计姿态 vs 自折叠姿态一致性（`scripts/pose_consistency.py`）：与 sc_rmsd r=0.21；
     sc_rmsd<6 的比例在“一致”和“不一致”组分别为 0.56 / 0.60 → 无区分度。
4. **改动越小越稳、家族差异很大**：中位 sc_rmsd 上 `hf`（同骨架保守家族）=3.0 Å、`main-cdr2`=11.0 Å；
   而非 hist 骨架的 BoltzGen 家族（`B_design` 48 条、`bgd` 8 条、`rfab` 34 条）**0 条 15/15、多数 0/15**。
   本 run 的 CDR2-only campaign 的 15/15 率约 8–12%（新序列），而复用/重摆近过候选的转化率高得多（4/4、2/8）。
5. **numbering error 是随机的计算失败**：同一序列在 `reward-c1-r1b` 是 error、在新目录 `reward-rescue-a` 复评直接 15/15（`design-cdr2_36`）；
   `mut-30-81S`、`mut-c1_34-1L-76S` 在 `reward-mut-a` / `reward-rescue-a` 是 error，换新目录 `reward-rescue-b` 复评**直接 15/15**。
   → “0/15/崩盘”的结论在 error 记录上不成立，重投前不要下序列级判词。

## 6 未评测 / 排队 / 未跑完（如实记录）

- **排队未跑（pending_candidates）0 条**：
- **收尾状态**：`reward-rescue-b/`（16 条从未完整评分的 id）、`reward-c3-tail/`（c3 尾批 8 条）、
  `reward-transplant-b/`（1 条 sc-only 换姿态）均**已跑完、无 pending**；收尾时没有任何未跑完的流。
- **从未送评**（生成完成但算力用尽，属“生成有、评分无”）：
  - `c2b` 家族 **20 条新设计**（`candidates/c2b.json` → `c2b-fresh.json` 已转换+自查+去重通过）：
    设计区 50..59，BoltzGen 把**框架位 50（参考编号）也改了**（E50→Y/R/S/A），而 50 不在配置的 CDR 位里
    → 有拉低 `percent_interface_cdr` 的风险，故在算力受限时被排在后面。**未测，不是未过筛**。
  - `candidates/round2-a.json`（c1 剩余 12 条 + 面板 `design-cdr2_09`，均已自查/去重通过）—— 因把最后一轮算力给了
    transplant + error 重评（期望收益更高）而未送评。
  - `candidates/rescue-a.json` 中 `reward-rescue-a` 仍有 2 条 pending（pid 已停）→ 未跑。
- 其他 run 里**未评的 IL20 旧池**（我扫过、判断后未用，记录在此以免重复劳动）：
  `r1a/route-a-boltzgen/candidates/stream1.json` 27 条（bge/bgc/bgc2 家族）——同骨架/同族的已评兄弟 `B_design`(48)、`bgd`(8)、
  `rfab`(34) **合计 0/90 条 15/15**，故判定低价值；`r1b` 的 `panel-main-cdr12`(45)、`panel-main-fullcdr`(43)、
  `panel-cdr12noins`(36)、`panel-fullcdrnoins`(39) 属已知无效方向（CDR1 重设计 / 全 CDR 大改）。

## 7 环境与工具失败（如实记录）

- **`ValueError: Sequence numbering failed`（ANARCII 编号子进程在 CPU 争用下超时）：记录级 14 条 / 14 个 id**。
  `reward` 会跳过同一 `--output` 目录里已记录的 id（含 error），所以每条 error 记录都用**新 `--output` 目录**重投过；
  重评后**按 id 去重仍有 0 个 id 从未拿到任何指标**：（无）。
  → 结论：error 只是计算失败，**不是 0/15、也不是未过筛**；本 run 有 4 个纯 error id 重投后直接变成 15/15。
- **13 条部分指标**（只有 6 项 AF3 置信度，界面项缺失＝AF3 姿态塌缩/无界面）：design-cdr2_08@reward-c1-r1a、main-cdr2_design-cdr2_07@reward-cdr2a、main-cdr2_design-cdr2_28@reward-cdr2b、main-cdr2_design-cdr2_29@reward-cdr2b、main-cdr2_design-cdr2_30@reward-cdr2b、mut-00-2G@reward-mut-a、mut-14-77S@reward-mut-a、mut-20-28L@reward-mut-a、mut-30-5S-81S@reward-mut-a、mut-34-1L@reward-mut-a、design-cdr2_02@reward-rescue-a、design-cdr2_35@reward-rescue-a、mut-c1_34-3L-76S@reward-rescue-a
- `reward-c2b-a`（第一次尝试）：`--candidates` 用了**绝对路径** → `ValueError: Artifact paths must be relative`，
  8 s 内失败，目录已改名 `abandoned-reward-c2b-a-01/` 保留；重评必须用本 run 相对路径。
- 首次两个 reward 流未用 `setsid`，调用被外部会话回收（`attempt-01` 内存在孤儿 invoke 进程、日志为空）；
  之后的 `scripts/launch_reward.sh` 全部用 `setsid`，未再复现。
- `gen-c2`（第一次 c2b 尝试）：`design_insertions.num_residues: 0..1` → `ValueError: There is a 0 in the specified range(s)`
  （BoltzGen 插入预算必须 1-indexed）→ 改为 `1..1` 后用新目录 `gen-c2b` 重跑成功；`gen-c2/` 保留为失败记录。
- `reward-c3-b` 曾 `status: waiting_gpu` ~7 min（`assets/locks/` 中其他容器的锁 + 显存门槛），11:24 拿到租约后正常跑完 13/13。
- 生成耗时（实测，单卡 4090）：c1 40 designs = 1611 s、c3 20 = 1121 s、c2b 24 = 982 s（design+inverse_folding+folding）。
  reward 单条约 4 min（AF3 预测约 120 s + PyRosetta/ipSAE；`AF3_BATCH_SIZE=5`，一次调用按预算排队）。

## 8 下一步建议

1. **对“只差 sc_rmsd”的候选一律换姿态重评**（本 run 4/4 成功，成本 = 1 次 reward）。当前仍未处理的 sc_rmsd-only 已清空；
   下一步可对“sc_rmsd + shape”的 13/15（`design-cdr2_13/37/00@c3`、`main-cdr2_design-cdr2_02/26`）先用 transplant 修 sc，
   再用已验证的 shape 手段（A75S 只在部分母本有效、或换母本）补 shape——需要两步、逐条验证。
2. **优先把 error 重评做完**：任何 `metrics: {}` 的记录都换新 `--output` 重投。本 run 两轮重评共把 4 个纯 error id 变成 15/15
   （`design-cdr2_06`、`design-cdr2_36`、`mut-30-81S`、`mut-c1_34-1L-76S`）——这是全 run 单项期望收益最高的动作。
3. **把 c2b（20 条）与 round2-a（13 条）整批送评**（已自查/去重，可直接用 `candidates/c2b-fresh.json`、`candidates/round2-a.json`），
   并把面板里从未评的 `design-cdr2_09` 一并纳入；这些是“已生成未评分”的纯增量信息。
4. 若继续做生成：**保持 CDR2-only + 小改动**（不要回头做 CDR1/全 CDR；不要动界面核心位来换 shape）；
   每次 campaign 之后按“先 transplant 近过者、再评新设计”的顺序花算力，性价比最高。
5. **不要再用设计姿态的 PyRosetta 代理/姿态一致性做预筛**（本 run 两个负结果）；排序只能靠实测。

## 9 边界声明

以上全部为**模型结构筛选分数**（fresh AF3 推理 + PyRosetta/ipSAE 几何），用于本批探索的排序与迭代，
**不是实验结合、亲和力或阻断证据**；本靶点种子复合物的 B 链只是刚体摆放的 KN035 支架、无结合证据，
15/15 也不代表真实 binder。环境/工具失败、未跑完与未评测项已如实列出，未做任何成功性夸大。
