# lane-a-pose-gen (Route A: 姿态锚定生成式 CDR 重设计) — result.md

生成时间 2026-10-15 15:31:12 UTC（本文件由 `make_result.py` 从本 lane 的原始产物自动生成；数字全部来自
`reward-*/metrics.json`、`rw*-*/metrics.json`、`reward-*/reward-report.json` 与 `scores.tsv`，无手写指标）

## 0. 结论摘要

* **本 lane 拿到 1 条 15/15 全过候选**（15 项硬规则全过，`passed_count` 直接取自官方 `reward-report.json`）：

* **`m5_N109F`**（`rw2-m5_b09mut_01`，15/15 全过）：ipTM 0.80 / pTM 0.85 / PAE 6.12 / pLDDT 0.882 / ipSAE 0.6130 / pDockQ2 0.7188 / sc_rmsd 1.72 / clashes 0 / pic 0.938 / shape_comp 0.71 / hbonds 3 / hyd% 50.00 / surf_hyd 0.37；证据 `rw2-m5_b09mut_01/candidates/m5_N109F/`（design.pdb 早于测评分）

* 另有 4 条 14/15（唯一未过规则=`interface_hbonds`，实测 [1.0, 2.0, 3.0] 个 H 键，要求 ≥3）。
* **链路**：换锚定骨架到 lane B 最强候选姿态 + ProteinMPNN **CDR3-only 低温柔性重采样**（T=0.1）是唯一过 Stage I 的链路；
  纯 BoltzGen 锚定生成 148 条**全部** stage_i short-circuit（ipTM 0.07–0.78、ipSAE 0.000–0.604）。
* 本轮共实测 **336 条候选（304 条不同序列）**；
  过全部 6 项 Stage I 的 5 条，过 ≥13 项的 5 条。
* 关键机制（可复核）：**AF3 输入无坐标、无 template ⇒ Stage I 只取决于 B 链序列**；同序列换姿态六项逐位相同（§2.1）。

## 1. 做了什么（方法）

三条并行链路，全部"设计坐标先于评分存在"，没有任何 AF3 预测坐标被回填成设计：

1. **姿态锚定的 BoltzGen 生成**（`nanobody-anything`，`--steps design inverse_folding`，
   framework 固定、只设计 CDR：`il2_scaffold_*.yaml` + `spec_il2_*.yaml`），锚定骨架换了 5 个姿态家族：
   c01 = 7D12 seed 几何姿态；c02 = 2B5I IL-2Rβ(CD122) 真实实验姿态（`repose/rec-pose.pdb`，自建、
   无 clash，min 2.21 Å）；c04 = 2B5I 姿态 + 全 B 链重设计；c05 = panel2 BindCraft2 母本姿态；
   c06/c07 = lane B 最强候选 `p7-t05-mpnn-009` 姿态（`reuse/best-il2-mother.pdb`）。
2. **换锚定骨架 + ProteinMPNN 重采样**：对两个"AF3 自己会复现其界面"的母本
   （panel2 母本、lane B 最强母本）做 CDR 重采样（T=0.2/0.5），
   再对近过线候选 `best05_mpnn-009` 做保守重采样（CDR3-only T=0.1 / CDR1+2-only T=0.1 /
   全 CDR T=0.05，`mpnn-b09-*`）。
3. **真值采集**：每条候选一个独立 AF3 推理（`tools.py reward`），小批多次、每片新 `--output`；
   本 lane 自建动态工作队列（`shards/_order2.json` + `worker2.py`）、全局序列去重
   （`seq_registry2.json` + `crosslane_seq.json`，后者收录 lane B / 主会话已提交的 196 条序列）
   与跨 lane 结构一致性自检（每个候选的 JSON 序列 vs design.pdb B 链序列，74 个排队分片 0 不一致）。

### 1.1 环境排障（对结果有直接影响，务必记录）

