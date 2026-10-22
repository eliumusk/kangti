# 任务 B：替代固化生成式工具 + BoltzGen CDR1–CDR2 短窗 — IDI2 VHH result（worker `alt-gen2`）

- Run: `20261013-idi2-vhh-panel2-004`，工作目录 `workers/alt-gen2/`；生成窗口＝BoltzGen `scaffold-*.yaml` 的 `design.res_index`（1-based，长度不变）。
- **所有分数都是本批 fresh AF3 推理 + PyRosetta 几何/规则计算的结构筛选指标；不是实验结合、亲和力或功能证据。**
- 送评 PDB 硬合约（单 model、A=抗原 233 aa 在前、B=binder 在后、B 链序列 == 候选 JSON `sequence`）由 `prepare_candidates.py` / `copy` 时逐条校验；所有送评结构都来自生成工具原始产物（BoltzGen diffusion `intermediate_designs/*.cif` 或 RFantibody RF2 输出），
  **没有任何 AF3 预测结构被回填成设计**。

## 0. 一句话结论
- 本 worker 已评分 **56** 条；**15/15 = 7**、**14/15 = 25**、13/15 = 4（`aggregate.json`）。
- 高产路线：**BoltzGen 在 seed cognate 骨架上做 ≤6 残基、不改长度的 CDR2（51..56 / 53..58）与 CDR1（26..31）短窗**；
  14/15 的绝大多数只差 `interface_hydrophobicity`（38.9–44.4 vs 阈值 45）。
- 替代工具：RFantibody 历史候选续评（1 条 13/15）；BindCraft2 本次 0 产物（CPU 让给 reward）；mBER 冒烟 OOM；IgGM 容器内不可用；Germinal 未再尝试。

## 1. 各工具实际尝试与结论

### 1.1 BoltzGen 短窗（主力，贡献全部 15/15 与绝大部分 14/15）
- 命令（自写 runner，**偏离入口**：`gpu_lease` 门槛 24000 → 16000，因 24564 MiB 的 4090 在争用下永远租不到 24000；其余 `--protocol nanobody-anything --use_kernels false`、
  `--cache assets/models/boltzgen`、清空 `PYTHONPATH`、cwd=worker 目录与入口一致）：
  `python3 gen_scheduler.py --arms "c2a=20,c1c=14,..." --max-jobs 2`（第二批 `--max-jobs 1`，第三批 `--max-jobs 2`）。
- 只用 `--steps design`（不跑 folding/ranking）；候选取自 diffusion 产物 `t-<arm>/intermediate_designs/*.cif`。
- 单臂 12–16 designs 耗时 ~5–10 min（视 CPU 争用）；臂内序列去重后唯一率约 25–80%。

### 1.2 RFantibody（续评历史候选；Phase 1.1）
- 复用 panel2-003 `workers/gen-alt/rfdD-candidates.json` 的 28 条 H3 99–105 候选，PDB 复制进本 worker 目录（`structures-rfdD/`），逐条复核 A/B 合约后拆成 `rfdD1/rfdD2-candidates.json`。
- 结果：`reward-rfdD1` 3 条已评分 = 5/15、4/15、**13/15**（`rfD_samples_design_14_dldesign_0`：ipTM 0.88 / pae 5.70 / sc_rmsd 3.04 / ipsae 0.775，只差 `interface_shape_comp` 0.58 与 `interface_hydrophobicity` 44.44）。
- panel2-003 里报错的那条（`rfD_samples_design_11_dldesign_1`）在本 worker 的新 `--output` 下已重算成功（5/15），**本 worker 输出中 E 类（报错/空 metrics）候选 = 0**。
- 22:47 起把 rfdD 排到队列末尾：reward 槽位是稀缺资源，而 CDR2 短窗的 ≥14/15 命中率远高于 99–105（后者触碰界面残基 99–104，AF3 常重折叠）。剩余 25 条可用同命令续跑。

### 1.3 BindCraft2（一次尝试，0 产物）
- 配置：晶体抗原 A 链（`bc2/target_A.pdb`，233 aa，与 context 一致）+ 表位 `177,184,187`、`modality=VHH`、`forced_targeting=false`、
  `max_trajectories=8`、`number_of_final_designs=4`、2 workers（`bc2/worker.py`，gpu_lease 20000，同 panel2-002/003 前例）。
