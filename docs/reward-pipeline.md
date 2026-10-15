# Reward 判分链路优化规范

**定位**：判分（reward）链路的性能改造规范。**只改"怎么算得更快"，不改"算出来的数"**。
阈值、协议、样本选择一律不动，`pass/fail` 判定与现行 `contract_version = 2` 逐条等价。

**状态**：Phase 1（短路 + 记录）、Phase 2（Stage I / Stage G 流水线重叠）、Phase 3（AF3 批量入口）
均已实现；等价性由 `tasks/tools/short_circuit_check.py` 常驻校验，批量入口由
`tasks/tools/af3_batch_check.py` 常驻校验。

## 0. 目标与边界

- **目标**：降低单条候选的判分成本，同时保证判定结果与现状**逐条一致**。
- **单一路径**：短路是**唯一**的判分行为，**不设开关、不留双模式**。代码里没有 `--fast-gate` 之类的标志，也没有"短路 / 不短路"两条分支——避免日积月累堆成兼容性屎山。
- **不碰（红线）**：`src/biology/reward.json` 的 15 条规则与阈值；`measurement_protocol` 的 AF3 参数（`num_recycles` / `num_diffusion_samples` / `msa_mode` / `af3_seeds`）与 PyRosetta relax 协议。这些一改就动数值，属契约变更，须专家评审。
- **术语**：
  - **Stage I（推理阶段）**：编号 + AF3 + ipSAE，出"结构置信度 / 配对"类指标。
  - **Stage G（几何阶段）**：PyRosetta FastRelax + InterfaceAnalyzer + LayerSelector，出"物理几何 / 疏水 / 接触"类指标。

## 1. 现状（Before）

### 1.1 调用链

```
tools.py dispatch ──► tools.py invoke (biology 解释器)
    └─► biology.operations.reward
          └─► biology.measure.run            队列循环，逐条串行
                └─► 单函数全链（历史 `measure_candidate`）：每条无条件跑满 15 项
                      validate_design
                      number_sequence        ANARCII 子进程
                      predict                AF3 子进程
                      confidence_metrics     ┐
                      inspect_structure      ├─ Stage I（6 指标）
                      ipsae                  ipSAE 子进程
                      cif_to_pdb             ┘
                      geometry.calculate     PyRosetta（进程内）── Stage G（9 指标）
          └─► biology.rules.evaluate         出 reward-report.json
```

### 1.2 成本（实测：`runs/20261013-arc-nl-vhh-panel10-002/workers/gen-boltzgen/reward-A01`，16 条 / 2280.9 s ≈ **143 s/条**）

| 环节 | 耗时（实测） | 量法 | 问题 |
|---|---:|---|---|
| AF3 预测 | ~48 s（中位 39.4 / 均值 42.8，304 次） | `af3/process/process.json` | **每条重开子进程、重载权重**：43.82 s 里 featurise 8.55 + inference 17.71 + 抽取 0.09，其余 ~17.5 s 是 import / JAX 初始化 / 建模型 / 载权重 / 落盘 |
| ANARCII 编号 | ~4 s | 子进程 | 每条一个子进程 |
| ipSAE | ~0.3 s | 子进程 | — |
| **Stage I 合计** | **~52 s** | | 纯 GPU 临界路径 |
| PyRosetta 松弛 + InterfaceAnalyzer | **~92 s**（中位 91.5 / 均值 91.9，14 条） | `prediction.pdb`→`relaxed.pdb` 时间差 | **串行、单核**；且与 Stage I 完全串行 |
| **全链合计** | **~143 s** | 2280.9 s ÷ 16 | 15 项一条不落，全部硬跑 |

- **无短路**：即使 Stage I 已经明显失败，也照样跑满 Stage G 的 ~92 s。
- 100 次评测 ≈ 4.0 h。

### 1.3 指标来源划分（事实，以代码为准）

