# result.md — 路线 B 保守优化（worker: `routeB-conservative`, 本 run `20261015-cfl1-vhh-sft-wave1-002`）

生成时间（UTC）：2026-10-15T11:46:41Z。
所有指标均为**本 run fresh `src/tools.py reward`**（AF3 10 recycles / 2 diffusion samples / best，单次 PyRosetta 松弛 + 15 条规则）。
**这些是结构筛选分数，不是实验结合/亲和力证据。** 阈值定义见 `src/biology/reward.json`。

## 0. 结论摘要
- 本 run 用 `reward` 实测 **34 条 15/15 序列**，全部不在 `workers/_coordinator/hist-15of15.json` 的 37 条历史目录里（0 条命中历史目录）。
  其中 **33 条是本 worker 独立新指纹**；`k43m_g16s` 与路线 A 的 `MA-w4K43M-G16S` 是**同一条序列的跨路线复现**（见 §2.1），两路线各算一次时去重后并集 +33。
- 已评分候选 73 条（去重后）；近通过（13–14/15）24 条；≤12/15 15 条（多数是姿态刀锋/设计骨架不符）。
- 共 16 个 `reward` 调用、提交 88 条候选；其中 12 条曾记 `error`（7 条 AF3 cancelled 因我换 namespace 时被杀 + 5 条 numbering 子进程 CPU 超时），**全部已在 `reward-r1U1b/`、`reward-retry1/`、`reward-retry2/` 重跑**，无候选被静默丢弃。
- 两条边界规则的因果链在本 run 再次被复算验证（`scripts/surface_probe.py` / `iface_res.py` 在候选自己的 `geometry/relaxed.pdb` 上逐残基复算，与 reward 数值一致）：
  `interface_hydrophobicity` = 界面残基中 side-chain 疏水（ACFILMPVWY）比例；`surface_hydrophobicity` = `LayerSelector(pick_surface)` 中 apolar/芳香比例（Gly 记 apolar）。
- **本批新增的关键负结果（与 task-01 §2.2 旧口径冲突，必须记录）**：
  1. **框架表面极化位点同样是刀锋，且高度父本特异。** 同一 `pc_p3_s53a_v5s` 父本上 `G15S`/`A114S` 安全，`G10S`/`A40S`/`A35S`/`G55S` 直接崩（见 feedback-01 §2，本 run 复核一致）。
  2. **同一位点在不同父本上安全与否会翻转。** `G55S` 在 `pc_p3_s53a_v5s` 上崩，在 `pc_pv_s53a`（`rb2_pv_l11s_g55s`，15/15）、c10 家族（`rb1_c10_g55s`，15/15）上安全。
  3. **叠加 2 个位点同样可能崩**：`rb2_p3_g15s_g55s`（V5S,G15S,S53A,G55S,E57L,A75S,V99I,E102Q）ipTM 0.18、ipSAE 0.0。
  4. **`sc_rmsd` 可以单独挂**：`a14s_g15s*` 三条 ipTM 0.76–0.85、ipSAE 0.60–0.72（姿态并不差），但 `sc_rmsd 7.9–8.0`（design 骨架与 AF3 预测的 binder 主链不吻合）→ 这是**设计骨架/局部重排**引起的失败，不是姿态塌陷。

## 1. 做法（路线 B 保守优化）
- 起点：`targets/cfl1/seed-complex.pdb`（114 aa seed）+ 历史/同批已实测父本的 `design.pdb`（只读复制到 `sources/`，逐位核对 B 链序列）。
- 改动：`src/tools.py design`（PyRosetta `mutate_residue` + 6 Å 局部重排）；**每条候选的先验 design.pdb 都先于评分存在**，不存在用 `prediction.pdb` 回填。
- 粒度：坚持**一位点为主**的温和扰动（刀锋盆地要求小步），并对每个候选独立记录。
- 复算：`scripts/surface_probe.py`、`scripts/iface_res.py`、`scripts/eval_rules.py`（复制自 `runs/20261014-cfl1-vhh-night-r1b-001/workers/_main/`）。
  **重要澄清（本 run 再次确认）**：AF3 只用**序列**（+target MSA），**不读 design 骨架**；design 只影响 `validate_design`（序列一致）与 `sc_rmsd`。
  因此「在设计 pose 上复算」只能预测界面**组成**，不能预测 AF3 是否换姿态——必须用 reward 实测。
- 并行：不同 `--output` 目录开多个 `reward` 调用给量（详见 §5 环境记录）。

## 2. 本 run 新指纹 15/15（full 15 项指标）

- 去重后序列数：34（reward 条目 34，重复条目 0）。
- 与历史 37 条目录比对：**全部为新指纹**（0 条重复）。
- 114 aa (seed 家族)：28 条（含 `k43m_g16s`，与路线 A 跨路线复现，见下） -> `a14s_a114s`, `a14s_a114s_l11s`, `l11s_s53a_e52a`, `rb2_pv_g16s_g42s`, `rb2_pv_l11s_g55s`, `rb2_p3_g16s_g42s`, `rb2_p3_l11s`, `rb2_p3_l11s_g55s`, `e52a_a14s`, `e52a_g15s`, `e52a_g16s`, `e52a_y80s`, `p3_g15s_a114s`, `pv_a114s_g15s`, `pv_a114s_g16s`, `pv_a114s_g42s`, `pv_a114s_g66s`, `k43m_g16s`, `t03_s53a`, `t11_s53a`, `e52a_a114s_s53a`, `fw002_g16s`, `l11s_s53a_a114s`, `l11s_g15s_s53a_a114s`, `t11_s53a_g16s`, `e52a_a114s_g16s`, `k43m_s53a_a114s`, `rb1_pv_y80s`
- c10 (第二家族, 125 aa)：6 条 -> `rb1_c10_g15s`, `rb1_c10_g42s`, `rb1_c10_g55s`, `rb1_c10_g65s`, `rb1_c10_y79s`, `c10_g15s_a23s`

