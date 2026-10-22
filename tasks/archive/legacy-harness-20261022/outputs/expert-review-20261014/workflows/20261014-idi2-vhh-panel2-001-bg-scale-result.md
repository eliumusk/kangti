# result — workers/bg-scale（IDI2 / VHH，BoltzGen seed-cognate 短窗生成式放大，panel2-001）

_生成于 2026-10-14 04:30:00 UTC。_

## 0. 结论摘要
- 本次 run 新生成（BoltzGen `nanobody-anything`，只跑 `--steps design`）：raw cif **53**（4 条窗口，含 2 条被 OOM 中断的窗口的部分产物）；
  另按任务允许的做法，把旧 run `20261013-idi2-vhh-panel2-004/workers/bg-scale` 中 **94 条「已设计但从未评分」** 的原始 BoltzGen 设计导入（id 前缀 `hist-`，来源逐条记录在 `candidate-provenance-all.json`）。
- 候选池：**139** 条 unique 序列（含本轮 8 条 round-2 单点突变体）。
- 已评分：**44**；其中 **15/15 = 8**，**14/15 = 17**，其余 19。
- 全部为 fresh AF3 + PyRosetta 的 15 项**结构筛选**指标，**不是**实验结合证据。
- 命中率：已评 44 条里 **>=14/15 共 25 条（57%）**；
  `115..121` 窗口 12 条已评中 11 条 >=14/15（6 条 15/15），是本批最高产的窗口。

## 1. 做了什么
- 工具：BoltzGen `nanobody-anything`（`--use_kernels false`、`--cache assets/models/boltzgen`、`--steps design`）。
  只用 `<step>/intermediate_designs/*.cif` 作为设计坐标；inverse_folding / before_refolding 产物（含 `(0,0,0)` 占位侧链）**从未使用**。
- seed-cognate 骨架 = `targets/idi2/seed-complex.pdb` chain B，窗口内长度不变；抗原 chain A + 热点 A177/184/187 由 `design-*.yaml` 指定。
- 契约：`prepare_candidates.py`（沿用 panel2-003/004 的转换脚本）把每个 cif 转成单 model、A 链在前的严格 A/B PDB；送评前逐条校验（1 model / A=233 aa 1..233 / B=134 aa / B 序列与候选 JSON 一致）。
- round-2：对 14/15 母本（只差 `interface_hydrophobicity`）做**单点界面位点**突变，用内置 Rosetta `design`（mutate_residue + 6 Å repack）在母本自己的 BoltzGen 设计骨架上建结构（`build_mutants.py`）——没有任何预测结构被回填成设计。

## 2. 窗口产出与命中
| window tag | 1-based 窗口 | 本轮 raw cif | unique 候选 | 已评 | 15/15 | 14/15 |
|---|---|---|---|---|---|---|
| `bgw115` | 115..121 | 22 | 12 | 12 | 6 | 5 |
| `bgw114` | 114..120 | 16 | 14 | 14 | 1 | 5 |
| `bgc2a` | 51..56 | 8 | 6 | 6 | 1 | 2 |
| `bgw116` | 116..122 | 7 | 5 | 5 | 0 | 5 |
| `hist-bgw108` | 108..113 | —(旧 run 产物) | 16 | 0 | 0 | 0 |
| `hist-bgw109` | 109..115 | —(旧 run 产物) | 16 | 0 | 0 | 0 |
| `hist-bgw110` | 110..116 | —(旧 run 产物) | 15 | 0 | 0 | 0 |
| `hist-bgw111` | 111..117 | —(旧 run 产物) | 14 | 0 | 0 | 0 |
| `hist-bgw112` | 112..118 | —(旧 run 产物) | 16 | 0 | 0 | 0 |
| `hist-bgw113` | 113..119 | —(旧 run 产物) | 7 | 1 | 0 | 0 |
| `hist-bgw117` | 117..123 | —(旧 run 产物) | 5 | 1 | 0 | 0 |
| `hist-bgw118` | 118..123 | —(旧 run 产物) | 5 | 0 | 0 | 0 |
| `r20` | 115..121 | — | 4 | 3 | 0 | 0 |
| `r21` | 115..121 | — | 4 | 2 | 0 | 0 |
| **合计** | | 53 | 139 | 44 | 8 | 17 |