- **Stage I 可算（6）**：`external_plddt`、`external_iptm`、`external_ptm`、`external_pae`、`pdockq2`、`ipsae`
- **Stage G 才算（9）**：`sc_rmsd`、`clashes`、`interface_shape_comp`、`interface_hbonds`、`surface_hydrophobicity`、`interface_hydrophobicity`、`binder_near_hotspot`、`cdr3_hotspot_contacts`、`percent_interface_cdr`
  - 注意：`binder_near_hotspot` / `cdr3_hotspot_contacts` / `percent_interface_cdr` 读的是 `geometry/relaxed.pdb`，**属于 Stage G，不是 Stage I**。

## 2. 目标链路（After）

```
Stage I  编号 + AF3 + ipSAE          出 6 指标
   ├─ 6 条全过 ──► Stage G（PyRosetta，出 9 指标）──► 15 条全过才算 pass
   └─ 否则     ──► 短路：判 fail，跳过 Stage G，记录 short_circuited="stage_i"
```

- **几何只在"值得算"时才跑**：只有 Stage I 6 条全过的候选才进 Stage G。实测全库 **12441** 条中 **1380 条（11.1%）** 进 Stage G，**11061 条（88.9%）短路** → 均值 143 s → **~62 s**，100 次评测 → **~1.7 h**。
- 短路候选仍会回传给 Agent 已算出的 6 项 Stage I 得分（用来看"差在哪"）。
- 不设"近失带"参数：几何只在 Stage I 全过时触发，规则单一、可预测。

### 2.1 Stage I / Stage G 流水线（Phase 2）

短路已经把"要不要跑几何"和"是否通过"解耦；Phase 2 再把**已经决定要跑**的几何藏到 GPU 等待后面。

- **一前一后错位一格**：`run()` 用单工作线程提前把下一批的 `infer_batch`（GPU 子进程）交出去；主线程同时跑当前批的 `assemble_candidate`（PyRosetta，CPU）。等 AF3 的 GPU 时间里，CPU 不再干等。
- **PyRosetta 只在主线程**：PyRosetta 只出现在 `geometry.py` / `measure.py` / `repack.py`，几何留在主线程，没跨线程共享 PyRosetta 句柄——工作线程只碰子进程（ANARCII / AF3 / ipSAE），不 import pyrosetta。
- **取消语义不丢**：`run_process` 的 SIGTERM 转发只在主线程生效（`src/runtime.py:26`），而 Stage I 现在跑在工作线程。为避免超时把 AF3 留成占着 GPU 的孤儿进程，`run()` 在主线程装一次 `install_cancellation()`，把 cancel 事件经 `infer_batch` → `predict_batch` 传进 `run_process`；被取消时在途那批算完、队列停止续投、`pending_candidates` 照常落盘。
- **AF3 批量（Phase 3）**：一批候选共用一个 AF3 进程（`--input_dir`）。AF3 每条进程的固定开销——import / JAX 初始化 / 建模型 / 载权重，实测 ~17 s——从"每条一次"降到"每批一次"（`AF3_BATCH_SIZE = 6`）。
- **`metrics.json` 单写者**：只有主线程写盘，断点续跑的队列语义不变。
- **不引入并行推理**：AF3 仍单进程串行（一条租用一张 GPU），不冒显存争用风险。

一个批次的总时间从 `ΣStage I + ΣStage G` 压成 `max(ΣStage I, ΣStage G) + 尾条`：

| 场景 | Before 全链 | Phase 1 短路（串行） | Phase 2 流水线 |
|---|---|---|---|
| 全库均值（88.9% 短路） | ~143 s/条 | ~62 s/条 | **~52 s/条**（+ 92 s 批尾） |
| 高通过率单靶点（多数进 G） | ~143 s/条 | ~143 s/条 | **~52 s/条**（+ 92 s 批尾） |

- 全库均值：GPU（Stage I）是瓶颈，几何被完全藏住 ⇒ 62 → 52 s/条，约 **1.2×**。
- 高通过率靶点（如 `panel10` 这类）：原本几何是瓶颈，流水线后 **~143 → 52 s/条，约 2.8×**。
- 100 次评测：Phase 1 ≈ 1.7 h → Phase 2 ≈ 1.5 h（全库均值口径）。

## 3. 记录与状态语义

短路必须留下可追溯的记录，且**不能**把短路误当成"数据缺失"。

