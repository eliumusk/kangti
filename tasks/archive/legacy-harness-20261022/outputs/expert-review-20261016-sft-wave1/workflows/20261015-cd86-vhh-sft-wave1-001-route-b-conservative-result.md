# 路线 B（保守优化）结果 — CD86 VHH，把 near-pass 顶过 ipSAE 线

**结论：本路线做出 3 条官方 15/15 候选**（`rb-s31r`（`reward-1/`）, `r1-p103LW`（`reward-2/`）, `r1-p102DY-retry`（`reward-4/`）），
三条机制独立（CDR1 的 `S31R`、CDR3 的 `L103W`、CDR3 的 `D102Y`），完整 15 项判定见下方官方报告。
家庭作业式的单点扫描（213 条序列）显示：**ipSAE 在本协议下是 binder 序列的纯函数**，改骨架/姿态无效；且界面是"针尖状"的——
绝大多数单位点替换会掉分，两个良性单点**不叠加**。

> 所有数值都是结构筛选计算结果（fresh AF3 推理 + PyRosetta 几何），**不是实验结合、亲和力或功能证据**。

---

## 1. 官方 reward 记录（唯一权威判定）

`reward-1/reward-report.json` — passed 1/1, complete_batch=True

| id | status | failed_rules | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rb-s31r | pass | - | 5.04 (P) | 0 (P) | 0.7475 (P) | 0.9269 (P) | 0.83 (P) | 0.86 (P) | 4.0812 (P) | 0.6572 (P) | True (P) | 7 (P) | 1.0 (P) | 0.62 (P) | 5.0 (P) | 0.33 (P) | 50.0 (P) |

P=pass, F=fail, ne=not_evaluated (geometry short-circuited), na=unavailable

`reward-2/reward-report.json` — passed 1/5, complete_batch=False

| id | status | failed_rules | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1-p103LW | pass | - | 4.65 (P) | 0 (P) | 0.7414 (P) | 0.9239 (P) | 0.82 (P) | 0.86 (P) | 4.5453 (P) | 0.6033 (P) | True (P) | 6 (P) | 1.0 (P) | 0.7 (P) | 6.0 (P) | 0.37 (P) | 50.0 (P) |
| r1-p102DY | incomplete | - | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) | None (na) |
| r1-p99ST | fail | ipsae | None (ne) | None (ne) | 0.6496 (P) | 0.9151 (P) | 0.79 (P) | 0.84 (P) | 4.7826 (P) | 0.5895 (F) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) |
| r1-p108LM | fail | ipsae | None (ne) | None (ne) | 0.6471 (P) | 0.9173 (P) | 0.79 (P) | 0.83 (P) | 4.7161 (P) | 0.5654 (F) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) |
| r2-S31RL103W | fail | ipsae | None (ne) | None (ne) | 0.7351 (P) | 0.9226 (P) | 0.81 (P) | 0.85 (P) | 4.4453 (P) | 0.5991 (F) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) | None (ne) |

P=pass, F=fail, ne=not_evaluated (geometry short-circuited), na=unavailable

*reward-3: reward-report.json 尚未落盘。*

`reward-4/reward-report.json` — passed 1/1, complete_batch=True

| id | status | failed_rules | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1-p102DY-retry | pass | - | 5.43 (P) | 0 (P) | 0.705 (P) | 0.9159 (P) | 0.81 (P) | 0.85 (P) | 4.6291 (P) | 0.603 (P) | True (P) | 8 (P) | 1.0 (P) | 0.66 (P) | 7.0 (P) | 0.35 (P) | 64.29 (P) |

P=pass, F=fail, ne=not_evaluated (geometry short-circuited), na=unavailable


### 三条 15/15 的完整数值（官方）

**`rb-s31r` = 012 + S31R**（`reward-1/`，序列见 `candidates-reward-1.json`，设计结构
`designs-final/rb-s31r/design.pdb`，由 `tools.py design` 在 012 锚定姿态上 mutate+repack 得到，`design.design.json` 记录 `mutations:["S31R"]`、method `PyRosetta mutate_residue, 6A repack`）：

