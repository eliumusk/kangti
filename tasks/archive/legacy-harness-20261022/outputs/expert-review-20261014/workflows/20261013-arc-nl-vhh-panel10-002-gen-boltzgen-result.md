# ARC N-lobe VHH · BoltzGen 生成式扩量 lane（第 1 轮）— result

> **声明**：全部指标都是 **固定 15 项结构筛选** 的模型评分证据，**不是**实验结合/功能结论。未评分 ≠ 通过 ≠ 失败（单独记为“未完成”）。
> 工作目录：`workers/gen-boltzgen/`（run 根 `/data/fenyiliu/kangti/runs/20261013-arc-nl-vhh-panel10-002`）。
> 完整逐条清单见 `workers/gen-boltzgen/final_report.txt`（`final_report.py` 生成），机器可读汇总见 `summary_candidates.json`。

## 0. 摘要（14:12 UTC 最终账）

- 工具：**BoltzGen 0.3.2**（`assets/envs/boltzgen`），协议 `nanobody-anything`；本 lane 唯一有效模式 = **姿态锚定（pose-anchored）**：以实验晶体 H11（B 链）为 scaffold，framework 固定、CDR `26..33,51..58,97..115` 就地重设计，抗原 A 链 + 热点 13/16/35 为条件。
- 送评：**278 条**候选（18 个 reward 流；其中 **非生成式兜底 lane 96 条**，单独统计）。
- 结果：**measured 232 / full-pass 79 / 14-15 近通过 39 / 13-15 共 25 / AF3 计算失败 8**（另有 pending 未完成）。
- **本 lane（BoltzGen 姿态锚定生成式）单独：full = 15，near14 = 27，13 = 19，measured = 111**。
- 本 lane 最佳全通过：`gen-a01_spec_h11_36`（sc_rmsd 1.94 Å / ipTM 0.89 / ipSAE 0.7092 / pDockQ2 0.8018 / iHydro 45.83 / H-bonds 13）；综合最佳 `gen-a04_spec_h11_01`（pDockQ2 0.8293、iHydro 50.0）。
- **反馈 01 结论被验证并放大**：产出靠 **规模 + 预筛排序**，不靠换 spec。同一 `spec_h11` 内既有 1.94 Å 通过，也有 45 Å 崩溃；把预筛靠前的候选批量送评后，本 lane 通过/近通过数从 2/3 涨到 15/27。

## 1. 关键方法学发现（决定成败）

1. **姿态锚定是唯一能过门的模式**。与本表位无关的 de novo 姿态全部崩（历史证据；本轮未再投入）。
2. **必须剥离 BoltzGen 未建侧链的 `0,0,0` 占位原子**：用 `src/biology/structures.py::cif_to_pdb(..., drop_zero=True)`（封装在 `to_pdb.py` / `collect_designs.py`）把 inverse-folded CIF 转 PDB，否则 reward 的 `pdb_sequences` 直接拒绝该文件、整候选算 error。
3. **在“设计姿态”上预筛**（`prescreen2.py`）：副本内界面疏水比例 + CDR3 热点接触数，作为送评**排序**工具（不替代评分）。实测 prescreen 疏水比例与 reward `interface_hydrophobicity` 弱相关（Pearson r≈0.28, n=34）→ 只能排序，产量仍来自规模。
4. 收尾阶段的 `cand_rank_01..04` 即按 prescreen 降序取的前 64 条，是 14/15 与 13/15 的主要增量来源。

## 2. 固定输入 / 配置（相对 run 根）

| 文件 | 作用 |
|---|---|
| `workers/gen-boltzgen/spec_h11.yaml` | entities = ARC A 链（`targets/arc-nl/seed-complex.pdb` chain A）+ `h11_scaffold.yaml` |
| `workers/gen-boltzgen/h11_scaffold.yaml` | H11 骨架固定；`design: B 26..33,51..58,97..115`；`structure_groups` 同位置 visibility 0 |
| `workers/gen-boltzgen/spec_h11_var.yaml` / `h11_scaffold_var.yaml` | 同上，CDR3 长度可变（res 98 插 1..14），多样性对照 |

## 3. 确切命令