| id | mutations vs seed | sc_rmsd | ipTM | ipSAE | pLDDT | pTM | PAE | clash | pDockQ2 | nearHS | cdr3HS | %CDR | shape | hbond | surfH | ifH | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `a14s_a114s` | A14S,S53A,E57L,V99I,E102Q,A114S | 2.89 | 0.86 | 0.707706 | 0.90341 | 0.87 | 5.31298 | 0 | 0.6534 | T | 2 | 0.6 | 0.64 | 5 | 0.38 | 50 | `reward-r1A` |
| `a14s_a114s_l11s` | L11S,A14S,S53A,E57L,V99I,E102Q,A114S | 2.7 | 0.87 | 0.721665 | 0.906822 | 0.88 | 5.17441 | 0 | 0.6496 | T | 1 | 0.576923 | 0.71 | 9 | 0.38 | 46.15 | `reward-r1A` |
| `l11s_s53a_e52a` | L11S,E52A,S53A,E57L,V99I,E102Q | 2.92 | 0.86 | 0.688697 | 0.903807 | 0.87 | 5.22492 | 0 | 0.5876 | T | 1 | 0.571429 | 0.65 | 5 | 0.4 | 52.38 | `reward-r1B` |
| `rb2_pv_g16s_g42s` | V5S,G16S,G42S,S53A,E57L,V99I,E102Q | 3.18 | 0.85 | 0.685387 | 0.893225 | 0.87 | 5.42557 | 0 | 0.6017 | T | 2 | 0.565217 | 0.65 | 8 | 0.39 | 47.83 | `reward-r1U1` |
| `rb2_pv_l11s_g55s` | V5S,L11S,S53A,G55S,E57L,V99I,E102Q | 3.06 | 0.87 | 0.731231 | 0.902113 | 0.88 | 5.17614 | 0 | 0.6121 | T | 2 | 0.521739 | 0.67 | 8 | 0.38 | 47.83 | `reward-r1U1` |
| `rb2_p3_g16s_g42s` | V5S,G16S,G42S,S53A,E57L,A75S,V99I,E102Q | 3.27 | 0.87 | 0.716662 | 0.9009 | 0.87 | 5.36782 | 0 | 0.6733 | T | 1 | 0.65 | 0.67 | 6 | 0.38 | 50 | `reward-r1U1b` |
| `rb2_p3_l11s` | V5S,L11S,S53A,E57L,A75S,V99I,E102Q | 3.08 | 0.86 | 0.713538 | 0.902758 | 0.87 | 5.19955 | 0 | 0.6477 | T | 1 | 0.636364 | 0.67 | 5 | 0.38 | 50 | `reward-r1U1b` |
| `rb2_p3_l11s_g55s` | V5S,L11S,S53A,G55S,E57L,A75S,V99I,E102Q | 2.98 | 0.86 | 0.699543 | 0.907991 | 0.88 | 5.02148 | 0 | 0.6469 | T | 1 | 0.578947 | 0.65 | 5 | 0.35 | 52.63 | `reward-r1U1b` |
| `rb1_c10_g15s` | c10_e101q(125aa) + G15S | 1.53 | 0.84 | 0.693755 | 0.880225 | 0.85 | 6.63227 | 0 | 0.5361 | T | 4 | 0.578947 | 0.67 | 4 | 0.35 | 63.16 | `reward-r1U2` |
| `rb1_c10_g42s` | c10_e101q(125aa) + G42S | 2.67 | 0.85 | 0.704908 | 0.889558 | 0.86 | 6.33611 | 0 | 0.5551 | T | 4 | 0.631579 | 0.71 | 4 | 0.32 | 63.16 | `reward-r1U2` |
| `rb1_c10_g55s` | c10_e101q(125aa) + G55S | 1.63 | 0.83 | 0.681056 | 0.882635 | 0.85 | 6.4976 | 0 | 0.582 | T | 5 | 0.65 | 0.65 | 4 | 0.33 | 60 | `reward-r1U2` |
| `rb1_c10_g65s` | c10_e101q(125aa) + G65S | 1.73 | 0.83 | 0.667018 | 0.87443 | 0.84 | 6.80898 | 0 | 0.511 | T | 5 | 0.619048 | 0.68 | 3 | 0.31 | 57.14 | `reward-r1U2` |
| `rb1_c10_y79s` | c10_e101q(125aa) + Y79S | 1.71 | 0.84 | 0.689409 | 0.883094 | 0.85 | 6.56316 | 0 | 0.6079 | T | 5 | 0.652174 | 0.68 | 4 | 0.34 | 52.17 | `reward-r1U2` |
| `e52a_a14s` | A14S,E52A,E57L,A75S,V99I,E102Q | 3.25 | 0.87 | 0.703029 | 0.90173 | 0.88 | 5.31252 | 0 | 0.6576 | T | 1 | 0.619048 | 0.64 | 7 | 0.39 | 47.62 | `reward-r2A` |
| `e52a_g15s` | G15S,E52A,E57L,A75S,V99I,E102Q | 4.52 | 0.83 | 0.675313 | 0.867865 | 0.86 | 6.38851 | 0 | 0.6126 | T | 2 | 0.652174 | 0.65 | 9 | 0.4 | 47.83 | `reward-r2A` |
| `e52a_g16s` | G16S,E52A,E57L,A75S,V99I,E102Q | 3.36 | 0.87 | 0.698145 | 0.898501 | 0.87 | 5.53797 | 0 | 0.6628 | T | 2 | 0.578947 | 0.66 | 5 | 0.4 | 52.63 | `reward-r2A` |
| `e52a_y80s` | E52A,E57L,A75S,Y80S,V99I,E102Q | 3.37 | 0.87 | 0.704107 | 0.89357 | 0.87 | 5.79933 | 0 | 0.6754 | T | 2 | 0.631579 | 0.71 | 8 | 0.38 | 52.63 | `reward-r2A` |
| `p3_g15s_a114s` | V5S,G15S,S53A,E57L,A75S,V99I,E102Q,A114S | 4.48 | 0.82 | 0.697031 | 0.875399 | 0.87 | 6.235 | 0 | 0.5967 | T | 2 | 0.571429 | 0.68 | 8 | 0.36 | 52.38 | `reward-r2A` |
| `pv_a114s_g15s` | V5S,G15S,S53A,E57L,V99I,E102Q,A114S | 3.03 | 0.85 | 0.694552 | 0.899237 | 0.87 | 5.46691 | 0 | 0.6298 | T | 2 | 0.6 | 0.69 | 7 | 0.37 | 50 | `reward-r2B` |
| `pv_a114s_g16s` | V5S,G16S,S53A,E57L,V99I,E102Q,A114S | 2.9 | 0.86 | 0.709971 | 0.904453 | 0.87 | 5.21855 | 0 | 0.6581 | T | 2 | 0.631579 | 0.68 | 7 | 0.37 | 52.63 | `reward-r2B` |
| `pv_a114s_g42s` | V5S,G42S,S53A,E57L,V99I,E102Q,A114S | 3.02 | 0.81 | 0.609686 | 0.876348 | 0.86 | 5.95094 | 0 | 0.4581 | T | 2 | 0.578947 | 0.65 | 7 | 0.38 | 47.37 | `reward-r2B` |
| `pv_a114s_g66s` | V5S,S53A,E57L,G66S,V99I,E102Q,A114S | 3.59 | 0.85 | 0.680267 | 0.895426 | 0.87 | 5.48983 | 0 | 0.5683 | T | 2 | 0.619048 | 0.65 | 6 | 0.38 | 52.38 | `reward-r2B` |
| `k43m_g16s` | G16S,K43M,E57L,A75S,V99I,E102Q | 1.31 | 0.88 | 0.751599 | 0.905004 | 0.88 | 5.18222 | 0 | 0.7133 | T | 1 | 0.578947 | 0.61 | 7 | 0.39 | 47.37 | `reward-r3A` |
| `t03_s53a` | L11Q,S53A,E57L,V99I,E102Q | 1.43 | 0.87 | 0.715694 | 0.903037 | 0.87 | 5.15711 | 0 | 0.6672 | T | 2 | 0.6 | 0.7 | 7 | 0.39 | 50 | `reward-r3A` |
| `t11_s53a` | S53A,E57L,Y80T,V99I,E102Q | 1.57 | 0.86 | 0.702551 | 0.89436 | 0.87 | 5.52929 | 0 | 0.6106 | T | 1 | 0.52381 | 0.63 | 5 | 0.4 | 52.38 | `reward-r3A` |
| `e52a_a114s_s53a` | E52A,S53A,E57L,A75S,V99I,E102Q,A114S | 3.08 | 0.86 | 0.698681 | 0.896543 | 0.87 | 5.49777 | 0 | 0.636 | T | 1 | 0.619048 | 0.66 | 7 | 0.4 | 52.38 | `reward-r3B` |
| `fw002_g16s` | V5T,G16S,E57L,V93T,V99I,E102Q,V104T | 1.66 | 0.86 | 0.720986 | 0.904496 | 0.88 | 5.09738 | 0 | 0.6756 | T | 1 | 0.65 | 0.65 | 7 | 0.36 | 45 | `reward-r3B` |
| `l11s_s53a_a114s` | L11S,S53A,E57L,V99I,E102Q,A114S | 2.91 | 0.87 | 0.717435 | 0.901431 | 0.87 | 5.29284 | 0 | 0.6537 | T | 2 | 0.6 | 0.68 | 5 | 0.38 | 50 | `reward-r4A` |
| `c10_g15s_a23s` | c10_e101q(125aa) + G15S,A23S | 2.06 | 0.84 | 0.691632 | 0.879469 | 0.85 | 6.52025 | 0 | 0.5696 | T | 5 | 0.636364 | 0.72 | 5 | 0.32 | 54.55 | `reward-r4B` |
| `l11s_g15s_s53a_a114s` | L11S,G15S,S53A,E57L,V99I,E102Q,A114S | 3.02 | 0.87 | 0.732789 | 0.903918 | 0.88 | 5.23765 | 0 | 0.6654 | T | 1 | 0.65 | 0.65 | 5 | 0.37 | 50 | `reward-r5A` |
| `t11_s53a_g16s` | G16S,S53A,E57L,Y80T,V99I,E102Q | 1.44 | 0.85 | 0.682887 | 0.899489 | 0.87 | 5.40953 | 0 | 0.6286 | T | 4 | 0.56 | 0.61 | 9 | 0.4 | 48 | `reward-r5A` |
| `e52a_a114s_g16s` | G16S,E52A,E57L,A75S,V99I,E102Q,A114S | 3.42 | 0.88 | 0.724992 | 0.901022 | 0.87 | 5.47225 | 0 | 0.6864 | T | 3 | 0.6 | 0.66 | 6 | 0.38 | 50 | `reward-r6A` |
| `k43m_s53a_a114s` | K43M,S53A,E57L,A75S,V99I,E102Q,A114S | 1.68 | 0.86 | 0.71079 | 0.902086 | 0.87 | 5.28341 | 0 | 0.6608 | T | 2 | 0.545455 | 0.62 | 5 | 0.4 | 54.55 | `reward-r6A` |
| `rb1_pv_y80s` | V5S,S53A,E57L,Y80S,V99I,E102Q | 2.87 | 0.86 | 0.70459 | 0.895368 | 0.87 | 5.45722 | 0 | 0.6518 | T | 1 | 0.619048 | 0.61 | 5 | 0.38 | 47.62 | `reward-retry2` |