> `hist-bgw1xx` = 旧 run 的原始 BoltzGen 设计（该 run 从未评分）；`r20/r21` = round-2 单点突变体（窗口同 115..121）。

## 3. 15/15 清单
| id | arm | 相对 seed 突变 | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | pdockq2 | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `bgc2a_design-c2a_04` | bgc2a | D54S, G56S | 0.86 | 5.8317613168113205 | 1.83 | 0.728803 | 47.06 | 0.32 | 0.8328 | `reward-7` |
| `bgw114_design-w114_00` | bgw114 | F114Y, E116L, T118P, S120A | 0.87 | 5.9279644217419385 | 2.92 | 0.75209 | 47.37 | 0.38 | 0.8418 | `reward-90` |
| `bgw115_design-w115_00` | bgw115 | T118P, S119A, S120A, W121F | 0.89 | 5.558078981951013 | 1.79 | 0.778365 | 47.06 | 0.38 | 0.8829 | `reward-91` |
| `bgw115_design-w115_09` | bgw115 | T118E, S119A, S120A, W121F | 0.88 | 5.5623606976070805 | 1.81 | 0.781095 | 50.0 | 0.36 | 0.8778 | `reward-2` |
| `bgw115_design-w115_12` | bgw115 | E116S, T118S, S119T, S120A, W121F | 0.89 | 5.5653720793828745 | 2.05 | 0.781731 | 47.37 | 0.34 | 0.8451 | `reward-3` |
| `bgw115_design-w115_3` | bgw115 | E116L, T118E, S120A, W121F | 0.88 | 5.755226484716643 | 1.7 | 0.777444 | 47.37 | 0.34 | 0.871 | `reward-90` |
| `bgw115_design-w115_4` | bgw115 | E116S, K117R, T118P, S120A, W121F | 0.9 | 5.335484709219015 | 2.0 | 0.806956 | 50.0 | 0.35 | 0.8754 | `reward-90` |
| `bgw115_design-w115_5` | bgw115 | E116L, T118P, S119G, S120A, W121F | 0.88 | 5.753515134866247 | 2.28 | 0.773958 | 47.37 | 0.39 | 0.8684 | `reward-90` |