姿态锚定生成（每个 shard 一张 GPU；`--dry-run` 先验证）：
```bash
python3 src/generate.py --tool boltzgen --workspace $WS \
  --output workers/gen-boltzgen/gen-a01 --gpus 2 --timeout 4800 -- \
  run --protocol nanobody-anything --num_designs 40 --budget 40 \
  --devices 1 --num_workers 0 --output $TASK/gen-a01/out $TASK/spec_h11.yaml
```
`gen2-*` 追加 `--steps design inverse_folding`；`gen-a05` 用 `spec_h11_var.yaml`。

纯 inverse-fold（晶体锚定序列扩量，`if1`）：
```bash
python3 src/generate.py --tool boltzgen --workspace $WS --output workers/gen-boltzgen/if1 --gpus 5 --timeout 2400 -- \
  run --protocol nanobody-anything --only_inverse_fold --inverse_fold_num_sequences 64 \
  --devices 1 --num_workers 0 --output $TASK/if1/out $TASK/spec_h11.yaml \
  --cache /data/fenyiliu/kangti/assets/models/boltzgen --use_kernels false
```
（仅 inverse-fold 成功产出 64 序列；随后 folding 阶段 SIGKILL=OOM，序列仍可用。）

序列 repack 成完整 A/B 设计 PDB（兜底 lane 也用；`sample` + `design`）：
```bash
python3 src/tools.py --context $WS/context.json design \
  --output workers/gen-boltzgen/if1-design-00 --sequence <seqB>
python3 src/tools.py --context $WS/context.json sample \
  --output workers/gen-boltzgen/sample-crystal-01 --seed 20260929 \
  --positions 26-33,51-58,97-115 --count 64 --temperature 0.2
```

送评（≤16 条/次；`pending_candidates` 非空 → 同 candidates 文件 + 同 `--output` 续跑）：
```bash
python3 src/tools.py --context $WS/context.json reward \
  --output workers/gen-boltzgen/reward-I01 --candidates workers/gen-boltzgen/cand_rank_01.json
```

## 4. 生成账本（BoltzGen）

| 步骤 | spec | 参数 | inverse-folded 设计 | 状态 | 备注 |
|---|---|---|---|---|---|
| `test-full-01` | spec_h11 | full pipeline | 8（spec_h11_0..7） | completed 385 s | 验证姿态锚定可行 |
| `gen-a01` | spec_h11 | num_designs 40 | 80 | cancelled @2095 s | 已产 80 条即止 |
| `gen-a02` | spec_h11 | 40 | 80 | 同上 | |
| `gen-a03` | spec_h11 | 40 | 0 | 无产物 | 未参与账本 |
| `gen-a04` | spec_h11 | 40 | 80 | 同上 | |
| `gen-a05` | spec_h11_var | 40 | 76 | failed（长度可变分支） | 唯一 var 分支产物 |
| `gen2-b01` | spec_h11 | 48, `--steps design inverse_folding` | 48 | completed 709 s | 快速二次扩量 |
| `gen2-b02` | spec_h11 | 48, 同上 | 48 | completed | 未送评（时间不足） |
| `if1` | spec_h11 | `--only_inverse_fold 64` | 64 序列（0 折叠模型） | folding SIGKILL | 序列→`design` repack 64 PDB |

去重后本 lane 生成式候选池：`candidates_designs.json`+`cand_g_01..10.json`+`cand_g2_01..03.json` = **157 条**，加 `test-full-01` 8 条、if1 64 条。设计 PDB：`cand_designs_pdb/*.pdb`。

## 5. 送评账本（reward 流，最终）

