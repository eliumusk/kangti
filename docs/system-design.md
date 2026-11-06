# 抗体设计agent设计文档

> 状态说明（2026-11-06）：本文保留重构前的设计与历史结果。当前实现已切换为 schema 2；活动命令、V4-only 路径与运行边界以根 README、src/README 和实施验收报告为准。下文旧 CLI、V2 默认和辅助评分描述不再代表现行接口。


## 1. 核心目标

Kangti 是一个面向 VHH（纳米抗体）设计的计算搜索与筛选系统。给定抗原结构、目标表位及可选的 VHH 种子，系统在固定算力预算内调用科学工具，搜寻通过结构筛选、具有独立序列或姿态（pose）的 VHH 候选，并将历史成败经验沉淀用于后续搜索。

系统由三部分构成：

* **Agent**：负责决策搜索方向、切换技术路线及复用历史经验。
* **Reward**：提供稳定、可解释的物理与结构筛选反馈。
* **Benchmark**：评估独立新解的产出效率与筛选器的校准表现。

## 2. 系统架构

![Kangti 整体架构](agent-pipeline.svg)

[Draw.io 源文件](agent-pipeline.drawio)

系统中，**Agent 是唯一的路线决策者**，决定父代选择、姿态构建、生成器调用、采样规模与停止时机。**Lab 是基础设施层**，提供工作区、工具封装、资源管理与事实记录，以 `journal.jsonl` 作为唯一事实源（Single Source of Truth）。所有生成器产出的序列与结构均须经由 Lab 注册并完成正式 Reward 评分。

| 模块 | 输入 | 输出 | 当前实现 |
| --- | --- | --- | --- |
| **Agent** | target/site、任务书、种子复合物、只读历史、靶点先验卡、工具反馈 | 实验假设与结论、候选序列和结构、observation、工具调用及 artifact | `src/lab/`、`docs/prompts/lab.md` |
| **Reward** | 候选序列与结构、target spec、测量协议、reward 版本、可选锚定卡 | 15 项指标、逐规则结果、pass/fail/incomplete、失败规则、结构与指标 artifact、provenance | `src/biology/`、`src/lab/reward_evaluator.py` |
| **Benchmark** | 冻结靶点面板、history 切分、模型/harness/reward/工具版本、预算、重复运行结果及外部标签 | Reward 校准报告、搜索产出与成本报告、靶点级成功率和置信区间 | 校准报告与 `lab audit` |

## 3. 模块设计

### 3.1 Agent

当前生产环境采用单 Agent 架构，支持 DSH 和 Codex 两种 headless harness，`--model` 在两条路径上都负责实际选模。`launch.py` 负责初始化 campaign、冻结种子结构与靶点上下文、保存任务与 prompt，并自动注入由历史 journal 聚合生成的靶点先验卡。Campaign 身份与 `kind` 来自 `lab.json`，不解析目录名；只有非空 `experiment` 进入历史，`test` 用于隔离冒烟和临时运行。先验与 freshness 共用同一来源集合，`lab priors` 的 `sources` 可直接审计。Agent 遵循“观察—提出假设—执行干预—读取证据—更新判断”的闭环运行，可自主编写 Python 脚本做辅助分析，并通过 `lab` 接口完成候选注册与正式评分。

科学工具以扁平化的 `lab <动词>` 命令暴露：

| 类别 | 命令 | 作用 |
| --- | --- | --- |
| **科学原子** | `inspect` `number` `sample` `design` `predict` `perturb` `reward` `doctor` | 结构检查、IMGT 编号、ProteinMPNN 采样、结构构建、AF3 预测、姿态扰动、正式测量和环境检查 |
| **生成器** | `boltzgen` `rfantibody` `iggm` `germinal` `bindcraft2` | 生成新序列、骨架或 pose 候选 |
| **正交预测** | `chai` `esmfold2` | 快速分诊与交叉验证 |
| **只读投影** | `audit` `peers` `priors` `verify` | 产出审计、跨 campaign 结论、靶点经验和候选综合评分 |

**数据与状态管理：**

* **事实记录**：Experiment、candidate、evaluation、observation 和 tool run 统一由 `Lab` facade 写入 append-only 的 `journal.jsonl`，`memory.py` 基于 journal 动态构建查询视图。
* **幂等与容错**：Candidate 按序列与结构内容哈希标识并记录谱系（parent/origin）。正式评估幂等复用，支持按 GPU 分片与断点续跑，工具层独立管理 GPU 租约与超时，缺失指标与失败状态原样保留。
* **经验沉淀**：分为三层——Campaign 内通过 `experiment show` 恢复上下文；Campaign 间通过 `peers` 共享探索结论；靶点级通过 `priors` 聚合历史主要失败轴、路线验证结果与实验台账。`audit` 负责统计 fresh 产出、有效独立解数量、打磨度及 GPU 成本。

