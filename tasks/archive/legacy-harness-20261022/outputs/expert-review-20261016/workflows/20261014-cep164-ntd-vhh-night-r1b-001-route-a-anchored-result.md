# 路线 A：姿态锚定的生成式 CDR 重设计 + 定向疏水化（CEP164-NTD / VHH 36Z）

**最终快照 2026-10-14 04:42 UTC（run 硬截止 05:08Z，本人名下后台进程已在 04:40 全部正常结束）。**
所有 reward 数值均来自各 `reward-*/metrics.json` 的**全新 AF3 推理 + PyRosetta 几何**（`prediction_executed=true`），
未复用旧预测、未用 AF3 坐标回填设计。模型评分只是结构筛选依据，**不是**实验结合/亲和力/功能证据。

## 一句话结论
1. **姿态锚定生成（A1）**：cognate 36Z scaffold + 全 CDR 生成式重设计，4 臂共 **160 条唯一 design**
   （相对 seed 突变 12–19，中位 15）。已评 37 条 → **5 条 15/15（13.5%）**，与 n006 raw 的 10.8% 一致。
2. **定向修补（A2，本路线最高价值）**：对已评近通过候选的设计骨架做 **desurface / hydrophobize / 串联**，
   生成 3 波突变体（m0/m1/m2，>120 条），已评 **70 条 → 32 条 15/15（45.7%）**。
3. **合计：已评 107 条，37 条 15/15、18 条 14/15。**
   **修补 32/70 ≈ 45.7% ≫ raw 5/37 ≈ 13.5%**——本批最干净的一条结论（定向修补单条 GPU 效率约为 raw 的 3.4 倍）。

## 固定输入核对（与 context.json 一致，逐字未改）
- 抗原 chain A（103 aa，提交时在前）：
  `AGRPLRIGDQLVLEEDYDETYIPSEQEILEFAREIGIDPIKEPELMWLAREGIVAPLPGEWKPCQDITGDIYYFNFANGQSMWDHPCDEHYRSLVIQERAKLS`
- seed binder chain B = 36Z（117 aa，提交时在后）：
  `QVQLQESGGGLVQAGGSLNLSCVASGSSHFNSMGWYRQAPGKQRDLVADISNDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVAVAGRAFSYWGQGTQVTVSS`
- 种子复合物：`/data/fenyiliu/kangti/targets/cep164-ntd/seed-complex.pdb`；热点 A:1,6,21；CDR 26–32 / 50–56 / 95–106。

## 生成计数（A1，BoltzGen `nanobody-anything`，design-only）
| 臂 | ckpt | design 数 |
|---|---|---|
| e1 (`an1`) | default | 40 |
| e2 (`an2`) | default | 40 |
| e3 (`an3`) | boltzgen1_adherence | 40 |
| e4 (`an4`) | boltzgen1_diverse | 40 |
| **合计** | | **160** |
全部唯一；相对 seed 突变 12–19（中位 15）。转换只用 diffusion 全原子产物 `intermediate_designs/*.cif`（侧链完整），
未用 `before_refolding/` 或 `intermediate_designs_inverse_folded/`（侧链置 0，会造成 sc_rmsd 假失败）。

## 评分计数（raw 生成 vs 定向修补，分开列）
| 支 | 臂 | 已评 | pending | 15/15 |
|---|---|---|---|---|
| raw | `reward-r0` | 16 | 38 | 2 |
| raw | `reward-r1` | 16 | 37 | 2 |
| raw | `reward-r2` | 5 | 48 | 1 |
| 修补 | `reward-m0` | 12 | 0 | 6 |
| 修补 | `reward-m10` | 20 | 5 | 6 |
| 修补 | `reward-m11` | 19 | 5 | 9 |
| 修补 | `reward-m2` | 19 | 34 | 11 |
| **raw 小计** | | **37** | **123** | **5 (13.5%)** |
| **修补小计** | | **70** | **44** | **32 (45.7%)** |
| **合计** | | **107** | **167** | **37** |