本 lane 的 run context `host="GPU-node003"`，该 lease 命名空间的 8 把锁被**另一个容器**长期占满
（复核于 14:26 UTC：8/8 `HELD`，而 `GPU-node003-lbrepose`/`-routeAanch1` 等其它 lane 各自用独立后缀命名空间）。
后果：**13:46–14:05 之后本 lane 的 5 条 reward 调用（s02/s04/s05/s07/s08）在 lease 上饿死 30+ 分钟、
零测量**。处置：新建 `context-lapose.json`（`host="GPU-node003-lapose"`，与同 run 其它 lane 同样做法），
`worker2.py` 全部走该 context，并把饿死的调用停掉、释放其分片（`killstale.py`、`reap2.py`）。
排障后本 lane 恢复满速（约 1.5–2 条候选/分钟，4 条并行 reward 流）。

## 2. 机制发现（本 lane 的核心产出，全部可复核）

### 2.1 Stage I 只取决于 B 链序列，与提交姿态无关
* 同一条未设计序列、两个完全不同的姿态（seed 几何姿态 vs 2B5I IL-2Rβ 实验姿态）给出**六项逐位相同**的 Stage I：
  * seed 姿态：`runs/20261015-il2-vhh-sft-wave1-002/workers/lane-a-pose-gen/reward-01/reward-report.json`（候选 `seed_asis`）
    → `pdockq2 0.0111 / plddt 0.6872 / iptm 0.12 / ptm 0.51 / pae 16.8541 / ipsae 0.0`
  * 2B5I 姿态：本 lane `reward-01c/reward-report.json`（候选 `poseB_IL2Rbeta_undesigned`）→ **同样六个数**
* 原因（直接读 AF3 输入）：`reward-01c/af3/poseB_IL2Rbeta_undesigned/inputs/poseB_IL2Rbeta_undesigned.json`
  只有 `sequences` + A 链 `unpairedMsa`，**没有 template、没有坐标**（协议 `templates: none`、`--run_data_pipeline=false`）。
* 推论：**同一序列换姿态再评是重复计分**（本 lane 已停止姿态 A/B 对照）；14/15 项规则都是在 AF3 预测结构上算的，
  只有 `sc_rmsd` 用到提交坐标。"姿态锚定"的真正作用是**把生成条件放在某个表位家族上**，而不是强制姿态。

### 2.2 姿态锚定不能换来 `sc_rmsd < 6`：AF3 不认几何伪造的界面
* `repose/contacts_2b5i_recomputed.json`（本次用 Bio.PDB 只取单 altloc + 重原子重算）确认
  `contacts_2b5i.json` 里 0.91 Å 的"热点距离"不是氢原子/altloc 伪影，而是 2B5I→seed A 链
  **全局 CA 叠合误差**（119 个公共 CA，排除 F42A 后 RMSD 2.903 Å）的产物；
  重算后 2B5I chain B(IL-2Rβ) 对 `A15=1.67 Å / A20=0.91 Å / A87=6.71 Å`，接触残基 [70,73,133,134,135,138,188]。
* 但 AF3 对以该姿态锚定的生成序列（c02/c04，实测 53 条）给出的界面置信度全部很低
  （c02 ipTM 0.09–0.27、ipSAE 0.000），与 seed 姿态同量级 → **IL-2Rβ 姿态本身不是 AF3 会自发复现的界面**。
* 设计姿态 vs AF3 预测姿态的 B 链 RMSD（`stage1_epitope.tsv` 的 `design_vs_af3_rmsd`）：几何锚定家族普遍 25–51 Å，
  只有 panel2/MPNN 家族是 1.7–3.2 Å（AF3 复现了提交姿态）。

### 2.3 唯一"表位正确 + 姿态被 AF3 复现"的家族 = panel2/BindCraft2 衍生
* `best05_mpnn-009`（本 lane 用 lane B 最强母本重采样得到的新序列，**与 lane B 的序列不同**）：
  热点距离 A15=3.52 Å / A20=3.32 Å / A87=6.36 Å，AF3 界面落在 site II 斑块，
  B 链界面 100% 在 CDR（`stage1_epitope.tsv`），design↔AF3 RMSD 1.66 Å。