| 流 | candidates 文件 | lane | 送评 | 已评 | 未评(pending) |
|---|---|---|---|---|---|
| `reward-01` | candidates_probe.json | pose-anchored(生成式) | 6 | 6 | 0 |
| `reward-A01` | cand_a_mpnn_01.json | fallback-mpnn-s1 | 16 | 16 | 0 |
| `reward-B01` | cand_b_if1_01.json | boltzgen-inversefold-crystal | 16 | 16 | 0 |
| `reward-C01` | cand_c_if1_01.json | boltzgen-inversefold-crystal | 16 | 16 | 0 |
| `reward-C02` | cand_g_01.json | pose-anchored(生成式) | 16 | 16 | 0 |
| `reward-D01` | cand_c_mpnn_01.json | fallback-mpnn-s1 | 16 | 16 | 0 |
| `reward-E01` | cand_c_mpnn_02.json | fallback-mpnn-s1 | 16 | 16 | 0 |
| `reward-F01` | cand_g_02.json | pose-anchored(生成式) | 16 | 16 | 0 |
| `reward-G01` | cand_g2_01.json | pose-anchored(生成式) | 16 | 16 | 0 |
| `reward-G02` | cand_g2_02.json | pose-anchored(生成式) | 16 | 16 | 0 |
| `reward-H01` | cand_h_mpnn2_01.json | fallback-mpnn-s2 | 16 | 16 | 0 |
| `reward-H02` | cand_h_mpnn2_02.json | fallback-mpnn-s2 | 16 | 16 | 0 |
| `reward-H03` | cand_h_mpnn2_03.json | fallback-mpnn-s2 | 16 | 16 | 0 |
| `reward-H04` | cand_h_mpnn2_04.json | fallback-mpnn-s2 | 16 | 0 | 16（从未取得 GPU lease） |
| `reward-I01` | cand_rank_01.json | pose-anchored(预筛排序) | 16 | 11 | 5 |
| `reward-I02` | cand_rank_02.json | pose-anchored(预筛排序) | 16 | 13 | 3 |
| `reward-I03` | cand_rank_03.json | pose-anchored(预筛排序) | 16 | 12 | 4 |
| `reward-I04` | cand_rank_04.json | pose-anchored(预筛排序) | 16 | 7 | 9 |

**累计送评 278 条**；写稿时仍在跑 I01/I02/I03/I04（其 pending 记未完成）。

## 6. 结果总账

`python3 summarize.py` + `python3 final_report.py`（产物：`summary_candidates.json`、`summary_report.txt`、`final_report.txt`）：

- **measured = 232，full-pass = 79，14/15 = 39，13/15 = 25，AF3 计算失败 = 8**（另有 pending 如实记为未完成）。

按 lane（full / near14 / 13 / measured）：

| lane | full | near14 | 13 | measured | 说明 |
|---|---|---|---|---|---|
| `boltzgen-pose-anchored-generative` | **15** | **27** | 19 | 111 | **本 lane 主线（生成式）** |
| `boltzgen-inversefold-crystal` | 4 | 5 | 5 | 27 | 生成式（纯 inverse-fold + repack） |
| `fallback-mpnn-s1` | 32 | 0 | 1 | 46 | **非生成式兜底** |
| `fallback-mpnn-s2` | 28 | 7 | 0 | 48 | **非生成式兜底** |

## 7. 通过 / 近通过清单（真实指标；完整表见 `final_report.txt`）

### 7.1 本 lane 生成式 full-pass（15 条，15/15）
| id | sc_rmsd | ipTM | ipSAE | pDockQ2 | iHydro | H-bonds |
|---|---|---|---|---|---|---|
| `gen-a04_spec_h11_01` | 4.95 | 0.86 | 0.7508 | 0.8293 | 50.0 | 15 |
| `gen2-b01_spec_h11_40` | 2.30 | 0.88 | 0.6798 | 0.7641 | 57.69 | 10 |
| `gen-a02_spec_h11_01` | 2.58 | 0.89 | 0.7073 | 0.7844 | 50.0 | 12 |
| `gen-a01_spec_h11_18` | 4.93 | 0.89 | 0.6931 | 0.7542 | 58.33 | 12 |
| `gen-a01_spec_h11_16` | 5.18 | 0.88 | 0.6890 | 0.6034 | 50.0 | 16 |
| `gen-a01_spec_h11_28` | 5.47 | 0.89 | 0.7148 | 0.7213 | 45.83 | 12 |
| `gen2-b01_spec_h11_17` | 3.16 | 0.85 | 0.6134 | 0.7071 | 48.0 | 11 |
| `gen2-b01_spec_h11_28` | 2.34 | 0.86 | 0.6205 | 0.5739 | 50.0 | 15 |
| `gen-a01_spec_h11_06` | 3.89 | 0.87 | 0.6717 | 0.6763 | 48.0 | 11 |
| `gen-a02_spec_h11_04` | 3.05 | 0.87 | 0.6724 | 0.6073 | 52.17 | 12 |
| `gen2-b01_spec_h11_20` | 4.04 | 0.87 | 0.6620 | 0.6512 | 45.83 | 17 |
| `gen-a01_spec_h11_07` | 2.52 | 0.85 | 0.6007 | 0.5768 | 52.17 | 15 |
| `gen-a04_spec_h11_28` | 3.30 | 0.85 | 0.6017 | 0.5438 | 45.83 | 16 |
| `gen-a01_spec_h11_36` | 1.94 | 0.89 | 0.7092 | 0.8018 | 45.83 | 13 |
| `gen-a04_spec_h11_12` | 4.62 | 0.88 | 0.6878 | 0.7088 | 47.83 | 14 |