（命中历史 37 条目录的 15/15：0 条。）

### 2.1 跨路线复现（如实标注，不重复计数）

| 本 worker id | 路线 A id | 序列（114 aa） | 同一序列？ | 两路线 fresh 指标是否逐位一致？ |
|---|---|---|---|---|
| `k43m_g16s` | `MA-w4K43M-G16S`（`workers/routeA-genanchor/reward-main-C/`） | K43M,G16S,E57L,A75S,V99I,E102Q | 是（逐位相同） | 是：ipTM 0.88 / ipSAE 0.751599 / sc_rmsd 1.31 / surfH 0.39 / ifH 47.37 全部相同 |

→ 两条**独立路线**用**不同的 design.pdb**（路线 B 在我目录 `designs/k43m_g16s/`，路线 A 在其 `designs/`）得到**同一序列**，且 fresh AF3 指标逐位一致。
  这既又一次证明 reward 协议确定性，也说明该序列位于「两条路线都容易命中」的稳健区。**统计本 run 命中数时按 1 条计。**

## 3. 近通过台账（13–14/15，含阻塞规则与实测值）

| id | parent -> change | pass | blocking rule | measured value | other key values | dir |
|---|---|---|---|---|---|---|
| `a14s_g15s_g16s` | `rb1_a14s_s53a` + G15S,G16S | 14/15 | sc_rmsd | sc_rmsd=8.0 | sc_rmsd=8.0 external_iptm=0.76 ipsae=0.605391 percent_interface_cdr=0.5454545454545454 interface_shape_comp=0.62 | `reward-r1A` |
| `l11s_e52a` | `pb_l11s` + E52A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=3.01 external_iptm=0.86 ipsae=0.693107 percent_interface_cdr=0.5714285714285714 interface_shape_comp=0.67 | `reward-r1B` |
| `l11s_g15s_s53a` | `pb_l11s` + G15S,S53A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=2.51 external_iptm=0.86 ipsae=0.699564 percent_interface_cdr=0.5909090909090909 interface_shape_comp=0.64 | `reward-r1B` |
| `l11s_s53a` | `pb_l11s` + S53A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=2.73 external_iptm=0.87 ipsae=0.723258 percent_interface_cdr=0.5769230769230769 interface_shape_comp=0.7 | `reward-r1B` |
| `rb2_pv_g42s_g55s` | `pc_pv_s53a` + G42S,G55S | 14/15 | ipsae | ipsae=0.559421 | external_iptm=0.76 ipsae=0.559421 | `reward-r1U1` |
| `rb2_t3_t58i_l11s` | `t3_t58i` + L11S | 14/15 | ipsae | ipsae=0.543992 | external_iptm=0.79 ipsae=0.543992 | `reward-r1U1` |
| `rb2_p3_g42s_g55s` | `pc_p3_s53a_v5s` + G42S,G55S | 14/15 | ipsae | ipsae=0.57598 | external_iptm=0.8 ipsae=0.57598 | `reward-r1U1b` |
| `rb2_p3_l11s_g16s` | `pc_p3_s53a_v5s` + L11S,G16S | 14/15 | interface_shape_comp | interface_shape_comp=0.59 | sc_rmsd=3.12 external_iptm=0.86 ipsae=0.715432 percent_interface_cdr=0.6190476190476191 interface_shape_comp=0.59 | `reward-r1U1b` |
| `rb2_t3_t58i_v5s` | `t3_t58i` + V5S | 14/15 | ipsae | ipsae=0.522763 | external_iptm=0.78 ipsae=0.522763 | `reward-r1U1b` |
| `e52a_a114s` | `pd_e52a` + A114S | 14/15 | interface_hydrophobicity | interface_hydrophobicity=43.48 | sc_rmsd=2.97 external_iptm=0.88 ipsae=0.728271 percent_interface_cdr=0.5652173913043478 interface_shape_comp=0.69 | `reward-r2A` |
| `pv_a114s_l11s` | `rb1_pv_a114s` + L11S | 14/15 | interface_hydrophobicity | interface_hydrophobicity=44.0 | sc_rmsd=2.73 external_iptm=0.86 ipsae=0.70895 percent_interface_cdr=0.6 interface_shape_comp=0.67 | `reward-r2B` |
| `k43m_s53a` | `w4_K43M` + S53A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=1.37 external_iptm=0.86 ipsae=0.697195 percent_interface_cdr=0.5909090909090909 interface_shape_comp=0.69 | `reward-r3A` |
| `w3l_s53a` | `w3L_Q102L` + S53A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.42 | sc_rmsd=1.85 external_iptm=0.83 ipsae=0.644876 percent_interface_cdr=0.6 interface_shape_comp=0.65 | `reward-r3B` |
| `cdr2_v5t` | `cdr2_E51Q_E57Q` + V5T | 14/15 | interface_hydrophobicity | interface_hydrophobicity=37.5 | sc_rmsd=1.35 external_iptm=0.89 ipsae=0.767407 percent_interface_cdr=0.5833333333333334 interface_shape_comp=0.65 | `reward-r3C` |
| `a14s_g15s_g16s_srcseed` | `seed` + A14S,G15S,G16S,S53A,E57L,V99I,E102Q | 14/15 | sc_rmsd | sc_rmsd=7.85 | sc_rmsd=7.85 external_iptm=0.76 ipsae=0.605391 percent_interface_cdr=0.5454545454545454 interface_shape_comp=0.62 | `reward-r5A` |
| `pv_a114s_l11s_e52a` | `pv_a114s_l11s` + E52A | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=2.93 external_iptm=0.88 ipsae=0.739227 percent_interface_cdr=0.5714285714285714 interface_shape_comp=0.68 | `reward-r5A` |
| `rb1_pv_g55s` | `pc_pv_s53a` + G55S | 14/15 | percent_interface_cdr | percent_interface_cdr=0.48 | sc_rmsd=3.05 external_iptm=0.87 ipsae=0.731596 percent_interface_cdr=0.48 interface_shape_comp=0.66 | `reward-retry1` |
| `l11s_e52a_a114s` | `l11s_e52a` + A114S | 14/15 | surface_hydrophobicity | surface_hydrophobicity=0.41 | sc_rmsd=2.97 external_iptm=0.88 ipsae=0.73593 percent_interface_cdr=0.5909090909090909 interface_shape_comp=0.71 | `reward-retry2` |
| `a14s_g15s_l11s` | `rb1_a14s_s53a` + L11S,G15S | 13/15 | sc_rmsd,interface_hydrophobicity | sc_rmsd=7.88; interface_hydrophobicity=41.67 | sc_rmsd=7.88 external_iptm=0.85 ipsae=0.699869 percent_interface_cdr=0.5833333333333334 interface_shape_comp=0.74 | `reward-r1A` |
| `rb2_pv_l11s_g16s_g55s` | `pc_pv_s53a` + L11S,G16S,G55S | 13/15 | sc_rmsd,surface_hydrophobicity | sc_rmsd=6.35; surface_hydrophobicity=0.41 | sc_rmsd=6.35 external_iptm=0.79 ipsae=0.612994 percent_interface_cdr=0.6 interface_shape_comp=0.67 | `reward-r1U1` |
| `t11_g16s` | `s001fix_011` + G16S | 13/15 | surface_hydrophobicity,interface_hydrophobicity | surface_hydrophobicity=0.41; interface_hydrophobicity=41.67 | sc_rmsd=1.54 external_iptm=0.86 ipsae=0.698528 percent_interface_cdr=0.5416666666666666 interface_shape_comp=0.71 | `reward-r3A` |
| `fw002_s53a` | `fw_002` + S53A | 13/15 | external_iptm,ipsae | external_iptm=0.74; ipsae=0.5258 | external_iptm=0.74 ipsae=0.5258 | `reward-r3B` |
| `s005_g16s` | `ssparse_005` + G16S | 13/15 | surface_hydrophobicity,interface_hydrophobicity | surface_hydrophobicity=0.41; interface_hydrophobicity=39.13 | sc_rmsd=1.49 external_iptm=0.87 ipsae=0.718597 percent_interface_cdr=0.5652173913043478 interface_shape_comp=0.68 | `reward-r3B` |
| `a14s_g15s_l11s_srcseed` | `seed` + L11S,A14S,G15S,S53A,E57L,V99I,E102Q | 13/15 | sc_rmsd,interface_hydrophobicity | sc_rmsd=7.8; interface_hydrophobicity=41.67 | sc_rmsd=7.8 external_iptm=0.85 ipsae=0.699869 percent_interface_cdr=0.5833333333333334 interface_shape_comp=0.74 | `reward-retry1` |

