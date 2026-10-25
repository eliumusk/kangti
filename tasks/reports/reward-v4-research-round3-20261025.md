# Reward V4 校准 · Round 3 报告（2026-10-25）：协议 A/B

## 实验设计

在 33 个真实 VHH-抗原复合物面板（SAbDab Kd 注释）上，AF3 输入协议三臂对比：

| 臂 | target MSA | binder MSA | diffusion samples |
|---|---|---|---|
| v2（生产协议） | ✓ | ✗ | 2 |
| binder_msa | ✓ | ✓ | 2 |
| samples8 | ✓ | ✗ | 8 |

其余全部钉死（seeds、recycles、buckets、权重 commit、ipSAE 计算）。33 × 3 全部跑完。

## 结果

### 置信度提升（真实复合物召回）

| 指标 | v2 | binder_msa | samples8 |
|---|---|---|---|
| ipTM 中位 | 0.150 | **0.640** | 0.170 |
| ipTM ≥0.75 | 2/33 (6%) | **16/33 (48%)** | 2/33 |
| ipSAE 中位 | 0.000 | **0.209** | 0.000 |
| ipSAE ≥0.6 | 1/33 | **15/33** | 1/33 |
| pDockQ2 ≥0.23 | 2/33 | **16/33** | 2/33 |
| ipTM+ipSAE 双过门 | — | 15/33 | — |

**binder MSA 把真实 binder 召回从 6% 拉到 48%（8 倍）**。samples8 完全无效
（ipTM 中位 0.15→0.17）——瓶颈不是 diffusion 采样方差，是输入信息量。

### 但 Kd 排序能力不变

三臂 ipTM×log10Kd 相关性全部 r≈0.06-0.10；binder_msa 过门组 vs 未过组的
Kd 分布无差异（Kd<100nM 占比 75% vs 88%，甚至略反向）。**AF3 置信度是
"界面存在检测器"，不是亲和力排序器**——这与文献一致（Overath：精度跨靶点
差异大；ipTM 高分不保证亲和）。

### 提升机制观察

Top 提升例的 binder MSA 都很深（7.7k-10.5k 行 UniRef）——真实免疫库来源的
纳米抗体有丰富的同源序列，AF3 借助进化谱稳定了 binder 折叠与对接承诺。

## 与 Adaptyv 校准的张力（关键设计输入）

Adaptyv 湿实验（设计候选面板）：binder MSA 使灵敏度 5%→33.3%，但特异度
97.7%→67.8%（假阳性变多）。本面板（真实复合物）：召回 6%→48%。
两者合起来的 V4 设计结论：

1. **不是"全局面切换 binder MSA"**，而是**分模式**：
   - seed/origin 评估 + 已知骨架候选：binder MSA 模式（恢复真实界面认知）
   - de novo 设计候选：无 binder MSA（保特异度），或 binder MSA + 靶点锚定阈值
2. 门的两层语义显式化：**置信层回答"AF3 是否看见界面"，不是"结合强弱"**。
   亲和排序交给下游（Rosetta 界面能 + 湿实验）。
3. V4 的置信阈值在两种 MSA 模式下分别锚定（同一靶点允许两套锚定卡）。

## 产出物

- `calibration/affinity-panel/*/arm-{binder_msa,samples8}/result.json`（33×2 全量）
- `affinity-metrics.csv`（v2 基线）
- runner 新增 `ab` 阶段（429 退避、样本数校验修复）

## 下一步（Round 4）

1. decoy 零分布（65 靶点库）→ per-target 几何类锚定
2. V4 实现骨架：双 MSA 模式 + 锚定卡读取 + advisory 层
3. 963 条 batch 历史在 V4 下重判对比
