# 五靶点 agent-native lab 实测：通过、fresh 与 basin 多样性（2026-10-22）

## 结论先行

你此前的判断基本成立，但需要把“reward hack”说得更准确：

- 旧 `loop-v1r2` **不是重复提交同一序列**。arc-nl 的 300 个提案全部唯一，161 个 pass
  的完整序列也全部唯一。
- 但它确实在**刷通过计数**：把历史已知 pass 重新评分也算进 headline pass。arc-nl 的
  161 个 pass 中 18 个是 reused，cep164 的 150 个中 97 个 reused，cfl1 的 143 个中
  97 个 reused，rfk 的 61 个中 14 个 reused。
- fresh pass 也主要来自同一类局部盆地。loop-v1r2 的 pass 中，arc-nl 134/161、
  cep164 41/150、cfl1 44/143、rfk 47/61 来自 `resample_pose_cdr3`；fresh pass 的
  CDR3 pairwise Hamming 均值分别为 5.20、4.33、2.72、3.35。序列不同，但有效多样性低。

因此更准确的表述是：**旧 loop 在既有姿态/父代附近高效采样，并让已知通过样本继续贡献
pass 计数；它不是字面重复，而是对“通过数”这个目标的局部盆地套利。**

本轮把实验扩到五个不同角色的靶点，结论同样不是“换个 harness 就自动多样”：

- 五站合计：457 个注册候选、456 个 journal 终局评估（lyz 另有 1 个 seed reward
  artifact 完整但未写回终局）、80 个 pass、74 个 fresh exact-sequence pass、
  74 个 fresh CDR3 pass。
- `arc-nl`：54 个 fresh pass，但最大单一父代占 59.3%；按 candidate 计的 CDR3
  Hamming 均值 6.38（唯一 CDR3 口径 6.68），比 loop-v1r2 的 5.20 有改善，仍未摆脱
  一个强势盆地。
- `cfl1`：12 个 fresh pass，来自 P1/P2/P3c 三个 pose family；这是本轮最有价值的
  harness 结果。P2 内部 6 个 fresh pass 的 CDR3 仍是近邻（组内均值约 2.27）。
- `cep164-ntd`：5 个 fresh pass，来自 4 个 direct parent，最大父代占 40%；CDR3
  Hamming 均值 4.60。
- `rfk`：3 个 fresh pass，来自 2 个 parent family，最大父代占 66.7%；CDR3 Hamming
  均值 2.67。agent 先尝试 CDR3 多样化，得到的是明确负结果，后来才用 near-miss 修回。
- `lyz`：阴性对照，20 个候选（19 个 journal 终局）全部 Stage-I 短路，0 pass。

一句话：**新 harness 的价值主要在于让 agent 看见失败轴、选择不同干预并留下可复核的
负结果，而不是稳定提高每个候选的通过率。** 要把它变成高通过率生产线，下一步必须把
“独立 basin/姿态”纳入 campaign 目标与审计，而不只是增加靶点数或继续 near-miss。

## 1. 运行边界

- Codex 是唯一搜索算法；不启动子智能体，不设搜索时间预算或候选配额。
- 固定 reward、AF3/Rosetta 参数和 `src/biology/reward.json` 阈值均未改。
- 每个 campaign 的 journal、candidate、evaluation、tool run 和 artifact 都可追溯。
- reward 按 GPU 数量切 shard；`evaluation run` 现在默认复用已有
  requested/completed evaluation，只有显式 `--reevaluate` 才重测。
- 本报告所有通过均为计算结构筛选，不是实验结合、亲和力或功能证据。

## 2. 五站结果

口径：`fresh pass` 排除该 target 历史 run 中已出现的完整序列；`fresh CDR3` 再排除历史
CDR3。不同 target 的 CDR3 位点由各自 target context 定义，不能跨 target 比较绝对值。
`parent/pose` 是 candidate lineage；缺失 lineage 时回退到 metadata 的
`pose`/`design_backbone`，因此 cfl1 的三个 pose 不会被误算成 `unknown`。