### 3.1 由近通过/历史父本转化成的 15/15（父本 -> 本 run 改动 -> 结果）

| 父本（父本自身状态） | 本 run 改动 | 新候选 | 新 surfH | 新 ifH | 新 ipSAE |
|---|---|---|---|---|---|
| 同批 14/15（surfH 0.42 挂） | A114S | `a14s_a114s` | 0.38 | 50.0 | 0.707706 |
| 同批 14/15（surfH 0.42 挂） | L11S,A114S | `a14s_a114s_l11s` | 0.38 | 46.15 | 0.721665 |
| 历史 14/15（ifH 40.0 挂） | E52A,S53A | `l11s_s53a_e52a` | 0.4 | 52.38 | 0.688697 |
| 历史 15/15 | G16S,G42S | `rb2_pv_g16s_g42s` | 0.39 | 47.83 | 0.685387 |
| 历史 15/15 | L11S,G55S | `rb2_pv_l11s_g55s` | 0.38 | 47.83 | 0.731231 |
| 历史 15/15 | G16S,G42S | `rb2_p3_g16s_g42s` | 0.38 | 50.0 | 0.716662 |
| 历史 15/15 | L11S | `rb2_p3_l11s` | 0.38 | 50.0 | 0.713538 |
| 历史 15/15 | L11S,G55S | `rb2_p3_l11s_g55s` | 0.35 | 52.63 | 0.699543 |
| 历史 14/15（surfH 0.41 挂） | A14S | `e52a_a14s` | 0.39 | 47.62 | 0.703029 |
| 历史 14/15（surfH 0.41 挂） | G15S | `e52a_g15s` | 0.4 | 47.83 | 0.675313 |
| 历史 14/15（surfH 0.41 挂） | G16S | `e52a_g16s` | 0.4 | 52.63 | 0.698145 |
| 历史 14/15（surfH 0.41 挂） | Y80S | `e52a_y80s` | 0.38 | 52.63 | 0.704107 |
| 同批 15/15（历史目录） | A114S | `p3_g15s_a114s` | 0.36 | 52.38 | 0.697031 |
| 同批 15/15（历史目录） | G15S | `pv_a114s_g15s` | 0.37 | 50.0 | 0.694552 |
| 同批 15/15（历史目录） | G16S | `pv_a114s_g16s` | 0.37 | 52.63 | 0.709971 |
| 同批 15/15（历史目录） | G42S | `pv_a114s_g42s` | 0.38 | 47.37 | 0.609686 |
| 同批 15/15（历史目录） | G66S | `pv_a114s_g66s` | 0.38 | 52.38 | 0.680267 |
| 历史 15/15（ifH 45.0） | G16S | `k43m_g16s` | 0.39 | 47.37 | 0.751599 |
| 历史 15/15（ifH 47.62） | S53A | `t03_s53a` | 0.39 | 50.0 | 0.715694 |
| 历史 15/15（ifH 45.0, surfH 0.38） | S53A | `t11_s53a` | 0.4 | 52.38 | 0.702551 |
| e52a_a114s | S53A | `e52a_a114s_s53a` | 0.4 | 52.38 | 0.698681 |
| 历史 15/15（surfH 0.34） | G16S | `fw002_g16s` | 0.36 | 45.0 | 0.720986 |
| 本 run 14/15（surfH 0.41 挂） | A114S | `l11s_s53a_a114s` | 0.38 | 50.0 | 0.717435 |
| l11s_g15s_s53a | A114S | `l11s_g15s_s53a_a114s` | 0.37 | 50.0 | 0.732789 |
| t11_s53a | G16S | `t11_s53a_g16s` | 0.4 | 48.0 | 0.682887 |
| e52a_a114s | G16S | `e52a_a114s_g16s` | 0.38 | 50.0 | 0.724992 |
| k43m_s53a | A114S | `k43m_s53a_a114s` | 0.4 | 54.55 | 0.71079 |
| 历史 15/15 | Y80S | `rb1_pv_y80s` | 0.38 | 47.62 | 0.70459 |
| 历史 15/15（第二家族） | G15S | `rb1_c10_g15s` | 0.35 | 63.16 | 0.693755 |
| 历史 15/15（第二家族） | G42S | `rb1_c10_g42s` | 0.32 | 63.16 | 0.704908 |
| 历史 15/15（第二家族） | G55S | `rb1_c10_g55s` | 0.33 | 60.0 | 0.681056 |
| 历史 15/15（第二家族） | G65S | `rb1_c10_g65s` | 0.31 | 57.14 | 0.667018 |
| 历史 15/15（第二家族） | Y79S | `rb1_c10_y79s` | 0.34 | 52.17 | 0.689409 |
| 同批 15/15（历史目录, 125 aa） | G15S | `c10_g15s_a23s` | 0.32 | 54.55 | 0.691632 |