- **每条候选**（写进 `metrics.json` 的观测）：
  - `metrics`：只含**实际算出来**的规则（短路时 6 项，进 Stage G 时 15 项）。
  - `short_circuited`：`"stage_i"` 或 `null`。**这就是"卡在哪一环"的记录**。
  - 真正的计算错误（如 AF3 崩溃）仍走原有 `error` 通道，状态为 `incomplete`。
- **判分报告**（`reward-report.json`）：
  - 每条候选：`status`、`failed_rules`（已评估规则中的失败项）、`not_evaluated_rules`（短路跳过的规则）、`checks`（已评估规则）、`short_circuited`。
  - 顶层：`short_circuit_counts: {"stage_i": N}`，与既有 `failed_rule_counts` 并列。
- **状态判定**：
  - `short_circuited` 的候选 ⇒ **`status = "fail"`**（不是 `incomplete`）。否则 `complete_batch` / `pass_rate` 会被破坏。
  - 只有"真的没算出来"才 `incomplete`。

## 4. 等价性

15 条规则是硬 `AND`。任一 Stage I 规则 fail ⇒ 最终必然 `fail`（不依赖 Stage G 结果）。
因此"Stage I 未全过即短路"对 `pass/fail` **数学等价**。

- **实测回放**（全库缓存 `tasks/outputs/reward-audit/metrics.json`，**12441** 条）：短路前后判定 **0 例违例**，full-judge 回放与磁盘记录 **0 例不符**。
- **口径变化**（由 `short_circuited` / `not_evaluated_rules` 记录显式声明）：被短路的 9 条 Stage G 规则不再进入"已评分分母" ⇒ 逐规则通过率、`failed_rule_counts` 的分母只剩实际评估过的候选。

## 5. 代码结构变化（Before → After）

原则：**单一路径**，无开关、无双模式；"哪些规则属哪个阶段"只落**一处**常量为单一事实源；报告字段**只增不改**。

| 文件 | 现状 | 改动 |
|---|---|---|
| `src/biology/measure.py` | 单函数跑完全链；`run` 串行队列 | 拆为 `infer_batch()`（Stage I，按批）与 `geometry_candidate()`（Stage G）；`assemble_candidate()` 做装配：Stage I 6 条全过才接 Stage G，否则返回带 `short_circuited` 的观测；新增常量 `INFERENCE_RULES` / `GEOMETRY_RULES`（`check_configuration` 断言二者恰好覆盖 15 条规则）与 `AF3_BATCH_SIZE`；`run` 改为"Stage I 分批 / Stage G 错位一格"的流水线，并把取消事件下传，避免工作线程上的 AF3 变成孤儿 |
| `src/biology/rules.py` | 缺指标 ⇒ `incomplete` | 抽出 `passes()` 作为唯一比较源；规则不在 `metrics` 且候选 `short_circuited` ⇒ 标 `status="not_evaluated"`（`reason="short_circuit"`），**计 fail、不计 missing**；报告新增 `short_circuit_counts`；`CONTRACT_VERSION` 不变 |
| `src/biology/operations.py` | `reward()` 调 `measure.run` 后 `rules.evaluate` | **无需改动**：`short_circuit_counts` 由 `evaluate()` 返回、随报告落盘 |
| `src/biology/predict.py` | `predict()` 逐条 | 新增 `predict_batch()`：`--input_dir` 一次加载权重跑整批；`selected_artifacts()` 按 job 名取产物；`predict()` 改为单条包装（standalone `predict` 工具） |
| `src/biology/cache.py`（未做） | 无 | `序列 + 靶点 + reward 哈希 → metrics` 全局缓存，跨调用命中（见 §7） |
| `tasks/tools/*.py` | 假定 15 项齐全 | `reward_audit` 认 `short_circuited`（跳过 ≠ 缺失），新增 `not_evaluated_rules` 列 |
| `tasks/tools/short_circuit_check.py`（新增） | 无 | 只读回放：证明短路不改变任一候选的 verdict，并核对磁盘记录 |
| `tasks/tools/af3_batch_check.py`（新增） | 无 | 只读校验：用真实 AF3 的 `load_fold_inputs_from_dir` 证明批量输入目录读回的就是我们想要的 job（名字 + 序列 + 链），不跑 GPU |