- error 记录 1 条：`m2_des_an4_design_04_s5n1`（`RuntimeError: AF3 cancelled`，由一次被 `timeout` 截断的试跑造成，见环境/工具失败）。
- 代理预筛（`proxy_score.py`/`score_all.py`）用于把最可能过门的 raw 排前送评，历史证明随机送评效率低约 4 倍。

## 14/15 近通过：失败分解（n=18）
| 失败规则 | 条数 |
|---|---|
| `surface_hydrophobicity`(>0.40) | 14 |
| `interface_hydrophobicity`(<45) | 4 |
- 头号卡点 `surface_hydrophobicity`（0.41–0.42）：生成式设计 CDR 表面比 seed(0.36) 更疏水。
- 配方：surface → `desurface`（或 desurface+hydrophobize 串联）；interface → `hydrophobize`（只动埋藏/边界位点）。

### 已评测全体逐项失败计数（n=107）
`ipsae` 52, `pdockq2` 51, `external_ptm` 50, `external_iptm` 49, `external_plddt` 47, `external_pae` 47, `sc_rmsd` 46, `percent_interface_cdr` 29, `surface_hydrophobicity` 24, `binder_near_hotspot` 22, `interface_hydrophobicity` 11, `interface_shape_comp` 8, `cdr3_hotspot_contacts` 8, `interface_hbonds` 1。
（失败呈双峰：整组置信度挂 = 设计没落回 cognate 姿态，不修补；或置信度好、只卡疏水。）

## 未评完的 pending（如实保留，因 run 时间预算未评完）
| 目录 | pending | 原因 |
|---|---|---|
| `reward-r0` | 38 | raw 生成臂；为把 GPU 让给修补臂于 03:24 提前停止 |
| `reward-r1` | 37 | 同上 |
| `reward-r2` | 48 | 03:24 提前停止（仅评 5 条） |
| `reward-m10` | 5 | 修补臂；到 reward 调用预算自然停在 pending |
| `reward-m11` | 5 | 同上 |
| `reward-m2` | 34 | 04:40 收尾时间点未评完（已评 19 条） |
| **合计** | **167** | |

- 续跑（同一 candidates + 同一 `--output`，已评不重算）：
  ```bash
  cd /data/fenyiliu/kangti/runs/20261014-cep164-ntd-vhh-night-r1b-001
  python3 /data/fenyiliu/kangti/src/tools.py \
    --context workers/route-a-anchored/context-anchored.json \
    --workspace /data/fenyiliu/kangti/runs/20261014-cep164-ntd-vhh-night-r1b-001 \
    reward --output workers/route-a-anchored/reward-m2 --candidates workers/route-a-anchored/batch-m2.json
  ```
- pending 清单机器可读：各 `reward-*/metrics.json` 的 `pending_candidates`；汇总见 `final-summary.json` `counts.pending`。