## 4. 始终过不去的规则及原因（可复核负面结论）
- **`ipsae`（阈值 ≥0.6）——本批唯一系统性过不去的规则。** 证据：
  - `rb2_pv_g42s_g55s` ipSAE 0.5594（ipTM 0.76）、`rb2_t3_t58i_l11s` ipSAE 0.5440（ipTM 0.79）、`rb2_p3_g42s_g55s` ipSAE 0.5760（ipTM 0.80）、历史 `t3_t58i` ipSAE 0.4826（ipTM 0.87）。
  - 形态：这些候选 `ipTM` 都在 0.76–0.87（不算崩），但 `ipSAE` 掉到 0.48–0.58。`ipSAE` 是对**界面 PAE** 敏感的量；在 114 aa 小体系里只要界面变松一点点（G55S/G42S/L11S 这类框架改动恰好落在界面边缘），`ipSAE` 就掉。
  - 因此 `ipSAE` 与「界面疏水化提高 ifH」往往是**反相关**：把界面做得更疏水/更贴合会改变界面 PAE 分布，代价是 `ipSAE`。当前粒度（单点、无梯度优化）无法同时最大化两者 → 这是本工具的**方法论上限**，不是随机波动。
  - 保留原始记录：`reward-r1U1/metrics.json`（`rb2_pv_g42s_g55s`、`rb2_t3_t58i_l11s`）、`reward-r1U1b/metrics.json`（`rb2_p3_g42s_g55s`）。
