Both sub-agents are in terminal states (route A `completed`, route B `errored`). Writing the final summary.

**结果：CFH 靶点首次产出 15/15 候选 —— 3 条（2 条不同序列），另有 65 条 14/15**

两个原生子智能体并行跑完两条路线，共 449 条候选进入本 run 口径的 `reward`（fresh AF3 + PyRosetta + 15 规则）。

**两条路线与真实结果**
- 路线 A（姿态锚定生成式，`workers/route-a-pose-anchored/`）：BoltzGen seed-scaffold 8 个臂 + RFantibody → ProteinMPNN → RF2 姿态重采样，317 条记录。**产出全部 3 条 15/15**。
- 路线 B（保守优化，`workers/route-b-conservative/`）：母本单点扫描 + 历史复用，把 13/15 顶到 14/15，交出 `interface_hydrophobicity` 的两个独立化学解。

**3 条 15/15（工具自身 `reward-report.json` 判定 `status=pass`、`failed_rules=[]`、`pass_rate=1.0`）**
- `k95wC-seed_57`：`sc_rmsd 5.52`、ipTM 0.85、ipsae 0.7110、hyd 50.00 —— `workers/route-a-pose-anchored/reward-k95wC-s57/`
- `k95wA-seed_8`：`sc_rmsd 5.60`（同序列、另一 RF2 姿态）—— `workers/route-a-pose-anchored/reward-k95wA-s8/`
- `c32kA-seed_311`：**不同序列**，`sc_rmsd 5.59`、ipTM 0.88、ipsae 0.7743、PAE 4.977、pdockq2 0.8032、hyd 52.63，全程最强 —— `workers/route-a-pose-anchored/reward-c32kA-s311/`

我独立核对了三份提交结构：单 model、链序 `A,B`、A 链 127 aa 与抗原逐字一致、B 链 123 aa 与候选 `sequence` 逐字一致，结构落盘时间早于对应评分（非 AF3 回填）。结构在 `workers/route-a-pose-anchored/candidates-validate/`。

**关键机制（本 run 最有价值的发现）**
- `sc_rmsd` 是**唯一读取"设计姿态"的规则**，其余 14 项全是序列的函数（同序列两条候选 14 项逐位相同）。它衡量"生成模型把 binder 放到哪个姿态"与"AF3 认哪个姿态"的差距。
- 由此，`sc_rmsd` 从 panel2 母本的 15.49 → 8.18 → 7.94 → **5.52**，靠的不是侧链化学，而是 **RF2 seed 重采样（姿态搜索）+ 序列扰动**（位点 32/95/104/106/112）。路线 B 已证明在旧母本骨架上做单点无法改变它（三个单点全在 15.5–16.5）。
- 路线 B 正面解掉了 `interface_hydrophobicity`：`s0d10_E112L` 42.86→**57.89**、`s0d10_T59W`→**45.00**，两个独立化学解（本次口径重跑，`workers/route-b-conservative/reward-b1`）。
- **否定性发现**：BoltzGen seed-scaffold 姿态锚定在 CFH 上继承的是种子晶体姿态的坏姿态（47 条独立证据 ipTM 稳定 0.09–0.19，与晶体种子自身 ipTM 0.12 一致），CDR 重设计改不了姿态分布。

**未通过指标与如实保留的失败**
- 65 条唯一 14/15 全部只差 `sc_rmsd`（最好 `t32kC-C_32K_106L_best-s104` 6.02，仅差 0.02 Å）；`d4v_T32K` 6.64 是真实记录（在 `workers/route-b-conservative/reward-d4v-p1/`，路线 A 因只查自己目录而主动撤回了这个数字——该撤回是诚实的）。
- 317 条中 259 条未到几何阶段，在 Stage I 被短路（未评 ≠ 阴性）；含 73× AF3 failed、7× AF3 cancelled、2× numbering failed。
- AF3 流开满 ~8 条会被 `SIGKILL`（rc -9）；降到 4 条正常。
- **路线 B 子会话在收尾阶段因 API 错误 terminate**（`reasoning_text` 传回失败），其 `result.md` 冻结在 15:20Z，**早于路线 A 的 15/15 突破**，所以它写的"15/15 过不去"已被本次结果推翻；它的机制分析仍成立并已保留。这不是模型自主放弃。

**下一步建议**
1. 最高优先级：以 `c32kA-seed_311`（ipTM 0.88）为新高置信母本，继续 RF2 seed 重采样扩量——`sc_rmsd` 分布下尾已被证明可达 5.5，规模上去能稳定刷出 15/15。
2. 用 14/15 池（`t32kC-C_32K_106L_best-s104` 6.02 等）做尾巴收割，成本极低。
3. 补评路线 B 因提前终止而未纳入的 14/15 记录，并把两条 worker 的 `result.md` 交叉链接。
4. 后续 CFH run 先做一次"种子姿态自身 AF3 ipTM"体检再决定是否姿态锚定（这条检查能省掉整条 seed-scaffold 臂）。
5. 全部数字都是模型结构筛选证据，**不是实验结合证据**；未测候选既非阳性也非阴性。

**产物索引**：`workers/route-a-pose-anchored/result.md`（定稿）、`handoff.md`、`result-tables.md`（317 条逐候选表）、`reward_tally.json`；`workers/route-b-conservative/result.md` 及 `result-round1..3.md`。