| 规则 | 阈值 | 数值 | 判定 |
|---|---|---|---|
| sc_rmsd | < 6.0 | 5.04 | pass |
| clashes | < 1 | 0 | pass |
| pdockq2 | > 0.23 | 0.7475 | pass |
| external_plddt | ≥ 0.8 | 0.9269 | pass |
| external_iptm | ≥ 0.75 | 0.83 | pass |
| external_ptm | ≥ 0.8 | 0.86 | pass |
| external_pae | < 8 | 4.0812 | pass |
| ipsae | ≥ 0.6 | 0.6572 | pass |
| binder_near_hotspot | == True | True | pass |
| cdr3_hotspot_contacts | ≥ 1 | 7 | pass |
| percent_interface_cdr | ≥ 0.5 | 1.0 | pass |
| interface_shape_comp | ≥ 0.6 | 0.62 | pass |
| interface_hbonds | ≥ 3 | 5.0 | pass |
| surface_hydrophobicity | ≤ 0.4 | 0.33 | pass |
| interface_hydrophobicity | ≥ 45 | 50.0 | pass |

**`r1-p103LW` = 012 + L103W**（`reward-2/`）：sc_rmsd 4.65、clashes 0、pDockQ2 0.7414、pLDDT 0.9239、ipTM 0.82、pTM 0.86、
PAE 4.5453、**ipSAE 0.6033**、near_hotspot True、cdr3_hotspot 6、%iface_cdr 1.0、shape 0.70、hbonds 6.0、
surf_hydro 0.37、**iface_hydro 50.0** —— 15/15，`failed_rules=[]`。

**`r1-p102DY` = 012 + D102Y**（`reward-4/`，id 为 `r1-p102DY-retry`；`reward-2/` 里同名候选因编号子进程失败记为 error，
故换新目录重评）：sc_rmsd 5.43、clashes 0、pDockQ2 0.705、pLDDT 0.9159、ipTM 0.81、pTM 0.85、PAE 4.6291、
**ipSAE 0.6030**、near_hotspot True、cdr3_hotspot 8、%iface_cdr 1.0、shape 0.66、hbonds 7.0、
surf_hydro 0.35、**iface_hydro 64.29** —— 15/15，`failed_rules=[]`。

### 本路线唯一"接近"但未过线的官方样本（`reward-2`）

| 候选 | 变异 | 未过规则 | 数值 | 其余 9 项 |
|---|---|---|---|---|
| r1-p99ST | S99T | ipsae | 0.5895 (<0.6) | not_evaluated（两阶段漏斗短路） |
| r1-p108LM | L108M | ipsae | 0.5654 | not_evaluated |
| r2-S31RL103W | S31R+L103W | ipsae | 0.5991（差 0.0009） | not_evaluated |

`r1-p102DY`（D102Y）在 `reward-2` 里因**编号子进程失败**（`ValueError: Sequence numbering failed`，
疑为 CPU 争用下 anarcii 子进程超时）被记成 error，已用新目录 `reward-4/` 重评，见文件末尾状态。

---

## 2. 做法（步骤与命令）

1. **历史复用**（只读，来源 run `/data/fenyiliu/kangti/runs/20261013-cd86-vhh-panel2-001`）：把 `bgcd86_design_012.pdb`、`bgcd86_design_110.pdb` 复制到
   `history-panel2/`（源文件：`/data/fenyiliu/kangti/runs/20261013-cd86-vhh-panel2-001/workers/boltzgen-cd86/designs/`）。两条序列与
   `/data/fenyiliu/kangti/runs/20261013-cd86-vhh-panel2-001/workers/boltzgen-cd86/candidates-proxy.json` 一致。原始设计坐标**未做任何回填**。
2. **接口分析**（PyRosetta，`scripts/iface.py`、`scripts/iface2.py`）：算出 012 设计姿态上 binder 侧 <6 Å / <4.5 Å 的界面位点
   （`analysis-01/contacts-012.json`），并与 AF3 预测做对照（`analysis-01/contacts-012-pred.json`、`contacts-s31r-pred.json`）。