inverse-fold lane full-pass（4 条）：`if1-19`（2.11/0.89/0.7194/0.7633/48.0/11）、`if1-63`（2.06/0.88/0.6692/0.6962/57.14/11）、`if1-32`（2.52/0.87/0.6551/0.6516/52.0/13）、`if1-26`（2.25/0.83/0.6004/0.6766/54.17/11）。

### 7.2 本 lane 近通过（14/15，27 条）— 失败规则集中
绝大多数只差 1 项，且集中在两条边界规则：
- **只差 `ipsae`（0.45–0.60 vs ≥0.6）**：`gen-a04_spec_h11_19`(1.93 Å!)、`gen-a02_spec_h11_13`、`gen-a02_spec_h11_25`、`gen-a01_spec_h11_04`、`gen-a01_spec_h11_11`、`gen-a02_spec_h11_12`、`gen-a04_spec_h11_13`、`gen2-b01_spec_h11_42`、`gen2-b01_spec_h11_46`、`gen2-b01_spec_h11_32`、`gen-a02_spec_h11_33`、`gen-a02_spec_h11_31`、`gen-a04_spec_h11_04` …
- **只差 `interface_hydrophobicity`（41–44 vs ≥45）**：`spec_h11_5`(2.82 Å, 42.31)、`spec_h11_7`(2.87 Å, 42.31)、`gen2-b01_spec_h11_31`、`gen-a02_spec_h11_00`、`gen-a02_spec_h11_02`、`gen-a04_spec_h11_05`、`gen-a05_spec_h11_var_02` …
- **只差 `sc_rmsd`**：`gen2-b01_spec_h11_02`(7.08 Å)、`gen-a01_spec_h11_08`(8.83 Å)。
- inverse-fold 近通过：`if1-36`、`if1-54`（差 ipsae）、`if1-60`、`if1-31`、`if1-30`（差 interface_hydrophobicity）。

（完整真实指标逐条见 `workers/gen-boltzgen/final_report.txt` 的 NEAR PASS 表。）

### 7.3 最佳候选
- **本 lane 生成式最佳（按综合）**：`gen-a04_spec_h11_01`（sc_rmsd 4.95 Å、ipTM 0.86、ipSAE 0.7508、pDockQ2 0.8293、iHydro 50.0、H-bonds 15，15/15）。
- **本 lane 最紧姿态全通过**：`gen-a01_spec_h11_36`（sc_rmsd 1.94 Å、ipTM 0.89、ipSAE 0.7092、pDockQ2 0.8018，15/15），其次 `gen2-b01_spec_h11_40`（2.30 Å）。
- **本 lane 最近差一步**：`gen-a04_spec_h11_19`（sc_rmsd 1.93 Å、ipTM 0.85、pDockQ2 0.6836，仅 ipSAE 0.5875<0.6）。
- **全 run 最佳（兜底 lane，非生成式）**：`mpnn-024`（2.34 Å、ipTM 0.92、ipSAE 0.7859、pDockQ2 0.8240，15/15）；`mpnn-036` ipSAE 0.8144。

### 7.4 非生成式兜底 lane（明确单列，不与生成式混算）
- 来源：`sample`（ProteinMPNN，晶体 H11 骨架，`positions 26-33,51-58,97-115`，temp 0.2 seed 20260929 / temp 0.3 seed 20260930，各 64 条）+ `design` 在种子骨架上 repack 成完整 A/B PDB。
- 产物：`mpnn-design-*/design.pdb`、`mpnn2-design-*/design.pdb`、`candidates_mpnn.json`、`candidates_mpnn2.json`。
- 统计：**full = 60、near14 = 7、measured = 94**（s1 46 + s2 48）。这是本地兜底，**不是 BoltzGen 成绩**。

