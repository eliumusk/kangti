# Lane B（保守优化路线）result — PMVK / 3CH4 VHH

时间：2026-10-15 14:10Z（终稿）。工作目录 `workers/lane-b-conservative/`。
**本 lane 唯一交付物：`d025_S133D`，通过全部 15 项规则（15/15），并已确定性复现一次。**

## 0. TL;DR

- 起点：seed binder（BoltzGen，SPR 5.79/6.48 nM）与历史近通过候选 `bgp2D_s2_design_025`。
- **seed 姿态是死线**：seed-as-is 6 项阶段 I 全灭（iptm 0.15）——种子姿态不是 AF3 认可的姿态。
- **母本 d025 的姿态是"序列层针尖"**：任何界面单点几乎都崩塌（iptm 0.08–0.37、ipsae 0）；非界面单点也常掉到 0.37–0.61。
  AF3 输入只有序列（`src/biology/predict.py::prediction_input`），故与 repack 坐标无关；reward 对同序列确定性。
- **唯一有效杠杆：C 端 S133**。`S133D`（134 aa 中改 1 个残基）把 iptm 0.74→**0.83**、ipsae 0.4904→**0.6255**，
  使几何 9 项在本靶点历史上第一次被真正评估并全过 → **15/15**。

## 1. 15/15 候选清单

### `d025_S133D`

- 序列（134 aa）：
  `EVQLVESGGGLVQPGGSLRLSCAASGSFDFSSYTMGWFRQAPGKGRELVAAISGGSGSVTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCAASALSALSKEALEAFASIPSTWSYWGQGTQVTVDS`
  （= 母本 `bgp2D_s2_design_025` 的第 133 位 Ser→Asp，单一突变）
- 设计结构（先于评分产出）：`workers/lane-b-conservative/design/d025_S133D/design.pdb`
  （`result.json`: `mutations=["S133D"]`, `method="PyRosetta mutate_residue, 6A repack"`，在母本设计骨架上 repack；**非** AF3 输出回填）
- 评分证据 1：`workers/lane-b-conservative/reward-06/reward-report.json`（`passed_count=1/6`，`failed_rules=[]`）
- 评分证据 2（独立复测，逐位一致）：`workers/lane-b-conservative/reward-20/reward-report.json`（`id=d025_S133D_rerun`）
- 候选文件：`candidates-06.json`（首测）、`candidates-20.json`（复测）
- 逐候选产物：`reward-06/candidates/d025_S133D/{design.pdb,prediction.pdb,ipsae/complex_10_10.txt,numbering.json}`

15 项实测值：

| # | 规则 | 值 | 阈 | 通过 |
|---|---|---|---|---|
| 1 | external_plddt | 0.8939 | ≥0.8 | ✅ |
| 2 | external_iptm | 0.83 | ≥0.75 | ✅ |
| 3 | external_ptm | 0.85 | ≥0.8 | ✅ |
| 4 | external_pae | 6.3009 | <8 | ✅ |
| 5 | pdockq2 | 0.7504 | >0.23 | ✅ |
| 6 | ipsae | 0.6255 | ≥0.6 | ✅ |
| 7 | sc_rmsd | 5.16 | <6 | ✅ |
| 8 | clashes | 0 | <1 | ✅ |
| 9 | binder_near_hotspot | true | =True | ✅ |
| 10 | cdr3_hotspot_contacts | 5 | ≥1 | ✅ |
| 11 | percent_interface_cdr | 1.0 | ≥0.5 | ✅ |
| 12 | interface_shape_comp | 0.71 | ≥0.6 | ✅ |
| 13 | interface_hbonds | 9 | ≥3 | ✅ |
| 14 | surface_hydrophobicity | 0.38 | ≤0.4 | ✅ |
| 15 | interface_hydrophobicity | 54.55 | ≥45 | ✅ |

ipSAE 明细（`reward-06/candidates/d025_S133D/ipsae/complex_10_10.txt`, Type=max 行）：
`ipSAE 0.625473 / ipSAE_d0chn 0.728003 / ipSAE_d0dom 0.725473 / ipTM_af 0.830 / pDockQ2 0.7504 / n0res 185 / d0res 5.07`。
独立校验：自写离线 sc_rmsd 复算脚本（`scripts/offline_sc_rmsd.py`，与工具同用钉死的 Germinal `align_pdbs`+`unaligned_rmsd`）
在母本上复现历史 4.6、在本命中上给出 5.16，与工具值逐位一致。

