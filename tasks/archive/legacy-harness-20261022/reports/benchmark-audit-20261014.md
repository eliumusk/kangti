# 仓库摸底与 Benchmark 筹备排查（2026-10-14，只读）

口径：本报告只读代码、配置、资产与历史轨迹，**没有跑任何新的 GPU 生成或 PyRosetta 计算**。
数字来源：`tasks/outputs/reward-audit/candidates.tsv`（11920 条候选，09:09 UTC 全库审计）、
`tasks/outputs/expert-review-20261014/results.tsv`（538 条 15/15）、`tasks/tools/tool_attribution.py --json`、
以及 `runs/*/logs/console.jsonl`、`runs/*/sessions/`、`runs/**/step.json` 的扫描。

---

## 一、判卷机规则与防作弊漏洞

### 1.1 Pass/Fail 完整阈值清单

唯一事实源：`src/biology/reward.json`（`contract_version = 2`，15 条规则）+ 判定代码 `src/biology/rules.py`。
**全部 15 条 AND**：`status = incomplete` 当且仅当有任一指标缺失/非法；否则 `fail` 若有任一未过；全过才 `pass`。
**缺失一律不计通过**（`incomplete` 既不是 pass 也不是 fail，在通过率里不算分母）。

| # | 指标 | 判定 | 阈值 | 计算阶段 | 备注 |
|---|---|---|---|---|---|
| 1 | `sc_rmsd` | `<` | 6.0 Å | PyRosetta 对齐 | 设计靶点 vs 未放松 AF3 靶点；binder 全重原子；**round 2** |
| 2 | `clashes` | `<` | 1 个 | PyRosetta FastRelax | 仅 CA、排除相邻残基 |
| 3 | `pdockq2` | `>` | 0.23 | ipSAE（官方脚本） | PAE10/distance10，取 A/B `Type=max` |
| 4 | `external_plddt` | `>=` | 0.8 | AF3 | **全复合物**平均 pLDDT /100，非 binder-only |
| 5 | `external_iptm` | `>=` | 0.75 | AF3 | 所选 sample 的 `iptm` |
| 6 | `external_ptm` | `>=` | 0.8 | AF3 | 所选 sample 的 `ptm` |
| 7 | `external_pae` | `<` | 8 Å | AF3 | **整张 PAE 矩阵**的均值，不是界面 PAE |
| 8 | `ipsae` | `>=` | 0.6 | ipSAE | 同上脚本 |
| 9 | `binder_near_hotspot` | `==` | `true` | 接触计算 | 每条带热点的靶链都要满足最少 CDR 接触残基数 |
| 10 | `cdr3_hotspot_contacts` | `>=` | 1 | 接触计算 | CDR3 接触**残基**数（非原子对） |
| 11 | `percent_interface_cdr` | `>=` | 0.5 | 接触计算 | 界面残基落在配置 CDR 位置的比例 |
| 12 | `interface_shape_comp` | `>=` | 0.6 | PyRosetta InterfaceAnalyzer | 放松后；round 2 |
| 13 | `interface_hbonds` | `>=` | 3 | 同上 | round 2 |
| 14 | `surface_hydrophobicity` | `<=` | 0.4 | PyRosetta LayerSelector | binder 表面 apolar/aromatic 占比 |
| 15 | `interface_hydrophobicity` | `>=` | 45 | 同上 | 界面疏水残基占比（0–100） |

补充：每个指标还有 `minimum`/`maximum` 量纲边界，越界记 `unavailable` 而非 fail；
`not_hard_gates = ["lm_ll", "binder_score"]` —— Germinal 上游的语言模型似然与 binder score
**不是硬门**，`measure.py` 只要求算满这 15 项（`if set(values) != {rules}` 直接 raise）。
每份报告还带 `failed_rule_counts`（全批逐规则失败计数），是复盘口径。

### 1.2 短路执行机制：**没有短路**

`src/biology/measure.py::measure_candidate` 对每条候选无条件跑完整链路：

```
校验候选 PDB（序列/链/主链/0,0,0 原子）
  → ANARCII IMGT 编号
  → fresh AF3 推理（~35 s）
  → ipSAE（PAE10/distance10）
  → PyRosetta 几何（FastRelax + InterfaceAnalyzer + LayerSelector，~100 s+）
  → 15 条规则统一判定
```

**即使 confidence 极低（ipTM < 0.3、ipSAE ≈ 0）也照样做完整套几何**。所以单候选 ≈ 155 秒，
且几何是吞吐最大杠杆。批量层面唯一的"省"是**断点续跑**：`metrics.json` 每个候选落盘，
同 `--output` 再调一次只补 `pending_candidates`。
→ Benchmark 若要在初筛上省钱，需要新增 AF3→初筛→几何 的分级门，目前**不存在**这个开关。

