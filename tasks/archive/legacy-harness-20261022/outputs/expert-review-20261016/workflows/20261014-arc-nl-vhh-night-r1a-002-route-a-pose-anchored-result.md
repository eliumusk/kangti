# 任务 A-01 结果：Route A — 姿态锚定的生成式 CDR 重设计 + 设计侧定向衍生
Run `20261014-arc-nl-vhh-night-r1a-002`，lane `workers/route-a-pose-anchored/`。

固定条件（全程未改）：抗原 A 链 67 aa（8QF4 ARC N-lobe）、热点 `A:13/16/35`、CDR 区间
`26..33, 51..58, 97..115`（1-based, 链 B）、seed 复合物 `targets/arc-nl/seed-complex.pdb`。

**口径**：本文件所有数值都是**本 run 官方 reward**（`germinal-af3-live`，
`reward_version = germinal-af3-arc-nl-target-msa-screening-20261003`，fresh AF3 + PyRosetta/ipSAE，
15 项规则阈值见 `src/biology/reward.json`）对**本 run 提交候选**的实测输出。
这是结构筛选的模型评分，**不是实验验证、不是亲和力/结合证据**。历史 run 的数值只作母本复用依据并明确标注。

## 0. 数字总览

- **官方 `reward-report.json` 口径**（15 片小调用，每片 1–6 条、各带独立新 `--output`，
  跑完即落官方报告）：唯一候选 **44** 条 → **15/15 17** 条。
- **仅逐条 `metrics.json` 口径**（3 条长流 `reward-pose-a1`/`reward-pose-a2`/`reward-iter-a3`
  在 06:12 被主动终止以换取报告完整性，见 §4；其调用未结束、**没有**官方 report）：
  唯一候选 **8** 条 → **15/15 1** 条。
- **本 lane 合计唯一候选 52 条 → 15/15 18 条**（其中 14/15 共 17 条）。
  未测 pending：官方 report 流 0 条 + 被终止长流 82 条，全部如实记为 incomplete。
  其中 **生成式姿态锚定设计**（非历史复用、非衍生）通过的是 `gen-c01_spec_h11_15`（兄弟 run 生成、
  本 run 首次送评）与 **`gen-d02_spec_h11_22`（本 run 自己 `gen-d02` shard 现场生成）**。
- **本批最有效配方（实测）**：取一条“只差 `interface_hydrophobicity`”的 14/15 母本（如
  `gen-c01_spec_h11_10`，hyd 44.44 <45），在其**官方界面极性残基**上做**单点**已验证疏水替换
  （`S53F`/`S30F`/`S53Y`/`S31W`），单体设计重建后送评：`reward-s1` **4/4 全过**；
  同一配方用到 `deriv-g31_K100F`→`K100W`、`deriv-a25_S53F`→`S53Y`、`deriv-h31_K100F`→`K100Y`、
  `deriv-xh60_S30L`→`S30F`、`deriv-c43_S30F` 也都过。
- 首次/批量候选池（`inventory.py`）索引了两个兄弟 run 的 Route A lane 共 **374** 个 id，其中
  **219 个从未评过且结构在盘**，全部 `cp` 进本 run 并逐条通过链序/序列一致性校验（`seqcheck.py`，0 异常）。

## 1. 做了什么（含可复核命令）

所有命令在 `/data/fenyiliu/kangti/runs/20261014-arc-nl-vhh-night-r1a-002` 下执行，`L=workers/route-a-pose-anchored`。

### 1.1 零设计成本补评：把兄弟 run 的“生成了但从未送评”设计真正送进 reward
`inventory.py` 把 `r1b-001/workers/route-a-pose-anchored` 与 `r1a-001/workers/lane-a-pose-gen`
的候选数组与**官方 reward 指标**全局合并（同一 id 在任一兄弟 run 评过就不再当新候选），
`stage_pool.py` 把 219 条从未评过、结构在盘的 A/B PDB `cp` 进本 run（`stage/gen_r1b`、`stage/gen_r1a`），
并把 `structure_file` 改写成**本 run 相对路径**（`inside()` 校验要求）。

```
python3 inventory.py                     # -> inventory.json（374 id / 155 有官方指标 / 219 未评）
python3 stage_pool.py                    # -> stage/gen_{r1b,r1a}/*.pdb, pool_gen_{r1b,r1a}.json
python3 seqcheck.py  # 用于校验：单 model、A 链在前、B 链序列 == sequence 字段
python3 build_streams.py                 # -> cand-pose-a{1,2,3}.json（按设计姿态代理排序，仅排序不是门槛）
```

### 1.2 本 run 自己的姿态锚定生成（BoltzGen `nanobody-anything`）
spec 从 `r1a-001/workers/lane-a-pose-gen/{spec_h11.yaml,h11_scaffold.yaml}` 复制并把路径改指本 run。
`h11_scaffold.yaml` 固定 framework、只设计 CDR（`res_index 26..33,51..58,97..115`）、
按组固定链 B visibility（姿态锚定），seed 复合物作 context。**spec 必须绝对路径**、shard 用 `setsid` 起：

```
L=$PWD/workers/route-a-pose-anchored
setsid bash -c "python3 /data/fenyiliu/kangti/src/generate.py --tool boltzgen \
  --workspace $PWD --output $L/gen-d02 --gpus 6,7 --timeout 2700 -- \
  run --protocol nanobody-anything --num_designs 32 --budget 32 --devices 1 --num_workers 0 \
  --steps design inverse_folding --output $L/gen-d02/out $L/spec_h11.yaml" \
  > $L/logs/gen-d02.out 2>&1 < /dev/null &
```
结果：`gen-d02/out/intermediate_designs_inverse_folded/*.cif` **32/32**，`gen-d02/step.json` = completed。
（第一次尝试 `gen-d01` 因 `--gpus 4` 当时显存被占一直 `waiting_gpu`，已终止；`gen-d01/step.json` 保留为失败记录。）

```
python3 collect_designs.py gen-d02     # -> cand_designs_pdb/gen-d02_spec_h11_*.pdb (32), candidates_gend02.json
```

### 1.3 设计侧定向衍生（冲着 failed_rules 迭代，主力）
`plan_iter.py` 从 **reward 反馈本身**选点：只用在兄弟 run 有官方 15/15 记录的位点/基团
（`S30F/S30H/S30M/S31W/S53F/S53M/S53W/S53Y/N54F/T54Y/S56Y/S56W/S57Y/K57F/K100F/K100Y/K100W/T102F/S27F/T28Y/T28V/T28I/G108A/S54Y`），
且要求该位点在**母本设计姿态**上确实位于界面（`iface_scan.py`，B 重原子距 A < 5 Å）且当前是极性残基。
`build_derivs.py` 用 `tools.py design`（PyRosetta mutate + 6 Å repack）**在母本自己的设计姿态上**重建，
**设计结构先落盘再送评**（时间戳见 §5），没有用任何 AF3 预测结构回填。