> `src/tools.py` **不加** `reward` 的任何新参数：短路是默认且唯一行为。

### 5.1 关键接口（签名级）

```python
# measure.py
INFERENCE_RULES: frozenset[str]   # 6 个，Stage I
GEOMETRY_RULES: frozenset[str]    # 9 个，Stage G

AF3_BATCH_SIZE: int               # 每个 AF3 进程折叠多少条

def infer_batch(root, request, target, protocol, batch, af3_directory, cancel=None) -> list[tuple]:
    """一批的 Stage I：逐条编号，一个 AF3 进程跑整批，逐条 ipSAE。
    返回 [(candidate, directory, inference 或 异常), ...]。"""

def predict_batch(root, cfg, protocol, target, jobs, directory, cancel=None) -> (dict, dict):
    """一个 AF3 进程跑整批（`--input_dir`）；`jobs` 为 [(job 名, candidate), ...]，
    `cancel` 透传给 `run_process`，用于中断时回收 GPU 子进程。返回 {job 名: {paths, ranking}}。"""

def geometry_candidate(root, protocol, directory, design, prediction, geometry_target) -> (dict, dict):
    """PyRosetta relax + 界面分析 → Stage G 的 9 项指标 + 细节。"""

def inference_clears(request, protocol, values) -> bool:
    """Stage I 的 6 条是否仍可能通过全契约（唯一比较源 = rules.passes）。"""

def assemble_candidate(root, request, protocol, candidate, directory, inference) -> dict:
    """装配器。6 条全过 → 追加 Stage G；否则返回 short_circuited="stage_i" 的观测。"""
```

```python
# rules.py —— evaluate() 内对短路候选的处理
if name not in obs.get("metrics", {}) and obs.get("short_circuited"):
    checks[name] = {"value": None, "status": "not_evaluated", "reason": "short_circuit"}
    continue                          # 计为 fail，不是 missing
```

## 6. 校验

1. **等价回放**：`PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/short_circuit_check.py`——对全库缓存（12441 条），短路 on/off 的 `pass/fail` 集合必须**零差异**，且 full-judge 回放与磁盘记录一致（脚本化，固定检查）。
2. **批量入口**：`PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/af3_batch_check.py`——用固定 AF3 的 `load_fold_inputs_from_dir` 读回批量输入目录，job 名与链序列必须与写入一致（不跑 GPU）。
3. **单测**：`PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests` **78 项**全过；新增用例覆盖"短路等价"、"`short_circuited` 状态"、"阶段划分必须覆盖全部规则"、"分批而非逐条起进程"、"取消时排空在途"。
4. **端到端冒烟（唯一需要 GPU 的检查）**：单靶点小批量，逐字段比对报告中已评估的指标与基线一致——批量路径的**数值**与逐条路径一致（AF3 给定输入与 seed 是确定性的，批处理只改进程分组）。

## 7. 落地顺序

- **Phase 1（已完成，无契约变更）**：短路 + 记录（`short_circuited` / `short_circuit_counts`）+ `rules.evaluate` 语义 + 等价回放。
- **Phase 2（已完成）**：Stage I / Stage G 流水线错位一格（单工作线程 + 主线程单写者）。
- **Phase 3（批量入口已完成）**：`predict_batch()` + `AF3_BATCH_SIZE` 摊薄每条 ~17 s 的进程固定开销。
- **Phase 3b（待定）**：序列级缓存——实测全库约 **17.8%** 的候选是重复的 `(靶点, 序列)`，可跨调用命中；但 reward 依赖 design 姿态，缓存的 key 必须含 `design.pdb` 哈希，收益与风险都需再评估。
- **备选（待定）**：Stage G（PyRosetta ~92 s/条，单核）在多核上并行——只对高通过率 run 有效（那时几何才是瓶颈）。
- **暂缓**：序列预检门（会改变通过集合，属契约变更；且与防作弊议题耦合）。