## 全部 37 条 15/15 候选（id | 设计 PDB | 关键指标）
raw 生成（5 条）：
```
an1_design_10                            | workers/route-a-anchored/designs/an1_design_10.pdb                             | ipsae 0.657 ipTM 0.81 sc_rmsd 1.67 ifaceH 46.15 surfH 0.40 pdockq2 0.402
an1_design_18                            | workers/route-a-anchored/designs/an1_design_18.pdb                             | ipsae 0.712 ipTM 0.83 sc_rmsd 2.19 ifaceH 46.67 surfH 0.39 pdockq2 0.556
an1_design_23                            | workers/route-a-anchored/designs/an1_design_23.pdb                             | ipsae 0.750 ipTM 0.85 sc_rmsd 1.55 ifaceH 46.67 surfH 0.39 pdockq2 0.421
an2_design_18                            | workers/route-a-anchored/designs/an2_design_18.pdb                             | ipsae 0.698 ipTM 0.83 sc_rmsd 2.25 ifaceH 48.28 surfH 0.39 pdockq2 0.455
an4_design_16                            | workers/route-a-anchored/designs/an4_design_16.pdb                             | ipsae 0.651 ipTM 0.82 sc_rmsd 2.25 ifaceH 50.00 surfH 0.39 pdockq2 0.483
```
定向修补 mutants（32 条）：
```
m0_des_an1_design_04_s2n2                | workers/route-a-anchored/designs/m0_des_an1_design_04_s2n2.pdb                 | ipsae 0.636 ipTM 0.80 sc_rmsd 2.53 ifaceH 51.61 surfH 0.39 pdockq2 0.320
m0_des_an4_design_04_s1n1                | workers/route-a-anchored/designs/m0_des_an4_design_04_s1n1.pdb                 | ipsae 0.706 ipTM 0.83 sc_rmsd 2.79 ifaceH 58.06 surfH 0.40 pdockq2 0.384
m0_des_an4_design_04_s1n2                | workers/route-a-anchored/designs/m0_des_an4_design_04_s1n2.pdb                 | ipsae 0.692 ipTM 0.82 sc_rmsd 2.54 ifaceH 58.06 surfH 0.39 pdockq2 0.318
m0_des_an4_design_04_s2n2                | workers/route-a-anchored/designs/m0_des_an4_design_04_s2n2.pdb                 | ipsae 0.705 ipTM 0.83 sc_rmsd 2.60 ifaceH 55.17 surfH 0.39 pdockq2 0.387
m0_des_an4_design_04_s3n1                | workers/route-a-anchored/designs/m0_des_an4_design_04_s3n1.pdb                 | ipsae 0.699 ipTM 0.83 sc_rmsd 2.52 ifaceH 51.85 surfH 0.40 pdockq2 0.393
m0_des_an4_design_04_s3n3                | workers/route-a-anchored/designs/m0_des_an4_design_04_s3n3.pdb                 | ipsae 0.707 ipTM 0.83 sc_rmsd 2.70 ifaceH 53.57 surfH 0.38 pdockq2 0.377
m1_des_an1_design_26_s1n1                | workers/route-a-anchored/designs/m1_des_an1_design_26_s1n1.pdb                 | ipsae 0.716 ipTM 0.84 sc_rmsd 1.65 ifaceH 48.28 surfH 0.39 pdockq2 0.492
m1_des_an1_design_26_s1n2                | workers/route-a-anchored/designs/m1_des_an1_design_26_s1n2.pdb                 | ipsae 0.746 ipTM 0.85 sc_rmsd 1.98 ifaceH 46.67 surfH 0.38 pdockq2 0.431
m1_des_an1_design_26_s1n3                | workers/route-a-anchored/designs/m1_des_an1_design_26_s1n3.pdb                 | ipsae 0.753 ipTM 0.85 sc_rmsd 1.91 ifaceH 46.67 surfH 0.36 pdockq2 0.440
m1_des_an1_design_26_s2n1                | workers/route-a-anchored/designs/m1_des_an1_design_26_s2n1.pdb                 | ipsae 0.755 ipTM 0.85 sc_rmsd 1.63 ifaceH 48.15 surfH 0.39 pdockq2 0.465
m1_des_an1_design_26_s2n3                | workers/route-a-anchored/designs/m1_des_an1_design_26_s2n3.pdb                 | ipsae 0.739 ipTM 0.85 sc_rmsd 1.73 ifaceH 46.88 surfH 0.37 pdockq2 0.533
m1_des_an1_design_26_s3n1                | workers/route-a-anchored/designs/m1_des_an1_design_26_s3n1.pdb                 | ipsae 0.755 ipTM 0.85 sc_rmsd 1.58 ifaceH 50.00 surfH 0.40 pdockq2 0.473
m1_des_an1_design_26_s3n2                | workers/route-a-anchored/designs/m1_des_an1_design_26_s3n2.pdb                 | ipsae 0.753 ipTM 0.85 sc_rmsd 1.60 ifaceH 48.28 surfH 0.38 pdockq2 0.454
m1_des_an1_design_26_s3n3                | workers/route-a-anchored/designs/m1_des_an1_design_26_s3n3.pdb                 | ipsae 0.755 ipTM 0.85 sc_rmsd 2.09 ifaceH 48.28 surfH 0.36 pdockq2 0.468
m1_des_an2_design_32_s3n2                | workers/route-a-anchored/designs/m1_des_an2_design_32_s3n2.pdb                 | ipsae 0.718 ipTM 0.83 sc_rmsd 1.45 ifaceH 48.28 surfH 0.39 pdockq2 0.366
m1_des_m0_des_an4_design_04_s2n1_s3n1    | workers/route-a-anchored/designs/m1_des_m0_des_an4_design_04_s2n1_s3n1.pdb     | ipsae 0.696 ipTM 0.83 sc_rmsd 2.47 ifaceH 54.84 surfH 0.39 pdockq2 0.388
m1_des_m0_des_an4_design_04_s2n1_s3n2    | workers/route-a-anchored/designs/m1_des_m0_des_an4_design_04_s2n1_s3n2.pdb     | ipsae 0.710 ipTM 0.84 sc_rmsd 2.44 ifaceH 56.67 surfH 0.39 pdockq2 0.416
m1_hyd_an2_design_24_s2n1                | workers/route-a-anchored/designs/m1_hyd_an2_design_24_s2n1.pdb                 | ipsae 0.730 ipTM 0.84 sc_rmsd 2.12 ifaceH 48.00 surfH 0.39 pdockq2 0.521
m1_hyd_an4_design_30_s1n1                | workers/route-a-anchored/designs/m1_hyd_an4_design_30_s1n1.pdb                 | ipsae 0.734 ipTM 0.84 sc_rmsd 2.59 ifaceH 48.28 surfH 0.40 pdockq2 0.411
m1_hyd_an4_design_30_s3n1                | workers/route-a-anchored/designs/m1_hyd_an4_design_30_s3n1.pdb                 | ipsae 0.663 ipTM 0.83 sc_rmsd 2.90 ifaceH 45.16 surfH 0.38 pdockq2 0.449
m1_hyd_an4_design_30_s3n2                | workers/route-a-anchored/designs/m1_hyd_an4_design_30_s3n2.pdb                 | ipsae 0.712 ipTM 0.83 sc_rmsd 2.98 ifaceH 48.28 surfH 0.39 pdockq2 0.459
m2_des_an1_design_04_s4n3                | workers/route-a-anchored/designs/m2_des_an1_design_04_s4n3.pdb                 | ipsae 0.681 ipTM 0.82 sc_rmsd 2.72 ifaceH 51.72 surfH 0.38 pdockq2 0.382
m2_des_an1_design_04_s5n2                | workers/route-a-anchored/designs/m2_des_an1_design_04_s5n2.pdb                 | ipsae 0.688 ipTM 0.83 sc_rmsd 2.75 ifaceH 48.28 surfH 0.40 pdockq2 0.433
m2_des_an1_design_04_s5n3                | workers/route-a-anchored/designs/m2_des_an1_design_04_s5n3.pdb                 | ipsae 0.686 ipTM 0.82 sc_rmsd 2.72 ifaceH 48.28 surfH 0.38 pdockq2 0.427
m2_des_an1_design_04_s6n3                | workers/route-a-anchored/designs/m2_des_an1_design_04_s6n3.pdb                 | ipsae 0.670 ipTM 0.82 sc_rmsd 2.77 ifaceH 48.28 surfH 0.37 pdockq2 0.406
m2_des_an1_design_26_s4n2                | workers/route-a-anchored/designs/m2_des_an1_design_26_s4n2.pdb                 | ipsae 0.764 ipTM 0.86 sc_rmsd 1.66 ifaceH 48.39 surfH 0.38 pdockq2 0.524
m2_des_an1_design_26_s4n3                | workers/route-a-anchored/designs/m2_des_an1_design_26_s4n3.pdb                 | ipsae 0.758 ipTM 0.85 sc_rmsd 1.45 ifaceH 50.00 surfH 0.36 pdockq2 0.437
m2_des_an1_design_26_s5n1                | workers/route-a-anchored/designs/m2_des_an1_design_26_s5n1.pdb                 | ipsae 0.748 ipTM 0.85 sc_rmsd 1.55 ifaceH 50.00 surfH 0.39 pdockq2 0.460
m2_des_an1_design_26_s6n2                | workers/route-a-anchored/designs/m2_des_an1_design_26_s6n2.pdb                 | ipsae 0.767 ipTM 0.86 sc_rmsd 1.44 ifaceH 50.00 surfH 0.38 pdockq2 0.468
m2_des_an4_design_04_s5n2                | workers/route-a-anchored/designs/m2_des_an4_design_04_s5n2.pdb                 | ipsae 0.703 ipTM 0.83 sc_rmsd 2.39 ifaceH 53.33 surfH 0.40 pdockq2 0.401
m2_des_an4_design_04_s6n2                | workers/route-a-anchored/designs/m2_des_an4_design_04_s6n2.pdb                 | ipsae 0.694 ipTM 0.83 sc_rmsd 2.60 ifaceH 55.17 surfH 0.39 pdockq2 0.384
m2_des_an4_design_04_s6n3                | workers/route-a-anchored/designs/m2_des_an4_design_04_s6n3.pdb                 | ipsae 0.706 ipTM 0.83 sc_rmsd 2.53 ifaceH 53.33 surfH 0.37 pdockq2 0.407
```
- 完整指标/失败规则见 `final-summary.json`；溯源见 `provenance.md` 与各 `reward-*/metrics.json`。

