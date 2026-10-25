# Reward V4 校准 · Round 2 报告（2026-10-25）

## 做了什么

1. **数据资产**：SAbDab 摘要（20,700 条）解析出 437 个有实测 Kd 的蛋白抗原复合物
   （Kd 跨 8.6 个数量级）；与 RCSB 纳米抗体检索交叉，得到 **44 个 VHH-抗原复合物
   亲和力面板**（重链单域 = 与我们的协议完全同口径）。结构全部下载。
2. **面板制备管线**（`tasks/tools/affinity_panel_reward.py`，已入库 `850aa3c`）：
   链重标 A/B + 重编号、接触距离推导 hotspots、钉版 numbering CLI、ColabFold
   MSA（host 路径）、合成 target spec —— 全部复用仓库现有基础设施。
   33/44 备齐；11 个截短晶体结构被 ANARCI 拒绝（诚实跳过并记录原因）。
3. **33 个真实复合物跑完整真实 reward 协议**（fresh AF3 + Rosetta，8 GPU 并行，
   与评分完全同口径：钉死 af3_seeds/2 samples/best-of）。
4. **交叉验证**：面板 5ip4（dcx 种子）ipTM 0.20 vs 50-batch 独立评估 0.24 ——
   一致，面板制备无偏差。

## 核心发现（本 round 的主要产出）

### 发现 A：真实复合物的 AF3 置信度系统性塌在地板上

| 指标 | 33 个真实复合物 | V2 门槛 |
|---|---|---|
| ipTM | 中位 **0.15**，p75 0.23，max 0.81 | ≥0.75 |
| ipSAE | 中位 **0.0** | ≥0.6 |
| pDockQ2 | 中位 **0.01** | ≥0.23 |
| 通过 V2 Stage-I | **2/33** | — |

**31/33 的真实结合抗体被我们的门拒绝**。最强结合物（Kd 30-80 pM）ipTM 只有
0.12-0.26。这不是阈值问题——是协议的置信度量在真实 VHH 界面上的**系统性失效**
（floor effect），与 calibration README 里 n=8 的观察一致，现在 n=33 确认。

### 发现 B：指标-Kd 相关性在地板区无信息

全面板：|pearson| < 0.2（floor effect，非"无关"的证据）。
非地板子集（ipTM≥0.25，n=8）：pearson +0.49——**方向正确但样本太小**，
且包含两个高 ipTM 低亲和的反例（0.81→Kd 1.3µM、0.75→0.16nM——前者是
明显反例）。ipTM 在 AF3 "看得见"界面的子集里有弱排序信号，但远不足以
单独当 gate。

### 发现 C：那 14 个 batch pass 到底是什么？

综合 Adaptyv 校准（specificity 97.7%）与本面板：我们的门不是在"认证 binder"，
而是在高精度筛选"**AF3 可自信预测的界面**"。真实 binder 的召回率 ~6%（2/33）；
但通过者大概率真是 binder（specificity 97.7% + AF3 自信与真实结合在非地板区
正相关）。**当前协议 = 高精度、极低召回的筛选器**。
"本来该过的被错杀"在种子层面得到定量确认：31/33。

## 对 V4 设计的影响（优先级重排）

1. **协议升级 > 阈值调整**。ipTM≥0.75 vs 真实中位 0.15 的差距不是 per-target
   margin 能补的（margin 得 0.6，零分布就失去意义）。V4 必须先回答：
   协议变体（binder MSA / 模板条件 AF3 / 更多 diffusion samples）能否把真实
   复合物的置信度拉起来（召回），同时保持判别力？
   —— 这正是 calibration README 里预注册的"Stage I 失败的 seed 做
   template/binder-MSA 协议 A/B"方向，本面板给了它 33 个现成测试用例。
2. **锚定层的适用域**：per-target 阈值只对"AF3 看得见"的靶点类有效
   （iphob/几何类的 per-target 锚定仍然成立——那些规则不在地板上）。
3. **多信号联合**：单一 AF3 置信度不够 → 联合 ipSAE+ipTM+pDockQ2+几何+
   Chai 正交意见的加权层（V4 L_confidence 的形态依据）。
4. **验证金标准**：33 面板 + Kd 成为一切协议变体的回归测试集
   （`calibration/affinity-panel/affinity-metrics.csv`）。

## Round 3 计划

1. **协议 A/B on 33 面板**：binder-MSA 变体（Adaptyv 实验做过 8 靶点，
   本面板扩展到 VHH 33 例）→ 真实复合物 ipTM/ipSAE 拉升幅度 + Kd 排序保持
2. **decoy 零分布**（65 靶点库已就位）与种子锚点一起定 per-target 几何类阈值
3. 实现锚定版 V4 骨架 + 963 条历史重判对比

## 失败记录（如实）

- Zenodo SAbDab2 ML 大包（889MB）三次下载失败（连接重置）——改用
  SAbDab 摘要 + RCSB 直下，等效达成
- SKEMPI 下载页要登录——暂不需要（VHH 面板已覆盖第一性原理需求）
- 首轮 reward 全 FAILED：合成 spec 缺 reward_version、绝对路径违反
  协议约束、ColabFold tar 的 NUL 分隔符——三个 bug 逐一定位修复
  （每个都有 journal 证据，过程保留在 git 历史）