### 3.2 Reward

Reward 是一个两阶段计算结构筛选器，评估流程具备完整哈希记录（候选、target、reward、protocol、calculator）与断点恢复能力：

1. **预处理**：校验序列与坐标一致性，完成 ANARCI/IMGT 编号。
2. **Stage-I（快速折叠与界面置信度筛选）**：运行 AF3 与 ipSAE 计算 6 项指标，任一硬门未达标即短路退出。
3. **Stage-G（物理与几何界面分析）**：对通过 Stage-I 的候选执行 PyRosetta relax 与界面分析，计算其余 9 项指标。

| 阶段 | 指标 | 默认阈值 | 含义 |
| --- | --- | --- | --- |
| **I** | `external_plddt` | ≥ 0.80 | AF3 全复合物平均 pLDDT |
| **I** | `external_iptm` | ≥ 0.75 | AF3 界面置信度 |
| **I** | `external_ptm` | ≥ 0.80 | AF3 整体折叠置信度 |
| **I** | `external_pae` | < 8 Å | AF3 全 PAE 矩阵均值 |
| **I** | `pdockq2` | > 0.23 | PAE/接触派生的对接质量（> 0.5 定义为“厚 pass”用于优先级分层） |
| **I** | `ipsae` | ≥ 0.60 | 界面 PAE 置信度 |
| **G** | `sc_rmsd` | < 6.0 Å | 设计结构与 AF3 预测的一致性 |
| **G** | `clashes` | < 1 | relax 后 CA 碰撞数 |
| **G** | `binder_near_hotspot` | true | 是否接触指定热点区域 |
| **G** | `cdr3_hotspot_contacts` | ≥ 1 | 接触热点的 CDR3 残基数 |
| **G** | `percent_interface_cdr` | ≥ 0.50 | 界面残基中 CDR 的比例 |
| **G** | `interface_shape_comp` | ≥ 0.60 | Rosetta 界面形状互补 |
| **G** | `interface_hbonds` | ≥ 3 | 界面氢键数 |
| **G** | `surface_hydrophobicity` | ≤ 0.40 | binder 表面疏水残基比例 |
| **G** | `interface_hydrophobicity` | ≥ 45% | 界面疏水残基比例（V2 为硬门，V4 转为参考指标） |

**版本与规则演进：**

* **V2（默认基线）**：启用全部 15 条硬门。
* **V4 / V4.1（当前生产版本）**：在 target spec 中通过 `reward_ruleset: "v4"` 启用。将 `interface_hydrophobicity` 调整为参考指标（advisory），其余 14 条硬门保持不变。V4.1 代码仍读取靶点锚定卡，但每靶点 2 个 decoy 的阈值推导方法已否决，后续版本应停用或替换。
* **MSA 策略**：正式 Reward 测量入口接受 `none/target` MSA；AF3 预测与校准流程另支持 `target+binder` MSA，用于已知同源骨架的校准。
* **辅助评分（`lab verify`）**：基于 `reward_v5.json`，对 AF3、physical、epitope 三类指标按 0.50 / 0.35 / 0.15 加权计算 `binding_evidence` 综合分，提供独立于硬门 pass/fail 的排序参考。

### 3.3 Benchmark

Benchmark 体系分为**筛选器校准**与**搜索管线评估**两个独立维度：

| 评价维度 | 数据与实验条件 | 核心指标 |
| --- | --- | --- |
| **Reward 校准** | SAbDab 真实复合物、Adaptyv 湿实验数据、独立 decoy（按靶点留出划分测试集） | 灵敏度、特异度/FPR、PPV、AUC、top-K 富集度、重复性（按靶点统计并附置信区间） |
| **搜索管线** | 冻结靶点面板、模型、prompt、工具、reward、history 与算力预算（不同架构在同条件下至少重复 3 次） | 单位算力产出（fresh 有效独立解/GPU-h）、新 CDR3/新 pose 靶点成功率、首次评估耗时、Stage-I 存活率、路线覆盖度、打磨度、工具调用错误率 |

在搜索管线评估中，结果按“冷启动 vs 有历史”、“种子优化 vs de novo”分类统计。Fresh 基于全部可见历史计算，最终外部指标为固定 top-K 的湿实验命中率。

## 4. 实验结果

### 4.1 Reward 迭代与校准

