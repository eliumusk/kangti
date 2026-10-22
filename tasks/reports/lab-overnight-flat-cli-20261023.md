# 夜间实测报告：扁平工具面、多抗原流程测试与新指标（2026-10-23）

**状态**：进行中（随做随记，凌晨开始）
**Worktree**：`/data/fenyiliu/kangti-dev`（分支 `dev/harness`；主工作区未动，pose pilot 已全部完成）
**任务来源**：用户授权过夜自主测试（"扩工具 + 多抗原测流程 + 新指标看效果 + 记录全部动作"）

## 目标

1. **工具面扩展**：按 `boltzgen.py` 模板实现 `rfantibody`、`iggm` adapter（契约测试 + GPU 冒烟）。
2. **多抗原流程实测**：扁平 CLI 在 arc-nl（富饶对照，有历史）和 tnf（完全冷启动，无历史）跑真实 campaign。
3. **新指标审计**：不只 pass 率——有效独立数（participation ratio）、打磨度（lineage depth）、fresh、Stage-I 存活、逐工具用量。
4. **过程即修**：发现的问题当场修、当场记。

## 基线（对照用）

| 指标 | arc-nl 20261022-lab-003（旧界面） | 来源 |
|---|---:|---|
| candidates / evaluated | 223 / 223 | 五靶点报告 |
| pass / fresh / fresh CDR3 | 56 / 54 / 54 | 同上 |
| CDR3 Hamming 均值/中位 | 6.38 / 6 | 同上 |
| 最大 parent 占比 | 59.3% | 同上 |
| Stage-I 存活 | 33.2% | 同上 |
| **有效独立 CDR3（新指标）** | **2.15 / 56 pass** | lab audit（本夜实测） |
| **打磨度 one-shot（新指标）** | **2/56 = 3.6%** | 同上 |
| 工具调用形态 | design×220 逐条 / sample×3 | journal 统计 |

## 时间线

### 02:25 侦察
- 三个 pose-discovery pilot 全部完成（3465s / 3217s / 5318s）；8×4090 全空；磁盘余 3.1T。
- 冷启动靶点确认：`tnf`（无任何 run 历史；binder 127 aa、17 位 CDR3、hotspots [133,61,17]、seed 齐全）。
- 归档的 `tool_registry.py` 保留了全部生成器调用约定（rfantibody 三段链 + hydra 目录、iggm cwd 权重、mber 停用原因）——adapter 直接按它写。

### 02:35 发射前冒烟 → 抓到 P0 级 bug（已修，commit 70d8257）
- 扁平化后的第一次真实 `evaluation run` 立即失败：`ValueError: Artifact path leaves its workspace`。
- 根因：`inside()` 用 `resolve()` 防工件逃逸，而 dev worktree 的 `assets/` 是符号链接——所有 config 钉住的路径（AF3 解释器、jax cache、manifest 权重）"逃出" root。
- 修复：新增 `utils.repo_path()`（不 resolve，纯 join）用于仓库钉住资源；`verified_file`、`predict.py`、`mpnn.py` 三处改用。`inside()` 对 agent 工件路径的严格语义不变。
- 修复后冒烟：arc-nl seed 真实 AF3 评估 84s 完成，Stage-I fail 与历史一致。**这个 bug 在主工作区不会触发（无符号链接），它是 worktree 共享 assets 模式的必经之路。**

### 02:50 发射两个流程实测 campaign
- `runs/20261023-arcnl-flat-cli-001`（富饶对照，历史=昨天的 lab-003 + 五靶点报告）
- `runs/20261023-tnf-flat-cli-coldstart-001`（完全冷启动，无历史）
- 任务书：`tasks/sheets/flat-cli-flow-test-20261023.md`（要求用平面命令、批量入口、perturb、收尾跑 audit 并写进 conclusion）

