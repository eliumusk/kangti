# 任务 A-01 结果：Route A — 姿态锚定的固化生成式 CDR 重设计（lane-a-pose-gen）

工作目录 `workers/lane-a-pose-gen/`。抗原 A 链、H11 seed binder、热点（A:13/16/35）、CDR 区间与 seed 结构均未改。
**口径**：本文件所有候选指标均为**官方 reward**（`germinal-af3-live`，reward_version
`germinal-af3-arc-nl-target-msa-screening-20261003`，与本 run context 一致）对**本 run 新提交候选**的实测输出；
这是 15 项结构筛选的模型评分，**不是实验结合证据**。历史候选数值只引用
`workers/shared/reuse-catalog-panel10-002.json` 的官方结果，并明确标注为复用。

## 0. 数字总览
- 送进 reward 的**唯一候选 111 条**（v1 衍生 51、v2 衍生 27、历史复用 15、本 run 新生成设计 top 18）。
- **已实测 49 条 → 15/15 通过 31 条**（新生成 5、设计侧衍生 11、历史复用 15）。
- 未评完 pending **28 条**（reward-A 15、reward-D 10、reward-G 3），原因见 §6；deadline 05:08 时仍在续跑。

## 1. 做了什么

### 1.1 姿态锚定生成（BoltzGen `nanobody-anything`，8QF4 H11 骨架固定，只重设计 CDR）
spec 从上一批 `spec_h11.yaml` / `h11_scaffold.yaml`（CDR 固定长度）与 `_var` 变体 cp，绝对路径改指本 run。
`h11_scaffold.yaml` 固定 framework、只设计 `res_index 26..33,51..58,97..115`，并固定 B 链整体 visibility（姿态锚定）。

| shard | spec | 状态 | 说明 |
|---|---|---|---|
| **gen-c01** | spec_h11（固定长度） | **completed**（design+inverse_folding 64/64） | 唯一成功；贡献 4 条 15/15 |
| gen-a01/a02/a03 | 固定/可变 | failed | 首次用相对路径 spec（cwd 在 shard 目录）→ FileNotFound；输出目录已存在 |
| gen-b01/b02/b03 | 固定/可变 | failed | `nohup … &` 启动，父 shell 退出即被杀 |
| gen-c02 / gen-c03 | 固定 / 可变 | cancelled | 为给 reward 让 GPU 主动停（GPU 租约饥饿） |

命令：`python3 <root>/src/generate.py --tool boltzgen --workspace <run> --output workers/lane-a-pose-gen/gen-c01
--gpus 0 --timeout 2400 -- run --protocol nanobody-anything --num_designs 64 --budget 64 --devices 1 --num_workers 0
--steps design inverse_folding --output <abs>/gen-c01/out <abs>/spec_h11.yaml`（**必须绝对路径** + `setsid`）。

### 1.2 收集 + 设计姿态预筛（只排序，不当门槛）
`collect_designs.py` + `prescreen_cif.py`：64 个 inverse-folded CIF → A+B 单 model PDB（`cand_designs_pdb/`，64 条），
在**设计姿态**上算 ① 界面（B 重原子距 A <5 Å）疏水残基比例、② CDR3 与 A:13/16/35 接触数、③ 界面落在 CDR 的比例。
全部落盘 `candidates_designs.json`（按代理排序，仅用于挑样）。

### 1.3 设计侧衍生（主力）
`build_derivs.py` + `plans_v1.json`/`plans_v2.json`：对历史姿态锚定近通过/通过母本，用
`tools.py design --source <母本设计姿态> --sequence <改后序列>`（PyRosetta mutate + 6 Å repack）做**单位点**疏水替换。
**先落地 `design.pdb` 再送 reward**（时间戳见 §5），未用任何 AF3 预测结构回填。

**实测规律**：单位点里**只有历史已验证的位点/基团能稳**（`S30F`/`K100F`/`S53F`/`N54F`/`K57F`/`T54Y`）。
同母本换基团/换位点会崩：`deriv-if160_S30Y`(sc 6.55)、`deriv-if160_S54F`(sc 25.55)、`deriv-i19_S30F`(sc 6.14)、
`deriv-i19_S57F`(sc 39.27)；**未叠加双点**。