| 版本 | 实验 | 评估 / 候选数 | Pass | 通过率 | 通过靶点 | Fresh | 厚 Pass | 有效独立数 | AUC |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 | 50 靶点 campaign | 963 | 14 | 1.5% | 2/50 | 10 | 2 | — | — |
| V2 | 全库离线重扫 | 32,150 | 1,997 | 6.21% | — | — | — | — | — |
| V3 | 全库离线重扫 | 32,150 | 2,672 | 8.31% | — | — | — | — | — |
| V4 | 历史重判 | 965 | 43 | 4.5% | — | — | — | — | — |
| V4 / V4.1 | 10 靶点 campaign | 327 | 44 | 13.5% | 5/10 | 7 | 9 | 5.9 | — |
| V5.1 | Adaptyv pilot | 39 | — | — | — | — | — | — | 0.618 |

备注：

- V2 在 Adaptyv 8 靶点集上的灵敏度为 5.0%、特异度为 97.7%；SAbDab 真实复合物 Stage-I 通过数为 2/33。
- V3 留出集 top-25% precision 为 45.5%，V2 为 56.3%。
- V4 历史重判使用同一批 965 条记录，V2 结果为 14 pass（1.5%）。10 靶点对照中，V2 为 365 次评估、14 pass（3.8%）、2/10 靶点、2 个厚 pass、有效独立数 2.2；V4 的 44 个 pass 中 38 个为种子或近邻变体。
- binder MSA 使 SAbDab 中 `ipTM ≥ 0.75` 的数量由 2/33 增至 16/33，两类 decoy 均为 12/12 拒绝。Adaptyv 16 条子面板中，V2/V4 灵敏度为 25%/50%，特异度为 75%/62.5%。
- V5.1 的 ipSAE 对照 AUC 为 0.586；两者在 FPR 10% 时的灵敏度均为 20%。

> 相关报告：`docs/reports/reward-v4-calibration-20261025.md`、`docs/reports/v4-field-comparison-20261026.md`、`docs/reports/reward-v5-design-20261026.md`、`docs/reports/adaptyv-pilot-20261026.md`、`docs/reward-calibration.md`。

### 4.2 Harness 搜索对比

| 配置 | 实验 | Agent 数 | 评估数 | Pass | Fresh Pass | 有效独立 CDR3 | GPU-h |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 旧主+子 | 55 个站点 | 主+子 | 13,002 | 905 | — | — | — |
| 单 Agent | 5 靶点首批 | 1 | 456 | 80 | 74 | — | — |
| Codex | arc-nl，2h | 1 | 44 | 3 | 3 | 1.44 | 0.87 |
| DSH | arc-nl，2h | 1 | 87 | 17 | 17 | 2.20 | 1.62 |
| Solo | vegfa + il12b | 1 × 2 | 294 | 0 | 0 | — | 3.11 |
| Flock | vegfa + il12b，2h | 10 × 2 | 747 | 0 | 0 | — | 9.53 |
| Finisher | il12b | 1 | 8 | 1 | — | — | — |
| Solo | rfk | 1 | 66 | 4 | 3 | — | ~1.00 |
| 5+1 Flock | rfk | 6 | 447 | 5 | 5 | — | 5.47 |

备注：

- 旧主+子实验共有 14,063 条提交，评估通过率为 6.96%；4 站点复跑的新建 pass 为基线的 18%–117%。
- DSH 的有效独立 CDR3 相比 Codex 增加 53%，17 个 pass 集中于同一姿态家族。
- 10-Agent 实验出现 44 个 GPU 争用中止评估；5+1 Flock 为 0。rfk 两组使用不同评估量和算力预算。
- 50 靶点批次中，带历史先验卡的靶点通过数为 2/2，无历史靶点通过数为 0/48。

> 相关报告：`docs/reports/baseline-sft-wave1-20261015.md`、`docs/reports/arm-repro-wave1-20261017.md`、`docs/reports/lab-five-targets-20261022.md`、`docs/reports/lab-harness-ab-20261024.md`、`docs/reports/lab-flock10-20261023.md`、`docs/reports/lab-rfk-flock-20261024.md`。

## 5. 演进方向

当前系统已跑通可追溯的 Agent 搜索闭环、固定结构筛选（V4）与历史先验注入。下一阶段重点攻关：

1. **冷启动 De Novo 能力**：提升无种子、无历史先验条件下新 paratope 家族的稳定产出。
2. **标准化管线 Benchmark**：在固定靶点面板与同算力预算下，完成 Solo 与 Flock（探索+Finisher）架构的端到端效率评估。
3. **湿实验闭环校准**：结合前瞻性湿实验验证结果，持续校准 Reward 的真实命中率。

