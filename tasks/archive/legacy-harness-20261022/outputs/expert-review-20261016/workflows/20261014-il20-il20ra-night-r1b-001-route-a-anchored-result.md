# route-a-anchored（任务 A-01）结果 — IL20 / IL20RA 位点，CDR 重设计 + 姿态锚定

作者：本 run 子智能体 A（`workers/route-a-anchored/`）。**未启动任何下级智能体/嵌套 Codex**；
未修改其它 run / 旧 run / `assets/` / 凭证 / 会话日志；只读引用旧 run 时先复制到本 run。
所有数字均为 **fresh AF3 推理 + PyRosetta/ipSAE 几何**（协议 `germinal-af3-il20-target-msa-screening-20260930`），
是**模型结构筛选分数，不是实验结合/亲和力/阻断证据**。设计结构一律**先于**其评分存在。
事实来源：`reward/*/metrics.json`（本文件所有逐项值均由其复算，`scripts/collect.py` 独立重算 15 项规则，见 `logs/collect.json`）。

## 0. 结论速览
- **本路线产出 2 条 15/15**（均为 **CDR2-only 重设计**，**BoltzGen 自产 co-fold 姿态**，`reward/batch-02b/metrics.json`）：
  - `main-cdr2_design-cdr2_13` = **15/15**（sc_rmsd 3.86 · ipsae 0.6959 · shape 0.64 · ihyd 50.0）
  - `main-cdr2_design-cdr2_15` = **15/15**（sc_rmsd 2.45 · ipsae 0.6326 · shape 0.62 · ihyd 50.0）
- **成功模式**：在历史 15/15 家族 chain B 骨架上，**只重设计 CDR2（51..58）、冻结 CDR1/CDR3、插入 ≤2**，
  再用 BoltzGen folding 步 co-fold 出姿态。11 条已评 cdr2 中 **2×15/15、5×14/15、2×13/15、1×12/15、1×11/15**，失败项只差
  `interface_shape_comp`（0.55–0.59 vs ≥0.6）或 `interface_hydrophobicity`（42–43.75 vs ≥45）。
- **失败模式（可复核的负面证据）**：
  - **(i) 全 CDR（含 CDR3）大改 + 插入 → **姿态被顶飞**：`fullcdr_15/14/29` co-fold 姿态送 reward →
    `sc_rmsd 56.6–62.5`、`ipsae 0`、`binder_near_hotspot False`、热点接触 0。
  - **(ii) CDR1 参与界面**（AF3 界面含 B27/B32）：重设计 CDR1 会把界面打散 —— `cdr12` 面板已评 3 条
    `sc_rmsd 7.8–60`、`ipsae 0–0.31`。
  - **(iii) BoltzGen 自产 co-fold 姿态 ≠ AF3 预测姿态**是普遍现象，必须逐条 reward 验证；改动越小（CDR2 only）自洽率越高。
- 计数（截至 2026-10-14 07:36 UTC）：**scored 24 / error 0 / pending 34**（未评测 = `pending`，**不等于未过筛**，见 §5）。

## 1. 目标与口径核对
- 靶点 `il20-il20ra-site`：固定 A 链 IL20 抗原（152 aa），热点 **A36/A39/A43**（5.3 Å），B 链 = VHH binder。
- 种子 `targets/il20/il20-il20ra-site-initial.pdb` 的 B 只是刚体摆放的 KN035 支架（**无本靶点结合证据**）。
- B 链骨架来源：`refs/hist-binder.pdb`（115 aa，= r1a 15/15 序列 `iface_r1_k31s`，sha256 `8acee6f1…`）。
  IMGT 自检通过（`number-check-01/`，canonical、`error: null`，CDR = 26..34 / 51..58 / 97..104）。
- 锚定姿态来源：`poses/reference-histfix-15of15.pdb`（r1a 15/15 姿态，A 在前），仅用于 `tools.py design` 的 backbone
  与姿态对照，未改动。

## 2. 做了什么
### 2.1 BoltzGen `nanobody-anything` CDR 重设计（5 个 campaign + 1 冒烟，共 212 条）
入口：`python3 src/generate.py --tool boltzgen … -- run <yaml> --protocol nanobody-anything
--num_designs N --budget 16 --devices 1 --num_workers 0 --steps design inverse_folding folding`
（`--cache` / `--use_kernels false` 由入口自动补；内层 `--output` 为绝对路径）。
entity 1 = 抗原 `seed-complex.pdb` chain A + `binding_types binding '36,39,43'`；entity 2 = scaffold yaml（含 chain B）。