3. **自建 Stage-I 快筛 harness**（`scripts/screen.py`）：直接调用奖励漏斗用的同一批函数
   （`biology.predict.predict_batch` + `biology.af3.confidence_metrics` + `biology.ipsae.calculate`，AF3 批 6–12 条/进程，
   GPU 用 `runtime.gpu_lease` 协调），在本地得到与官方完全一致的 6 项推断门（**wt 对照 ipsae 0.516695 与官方 `reward-` 记录逐位一致**）。
   - 命令：`python3 scripts/screen.py --jobs workers/route-b-conservative/rounds/roundN.json --outdir ... --shard k --nshards K --batch 6`
4. **轮次**：`rounds/round1.json`（142 条界面单位点）→ `rounds/round2.json`（28 条组合）→ `rounds/round3.json`（30 条位点 31 全字母表 + 第二壳层）
   → `rounds/round4.json`（101 条电荷/极性加密，部分未评完，见 §6）。共 **213 条唯一序列**被完整快筛（`scan-table.csv`、`scan-table.md`）。
5. **设计结构**：对要送评的序列一律先用**内置** `tools.py design --source history-panel2/bgcd86_design_012.pdb --sequence <变体>`
   （= PyRosetta `mutate_residue` + 6 Å repack，`scripts/build_designs.sh`）产出 `design.pdb`，**先有设计再有评分**，
   再 `inspect` 校验链序/序列（如 `inspect-s31r/`）后送 `tools.py reward`。
6. **本地几何复算**（可选，仅作迭代参考）：`scripts/verify.py` 调用与漏斗完全相同的 `biology.geometry.calculate`，
   在"我的设计结构 + AF3 预测"上算 9 项几何门（`verify-t1/`、`verify-2/`）；wt/`p31SR`/`p103LW`/`p102DY` 与官方逐位一致
   （例：p103LW sc_rmsd 4.65 / shape 0.70 / hbonds 6.0，官方同为 4.65 / 0.70 / 6.0）。

---

## 3. 口径要点（本 revision，决定了解读方式）

1. **两阶段漏斗 + 短路**：6 项推断门（plddt/iptm/ptm/pae/pdockq2/ipsae）任一不过，后 9 项几何门**不计算**，在官方报告里记
   `status: not_evaluated / reason: short_circuit`（`value: null`）。`not_evaluated` 仍算未通过，但**不是缺数据**。
   因此 cd86 上 **ipSAE 是事实上的第一道闸**，通过数常显示成 5/15（例如 `r1-p99ST` = 5/15）。
2. **AF3 输入只有序列**（A 链带 target-MSA、B 链空 MSA、`templates=none`、`num_recycles=10`、`num_diffusion_samples=2`、
   seed 20260929、best 选择），设计坐标不进 AF3 ⇒ **6 项推断门是 binder 序列的纯函数**。
   实测佐证：`screen-012`（只用序列重跑 AF3）复现了 panel2 官方 reward 的全部 inference 数值
   （ipsae 0.516695、pae 5.035654898609553、pdockq2 0.6053、iptm 0.76）。
   ⇒ **改骨架/姿态不可能把 ipSAE 顶过线，只有换序列可以**；骨架只影响 `sc_rmsd` 等几何门。
3. 旧口径对照：panel2 的 `bgcd86_design_012/110` 报 14/15 是因为当时几何门无条件计算；今天同一批重评会显示
   1 fail + 9 `not_evaluated`（=5/15）。**这是口径变化，不是候选变差**。

---

## 4. 单点扫描表（节选，完整 213 条见 `scan-table.csv` / `scan-table.md`）

母本 = 012（序列见 §5），wt 基线 **ipSAE 0.5167 / ipTM 0.76 / PAE 5.036**。