## 18 条 14/15（只差一条；可作下一轮修补 parent）
```
an1_design_04              surface_hydrophobicity     0.4200
an1_design_26              surface_hydrophobicity     0.4100
an2_design_24              interface_hydrophobicity   41.3800
an2_design_32              surface_hydrophobicity     0.4100
an4_design_04              surface_hydrophobicity     0.4200
an4_design_30              interface_hydrophobicity   44.8300
m0_des_an1_design_04_s1n1  surface_hydrophobicity     0.4100
m0_des_an4_design_04_s2n1  surface_hydrophobicity     0.4200
m1_des_an2_design_32_s1n1  surface_hydrophobicity     0.4200
m1_des_an2_design_32_s2n1  surface_hydrophobicity     0.4100
m1_des_an2_design_32_s2n3  interface_hydrophobicity   44.8300
m1_des_an2_design_32_s3n1  surface_hydrophobicity     0.4100
m1_des_an2_design_32_s3n3  interface_hydrophobicity   44.4400
m1_hyd_an2_design_24_s3n2  surface_hydrophobicity     0.4100
m1_hyd_an4_design_30_s1n2  surface_hydrophobicity     0.4100
m1_hyd_an4_design_30_s1n3  surface_hydrophobicity     0.4200
m1_hyd_an4_design_30_s3n3  surface_hydrophobicity     0.4100
m2_des_an1_design_04_s5n1  surface_hydrophobicity     0.4100
```
（另有 1 条 13/15：an1_design_03=['ipsae', 'surface_hydrophobicity']）