```
python3 plan_iter.py A|B|C     # -> plans_A.json / plans_B.json / plans_C.json
python3 build_derivs.py plans_C.json plans_A_gen.json plans_B.json deriv_recs.json        # 45/45 built
python3 build_derivs.py plans_iter3.json deriv_iter3_recs.json                            # 11/11 built
```
- `plans_C`（24）：14/15 母本上的**同位点换基团**（不增点），例如 `deriv-h31_K100F`(ipsae 0.581)→`K100Y/W`。
- `plans_A_gen`/`plans_B`（6+15）：在 r1a `gen-c01` 近通过/已通过母本上**只加一个**已验证疏水点。
- `plans_iter3`（11）：对**本 run 刚测出的 14/15** 母本 `gen-c01_spec_h11_10`（只差 hyd 44.44）
  `gen-c01_spec_h11_57`（差 hyd+ipsae）、`gen-c01_spec_h11_43`（差 ipsae）做单点。

### 1.4 送评（姿态锚定生成 + 衍生一起进 reward）
```
setsid bash -c "timeout 5400 python3 /data/fenyiliu/kangti/src/tools.py reward \
  --candidates $L/cand-s1.json --output $L/reward-s1 > $L/logs/reward-s1.out 2>&1" < /dev/null &
```
三片并行：`cand-s{1,2,3}.json` → `reward-s{1,2,3}`（每片 6 条、独立新 `--output`）。
`collect_results.py` 汇总三条切片 + 三条长流的官方指标到 `summary.json`；`make_result.py` 渲染本文件。

## 2. 证据文件

- 候选池/复用台账：`inventory.json`、`pool_gen_all.json`、`cand-pose-a{1,2,3}.json(.provenance.json)`、
  `stage/gen_{r1b,r1a}/*.pdb`（219 条，含来源 run 与原相对路径）
- 本 run 生成：`gen-d02/{step.json,out/intermediate_designs_inverse_folded/*.cif}`、
  `cand_designs_pdb/gen-d02_spec_h11_*.pdb`(32)、`candidates_gend02.json`、`collect_designs.py`
- 衍生：`plans_A.json`/`plans_A_gen.json`/`plans_B.json`/`plans_C.json`/`plans_iter3.json`、
  `deriv_recs.json`(45)、`deriv_iter3_recs.json`(11)、`deriv/<name>/design.pdb`、`build_derivs.py`
- 送评：`cand-s{1,2,3}.json`、`reward-s{1,2,3}/{reward-report.json,metrics.json,request.json,candidates/<id>/{design.pdb,prediction.pdb,af3/,geometry/,ipsae/}}`
- 已终止长流（逐条真值）：`reward-pose-a1/`、`reward-pose-a2/`、`reward-iter-a3/{metrics.json,candidates/}`
- 汇总：`summary.json`、`collect_results.py`、`make_result.py`、`narrative.md`
- 进度记录：`progress-notes.md`（分阶段写入）、`logs/*.out`
- 工具脚本：`inventory.py`、`stage_pool.py`、`prescreen_cif.py`、`iface_scan.py`、`plan_iter.py`、`seqcheck.py`、`rules.py`

## 3. provenance（历史复用的来源与路径）

- `gen-c01_spec_h11_*`（52 条候选 / 本 run 生成输入 `gen-d02` 之外的近过半候选）来自
  `20261014-arc-nl-vhh-night-r1a-001/workers/lane-a-pose-gen/cand_designs_pdb/`，
  原官方判定见该 run 的 reward 报告；`cp` 后路径为
  `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_*.pdb`
  （逐条原始相对路径在 `cand-pose-a{1,2}.provenance.json` 的 `origin_structure_file`）。
- `gen-a11_spec_a11_*` / `gen-a11v_spec_a11_var_*`（94 条，**从未被任何 run 评过**）来自
  `20261014-arc-nl-vhh-night-r1b-001/workers/route-a-pose-anchored/gen_designs_pdb/`，`cp` 到
  `stage/gen_r1b/`。
- 衍生母本：r1a/r1b Route A lane 已实测候选的 `design.pdb`（其中 14/15 近通过母本见
  `summary.json` 的 `parent_official*` 字段），`cp` 到 `stage/parents/<parent_id>.pdb` 后再跑 `tools.py design`。
- 历史复用母本的官方真值（ipsae / interface_hydrophobicity / sc_rmsd）逐条记在 `summary.json` 与
  `deriv_recs.json` 的 `parent_official` 字段，没有改动、没有重算。

## 4. 时间/吞吐处置与环境问题（如实记录）

- **CPU 是瓶颈，不是 GPU**：容器 `nproc`=4（`cpu.max` 8 核），宿主 load ~470–510。
  `af3/process/process.json` 显示 AF3 推理本体仅 ~2–3 min/条，其余是 CPU 侧后处理
  （numbering / ipSAE / PyRosetta 几何 relax+RMSD）。实测 **~10 min/候选/流**。
- **据此换片**：`reward-report.json` 只在一次调用结束时写、`metrics.json` 才逐条落盘
  （`biology/measure.resume_state` 用 `candidate_sha256` 校验续跑，换候选表必须换 `--output`）。
  为了让官方判定不被 deadline 吃掉，06:12 主动终止了三条长流（pending 22/22/38），
  换成 3 片各 6 条、各带新 `--output` 的调用。长流的逐条真值仍保留在 §B。
- 一次 `reward` 同一 `--output` 复用时出现 `Duplicate candidate sequences` / `already records a
  different evaluation` 两条硬校验，已按“同表同目录、换表换目录”处理；`kill` 进程组时
  `pkill -f` 会误伤自己的 shell，改用 `kill_streams.py` 按 `ps` 精确匹配。
- GPU 租约：`gen-d01` 因 `--gpus 4` 长期 `waiting_gpu`（显存被别人占）被终止，改 `--gpus 6,7` 起 `gen-d02` 成功。
  全部 GPU 程序经 `generate.py`/`tools.py` 的 `gpu_lease` 协调，本 lane 并发 AF3 流 ≤3。

## 5. 设计结构先于评分（时间戳证据）

- `deriv-c10_*/design.pdb`、`deriv-c57_*/design.pdb` 由 `tools.py design` 在 06:0x UTC 生成，
  随后才进入 `reward-s1` 的评分队列。