## 2. 15/15 通过（30 条，逐项真值）

### 2.1 本 run 新生成姿态设计（Route A 直接产出，5 条）
| id | ipsae | hyd | sc_rmsd | iptm | ptm | pdockq2 | pic |
|---|---|---|---|---|---|---|---|
| gen-c01_spec_h11_26 | 0.739 | 60.0 | 4.40 | 0.90 | 0.90 | 0.805 | 0.80 |
| gen-c01_spec_h11_59 | 0.680 | 54.17 | 2.16 | 0.88 | 0.88 | 0.624 | 0.75 |
| gen-c01_spec_h11_09 | 0.626 | 52.17 | 2.67 | 0.87 | 0.86 | 0.592 | 0.78 |
| gen-c01_spec_h11_14 | 0.623 | 50.0 | 3.68 | 0.87 | 0.86 | 0.623 | 0.75 |
| gen-c01_spec_h11_22 | 0.635 | 47.83 | 5.45 | 0.86 | 0.88 | 0.722 | 0.74 |

### 2.2 设计侧单位点衍生（11 条）
| id | 母本(历史) | 突变 | ipsae | hyd | sc_rmsd | iptm | pdockq2 |
|---|---|---|---|---|---|---|---|
| deriv-pa01_N54F | gen-a04_spec_h11_01 | N54F | 0.814 | 54.55 | 5.10 | 0.89 | 0.861 |
| deriv-if160_S53F | if1-60 | S53F | 0.783 | 59.09 | 2.36 | 0.90 | 0.798 |
| deriv-pa01_S53F | gen-a04_spec_h11_01 | S53F | 0.764 | 57.89 | 5.41 | 0.87 | 0.774 |
| deriv-g31_T54Y | gen2-b01_spec_h11_31 | T54Y | 0.713 | 46.15 | 3.52 | 0.90 | 0.768 |
| deriv-p40_S53F | gen2-b01_spec_h11_40 | S53F | 0.708 | 62.5 | 2.88 | 0.86 | 0.540 |
| deriv-if160_S30F | if1-60 | S30F | 0.698 | 52.0 | 2.08 | 0.89 | 0.645 |
| deriv-if160_K100F | if1-60 | K100F | 0.678 | 54.17 | 2.44 | 0.88 | 0.711 |
| deriv-x19_K100F | gen-a04_spec_h11_19 | K100F | 0.670 | 52.17 | 2.62 | 0.87 | 0.791 |
| deriv-if131_S30F | if1-31 | S30F | 0.658 | 47.83 | 3.48 | 0.87 | 0.716 |
| deriv-p40_S30F | gen2-b01_spec_h11_40 | S30F | 0.648 | 45.83 | 2.15 | 0.86 | 0.539 |
| deriv-if131_K57F | if1-31 | K57F | 0.611 | 50.0 | 1.59 | 0.84 | 0.670 |

### 2.3 历史复用（15 条，`reuse_pass`，只读引用母本官方数值 + 本 run 重新实测，全部仍 15/15）
`gen-a04_spec_h11_01, if1-19, gen-a01_spec_h11_28, gen-a02_spec_h11_01, gen-a01_spec_h11_18,
gen2-b01_spec_h11_40, gen-a02_spec_h11_04, gen-a01_spec_h11_06, if1-63, gen2-b01_spec_h11_20,
if1-32, gen2-b01_spec_h11_28, gen2-b01_spec_h11_17, gen-a01_spec_h11_07, if1-26`
（完整真值见 `summary.json` / `logs/compile_final.txt`。）