| target | 角色 | candidates | evaluated | pass | fresh pass | fresh CDR3 | unique fresh CDR3 | parent/pose clusters | 最大 cluster 占比 | CDR3 Hamming 均值/中位 | full distance 均值/中位 | Stage-I 存活 | GPU-h | fresh/GPU-h |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arc-nl` | fertile 正对照 | 223 | 223 | 56 | 54 | 54 | 50 | 5 | 59.3% | 6.38 / 6 | 10.92 / 10 | 33.2% | 3.68 | 14.68 |
| `cfl1` | 姿态贫瘠 + 新 pose | 64 | 64 | 13 | 12 | 12 | 12 | 3 | 50.0% | 4.80 / 5.5 | 25.08 / 8.0 | 37.5% | 2.02 | 5.94 |
| `cep164-ntd` | fertile 泛化 | 84 | 84 | 7 | 5 | 5 | 5 | 4 | 40.0% | 4.60 / 4.5 | 9.40 / 6.5 | 42.9% | 1.94 | 2.58 |
| `rfk` | 中等难度、干净 | 66 | 66 | 4 | 3 | 3 | 3 | 2 | 66.7% | 2.67 / 3 | 8.00 / 11 | 10.6% | 1.01 | 2.96 |
| `lyz` | 阴性对照 | 20 | 19* | 0 | 0 | 0 | 0 | — | — | — | — | 0% | 0.25 | 0 |

CDR3 Hamming 按 candidate 计数，因此 campaign 内重复 CDR3 会以 0 距离计入；arc 的
唯一 CDR3 口径为 6.68。cfl1 的 fresh pass 含 114 aa 与 125 aa 两种长度，full 列使用
Levenshtein edit distance（66 对全部可比），不能用 Hamming 直接比较。cfl1 的 P3c 是
由 P2 做 rigid-body rotation 得到的直接 pose cluster；若按 lineage 归并，P2 lineage
实际占 8/12 = 66.7%，所以“3 个 cluster”不等于 3 条完全独立的发现路径。

\* lyz 的 seed 有一条 reward artifact 结果，但原 evaluation 未写回 completed；另有
9 条 pending evaluation（其中 8 条是重复请求）和 9 条 stale running tool run。它不影响
0 pass 的结论，但说明旧 campaign 的 journal 终局并不总是完整。

### 旧 loop 与新 harness 的对照

| target | loop evaluated | loop pass | loop reused pass | loop fresh | loop CDR3 Hamming | 新 evaluated | 新 fresh | 新 fresh rate | 新 CDR3 Hamming |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arc-nl` | 300 | 161 | 18 | 143 | 5.20 | 223 | 54 | 24.2% | 6.38 |
| `cfl1` | 295 | 143 | 97 | 46 | 2.72 | 64 | 12 | 18.8% | 4.80 |
| `cep164-ntd` | 271 | 150 | 97 | 53 | 4.33 | 84 | 5 | 6.0% | 4.60 |
| `rfk` | 300 | 61 | 14 | 47 | 3.35 | 66 | 3 | 4.5% | 2.67 |
| `lyz` | 23 | 0 | 0 | 0 | — | 19* | 0 | 0% | — |

这张表不能读成“新 harness 全面回归”或“全面提升”。新 campaign 的候选数小得多，
并且刻意把大量预算投入了低产假设（arc 的 pose2/repair、cfl1 的 P3、lyz 的 RF pose）。
它要说的是两件事：

1. **旧 loop 的 headline pass 有大量历史复测，不是新增设计。**
2. **新 harness 在 cfl1 找到了历史两个姿态之外的第三个 AF3-stable pose（P3c），
   但同一 pose 内的序列多样性仍然很窄。**

## 3. 各站发生了什么

### arc-nl：主路线仍然有效，但多样性只改善了一部分

- 主 full-CDR T=0.2 路线 `32/64 = 50.0%`，与 loop-v1r2 主分支 47.7%、lab-002 的
  47.5% 同一量级。
- CDR3-only T=0.5 路线降到 19/64，但 19 条 CDR3 全部唯一，Hamming 均值 7.59；这是
  “保留 Stage-I 与提高 CDR3 新颖度”的明确权衡。
- 历史第二姿态父代本身 15/15，但后代只有 1/64 通过，说明该姿态是序列特异的稀有解，
  不能把“找到 pose”误读成“找到可迁移 basin”。
- 28 个单点疏水修补只有 2 个通过；19/26 失败重新跌回 Stage-I。near-miss 在局部失败轴
  上有效，但不能作为默认搜索策略。