- `cand_designs_pdb/gen-d02_spec_h11_*.pdb` 由 `collect_designs.py` 在 06:02–06:03 UTC 生成
  （源 `gen-d02/out/intermediate_designs_inverse_folded/*.cif`，BoltzGen 06:02 完成），
  随后才在 06:12 进入 `reward-s3`。
- 所有 reward 只消费已存在的 `design.pdb`；AF3 预测结构仅用于评分，未回填/改造任何设计结构。

## 6. 卡在哪条规则 / 为什么当前工具过不去

- **`ipsae`（阈值 ≥0.6）仍是首要瓶颈**。兄弟 run 合计 221 条实测里 ipsae 失败 120 次；本 run 同样如此。
  同一条设计结构换个单点基团就可能把 ipsae 从 0.58 拉到 0.60 附近或直接掉到 0.4 以下，
  **没有可用的先验**：设计姿态的界面疏水比例/热点接触数对 pass/fail 基本不判别
  （r1a `gen-c01`：PASS hyd 0.656 vs FAIL 0.640；cdr3 接触 4.4 vs 4.8）。只能靠实测反馈收敛。
- **单点也可能崩**：`gen-c01_spec_h11_36/_42` 在生成池里同批同母本却出现 sc_rmsd 27.1/30.7、ipsae≈0；
  历史上 `S54F`、`S52*`、`S57F`、`R99L`、`N53L` 系单点也大面积崩。故本 lane 只保留
  “官方已有 15/15 记录”的位点/基团，且**同位点换基团优先于增点**（叠加双点历史全崩）。
- 若本 run 的 14/15 衍生仍停在同一规则，下一步应放弃“再加一个疏水点”，改为
  **在同一母本的 CDR 上做骨架局部松弛（PyRosetta relax + repack 而非单点 mutate）**，
  或换回 BoltzGen 用**该 14/15 序列作 scaffold 再生成**，而不是继续序列空间穷举。

## 7. 下一步建议

1. 继续消化 `82` + `0` 条 pending：优先 `cand-pose-a1/a2` 里 `gen-c01_spec_h11_*`（新生成设计）
   与 `cand-iter-1.json` 的同位点换基团，按 6 条/片、独立 `--output` 继续切。
2. 剩余 `stage/` 里 **219 − 已评** 条从未评过的姿态锚定设计，是本 run 最便宜的增量；
   按 ~20%/条通过率估，每 10 条约 2 条 15/15。
3. `gen-d02` 只评了 3/32 条，其余 29 条待评；建议下一批优先评满，作为“本 run 生成式姿态锚定”的证据链。
4. 把 `plans_C` 里未送评的同位点换基团（`a04_K102F_swK102*`、`ih31_K57Y_swK57*`、`x19_S30F_swS30*` 等）
   补齐；这些是唯一有明确机理（提高界面疏水/芳香堆积）且已被历史验证的方向。
5. 若要突破 ipsae 瓶颈，建议把预算从“序列单点”转向“**局部骨架/环区形状**”（例如
   BoltzGen 以 14/15 候选为 scaffold 固定 framework 只重设计 CDR3，或 RFantibody 局部设计），
   因为 ipsae 失败集中在 0.45–0.60、而几何/sc_rmsd 普遍有余量。


## A. 送评口径与唯一计数

本 lane 送评候选**按 id 去重后唯一计数**（同一 id 只算一次，官方记录优先）：

| 口径 | 流数 | 唯一候选 | 15/15 | 未过 |
|---|---|---|---|---|
| 官方 `reward-report.json` 已落盘 | 15 | **44** | **17** | 27 |
| 仅逐条 `metrics.json`（调用被终止，无官方 report） | 3 | 8 | 1 | 7 |
| **合计唯一** | 18 | **52** | **18** | 34 |

流明细：

| 流 | 官方 report | evaluated | passed | pending(未测, incomplete) |
|---|---|---|---|---|
| `reward-iter-a3` | 无 | 0 | 0 | 38 |
| `reward-pose-a1` | 无 | 4 | 0 | 22 |
| `reward-pose-a2` | 无 | 4 | 1 | 22 |
| `reward-s1` | 有 | 6 | 4 | 0 |
| `reward-s10` | 有 | 2 | 0 | 0 |
| `reward-s11` | 有 | 2 | 0 | 0 |
| `reward-s12` | 有 | 2 | 1 | 0 |
| `reward-s13` | 有 | 1 | 1 | 0 |
| `reward-s14` | 有 | 1 | 1 | 0 |
| `reward-s15` | 有 | 1 | 1 | 0 |
| `reward-s16` | 有 | 1 | 0 | 0 |
| `reward-s17` | 有 | 1 | 0 | 0 |
| `reward-s2` | 有 | 6 | 3 | 0 |
| `reward-s3` | 有 | 6 | 2 | 0 |
| `reward-s5` | 有 | 6 | 1 | 0 |
| `reward-s7` | 有 | 6 | 2 | 0 |
| `reward-s8` | 有 | 2 | 1 | 0 |
| `reward-s9` | 有 | 2 | 0 | 0 |

## B. 15/15 清单（逐条真值）