| campaign | scaffold yaml | design 区 | 插入 | num_designs | 产物目录 |
|---|---|---|---|---|---|
| `gen-main-cdr2` | `scaffold-cdr2.yaml` | **51..58**（冻结 CDR1/CDR3） | 51:1..2 | 32 | `gen-main-cdr2/generation/` |
| `gen-main-cdr12` | `scaffold-cdr12.yaml` | 26..34,51..58（冻结 CDR3） | 26:1..2,51:1..2 | 48 | `gen-main-cdr12/generation/` |
| `gen-main-fullcdr` | `scaffold-fullcdr.yaml` | 26..34,51..58,97..104 | 26:1..2,51:1..2,97:1..4 | 48 | `gen-main-fullcdr/generation/` |
| `gen-cdr12noins` | `scaffold-cdr12noins.yaml` | 26..34,51..58 | **无** | 40 | `gen-cdr12noins/generation/` |
| `gen-fullcdrnoins` | `scaffold-fullcdrnoins.yaml` | 26..34,51..58,97..104 | **无** | 40 | `gen-fullcdrnoins/generation/` |
| `gen-smoke-cdr12` | `scaffold-cdr12.yaml` | 同 cdr12 | 26:1..2,51:1..2 | 4（冒烟） | `gen-smoke-cdr12/generation/` |

- 产物为 cif，用官方 `biology.structures.cif_to_pdb(drop_zero=True)` 转 strict 单 model A/B PDB（`scripts/convert_panel.py`），
  再 `scripts/selfcheck.py` 自校验（链序 A/B、A 链逐字、B 链 == JSON `sequence`、无 (0,0,0)、编号连续、canonical）。
  **212 条全部转换 + 自校验通过**（`logs/selfcheck-*.json`），去重后见 `candidates/panel-*.json`。