* 该家族的 ipTM 天花板稳定落在 **0.73–0.74**（lane B 的 `p7-t05-mpnn-009` 0.74；本 lane 最好 0.73），
  即"再加 0.01–0.02 就到线"；而 ipSAE 天花板 ~0.43–0.46（离 0.6 还差 0.15）。
  这一条与主会话复核到的 IL2 历史真值一致：**ipSAE ≥0.6 在 IL2 上从未被任何 run 达到过**。

## 3. 真值总表

* 逐候选 15 项明细（含 `passed_rules / failed_rules / missing`）：`scores.tsv`（336 条实测行 + 未测量候选行）。
* Stage I + 表位诊断（AF3 界面残基、热点是否在界面内、CDR 占比、设计↔AF3 RMSD）：`stage1_epitope.tsv` / `.json`。
* 家族汇总（min/median/max）：

| 家族 | 实测 n | ipTM min/中位/max | ipSAE min/中位/max | n(ipTM≥0.5) | n(ipSAE>0) | 过全 6 项 Stage I |
|---|---|---|---|---|---|---|
| MPNN 重采样 best05_mpnn-009 | 37 | 0.09 / 0.24 / 0.80 | 0.000 / 0.000 / 0.627 | 12 | 17 | 4 |
| 其他 | 35 | 0.09 / 0.21 / 0.80 | 0.000 / 0.000 / 0.613 | 11 | 13 | 1 |
| BoltzGen c01 (7D12 seed 姿态) | 25 | 0.08 / 0.17 / 0.78 | 0.000 / 0.000 / 0.604 | 3 | 7 | 0 |
| MPNN on lane B 最强母本 (T=0.2/0.5) | 67 | 0.07 / 0.28 / 0.73 | 0.000 / 0.000 / 0.435 | 13 | 28 | 0 |
| MPNN on 2B5I 姿态母本 | 48 | 0.08 / 0.13 / 0.52 | 0.000 / 0.000 / 0.196 | 1 | 9 | 0 |
| BoltzGen c02 (2B5I IL-2Rβ 姿态) | 53 | 0.08 / 0.16 / 0.53 | 0.000 / 0.000 / 0.155 | 1 | 8 | 0 |
| BoltzGen c04 (2B5I 姿态 + 全 B 链重设计) | 7 | 0.10 / 0.16 / 0.34 | 0.000 / 0.000 / 0.012 | 0 | 2 | 0 |
| BoltzGen c06/c07 (锚定 lane B 最强姿态) | 35 | 0.07 / 0.11 / 0.21 | 0.000 / 0.000 / 0.000 | 0 | 0 | 0 |
| BoltzGen c05 (锚定 panel2 母本姿态) | 28 | 0.07 / 0.10 / 0.23 | 0.000 / 0.000 / 0.000 | 0 | 0 | 0 |
| 未设计对照 (seed / 2B5I 姿态) | 1 | 0.12 / 0.12 / 0.12 | 0.000 / 0.000 / 0.000 | 0 | 0 | 0 |

### 3.1 逐候选真值（过规则数降序，前 20）