## 实际做了什么（每条实际命令）
```bash
W=/data/fenyiliu/kangti/runs/20261014-cep164-ntd-vhh-night-r1b-001/workers/route-a-anchored
RUN=/data/fenyiliu/kangti/runs/20261014-cep164-ntd-vhh-night-r1b-001

# ① A1 生成：4 个 design-only 臂（default×2 / adherence / diverse），各 40 条
cd $W && bash launch_arms.sh 40
#   单臂等价：KANGTI_HOST=<host> python3 run_design.py --design design.yaml --out eN \
#             --num-designs 40 --num-workers 2 [--extra "[\"--design_checkpoints\",\"…/<ckpt>\"]"]
#   run_design.py 内用 src/runtime.py 的 gpu_lease 直接调 assets/envs/boltzgen/bin/boltzgen，
#   必带 --use_kernels false --cache assets/models/boltzgen

# ② 转候选：diffusion 全产物 -> 严格 A(抗原103aa)在前 / B(binder117aa)在后 单 model PDB
/data/fenyiliu/kangti/assets/envs/biology/bin/python $W/build_candidates.py \
    --arms e1:an1 e2:an2 e3:an3 e4:an4 --out-name candidates-all.json      # 160 条唯一

# ③ 代理预筛 + 排序分批
ls $W/designs/*.pdb > /tmp/pdb-list.txt
PYTHONPATH=/data/fenyiliu/kangti/src /data/fenyiliu/kangti/assets/envs/biology/bin/python \
    $W/score_all.py --pdb-list /tmp/pdb-list.txt --out proxy-all.json --workers 8
python3 $W/mk_batches.py --candidates candidates-all.json --proxy proxy-all.json --n 3 --prefix batch-r

# ④ raw reward：3 个并行 fresh-AF3 调用（独立 --output；同一 candidates 可续跑）
bash run_reward_all.sh r 3      # -> reward-r0/r1/r2（03:24 为让 GPU 给修补臂提前停止）

# ⑤ A2 定向修补：从 14/15 近通过 parent 生成突变体（新序列+新 repack 结构先于评分存在）
python3 $W/harvest_near.py reward-r0 reward-r1 reward-r2 reward-m0 reward-m10 reward-m11 reward-m2
/data/fenyiliu/kangti/assets/envs/biology/bin/python $W/make_mutants.py m1 200        # seeds 1-3
/data/fenyiliu/kangti/assets/envs/biology/bin/python $W/make_mutants.py m2 60 4,5,6    # seeds 4-6（新组合）
#   每个 mutant 由一个 parent 设计 PDB 出发：hydrophobize.py --mode desurface / --mode hydrophobize /
#   二者串联；MutateResidue + 固定骨架 PackRotamersMover(RestrictToRepacking) 出新 PDB；
#   生成后逐个校验 PDB B 链序列 == 候选 sequence（seq_ok），不一致的丢弃。
bash run_reward_all.sh m 1       # -> reward-m0 (12)
python3 mk_batches.py --candidates batch-m1.json --n 2 --prefix batch-m1 && bash run_reward_all.sh m1 2  # -> reward-m10/m11
python3 /data/fenyiliu/kangti/src/tools.py --context $W/context-anchored.json \
    --workspace $RUN reward --output workers/route-a-anchored/reward-m2 --candidates workers/route-a-anchored/batch-m2.json

# ⑥ 汇总
python3 $W/aggregate_final.py     # -> final-summary.json
```