## 3. 14/15 与更差（失败规则 + 真值）
| id | 来源 | 失败规则 | 真值 |
|---|---|---|---|
| gen-c01_spec_h11_62 | 新生成 | `sc_rmsd` | 11.13（<6）；ipsae 0.634 过 |
| gen-c01_spec_h11_16 | 新生成 | `ipsae` | 0.597（≥0.6） |
| deriv-x19_S30F | 衍生 | `ipsae` | 0.541（≥0.6）；hyd 60.87 过 |
| deriv-a25_K100F | 衍生 | `ipsae` | 0.416（≥0.6） |
| gen-c01_spec_h11_31 | 新生成 | `ipsae`,`interface_hydrophobicity` | 0.479 / 43.48 |
| deriv-i19_S30F | 衍生 | 6 项 | sc 6.14 / ipsae 0.198 / hyd 40.91 |
| deriv-if160_S30Y | 衍生 | 6 项 | sc 6.55 / ipsae 0.137 |
| deriv-if160_S54F | 衍生 | 10 项 | sc 25.55 / ipsae 0.013 |
| deriv-i19_S57F | 衍生 | 12 项 | sc 39.27 |
| gen-c01_spec_h11_30/21/24/02 | 新生成 | 8–11 项 | sc 30–50，ipsae 0 |

## 4. 证据文件
- 生成：`gen-c01/out/intermediate_designs_inverse_folded/*.cif`（64）、`gen-c01/step.json`。
- spec：`spec_h11.yaml`、`h11_scaffold.yaml`、`spec_h11_var.yaml`、`h11_scaffold_var.yaml`。
- 预筛：`collect_designs.py`、`prescreen_cif.py`、`prescreen_design.py`、`candidates_designs.json`。
- 衍生：`build_derivs.py`、`plans_v1.json`、`deriv_v1.json`(51)、`plans_v2.json`、`deriv_v2.json`(27)、
  `candidates_deriv_v1.json`、`candidates_deriv_v2.json`、`deriv/*/design.pdb`（78 条）。
- 复用：`stage_parents.py`、`reuse/staged.json`、`reuse/*.pdb`。
- 候选 JSON：`cand_deriv_{A..E}.json`、`cand_reuse.json`、`cand_designs_top.json`。
- reward 输出：`reward-{A,D,F,G}/{metrics.json,request.json,candidates/<id>/{design.pdb,af3/,geometry/,prediction.pdb}}`。
- 汇总：`summary.json`、`summary_reward.json`、`compile_summary.py`、`build_summary.py`、`logs/compile_final.txt`。

## 5. 设计先于评分（时间戳证据）
- `deriv/if160_S30F/design.pdb` 生成 02:40:33 UTC；对应 reward-D 租约 03:07:33 UTC。
- `cand_designs_pdb/gen-c01_spec_h11_26.pdb` 生成 02:47:42；对应 reward-G 租约 03:20:44。
所有 reward 只消费已生成的 `design.pdb`；AF3 预测结构只用于评分，未回填/改造设计。

## 6. 环境问题（含未评完原因）
- **GPU 租约饥饿（主因）**：节点 8 张卡的 flock 长期被**本 run 之外的容器**与 lane B（曾同时 7 条 reward 流）持有；
  本 lane reward-D/F 续跑（`attempt-02`）从 04:07 起长期停 `waiting_gpu`，多次「空闲显存够但锁被别人占」。
- **被 cancel 的 reward 流**：`reward-B/reward-C/reward-E`（自启后为给高价值流让路被 `kill`，日志显示 `GPU wait cancelled`）、
  `reward-A`（首批 17 min 只评 2 条后被我终止换流）。**未评完的 pending 32 条**（A 15、D 12、G 5）因此滞留。
- 启动方式：`nohup … &` 起的任务在父 shell 退出时被杀；改用 `setsid` + `< /dev/null` 后稳定。

## 7. 下一步
1. **续跑 pending**：用同一候选文件 + 同一 `--output` 再调 `reward-A/D/G`（已算过的不重算）。
2. **放大固定长度 `spec_h11` 生成**：新生成姿态直接送评 4/13 通过、且 sc_rmsd 有余量，是最省的过门路线。
3. 衍生只用于**已验证母本位点**（S30/K100/S53/N54/K57/T54）；避开 S52/N53/D106/S31 与任何双点。
4. 生成侧内建单点疏水偏好（上述位点）可进一步提高一次通过率。