| id | 变异 | ipSAE | ipTM | pTM | PAE | pLDDT | pDockQ2 | 6 项推断门全过 |
|---|---|---|---|---|---|---|---|---|
| r1-p31SR | S31R | 0.6572 | 0.83 | 0.86 | 4.0812 | 0.9269 | 0.7475 | 是 |
| r3-A98V | A98V | 0.6538 | 0.82 | 0.85 | 4.324 | 0.9196 | 0.7097 | 是 |
| r1-p103LW | L103W | 0.6033 | 0.82 | 0.86 | 4.5453 | 0.9239 | 0.7414 | 是 |
| r1-p102DY | D102Y | 0.603 | 0.81 | 0.85 | 4.6291 | 0.9159 | 0.705 | 是 |
| r2-S31RL103W | S31R+L103W | 0.5991 | 0.81 | 0.85 | 4.4453 | 0.9226 | 0.7351 | 否 |
| r1-p99ST | S99T | 0.5895 | 0.79 | 0.84 | 4.7826 | 0.9151 | 0.6496 | 否 |
| r3-T111S | T111S | 0.5889 | 0.8 | 0.84 | 4.6438 | 0.9187 | 0.699 | 否 |
| r1-p108LM | L108M | 0.5654 | 0.79 | 0.83 | 4.7161 | 0.9173 | 0.6471 | 否 |
| r1-p113YW | Y113W | 0.5608 | 0.8 | 0.85 | 4.7267 | 0.9189 | 0.659 | 否 |
| r2-S31RS99T | S31R+S99T | 0.5601 | 0.78 | 0.83 | 4.753 | 0.914 | 0.6023 | 否 |
| r1-p107LI | L107I | 0.5592 | 0.79 | 0.84 | 4.7468 | 0.9188 | 0.6779 | 否 |
| r1-p53ST | S53T | 0.5496 | 0.77 | 0.83 | 4.8994 | 0.9135 | 0.6177 | 否 |
| r3-G55T | G55T | 0.5493 | 0.78 | 0.83 | 4.9944 | 0.9106 | 0.6122 | 否 |
| r2-S31RD102YL108M | S31R+D102Y+L108M | 0.5413 | 0.78 | 0.83 | 5.0052 | 0.9082 | 0.6498 | 否 |
| r3-A98T | A98T | 0.5413 | 0.78 | 0.83 | 4.9911 | 0.9141 | 0.6148 | 否 |
| r2-S31RS99TL108M | S31R+S99T+L108M | 0.5387 | 0.78 | 0.83 | 5.0507 | 0.9095 | 0.6039 | 否 |
| r2-S31HL103W | S31H+L103W | 0.5232 | 0.79 | 0.84 | 4.668 | 0.9213 | 0.679 | 否 |
| r2-S31KL103W | S31K+L103W | 0.5213 | 0.79 | 0.84 | 4.844 | 0.9201 | 0.6757 | 否 |
| r2-S31RD102Y | S31R+D102Y | 0.5194 | 0.78 | 0.83 | 5.1239 | 0.9081 | 0.6028 | 否 |
| r1-wt | wild-type | 0.5167 | 0.76 | 0.82 | 5.0357 | 0.9153 | 0.6053 | 否 |

### 位点 → 最好替换（机理解读用）

见 `position-map.md`（由 `r1-all.json + r2/r3/r4` 汇总生成）。要点：

- **31（CDR1，raw 31 = IMGT 36，距 A98-Arg 5.3 Å）**：`R 0.657 / K 0.490 / M 0.504 / F 0.501 / C 0.455 / T 0.280 / N 0.134 / W 0.094 / Y 0.046 / A 0.016`。
  **Arg 是唯一把 ipSAE 顶过 0.6 的替换**（+0.14 相对 wt，ipTM 0.76→0.83，PAE 5.04→4.08）。
- **103（CDR3，距 A89-His 2.3 Å）**：`W 0.603 / M 0.344 / I 0.254 / F 0.135 / V 0.034 / Y 0.000`。
- **102（CDR3，距 A89-His 2.8 Å）**：`Y 0.603 / E 0.440 / F 0.411 / W 0.357 / N 0.239 / R 0.047`。
- **98（CDR3 N 端，第二壳层）**：`V 0.654 / T 0.541 / S 0.177`。
- 次优单点：`S99T 0.590`、`T111S 0.589`、`L108M 0.565`、`Y113W 0.561`、`L107I 0.559`、`S53T 0.550`、`G55T 0.549`、`A98T 0.541`。

### 无效 / 有害位点（同样重要）