## 4. 14/15 清单
| id | arm | 相对 seed 突变 | external_iptm | external_pae | sc_rmsd | ipsae | interface_hydrophobicity | surface_hydrophobicity | pdockq2 | reward dir |
|---|---|---|---|---|---|---|---|---|---|---|
| `bgc2a_design-c2a_00` | bgc2a | S53P, G56A | 0.87 | 5.642183103297225 | 1.54 | 0.720386 | 43.75 | 0.33 | 0.8488 | `reward-6` |
| `bgc2a_design-c2a_03` | bgc2a | S53T, D54S, G56S | 0.86 | 6.045400144035519 | 2.46 | 0.726572 | 44.44 | 0.32 | 0.8099 | `reward-7` |
| `bgw114_design-w114_01` | bgw114 | T118E, S120A | 0.89 | 5.562269376118317 | 2.22 | 0.789433 | 44.44 | 0.34 | 0.8876 | `reward-91` |
| `bgw114_design-w114_06` | bgw114 | S120A | 0.89 | 5.849852623451062 | 1.92 | 0.771819 | 44.44 | 0.33 | 0.8789 | `reward-2` |
| `bgw114_design-w114_09` | bgw114 | E116L, T118P, S120A | 0.89 | 5.670198011715879 | 1.6 | 0.782166 | 44.44 | 0.38 | 0.8804 | `reward-3` |
| `bgw114_design-w114_12` | bgw114 | K117R, T118P, S120A | 0.88 | 5.7492556927440255 | 1.95 | 0.759111 | 43.75 | 0.36 | 0.8496 | `reward-4` |
| `bgw114_design-w114_14` | bgw114 | E116K, T118V, S120A | 0.88 | 5.492553957635739 | 2.24 | 0.768628 | 44.44 | 0.36 | 0.8592 | `reward-4` |
| `bgw115_design-w115_0` | bgw115 | T118E, S120A, W121Y | 0.9 | 5.673466281582015 | 2.03 | 0.795602 | 44.44 | 0.35 | 0.892 | `reward-0` |
| `bgw115_design-w115_02` | bgw115 | E116Q, T118E, S120A, W121F | 0.89 | 5.538087742874326 | 1.79 | 0.793209 | 42.11 | 0.34 | 0.8831 | `reward-91` |
| `bgw115_design-w115_08` | bgw115 | E116S, T118P, S120A, W121F | 0.9 | 5.504080511400337 | 1.96 | 0.805283 | 44.44 | 0.36 | 0.8902 | `reward-2` |
| `bgw115_design-w115_1` | bgw115 | T118E, S120A, W121F | 0.89 | 5.79122200031183 | 2.21 | 0.785996 | 44.44 | 0.35 | 0.8869 | `reward-90` |
| `bgw115_design-w115_10` | bgw115 | T118P, S120A, W121F | 0.88 | 5.899339960947071 | 1.78 | 0.765237 | 44.44 | 0.37 | 0.8743 | `reward-92` |
| `bgw116_design-w116_00` | bgw116 | S120A, W121F | 0.89 | 5.400227190045215 | 1.58 | 0.778061 | 44.44 | 0.34 | 0.8771 | `reward-6` |
| `bgw116_design-w116_01` | bgw116 | K117R, T118P, S120G, W121F | 0.87 | 5.917432010037939 | 1.73 | 0.746494 | 41.18 | 0.36 | 0.833 | `reward-6` |
| `bgw116_design-w116_03` | bgw116 | T118D, S120G, W121F | 0.89 | 5.853307991001492 | 2.41 | 0.77337 | 41.18 | 0.35 | 0.8604 | `reward-7` |
| `bgw116_design-w116_04` | bgw116 | T118E, S120G, W121F | 0.88 | 6.07200365285955 | 2.3 | 0.762061 | 43.75 | 0.35 | 0.8574 | `reward-7` |
| `bgw116_design-w116_05` | bgw116 | S120G, W121F | 0.9 | 5.7200365285955055 | 1.84 | 0.789595 | 38.89 | 0.34 | 0.8844 | `reward-7` |