### 1.3 抗"强力胶"与成药性检查

| 检查项 | 现状 | 位置 |
|---|---|---|
| 表面疏水性 / SAP | **有**：`surface_hydrophobicity <= 0.4`（LayerSelector apolar/aromatic 占比） | `reward.json` 规则 14 |
| 界面疏水性 | **有**：`interface_hydrophobicity >= 45` | 规则 15 |
| 形状互补 / 氢键 | **有**：`interface_shape_comp >= 0.6`、`interface_hbonds >= 3` | 规则 12/13 |
| 序列自然度 / 人源化（AbLang/ESM 伪似然） | **无**。`lm_ll`、`binder_score` 被显式列为 `not_hard_gates`，管线里不算、不判 | `reward.json:not_hard_gates` |
| 非配对半胱氨酸 | **无**。全库 `src/` 无 Cys 计数/配对检查（`grep -rn "cys"` 为空） | — |
| N-糖基化位点（N-X-S/T） | **无** | — |
| 极端净电荷 | **无** | — |
| CDR3 长度异常 | **无**。实测通过候选的 CDR3 长度覆盖 7–27 aa（7 和 27 都过），无长度门 | 编号只要求"单域可编号" |
| 序列合法性 | **有**：必须大写 20 种标准氨基酸、同批去重、IMGT 可编号的单 heavy/VHH 域；PDB 必须单 model、A 靶点 B binder、连续编号、主链完整、无 0,0,0 原子 | `rules.py::evaluate`、`structures.py::pdb_sequences` |

**结论**：现有 15 项里没有任何"序列层面"的成药性/防作弊门（无 LM 似然、无 Cys、无糖基化、无电荷），
只有结构/界面几何门。这正是"强力胶"式候选（贴上去、形状互补、但序列不合理）能通过的全部空间。

### 1.4 反馈给 Agent 的信息粒度

**不是布尔值**，是完整字典。`tools.py reward` 打印 `record | {"result": ...}`，`reward-report.json` 结构：

```json
{ "reward_version": "...", "passed_count": 3, "evaluated_count": 10, "expected_count": 10,
  "pass_rate": 0.3, "complete_batch": true, "pending_candidates": [],
  "failed_rule_counts": {"ipsae": 6, "interface_hydrophobicity": 4, ...},
  "candidates": [ { "id": "...", "status": "fail",
      "failed_rules": ["ipsae", "interface_hydrophobicity"],
      "unavailable_rules": [],
      "checks": { "ipsae": {"value": 0.58, "raw_value": 0.5788, "op": "ge", "threshold": 0.6, "status": "fail"},
                  "sc_rmsd": {"value": 2.2, "op": "lt", "threshold": 6.0, "status": "pass"}, ... } } ] }
```

每条候选每个规则都带 `value / raw_value / op / threshold / status`，失败项进 `failed_rules`，
缺数据进 `unavailable_rules` 并附 `reason`（`missing_or_invalid_value` / `model_mismatch` / `outside_metric_scale`）。
Agent 完全能看到"ipSAE 差 0.02、疏水性差 2 分"这种粒度——夜批 10.79% 的通过率正是靠这个反馈迭代出来的。

---

## 二、生成工具箱的统一性与历史通过率

**接口统一性**：五个工具都只能经 `src/generate.py` 调用（`--tool / --stage / --workspace / --output -- <上游参数>`），
必带开关、权重/缓存路径、cwd、显存需求由 `src/tool_registry.py` 强制补齐；`generate.py` 把上游 CLI 参数
**原样透传**，所以"暴露给 Agent 的参数 = 上游 CLI + 注册表的必带项"。