- **近乎全灭**：`S52D→E 0.000`、`S53S→W 0.000`、`S53S→K 0.000`、`S53S→F 0.000`、`Y113Y→F 0.000`、`Y113Y→L 0.000`、`Y113Y→R 0.000`、
  `Y32Y→R 0.000`、`D52D→E 0.000`（这些把 ipTM 也一并打到 <0.35，说明位点对**电荷与体积**都敏感）。
- **大幅掉分**：`S31Y 0.046`、`S31W 0.094`、`S31N 0.134`、`S52W 0.032`、`S57W 0.072`、`D110Y/W 0.013`、`T56G→T 0.013`、
  `S112Y/W/F 0.011`、`W114R/H 0.011`，以及第二壳层 `F30Y/L/W ≈ 0.000–0.012`、`S29K 0.083`。
- **组合不叠加（关键负结果）**：`S31R + L103W = 0.5991`（**比任一单点都差**，差 0.0009 未过线）；
  `S31R + S99T = 0.5601`、`S31R + D102Y = 0.5194`、`S31R + L108M = 0.5142`、`S31R + D102Y + L108M = 0.5413`；
  `S31R + Y113W = 0.0119`、`S31R + S53T = 0.0000`、`S31R + L103W + D102Y = 0.0137`、`L103W + D102Y = 0.1009`。
  ⇒ **两个良性单点不叠加，多数组合直接崩**；也说明 S31R 是"针尖上的最优点"，不是可线性组合的增益。
- **同位置不同正电残基**：31 位 `R 0.657 ≫ K 0.490 ≫ H 0.288`；113 位 `W 0.561 ≫ H 0.393 > R/L/F 0.000`。

### 关于 S31R 的机制（fact vs hypothesis，分开写）

- **事实**：S31 属 CDR1（`number-012/` 的 IMGT 编号：raw 31 = IMGT 36，落在 `cdr_positions` 内），
  在 012 设计姿态上距抗原最近的残基是 A98-Arg（5.31 Å，`analysis-01/contacts-012.json`）；
  在 **S31R 的 AF3 预测复合物**里，B31 与抗原最近距离 > 6 Å，**并不直接接触抗原**
  （`analysis-01/contacts-s31r-pred.json`）。同一预测里界面依然覆盖 CDR3（B99–B116）并保留 A43-Glu/B113-Tyr、A50-Lys/B110-Asp 等接触。
- **假说（未证实）**：把 S31 换成 Arg 后 ipTM/PAE 整体改善，可能是 CDR1 局部构象/静电预组织被 AF3 判为更"确定"，
  而不是与某个热点形成新盐桥。**不要**把它写成已证实的 A43-Glu 盐桥。

---

## 5. 历史复用 vs 本批新变体

- **历史复用（只读，来自 `20261013-cd86-vhh-panel2-001`）**：`bgcd86_design_012` 的**序列与设计姿态**（本批所有变体的母本）
  与 `bgcd86_design_110`（仅作对照，未改造）。文件：`history-panel2/bgcd86_design_012.pdb`、`history-panel2/bgcd86_design_110.pdb`；
  序列与 `/data/fenyiliu/kangti/runs/20261013-cd86-vhh-panel2-001/workers/boltzgen-cd86/candidates-proxy.json`、该 run 的 `reward-0/metrics.json` 一致。
- **本批新变体**：`rounds/round1.json`–`rounds/round4.json` 里全部 213 条序列（对 012 的单位点/多位点替换），以及 `designs-final/`、
  `designs-t1/`、`designs-r1-top/` 下的 `design.pdb`（均由本批 `tools.py design` 现场生成）。
- 本批**没有**对 `bgcd86_design_110` 做改造（其 ipTM 0.75、shape 0.60 都贴线，按任务书/反馈建议属低优先级）。

---

## 6. 未完成与待续跑（原样列出）