| id | 流 | ipsae | interface_hydrophobicity | sc_rmsd | ipTM | pTM | pDockQ2 | 来源 |
|---|---|---|---|---|---|---|---|---|
| `deriv-c10_S53F` | `reward-s1` | 0.739 | 61.90 | 4.14 | 0.90 | 0.89 | 0.798 | 衍生 `gen-c01_spec_h11_10` + S53F |
| `deriv-c40_S53Y` | `reward-s14` | 0.724 | 58.33 | 2.65 | 0.88 | 0.90 | 0.726 | 衍生 `gen-c01_spec_h11_40` + S53Y |
| `deriv-xh60_S30L_swS30F` | `reward-s3` | 0.698 | 52.00 | 2.08 | 0.89 | 0.88 | 0.645 | 衍生 `deriv-xh60_S30L` + S30F |
| `deriv-c26_N54F` | `reward-s12` | 0.676 | 56.52 | 5.33 | 0.88 | 0.84 | 0.431 | 衍生 `gen-c01_spec_h11_26` + N54F |
| `deriv-c10_K100Y` | `reward-s7` | 0.673 | 52.00 | 4.60 | 0.89 | 0.87 | 0.657 | 衍生 `gen-c01_spec_h11_10` + K100Y |
| `gen-d02_spec_h11_22` | `reward-s3` | 0.651 | 52.00 | 2.55 | 0.87 | 0.86 | 0.614 | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) |
| `deriv-c10_S30F` | `reward-s1` | 0.650 | 50.00 | 3.99 | 0.88 | 0.86 | 0.580 | 衍生 `gen-c01_spec_h11_10` + S30F |
| `deriv-h31_K100F_swK100Y` | `reward-s2` | 0.640 | 46.15 | 2.55 | 0.86 | 0.87 | 0.704 | 衍生 `deriv-h31_K100F` + K100Y |
| `deriv-c10_S53Y` | `reward-s1` | 0.637 | 48.00 | 5.55 | 0.87 | 0.86 | 0.576 | 衍生 `gen-c01_spec_h11_10` + S53Y |
| `deriv-c57_K100W` | `reward-s7` | 0.636 | 45.45 | 4.21 | 0.87 | 0.88 | 0.760 | 衍生 `gen-c01_spec_h11_57` + K100W |
| `deriv-g31_K100F_swK100W` | `reward-s2` | 0.633 | 48.00 | 3.01 | 0.88 | 0.87 | 0.708 | 衍生 `deriv-g31_K100F` + K100W |
| `deriv-a25_S53F_swS53Y` | `reward-s2` | 0.633 | 50.00 | 5.80 | 0.86 | 0.88 | 0.588 | 衍生 `deriv-a25_S53F` + S53Y |
| `deriv-c59_S53F` | `reward-s15` | 0.632 | 60.87 | 3.15 | 0.87 | 0.87 | 0.572 | 衍生 `gen-c01_spec_h11_59` + S53F |
| `deriv-c10_S31W` | `reward-s1` | 0.625 | 50.00 | 4.60 | 0.87 | 0.86 | 0.619 | 衍生 `gen-c01_spec_h11_10` + S31W |
| `deriv-c16_S53Y` | `reward-s13` | 0.620 | 50.00 | 4.90 | 0.86 | 0.86 | 0.432 | 衍生 `gen-c01_spec_h11_16` + S53Y |
| `deriv-ih31_K57Y_swK57F` | `reward-s8` | 0.611 | 50.00 | 1.59 | 0.84 | 0.87 | 0.669 | 衍生 `deriv-ih31_K57Y` + K57F |
| `deriv-c43_S30F` | `reward-s5` | 0.611 | 51.85 | 3.70 | 0.85 | 0.88 | 0.567 | 衍生 `gen-c01_spec_h11_43` + S30F |
| `gen-c01_spec_h11_15` | `reward-pose-a2` | 0.605 | 45.83 | 4.67 | 0.85 | 0.84 | 0.459 | 20261014-arc-nl-vhh-night-r1a-001 |

## C. 14/15（只差一条规则）的规则与真值

| id | 流 | failed rule | 真值 | 阈值 | 差值 | 母本 |
|---|---|---|---|---|---|---|
| `gen-c01_spec_h11_10` | `reward-pose-a2` | `interface_hydrophobicity` | 44.44 | ge 45 | -0.56 | - |
| `deriv-c57_K100F` | `reward-s7` | `interface_hydrophobicity` | 43.48 | ge 45 | -1.52 | gen-c01_spec_h11_57 |
| `gen-d02_spec_h11_27` | `reward-s5` | `interface_hydrophobicity` | 36.36 | ge 45 | -8.64 | - |
| `deriv-a04_K102F_swK102Y` | `reward-s8` | `ipsae` | 0.5989 | ge 0.6 | -0.001111 | deriv-a04_K102F |
| `deriv-g31_K100F_swK100Y` | `reward-s2` | `ipsae` | 0.5922 | ge 0.6 | -0.007816 | deriv-g31_K100F |
| `deriv-c40_S53F` | `reward-s11` | `ipsae` | 0.5905 | ge 0.6 | -0.009521 | gen-c01_spec_h11_40 |
| `deriv-c10_K100F` | `reward-s7` | `ipsae` | 0.588 | ge 0.6 | -0.01195 | gen-c01_spec_h11_10 |
| `deriv-a25_S53F_swS53W` | `reward-s3` | `ipsae` | 0.5496 | ge 0.6 | -0.0504 | deriv-a25_S53F |
| `deriv-c57_S30F` | `reward-s1` | `ipsae` | 0.5335 | ge 0.6 | -0.06653 | gen-c01_spec_h11_57 |
| `deriv-h31_R108L_swR108Y` | `reward-s2` | `ipsae` | 0.5168 | ge 0.6 | -0.08316 | deriv-h31_R108L |
| `deriv-c10_K100W` | `reward-s7` | `ipsae` | 0.4958 | ge 0.6 | -0.1042 | gen-c01_spec_h11_10 |
| `deriv-c16_S53F` | `reward-s11` | `ipsae` | 0.4957 | ge 0.6 | -0.1043 | gen-c01_spec_h11_16 |
| `deriv-c43_S53Y` | `reward-s5` | `ipsae` | 0.4896 | ge 0.6 | -0.1104 | gen-c01_spec_h11_43 |
| `deriv-c43_S53F` | `reward-s5` | `ipsae` | 0.4773 | ge 0.6 | -0.1227 | gen-c01_spec_h11_43 |
| `gen-c01_spec_h11_29` | `reward-s10` | `ipsae` | 0.4166 | ge 0.6 | -0.1834 | - |
| `gen-c01_spec_h11_43` | `reward-pose-a1` | `ipsae` | 0.4077 | ge 0.6 | -0.1923 | - |
| `gen-c01_spec_h11_20` | `reward-pose-a2` | `ipsae` | 0.3838 | ge 0.6 | -0.2162 | - |

## D. 15 项规则失败次数（本 lane 全部唯一候选，52 条）

| rule | threshold | failed |
|---|---|---|
| `sc_rmsd` | lt 6.0 | 13 |
| `clashes` | lt 1 | 0 |
| `pdockq2` | gt 0.23 | 11 |
| `external_plddt` | ge 0.8 | 9 |
| `external_iptm` | ge 0.75 | 11 |
| `external_ptm` | ge 0.8 | 12 |
| `external_pae` | lt 8 | 10 |
| `ipsae` | ge 0.6 | 30 |
| `binder_near_hotspot` | eq True | 5 |
| `cdr3_hotspot_contacts` | ge 1 | 4 |
| `percent_interface_cdr` | ge 0.5 | 4 |
| `interface_shape_comp` | ge 0.6 | 3 |
| `interface_hbonds` | ge 3 | 1 |
| `surface_hydrophobicity` | le 0.4 | 1 |
| `interface_hydrophobicity` | ge 45 | 7 |

## E. 未完成（pending，如实记 incomplete）

- 官方 report 流中未测完：**0** 条
- 仅 metrics 流（被终止）中未测：**82** 条

被终止长流的 pending（按流分组，均为未测、无真值）：