## 2. 14/15（1 项未通过）与其 failed_rules

| id | iptm | ipsae | pdockq2 | plddt | ptm | pae | failed_rules |
|---|---|---|---|---|---|---|---|
| d025_T131D | 0.76 | 0.514 | 0.543 | 0.8765 | 0.82 | 7.489 | ipsae |
| d025_S133T | 0.77 | 0.5076 | 0.6297 | 0.8829 | 0.82 | 7.311 | ipsae |
| d025_S133N | 0.77 | 0.4943 | 0.5746 | 0.8887 | 0.83 | 6.857 | ipsae |
| d025_Q129D | 0.75 | 0.4803 | 0.5076 | 0.8862 | 0.82 | 6.976 | ipsae |

### 关于 `S133E`（主会话指定要测）

已测（`reward-16`）：`S133E` = iptm 0.69 / ipsae 0.4422 / pdockq2 0.4209 / plddt 0.8747 / ptm 0.79 / pae 8.0216，
`failed_rules = [external_iptm, external_ptm, external_pae, ipsae]` → **11/15**，远不如 `S133D`（0.83/0.6255/15-15）。
即"C 端 133 位要 Asp、不要 Glu"是实测结论。`S133D+S133E` 为同位点替换，不能共存（不适用）。

### "C 端末位酸化"的适用边界（本 lane 结论）

| 问题 | 结论 | 证据 |
|---|---|---|
| 是否只在 `d025` 骨架有效？ | **是**。其它家族全部阴性且多数有害 | `reward-22`（6/6 stage-I 失败） |
| `bgp2D_s2_design_012`(S127D / S127D+S128D)? | 无效 | 0.19/0.0、0.59/0.1916（iptm/ipsae） |
| `rfab-h12`(S118D / S119D / S118D+S119D)? | **有害**（父本 0.70/0.4518 被拉低） | 0.63/0.3473、0.54/0.1057、0.19/0.0 |
| `seed`(S128D)? | 无效 | 0.16/0.0 |
| `S133E` 是否等效？ | **否**。要 Asp 不要 Glu | `S133E` 0.69/0.4422（11/15）；`S133D` 0.83/0.6255（15/15） |
| 是否与其它位点可加？ | **否**，单点最优 | `reward-20`：`S133D`+{T131S,Q13E,S104A,K44R,W121F,S134T,L106I} 全部变差 |

结构解释见 §5"远端机制"：`d025` 的 133 位在界面之外，`rfab-h12` 的对应位点 118/119 在界面之内。

## 3. 13/15（2 项未通过）与其 failed_rules

| id | iptm | ipsae | failed_rules |
|---|---|---|---|
| d025_L106I | 0.72 | 0.4986 | external_iptm, ipsae |
| hist-bgp2D_s2_design_025（历史母本） | 0.74 | 0.4904 | external_iptm, ipsae |
| d025_S133V | 0.72 | 0.4792 | external_iptm, ipsae |
| d025_S133Q | 0.73 | 0.478 | external_iptm, ipsae |
| d025_S133T_Q13E | 0.71 | 0.4318 | external_iptm, ipsae |

### 3b. 全量通过数分布（`ledger.json`，共 57 行 = 56 个不同候选 + `S133D` 复测）

