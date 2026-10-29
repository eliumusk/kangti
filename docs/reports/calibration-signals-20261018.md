# 独立结合信号筛查（2026-10-18）

目的：在 AF3 结构置信度之外，测试本地可用的独立信号能否把留出集 AUC 推到
≥0.8、或把 top-N precision 推到 ≥2x 阴性通过率（留出集 60.8%）。验收口径与
`calibration/v3-acceptance-20261018.md` 相同。**结论：没有信号达到门槛。**

## 数据与口径

- 留出集：IL-7RA / Insulin / PDGFR，40 条设计（17 正 / 23 负），未参与任何拟合。
- 标签：Adaptyv BLI/SPR 的 bind/no-bind。
- AF3 基线：`no_binder_msa`，ipSAE pooled AUC 0.588（0.396–0.775）。
- 所有集成分数都在**靶点内**做 z-score 后相加，避免靶点间尺度差异。

## 信号 1：Chai-1 独立结构预测

用本地 `chai-lab`（germinal env）跑 target-MSA-only、1 个 diffusion sample、
seed 20260929；40/40 成功。输出：
`runs/archive/studies/chai1-adaptyv-20261018/heldout-target-msa/`。

| 指标 | pooled AUC | 95% CI |
|---|---:|---|
| Chai aggregate score | 0.522 | 0.333–0.708 |
| Chai pTM | 0.509 | 0.315–0.702 |
| Chai ipTM | 0.519 | 0.333–0.705 |
| Chai pair ipTM | 0.517 | 0.327–0.706 |
| AF3 ipSAE（基线） | 0.588 | 0.396–0.775 |
| AF3 ipSAE + Chai ipTM | **0.639** | 0.451–0.811 |

集成后逐靶点 AUC：IL-7RA 0.714、Insulin 0.545、PDGFR 0.750。top-25% precision：
AF3 5/11（45.5%）、Chai 6/11（54.5%）、集成 6/11（54.5%）。top-10：AF3 13/30
（43.3%）、Chai 14/30（46.7%）、集成 14/30（46.7%）。

**Chai-1 单独接近随机；集成只带来小幅提升，仍低于 V2 硬门的 56.3%。**

## 信号 2：Rosetta 界面结合能

对 AF3 预测姿态按 pinned 协议 FastRelax，再用 InterfaceAnalyzer 取 `dG`、
`dG/dSASA`、`crossterm_interface_energy`、`hbond_E_fraction` 等。40/40 成功。
输出：`runs/archive/studies/rosetta-dg-20261018/heldout/`。

| 指标（方向） | pooled AUC | 95% CI | IL-7RA | Insulin | PDGFR |
|---|---:|---|---:|---:|---:|
| dG（越低越好） | 0.634 | 0.445–0.803 | 0.357 | 0.636 | 0.667 |
| dG/dSASA（越低越好） | 0.616 | 0.434–0.794 | 0.357 | 0.591 | 0.750 |
| crossterm interface energy | 0.616 | 0.433–0.790 | 0.375 | 0.636 | 0.625 |
| shape complementarity | 0.609 | 0.427–0.794 | 0.696 | 0.455 | 0.750 |
| hbond energy fraction | 0.478 | 0.290–0.657 | 0.286 | 0.636 | 0.417 |

在 PDL1/PMVK 的 16 条几何对照上，dG 的 AUC 是 0.703；换到未参与拟合的 IL-7RA
后跌到 0.357。**这是典型的靶点特异过拟合，不是可迁移的结合信号。**

## 集成结果

| 组合 | pooled AUC | top-25% precision |
|---|---:|---:|
| AF3 ipSAE | 0.588 | 5/11（45.5%） |
| AF3 + dG | 0.601 | 5/11（45.5%） |
| AF3 + Chai + dG | 0.601 | 6/11（54.5%） |
| AF3 + Chai + dG + shape | 0.616 | 6/11（54.5%） |
| V2 硬门（留出 3 靶点参照） | — | 9/16（56.3%） |

**没有任何组合达到 AUC≥0.8；最高 top-25% precision 54.5%，也低于预注册的
2x 阴性通过率 60.8%，且低于 V2 硬门的 56.3%。**

## 信号 3：AVIDa-hIL6 序列先验（唯一有正向苗头的信号）