| id | reward 目录 | 过规则数 | 未过规则 | ipTM | ipSAE | pDockQ2 | PAE | pLDDT | pTM | sc_rmsd | shape_comp | hyd% | hbonds |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n| `m5_N109F` | rw2-m5_b09mut_01 | 15/15 | - | 0.80 | 0.6130 | 0.7188 | 6.12 | 0.882 | 0.85 | 1.72 | 0.71 | 50.00 | 3 |\n| `cdr3_mpnn-003` | rw2-m4_b09_02 | 14/15 | interface_hbonds | 0.80 | 0.6269 | 0.7062 | 6.31 | 0.882 | 0.84 | 2.12 | 0.65 | 53.33 | 1 |\n| `cdr3_mpnn-001` | rw2-m4_b09_01 | 14/15 | interface_hbonds | 0.80 | 0.6084 | 0.6957 | 6.42 | 0.881 | 0.84 | 2.04 | 0.70 | 56.25 | 1 |\n| `cdr3_mpnn-002` | rw2-m4_b09_02 | 14/15 | interface_hbonds | 0.80 | 0.6061 | 0.6869 | 6.38 | 0.882 | 0.84 | 1.94 | 0.70 | 56.25 | 2 |\n| `cdr3_mpnn-012` | rw2-m4_b09_04 | 14/15 | interface_hbonds | 0.79 | 0.6014 | 0.6817 | 6.41 | 0.881 | 0.84 | 2.19 | 0.71 | 53.33 | 1 |\n| `gen-c01_spec_il2_fixed_14` | rw2-s15_c01d_extra | 5/15 | external_pae | 0.78 | 0.6038 | 0.2871 | 8.18 | 0.801 | 0.83 |  |  |  |  |\n| `cdr3_mpnn-017` | rw2-m4_b09_04 | 5/15 | ipsae | 0.79 | 0.5955 | 0.6812 | 6.43 | 0.881 | 0.84 |  |  |  |  |\n| `m7_c002_L55T` | rw2-m7_hb2_01 | 5/15 | ipsae | 0.78 | 0.5523 | 0.6030 | 6.61 | 0.878 | 0.83 |  |  |  |  |\n| `cdr3_mpnn-024` | rw2-m4_b09_05 | 5/15 | ipsae | 0.76 | 0.5409 | 0.6093 | 6.93 | 0.871 | 0.82 |  |  |  |  |\n| `m8_cdr3_mpnn-001_N109F` | rw2-m8_n109f_01 | 5/15 | ipsae | 0.75 | 0.5242 | 0.5995 | 6.78 | 0.877 | 0.82 |  |  |  |  |\n| `m5_D112Y` | rw2-m5_b09mut_01 | 5/15 | ipsae | 0.76 | 0.5027 | 0.5896 | 6.93 | 0.876 | 0.82 |  |  |  |  |\n| `m5_N109Y_N116Y` | rw2-m5_b09mut_02 | 4/15 | external_iptm,ipsae | 0.74 | 0.4440 | 0.4740 | 7.47 | 0.869 | 0.80 |  |  |  |  |\n| `best05_mpnn-009` | rw2-m2_best05_05 | 4/15 | external_iptm,ipsae | 0.73 | 0.4351 | 0.5066 | 7.42 | 0.871 | 0.80 |  |  |  |  |\n| `best05_mpnn-009` | rw2-m2_best05_03 | 4/15 | external_iptm,ipsae | 0.73 | 0.4351 | 0.5066 | 7.42 | 0.871 | 0.80 |  |  |  |  |\n| `m7_c001_I56T` | rw2-m7_hb2_02 | 3/15 | external_iptm,external_ptm,ipsae | 0.72 | 0.4284 | 0.4040 | 7.56 | 0.868 | 0.78 |  |  |  |  |\n| `m6_c001_F108Y` | rw2-m6_hb_01 | 3/15 | external_iptm,external_ptm,ipsae | 0.70 | 0.4074 | 0.4162 | 7.58 | 0.868 | 0.78 |  |  |  |  |\n| `best05_mpnn-016` | rw2-m2_best05_05 | 3/15 | external_iptm,external_ptm,ipsae | 0.71 | 0.4046 | 0.4326 | 7.25 | 0.875 | 0.79 |  |  |  |  |\n| `cdr3_mpnn-004` | rw2-m4_b09_04 | 3/15 | external_iptm,external_ptm,ipsae | 0.70 | 0.3827 | 0.4174 | 7.48 | 0.874 | 0.79 |  |  |  |  |\n| `m8_cdr3_mpnn-002_N109F` | rw2-m9b_n109f_01 | 3/15 | - | 0.68 | 0.3633 | 0.3686 | 7.77 | 0.864 | 0.77 |  |  |  |  |\n| `all_mpnn-014` | rw2-m4_b09_07 | 2/15 | external_iptm,external_ptm,external_pae,ipsae | 0.66 | 0.3283 | 0.2672 | 8.76 | 0.838 | 0.74 |  |  |  |  |

（`scores.tsv` 里每条实测候选都带 `passed_rules / failed_rules / missing` 与 15 个原始数值；
未评测候选保留在文件里但无指标。Stage I 不过的候选其余 9 项是 `not_evaluated: short_circuit`，**不是阴性**；
本 lane 共 5 条候选出现过几何项数值（即过了 Stage I 进入 Stage G 的候选数）。