- `reward-iter-a3`（38）：`deriv-c10_S30F`, `deriv-c10_S31W`, `deriv-c10_S53F`, `deriv-c10_S53Y`, `deriv-c57_S30F`, `deriv-c57_S31W`, `gen-d02_spec_h11_08`, `gen-d02_spec_h11_22`, `gen-d02_spec_h11_11`, `gen-d02_spec_h11_14`, `gen-d02_spec_h11_13`, `deriv-c57_S53F`, `deriv-c43_S30F`, `deriv-c43_S31W`, `deriv-c43_S53F`, `deriv-c43_S53Y`, `deriv-h31_R108L_swR108F`, `deriv-h31_R108L_swR108Y`, `deriv-g31_K100F_swK100Y`, `deriv-g31_K100F_swK100W`, `deriv-a25_S53F_swS53Y`, `deriv-a25_S53F_swS53W`, `deriv-h31_K100F_swK100Y`, `deriv-h31_K100F_swK100W`, `deriv-ih31_S54Y_swS54F`, `deriv-ih31_S54Y_swS54W`, `deriv-a04_K102F_swK102Y`, `deriv-a04_K102F_swK102W`, `deriv-xh60_S30L_swS30F`, `deriv-xh60_S30L_swS30Y`, `deriv-xh60_S30L_swS30W`, `deriv-ih31_K57Y_swK57F`, `deriv-ih31_K57Y_swK57W`, `deriv-x19_S30F_swS30Y`, `deriv-x19_S30F_swS30H`, `deriv-x19_S30F_swS30M`, `deriv-h31_N53L_swN53F`, `deriv-h31_N53L_swN53Y`
- `reward-pose-a1`（22）：`gen-c01_spec_h11_29`, `gen-c01_spec_h11_56`, `gen-c01_spec_h11_60`, `gen-c01_spec_h11_01`, `gen-c01_spec_h11_06`, `gen-c01_spec_h11_35`, `gen-c01_spec_h11_46`, `gen-c01_spec_h11_50`, `gen-c01_spec_h11_53`, `gen-a11_spec_a11_31`, `gen-a11_spec_a11_46`, `gen-a11_spec_a11_34`, `gen-a11_spec_a11_45`, `gen-a11_spec_a11_27`, `gen-a11_spec_a11_42`, `gen-a11_spec_a11_24`, `gen-a11_spec_a11_30`, `gen-a11_spec_a11_32`, `gen-a11_spec_a11_62`, `gen-a11_spec_a11_22`, `gen-a11_spec_a11_29`, `gen-a11_spec_a11_35`
- `reward-pose-a2`（22）：`gen-c01_spec_h11_38`, `gen-c01_spec_h11_45`, `gen-c01_spec_h11_54`, `gen-c01_spec_h11_25`, `gen-c01_spec_h11_44`, `gen-c01_spec_h11_63`, `gen-c01_spec_h11_37`, `gen-c01_spec_h11_41`, `gen-c01_spec_h11_47`, `gen-a11_spec_a11_57`, `gen-a11_spec_a11_18`, `gen-a11_spec_a11_20`, `gen-a11_spec_a11_28`, `gen-a11_spec_a11_37`, `gen-a11_spec_a11_02`, `gen-a11_spec_a11_14`, `gen-a11_spec_a11_33`, `gen-a11_spec_a11_36`, `gen-a11_spec_a11_38`, `gen-a11_spec_a11_43`, `gen-a11_spec_a11_47`, `gen-a11_spec_a11_53`

## F. 全量逐条真值（官方 report 流）

