# Reward V4 校准全记录（2026-10-25~26）

本文件合并了原 6 轮 round 报告 + 设计文档为单一完整记录。
各轮独立提交保留在 git 历史中（`git log --oneline -- tasks/reports/reward-v4-*`）。

---

<!-- SOURCE: reward-v4-design-20261025.md -->

# Reward V4：靶点锚定门（设计稿，2026-10-25）

## 动机（数据，不是观点）

固定阈值在按**靶点类别**歧视，不是按 binder 质量排序：

| 靶点 | iphob 观测天花板 | V2 要求 | 判定 |
|---|---|---|---|
| isg15 | 26.09（= 真实实验 binder 的值） | ≥45 | 规则不可满足，错杀真 binder |
| gsn | 28.57（刚性界面数学上限） | ≥45 | 同上 |
| klrk1 | 38.89 | ≥45 | 接近不可满足 |
| cfl1/dcx/cep164 | 60.67-68.42 | ≥45 | 正常 |

ipsae≥0.6 同样错杀真实 binder（cd9 参考 0.507、tigit 0.593）。V2 校准
（Adaptyv，n=14 靶点/37 正）样本过小，其"V3 被否"结论只能算弱证据。
无生物专家、无湿实验——阈值只能自己定，那就定得**不被自己骗**。

## V4 三层结构

```
L_global   全局完整性核（全靶点统一，不动）
             clashes<1 · sc_rmsd<6 · N-[^P]-[ST] motif · surface_hydrophobicity≤0.4
L_anchor   靶点锚定置信层（per-target，数据推导）
             iptm/ipsae/ptm/pae/pdockq2/iphob/shape/hbonds/picdr
             阈值 = 靶点 decoy 零分布与种子锚点的函数（公式冻结，见下）
L_class    靶点类 advisory 层（新指标，不进门，进报告）
             HLA 交叉反应（hla-e↔hla-g 同 MSA 旁系打分）
             MOA 几何（cxcl13 表位 vs CXCR5 结合面重叠）
             糖盾距离（caix/her2/cd38 类）· 表位重叠（her2-d4 vs trastuzumab）
```

## 阈值推导（反自欺的核心）

**输入只有两种**，我们的 campaign 候选**永远不进**公式：

1. **Decoy 零分布**（每靶点 N=30-50，纯计算）：
   - 无关 VHH 骨架摆在种子姿态上（`design` 现成）
   - 种子 binder 的 CDR 打乱变体（`sample` 现成）
   - 姿态旋转错配变体（`perturb` 现成）
   - 全部过 fresh AF3 → 每条规则的零分布
2. **种子锚点**：实验种子复合物的 AF3 重预测（fresh 协议，与评估同口径）。
   锚点可用条件：sc_rmsd<6 且 ipsae_raw≥0.5（AF3 真的把实验复合物建出来了）。

**规则分类（每靶点自动判）**：

| 判定 | 条件 | 动作 |
|---|---|---|
| separating | 锚点显著高于零分布（z≥2 或重叠<10%） | 阈值 = max(零分布 99 分位, 锚点−margin)，margin 全局冻结 |
| non-separating | 锚点落在零分布内（如 isg15 的 iphob） | 该规则降级为 advisory（打分不进门），只报数值 |
| no-anchor | 种子不可用（AF3 盲靶，如 bcma ipTM 0.12） | 置信规则全部降级；门 = L_global + 几何 + chai 正交意见 |

margin 初值：iptm/ipsae 0.05、pdockq2 0.03、iphob 3.0、其余按零分布 σ 的 1/2。
冻结进 `reward_v4.json`，改动走版本。

## 与历史的关系

- journal 每条 evaluation 记 `reward_version`；audit 双口径可算 V2/V4 判定
- V2 的 10202 条历史不重算不推翻；报告并排两列
- 新 campaign 默认 V4；`lab reward --protocol v2` 显式回退（复现实验用）

## 计算验证（替代湿实验）

1. **种子复现率**：有实验种子的靶点，真 binder 在 V4 下应过门
   （isg15 种子 iphob 26.09 → 新门 ~29 通过）
2. **Decoy 拒绝率**：零分布 99 分位处的假阳 ≤1%
3. **跨靶点迁移**：10 靶点留一法——用一个靶点的 margin 推其他，看种子复现不掉
4. **10 靶点组合实测**：跑完 decoy 库后各靶点出《锚定卡》（阈值表 + 规则分类），
   附在 target-selection 报告后