- 实测：2 个 worker 各推进到 trajectory 2 / trajectory 1，**0 accepted designs**；`worker-*.log` 记录 AF2 hallucination + hot-spot/off-paratope 过滤全过程。
- 22:45 主动停止（未写 campaign summary）：两个 AF2 worker 占掉 4 核里的 ~3 核，而 reward 的 PyRosetta geometry 是单线程、且是本批交付的瓶颈（当时单个候选 >9 min）。
  即"时间盒内跑不完就按实际完成轨迹数如实记录"：本次 3 条轨迹起步、0 条产物。

### 1.4 mBER（一次冒烟，OOM）
- 入口 `assets/envs/mber/bin/mber-vhh` 不可执行：`bin/python` 是指向宿主 `/home/fenyi/.local/bin/python` 的悬空软链（"No such file or directory"）。
- 绕行（**偏离**）：容器 python3.12 + `PYTHONPATH=<venv site-packages>:<两个 editable-install 源目录>`（`.pth` 在 PYTHONPATH 下不会被处理，需手动补）→ `import mber_protocols` 与 VHH CLI 均正常。
- 冒烟（`--num-accepted 1 --max-trajectories 2`，热点 A177/A184/A187，gpu_lease 20000，GPU 5）：trajectory 启动、AF 模型初始化成功，随后
  `Precompilation failed ... CUDA_ERROR_OUT_OF_MEMORY`（XLA CUDA-graph 实例化），25 min 时间盒内未产出任何结构（只有空的 `mber-smoke/accepted.csv`）。
  日志 `logs/mber-smoke.log`。按任务只冒烟一次，未重试。

### 1.5 IgGM（环境坏，一次即止）
- `python3 src/generate.py --tool iggm ...` → `FileNotFoundError: Installed entry missing: [...]`；`assets/envs/iggm/bin/python` 指向宿主 python3.10（容器只有 3.12）。与 panel2-003 结论一致，未再深入。

### 1.6 Germinal（本批未做）
- panel2-003 已确证 AF2/XLA jit 编译卡死、25 min 零产物且吃掉一半 CPU；本批优先级给了 BoltzGen 短窗 + reward，未再启动（如实记录为"未尝试"）。

## 2. 窗口 → 产量表（BoltzGen，序列去重后）

| arm | window | designs(cif) | unique candidates | 相对 seed 突变数 | candidates 文件 |
|---|---|---|---|---|---|
| c1a | 26..31 | 14 | 12 | 1-3 | `bgc1a-candidates.json` |
| c1c | 26..30 | 14 | 2 | 1-3 | `bgc1c-candidates.json` |
| c1g | 26..31 | 16 | 5 | 1-4 | `bgc1g-candidates.json` |
| c1h | 28..33 | 16 | 11 | 2-4 | `bgc1h-candidates.json` |
| c2a | 51..56 | 20 | 7 | 1-3 | `bgc2a-candidates.json` |
| c2b | 53..58 | 14 | 9 | 2-4 | `bgc2b-candidates.json` |
| c2b2 | 53..58 | 12 | 6 | 0-3 | `bgc2b2-candidates.json` |
| c2c | 48..53 | 12 | 1 | 0-3 | `bgc2c-candidates.json` |
| c2e | 49..54 | 12 | 3 | 0-2 | `bgc2e-candidates.json` |
| c2g | 51..56 | 16 | 7 | 1-3 | `bgc2g-candidates.json` |
| c2h | 53..58 | 16 | 4 | 2-4 | `bgc2h-candidates.json` |

跨臂二次去重（`dedup_pool.py`，同一序列只保留最高优先窗口）额外剔除 ~17 条重复，避免重复消耗 reward 槽位。

## 3. 15/15 与 14/15 全清单

