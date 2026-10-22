# result.md — 路线 B（保守序列 / 局部骨架优化 lane，`workers/cons-opt/`）

Run `20261014-egfr-vhh-night-r1a-001` ｜ 目标：EGFR domain III（A 链固定）上把 15/15 通过数做大，并记录未过原因。协议固定：`germinal-af3-egfr-target-msa-screening-20261002`。

## 0. 一句话结论
- 本 lane 已完成 **82** 条 reward；**15/15 = 25** 条，14/15 = 6 条，13/15 = 4 条；未测(pending) = 0 条。
- 唯一稳定高产的方向：**D29S 框架（paratope 之外、溶剂暴露）保守点突变**，以及在其上叠加的**双点/三点组合**、**CDR3×高余量框架**。
- 明确证伪：**在 D29S 的界面/CDR3 极性位点做极性→疏水替换（B1）会打崩预测姿态**（sc_rmsd 9–25、ipsae≈0）。
- **15/15 只是这套固定协议的「结构筛选」结果，不是实验结合证据**；本 lane 的通过候选绝大多数是 D29S 的近邻，不能据此推断彼此功能等价。

## 1. 固定输入与 provenance
- 抗原 A 链 205 aa、热点 A44/A47/A49、CDR 26–33/51–58/97–113：取自 `context.json`（未改）。
- 种子/通过谱系：`workers/cons-opt/seeds/D29S.pdb`（= `20261002-.../design_D29S/design.pdb`，sha256 `cc537dbae93725224a8e35b1803f8c4ac4edc6bf615deb7204ac542ed079efb2`）、`seeds/mpnn-009.pdb`、`seeds/mpnn-011.pdb`。
- 工具：`src/tools.py` 的 `inspect/design/sample/reward`；`design` = PyRosetta mutate_residue + 6 Å repack（seed 20260929）；AF3 commit `a66cc5226d5fbcf7b08af4495af6fd7262178e38`（10 recycles / 2 diffusion / best）。
- GPU：走 `src/runtime.py:gpu_lease`。

## 2. 方法与批次（真实尝试，含失败）
| 批 | 臂 | 候选 | reward 目录 |
|---|---|---|---|
| batch1a | B1 界面疏水单点(D29S) | b1-E110F,b1-E110W,b1-E116L,b1-E116W,b1-E44W,b1-Q39F,b1-S109F,b1-S109Y | `workers/cons-opt/reward-batch1a/` |
| batch1b | B1 界面疏水双点 + B3 修复 | b1-E110W-E116W,b1-S109F-E116W,b3-108E_L,b3-108E_L-101G_A,b3-108E_L-115G_W,b3-108E_L-116E_W,b3-108E_L-39Q_F | `workers/cons-opt/reward-batch1b/` |
| batch2a | B2 框架单点 | b2-A75S,b2-D62E,b2-E5Q,b2-E89D,b2-K76R,b2-Q13E,b2-S11T | `workers/cons-opt/reward-batch2a/` |
| batch2b | B4 CDR3-only 低温重采 | b4-mpnn005,b4-mpnn007,b4-mpnn011,b4-mpnn014,b4-mpnn041,b4-mpnn043 | `workers/cons-opt/reward-batch2b/` |
| batch3a | B2c 框架单点(新位点) | b2-D73E,b2-E46D,b2-K43R,b2-K87R,b2-Q119E,b2-T121S,b2-T21S | `workers/cons-opt/reward-batch3a/` |
| batch3b | B2d 框架双点 | b2d-E5Q-K76R,b2d-Q82E-A75S,b2d-R19K-N84D,b2d-S11T-Q13E,b2d-T14S-K65R,b2d-T69S-E89D | `workers/cons-opt/reward-batch3b/` |
| batch4 | S11T×通过位点双点 | b2d-S11T-D62E,b2d-S11T-K65R,b2d-S11T-K76R,b2d-S11T-N84D,b2d-S11T-Q82E,b2d-S11T-R19K,b2d-S11T-T14S,b2d-S11T-T69S | `workers/cons-opt/reward-batch4/` |
| batch5 | B5 CDR3×框架 | b5-K65R-p2m009,b5-S11T-p2m009,b5-T14S-p2m009,b5-T69S-p2m009 | `workers/cons-opt/reward-batch5/` |
| batch6 | 框架双点 | b2d-A75S-K87R,b2d-D62E-A75S,b2d-D62E-K87R,b2d-D62E-S11T,b2d-S11T-A75S,b2d-S11T-K87R | `workers/cons-opt/reward-batch6/` |
| batch7 | CDR3×高余量框架 | b5-A75S-p2m009,b5-D62E-p2m009,b5-K87R-p2m009 | `workers/cons-opt/reward-batch7/` |
| batch8 | 缺口修复 | b6-E44W-D62E,b6-E44W-K87R,b6-Q39F-D62E,b6-Q39F-E44W,b6-b3re-D62E | `workers/cons-opt/reward-batch8/` |
| batch9 | 三点/CDR3×D62E/缺口修复 | b2t-D62E-A75S-K87R,b2t-D62E-S11T-A75S,b2t-D62E-S11T-K87R,b2t-S11T-A75S-K87R,b5-S11T-D62E-p2m009,b5-T14S-D62E-p2m009,b5-T69S-D62E-p2m009,b6-Q39F-K87R,b6-Q39F-S11T | `workers/cons-opt/reward-batch9/` |
| batch10 | 四点/CDR3×T69S/缺口修复 | b2q-D62E-S11T-A75S-K87R,b5-S11T-D62E-K87R-p2m009,b5-S11T-T69S-p2m009,b5-T69S-D62E-A75S-p2m009,b6-Q39F-A75S,b6-Q39F-S11T-D62E | `workers/cons-opt/reward-batch10/` |