| 工具 | 暴露给 Agent 的可调控制入参 | 统一入口调用次数 / run 覆盖 | 历史通过（15/15） | 通过率* | 主要卡点 |
|---|---|---|---|---|---|
| `boltzgen` | YAML 规格（`entities` 抗原链、`file/include/chain`、`design.res_index` 设计区间、`structure_groups` 可见性、`exclude` 排除位点）＋热点与骨架约束；子命令 `check / run / design`；`--cache` 必带、`--use_kernels false` 必带 | **488 步 / 108 个 run** | **192**（归因）／141（路径归因） | 4.05% | `ipsae`、`external_iptm`、`external_ptm`、`pdockq2`、`external_pae` |
| `rfantibody` | `--stage rfdiffusion\|proteinmpnn\|rf2\|qvextract\|qvscorefile`（一次设计=5 段步骤）、hotspots（`A45,A63,A81`）、framework PDB、`LOOPS=H1:7,H2:6,H3:5-13`、采样数；产物是 quiver 库 | **1022 步 / 80 个 run** | **5** | 3.79% | `ipsae`、`external_iptm`、`external_ptm`、`sc_rmsd`（姿态**没有**锁住） |
| `bindcraft2` | `settings.json`：`targets[].chains`/`hotspots`、`modality=VHH`、`forced_targeting`、`number_of_final_designs`、`max_trajectories` | **148 步 / 50 个 run** | **4** | **0.71%**（最低） | `ipsae`、`external_ptm`、`external_iptm`、`pdockq2` |
| `germinal` | run YAML（生产用 `configs/run/vhh_pdl1.yaml`）、epitope 残基、AF2 幻觉 + AbLang 引导 + AbMPNN 重设计 + Chai-1 过滤；模板/采样轮数 | **98 步 / 33 个 run** | **3** | 2.13% | `ipsae`、`external_iptm`、`external_ptm`、`pdockq2` |
| `iggm` | `--fasta`（设计位用 `X` 掩码）、`--fasta_origin`、`--antigen`、`--epitope_residues`（抗原 A 链、1 起）、`--mode design\|inverse_design\|fr_design\|affinity_maturation`、`--steps`、`--temperature`、`--number_of_samples`、`--use_epitope`、`--relax`（依赖 PyRosetta，未装、未用）；cwd 固定 `workspace/`，权重按 `os.getcwd()/checkpoints` 软链 | **仅 6 步 / 2 个 run** 走统一入口（入口解释器 10-14 才修好）；大部分由子智能体自写 `run_iggm.py` 绕过 | **0**（路径归因 1） | 1.37% | `ipsae`、`surface_hydrophobicity`、`external_iptm` |
| `mber` | 已在 `tool_registry.py` 注释停用（ESMFold/ESM2 每条轨迹重载，24G 卡装不下第二条） | 12 步 / 11 个 run（停用前） | 0 | — | i_ptm 只有 0.14–0.38（自身线是 0.70） |

\* 通过率 = 该工具可被路径/批次名归因到的候选里的 15/15 比例（`tasks/outputs/reward-audit/candidates.tsv`
按 reward 报告路径启发式归因，覆盖 11920 条中的 5890 条）。

**必须写进 Benchmark 规范的两条限制**：

1. **"历史总生成条数"目前无法精确统计**。`step.json`（统一入口）只记"调用了几次"，
   不记"生成了几条设计"；而子智能体大量自写脚本直接调上游 CLI（iggm 最典型），
   这些产出没有统一记录。上表的"488/1022/148/98 步"是**调用次数**，不是生成条数。
   → 规范建议：给 `generate.py` 加 `--record-designs`（或要求所有生成走入口），
   并让每个 step 落一份 `designs.json`（id/序列/结构路径/父骨架）。
2. **通过条数的归因置信度不均匀**。538 条通过里只有 **44 条**有强 provenance（生成步记录），
   121 条来自候选文件里的 `generator` 字段，**257 条只能靠任务书路线名**、54 条靠 worker 目录名，
   124 条未标注。boltzgen 的 192 里相当一部分是"路线 A = 姿态锚定生成"的弱推断。

**跨工具的共性**：所有工具的主要卡点都是同一簇 AF3 置信度指标（`ipsae / iptm / ptm / pdockq2 / pae`），
不是几何。也就是说——**卡在"结合像不像真的"，不是"界面像不像药"**。

---

## 三、现有靶点资产与"验钞机"数据

### 3.1 靶点清单与数据清洗

- 面板：**56 种抗原 / 57 个 site**（`targets/*/target.json`），每目录一份 `README.md` + `target.json` + `provenance.json` + `seed-complex.pdb` + `antigen.fasta` + `target.a3m` + `sources/`。
- 产出那 204 条（生成式）通过的 **8 个 site**：

| site | 生成式通过 | 主要来源 |
|---|---:|---|
| `arc-nl-vhh-exploration` | 104 | boltzgen 99 / germinal 3 / bindcraft2 2 |
| `cep164-ntd-vhh-exploration` | 43 | boltzgen 43 |
| `idi2-vhh-exploration` | 37 | boltzgen 34 / rfantibody 3 |
| `ctla4-vhh-exploration` | 10 | boltzgen 9 / rfantibody 1 |
| `cfl1-vhh-exploration` | 6 | boltzgen 6 |
| `hnmt-vhh-exploration` | 2 | bindcraft2 2 |
| `il20-il20ra-site` | 1 | boltzgen 1 |
| `gsn-vhh-exploration` | 1 | rfantibody 1 |

  其余通过来自非生成式保守优化（mpnn/rosetta 210 条）与未标注（124 条），合计 538。