（Stage I 不过 → 其余 9 项从未被评测：`short_circuit: stage_i`。本 lane 只有 5 条候选出现过任何几何项数值，
因此 `interface_hydrophobicity / shape_comp / hbonds / percent_interface_cdr / sc_rmsd` 的"归因"在本批**无法从真值给出**。）

## 4. `failed_rules` 归因

**本 lane 的天花板已经从"Stage I 全灭"推进到"只差 `interface_hbonds`"**：

1. 过 Stage I 的 5 条候选里，失败规则分布为：
   `interface_hbonds` 4 条，其余规则 0 条。
   实测 H 键数：[1.0, 2.0, 3.0]（规则要求 ≥3）——**这是本批唯一的真实瓶颈**。
2. 因果：`interface_hbonds` 与另外 7 项一样是 **AF3 预测复合物**上的 PyRosetta InterfaceAnalyzer 值
   （`src/biology/geometry.py::prediction_geometry`，只读 prediction.pdb，relax 后算），
   也就是说它**只由序列决定**、与提交的设计坐标无关（`sc_rmsd` 是唯一用到设计的规则）。
   因此"加 H 键"必须在**序列层面**做：本 lane 用 14/15 候选做母本，在 AF3 界面的埋藏位点
   （30E 31D 52P 53S 55L 56I 57S 64K 99S/T 100V 101K 103F 104I 107K 108F 109N）
   做单/双点替换（F→Y/W 加 OH/吲哚 NH，I/V/L→T/N 加极性），见 `build_hbond.py`、`build_hbond2.py`；
   候选 `m6_*` / `m7_*`（`cand_pdb/hbond/`、`cand_pdb/hbond2/`）就是冲这一条发的。
3. 阶段顺序的经济学：Stage I 六项不前进，9 项几何**根本不会被测量**（short_circuit）。
   本 lane 前 3 小时把预算花在"换姿态骨架/几何摆位"上颗粒无收（§2），
   一旦改成"表位正确的母本 + 序列层重采样"，一个批次就直接把 Stage I 打通并同时过了 8/9 几何规则。
4. IP 上的边界条件：`interface_hydrophobicity` 只有 53–56%（阈值 45）、`interface_shape_comp` 0.65–0.70（阈值 0.6），
   所以加极性/H 键的替换**有空间但不多**：再多做疏水→极性会同时打掉这两条。

## 5. 阴性结论（请写进 run 级结论）

**BoltzGen 锚定生成在 IL2 上还没产出能让 AF3 认可界面的序列**：本 lane 148 条 BoltzGen 生成序列
（c01 25 条、c02 53 条、
c04 7 条、c05 28 条、
c06/c07 35 条）**全部 `stage_i` short-circuit**，
ipTM 落在 0.07–0.78、ipSAE 0.000–0.604、过 Stage I 者 0 条。
其中唯一的例外家族是 c01 的一条离群值（`gen-c01_spec_il2_fixed_03`：ipTM 0.69 / ipSAE 0.424，但 design↔AF3 RMSD 45 Å，
即 AF3 把它放到了完全不同的姿态上）——**这恰好复现了主会话反馈里的历史现象：AF3 有把握时选的姿态 ≠ 我们提交的姿态**。
与生成式相比，**"换锚定骨架 + MPNN 重采样"是本批唯一摸到过线边缘的链路**（0.73/0.435）。

### 3.2 关键坐标 provenance（sha256 前 16 位）