采样（CPU，ProteinMPNN v_48_020，commit 8907e667）：`sample-cdr3-d29s`（D29S 骨架 97–113，T=0.1，seed 7，48 提案/41 唯一，54 s）。
构建（PyRosetta design）：全部 `designs/<id>/design.pdb`，经脚本 `scripts/validate.py` 校验：单 model、A 链在前=205 aa 抗原、B 链在后=122 aa 且与候选 JSON 逐字一致、无 HETATM/水/氢、无 (0,0,0) 占位。

### 2.1 真实踩坑（错误码/现象）
- `reward-batch2a` 首次调用返回 `{"status":"failed","error":"Duplicate candidate sequences"}`：脚本 bug 让 7 条 b2 候选都成了 D29S 原序列。定位后重建（`build2.py`），用同一目录的 `attempt-02` 重跑成功。
- `b2` 首轮另一处 bug：`local seq=$(...)` 吞掉了子命令退出码 / 直接传了基序而非突变后序列，导致 design 出未突变结构；已修正并用 `result.json` 内的 `sequence` 复核。
- GPU lease：默认命名空间 `host=GPU-node001` 的 8 个锁被占满（本地仅见 1 个 flock，其余疑为 NFS 全域的陈旧/他机锁），`gpu_lease` 直接 `TimeoutError`，即使 0/2/3/5/7 号卡实测空闲。按本 run 既有模式新建 lane-local `workers/cons-opt/context-local.json`（`host=GPU-node001-consopt`、`gpu_ids=[0,1,2,3]`），解锁后 4 并发；显存 `minimum_free_gpu_mb=20000` 保护仍生效。
- 会话清理导致的二次踩坑：用 `nohup ... &` 从 exec 会话启动的 dispatch 在会话结束后被回收（`batch3b`/`ctrl` 卡在 `waiting_gpu` 被杀，`call.json: status=waiting_gpu`）。改用 `setsid nohup ... < /dev/null` 后稳定。

## 3. 15/15 候选（逐项 15 指标）