AVIDa-hIL6 是固定抗原 hIL6 的 57 万条 VHH bind/no-bind 数据。去重后 38,599 条
唯一序列（4,001 正 / 34,598 负）；用 80/20 序列哈希切分训练一个 3-mer 朴素贝叶斯
（无结构、无 GPU）。输出：`runs/archive/studies/sequence-prior-20261018/`。

在 hIL6 自己的留出 split 上：**AUC 0.951，top-5% precision 92.9%**。这说明
“标签足够时，纯序列信号可以很强”，瓶颈不是模型类别。

迁移到 Adaptyv 后：

| 口径 | pooled AUC | top-25% precision |
|---|---:|---:|
| 全部 187 条（含 4 个无正对照靶点） | 0.720 | 24% |
| 5 个可校准靶点（69 条，31 正） | 0.579 | 55.6% |
| 5 靶点：序列先验 + AF3 ipSAE | **0.655** | **61.1%**（11/18） |
| 5 靶点：V2 硬门（同集合参照） | 0.549 | 52.9%（9/17，recall 29.0%） |

逐靶点 AUC 差异极大：Insulin 0.818、PDGFR 0.875、PDL1 0.648、IL-7RA 0.554、
PMVK 0.375。**0.720 的 pooled AUC 主要来自靶点间分数偏移，不是通用结合判别力。**
集成后的 0.655 是目前最好的跨靶点结果，但仍低于 0.8。按同一 5 靶点集合比较：
V2 硬门 precision 52.9%（9/17，recall 29.0%），序列+AF3 top-25% 61.1%
（11/18，recall 35.5%）——precision 和 recall 都略有改善，但不是突破，18 条
样本的 CI 很宽。留出 3 靶点上则是 V2 56.3%（9/16，recall 52.9%）对
序列+AF3 60.0%（6/10，recall 35.3%）：precision 略升、recall 下降。

表达分层检查：在 medium+high 表达组内，序列先验对 binding 的 AUC 仍有 0.721；
序列分数本身并不预测 high expression（AUC 0.297）。因此它不是单纯的“表达代理”，
但仍不能排除它学到的是 VHH 序列自然度/developability 的一部分。high 表达组只有
1 个正例，这项对照证据有限。

### 这说明什么

- 序列信号**存在**，但它是靶点特异的；hIL6 上学到的 CDR 基序不会自动迁移到 PMVK。
- 想要稳定的序列模型，每个目标靶点需要的是 **10³–10⁴ 级标签**，不是 4–8 条。
  hIL6 有 30,961 条训练样本；我们的可校准靶点最多 8 条正对照。
- 因此“再加一个序列工具”本身不是解；**加数据**或**训练多靶点蛋白-蛋白结合模型**
  才是解。

## 裁决

1. **不把 Chai-1 或 Rosetta dG 接进 reward 硬门。** 它们既没有达到 AUC≥0.8，
   也没有在留出集上改善 top-N；接进去只会增加算力与过拟合面。
2. **序列先验只作为“有标签靶点”的排序特征。** 它在 hIL6 内部 AUC 0.951，但跨到
   5 个可校准靶点只有 0.579（与 AF3 集成 0.655）；没有 10³ 级靶点标签时不能当
   通用结合模型，更不能当硬门。
3. **可以作为诊断字段记录**（Chai-1、dG、shape、序列先验），但不得用于对外宣称
   “结合通过率”。
4. **当前本地信号的最佳跨靶点 AUC 约 0.655。** 距离准出线 0.8 还差一个信号类别，
   不是再调阈值能补上的。

## 对 reward / harness 的含义

reward 第一优先级是对的，但“reward 里加什么”已经被这批数据约束住了：

- 现有结构/物理信号只能做**完整性过滤 + 靶点内排序**，不能做跨靶点结合判定。
- 想让 reward 真正指导抗体合成，必须引入**蛋白-蛋白结合/亲和力**信号，或每个靶点
  ≥10 正/≥10 负的湿实验标签；Chai-1、Rosetta dG、binder MSA 都不是这个信号。
- harness 侧应把“生成什么工具”围绕可验证目标拆开：结构生成/重设计、表位约束、
  developability、多样性；结合命中率只能由湿实验 top-N 闭环验证。

## 复现

- Chai-1 结果：`runs/archive/studies/chai1-adaptyv-20261018/heldout-target-msa/`
- Rosetta dG：`runs/archive/studies/rosetta-dg-20261018/heldout/`
- 留出集 AF3：`runs/archive/studies/adaptyv-stage1-20261018-heldout/analysis-both.md`