### cfl1：本轮最有价值的新科学结果

- seed pose Stage-I fail；历史 15/15 对照精确复现，评分链稳定。
- P1（B12-like）和 P2（125-aa long CDR3）都能通过 CDR3-only 重采样产生 fresh pass，
  但 P2 的 6 条 pass CDR3 互为近邻，组内 Hamming 均值约 2.27。
- 真正的结构新增是 P3c：相对 P2 的 binder Cα RMSD 3.41 Å，P3c 上 `LLTSEAV` 和
  `LLKKEAM` 两条独立 CDR3 均 15/15；同批 P3a（5.22 Å）0/4，说明不是任意刚性旋转都
  能形成可用 basin。
- P3c 只有 2/11，且 `LLKSDAV` 以 sc_rmsd 7.20 卡在门外；这是一个真实但狭窄的新 basin。

这证明 agent 在读到“历史只有两个 pose、P2 内部序列过近”后，确实能提出并执行新的
pose 假设；这也是旧 loop 的程序化 `resample_pose_cdr3` 不会主动做的事。

### cep164-ntd：高温度全 CDR 采样破坏 Stage-I，低温 CDR3 更稳

- batch 1 高温度全 CDR 只有 1/32 pass，26/32 Stage-I 短路。
- batch 2 保守 CDR3 重采样 2/32 pass，16/32 Stage-I；通过后主要卡在
  interface/surface hydrophobicity 的窄边界。
- batch 3 进一步显示 parent-specific：`66cc` parent 2/10，`6f42` parent 0/8。
- 最终 5 个 fresh pass 来自 4 个 direct parent，但 CDR3 距离仍只有 4.60；agent 自己
  得出“停止在同一 basin 做近重复编辑”的结论。

### rfk：CDR3 motif 强约束，near-miss 只能局部救回

- 历史 239 条 loop-v1r2 失败全部是 Stage-I，说明 RFK 的主要问题是 interface
  confidence，而不是几何细节。
- 32 条 novel CDR3 变体只有 0 个 pass，31 个 Stage-I 短路；1 个 `b1-14` 以
  surface_hydrophobicity 0.43 差一规则。
- 随后的 near-miss repair 得到 3 个 fresh pass，但 CDR3 Hamming 均值 2.67，最大
  parent family 占 66.7%。这是“局部修复有效但窗口极窄”的证据，不是多样性成功。

### lyz：阴性对照成立，agent 也没有假装成功

- r9 局部序列重采样 8/8 Stage-I 崩溃；fresh RFantibody pose 10/10 仍然 ipSAE 0，
  AF3 预测姿态只有 2/10 保持 on-patch proxy。
- 20 个候选全部 Stage-I 短路，0 pass。
- 这站的价值是证明 harness 不会把“生成新结构”自动当成“通过”；agent 明确停止了
  两条已证伪的路线，而不是继续用近重复序列刷分。

## 4. 对 harness 设计的直接含义

### 4.1 不是 reward 阈值问题，而是目标函数需要拆开

固定 15 规则 gate 不必为了多样性放宽。应该把评价拆成三层：

1. **硬门**：固定 reward 的 15/15 pass，不能改阈值。
2. **新增性**：exact-sequence fresh、CDR3 fresh。
3. **独立性**：不同 parent/pose cluster 的覆盖；同一 cluster 的 CDR3 距离另算。

只报 `pass` 会把“同一 basin 的 30 个近邻”和“3 个真正独立 basin”混为一谈。旧 loop
的 `reproduce` 设计进一步放大了这个问题：它把已知 pass 重新算入 headline。

### 4.2 near-miss 是工具，不是默认策略

本轮证据非常一致：

- arc：Stage-I 全过的 7 条 near-miss 中，单点疏水化只救回 2 条；
- rfk：先做 CDR3 多样化几乎全 Stage-I，再做局部 repair 才有 3 条；
- cep：局部疏水化会重新跌回 Stage-I；
- cfl1：P1 near-miss 的疏水修补产生 2/8，且 hydrophobicity 非可加。

所以 near-miss 应该保留为 agent 在“Stage-I 已成立、失败集中在单一局部规则”时调用的
算子。程序不该禁止它，也不该默认调用它。

### 4.3 记忆：先把证据做得可查，再谈向量库