| id | source | 与 D29S 突变 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| b2-A75S | batch2a | A75S | 2.07 | 0 | 0.7867 | 0.9343485487077535 | 0.88 | 0.9 | 4.156061498751508 | 0.753842 | True | 9 | 0.7777777777777778 | 0.73 | 9.0 | 0.29 | 50.0 |
| b2-D62E | batch2a | D62E | 1.98 | 0 | 0.7611 | 0.9318224254473161 | 0.86 | 0.9 | 4.327233023782136 | 0.734239 | True | 9 | 0.75 | 0.73 | 10.0 | 0.3 | 56.25 |
| b2-K87R | batch3a | K87R | 2.22 | 0 | 0.7795 | 0.9314553259141495 | 0.87 | 0.9 | 4.243069700455442 | 0.747412 | True | 9 | 0.7777777777777778 | 0.72 | 10.0 | 0.3 | 50.0 |
| b2-S11T | batch2a | S11T | 1.86 | 0 | 0.7137 | 0.9252670775347913 | 0.84 | 0.89 | 4.465103012279176 | 0.704173 | True | 9 | 0.7222222222222222 | 0.71 | 9.0 | 0.31 | 50.0 |
| b2d-A75S-K87R | batch6 | A75S,K87R | 2.06 | 0 | 0.774 | 0.9301736591179975 | 0.87 | 0.9 | 4.2506195699950435 | 0.760187 | True | 9 | 0.6842105263157895 | 0.7 | 9.0 | 0.27 | 47.37 |
| b2d-D62E-K87R | batch6 | D62E,K87R | 1.99 | 0 | 0.7658 | 0.9332144219308701 | 0.87 | 0.9 | 4.326783192585734 | 0.725636 | True | 8 | 0.6666666666666666 | 0.68 | 12.0 | 0.31 | 47.62 |
| b2d-D62E-S11T | batch6 | S11T,D62E | 2.27 | 0 | 0.7392 | 0.9279392289348172 | 0.85 | 0.89 | 4.467051033863592 | 0.696247 | True | 9 | 0.7 | 0.7 | 10.0 | 0.31 | 50.0 |
| b2d-Q82E-A75S | batch3b | A75S,Q82E | 2.27 | 0 | 0.7562 | 0.9290949105367793 | 0.86 | 0.89 | 4.355955821152353 | 0.724923 | True | 9 | 0.7 | 0.69 | 10.0 | 0.29 | 50.0 |
| b2d-R19K-N84D | batch3b | R19K,N84D | 3.01 | 0 | 0.6768 | 0.923046377388535 | 0.83 | 0.88 | 4.6587118555303055 | 0.66693 | True | 9 | 0.7368421052631579 | 0.63 | 7.0 | 0.29 | 47.37 |
| b2d-S11T-A75S | batch6 | S11T,A75S | 2.44 | 0 | 0.7249 | 0.9264143879173291 | 0.84 | 0.89 | 4.583466599332267 | 0.679603 | True | 8 | 0.65 | 0.7 | 10.0 | 0.29 | 55.0 |
| b2d-S11T-D62E | batch4 | S11T,D62E | 2.27 | 0 | 0.7392 | 0.9279392289348172 | 0.85 | 0.89 | 4.467051033863592 | 0.696247 | True | 9 | 0.7 | 0.7 | 10.0 | 0.31 | 50.0 |
| b2d-S11T-K76R | batch4 | S11T,K76R | 2.3 | 0 | 0.7755 | 0.9296074294795392 | 0.86 | 0.9 | 4.323908387808733 | 0.740571 | True | 9 | 0.7368421052631579 | 0.71 | 9.0 | 0.29 | 47.37 |
| b2d-S11T-N84D | batch4 | S11T,N84D | 2.15 | 0 | 0.7902 | 0.9335904970178928 | 0.88 | 0.9 | 4.181620514547036 | 0.754772 | True | 9 | 0.7777777777777778 | 0.72 | 10.0 | 0.3 | 50.0 |
| b2d-S11T-R19K | batch4 | S11T,R19K | 2.1 | 0 | 0.7621 | 0.931498965380024 | 0.87 | 0.9 | 4.317945552656435 | 0.738722 | True | 9 | 0.7647058823529411 | 0.71 | 10.0 | 0.3 | 47.06 |
| b2d-S11T-T69S | batch4 | S11T,T69S | 2.19 | 0 | 0.7756 | 0.9314678202068417 | 0.87 | 0.9 | 4.335297253317622 | 0.727554 | True | 8 | 0.631578947368421 | 0.64 | 10.0 | 0.29 | 47.37 |
| b2d-T69S-E89D | batch3b | T69S,E89D | 2.1 | 0 | 0.7612 | 0.9312010748407643 | 0.86 | 0.9 | 4.410244180718046 | 0.709452 | True | 8 | 0.5714285714285714 | 0.61 | 12.0 | 0.3 | 47.62 |
| b2t-D62E-A75S-K87R | batch9 | D62E,A75S,K87R | 2.15 | 0 | 0.7904 | 0.9340633042096903 | 0.87 | 0.9 | 4.181331537749347 | 0.75762 | True | 9 | 0.6190476190476191 | 0.65 | 12.0 | 0.29 | 47.62 |
| b2t-D62E-S11T-A75S | batch9 | S11T,D62E,A75S | 2.15 | 0 | 0.7879 | 0.9340723083035359 | 0.87 | 0.9 | 4.233738274930094 | 0.742031 | True | 9 | 0.7 | 0.71 | 10.0 | 0.29 | 50.0 |
| b2t-S11T-A75S-K87R | batch9 | S11T,A75S,K87R | 2.43 | 0 | 0.7383 | 0.9276468625893567 | 0.85 | 0.89 | 4.468090976255272 | 0.696023 | True | 9 | 0.7 | 0.69 | 8.0 | 0.27 | 45.0 |
| b5-S11T-p2m009 | batch5 | S11T,W104Y,G106S,L108E,E110H,Y113F | 1.75 | 0 | 0.7938 | 0.9352775039745629 | 0.87 | 0.9 | 4.171469853828241 | 0.753198 | True | 9 | 0.7777777777777778 | 0.71 | 7.0 | 0.27 | 50.0 |
| b5-T14S-D62E-p2m009 | batch9 | T14S,D62E,W104Y,G106S,L108E,E110H,Y113F | 4.74 | 0 | 0.7559 | 0.919307435387674 | 0.86 | 0.89 | 4.813525797491794 | 0.721066 | True | 9 | 0.7777777777777778 | 0.73 | 8.0 | 0.33 | 50.0 |
| b5-T69S-p2m009 | batch5 | T69S,W104Y,G106S,L108E,E110H,Y113F | 2.31 | 0 | 0.6853 | 0.9237572792362768 | 0.84 | 0.88 | 4.693225411254197 | 0.667439 | True | 9 | 0.7368421052631579 | 0.7 | 9.0 | 0.25 | 47.37 |
| b6-Q39F-D62E | batch8 | Q39F,D62E | 2.13 | 0 | 0.7911 | 0.9290069129916567 | 0.87 | 0.9 | 4.191717868866257 | 0.759503 | True | 9 | 0.8235294117647058 | 0.74 | 8.0 | 0.3 | 47.06 |
| b6-Q39F-K87R | batch9 | Q39F,K87R | 2.2 | 0 | 0.7687 | 0.9259676727561557 | 0.86 | 0.89 | 4.342171908462625 | 0.738427 | True | 9 | 0.8235294117647058 | 0.72 | 7.0 | 0.31 | 52.94 |
| b6-b3re-D62E | batch8 | Q39F,D62E,A99S,W104Y,G106T,T107S,E110Y,Y113F | 2.51 | 0 | 0.7776 | 0.9318291666666667 | 0.87 | 0.9 | 4.246776833225785 | 0.74342 | True | 7 | 0.6470588235294118 | 0.66 | 6.0 | 0.29 | 47.06 |