## 5. 其余已评分候选（<14/15）
| id | arm | 未过规则 | 突变 | external_iptm | sc_rmsd | interface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|---|
| `bgc2a_design-c2a_01` | bgc2a | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp | G56K | 0.13 | 22.82 | 46.43 | `reward-6` |
| `bgc2a_design-c2a_02` | bgc2a | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity | S53P, G56S | 0.12 | 22.69 | 40.0 | `reward-6` |
| `bgc2a_design-c2a_05` | bgc2a | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp | G56S | 0.11 | 68.48 | 46.67 | `reward-8` |
| `bgw114_design-w114_02` | bgw114 | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | F114Y, E116T, T118L, S120A | 0.3 | 5.24 | 47.06 | `reward-91` |
| `bgw114_design-w114_05` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr,surface_hydrophobicity,interface_hydrophobicity | T118E, S120G | 0.12 | 23.04 | 41.38 | `reward-92` |
| `bgw114_design-w114_07` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity | T118A, S120A | 0.12 | 23.78 | 73.33 | `reward-92` |
| `bgw114_design-w114_08` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity | F114Y, E116Q, S120A | 0.07 | 50.74 | 40.0 | `reward-3` |
| `bgw114_design-w114_10` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr | T118V, S119G, S120G | 0.13 | 23.82 | 47.06 | `reward-4` |
| `bgw114_design-w114_11` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,surface_hydrophobicity | T118P, S120G | 0.14 | 65.94 | 60.0 | `reward-4` |
| `bgw114_design-w114_13` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,surface_hydrophobicity | E116T, S119G, S120G | 0.12 | 64.15 | 56.25 | `reward-4` |
| `bgw114_design-w114_15` | bgw114 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr | E116L, K117R, T118A, S120G | 0.2 | 23.02 | 50.0 | `reward-5` |
| `bgw115_design-w115_04` | bgw115 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,surface_hydrophobicity | E116Q, T118P, S120A, W121F | 0.09 | 37.74 | 46.43 | `reward-91` |
| `hist-bgw113_design-w113_06` | hist-bgw113 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity | W113F, F114Y, K117R, T118P | 0.09 | 21.83 | 42.11 | `reward-9` |
| `hist-bgw117_design-w117_08` | hist-bgw117 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | T118P, S120G, W121F, Y123L | 0.15 | 22.61 | 37.04 | `reward-9` |
| `r20_K117L` | r20 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity | T118E, S120A, W121Y, K117L | 0.25 | 23.27 | 45.16 | `reward-93` |
| `r20_S119F` | r20 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity | T118E, S120A, W121Y, S119F | 0.1 | 23.89 | 71.43 | `reward-95` |
| `r20_S119L` | r20 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | T118E, S120A, W121Y, S119L | 0.08 | 20.54 | 20.0 | `reward-95` |
| `r21_S119F` | r21 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity | T118E, S120A, W121F, S119F | 0.1 | 23.77 | 52.63 | `reward-95` |
| `r21_S119L` | r21 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | T118E, S120A, W121F, S119L | 0.11 | 25.61 | 44.83 | `reward-95` |

## 5b. round-2 定向迭代（界面位点单点突变）
- 母本：`bgw115_design-w115_0` / `_1`（均 14/15，唯一未过 `interface_hydrophobicity`=44.44）。
- 依据 `analyze_interface.py`：母本 AF3 复合物界面共 18 个 binder 残基、其中 8 个疏水；窗口内两个**极性深接触**位点是 K117（min 2.68 Å）与 S119（min 2.50 Å）。把其中一个换成疏水残基理论上可把 ihb 抬到 9/18=50。
- 结构由内置 Rosetta `design`（mutate_residue + 6 Å repack）在**母本自己的 BoltzGen 设计骨架**上生成，先于评分存在。
| 突变体 | 突变 | 未过规则 | external_iptm | sc_rmsd | interface_hydrophobicity | reward dir |
|---|---|---|---|---|---|---|
| `r20_K117L` | T118E, S120A, W121Y, K117L | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity | 0.25 | 23.27 | 45.16 | `reward-93` |
| `r20_S119F` | T118E, S120A, W121Y, S119F | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity | 0.1 | 23.89 | 71.43 | `reward-95` |
| `r20_S119L` | T118E, S120A, W121Y, S119L | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | 0.08 | 20.54 | 20.0 | `reward-95` |
| `r21_S119F` | T118E, S120A, W121F, S119F | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity | 0.1 | 23.77 | 52.63 | `reward-95` |
| `r21_S119L` | T118E, S120A, W121F, S119L | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity | 0.11 | 25.61 | 44.83 | `reward-95` |
- 结论（阴性）：被评到的界面位点替换体全部丢掉 seed 姿态（K117L ipTM 0.25 / sc_rmsd 23.3；S119L 13 项不过）。
  说明这两处极性接触是母本姿态的承重位点，**单点 ihb 补丁在这条链路上不可行**；要抬 ihb 只能靠生成式采样（115..121 窗口本身就能给出 47–50 的 15/15）。