- **`surface_hydrophobicity`（≤0.40）与 `interface_hydrophobicity`（≥45）是一对硬耦合。**
  在 114 aa 体系里分母只有 ~64–66 个 surface 残基，判据是「≤0.40 / ≥45」，即**整数计数**：`27/66=0.409` 挂、`26/66=0.394` 过（差 1 个暴露疏水）；`ifH` 同理差 1 个界面疏水。
  所以过线需要「界面疏水化 + 非界面暴露疏水→极性」两条**正交**叠加，单独做任一条都差 1 个计数（§3 台账里 `surfH 0.41–0.42` 与 `ifH 37.5–44.0` 的单卡条目都是这一档）。
- **`sc_rmsd`（<6.0）可作为独立失败项出现**（`a14s_g15s` 12/15、`a14s_g15s_l11s` 13/15、`a14s_g15s_g16s` 14/15）：ipTM/ipSAE 都不差，但 design 骨架与预测不符。
- **`percent_interface_cdr`（≥0.5）**：本 run 复现了历史 `mc_g55s` 的形态——`rb1_pv_g55s`（V5S,S53A,E57L,V99I,E102Q,G55S）测到 %CDR 0.48、surfH 0.40、ifH 48.0、ipSAE 0.7316（独立测两次逐位一致）。
  要让一个**非 CDR** 界面残基退出 4 Å 界面（或让 CDR 残基多接触）会同时扰动 `ifH`/`surfH`/`interface_shape_comp`，无法用单点预测；本 run 判定为**低性价比**，未强追。另有 `rb1_c10_g10s` %CDR 0.4545（同时 sc_rmsd 19.99 → 姿态/骨架也坏）。