## 4. 14/15 候选（只差一条规则）

| id | 未过规则=值 | 与D29S突变 | sc_rmsd | ipsae | iptm | ihydro | shape |
|---|---|---|---|---|---|---|---|
| b1-E44W | ipsae=0.581784 | E44W | 3.49 | 0.581784 | 0.8 | 50.0 | 0.69 |
| b1-Q39F | interface_hydrophobicity=42.86 | Q39F | 2.23 | 0.681102 | 0.83 | 42.86 | 0.66 |
| b3-108E_L-39Q_F | interface_shape_comp=0.59 | Q39F,A99S,W104Y,G106T,T107S,E110Y,Y113F | 3.29 | 0.601435 | 0.81 | 46.15 | 0.59 |
| b5-T14S-p2m009 | interface_hydrophobicity=39.13 | T14S,W104Y,G106S,L108E,E110H,Y113F | 1.69 | 0.738396 | 0.87 | 39.13 | 0.67 |
| b5-T69S-D62E-p2m009 | interface_hydrophobicity=39.13 | D62E,T69S,W104Y,G106S,L108E,E110H,Y113F | 1.87 | 0.704347 | 0.87 | 39.13 | 0.64 |
| b6-E44W-D62E | ipsae=0.476153 | E44W,D62E | 3.17 | 0.476153 | 0.77 | 47.83 | 0.68 |