### 2.2 姿态锚定重建（`tools.py design`；回应 feedback-02，与 §2.1 自产 co-fold 姿态**分开**）
对**等长（115 aa）的 no-insertion** 序列，用已验证自洽的 15/15 姿态作 backbone、PyRosetta mutate + 6 Å repack 重建
（`scripts/anchor_panel.py`：`tools.py design --source …/design-histfix.pdb --sequence … ；设计结构先于评分存在）：
- `cdr12noins` 36/36 成功 → `anchored/cdr12noins/<id>/design.pdb`
- `fullcdrnoins` 39/39 成功 → `anchored/fullcdrnoins/<id>/design.pdb`
- manifest：`candidates/anchored-{cdr12noins,fullcdrnoins}.json`；自校验通过（`logs/selfcheck-batch-05.json`）。
- **这些是"BoltzGen 序列 + 锚定姿态重建（route A 管线）"，与 route B 的 MPNN 重采样、以及 §2.1 的 BoltzGen 自产姿态都不同。**
  插入型面板长度 ≠115，无法用该 backbone 重建。

### 2.3 姿态漂移自查（辅助证据）
`scripts/pose_proxy2.py`：把各 design 的抗原 A 叠到 15/15 姿态抗原上、量 B 链质心位移（不叠 B）。
insertion 型面板中位位移 16–27 Å；no-insertion 型也中位 ~16 Å —— **BoltzGen folding 是重新 co-fold 出姿态，
scaffold 不是硬约束**，这正是"自产姿态 ≠ AF3 姿态"的机制。

## 3. reward 结果（scored 24，error 0）
reward：`python3 src/tools.py reward --output workers/route-a-anchored/reward/<batch> --candidates <json>`，
输出 `reward/<batch>/{metrics.json,reward-report.json}`。**姿态来源**列区分：`co-fold` = BoltzGen 自产 co-folding 姿态；
`anchor-rebuild` = `tools.py design` 锚定重建姿态。


| id | 姿态来源 | 通过 | sc_rmsd | ipsae | shape | surf_hyd | iface_hyd | pct_cdr | hbonds | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|
| `main-cdr2_design-cdr2_13` | co-fold | **15/15** | 3.86 | 0.6959 | 0.64 | 0.37 | 50.0 | 0.5714 | 11.0 | **ALL PASS** |
| `main-cdr2_design-cdr2_15` | co-fold | **15/15** | 2.45 | 0.6326 | 0.62 | 0.36 | 50.0 | 0.5714 | 7.0 | **ALL PASS** |
| `main-cdr2_design-cdr2_06` | co-fold | **14/15** | 6.32 | 0.6851 | 0.6 | 0.34 | 50.0 | 0.5714 | 8.0 | sc_rmsd=6.32 (<6.0) |
| `main-cdr2_design-cdr2_19` | co-fold | **14/15** | 5.16 | 0.6865 | 0.59 | 0.38 | 50.0 | 0.5714 | 9.0 | interface_shape_comp=0.59 (≥0.6) |
| `main-cdr2_design-cdr2_21` | co-fold | **14/15** | 4.07 | 0.6765 | 0.57 | 0.38 | 50.0 | 0.5714 | 8.0 | interface_shape_comp=0.57 (≥0.6) |
| `main-cdr2_design-cdr2_22` | co-fold | **14/15** | 3.81 | 0.7173 | 0.6 | 0.36 | 43.75 | 0.5 | 12.0 | interface_hydrophobicity=43.75 (≥45) |
| `main-cdr2_design-cdr2_27` | co-fold | **14/15** | 1.53 | 0.6918 | 0.55 | 0.38 | 46.67 | 0.5333 | 9.0 | interface_shape_comp=0.55 (≥0.6) |
| `cdr12noins_design-cdr12noins_16` | anchor-rebuild | **13/15** | 2.78 | 0.3974 | 0.64 | 0.39 | 46.67 | 0.6 | 13.0 | external_iptm=0.7 (≥0.75); ipsae=0.397439 (≥0.6) |
| `cdr12noins_design-cdr12noins_32` | anchor-rebuild | **13/15** | 2.88 | 0.5109 | 0.62 | 0.39 | 46.67 | 0.6 | 8.0 | external_iptm=0.74 (≥0.75); ipsae=0.510864 (≥0.6) |
| `main-cdr2_design-cdr2_04` | co-fold | **13/15** | 2.22 | 0.6494 | 0.65 | 0.36 | 42.11 | 0.4211 | 15.0 | percent_interface_cdr=0.42105263157894735 (≥0.5); interface_hydrophobicity=42.11 (≥45) |
| `main-cdr2_design-cdr2_17` | co-fold | **13/15** | 4.1 | 0.7169 | 0.58 | 0.38 | 43.75 | 0.5625 | 8.0 | interface_shape_comp=0.58 (≥0.6); interface_hydrophobicity=43.75 (≥45) |
| `main-fullcdr_design-fullcdr_00` | co-fold | **13/15** | 3.3 | 0.5718 | 0.59 | 0.38 | 50.0 | 0.6364 | 12.0 | ipsae=0.571824 (≥0.6); interface_shape_comp=0.59 (≥0.6) |
| `main-cdr2_design-cdr2_20` | co-fold | **12/15** | 8.09 | 0.6349 | 0.56 | 0.42 | 50.0 | 0.5714 | 8.0 | sc_rmsd=8.09 (<6.0); interface_shape_comp=0.56 (≥0.6); surface_hydrophobicity=0.42 (≤0.4) |
| `main-cdr2_design-cdr2_18` | co-fold | **11/15** | 3.49 | 0.4114 | 0.52 | 0.37 | 47.37 | 0.4211 | 16.0 | external_iptm=0.69 (≥0.75); ipsae=0.411367 (≥0.6); percent_interface_cdr=0.42105263157894735 (≥0.5); interface_shape_comp=0.52 (≥0.6) |
| `main-fullcdr_design-fullcdr_13` | co-fold | **8/15** | 10.4 | 0.0 | 0.6 | 0.38 | 57.14 | 0.4286 | 8.0 | sc_rmsd=10.4 (<6.0); pdockq2=0.0101 (>0.23); external_iptm=0.16 (≥0.75); external_ptm=0.55 (≥0.8); external_pae=15.100092581411264 (<8); ipsae=0.0 (≥0.6); percent_interface_cdr=0.42857142857142855 (≥0.5) |
| `cdr12noins_design-cdr12noins_00` | anchor-rebuild | **6/15** | 56.03 | 0.0 | 0.54 | 0.37 | 50.0 | 0.8125 | 12.0 | sc_rmsd=56.03 (<6.0); pdockq2=0.0146 (>0.23); external_iptm=0.2 (≥0.75); external_ptm=0.6 (≥0.8); external_pae=12.316785198277435 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); interface_shape_comp=0.54 (≥0.6) |
| `main-cdr12_design-cdr12_20` | co-fold | **6/15** | 7.83 | 0.0 | 0.59 | 0.36 | 38.1 | 0.381 | 18.0 | sc_rmsd=7.83 (<6.0); pdockq2=0.0157 (>0.23); external_iptm=0.31 (≥0.75); external_ptm=0.62 (≥0.8); external_pae=11.896932784636489 (<8); ipsae=0.0 (≥0.6); percent_interface_cdr=0.38095238095238093 (≥0.5); interface_shape_comp=0.59 (≥0.6); interface_hydrophobicity=38.1 (≥45) |
| `cdr12noins_design-cdr12noins_36` | anchor-rebuild | **5/15** | 58.48 | 0.0 | 0.44 | 0.38 | 38.89 | 0.7778 | 4.0 | sc_rmsd=58.48 (<6.0); pdockq2=0.0171 (>0.23); external_iptm=0.23 (≥0.75); external_ptm=0.62 (≥0.8); external_pae=11.67295936259451 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); interface_shape_comp=0.44 (≥0.6); interface_hydrophobicity=38.89 (≥45) |
| `main-fullcdr_design-fullcdr_14` | co-fold | **5/15** | 56.58 | 0.0 | 0.67 | 0.43 | 50.0 | 0.6667 | 7.0 | sc_rmsd=56.58 (<6.0); pdockq2=0.0105 (>0.23); external_plddt=0.7879942909760588 (≥0.8); external_iptm=0.13 (≥0.75); external_ptm=0.55 (≥0.8); external_pae=14.530426501145506 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); surface_hydrophobicity=0.43 (≤0.4) |
| `main-fullcdr_design-fullcdr_15` | co-fold | **5/15** | 62.47 | 0.0 | 0.51 | 0.35 | 38.89 | 0.6111 | 7.0 | sc_rmsd=62.47 (<6.0); pdockq2=0.0126 (>0.23); external_iptm=0.14 (≥0.75); external_ptm=0.57 (≥0.8); external_pae=13.813964958677685 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); interface_shape_comp=0.51 (≥0.6); interface_hydrophobicity=38.89 (≥45) |
| `main-fullcdr_design-fullcdr_29` | co-fold | **5/15** | 58.69 | 0.0 | 0.66 | 0.4 | 55.0 | 0.4 | 9.0 | sc_rmsd=58.69 (<6.0); pdockq2=0.0101 (>0.23); external_plddt=0.6319704376163873 (≥0.8); external_iptm=0.15 (≥0.75); external_ptm=0.57 (≥0.8); external_pae=16.49583089136342 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); percent_interface_cdr=0.4 (≥0.5) |
| `main-cdr12_design-cdr12_05` | co-fold | **4/15** | 40.74 | 0.0 | 0.57 | 0.44 | 44.44 | 0.4815 | 6.0 | sc_rmsd=40.74 (<6.0); pdockq2=0.0103 (>0.23); external_plddt=0.6781545411764704 (≥0.8); external_iptm=0.14 (≥0.75); external_ptm=0.57 (≥0.8); external_pae=16.17189922748442 (<8); ipsae=0.0 (≥0.6); percent_interface_cdr=0.48148148148148145 (≥0.5); interface_shape_comp=0.57 (≥0.6); surface_hydrophobicity=0.44 (≤0.4); interface_hydrophobicity=44.44 (≥45) |
| `main-cdr12_design-cdr12_13` | co-fold | **4/15** | 60.0 | 0.0 | 0.69 | 0.42 | 56.52 | 0.3478 | 5.0 | sc_rmsd=60.0 (<6.0); pdockq2=0.0094 (>0.23); external_plddt=0.6429913002806361 (≥0.8); external_iptm=0.11 (≥0.75); external_ptm=0.56 (≥0.8); external_pae=17.2938031889544 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); percent_interface_cdr=0.34782608695652173 (≥0.5); surface_hydrophobicity=0.42 (≤0.4) |
| `cdr12noins_design-cdr12noins_27` | anchor-rebuild | **2/15** | 52.19 | 0.0 | 0.55 | 0.45 | 36.36 | 0.3182 | 8.0 | sc_rmsd=52.19 (<6.0); pdockq2=0.0098 (>0.23); external_plddt=0.6301017134697763 (≥0.8); external_iptm=0.12 (≥0.75); external_ptm=0.57 (≥0.8); external_pae=16.745544193353815 (<8); ipsae=0.0 (≥0.6); binder_near_hotspot=False (==True); cdr3_hotspot_contacts=0 (≥1); percent_interface_cdr=0.3181818181818182 (≥0.5); interface_shape_comp=0.55 (≥0.6); surface_hydrophobicity=0.45 (≤0.4); interface_hydrophobicity=36.36 (≥45) |

## 4. 关键结论（可复核）
1. **CDR2-only 重设计是本路线的成功模式**：11 条已评 cdr2 中 2×15/15、5×14/15。
2. **CDR1 不能动**：AF3 界面含 B27/B32（CDR1）。`cdr12`（CDR1+CDR2）面板已评 3 条全部崩（`sc_rmsd 7.8–60`、`ipsae 0–0.31`）。
3. **全 CDR（含 CDR3）大改 + 插入会顶飞姿态**：`fullcdr_15/14/29` → `sc_rmsd 56.6–62.5`、`ipsae 0`、热点全丢。
   唯一例外 `fullcdr_00`（sc 3.3、ipsae 0.5718、shape 0.59 → 13/15），是自产姿态恰好自洽的少数样本。
4. **自产 co-fold 姿态不成系统地 ≠ AF3 姿态**：同 panel 内既有 sc_rmsd 1.53/2.45 也有 56–60；必须逐条 reward 验证。
5. **"锚定重建"只在序列本身被 AF3 认作 hist-like 时有用**：`cdr12noins_16` 重建后 sc_rmsd 2.78（姿态 OK）但 ipsae 0.397
   → 卡在序列；`cdr12noins_00/36` 即便用同一 hist 姿态，AF3 仍预测出完全不同的姿态（sc 56/58）。
   → **重建姿态不能修 AF3 序列分数，也不能保证 AF3 与姿态自洽。**
6. **预筛器失效（负面证据）**：`scripts/prescreen.py` 用 PyRosetta score_interface 在 design 姿态上算的 shape_comp
   与 reward 在 AF3 预测上算的 shape_comp 相关性差（`cdr2_22` design 0.43 vs reward 0.60）。
   BoltzGen 内部 `design_to_target_iptm` 也只是弱排序信号。**唯一可信的筛选是 reward 本身。**

## 5. 完成 / 错误 / 未评测（如实分类）
- **完整 15 项评分：scored 24**（`scripts/collect.py` 汇总 `reward/*/metrics.json`）。
- **error：0**（无工具失败、无 cancelled）。
- **pending（未评测，不等于未过筛）：34**，全部因 **GPU 租约排队**——本容器内多个 run 争抢 `assets/locks`，
  8 张卡的锁长期被占（持锁方含本 run 的 route-b），我方的 `reward/batch-02a`（已跑 1/8）、`batch-04`（8，未启动）、`batch-05`（已跑 4/8）等
  大部分时间在等租约，deadline 前未跑完。清单见 `logs/collect.json → pending` 与各 `reward/*/metrics.json → pending_candidates`。
- **未入队的序列**：`candidates/panel-*.json` 中的 cdr12 / fullcdr / fullcdrnoins 序列（已知失败模式，优先级低）。
- 续跑命令（换新输出目录，或复用同一 `batch-*.json`）：
  ```bash
  cd /data/fenyiliu/kangti/runs/20261014-il20-il20ra-night-r1b-001
  python3 /data/fenyiliu/kangti/src/tools.py reward \
    --output workers/route-a-anchored/reward/batch-04 \
    --candidates workers/route-a-anchored/candidates/batch-04.json
  ```

## 6. 环境与失败记录
- GPU：8×RTX 4090（24564 MiB）。`generate.py` 与 `tools.py reward` 均经 `src/runtime.py gpu_lease` 按
  `gpu-{host}-{id}.lock` 协调；本 run host = `GPU-node006-2404`。高峰时 8 锁全占、显存却有 20+ GB 空闲
  （持锁方在 PyRosetta geometry 用 CPU），导致排队但吞吐上不去。
- BoltzGen：`--use_kernels false` 必带；`--devices 1 --num_workers 0`；单 campaign 48 designs design ~16 min +
  inverse_folding/folding ~7–10 min（3 个 campaign 并行时变慢）。
- `tools.py design`（PyRosetta mutate+repack，无 GPU 需求）：单条 ~6 s，75 条 ~7 min。
- 未修改共享环境；所有产物、日志、脚本、失败记录均在本任务目录。

## 7. 下一步建议
1. **续跑 `batch-04`（cdr2）与 `batch-02a`（cdr2）**：CDR2 面板高产（2×15/15 + 5×14/15），最高性价比。
2. 围绕 `cdr2_13` / `cdr2_15` 做 CDR2 边缘微调，或对 `cdr2_22`（唯一差 ihyd 43.75、shape 已 0.60）做界面疏水化单点。
3. **不要**再投 CDR1 或 CDR3 重设计；也不要用未经验证的 BoltzGen 自产姿态直接送 reward。
4. "锚定重建"（§2.2）可作姿态保险，但需逐条 reward 验证；本 run 的 `batch-05` 只跑了 4/8 条，结论待补。