### 03:10–03:45 rfantibody adapter（commit 58663a9）
- `lab rfantibody --num-designs N --seqs-per-struct M --loops "H1:7,H2:6,H3:5-13"`
- 一次调用 = 三段链（rfdiffusion 骨架 → ProteinMPNN CDR → RF2 复折）单卡跑完；物化时 H→B、T→A（恢复抗原原编号）、抗原序列校验。
- 契约测试 5 项（含用归档真实 RF2 产物验证转换程序）；tnf GPU 冒烟：4 骨架×2 序列 = 8 设计 4m26s，2 个走完整 reward（Stage-I fail，新骨架的正常预期）。

### 03:15–03:45 iggm adapter（commit 30131dd）
- `lab iggm --num-samples N --temperature T --region cdr3|cdr-all`
- 设计 FASTA 从 campaign spec 自动构造（seed binder 按区域掩 X）；IgGM 的 cwd 权重软链在 run 目录内解决。
- **发现并修复**：IgGM 系统性缺骨架羰基 O 原子——转换程序几何重建（纯簿记，evaluator 本来就从序列重折），`rebuilt_oxygens` 记录在案。
- 契约测试 4 项；tnf GPU 冒烟 4 设计 36s，2 个走完整 reward。

### 03:40 arc-nl 流程实测完成（agent 自己收尾，含 audit）
- **有效独立数：2.15（基线）→ 2.42（本轮）**；跨盆地 CDR3 Hamming 均值 11.05。
- **关键发现：`perturb` 是改变盆地结构的工具**——9/32 pass 来自 3 个 perturbed pose，形成与 seed 批次明显分离的第二 basin；没有 perturb 时 effective 反而降到 1.73。
- 批量入口实测：32 条 design 22 秒（对比基线 220 次逐条调用）；82/82 evaluation 零失败。
- agent 抓到 `audit --also` 的 str/Path bug（当场修，commit 30131dd）。
- CDR3-only T=0.5 是明确负结果（1/16），agent 正确写为"停止继续提温"。

## 结果汇总

### arc-nl 对照（扁平 CLI + perturb vs 旧界面基线）

| 指标 | 基线 20261022-lab-003 | 本轮 20261023-flat-cli-001 | 变化 |
|---|---:|---:|---|
| candidates / evaluated | 223 / 223 | 82 / 82 | 用更少候选达到更高独立性 |
| pass / fresh | 56 / 54 | 34 / 31 | — |
| **有效独立 CDR3（pass）** | **2.15** | **2.42** | **+12.6%** |
| **有效独立 CDR3（fresh）** | 2.09 | **2.44** | **+16.7%** |
| 打磨度（lineage depth 均值） | 1.34 | 1.00 | 更少依赖谱系打磨 |
| Stage-I 存活 | 33.2% | 48.8% | +15.6pp |
| design 调用形态 | 220 次逐条 | 1 次批量 + 2 次 | 模式转变 |
| tool 用量 | design×220, reward×34 | reward×10, sample×5, perturb×1, design×1 | — |

一句话：**候选少了 63%，有效独立解多了 13%**——"更多独立解而不是更多 pass"正是本轮要验证的方向。

### tnf 冷启动（04:20 完成，137 候选 / 7 pass / 有效独立 1.0）

冷启动流程完整走通：seed 原点（Stage-I fail，失败轴=binder 可折叠性）→ 48 条批量重设计（4/24 framework-only 过 Stage-I）→ 芳香修补 0/30（负结果）→ 脂肪族修补 G32A + 表面补偿 V3T → **1 个真实 15/15 pass**（`cand-f574a06c9ba9bfee`，pDockQ2 0.2436、ipSAE 0.6095）。

**新指标在这站发挥了完整的审计作用**：

| 指标 | 值 | 解读 |
|---|---:|---|
| pass / fresh / fresh CDR3 | 7 / 7 / 7 | 表面看不错 |
| **有效独立 CDR3** | **1.0** | 7 个 pass 实质是 1 条序列 + 6 个 perturb 姿态变体 |
| **打磨度** | depth 均值 4.86，heavily_polished 7/7，one-shot 0 | 5 层谱系逐层磨出来的 foothold，不是一枪命中 |
| Stage-I 存活 | 14.5% | 冷启动靶点的真实难度 |
| reward GPU | 7,682s ≈ 2.13 GPU-h | — |