### 7.5 未完成 / 失败（不计通过也不计失败）
- **AF3 计算失败 8 条**：`spec_h11_6`、`mpnn-001`、`mpnn-004`、`if1-00`、`if1-03`、`if1-05`、`if1-06`、`if1-18`（早期并发过高触发 32 GB cgroup OOM SIGKILL）。
- **`reward-H04` 从未取得 GPU lease**（`waiting_gpu`，16 条未评）。
- **写稿时仍 pending（未完成）**：`reward-I01`(5)、`reward-I02`(3)、`reward-I03`(4)、`reward-I04`(9)。
- 生成侧失败：`gen-a05`（var 分支 failed）、`gen-a03`（无产物）、`if1` folding 阶段（SIGKILL）、`gen-a04-retry`（无产物）。这些全部如实记录，未从账本删除。

## 8. 证据路径（相对 run 根）

- 配置：`workers/gen-boltzgen/{spec_h11.yaml,h11_scaffold.yaml,spec_h11_var.yaml,h11_scaffold_var.yaml}`
- 脚本：`workers/gen-boltzgen/{collect_designs.py,to_pdb.py,prescreen2.py,summarize.py,final_report.py,run_shards.sh,run_shards2.sh,build_if1.sh,build_mpnn.sh,build_mpnn2.sh,feeder.py}`
- 生成 CIF：`workers/gen-boltzgen/{gen-a01,gen-a02,gen-a04,gen-a05,gen2-b01,gen2-b02,test-full-01}/out/intermediate_designs_inverse_folded/*.cif`；`workers/gen-boltzgen/if1/out/`
- 设计 PDB：`workers/gen-boltzgen/cand_designs_pdb/*.pdb`、`if1-design-*/design.pdb`、`mpnn-design-*/design.pdb`、`mpnn2-design-*/design.pdb`
- 候选：`workers/gen-boltzgen/{candidates_probe.json,cand_g_01..10.json,cand_g2_01..03.json,cand_rank_01..04.json,cand_a_mpnn_01.json,cand_b_if1_01.json,cand_c_if1_01.json,cand_c_mpnn_01/02.json,cand_h_mpnn2_01..04.json}`
- 评分：`workers/gen-boltzgen/reward-*/metrics.json`、`summary_candidates.json`、`summary_report.txt`、`final_report.txt`
- 反馈与时间线：`workers/gen-boltzgen/feedback-01.md`

## 9. 环境问题

- 容器 32 GB cgroup 内存上限：并发 reward/AF3 流 >6 时会 OOM SIGKILL（早期 8 条 error 由此而来）；后续控制在 ≤8 流稳定（峰值 ~17 GB）。
- GPU lease 为跨主机 flock + 显存探测；`reward-H04` 排队后未拿到 lease 即退出（记为未完成）。
- `nohup ... &` 在部分工具调用中会随会话被清理；改用 `setsid` 后稳定（I01/I02/C01 首次启动即因此夭折，随后重启）。

## 10. 下一步建议

1. **继续按预筛排序送评**：本 lane 仍有 ~79 条未送评的生成式候选（`cand_rank_03/04` 余量 + `gen2-b02` 48 条）。产量随规模近似线性，是回报最高的一步。
2. **专攻 `ipsae` 与 `interface_hydrophobicity` 两个边界**：所有 14/15 都卡在这两项之一。可在 CDR 设计位置对界面疏水残基做偏置（提 iHydro），并对 ipsae 差项的同一 CDR3 骨架做温度微调二次采样 + repack。
3. **`gen-a04_spec_h11_19`（sc_rmsd 1.93 Å、仅 ipSAE 0.5875）最值得一次针对性重采样**。
4. **不要再投入 de novo**：与本表位无关的姿态无过门证据。

## 11. 纪律声明

- 送评 PDB 均为单 model、chain A 抗原在前、chain B binder 在后、B 链序列与候选 `sequence` 完全一致（reward 内部已校验）。
- 所有设计结构先于评分存在；**未**用 AF3 预测结构回填设计姿态。
- 历史复用仅限“本任务内已生成的候选”，未复用其他 run 的预测结构。
- 兜底（ProteinMPNN `sample`+`design`）lane 全程单列，不与 BoltzGen 生成式结果混算。