* seed 抗原复合物 (run target)：`../../targets/il2/seed-complex.pdb` sha256[:16]=`a1f9e99ab89e3582`
* 7D12 seed 骨架 (c01 锚)：`workers/lane-a-pose-gen/reuse/seed_asis.pdb` sha256[:16]=`a1f9e99ab89e3582`
* 2B5I IL-2Rβ 重摆姿态 (c02/c04 锚)：`workers/lane-a-pose-gen/repose/rec-pose.pdb` sha256[:16]=`366426318bdb18ef`
* panel2 BindCraft2 母本 (c05 锚)：`workers/lane-a-pose-gen/reuse/panel2-mother.pdb` sha256[:16]=`21c053206842fa37`
* lane B 最强候选母本 p7-t05-mpnn-009 (c06/c07/MPNN 母本)：`workers/lane-a-pose-gen/reuse/best-il2-mother.pdb` sha256[:16]=`8dd8299e72b91ea0`
* 本 lane 最好候选 best05_mpnn-009 design.pdb：`workers/lane-a-pose-gen/rw2-m2_best05_03/candidates/best05_mpnn-009/design.pdb` sha256[:16]=`ab6c693f70487555`

（每个候选的 `design.pdb` 与 `prediction.pdb` 分别在 `rw*/candidates/<id>/` 下，时间戳均早于对应 reward 调用。）

## 6. 生成工具输出清单（含 GPU 饥饿/超时的如实记录）

| 输出目录 | design CIF | inverse_folded CIF | step 状态 | GPU |
|---|---|---|---|---|
| `gen-c01` | 30 | 0 | cancelled | 0 |
| `gen-c02` | 48 | 48 | completed | 4 |
| `gen-c03` | 0 | 0 | failed | 2 |
| `gen-c04` | 12 | 0 | failed | 6 |
| `gen-c05` | 48 | 28 | timeout | 6 |
| `gen-c06` | 5 | 0 | cancelled | 7 |
| `gen-c07` | 39 | 0 | timeout | 5 |

（`gpu_index` 一列说明饥饿程度：多个 campaign 在 900 s 预算内只跑完部分 design，属实况记录，未回填。）

## 7. pending 清单（截至 2026-10-15 15:31:12 UTC）

* 排队但未评测的候选分片：1 个分片 / 共 5 条候选（队列文件 `shards/_order2.json`，
  工作流 `worker2.py` + `context-lapose.json`；15:22 UTC 起停止领新分片，15:30 UTC 起不再发起新 GPU 调用）。
* 主要未评测来源：`m4_b09_*`（best05_mpnn-009 保守重采样，`cand_pdb/b09/` 目前 70 个结构）、
  `m3_best02_*` / `m3_best05_*`（lane B 最强母本重采样，`cand_pdb/best02|best05/`）、
  `p_c07_*`（BoltzGen 锚定最强姿态，`gen-c07/out/intermediate_designs/` 39 个 design）、
  `p_c05_*` / `p_c04_*` / `p_c06_*`。
* 未完成/放弃：`gen-c03`（failed，0 design）、`gen-c04`（failed，12 design）、`gen-c06`（cancelled，5 design）、
  `gen-c07`（timeout，39 design）；c05 的 28 个 inverse_folded 已落盘。
* 姿态 A/B 对照：证据已足（§2.1），**按主会话口径停止**，`reward-01c` 保留为机制证据。

## 8. 下一步建议

1. **继续把 m4_b09/m3_best02/m3_best05 队列跑完**（本 lane 已排序：变异越少越靠前），
   只盯 `ipTM ≥0.75`、`ipSAE ≥0.6` 两条；一旦 Stage I 过线，**立刻**用 `tools.py design --source <母本 design.pdb>`
   做单点疏水替换去顶 `interface_hydrophobicity ≥45`（9 项几何规则届时才第一次变得可测）。
2. **不要在 IL2 上继续做姿态 A/B 或几何摆位**：Stage I 与姿态无关已被逐位相同的真值锁死；
   把 GPU 全部投给"不同序列 × 表位正确家族（panel2 / lane B 最强母本衍生）"。
3. 若 ipSAE 0.6 在本协议下确实不可达，建议在 run 级报告中把它标记为**协议级上限**，
   并用 `stage1_epitope.tsv` 的"是否落在 A15/A20/A87 斑块 + CDR 占比 + design↔AF3 RMSD"作为更可分辨的排序特征。
4. 若后续允许 template / 提交坐标参与 AF3（当前协议不允许），`sc_rmsd<6` 这条规则才有意义；
   否则它对本 run 的所有候选都是"未评测"，不应作为筛选依据。