## 关键实现发现 / 踩坑（如实记录）
1. **`design`/`structure_groups`/`reset_res_index` 必须写在 scaffold 实体文件 `scaffold-seed.yaml` 里**，
   不是顶层 `design.yaml`（n006 教训，本批沿用其正确写法）；健康检查确认每条 design 有 12–19 个突变。
2. **`tools.py` 全局参数（`--context/--workspace`）必须放在子命令之前**。
3. **突变体文件名必须同时编码 parent+seed+n_mut**：早期变体只按 (parent, seed) 命名，不同 `n_mut` 的同 seed
   变体**并发写同一文件**，导致 json 序列与 PDB B 链不一致（reward 立即报
   `Design coordinates do not match candidate and target sequences`）。加 `n{nm}` 后缀后消除；
   此后每次写入前用 `biology.structures.pdb_sequences` 校验 PDB B 链 == 候选序列，杜绝回填式不一致。
4. **代理可有效预筛疏水类失败**：设计结构算的界面疏水比例与 reward 的 `interface_hydrophobicity` 接近
   （seed 设计侧 48.15% ↔ reward 45.45%）；但对 `surface_hydrophobicity` 偏低（0.32 ↔ 0.36），可靠性弱。

## 环境 / 工具失败（如实记录，不编造）
- **GPU 锁命名空间饱和（资源适配，非标准路径）**：标准 `assets/locks/gpu-GPU-node006-2404-{{0..7}}.lock`
  被本机其它 worker 占满，但多张卡实际空闲（`nvidia-smi` ≥16 GB 空闲）。按 task-01 §7 授权（连续 >10 分钟租不到卡），
  使用独立 host 标签 **`route-a-anchored-local`**（`context-anchored.json`，`gpu_ids=[2,3,6]`、`minimum_free_gpu_mb=16000`）。
  证据：e4 在默认锁下 `hrtimer_nanosleep` 空转 >7 分钟未租到卡，换标签后立即 LEASED GPU 2。