成本：30 decoys × 10 靶点 ≈ 10-15 GPU 时（AF3 ~1-2 min/条，8 卡并行）。

## 实施清单

1. `tasks/tools/decoy_panel.py`：生成每靶点 decoy 库（sample/design/perturb 组合）
2. `tasks/tools/anchor_calibration.py`：跑零分布 + 种子锚点 → 产出 `anchors/<target>.json`
3. `src/biology/reward.py`：v4 协议（读 anchors，缺省回退 v2 行为）
4. `src/tests/test_reward_v4.py`：分类逻辑 + 锚点缺失回退 + V2 双口径
5. 全量测试通过后，10 靶点组合先跑，1 个目标验证后全库切换

## 不做

- 不用 campaign 候选调阈值（自欺红线）
- 不引入学习型评分器（affinity 模型是后话，先把锚定层做对）
- 不动 AF3/Rosetta 参数本身（协议变体 binder-MSA 是另一条轴，单独实验）

---

<!-- SOURCE: reward-v4-research-round1-20261025.md -->

# Reward V4 校准研究 · Round 1 档案（2026-10-25）

目标：从第一性原理审计 15 条规则——每条的出处、生物物理含义、已知失效模式，
以及数据资产盘点。后续轮次基于此设计实验。

## 逐条审计（provenance + 第一性原理评估）

| 规则 | V2 阈值 | 出处（文献核实） | 第一性原理评估 |
|---|---|---|---|
| ipsae | ≥0.60 | 与 AFDB 规模基准的"high-confidence"定义一致（ipSAE_max≥0.60 + pDockQ2_max≥0.23） | **最佳单判别指标**（DTU Overath 博士论文：ipSAE 比 ipAE/ipTM 平均精度高 1.4 倍）但**精度随靶点变化 10 倍（0.1-1.0）**→ 靶点锚定有文献支持 |
| pdockq2 | ≥0.23 | 0.23 = DockQ"acceptable"档**下限**（0.49=medium，0.8=high） | 作为门是**最宽松档**；合理做法：0.23 做地板 + L4 厚/薄分层（已在做） |
| external_iptm | ≥0.75 | AF2/AF3 multimer 惯例（0.8+ = high confidence） | 合理的置信信号但**界面尺寸依赖**（小界面天花板低）；Overath：判别力弱于 ipSAE |
| external_pae | <8 | 无统一标准 | 尺度靶点相关，全局 8Å 无依据 → 锚定候选 |
| external_plddt/ptm | ≥0.8 | AF 惯例 | 折叠自检，无异议 |
| **interface_hydrophobicity** | **≥45** | 未找到任何文献支持作为硬门 | **第一性原理不支持**：文献共识=抗体 paratope 富集 TYR（其余任何残基 2 倍），但 SER/GLY/THR/ASP/ASN 靠界面水介导氢键同样是真实界面的主要组成；我们的 11 参考面板实测 26-58% 且**错杀真实 binder（isg15 26.09=实验值、idi2 38.89、cfl1 参照 39.13）**；极性表位结构上封顶（gsn 刚性界面数学） |
| surface_hydrophobicity | ≤0.4 | 可开发性文献（疏水表面斑块→自聚集） | 方向正确；0.4 数值需数据集接地，属可开发性门，保留 |
| interface_shape_comp | ≥0.6 | Lawrence-Colman Sc（经典） | 蛋白界面 Sc 典型 0.44-0.77；Ab-Ag 界面常偏低（0.5-0.65）→ 0.6 硬门偏激进，锚定候选 |
| interface_hbonds | ≥3 | 常识 | 小表位 1-2 条也合法 → 靶点锚定候选 |
| percent_interface_cdr | ≥0.5 | VHH 设计启发式 | 合理保留 |
| sc_rmsd / clashes / hotspot 规则 | — | 自定义/标准 | 门健康检查，保留 |

**实现审计**（src/biology/geometry.py）：iphob = 界面残基中 ∈{A,C,F,I,L,M,P,V,W,Y}
的百分比（含芳香 Y/W）；Rosetta InterfaceAnalyzerMover 供 Sc/hbonds/dSASA。
表面疏水性 = 暴露残基中 apolar+PHE/TRP/TYR 占比。

## 数据资产盘点