## 6. 未过指标分布（全部已评分候选）
- interface_hydrophobicity=24, pdockq2=19, external_plddt=19, external_iptm=19, external_ptm=19, external_pae=19, ipsae=19, sc_rmsd=18, percent_interface_cdr=15, interface_shape_comp=13, surface_hydrophobicity=11, cdr3_hotspot_contacts=10, binder_near_hotspot=9
- 14/15 的 17 条中，未过规则 = interface_hydrophobicity

## 7. 错误与处理（如实保留）
- 早期（02:03-02:10）在 3 条 reward 流 + 2 个 BoltzGen 作业并发时，**13 条候选**被容器 32 GiB cgroup 上限 OOM 杀掉：
  `reward-{0,1,2,3}/candidates/*/af3/process/process.json` 记 `status=failed, returncode=-9`（elapsed 仅 ~150 s，不是超时），
  `metrics.json` 里是 `metrics:{}` + `RuntimeError: AF3 failed`。这些记录**保留**在 reward-0..3 里，但**不计入已评分**。
- 处置（feedback-01）：reward 并发降到 2 条流、停掉本轮 BoltzGen 生成、失败候选换新 `--output` 重试
  （`retry.py` -> batch-90/91/92 -> reward-90/91/92）。重试后其中 9 条拿到正式指标（例：`bgw115_design-w115_04` 姿态崩为 <14/15，
  `bgw115_design-w115_10` 得 14/15）；另有 4 条（w114_02/05/07、w115_04）重试后仍是姿态崩，属真实阴性。
- 另：`r20_K117L` 的第一次记录留在 reward-93；把 batch-93 的候选表就地改成只含 S119 后，reward 的续跑校验拒绝复用该目录
  （`ValueError: ... already records a different evaluation`），故改用全新 `reward-95` 跑 S119 突变体；reward-93 为此空转了 5 次（每次 ~4 s，无候选损失）。
- 收尾时仍未拿到指标的候选 0 条（同 id 若有成功记录则不在此列）。

## 8. 环境 / 对入口的偏离
- BoltzGen 入口 `generate.py` 对 boltzgen 要求 `minimum_free_gpu_mb=24000`，本机 4090（24564 MiB）被占时拿不到卡；
  沿用 panel2-003/004 已被允许的 `run_pipeline.py`，用 `src/runtime.py:gpu_lease`（阈值 14000，host 标签 `bg-scale`），
  其余开关/缓存/cwd/清空 PYTHONPATH 与入口完全一致；没有 docker 包装。
- reward context 偏离（`context-reward.json`）：`minimum_free_gpu_mb` 20000→14000、`host`→`bg-scale`、`OMP/OPENBLAS_NUM_THREADS` 4→1、`workspace`/`deadline_unix` 指向本 run。calculator/reward 快照字段未改。
- reward 并发 2 条流（feedback-01 要求：两 worker 合计 ≤4 AF3）。

## 9. 未做完 / 下一步建议
- 候选池远大于 reward 吞吐：池 139 条，只评到 44 条。剩余队列见 `batch-manifest.json`。
- 建议下一步：(1) 继续在 `114..122` 短窗上做生成式采样并保持 2 条 reward 流——本轮 `115..121` 12 条已评里 11 条 >=14/15（6 条 15/15），
  单窗口产量最高；(2) **不要**再用「界面位点换疏水」的单点补丁去补 ihb（round-2 全部丢姿态，见 §5b），ihb 只能靠生成式采样顺手拿到；
  (3) 生成阶段与 reward 不要同时满负荷（内存上限 32 GiB、AF3 单进程 ~5 GB，见 feedback-01）；
  (4) 池里还有 95 条已设计未评分的候选（`hist-*` 及 c2a/w116 余量），续跑只需 `reward_scheduler.py`（2 条流）接着跑 `batch-manifest.json`。