| 类别 | 条数 | 残基 |
|---|---|---|
| **15/15** | 1（+1 复测） | `d025_S133D`（`d025_S133D_rerun` 逐位一致） |
| **14/15**（failed=ipsae） | 4 | `d025_T131D`、`d025_S133T`、`d025_S133N`、`d025_Q129D` |
| **13/15**（failed=external_iptm, ipsae） | 5 | `hist-bgp2D_s2_design_025`、`d025_S133V`、`d025_S133Q`、`d025_L106I`、`d025_S133T_Q13E` |
| **阶段 I 3/6**（geometry 未评估） | 1 | `d025_S133T_T131S`（failed=external_iptm, external_ptm, ipsae） |
| **阶段 I 2/6** | 6 | `d025_S133K`、`d025_S133E`、`d025_S134E`、`d025_S133D_T131S`、`d025_S133D_K44R`、`hist-rfab-h12-samples_design_1_dldesign_1` |
| **阶段 I 1/6** | 29 | 11 条 d025 普通单点（A102W/S104Y/L106F/A110W/A113F/S27Y/A105V/A110V/T131S/K44R/Q13E）+ 5 条 C 端单点（S133A/S133G/S134D/S119D/T120D）+ 4 条 `S133T_*` + 5 条 `S133D_*` 组合 + 2 条 `d012_S127D*` + 2 条 MPNN（`mpnn_t01-02`、`mpnn_t02-07` 中前者在此、后者在 0/6） |
| **阶段 I 0/6** | 10 | `seed-as-is`、`d025_A102V`、`d025_K44R_T131S`、`d025_mpnn_t02-07`、`d025_V130D`、`d025_V132D`、`rfab_S118D`、`rfab_S119D`、`rfab_S118D_S119D`、`seed_S128D` |

说明：阶段 II（9 项几何）只在阶段 I 6/6 通过时才评估；`failed_rules` 已列于上表。逐候选 6 项/9 项原始值见 `ledger.json`。

## 4. 做了什么（时间线）

1. `reward-01` 控制探针：seed-as-is / hist-d025 / hist-rfab-h12。
2. `reward-02/03` 针尖宽度：d025 界面单点 12 条 + 体积中性/非界面单点 6 条。
3. `reward-04` 非界面单点 + MPNN 序列族 3 条。
4. `reward-05` S133T 及 L106I 系列组合。
5. `reward-06` **C 端 S133A/N/G/V/D/K 扫描 → 命中 S133D（15/15）**。
6. `reward-16/17` S133D 邻域（S133E/Q、S134D/E）+ C 端酸性单点（129/130/131/132/119/120）→ 得 T131D、Q129D 两条 14/15。
7. `reward-20` S133D 五点组合 + **S133D 独立复测（再次 15/15，逐位一致）**。
8. `reward-22`（已完成，阴性）C 端酸化迁移到其它家族：`bgp2D_s2_design_012`(128 aa) S127D/S127D+S128D、`rfab-h12`(119 aa) S118D/S119D/S118D+S119D、seed(129 aa) S128D → 6/6 失败。
9. 自写脚本：`scripts/contacts.py`（A–B 接触）、`scripts/burial.py`、`scripts/mutate.py`、
   `scripts/offline_sc_rmsd.py`（sc_rmsd 离线复算，已验证）、`scripts/ledger.py`（汇总 ledger.json）。

## 5. 机制性结论

- **C 端电荷是关键旋钮，且强位置特异**：133 位只有 Asp 过 ipsae 门（D 0.6255 ≫ T 0.5076 > N 0.4943 > Q 0.478 ≈ V 0.479 > E 0.4422 > K 0.4254 > G 0.2677 > A 0.0401）；
  T131D 0.514、Q129D 0.480 也把 iptm 顶过阈值；V130D/V132D/S119D 反而崩到 0.10。
- **"加一个位点"不行**：S133D 与 T131S/Q13E/S104A/K44R/W121F/S134T/L106I 的任何组合都变差 → 置信度是**单点最优**，不是可加的。
- **ipSAE 机制**：S133D 同时(a) 压低界面 PAE、(b) 把 n0res 从 176 抬到 185（d0res 4.95→5.07），
  ipSAE_d0chn 0.624→0.728；母本此前的瓶颈正是 d0res 变体的 ipSAE（0.4904 < 0.6）。
- **MPNN 天然化 CDR 序列族全灭**（iptm 0.13–0.21）——把 d025 的异常 CDR3 换成 MPNN 共识不能让 AF3 进入更高置信姿态。