### 4.1 失败/未过线的形态分类（全部已评分候选，n=73）

| 形态 | 计数 | 说明 |
|---|---|---|
| 姿态塌陷 (ipTM<0.5, ipSAE~0) | 11 | `rb2_p3_g16s_g55s`, `s005_s53a`, `a14s_g15s_a114s`, `rb2_p3_g15s_g55s`, `rb2_pv_g15s_g42s`, `rb2_pv_g15s_g55s`, `rb2_pv_l11s_g15s_g42s`, `p3_g15s_g16s` … |
| 其他组合 | 9 | `rb2_p3_l11s_g16s`, `rb1_pv_g55s`, `a14s_g15s_l11s`, `rb2_pv_l11s_g16s_g55s`, `a14s_g15s_l11s_srcseed`, `a14s_g15s`, `rb1_c10_g10s`, `rb1_h54f_s53a_v5s` … |
| surfH 单卡 (0.41-0.42) | 7 | `l11s_e52a`, `l11s_g15s_s53a`, `l11s_s53a`, `k43m_s53a`, `w3l_s53a`, `pv_a114s_l11s_e52a`, `l11s_e52a_a114s` |
| ipSAE 单卡 (0.48-0.62) | 4 | `rb2_pv_g42s_g55s`, `rb2_t3_t58i_l11s`, `rb2_p3_g42s_g55s`, `rb2_t3_t58i_v5s` |
| ifH 单卡 (37-44) | 3 | `e52a_a114s`, `pv_a114s_l11s`, `cdr2_v5t` |
| sc_rmsd 单卡 (design/预测骨架不吻合) | 2 | `a14s_g15s_g16s`, `a14s_g15s_g16s_srcseed` |
| surfH+ifH 双卡 | 2 | `t11_g16s`, `s005_g16s` |
| 轻中度姿态退化 (ipTM 0.74-0.79) | 1 | `fw002_s53a` |