- **1 条 error（AF3 被取消）**：`m2_des_an4_design_04_s5n1` 首次试跑被我的一次 `timeout 20` 截断，
  记为 `RuntimeError: AF3 cancelled`；作为 error 保留，未重试、未改判。
- **1 个空目录**：`reward-m20/`（`run_reward_all.sh` 的 `$TAG$i` 命名与候选文件名不匹配导致的一次启动失败，
  无 `metrics.json`）；随后改用直接调用生成 `reward-m2`。保留为负证据。
- **无 OOM**：本批我名下并发始终 ≤3 个 reward（route-b 另占 3），未触发历史记录的 cgroup 32 GB `oom_kill`，无 SIGKILL(-9)。
- reward 调用本身无进度输出，靠 `reward-*/metrics.json` 的 `pending_candidates` 判断进度。

## 产物清单（均在 `workers/route-a-anchored/`）
- 配置：`design.yaml`、`scaffold-seed.yaml`、`context-anchored.json`
- 脚本：`run_design.py`、`launch_arms.sh`、`build_candidates.py`、`proxy_score.py`、`score_all.py`、`mk_batches.py`、
  `harvest_near.py`、`make_mutants.py`、`hydrophobize.py`、`run_reward_all.sh`、`judge.py`、`summarize_reward.py`、
  `final_report.py`、`aggregate_final.py`、`write_result.py`
- 生成：`e1/…e4/`（各含 `intermediate_designs/`、`config/`），`logs/e*.log`
- 候选/溯源：`candidates-all.json`（160）、`candidates-all-provenance.json`、`designs/*.pdb`、`designs/*.json`、
  `batch-r*.json`、`batch-m*.json`、`proxy-all.json`
- reward：`reward-r0/r1/r2`、`reward-m0/m10/m11/m2`（各含 `metrics.json`、`candidates/`、`attempt-*/`、`logs/`）
- 汇总：`final-summary.json`、`classify.json`、`parents_hydro.json`、`provenance.md`、本文件

## 下一步建议
1. **续跑 pending 修补臂优先于 raw**：`reward-m2`、`reward-m10/m11`，用上方续跑命令（同一 candidates + 同一 `--output`）；
   修补臂单条效率约为 raw 的 3.4 倍。
2. **14/15 parent 系统化再修补**：本轮 14/15 多数卡 `surface_hydrophobicity∈[0.41,0.42]`，应针对性再降 CDR 非界面暴露疏水
   （`desurface`），并尝试不同位点组合；`an2_design_32` 家族两侧边界并存，适合 desurface+hydrophobize 串联。
3. **生成端条件**：raw 设计 CDR 表面比 seed 更疏水（surfH 0.42 vs seed 0.36），建议生成条件让 CDR 非界面位点更偏极性，
   或对所有 raw 候选事先 desurface 后再评分。
4. `ipsae/pdockq2/整组置信度` 失败属**姿态问题**，不要用改疏水救；如需可换更高置信度生成设置或 parent。