- **远端机制（新，`scripts/contacts.py` 离线接触分析）**：`d025_S133D` 的命中姿态里，133 位**不在 A–B 界面**（4Å 界面为 B:29,32,33,101–107,110,113,114,117,119,120,122,123，最远界面残基 123）。
  即 S133D 是**非界面远端单点**，却把 iptm 0.74→0.83、ipsae 0.4904→0.6255——它改变的是 AF3 对整条 binder 折叠/对接的全局信念，而非直接补界面接触。
  对照：`rfab-h12` 的对应位点 118/119 **在 4Å 界面内**，Ser→Asp 直接扰动界面 → 崩塌（0.63/0.3473）。这正是迁移阴性（`report-08.md`）的结构解释。

## 6. 未解决问题

1. 为什么只有 S133D 过门而 S133E 不过（0.4422）——需要结构层面的解释（本 lane 未做；只有 15 项筛选值）。
2. **"C 端酸化"迁移性 = 已实测阴性**（`reward-22`，见 `report-08.md`）：在 `bgp2D_s2_design_012`(S127D、S127D+S128D)、
   `rfab-h12`(S118D、S119D、S118D+S119D)、seed(S128D) 上，末位/倒数第二位 Ser→Asp **不仅无效而且有害**
   （iptm 0.16–0.63、ipsae 0–0.3473，6/6 stage-I 失败）。对照 `rfab-h12` 父本历史值 0.70/0.4518 → `rfab_S118D` 0.63/0.3473。
   即 `d025_S133D` 的 15/15 是 **d025 骨架+序列上下文的偶合效应，不是通用助推器**。
3. 界面置信度瓶颈未真正解决：除 S133 外，**没有任何界面侧单点**能提高 ipsae（最好的 L106I 只到 0.4986）。
4. `d025_S133D` 只是结构筛选 15/15，**不是实验结合证据**；需表达/SPR/BLI 验证。

## 7. 环境/工具问题

- `tools.py design` 要求等长：天然 7EOW 骨架（B 链 128 aa）与 d025（134 aa）不等长，"天然骨架 + d025 CDR"嵌合不可行（改用同家族 `design_012` 做迁移测试）。
- GPU lease 与同机其它 run 争用：多次 `waiting_gpu` 数分钟；本 lane 全程单 reward 流（同时刻≤1 个 reward 调用）。
- 后台 `&` 启动的进程会随 shell 退出被回收，改用持久会话/`nohup`。

## 8. 更新与收尾（终稿）

- 13:25Z：主体结论与清单首次成稿。
- 13:53Z：`reward-22`（家族迁移）完成 → **6/6 stage-I 失败**（`report-08.md`），C 端酸化**不可迁移**（阴性）。
- 13:57Z：提交 `reward-21`（`candidates-21.json`）与排队 `reward-23`（`candidates-23.json`）。
- **14:13:36Z：`reward-21` 在 `waiting_gpu` 20 分钟后被取消**（`call.json.status=cancelled`，错误 `GPU wait cancelled`，从未拿到 lease），
  `reward-21/metrics.json` 不存在 → 该批 **无任何结果**；`reward-23` 因 14:13Z 后的新 reward 闸门被自动跳过（`logs/chain23.log`）。
  原因：本机（`GPU-node003`）`minimum_free_gpu_mb=20000`，且 8 个 GPU lease 在 13:49Z 之后长期被其它 run/容器占满（本地 `nvidia-smi` 可见显存空闲的卡其 flock 仍被占）。
- **未测完、可原样续跑的批次（同 `--output` 续跑即可，无需重建）**：
  - `reward-21`：`candidates-21.json`（`d025_T131D_S133D`、`d025_Q129D_S133D`、`d025_T131E`、`d025_T131N`、`d025_T131Q`、`d025_S134N`），
    设计结构已在 `design/d025_*`（`result.json` 齐全）。
  - `reward-23`：`candidates-23.json`（`d025_Q129D_T131D`、`d025_T131D_L106I`、`d025_Q129D_L106I`、`d025_T131D_S133T`、`d025_Q129D_S133T`、`d025_T131D_S134D`），
    6 个设计结构同样已建好。两组假设（"双酸 C 端"/T131 极性、"部分正向位点可加性"）**均未获得实测数据**，故不写入任何结论。
- 15/15 清单、14/15、13/15、阶段 I 各类分布与 `failed_rules` 均已在 §1–§3b 定稿；本次收尾未新增 15/15。