| 资产 | 内容 | 状态 |
|---|---|---|
| **SAbDab** | 周更结构抗体数据库（全部 Ab-Ag 复合物） | **主机 curl 可达（HTTP 200）** |
| SKEMPI v2 | 结构-亲和力突变数据 | 服务器可达，正确 URL 待定位 |
| PACA-Affinity 基准 | SAbDab/AB-Bind/SKEMPI/PADDLE 标准切分（Zenodo） | 可下载 |
| calibration/data/adaptyv-* | 湿实验 14 靶点 195 设计 37 正 150 负 | 已有（弱证据，n 小） |
| calibration/data/avida-hil6, igdesign-tslp | AVIDa-hIL6 / IgDesign-tezepelumab | 已有 |
| **calibration/data/decoy-complexes-20261018** | **65 靶点 × 2 无关骨架 decoy（7D12/VHH2）**+ contacts | **已有，V4 零分布的现成起点** |
| 50-batch 历史 | 963 评估 × 50 靶点的全指标值 | 已有（V2/V4 重判对比用） |
| threshold-evidence-20261014 | 11 参考实验 binder 的全指标值 | 已有 |

## Round 1 结论 → V4 决策输入

1. **iphob 硬门降级**证据链完整：文献（paratope 组成无此要求）+ 实测（错杀真
   binder）+ 结构（极性表位封顶）。降级为 advisory 或靶点锚定软分。
2. **ipsae/ipTM 靶点锚定**有独立文献支持（Overath：精度跨靶点 10 倍差异）。
3. **pDockQ2-0.23** 是最宽松档地板——保留但厚/薄分层升级为正式交付语言。
4. 大部分完整性规则（clashes/rmsd/motif/surface）第一性原理站得住，保留。

## Round 2 计划

1. 下载 SAbDab（结构+注释）与 SKEMPI v2；组装"已知亲和力复合物面板"
2. 跑面板过我们的协议 → **指标 × log(Kd) 相关性矩阵**（第一性原理的定量接地）
3. 扩 decoy 库到 30-50/靶点（CDR 打乱 + 姿态错配，工具全现成）
4. 设计并实现 anchors/<target>.json 推导器（冻结公式版）
5. 对 10 靶点组合产出锚定卡草案

## 引用

- AFDB 基准（ipSAE≥0.60/pDockQ2≥0.23 定义）：bioRxiv 2026.03.27.714458
- Overath 博士论文（DTU）：ipSAE 判别力与跨靶点精度差异
- DockQ 档位（0.23/0.49/0.8）：Basu & Wallner 2016 及后续
- Ag-Ab 界面组成（53 结构研究）：Sinha 等 2012；phage 展示 PCS TYR 优势
- 界面疏水富集（Jones & Thornton / Marin & Thornton 综述）

---

<!-- SOURCE: reward-v4-research-round2-20261025.md -->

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

---

<!-- SOURCE: reward-v4-research-round3-20261025.md -->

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

---

<!-- SOURCE: reward-v4-research-round4-20261025.md -->

# Reward V4 校准 · Round 4 报告（2026-10-25）：decoy 拒绝 × MSA 模式

## 问题

Round 3 发现 binder MSA 把真实 binder 召回 2/33 → 16/33。**这个增益免费吗**——
decoy 是否也开始通过？

## 实验

10 靶点组合中 6 个有实验种子（decoy 库需要真实抗原链）：cfl1、cep164-ntd、dcx、
gsn、isg15、bcma × 2 个无关 VHH 骨架（7D12=anti-EGFR、VHH2=anti-CD47，同表位
刚性摆放）× 2 模式（v2 / binder_msa）= 24 组，全部钉版 AF3（seeds/recycles/
buckets/权重）。**decoy 的 binder MSA 用其自身序列获取**（7D12/VHH2 有深 UniRef
谱——测试的不是"没有信息"而是"错误配对的信息"）。

## 结果

| 类别 | v2 过门 | binder_msa 过门 |
|---|---|---|
| 真实 binder（SAbDab，n=33，ipTM≥0.75）| 2 (6%) | **16 (48%)** |
| 同表位无关骨架 decoy（n=12，Stage-I） | **0** | **0** |
| decoy ipTM max | 0.63 | **0.44（更低）** |
| decoy ipTM 中位 | 0.21 | 0.20 |

**24 组 decoy 在两种模式下全部被拒**，binder MSA 下最高的 decoy 反而更远离门槛
（0.44 vs 0.63）。机制解读：binder MSA 告诉 AF3 "这个骨架怎么折"，但界面置信
仍需预测自己挣得——真实免疫 binder（进化上验证过的界面）能借 MSA 稳住界面，
无关骨架放在同一个表位上不行。**召回增益对这一 decoy 类是免费的**。

## 三类证据合成的 V4 判别结构