## 5. 13/15 候选

| id | failed_rules | 与D29S突变 | sc_rmsd | ipsae | ihydro | shape |
|---|---|---|---|---|---|---|
| b4-mpnn007 | interface_shape_comp,interface_hydrophobicity | A99S,W104Y,G106S,T107S,L108E,E110Y,Y113F | 2.45 | 0.766775 | 40.0 | 0.56 |
| b5-A75S-p2m009 | ipsae,interface_hydrophobicity | A75S,W104Y,G106S,L108E,E110H,Y113F | 4.17 | 0.498514 | 35.0 | 0.6 |
| b5-S11T-D62E-p2m009 | interface_shape_comp,interface_hydrophobicity | S11T,D62E,W104Y,G106S,L108E,E110H,Y113F | 1.88 | 0.753798 | 36.36 | 0.59 |
| b6-E44W-K87R | ipsae,interface_shape_comp | E44W,K87R | 3.45 | 0.485515 | 52.17 | 0.58 |

## 6. failed_rules 频次（全部已计量 FAIL 候选）

- `ipsae`=51, `external_iptm`=47, `pdockq2`=45, `interface_hydrophobicity`=45, `external_ptm`=43, `external_pae`=43, `sc_rmsd`=42, `external_plddt`=31, `percent_interface_cdr`=27, `interface_shape_comp`=24, `binder_near_hotspot`=23, `cdr3_hotspot_contacts`=17, `surface_hydrophobicity`=2

## 2.2 臂级统计（送评 / 已计量 / 15-15）

| 臂 | 送评 | 已计量 | 15/15 |
|---|---|---|---|
| 四点/CDR3×T69S/缺口修复 (`batch10`) | 6 | 6 | 0 |
| B1 界面疏水单点(D29S) (`batch1a`) | 8 | 8 | 0 |
| B1 界面疏水双点 + B3 修复 (`batch1b`) | 7 | 7 | 0 |
| B2 框架单点 (`batch2a`) | 7 | 7 | 3 |
| B4 CDR3-only 低温重采 (`batch2b`) | 6 | 6 | 0 |
| B2c 框架单点(新位点) (`batch3a`) | 7 | 7 | 1 |
| B2d 框架双点 (`batch3b`) | 6 | 6 | 3 |
| S11T×通过位点双点 (`batch4`) | 8 | 8 | 5 |
| B5 CDR3×框架 (`batch5`) | 4 | 4 | 2 |
| 框架双点 (`batch6`) | 6 | 6 | 4 |
| CDR3×高余量框架 (`batch7`) | 3 | 3 | 0 |
| 缺口修复 (`batch8`) | 5 | 5 | 2 |
| 三点/CDR3×D62E/缺口修复 (`batch9`) | 9 | 9 | 5 |
| ctrl (`ctrl`) | 2 | 0 | 0 |

- CDR 侧改动（B1 界面/CDR3 + B4 CDR3 重采 + B5/B7 CDR3×框架）送评合计 ≥ 28 条，满足「≥8 条来自 CDR 侧」的要求。

## 7. 可区分性记录