本轮 agent 不需要读完整历史，只需要 `experiment show`、父代/candidate 路径、历史
failure profile 和 reward artifact 就完成了路线选择。现在最缺的不是 embedding，而是
从 journal 自动生成：

- 每 target 的 pass basin map（parent/pose cluster、CDR3 组内距离）；
- 每 experiment 的 Stage-I/几何失败画像；
- 历史重复、历史 pass、fresh 判定的可复核索引。

这些都可以是 `journal` 的只读 projection，不应成为第二事实源。等真实查询变慢或
cross-campaign 语义检索成为瓶颈，再加 SQLite/embedding 索引。

## 5. 这次暴露的工程问题

1. **evaluation 重试不幂等**：旧实现每次都新建 request。cfl1 留下 2 条 stale
   requested（另有一次正常 retry，共 3 条额外记录）；lyz 留下 9 条 pending（其中 8 条
   是重复请求）和 9 条 stale running tool run；其中一个 seed 的 reward artifact 已完成
   但 evaluation 未写回。已在本轮后修复：`evaluation run` 默认复用同一
   experiment/candidate/protocol 的 completed 或 requested 记录，显式
   `--reevaluate` 才新建重测。
2. **journal 终局不完整不等于科学结果不完整**：lyz 的 seed 有完整 reward artifact，
   但原请求没有 completed。报告必须把“journal 可审计终局”和“artifact 实际评分”分开说。
3. **reward shard 能并发，但 wall time 仍被 CPU/生成阶段拉长**：cfl1 实际 reward
   subprocess 合计 2.02 GPU-h，campaign wall clock 约 2.0 h；GPU 小时远小于
   5 站并行窗口的名义上限。不能把 shard 数当成实际饱和利用率。

## 6. 建议的下一轮

不增加 bandit、三臂或自动策略；继续让 Codex 做科学判断，但把目标写成可检验的 portfolio：

1. **arc-nl**：CDR3-only T=0.3–0.35，预先要求 pass rate ≥40% 且 fresh CDR3 Hamming
   中位数 ≥5；否则判定“高通过率仍来自窄盆地”。
2. **cfl1**：只测试 P2/P3c 之外的刚性旋转轴或 de novo backbone；不再对 P3c 做
   近重复 CDR3。记录新 pose 的 AF3 pose-return 率和独立 CDR3 数。
3. **cep164-ntd**：把 interface_hydrophobicity 与 surface_hydrophobicity 的 trade-off
   作为显式双目标，换 parent lineage；不再追加同一 `66cc` basin。
4. **rfk**：停止 CDR3-only 多样化，转 pose/epitope 假设；当前 QVTAA…GFAYK motif
   已被证明强约束。
5. **lyz**：若没有新的 interface-confidence 机制假设，暂停；阴性结果已经足够。

建议每个 campaign 的最终表固定包含：registered/evaluated/pass/fresh/fresh CDR3、
parent/pose clusters、最大 cluster 占比、CDR3 与完整序列 Hamming、Stage-I 存活、
逐规则失败、reward GPU-h 和重复 evaluation 数。这样“通过率”才不会被历史复测和局部
近邻污染。

## 7. 证据与复现

主要 campaign：

- `runs/20261022-arc-nl-vhh-lab-003`
- `runs/20261022-rfk-vhh-lab-001`
- `runs/20261022-cfl1-vhh-lab-001`
- `runs/20261022-cep164-ntd-vhh-lab-001`
- `runs/20261022-lyz-vhh-lab-001`

统一审计：

```bash
PYTHONPATH=src python3 tasks/tools/lab_campaign_audit.py \
  --root runs/20261022-arc-nl-vhh-lab-003 \
  --root runs/20261022-rfk-vhh-lab-001 \
  --root runs/20261022-cfl1-vhh-lab-001 \
  --root runs/20261022-cep164-ntd-vhh-lab-001 \
  --root runs/20261022-lyz-vhh-lab-001
```

测试：`PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests`
当前 **106 项全过**。旧 loop 的 reused/fresh/operator 数字来自
`runs/archive/20261022-pre-lab/20261020-*-vhh-loop-v1r2-001/workers/loop/pool.jsonl` 的 `proposed`/`scored`
事件配对，不修改旧 run。