| id | 流 | `ipsae` | `interface_hydrophobicity` | `sc_rmsd` | `external_iptm` | `external_ptm` | `pdockq2` | `external_pae` | `external_plddt` | `percent_interface_cdr` | `cdr3_hotspot_contacts` | `interface_shape_comp` | `interface_hbonds` | `surface_hydrophobicity` | `clashes` | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deriv-c10_S30F` | `reward-s1` | 0.6503 | 50 | 3.99 | 0.88 | 0.86 | 0.5795 | 4.006 | 0.9089 | 0.7308 | 4 | 0.71 | 11 | 0.34 | 0 | - |
| `deriv-c10_S31W` | `reward-s1` | 0.6251 | 50 | 4.6 | 0.87 | 0.86 | 0.6186 | 3.966 | 0.9082 | 0.7308 | 5 | 0.72 | 13 | 0.34 | 0 | - |
| `deriv-c10_S53F` | `reward-s1` | 0.7388 | 61.9 | 4.14 | 0.9 | 0.89 | 0.7976 | 3.275 | 0.9318 | 0.7143 | 4 | 0.75 | 11 | 0.34 | 0 | - |
| `deriv-c10_S53Y` | `reward-s1` | 0.637 | 48 | 5.55 | 0.87 | 0.86 | 0.5764 | 3.923 | 0.9213 | 0.76 | 4 | 0.7 | 16 | 0.34 | 0 | - |
| `deriv-c26_N54F` | `reward-s12` | 0.6757 | 56.52 | 5.33 | 0.88 | 0.84 | 0.4314 | 4.5 | 0.8922 | 0.7391 | 4 | 0.74 | 14 | 0.37 | 0 | - |
| `deriv-c16_S53Y` | `reward-s13` | 0.62 | 50 | 4.9 | 0.86 | 0.86 | 0.4317 | 4.267 | 0.8954 | 0.75 | 5 | 0.74 | 13 | 0.35 | 0 | - |
| `deriv-c40_S53Y` | `reward-s14` | 0.7241 | 58.33 | 2.65 | 0.88 | 0.9 | 0.7264 | 3.266 | 0.93 | 0.75 | 5 | 0.78 | 12 | 0.35 | 0 | - |
| `deriv-c59_S53F` | `reward-s15` | 0.6322 | 60.87 | 3.15 | 0.87 | 0.87 | 0.5719 | 4.004 | 0.9098 | 0.7391 | 5 | 0.78 | 14 | 0.33 | 0 | - |
| `deriv-a25_S53F_swS53Y` | `reward-s2` | 0.633 | 50 | 5.8 | 0.86 | 0.88 | 0.5883 | 3.75 | 0.9199 | 0.9167 | 5 | 0.79 | 15 | 0.36 | 0 | - |
| `deriv-g31_K100F_swK100W` | `reward-s2` | 0.633 | 48 | 3.01 | 0.88 | 0.87 | 0.7077 | 3.62 | 0.927 | 0.76 | 6 | 0.68 | 13 | 0.35 | 0 | - |
| `deriv-h31_K100F_swK100Y` | `reward-s2` | 0.6395 | 46.15 | 2.55 | 0.86 | 0.87 | 0.7043 | 3.797 | 0.9182 | 0.7692 | 6 | 0.72 | 15 | 0.32 | 0 | - |
| `deriv-xh60_S30L_swS30F` | `reward-s3` | 0.698 | 52 | 2.08 | 0.89 | 0.88 | 0.6453 | 3.783 | 0.9157 | 0.76 | 6 | 0.73 | 16 | 0.38 | 0 | - |
| `gen-d02_spec_h11_22` | `reward-s3` | 0.6511 | 52 | 2.55 | 0.87 | 0.86 | 0.6135 | 3.772 | 0.9169 | 0.76 | 5 | 0.69 | 12 | 0.33 | 0 | - |
| `deriv-c43_S30F` | `reward-s5` | 0.6109 | 51.85 | 3.7 | 0.85 | 0.88 | 0.5674 | 3.63 | 0.9238 | 0.7778 | 5 | 0.71 | 10 | 0.37 | 0 | - |
| `deriv-c10_K100Y` | `reward-s7` | 0.6734 | 52 | 4.6 | 0.89 | 0.87 | 0.6571 | 3.696 | 0.9213 | 0.72 | 4 | 0.75 | 18 | 0.36 | 0 | - |
| `deriv-c57_K100W` | `reward-s7` | 0.6361 | 45.45 | 4.21 | 0.87 | 0.88 | 0.7601 | 3.402 | 0.9338 | 0.7273 | 5 | 0.68 | 16 | 0.34 | 0 | - |
| `deriv-ih31_K57Y_swK57F` | `reward-s8` | 0.6111 | 50 | 1.59 | 0.84 | 0.87 | 0.6695 | 3.98 | 0.9177 | 0.75 | 6 | 0.72 | 15 | 0.32 | 0 | - |
| `deriv-c57_S30F` | `reward-s1` | 0.5335 | 50 | 4.19 | 0.83 | 0.87 | 0.6819 | 3.924 | 0.9259 | 0.75 | 5 | 0.71 | 11 | 0.33 | 0 | ipsae |
| `gen-c01_spec_h11_29` | `reward-s10` | 0.4166 | 50 | 3.73 | 0.76 | 0.82 | 0.4666 | 4.67 | 0.9082 | 0.75 | 6 | 0.69 | 15 | 0.35 | 0 | ipsae |
| `deriv-c16_S53F` | `reward-s11` | 0.4957 | 58.33 | 3.71 | 0.82 | 0.86 | 0.4958 | 4.233 | 0.9107 | 0.75 | 6 | 0.79 | 14 | 0.33 | 0 | ipsae |
| `deriv-c40_S53F` | `reward-s11` | 0.5905 | 54.17 | 3.46 | 0.85 | 0.87 | 0.6939 | 3.702 | 0.9278 | 0.75 | 5 | 0.73 | 12 | 0.34 | 0 | ipsae |
| `deriv-g31_K100F_swK100Y` | `reward-s2` | 0.5922 | 52.17 | 3.46 | 0.87 | 0.86 | 0.6813 | 3.758 | 0.9245 | 0.7826 | 5 | 0.68 | 12 | 0.33 | 0 | ipsae |
| `deriv-h31_R108L_swR108Y` | `reward-s2` | 0.5168 | 47.83 | 2.91 | 0.82 | 0.84 | 0.4551 | 4.684 | 0.894 | 0.8261 | 7 | 0.68 | 15 | 0.3 | 0 | ipsae |
| `deriv-a25_S53F_swS53W` | `reward-s3` | 0.5496 | 52.38 | 4.52 | 0.84 | 0.87 | 0.5883 | 3.96 | 0.9164 | 0.9524 | 5 | 0.76 | 10 | 0.35 | 0 | ipsae |
| `deriv-c43_S53F` | `reward-s5` | 0.4773 | 56.52 | 2.99 | 0.81 | 0.85 | 0.554 | 4.316 | 0.9195 | 0.7391 | 6 | 0.74 | 13 | 0.32 | 0 | ipsae |
| `deriv-c43_S53Y` | `reward-s5` | 0.4896 | 50 | 3.05 | 0.8 | 0.85 | 0.5529 | 4.233 | 0.9195 | 0.7692 | 6 | 0.71 | 13 | 0.36 | 0 | ipsae |
| `gen-d02_spec_h11_27` | `reward-s5` | 0.6136 | 36.36 | 2.64 | 0.85 | 0.86 | 0.583 | 3.964 | 0.9109 | 0.8636 | 5 | 0.73 | 12 | 0.34 | 0 | interface_hydrophobicity |
| `deriv-c10_K100F` | `reward-s7` | 0.588 | 48.15 | 4.06 | 0.86 | 0.86 | 0.605 | 3.984 | 0.916 | 0.7407 | 5 | 0.69 | 13 | 0.37 | 0 | ipsae |
| `deriv-c10_K100W` | `reward-s7` | 0.4958 | 52 | 4.54 | 0.83 | 0.84 | 0.5347 | 4.264 | 0.9101 | 0.76 | 4 | 0.71 | 14 | 0.35 | 0 | ipsae |
| `deriv-c57_K100F` | `reward-s7` | 0.6282 | 43.48 | 3.7 | 0.88 | 0.88 | 0.7495 | 3.423 | 0.9329 | 0.7391 | 5 | 0.69 | 11 | 0.32 | 0 | interface_hydrophobicity |
| `deriv-a04_K102F_swK102Y` | `reward-s8` | 0.5989 | 56.52 | 4.1 | 0.84 | 0.87 | 0.682 | 3.654 | 0.9212 | 0.7391 | 5 | 0.69 | 15 | 0.31 | 0 | ipsae |
| `gen-c01_spec_h11_56` | `reward-s10` | 0.5701 | 52.63 | 9.24 | 0.84 | 0.87 | 0.4982 | 3.885 | 0.9112 | 0.9474 | 5 | 0.69 | 11 | 0.35 | 0 | sc_rmsd, ipsae |
| `deriv-ih31_S54Y_swS54F` | `reward-s3` | 0.6581 | 31.82 | 9.76 | 0.87 | 0.81 | 0.5474 | 5.654 | 0.8693 | 0.9091 | 8 | 0.74 | 15 | 0.36 | 0 | sc_rmsd, interface_hydrophobicity |
| `deriv-c57_K100Y` | `reward-s7` | 0.5303 | 41.67 | 3.61 | 0.85 | 0.86 | 0.6611 | 3.885 | 0.9242 | 0.75 | 5 | 0.63 | 12 | 0.33 | 0 | ipsae, interface_hydrophobicity |
| `gen-d02_spec_h11_24` | `reward-s5` | 0.4932 | 33.33 | 6.98 | 0.82 | 0.84 | 0.3644 | 4.552 | 0.9065 | 0.9524 | 5 | 0.69 | 8 | 0.35 | 0 | sc_rmsd, ipsae, interface_hydrophobicity |
| `deriv-h31_R108L_swR108F` | `reward-s2` | 0.1188 | 50 | 5.12 | 0.59 | 0.75 | 0.1201 | 7.212 | 0.875 | 0.7727 | 6 | 0.65 | 11 | 0.3 | 0 | pdockq2, external_iptm, external_ptm, ipsae |
| `deriv-c57_S31W` | `reward-s5` | 0.08499 | 55 | 8.89 | 0.55 | 0.74 | 0.0619 | 8.034 | 0.8585 | 0.95 | 7 | 0.71 | 7 | 0.35 | 0 | sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `deriv-c57_S53F` | `reward-s1` | 0 | 52.94 | 27.64 | 0.14 | 0.61 | 0.012 | 13.3 | 0.7999 | 0.5882 | 2 | 0.71 | 7 | 0.32 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot |
| `deriv-c16_S53W` | `reward-s16` | 0 | 63.64 | 25.71 | 0.1 | 0.4 | 0.0104 | 16.69 | 0.6666 | 0.7273 | 2 | 0.55 | 3 | 0.38 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, interface_shape_comp |
| `gen-d02_spec_h11_28` | `reward-s9` | 0 | 53.57 | 27.83 | 0.13 | 0.39 | 0.01 | 17.9 | 0.5502 | 0.5357 | 0 | 0.6 | 8 | 0.36 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts |
| `deriv-c59_S53Y` | `reward-s17` | 0 | 50 | 22.92 | 0.15 | 0.42 | 0.0111 | 15.77 | 0.6227 | 0.4231 | 3 | 0.52 | 12 | 0.38 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_shape_comp |
| `deriv-c26_S30F` | `reward-s12` | 0 | 50 | 31.86 | 0.16 | 0.46 | 0.0112 | 16.21 | 0.6532 | 0.8571 | 0 | 0.73 | 3 | 0.41 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, surface_hydrophobicity |
| `gen-d02_spec_h11_13` | `reward-s3` | 0 | 66.67 | 40.41 | 0.12 | 0.39 | 0.0104 | 18.92 | 0.4879 | 0.3333 | 1 | 0.52 | 4 | 0.39 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, percent_interface_cdr, interface_shape_comp |
| `gen-d02_spec_h11_08` | `reward-s3` | 0 | 56.25 | 43.59 | 0.19 | 0.43 | 0.0114 | 17.06 | 0.4999 | 0.25 | 0 | 0.63 | 2 | 0.39 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_hbonds |

## G. 全量逐条真值（仅 metrics.json 的长流，调用被终止）

| id | 流 | `ipsae` | `interface_hydrophobicity` | `sc_rmsd` | `external_iptm` | `external_ptm` | `pdockq2` | `external_pae` | `external_plddt` | `percent_interface_cdr` | `cdr3_hotspot_contacts` | `interface_shape_comp` | `interface_hbonds` | `surface_hydrophobicity` | `clashes` | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `gen-c01_spec_h11_15` | `reward-pose-a2` | 0.605 | 45.83 | 4.67 | 0.85 | 0.84 | 0.4585 | 4.234 | 0.9036 | 0.75 | 4 | 0.68 | 15 | 0.33 | 0 | - |
| `gen-c01_spec_h11_43` | `reward-pose-a1` | 0.4077 | 46.15 | 3.72 | 0.78 | 0.82 | 0.4528 | 4.51 | 0.9114 | 0.7692 | 6 | 0.75 | 13 | 0.33 | 0 | ipsae |
| `gen-c01_spec_h11_10` | `reward-pose-a2` | 0.7179 | 44.44 | 3.5 | 0.9 | 0.88 | 0.6961 | 3.583 | 0.9191 | 0.7407 | 4 | 0.72 | 15 | 0.32 | 0 | interface_hydrophobicity |
| `gen-c01_spec_h11_20` | `reward-pose-a2` | 0.3838 | 45.83 | 3.84 | 0.79 | 0.82 | 0.4475 | 4.553 | 0.9095 | 0.7917 | 5 | 0.74 | 17 | 0.32 | 0 | ipsae |
| `gen-c01_spec_h11_57` | `reward-pose-a1` | 0.5778 | 38.46 | 4.2 | 0.85 | 0.88 | 0.7338 | 3.622 | 0.933 | 0.7692 | 5 | 0.71 | 9 | 0.31 | 0 | ipsae, interface_hydrophobicity |
| `gen-c01_spec_h11_58` | `reward-pose-a2` | 0.4349 | 48 | 4.93 | 0.79 | 0.78 | 0.3284 | 6.195 | 0.8456 | 0.76 | 5 | 0.72 | 9 | 0.37 | 0 | external_ptm, ipsae |
| `gen-c01_spec_h11_36` | `reward-pose-a1` | 0 | 57.89 | 27.11 | 0.1 | 0.38 | 0.0095 | 18.42 | 0.534 | 0.6842 | 3 | 0.7 | 4 | 0.36 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `gen-c01_spec_h11_42` | `reward-pose-a1` | 0 | 52.17 | 30.66 | 0.21 | 0.38 | 0.0101 | 18.66 | 0.5005 | 0.4348 | 0 | 0.67 | 7 | 0.4 | 0 | sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr |

## H. 历史复用 provenance（逐条）

| id | 来源 | 母本来源相对路径 / 生成来源 | 本 run 内落盘路径 | 官方母本真值（本 run 未重算） |
|---|---|---|---|---|
| `deriv-a04_K102F_swK102Y` | 衍生（母本 `deriv-a04_K102F`） | `workers/route-a-pose-anchored/deriv-a04_K102F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-a04_K102F.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.574715 / hyd 52.17 / sc_rmsd 3.75 |
| `deriv-a25_S53F_swS53W` | 衍生（母本 `deriv-a25_S53F`） | `workers/route-a-pose-anchored/deriv-a25_S53F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-a25_S53F.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.584412 / hyd 57.69 / sc_rmsd 3.07 |
| `deriv-a25_S53F_swS53Y` | 衍生（母本 `deriv-a25_S53F`） | `workers/route-a-pose-anchored/deriv-a25_S53F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-a25_S53F.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.584412 / hyd 57.69 / sc_rmsd 3.07 |
| `deriv-c10_K100F` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_K100W` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_K100Y` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_S30F` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_S31W` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_S53F` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c10_S53Y` | 衍生（母本 `gen-c01_spec_h11_10`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 母本 failed_rules None / ipsae 0.718 / hyd None / sc_rmsd None |
| `deriv-c16_S53F` | 衍生（母本 `gen-c01_spec_h11_16`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_16.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_16.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.597925 / hyd 50.0 / sc_rmsd 4.03 |
| `deriv-c16_S53W` | 衍生（母本 `gen-c01_spec_h11_16`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_16.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_16.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.597925 / hyd 50.0 / sc_rmsd 4.03 |
| `deriv-c16_S53Y` | 衍生（母本 `gen-c01_spec_h11_16`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_16.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_16.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.597925 / hyd 50.0 / sc_rmsd 4.03 |
| `deriv-c26_N54F` | 衍生（母本 `gen-c01_spec_h11_26`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_26.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_26.pdb` | 母本 failed_rules [] / ipsae 0.7391 / hyd 60.0 / sc_rmsd 4.4 |
| `deriv-c26_S30F` | 衍生（母本 `gen-c01_spec_h11_26`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_26.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_26.pdb` | 母本 failed_rules [] / ipsae 0.7391 / hyd 60.0 / sc_rmsd 4.4 |
| `deriv-c40_S53F` | 衍生（母本 `gen-c01_spec_h11_40`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_40.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_40.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.59002 / hyd 50.0 / sc_rmsd 2.85 |
| `deriv-c40_S53Y` | 衍生（母本 `gen-c01_spec_h11_40`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_40.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_40.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.59002 / hyd 50.0 / sc_rmsd 2.85 |
| `deriv-c43_S30F` | 衍生（母本 `gen-c01_spec_h11_43`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_43.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_43.pdb` | 母本 failed_rules None / ipsae 0.408 / hyd None / sc_rmsd None |
| `deriv-c43_S53F` | 衍生（母本 `gen-c01_spec_h11_43`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_43.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_43.pdb` | 母本 failed_rules None / ipsae 0.408 / hyd None / sc_rmsd None |
| `deriv-c43_S53Y` | 衍生（母本 `gen-c01_spec_h11_43`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_43.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_43.pdb` | 母本 failed_rules None / ipsae 0.408 / hyd None / sc_rmsd None |
| `deriv-c57_K100F` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c57_K100W` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c57_K100Y` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c57_S30F` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c57_S31W` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c57_S53F` | 衍生（母本 `gen-c01_spec_h11_57`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 母本 failed_rules None / ipsae 0.578 / hyd None / sc_rmsd None |
| `deriv-c59_S53F` | 衍生（母本 `gen-c01_spec_h11_59`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_59.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_59.pdb` | 母本 failed_rules [] / ipsae 0.6798 / hyd 54.17 / sc_rmsd 2.16 |
| `deriv-c59_S53Y` | 衍生（母本 `gen-c01_spec_h11_59`） | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_59.pdb` | `workers/route-a-pose-anchored/stage/parents/gen-c01_spec_h11_59.pdb` | 母本 failed_rules [] / ipsae 0.6798 / hyd 54.17 / sc_rmsd 2.16 |
| `deriv-g31_K100F_swK100W` | 衍生（母本 `deriv-g31_K100F`） | `workers/lane-a-pose-gen/deriv/g31_K100F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-g31_K100F.pdb` | 母本 failed_rules ['interface_hydrophobicity'] / ipsae 0.668729 / hyd 40.0 / sc_rmsd 3.36 |
| `deriv-g31_K100F_swK100Y` | 衍生（母本 `deriv-g31_K100F`） | `workers/lane-a-pose-gen/deriv/g31_K100F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-g31_K100F.pdb` | 母本 failed_rules ['interface_hydrophobicity'] / ipsae 0.668729 / hyd 40.0 / sc_rmsd 3.36 |
| `deriv-h31_K100F_swK100Y` | 衍生（母本 `deriv-h31_K100F`） | `workers/route-a-pose-anchored/deriv-h31_K100F/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-h31_K100F.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.580951 / hyd 46.15 / sc_rmsd 2.54 |
| `deriv-h31_R108L_swR108F` | 衍生（母本 `deriv-h31_R108L`） | `workers/route-a-pose-anchored/deriv-h31_R108L/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-h31_R108L.pdb` | 母本 failed_rules ['interface_hydrophobicity'] / ipsae 0.669418 / hyd 42.86 / sc_rmsd 2.42 |
| `deriv-h31_R108L_swR108Y` | 衍生（母本 `deriv-h31_R108L`） | `workers/route-a-pose-anchored/deriv-h31_R108L/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-h31_R108L.pdb` | 母本 failed_rules ['interface_hydrophobicity'] / ipsae 0.669418 / hyd 42.86 / sc_rmsd 2.42 |
| `deriv-ih31_K57Y_swK57F` | 衍生（母本 `deriv-ih31_K57Y`） | `workers/route-a-pose-anchored/deriv-ih31_K57Y/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-ih31_K57Y.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.541957 / hyd 52.17 / sc_rmsd 2.24 |
| `deriv-ih31_S54Y_swS54F` | 衍生（母本 `deriv-ih31_S54Y`） | `workers/route-a-pose-anchored/deriv-ih31_S54Y/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-ih31_S54Y.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.576936 / hyd 48.15 / sc_rmsd 2.41 |
| `deriv-xh60_S30L_swS30F` | 衍生（母本 `deriv-xh60_S30L`） | `workers/route-a-pose-anchored/deriv-xh60_S30L/design.pdb` | `workers/route-a-pose-anchored/stage/parents/deriv-xh60_S30L.pdb` | 母本 failed_rules ['ipsae'] / ipsae 0.556988 / hyd 56.52 / sc_rmsd 2.48 |
| `gen-c01_spec_h11_10` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_10.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_10.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_15` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_15.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_15.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_20` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_20.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_20.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_29` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_29.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_29.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_36` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_36.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_36.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_42` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_42.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_42.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_43` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_43.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_43.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_56` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_56.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_56.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_57` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_57.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_57.pdb` | 无（首次送评） |
| `gen-c01_spec_h11_58` | 20261014-arc-nl-vhh-night-r1a-001 | `workers/lane-a-pose-gen/cand_designs_pdb/gen-c01_spec_h11_58.pdb` | `workers/route-a-pose-anchored/stage/gen_r1a/gen-c01_spec_h11_58.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_08` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_08.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_08.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_13` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_13.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_13.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_22` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_22.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_22.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_24` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_24.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_24.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_27` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_27.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_27.pdb` | 无（首次送评） |
| `gen-d02_spec_h11_28` | 20261014-arc-nl-vhh-night-r1a-002 (this run, gen-d02) | `workers/route-a-pose-anchored/gen-d02/out/intermediate_designs_inverse_folded/spec_h11_28.cif` | `workers/route-a-pose-anchored/cand_designs_pdb/gen-d02_spec_h11_28.pdb` | 无（首次送评） |