agent 的结论完全诚实且与 audit 数字一致："7 个 pass 实质上是 1 个序列 + 6 个 pose 变体……继续 perturb 同一条序列信息增益低"。**如果只看 pass 率，这站会被报告成"冷启动成功 7 pass"；有效独立数 + 打磨度把它还原成"1 个被重度打磨的 foothold"——这正是我们要指标的原因。**

## 工具面最终状态

```text
# 科学原子（8）
lab inspect / number / design [--input 批量] / sample / predict / reward / doctor / perturb
# 生成器（3，全部"generation is not evaluation"纪律）
lab boltzgen     --num-designs 16 --budget 8 [--scaffold]
lab rfantibody   --num-designs 16 --seqs-per-struct 4 [--loops]     # 三段链 4m26s/8 设计
lab iggm         --num-samples 8 --temperature 1.0 [--region]       # 36s/4 设计
# 只读投影（2）
lab audit [--also ...] [--history-root ...] / lab peers [--also ...]
```

## 时间线（补遗）

### 04:20 tnf 冷启动完成
- 完整闭环：seed 原点 → 批量重设计 → 双路线修补（一条证伪）→ 1 个 15/15 pass。
- 4 个 failed tool runs 是 perturb 同序列批量提交被正确拒绝（`Duplicate candidate sequences`）——harness 的防重复纪律在工作，不是故障。
- agent 主动用 `lab audit` 收尾并把 effective_independent=1.0 写进 conclusion。

## 发现与修复

| # | 问题 | 类型 | 处置 |
|---|---|---|---|
| 1 | `inside()` 把 worktree 符号链接 assets 判为逃逸，所有 reward 调用立即失败 | P0 bug | `repo_path()` 分离仓库资产与工件守卫（70d8257） |
| 2 | `audit --also` 收到 str 崩溃 | P1 bug | argparse `type=Path`（30131dd，流程实测 agent 发现） |
| 3 | IgGM 系统性缺羰基 O，产物过不了严格校验 | 集成问题 | 转换程序几何重建 + `rebuilt_oxygens` 字段（30131dd） |
| 4 | CDR3-only 高温采样（T=0.5） | 科学负结果 | agent 正确止损并记录 |
| 5 | perturb 同序列 6 姿态变体贡献 6 个 pass 计数 | 指标语义 | audit 的 effective_independent=1.0 已如实还原；建议补 unique_pass_sequences |

## 建议

1. **`perturb` 的产出需要按"同序列姿态变体"降权显示**：tnf 站显示它对 pass 计数的贡献与序列解耦——audit 已经如实反映（effective 1.0），但 agent 决策时值得直接看到"这 6 个 pass 共享序列"。可在 audit 输出加 `unique_pass_sequences` 一行（现有字段即可组合，不必新概念）。
2. **批量提交的同序列拒绝信息可以更早出现**：4 次 perturb 批量提交在 reward 预检才被拒；`candidate register` 时按 content-address 去重已有，但提示文案应说明"同序列不同结构会被合并为一个候选"。
3. **rfantibody/iggm 已可入生产任务书**：冒烟与端到端评估均通过；下一轮 campaign 任务书可以把它们列为可用生成器。
4. **合并回 main 前需要跑一次主工作区全量测试**（worktree 与主目录的 assets 布局差异已由 repo_path 处理，但主目录回归是合并门槛）。
5. arc-nl 的方向性结论：perturb 对盆地多样性的贡献是真实的（2.15→2.42，跨盆地 CDR3 距离 11），但单靠它不是突破——需要与生成器（boltzgen/rfantibody）的 backbone 多样性组合。

## 复现

```bash
# campaign
runs/20261023-arcnl-flat-cli-001        # arc-nl 对照（82 候选）
runs/20261023-tnf-flat-cli-coldstart-001 # tnf 冷启动（137 候选）
# 审计
PYTHONPATH=src python3 -m lab --root runs/20261023-arcnl-flat-cli-001 audit \
  --also runs/20261023-tnf-flat-cli-coldstart-001 \
  --history-root /data/fenyiliu/kangti/runs
# 测试：138 项全过（worktree 内）
```