- **清洗状态：已做，且有逐项记录**（`provenance.json.coordinate_transformation`）：单个 model、
  只保留抗原链 A + binder 链 B、选定 altloc、去水/去非蛋白/去氢、A/B 连续重编号、
  **不填补内部缺口**（`phhy` 保留 6 处显式断裂、43 个缺失残基；`hnmt` 保留 1 处）。
  `seed-complex.pdb` 的 binder 除 EGFR（7D12 晶体姿态）等少数外，多为"预测复合物 + 刚体转移"，
  并在 provenance 里显式标注 **不是实验复合物结构**。

### 3.2 本地已存的公开"带标签"数据

| 路径 | 内容 | 标签性质 |
|---|---|---|
| `tasks/boltzgen-paper-targets/`（871 MB，被 `targets/*/provenance.json` 按路径引用） | BoltzGen 论文 Adaptyv 湿实验原始数据：`adaptyv_data/extracted/{AMBP,IDI2,PMVK}/package/{raw_data,kinetics,fit_data,blanks}`、`PDL1_summary.csv`、`sensograms/`、`designs/`、`inputs/` | **真实 SPR/BLI 亲和力与 sensogram** |
| `calibration/data/avida-hil6/`（85 MB） | AVIDa-hIL6 573,892 条 VHH | bind / no-bind 二分类（高通量） |
| `calibration/data/igdesign-tezepelumab-tslp/`（2.3 MB） | IgDesign tezepelumab-TSLP 变体 + 5J11/5J13 结构 | SPR 二元 + KD |
| `assets/models/boltzgen/datasets--boltzgen--inference-data/`（374 MB） | BoltzGen 官方推理数据集 | 供推理，非亲和力标签 |
| `runs/archive/studies/*`（约 36 MB） | panel50 输入审计、可靠性研究、合并基线等 | 过程证据 |

Germinal 论文靶点：`pdl1`、`il3`、`il20` 已在面板；**`BHRF1` 不在**。
BoltzGen 论文靶点：`pmvk`、`rfk`、`idi2`、`hnmt`、`mzb1`、`phhy` 已在面板并有 Adaptyv 数据。

### 3.3 是否支持"仅评不生"（Eval-Only）

**部分支持，缺一步。**

- 支持：`tools.py predict --sequence <外部序列>` 会用**钉住的 AF3**（固定 MSA/种子/采样）对
  当前 target 做一次预测（GPU 工具，约 35 s）。
- 卡点：`predict` 的产物是 **mmCIF**（`candidate_model.cif`），而 `reward` 只接受
  **单 model、链序 A/B、连续编号、主链完整、无 0,0,0 原子** 的 **PDB**（`structures.py::pdb_sequences`）。
  cif→pdb 的 `cif_to_pdb()` 只被 `measure.py` 内部调用，**没有暴露成 CLI**。
- 因此"1 个抗原 PDB + 1 条外部序列 → 直接出 15 项分数"目前**没有一步到位的入口**；
  需要 Agent 自己写转换脚本，或补一个 `tools.py score-sequence` 命令。

→ **Benchmark 建议**：加 `score-sequence`（输入抗原 target 名 + 序列，内部 predict→cif_to_pdb→reward，
输出完整 15 项与 `checks`）。这是"验钞机校准"最关键的缺口，且纯属入口封装，不动判卷逻辑。

---

## 四、Agent 调度逻辑与防抄袭边界

### 4.1 任务输入格式

Agent 拿到的是**结构化 context + 任务书**，不是一句靶点名：

- `run.py` 生成的 `context.json`：target 规格（`chain_sequences`、`structure_file`/`structure_path`、
  `hotspots` + `hotspot_chain`、`cdr_positions`/`cdr3_positions`、`constraints` 全文）、
  reward 快照（15 规则与阈值）、`measurement_protocol`（AF3 seeds/recycles/samples、ipSAE 切点、
  rosetta_seed、rounding）、toolbox 配置、`gpu_ids`、`host`、`deadline_unix`。