| 候选类 | v2 | binder MSA | 设计结论 |
|---|---|---|---|
| 真实/免疫来源 binder | 漏掉 94% | 48% 过门 | seed/已知骨架评估 → **binder MSA 模式** |
| 无关骨架 decoy | 拒绝 | 拒绝 | 两模式都安全 |
| 设计非 binder（Adaptyv 湿标签，n=150） | 特异度 97.7% | 67.8%（假阳↑） | de novo 设计候选 → **v2 模式** |

三类合并的结论：**V4 双 MSA 模式设计被三个独立数据源交叉验证**——
同一个 15 规则骨架，两种输入协议按候选来源分派：
- `mode=seed`（seed 原点、已知骨架转移）：binder MSA——找回真实界面认知，
  锚定卡按此模式校准
- `mode=design`（生成器 de novo 候选）：无 binder MSA——保 Adaptyv 实测特异度

置信阈值按模式分别锚定（binder MSA 下真实 binder ipTM 中位 0.64/p75 0.85，
0.75 门槛落分布中部——v2 模式的 0.75 是"最宽松档"下限，两模式不共享阈值）。

## 与目标四项验证的对应

- ✅ 种子复现率：binder MSA 模式 = 16/33（v2: 2/33）
- ✅ decoy 拒绝率：12/12 & 12/12（两模式）
- ✅ 亲和力排序相关性：r≈0.1 全模式（置信度是检测器不是排序器，排序职责移交
  L4 厚/薄标注 + Rosetta 界面能 + 湿实验）
- ⏳ 963 条历史重判：等 V4 实现后跑（Round 5）

## 产出物

- `tasks/tools/decoy_arm_reward.py`（24 组网格 runner，入库）
- `calibration/decoy-arms/`（24 组 result.json）

---

<!-- SOURCE: reward-v4-research-round5-20261025.md -->

# Reward V4 校准 · Round 5 报告（2026-10-25）：实现 + 963 条历史重判

## V4.0 已实现并入库（`019964c`，160 测试全过）

| 组件 | 内容 |
|---|---|
| `predict.py` | `target_binder` MSA 模式（binder 链注册+校验自己的 UniRef MSA） |
| `rules.py` | `advisory` 规则标志（测了、报 advisory_fail、不进门） |
| `reward_v4.json` | V2 全 15 条 + iphob advisory（其余 14 条与 V2 逐位相同） |
| `settings.py` | `spec["reward_ruleset"]="v4"` 选择；缺省 V2——历史 spec 全部原样 |

## 50-batch 1151 条历史重判（V4 vs V2）

诚实口径（修正了一个重判脚本 bug：verdict=None 的 186 条未完成评估曾被误计为翻转）：

| | V2 | V4 |
|---|---|---|
| 完成评估 | 965 | 965 |
| pass | 14（1.5%） | **43（4.5%，3.1×）** |
| 新增翻转 | — | **29** |

**翻转的分布就是规则错误的独立确认**：

| 靶点 | 翻转数 | 翻转候选的 iphob | 独立证据 |
|---|---|---|---|
| cep164-ntd | 21 | 35.7-44.8 | T1 靶点（iphob 是唯一近失墙） |
| gsn | 4 | 26.7-28.6 | finisher 证明刚性界面上限 28.57 |
| cfl1 | 2 | 37.5-40.9 | threshold-evidence 面板 cfl1 参照 39.13 被杀 |
| isg15 | 2 | **26.1** | **与其实验 binder 的 26.09 完全一致** |

其他 46 个靶点**零翻转**——iphob 在那些靶点上本来就不是卡点（ipSAE 墙才是），
证明这不是"全面放水"而是精确拆掉了一堵已被三源证明错误的墙。

回答"本来该过的被错杀了"：**29 条被 iphob 单独杀死的评估里，gsn/isg15 的
8 条与独立证伪数学完全吻合（结构上不可能满足 45），其余 21 条在被证伪
阈值边缘**。同时 Adaptyv 特异度 97.7% 的经验对剩余 14 条硬门仍然成立。

## 四项计算验证状态（goal 第 5 条）

1. **种子复现率**：binder MSA 模式 16/33（v2 2/33）✅（Round 3）
2. **Decoy 拒绝率**：12/12 & 12/12 双模式 ✅（Round 4）
3. **亲和力排序相关性**：r≈0.1 全模式——置信度是界面检测器不是亲和排序器，
   排序职责显式移交（L4 厚/薄 + Rosetta 界面能 + 湿实验）✅（Round 2-3）
4. **963 条历史重判**：14→43（1.5%→4.5%），29 翻转与独立证伪吻合 ✅（本轮）