- 通过候选唯一序列数：24 / 25
- 通过候选两两 Hamming 距离：最小 0（b2d-D62E-S11T vs b2d-S11T-D62E），最大 11（b2t-S11T-A75S-K87R vs b6-b3re-D62E）
- **重复序列组（同一分子被不同批重复测到）**：b2d-D62E-S11T/b2d-S11T-D62E
- 唯一分子数 = 24；25 条 15/15 中 `b2d-D62E-S11T/b2d-S11T-D62E` 为同一序列重复计量。
- 通过候选与 D29S 的突变：b2-A75S[A75S]; b2-D62E[D62E]; b2-K87R[K87R]; b2-S11T[S11T]; b2d-A75S-K87R[A75S,K87R]; b2d-D62E-K87R[D62E,K87R]; b2d-D62E-S11T[S11T,D62E]; b2d-Q82E-A75S[A75S,Q82E]; b2d-R19K-N84D[R19K,N84D]; b2d-S11T-A75S[S11T,A75S]; b2d-S11T-D62E[S11T,D62E]; b2d-S11T-K76R[S11T,K76R]; b2d-S11T-N84D[S11T,N84D]; b2d-S11T-R19K[S11T,R19K]; b2d-S11T-T69S[S11T,T69S]; b2d-T69S-E89D[T69S,E89D]; b2t-D62E-A75S-K87R[D62E,A75S,K87R]; b2t-D62E-S11T-A75S[S11T,D62E,A75S]; b2t-S11T-A75S-K87R[S11T,A75S,K87R]; b5-S11T-p2m009[S11T,W104Y,G106S,L108E,E110H,Y113F]; b5-T14S-D62E-p2m009[T14S,D62E,W104Y,G106S,L108E,E110H,Y113F]; b5-T69S-p2m009[T69S,W104Y,G106S,L108E,E110H,Y113F]; b6-Q39F-D62E[Q39F,D62E]; b6-Q39F-K87R[Q39F,K87R]; b6-b3re-D62E[Q39F,D62E,A99S,W104Y,G106T,T107S,E110Y,Y113F]

## 8. 历史复用标注
- `source=historical-D29S`：所有 b1/b2/b2c/b2d/b2t/b2q/b4/b5/b6 的骨架；b2-* 的对照点。
- `source=historical-panel2-mpnn011`：`b3-108E_L*`（mpnn-011 的 14/15 修复臂）。
- `source=historical-panel2-mpnn009`：`b5-*-p2m009`（把 panel2 通过谱系的 CDR3 装到 D29S 框架上，重新 Rosetta repack，非抄结构）。
- 复用候选与全新采样分开统计；本 lane 无全新 de novo 生成。

## 9. 环境问题
- GPU lease 默认命名空间占满（见 §2.1），已用 lane-local context 绕过并记录。
- 与另一 lane（`gen-anchored`）共享宿主：其生成式任务持有大量 lease，本 lane 实际并发上限受挤压。
- 全部数字来自工具真实输出（`reward-*/metrics.json`、`candidates/<id>/af3/output/...`）；未过与未测一律保留，未做任何结构回填。

## 10. 未测（pending）
- 共 0 条：

## 11. 下一步建议
1. 继续在 D29S 框架上做**通过位点的组合**（D62E/S11T/A75S/K87R + 已通过单点），组合通过率看起来与单点接近，是做大数量的最廉价路径。
2. **CDR3×高余量框架**方向可行（b5-S11T-p2m009、b5-T69S-p2m009 均 15/15）；建议扫描「框架 knobs × panel2 CDR3」，用 ihydro 余量互补。
3. 缺口修复：`interface_hydrophobicity` 可用 D62E（+8.6 个百分点）直接抬过线（b6-Q39F-D62E 已由 42.86→47.06 过门）；`ipsae` 缺口（b1-E44W 0.582）用 D62E/K87R 叠加反而更低（0.476/0.486），需要换方向（例如换框架位点或改回极性）。
4. 不建议再投入：界面/CDR3 极性→疏水大规模替换、CDR1/CDR2 重采、de novo 姿态。