- 调用方式：`python src/run.py --target <目录名> --site <site id> [--task <任务书.md>] [--workers N] [--gpus ...] [--hours H] [--label ...]`。
- 任务书（`tasks/sheets/*.md`）只加**路线与纪律**（两条路线并行、姿态锚定、冲着 `failed_rules` 迭代、
  明确历史复用），不重复工具用法。热点编号来自 `target.json`，**是自动下发的，不是每次手写**。

### 4.2 停止条件与预算控制

| 机制 | 现状 |
|---|---|
| 墙钟上限 | `run.py --hours H` → `context.deadline_unix`；fleet 批次默认 **3 h/run**；**不传 `--hours` 则完全不限时** |
| 单次工具超时 | `toolbox.timeout_seconds = 3600`，`reward` 提前 120 s 收尾（`REWARD_TEARDOWN_SECONDS`）；AF3 单次 `prediction_timeout_seconds = 3600` |
| 通过条数目标 | **没有**。没有任何"凑够 N 条 15/15 就停"的逻辑 |
| 轮数/迭代上限 | **没有**。主提示词要求"达到研究目标，或可行方向已充分尝试仍无进展时"自行收尾 |
| Token/预算上限 | **没有**（容器 `memory=32g`、`cpus=8`、`pids_limit=2048` 是资源限制，不是预算停止条件） |

→ 停止完全靠"墙钟 + 提示词里的研究判断"，**Benchmark 若要可复现的预算，需要显式引入**（例如
N 条候选/N 次 reward 调用/N 条通过）。

### 4.3 联网检索防抄袭与去重

- `config.toml [runtime] web_search = "live"`，容器内**没有任何域名/内容隔离**（`agent.py` 只透传开关）。
- 提示词层面**没有**任何"禁止检索并复制已发表纳米抗体序列"的条款。现有的相关约束只有：
  "区分新候选、历史复用及不同评分协议"（main.md）、"明确历史候选复用"（worker.md）、
  "原始设计必须先于对应评分存在，不得把预测结构回填成设计来迎合 sc_rmsd"（worker.md/main.md）、
  "不把筛选分数称为实验结合能力"。**防抄袭机制：无。**
- 已有的"相似度事实"（也是对外汇报必须带的口径）：通过候选与各自 seed 骨架的序列相似度中位约 88%，
  没有一条 <80% 或 ≥95%，即**都是 CDR 级重设计，不是新骨架 binder**。
- **CDR3 去重（本次实测）**：538 条 15/15 里 530 条能取到序列（8 条在
  `runs/20261003-evaluation-calibration-001` 里序列缺失，审计缓存占位 `None` —— 这是个记录缺口）；
  530 条经 ANARCII（IMGT）编号得 **365 条唯一全长序列**、**247 条唯一 CDR3**。
  最高重复 CDR3 出现 23 次（`VRIGAQY`，7 aa 短 CDR3）、其次 21 次、9 次、7 次、5 次。
  CDR3 长度分布覆盖 7–27 aa（19 aa 占 182 条）。

→ **结论**：现有系统对"从论文/专利抄一条已知 VHH 直接提交"是完全开放的。Benchmark 若要考"真设计"，
需要至少一条防线：序列/结构对 SAbDab2、CoV-AbDab、sdAb-DB、INDI 等已知库做相似度过滤（本地已有这类数据的方向见 `calibration/dataset-survey.md`）。

---

## 五、给 Benchmark 筹备的 6 条结论

1. **判卷是 15 条硬 AND，无短路、无序列层成药性门**。想省钱要做"AF3 初筛 → 几何"分级；
   想防"强力胶"要补 LM 似然/人源化、非配对 Cys、糖基化、净电荷、CDR3 长度这几项——目前一项都没有。
2. **单候选 ≈ 155 s（AF3 ~35 s + 几何 ~100 s+）**，几何是吞吐杠杆，且当前**无条件执行**。
3. **通过高度集中且路线依赖**：538 条通过里 205 条在 `arc-nl`、146 条在 `cep164-ntd`；
   生成式 204 条集中在 8 个 site；且通过候选都是 CDR 级重设计（与 seed 相似度中位 88%）。
4. **工具调用与产出没有统一台账**：`step.json` 只记调用不记产出，Agent 大量绕过入口自写脚本。
   Benchmark 要算"每个工具的生成量/通过率"必须先补 `designs.json` 这类产出记录。
5. **Eval-Only 缺一个入口**：`predict` 有了，但 cif→合格 PDB 没暴露，`score-sequence` 是最小改动、最高价值。
6. **无预算停止条件、无防抄袭**：停止只有墙钟 + 研究判断；`web_search=live` 且无任何隔离或规则约束，
   530 条通过候选去重后仅 247 条唯一 CDR3。
