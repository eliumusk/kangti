# 五靶点 lab campaign：跨靶点的 fresh 产出与多样性（2026-10-22）

这是 agent-native lab 的第二波真实实测。目标不是把某一站的通过数刷高，而是判断 Codex
在同一个低约束 harness 里，能否针对不同靶点的真实失败轴选择不同干预，并产出
**fresh、diverse、经固定 15 规则真实通过**的候选。

## 站点角色

| target | 角色 | 历史参照（只读归档） |
|---|---|---|
| `arc-nl` | fertile 正对照，检验重复性 | loop-v1r2 161 pass / 143 fresh；lab-002 54 pass / 53 fresh |
| `cep164-ntd` | fertile 站点，检验第二次泛化 | loop-v1r2 150 pass / 53 fresh |
| `rfk` | 中等难度、干净站点 | loop-v1r2 61 pass / 47 fresh |
| `cfl1` | 干净但姿态贫瘠，检验换姿态/换假设 | loop-v1r2 143 pass / 46 fresh |
| `lyz` | 阴性对照，允许且预期 0 pass | loop-v1r2 23 条后全灭 |

本 campaign 的当前 target、site、seed、reward version 和 history 路径已在任务上下文中。
不要按目录名猜 site，也不要把一个靶点的结论复制到另一个靶点。

## 必须守住的边界

- 不启动子智能体。Codex 自己观察、假设、设计、评分和归因。
- 不改 reward 阈值、AF3/Rosetta 参数、evaluator protocol 或 `src/biology/reward.json`。
- 不设置候选配额，不用搜索时间预算；GPU 和科学工具由 harness 提供。进程 watchdog 只是
  防挂死，不是“到点停止探索”的科学预算。
- 不手工写 verdict，不编辑 journal，不把历史候选复测算成本轮新产出。
- `runs/` 是审计证据，只追加；本 campaign 的临时脚本和产物留在自己的工作区。
- 先看工具契约：`lab tool list`、`lab tool describe --name builtin-science`、
  `lab tool run --name builtin-science --action <action> --help`。

## 科学任务

### 1. 建立本靶点基线

1. `lab status`，读当前 campaign 的 target/seed 和 history 路径。
2. `inspect` seed，确认链序列与 binder chain；不要假设 seed 会通过。
3. 用固定 reward 实际评分 seed；如果 history 里有已知 15/15 正对照，复测一条作为
   evaluator 稳定性检查。记录真实分数，不根据历史推断。
4. 读历史 run 的失败规则分布、候选池和报告，写出本靶点当前最值得改变的失败轴。

### 2. 提出可证伪假设

至少明确回答：

- 当前缺的是新表位/新姿态，还是已有可信姿态上的 CDR 序列优化？
- 哪个干预能改变真正的失败轴？
- 什么结果会推翻当前假设？

不要默认 near-miss。只有逐规则证据显示 Stage-I interface confidence 仍然成立、失败集中在
局部几何或界面化学时，才使用局部修补。Stage-I 主导的失败应优先改变 pose、表位或序列
组合，而不是在同一坏盆地里做小修小改。

### 3. 生成与评分

1. 用真实 `design`、`sample`、生成器或你自己写的科学变换产生候选；结构必须来自实际
   生成/设计过程，不能用评分预测结构回填设计结构。
2. 候选必须经 `lab candidate register` 注册，评分必须经 `lab evaluation run`。
3. 同一批独立候选尽量一次提交给 `evaluation run`；harness 会按可用 GPU 自动分片，
   不要把一批候选手工拆成很多次串行评分。reward 可能运行很久；用后台进程 + 日志 +
   `lab status` 轮询，避免 shell 默认超时误杀。
4. 根据逐规则结果归因，再决定下一批。至少完成一个“生成 → 评分 → 归因 → 再生成”的
   闭环；单条候选或一次评分不构成效果证据。
5. 目标是 fresh 通过：完整序列和 CDR3 都应尽量新。不要重复提交同一序列，也不要把
   同一父代的小改列表当成多样性。

### 4. 搜索纪律

- 记录“为什么选这个父代/姿态/生成器”，以及哪条规则改变了判断。
- 每个关键判断写 observation，带 candidate/evaluation/tool/artifact 路径。
- 一个路线边际信息很低、失败轴不再变化或明显枯竭时，写下证据并换路线或停止；不要为了
  凑 candidate 数继续提交近重复序列。
- `lyz` 是阴性对照。若没有通过，如实记录失败轴和是否发生了真正探索；不要为了得到
  正结果而放宽标准或反复刷同一构型。若出现 pass，同样按 fresh 和多样性审计。
- 计算资源不是停止理由；科学信息枯竭才是。

## 收尾必须报告

最终消息和 `summary.md` 至少包含下列原始数字；没有的指标写“无/不可用”，不要补默认值：

1. proposed / registered / evaluated / passed。
2. **fresh exact sequence pass**：排除当前 campaign 和所有历史 run 中已出现的完整序列。
3. **fresh CDR3 pass**：CDR3 序列在历史中未出现；并说明 CDR3 的坐标口径来自 target context。
4. 父代集中度：pass 中来自不同 parent 的数量、最大单一 parent 的 pass 占比。
5. 通过序列多样性：pass 之间 CDR3 和完整序列的 pairwise Hamming 距离均值/中位数；
   同时报告唯一 CDR3 数。
6. 失败画像：Stage-I 短路数、进入几何阶段数、逐规则失败计数。
7. 工具失败、incomplete、重复候选和未完成 evaluation 数。
8. 实际 reward 调用次数、reward 进程耗时/GPU 小时（能从 tool artifact 汇总多少就报多少）、
   墙钟时间和 fresh pass / GPU-h。
9. 与已归档的 loop-v1r2（以及 arc-nl 的 lab-002）的可比性和不可比性；先给原始数字和口径，
   不要直接宣称“提升”。

最后关闭所有 experiment，并在结论中写清楚：假设、干预、证据、通过/失败、当前结论和
下一步。不要把计算结构筛选结果写成实验结合或亲和力结论。