## 5. 环境/工具记录（如实）
| 项 | 值 |
|---|---|
| GPU 竞争 | 本机同批有 ~10 个 cfl1 run + 多个其他 run 并发；`assets/locks/gpu-GPU-node002-*.lock` 8 张卡里 7 张被别的 run 持有而显存空闲 → 我的 reward 长时间 `waiting_gpu` |
| 处理 | 按 task-01 §5：复制 `/run/kangti-context.json` → `context-local.json`，**只改 `host`** 为本容器 hostname（`c118553910d8`），用 `--context` 调用。未改 `RUN/context.json` |
| 一次进程被杀 | 第一次启动的 4 个调用（attempt-01）被我 kill（换 namespace），其中 `reward-r1U1/attempt-01` 里留下 7 条 `RuntimeError: AF3 cancelled` 记录。这不是负结果，已在 `reward-r1U1b/` 重跑 |
| `minimum_free_gpu_mb=20000` | 单张 4090 上每个 AF3 进程 ~4.5 GB，故显存门限实际限定每卡 1 个 job，并发受限于 8 |
| **numbering 子进程超时（非科学负结果）** | 5 条候选（`rb2_t3_t58i_v5s`,`rb1_pv_g55s`,`rb1_pv_y80s`,`l11s_e52a_a114s`,`a14s_g15s_l11s_srcseed`）报 `ValueError: Sequence numbering failed`；查 `candidates/<id>/numbering-process/process.json` 是 `status: timeout`（elapsed 227 s，torch-CPU anarcii 在 15 路并发下被 CPU 饿死）。已在低负载下用 `reward-retry2/` 重跑 |
| reward 协议 | 确定性（同序列重测逐位一致），单条 ~2–6 min（本 run 实测 2–5 min） |
| 可复现性（协议确定性） | 同一序列在两个独立 `--output` 目录各测一次，指标逐位一致（例：`rb1_pv_g55s` sc_rmsd 3.05/ipSAE 0.731596/%CDR 0.48；`rb2_t3_t58i_v5s` ipSAE 0.522763；`a14s_g15s_l11s_srcseed` sc_rmsd 7.80）——见 §7 目录列表 |
| 完整性校验 | 所有已评分候选的 `designs/<id>/design.pdb` sha256 == metrics 里记录的 `design_sha256`；无任何 `design.pdb` 与 `prediction.pdb` 相同 |

## 6. 证据文件路径
- 候选定义：`candidates-r1A.json`(6) `candidates-r1B.json`(4) `candidates-r1U1.json`(16) `candidates-r1U1b.json`(7) `candidates-r1U2.json`(9) `candidates-r2A/B.json`(6+6) `candidates-r3A/B/C.json`(6+6+3) `candidates-r4A/B.json` `candidates-r5A.json` `candidates-unscored.json`(25)
- 设计结构：`designs/<id>/design.pdb` + `designs/<id>/design.design.json` + `result.json`（原始设计，先于评分存在；本 run 新生成 60+ 条，另 25 条为 wave1-001 预建未评分的复制品）
- 评分产物：`reward-<tag>/metrics.json`、`reward-<tag>/request.json`、`reward-<tag>/reward-report.json`、`reward-<tag>/candidates/<id>/{design.pdb,prediction.pdb,geometry/relaxed.pdb,ipsae/,numbering.json}`
- 复算脚本：`scripts/surface_probe.py`、`scripts/iface_res.py`、`scripts/eval_rules.py`、`scripts/sequtil.py`、`scripts/report.py`、`scripts/build_tables.py`、`scripts/md_tables.py`
- 汇总表：`tables-15of15.md`（新指纹 15/15 全指标）、`tables-full.md`（全部已评分候选 × 15 项）
- 父本来源：`sources/`（每个父本 `design.pdb` 的只读副本）

## 7. 每个 reward 调用的状态
| dir | 提交候选数 | 已评分 | 空/错误 | 最后 attempt 状态 | GPU |
|---|---|---|---|---|---|
| `reward-r1A` | 6 | 6 | 0 | completed | 6 |
| `reward-r1B` | 4 | 4 | 0 | completed | 3 |
| `reward-r1U1` | 16 | 9 | 7 | completed | 5 |
| `reward-r1U1b` | 7 | 7 | 0 | completed | 3 |
| `reward-r1U2` | 9 | 7 | 2 | completed | 0 |
| `reward-r2A` | 6 | 6 | 0 | completed | 4 |
| `reward-r2B` | 6 | 6 | 0 | completed | 7 |
| `reward-r3A` | 6 | 6 | 0 | completed | 5 |
| `reward-r3B` | 6 | 6 | 0 | completed | 4 |
| `reward-r3C` | 3 | 3 | 0 | completed | 2 |
| `reward-r4A` | 2 | 1 | 1 | completed | 0 |
| `reward-r4B` | 3 | 2 | 1 | completed | 7 |
| `reward-r5A` | 4 | 4 | 0 | completed | 7 |
| `reward-r6A` | 2 | 2 | 0 | completed | 5 |
| `reward-retry1` | 3 | 2 | 1 | completed | 0 |
| `reward-retry2` | 5 | 5 | 0 | completed | 1 |

## 8. 下一步建议
1. **判定新指纹以 `workers/_coordinator/hist-15of15.json` 为准**（37 条），不要再用任何 run 的 `summary.tsv`。
2. 把 §2 的 34 条新指纹写进本 run 的最终候选池；第二家族（125 aa c10）有 6 条且 `surfH 0.31–0.35` 余量最厚，是多样性首选。
3. **不要再用「安全位点白名单」直接批量叠加**：位点安全性父本特异（G55S 三种父本三种结果），必须一位点一次 reward 实测。
4. `ipsae`（0.48–0.58 那一档）建议换更细粒度的界面优化（例如宽松松弛 + 界面 repack），或直接放弃这一档形态；单点序列扰动在当前工具里过不去。
5. 若要提高 `ifH` 又不抬 `surfH`，优先「**界面疏水化（S53A/E52A）+ 非界面 A114S/G16S/G42S/G15S 极化**」这一对正交组合；本 run 的新 15/15 基本都是这个套路。