- **`reward-3` 未落盘（本路线唯一未完成的官方批次，0 条开评）**：`candidates-reward-3.json`
  = `r3-A98V`、`r3-T111S`、`r3-G55T`、`r3-A98T`、`r3-S31M`。
  该批次自 10:38Z 起两次尝试都卡在 `waiting_gpu`（`reward-3/attempt-01/call.json` = failed（候选文件缺 `structure_file`，
  已修）；`reward-3/attempt-02/call.json` = `waiting_gpu` 至 11:39Z），**从未创建 `reward-3/metrics.json`，一条都没开评**：
  本机 8 张卡的 `gpu-GPU-node001-*` 锁被其它容器占满（显存却大多空闲），本容器的 reward 进程长期拿不到 lease。
  续跑方式（同一份候选文件 + 同一 `--output`，用新目录会丢掉续跑语义）：

  ```
  python3 /data/fenyiliu/kangti/src/tools.py reward --candidates workers/route-b-conservative/candidates-reward-3.json --output workers/route-b-conservative/reward-3
  ```

  其中 **`r3-A98V`（A98V，ipSAE 0.6538 / ipTM 0.82 / PAE 4.324）是本路线第四条已过全部 6 项推断门的单点变体**，
  很可能也是 15/15（几何门待官方确认）。
- `rounds/round4.json` 101 条中约 89 条未快筛完（`screen-r4b/` 被我主动停掉让 GPU 给官方 reward）；
  `r4-merged.json.missing.json` 是待跑清单。
- `designs-r1-top/` 只建了 11/19 条（进程被会话结束连带杀掉），其余序列可直接用 `scripts/build_designs.sh` 重建。

## 7. 工具/环境问题记录

- **自写 GPU 程序必须用 `runtime.gpu_lease`**：本批 `scripts/screen.py` 走同一 lease；但当本机 lease 被其它容器占满时，
  官方 reward 也会长时间 `waiting_gpu`（`reward-2/attempt-02` 等了约 19 min 才拿到卡）。
- **孤儿进程会占住 lease**：`tools.py` 的 lease fd 会随子进程继承，杀掉父进程后 AF3 子进程仍持有锁；本批踩到过，已手工清理。
- **PyRosetta 段错误**：在 `LD_LIBRARY_PATH` 指向 AF3 的 CUDA 库、或未先 `pr.init("-mute all ...")` 时，
  `biology.geometry.calculate` 会在 `pr_relax` 处 segfault。`scripts/verify.py` 里已按 `measure.run` 的做法先 `pr.init`。
- **番号子进程偶发失败**：`r1-p102DY` 在 `reward-2` 中因 anarcii 编号子进程失败被记为 error 且不重试（漏斗对 error 不重跑），
  需换新 `--output` 目录重评（已用 `reward-4`）。
- **后台进程**：本容器里 `nohup ... &` 起的进程会随调用会话结束被杀，必须 `setsid` 才能真正常驻。

## 8. 下一步建议

1. **续跑 `reward-3`（唯一待跑批次）**：确认 `r3-A98V`（ipSAE 0.6538，已过全部 6 项推断门）是否 15/15；
   若是，本路线将有 **4 条独立机制的 15/15**（S31R / L103W / D102Y / A98V）。命令见 §6。
2. **继续"电荷互补 + 芳香堆积"位点加密，但一次只改一个位点**（组合已被证明不叠加）：优先未用过的正向位点
   —— CDR3 的 `101A/105A/108L/109R` 引入 R/K/D/E/N/Q、CDR2 的 `51I/54S/55G`、CDR1 的 `26G/27G/29F`，以及第二壳层 `98A/111T/117W`；
   每轮 30–40 条用 `scripts/screen.py` 快筛，只把 ≥0.6 的送官方 reward。
3. **不要在 |ΔipSAE| 只有 0.01 的候选上做"贴线"优化**（`S31R+L103W = 0.5991` 已说明随机性/微小改动就跨线）；
   要找的是像 S31R 那样**一次 +0.14** 的机制性跳变。
4. 若要复制本路线到别的靶点：先确认"推断门 6 项 = 序列纯函数"，用**自建 Stage-I 快筛**把搜索放大 10–30 倍，
   再用官方 reward 做少量权威确认——这是本次把 3 小时用出 213 条筛查的关键。
5. 110 谱系（`r4g110-Y31R/Y31K`，在 `screen-r4b` 待跑清单里）仍属低优先级：其 ipTM 0.75、shape 0.60 贴线，改造风险高。

---

*所有分数均为 fresh AF3 推理 + PyRosetta 几何的结构筛选结果，不代表实验结合、亲和力或功能。*