| candidate id | 通过 | 流 | iptm | pae | sc_rmsd | ipsae | pdockq2 | ihb | sh | hbonds | shape | 未过项 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `bgc1a_design-c1a_01` | 15 | c1a | 0.87 | 5.961 | 1.7 | 0.74 | 0.841 | 46.67 | 0.35 | 8.0 | 0.7 | — |
| `bgc1a_design-c1a_02` | 15 | c1a | 0.87 | 5.888 | 1.71 | 0.75 | 0.852 | 50.0 | 0.34 | 8.0 | 0.71 | — |
| `bgc1a_design-c1a_04` | 15 | c1a | 0.88 | 5.46 | 1.22 | 0.757 | 0.86 | 46.67 | 0.34 | 8.0 | 0.7 | — |
| `bgc1a_design-c1a_12` | 15 | c1a | 0.87 | 5.768 | 2.19 | 0.761 | 0.848 | 47.06 | 0.36 | 8.0 | 0.66 | — |
| `bgc1c_design-c1c_11` | 15 | c1c | 0.89 | 5.791 | 1.59 | 0.777 | 0.859 | 47.06 | 0.35 | 6.0 | 0.67 | — |
| `bgc2a_design-c2a_01` | 15 | c2a | 0.86 | 5.832 | 2.01 | 0.729 | 0.833 | 47.06 | 0.32 | 7.0 | 0.7 | — |
| `bgc2g_design-c2g_00` | 15 | c2g | 0.85 | 5.82 | 1.46 | 0.682 | 0.813 | 46.67 | 0.32 | 7.0 | 0.73 | — |
| `bgc1a_design-c1a_03` | 14 | c1a | 0.88 | 5.883 | 1.59 | 0.764 | 0.857 | 38.89 | 0.33 | 12.0 | 0.71 | interface_hydrophobicity |
| `bgc1a_design-c1a_07` | 14 | c1a | 0.88 | 5.648 | 1.51 | 0.762 | 0.851 | 43.75 | 0.37 | 9.0 | 0.71 | interface_hydrophobicity |
| `bgc1a_design-c1a_08` | 14 | c1a | 0.87 | 5.9 | 2.23 | 0.759 | 0.804 | 38.89 | 0.34 | 11.0 | 0.64 | interface_hydrophobicity |
| `bgc1c_design-c1c_06` | 14 | c1c | 0.88 | 5.853 | 1.7 | 0.758 | 0.852 | 41.18 | 0.36 | 11.0 | 0.66 | interface_hydrophobicity |
| `bgc1g_design-c1g_03` | 14 | c1g | 0.88 | 5.824 | 1.5 | 0.757 | 0.87 | 43.75 | 0.36 | 11.0 | 0.7 | interface_hydrophobicity |
| `bgc1g_design-c1g_10` | 14 | c1g | 0.88 | 5.961 | 1.72 | 0.767 | 0.861 | 43.75 | 0.35 | 9.0 | 0.73 | interface_hydrophobicity |
| `bgc1g_design-c1g_12` | 14 | c1g | 0.89 | 5.693 | 1.64 | 0.776 | 0.869 | 44.44 | 0.35 | 12.0 | 0.62 | interface_hydrophobicity |
| `bgc1h_design-c1h_00` | 14 | c1h | 0.88 | 5.781 | 1.61 | 0.758 | 0.86 | 43.75 | 0.34 | 8.0 | 0.69 | interface_hydrophobicity |
| `bgc2a_design-c2a_04` | 14 | c2a | 0.85 | 5.694 | 1.55 | 0.722 | 0.819 | 41.18 | 0.33 | 7.0 | 0.68 | interface_hydrophobicity |
| `bgc2a_design-c2a_19` | 14 | c2a | 0.81 | 5.927 | 2.39 | 0.675 | 0.755 | 42.11 | 0.32 | 10.0 | 0.66 | interface_hydrophobicity |
| `bgc2b_design-c2b_00` | 14 | c2b | 0.88 | 5.907 | 2.52 | 0.767 | 0.849 | 41.18 | 0.36 | 11.0 | 0.7 | interface_hydrophobicity |
| `bgc2b_design-c2b_02` | 14 | c2b | 0.89 | 5.552 | 1.42 | 0.785 | 0.88 | 41.18 | 0.32 | 9.0 | 0.69 | interface_hydrophobicity |
| `bgc2b_design-c2b_06` | 14 | c2b | 0.87 | 5.845 | 2.39 | 0.756 | 0.832 | 41.18 | 0.36 | 9.0 | 0.74 | interface_hydrophobicity |
| `bgc2b_design-c2b_08` | 14 | c2b | 0.87 | 5.689 | 2.1 | 0.743 | 0.86 | 41.18 | 0.35 | 10.0 | 0.68 | interface_hydrophobicity |
| `bgc2b_design-c2b_10` | 14 | c2b | 0.89 | 5.581 | 1.67 | 0.753 | 0.868 | 43.75 | 0.33 | 8.0 | 0.73 | interface_hydrophobicity |
| `bgc2b_design-c2b_11` | 14 | c2b | 0.89 | 5.641 | 1.61 | 0.774 | 0.869 | 43.75 | 0.33 | 7.0 | 0.74 | interface_hydrophobicity |
| `bgc2b_design-c2b_12` | 14 | c2b | 0.89 | 5.574 | 1.73 | 0.774 | 0.872 | 41.18 | 0.31 | 10.0 | 0.68 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_01` | 14 | c2b2 | 0.89 | 5.618 | 1.72 | 0.782 | 0.869 | 43.75 | 0.31 | 7.0 | 0.7 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_02` | 14 | c2b2 | 0.89 | 5.859 | 1.54 | 0.769 | 0.862 | 38.89 | 0.33 | 12.0 | 0.67 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_09` | 14 | c2b2 | 0.88 | 5.541 | 1.81 | 0.77 | 0.869 | 41.18 | 0.33 | 8.0 | 0.7 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_10` | 14 | c2b2 | 0.89 | 5.594 | 1.92 | 0.77 | 0.87 | 43.75 | 0.33 | 8.0 | 0.71 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_11` | 14 | c2b2 | 0.89 | 5.799 | 1.74 | 0.766 | 0.867 | 44.44 | 0.33 | 7.0 | 0.71 | interface_hydrophobicity |
| `bgc2e_design-c2e_04` | 14 | c2e | 0.87 | 5.767 | 1.78 | 0.733 | 0.853 | 43.75 | 0.34 | 8.0 | 0.71 | interface_hydrophobicity |
| `bgc2g_design-c2g_02` | 14 | c2g | 0.87 | 5.642 | 1.56 | 0.72 | 0.849 | 43.75 | 0.33 | 7.0 | 0.72 | interface_hydrophobicity |
| `bgc2g_design-c2g_08` | 14 | c2g | 0.86 | 6.045 | 1.78 | 0.727 | 0.81 | 44.44 | 0.32 | 6.0 | 0.63 | interface_hydrophobicity |

证据路径：每条 = `workers/alt-gen2/reward-<stream>/metrics.json`（含 `candidates/<id>/af3`、`geometry`、`ipsae`、`numbering.json`）；
设计 PDB = `workers/alt-gen2/designs/<id>.pdb`；provenance = `workers/alt-gen2/candidate-provenance-bg<arm>.json`（源 cif + 突变列表 + PDB sha256）。

## 4. 未过指标分布（已评分候选）

| 规则 | 未过条数 | 阈值 |
|---|---|---|
| interface_hydrophobicity | 44 | ge 45 |
| pdockq2 | 20 | gt 0.23 |
| external_iptm | 20 | ge 0.75 |
| external_ptm | 20 | ge 0.8 |
| external_pae | 20 | lt 8 |
| ipsae | 20 | ge 0.6 |
| sc_rmsd | 19 | lt 6.0 |
| external_plddt | 19 | ge 0.8 |
| interface_shape_comp | 17 | ge 0.6 |
| percent_interface_cdr | 17 | ge 0.5 |
| binder_near_hotspot | 12 | eq True |
| cdr3_hotspot_contacts | 10 | ge 1 |
| surface_hydrophobicity | 4 | le 0.4 |
| interface_hbonds | 1 | ge 3 |

两类失分形态：(a) 保姿态但 `interface_hydrophobicity < 45`（14/15 的主要来源，seed 自身 38.89）；
(b) AF3 把 binder 从 seed 界面重折叠 → pdockq2/ipTM/pae/ipsae/sc_rmsd 集体崩（触碰界面残基的设计，如 c2a_00/c2a_06/c2a_08）。

## 5. 报错与处置
- 本 worker reward 输出中 E 类候选（`error` 或空 `metrics`）= **0**；`AF3 failed` = 0。
- panel2-003 遗留的那 1 条错误候选已在新 `--output`（`reward-rfdD1`）下重算成功。
- 重复序列：reward 会以 `Duplicate candidate sequences` 拒绝整批；本 worker 用 `prepare_candidates.py`（臂内）+ `dedup_pool.py`（跨臂）两级去重规避。
- mBER 冒烟 OOM（见 §1.4）。

## 6. 环境偏离（自写 runner，均已在上面逐条记录）
1. `run_pipeline.py`：BoltzGen 入口 `gpu_memory_mb=24000` → `gpu_lease` 门槛 16000（否则在争用节点上永远租不到卡）；其余开关/缓存/cwd/env 与入口一致；第三批用 `OMP_NUM_THREADS=2`。
2. `context-reward-altgen2.json`：`minimum_free_gpu_mb` 20000 → 13000、`OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` 4 → 1、`host=alt-gen2`（独立锁命名空间）。
   **`calculator` 与 `reward` 快照字段与 `context.json` 逐字节一致**（未被改动）。
3. `bc2/worker.py`：BindCraft2 `gpu_lease` 24000 → 20000。
4. `mber_smoke.py`：绕过悬空 `bin/python`（容器 python3.12 + 手工 PYTHONPATH）。
5. `reward_scheduler.py`：最多 3 条并行流（task-01 原限 2 条；feedback-01 明确要求"3 条流一直喂"）。

## 7. 未完成项与下一步建议
- 写此文档时仍未评完（`pending_candidates` 非空，同一候选文件+同一 `--output` 可续跑）：reward-c1h: 7 pending; reward-c2g: 2 pending; reward-rfdD1: 11 pending; reward-rfdD2: 14 pending。
- 队列末尾未及的主要是继承的 RFantibody 候选（`rfdD1` 11 + `rfdD2` 14）。
- 未生成：`c2d`(55..58)、`c1b`(28..33)、`c1d`(30..33)、`cc1`(26..31+51..56 双区) yaml 已就绪但未跑（00:30 后按 feedback 不再开新生成臂）。
- 下一步：(1) 继续加量 **51..56 / 53..58 / 26..31** 三个窗口（唯一率与 ≥14/15 命中率最高）；
  (2) 冲 15/15 的关键是 `interface_hydrophobicity ≥ 45`：继续在 CDR2 短窗里选能让 AF3 保住 seed 姿态同时抬升界面疏水的设计（如 `c2a_01` D54S/G56S、`c1a_01/02/04`）；
  (3) 避免一次改到多个界面残基（CDR1 31、CDR3 99–104 等），否则 AF3 重折叠；
  (4) BindCraft2 若要产产物，需要独占 CPU（本次被 reward 挤掉）。

## 8. 计分板（全部已评分候选）

| candidate id | 通过 | 流 | iptm | pae | sc_rmsd | ipsae | ihb | 未过项 |
|---|---|---|---|---|---|---|---|---|
| `bgc1a_design-c1a_01` | 15 | c1a | 0.87 | 5.961 | 1.7 | 0.74 | 46.67 | — |
| `bgc1a_design-c1a_02` | 15 | c1a | 0.87 | 5.888 | 1.71 | 0.75 | 50.0 | — |
| `bgc1a_design-c1a_04` | 15 | c1a | 0.88 | 5.46 | 1.22 | 0.757 | 46.67 | — |
| `bgc1a_design-c1a_12` | 15 | c1a | 0.87 | 5.768 | 2.19 | 0.761 | 47.06 | — |
| `bgc1c_design-c1c_11` | 15 | c1c | 0.89 | 5.791 | 1.59 | 0.777 | 47.06 | — |
| `bgc2a_design-c2a_01` | 15 | c2a | 0.86 | 5.832 | 2.01 | 0.729 | 47.06 | — |
| `bgc2g_design-c2g_00` | 15 | c2g | 0.85 | 5.82 | 1.46 | 0.682 | 46.67 | — |
| `bgc1a_design-c1a_03` | 14 | c1a | 0.88 | 5.883 | 1.59 | 0.764 | 38.89 | interface_hydrophobicity |
| `bgc1a_design-c1a_07` | 14 | c1a | 0.88 | 5.648 | 1.51 | 0.762 | 43.75 | interface_hydrophobicity |
| `bgc1a_design-c1a_08` | 14 | c1a | 0.87 | 5.9 | 2.23 | 0.759 | 38.89 | interface_hydrophobicity |
| `bgc1c_design-c1c_06` | 14 | c1c | 0.88 | 5.853 | 1.7 | 0.758 | 41.18 | interface_hydrophobicity |
| `bgc1g_design-c1g_03` | 14 | c1g | 0.88 | 5.824 | 1.5 | 0.757 | 43.75 | interface_hydrophobicity |
| `bgc1g_design-c1g_10` | 14 | c1g | 0.88 | 5.961 | 1.72 | 0.767 | 43.75 | interface_hydrophobicity |
| `bgc1g_design-c1g_12` | 14 | c1g | 0.89 | 5.693 | 1.64 | 0.776 | 44.44 | interface_hydrophobicity |
| `bgc1h_design-c1h_00` | 14 | c1h | 0.88 | 5.781 | 1.61 | 0.758 | 43.75 | interface_hydrophobicity |
| `bgc2a_design-c2a_04` | 14 | c2a | 0.85 | 5.694 | 1.55 | 0.722 | 41.18 | interface_hydrophobicity |
| `bgc2a_design-c2a_19` | 14 | c2a | 0.81 | 5.927 | 2.39 | 0.675 | 42.11 | interface_hydrophobicity |
| `bgc2b_design-c2b_00` | 14 | c2b | 0.88 | 5.907 | 2.52 | 0.767 | 41.18 | interface_hydrophobicity |
| `bgc2b_design-c2b_02` | 14 | c2b | 0.89 | 5.552 | 1.42 | 0.785 | 41.18 | interface_hydrophobicity |
| `bgc2b_design-c2b_06` | 14 | c2b | 0.87 | 5.845 | 2.39 | 0.756 | 41.18 | interface_hydrophobicity |
| `bgc2b_design-c2b_08` | 14 | c2b | 0.87 | 5.689 | 2.1 | 0.743 | 41.18 | interface_hydrophobicity |
| `bgc2b_design-c2b_10` | 14 | c2b | 0.89 | 5.581 | 1.67 | 0.753 | 43.75 | interface_hydrophobicity |
| `bgc2b_design-c2b_11` | 14 | c2b | 0.89 | 5.641 | 1.61 | 0.774 | 43.75 | interface_hydrophobicity |
| `bgc2b_design-c2b_12` | 14 | c2b | 0.89 | 5.574 | 1.73 | 0.774 | 41.18 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_01` | 14 | c2b2 | 0.89 | 5.618 | 1.72 | 0.782 | 43.75 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_02` | 14 | c2b2 | 0.89 | 5.859 | 1.54 | 0.769 | 38.89 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_09` | 14 | c2b2 | 0.88 | 5.541 | 1.81 | 0.77 | 41.18 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_10` | 14 | c2b2 | 0.89 | 5.594 | 1.92 | 0.77 | 43.75 | interface_hydrophobicity |
| `bgc2b2_design-c2b2_11` | 14 | c2b2 | 0.89 | 5.799 | 1.74 | 0.766 | 44.44 | interface_hydrophobicity |
| `bgc2e_design-c2e_04` | 14 | c2e | 0.87 | 5.767 | 1.78 | 0.733 | 43.75 | interface_hydrophobicity |
| `bgc2g_design-c2g_02` | 14 | c2g | 0.87 | 5.642 | 1.56 | 0.72 | 43.75 | interface_hydrophobicity |
| `bgc2g_design-c2g_08` | 14 | c2g | 0.86 | 6.045 | 1.78 | 0.727 | 44.44 | interface_hydrophobicity |
| `bgc2a_design-c2a_11` | 13 | c2a | 0.84 | 5.804 | 2.14 | 0.754 | 42.11 | interface_shape_comp, interface_hydrophobicity |
| `bgc2e_design-c2e_00` | 13 | c2e | 0.88 | 5.864 | 1.72 | 0.764 | 41.18 | interface_shape_comp, interface_hydrophobicity |
| `bgc2e_design-c2e_09` | 13 | c2e | 0.86 | 5.962 | 2.18 | 0.749 | 42.11 | interface_shape_comp, interface_hydrophobicity |
| `rfD_samples_design_14_dldesign_0` | 13 | rfdD1 | 0.88 | 5.698 | 3.04 | 0.775 | 44.44 | interface_shape_comp, interface_hydrophobicity |
| `bgc2b_design-c2b_01` | 9 | c2b | 0.26 | 14.0 | 3.3 | 0.0 | 42.11 | pdockq2, external_iptm, external_ptm, external_pae, ipsae, interface_hydrophobicity |
| `bgc1g_design-c1g_11` | 6 | c1g | 0.09 | 17.968 | 22.3 | 0.0 | 50.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, interface_shape_comp |
| `bgc2c_design-c2c_11` | 6 | c2c | 0.09 | 17.871 | 17.81 | 0.0 | 31.82 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp, interface_hydrophobicity |
| `bgc1g_design-c1g_00` | 5 | c1g | 0.2 | 16.131 | 56.3 | 0.0 | 45.83 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr |
| `bgc2a_design-c2a_00` | 5 | c2a | 0.12 | 16.339 | 22.83 | 0.0 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `bgc2a_design-c2a_08` | 5 | c2a | 0.26 | 14.167 | 23.19 | 0.0 | 39.29 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_hydrophobicity |
| `bgc2b_design-c2b_03` | 5 | c2b | 0.26 | 14.87 | 23.32 | 0.0 | 37.04 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_hydrophobicity |
| `bgc2b2_design-c2b2_00` | 5 | c2b2 | 0.14 | 15.972 | 22.84 | 0.0 | 40.62 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `bgc2g_design-c2g_10` | 5 | c2g | 0.12 | 16.339 | 22.47 | 0.0 | 40.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `rfD_samples_design_11_dldesign_1` | 5 | rfdD1 | 0.12 | 17.726 | 41.0 | 0.0 | 39.29 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `bgc1a_design-c1a_05` | 4 | c1a | 0.1 | 18.221 | 21.81 | 0.0 | 31.58 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hydrophobicity |
| `bgc1a_design-c1a_13` | 4 | c1a | 0.12 | 16.945 | 22.53 | 0.0 | 42.86 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `bgc1h_design-c1h_02` | 4 | c1h | 0.1 | 18.031 | 39.34 | 0.0 | 46.67 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hbonds |
| `bgc2a_design-c2a_06` | 4 | c2a | 0.11 | 16.374 | 68.47 | 0.0 | 46.67 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp |
| `bgc2g_design-c2g_01` | 4 | c2g | 0.11 | 16.374 | 68.53 | 0.0 | 46.67 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp |
| `rfD_samples_design_12_dldesign_0` | 4 | rfdD1 | 0.1 | 17.36 | 23.0 | 0.0 | 42.31 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| `bgc1a_design-c1a_10` | 3 | c1a | 0.11 | 18.027 | 22.34 | 0.0 | 25.0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity |
| `bgc1h_design-c1h_03` | 3 | c1h | 0.09 | 18.025 | 19.34 | 0.0 | 39.13 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, surface_hydrophobicity, interface_hydrophobicity |
| `bgc1a_design-c1a_00` | 2 | c1a | 0.1 | 18.105 | 22.82 | 0.0 | 27.27 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |
| `bgc1a_design-c1a_11` | 2 | c1a | 0.1 | 17.796 | 19.68 | 0.0 | 34.78 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, surface_hydrophobicity, interface_hydrophobicity |

HISTOGRAM passes->count: {"15": 7, "14": 25, "13": 4, "9": 1, "6": 2, "5": 7, "4": 6, "3": 2, "2": 2}；total scored = 56（2026-10-14 01:23 UTC）。