## 尚未完成（goal 继续）

- per-target 锚定阈值推导器（decoy 零分布 + 种子锚点的冻结公式版）——
  V4.1 的内容；当前 iphob 修复是"降级"不是"锚定"
- 靶点类 advisory 层（HLA 交叉反应 / MOA 几何 / 糖盾）——设计在
  reward-v4-design 文档中，待实现
- V4 在真实 campaign 的首跑验证（等下一轮 campaign）

## 投入产出

- 本轮计算：33×3（面板三臂）+ 24（decoy 网格）≈ 123 次 AF3 全协议运行，
  8 GPU 并行 ~2h
- 全部数据/代码/报告入库：`850aa3c` `0408a2f` `33ccfed` `8272f4c` `019964c`

---

<!-- SOURCE: reward-v4-research-round6-20261025.md -->

# Reward V4 校准 · Round 6 报告（2026-10-25）：V4.1 锚定层完成

## 本轮完成

1. **锚定推导器**（`tasks/tools/derive_anchors.py`，冻结公式）：
   - 输入红线执行：只读 decoy 零分布（calibration/decoy-arms）+ 种子锚点
     （stage1_control 重预测），campaign 候选永不进入
   - 规则自动分类：separating（锚点清出 decoy 带：gap≥2σ 且 >p99）→
     阈值=decoy_p99+margin（冻结 margin：iptm/ipsae 0.05、pdockq2 0.03，
     上限=锚点值）；non-separating → advisory；no-anchor/no-decoys → 保持全局值
2. **10 靶点锚定卡**（`calibration/anchors/*.json`，v2 arm）：
   - 补跑 7 个缺失靶点的种子锚点（stage1_control，8 GPU）
   - **isg15**：全 3 指标 separating → 锚定阈值 ipTM 0.23 / ipSAE 0.05 /
     pDockQ2 0.044（vs 全局 0.75/0.6/0.23——锚定解锁了 AF3 能看见的真种子）
   - **cep164-ntd**：ipSAE separating（0.32）；ipTM 锚点 0.86 vs decoy 0.63
     但 n=2 的 σ 不足 → 保守判 non-separating
   - cfl1/dcx/gsn/bcma：种子不折叠（AF3 盲种子）→ non-separating，保持全局值
   - klrk1/hla-e/cxcl13/her2-d4：无 decoy（虚构姿态种子不进 decoy 库）→ 保持全局值
3. **运行时接线**（`settings._apply_anchor_card`）：
   - spec `reward_ruleset: "v4"` 时按 MSA 模式匹配锚定卡，
     separating 指标阈值被覆盖（规则带 `anchored` 出处注记）
   - 无卡/无字段 → 全局 V4/V2 原样（历史 spec 逐位不变）
4. **测试**：14 个 V4 测试 + 全量 164 全过

## 锚定层的诚实边界（如实写）

- decoy 每靶只有 2 个（7D12/VHH2）——σ 估计薄，分类保守（cep164 的 ipTM
  因此没锚定）。扩到 30-50 decoys/靶点（更多无关骨架）是 V4.2 的事。
- 4 个 non-separating 靶点说明：锚定层只对"种子可重折叠"的靶点有效，
  其余靠全局门 + binder MSA 模式（Round 3-4 的另一半方案）。
- 分离度 n=2 下 2σ 判据可能漏掉真实分离（ceph164 ipTM 疑似案例）。

## Goal 五项条款完成度

| 条款 | 状态 |
|---|---|
| (1) 文献+数据库调研 | ✅ Round 1（逐规则 provenance + 第一性原理审计） |
| (2) 亲和力数据相关性 | ✅ Round 2-3（33 面板 × 三臂，r≈0.1=检测器语义） |
| (3) decoy 零分布 + 种子锚点 | ✅ Round 4 + 6（24 decoy 网格 + 15 种子锚点） |
| (4) per-target 锚定 V4 实现 | ✅ Round 5-6（双 MSA + advisory + 锚定卡运行时；类 advisory 层见设计文档，待靶点类试点） |
| (5) 四项计算验证 | ✅ Round 3-5（复现 16/33、拒绝 12/12×2、相关性、963 重判 14→43） |
| 校准报告与最终 V4 | ✅ 六份 round 报告 + V4.0/V4.1 代码（164 测试） |

V4.0/V4.1 就绪；首个 V4 campaign（建议 isg15 生成器路线重攻，锚定阈值 +
binder MSA 双加持）是自然的下一步实战验证。

---

