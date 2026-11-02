# Reward 校准与数据资产：生物专家入口

本文是当前唯一需要阅读的校准综合说明。旧研究计划、V3 草案和未实施的 V4 提案已被本文取代；详细实验结论以文末列出的日期化报告为准。

## 1. Agent 与 Reward 的边界

Agent 负责提出假设、生成和修改候选、读取失败画像并选择下一步；Reward 是独立、固定、版本化的评估器。Agent 不修改规则、阈值或校准数据，只能通过 `evaluation run` 获取结果。

因此，生物专家可以只调整 Reward 及其配置，不改 Agent 决策代码，但必须保持以下接口稳定：

- 输入：候选、靶点、预测协议；
- 输出：各项指标、逐规则结果、verdict、Reward 版本；
- 同一候选单独评分与整批评分完全一致：`reward(design, target)` 不读取同批其他候选；
- 历史 evaluation 不被重写，新规则使用新版本，旧版本可复现。

这属于模块和权限上的解耦。Reward 反馈仍会改变 Agent 的搜索轨迹，因此不能把不同 Reward 下的通过率直接归因于 Agent 能力。

## 2. 当前状态，不要按旧草案理解

- `src/biology/reward.json` 是冻结的 V2，缺省行为保持不变。
- `src/biology/reward_v4.json` 通过 target spec 的 `reward_ruleset: "v4"` 选择；`interface_hydrophobicity` 已降为 advisory，其余规则仍需按当前实现核对。
- 当前 V4 verdict 是唯一门；`lab verify` 和 V5.1 family score 只作只读第二意见，不改变 verdict。
- 当前没有证据支持 universal binding classifier。结构置信度、结合与否、亲和力、目标表位、可开发性是不同问题，不能混成一个未经校准的“结合概率”。
- 运行代码仍会读取 `calibration/anchors/`，但“每靶点 2 个 decoy 推导靶点阈值”的方法已被否决。后续版本应明确停用或替换该旧行为；在代码和配置同步前不能直接删除这些文件。

最新否决项和未决项见 `reward-rejected-indicators.md`，不要把“延后验证”误读为“已经证明无效”。

## 3. 已有证据告诉专家什么

### 真实 VHH 复合物面板

`calibration/affinity-panel/` 中有 33 个带 Kd 的真实 VHH–抗原复合物及同协议结果：

- 只有 2/33 通过 V2 Stage-I；ipTM 中位数 0.15，ipSAE 中位数 0。
- binder MSA 使 16/33 达到 ipTM≥0.75，但 Kd 排序能力没有相应改善。
- 在设计候选的湿标签上，binder MSA 又降低了特异度，因此不能把它当成全局修复。
- 结论：当前门更接近“AF3 是否能自信重建界面”的筛选器，不是通用结合认证器；协议、输入信息和候选来源必须与阈值一起评估。

### Adaptyv 湿实验标签

- V2 曾表现为高特异度、极低灵敏度；放宽规则不能只用通过率判断收益。
- 10 个有正例靶点、37 个正例的最新目标内分析中，AF3、physical、epitope 三类信号全部为 ambiguous，没有达到 universal family 的预注册标准。
- V5.1 综合分只比 ipSAE 单指标高约 0.03 AUC，且在 PMVK 上方向反转，因此仅保留 advisory。
- 少量样本和单靶点成功不能外推到其他靶点；全局 AUC 较弱也不等于固定预算下的 top-k 一定无效，后者需要单独评估。

### 已被证据否决或降级的做法

- `interface_hydrophobicity` 硬门：真实 binder 会被错杀，已降为 advisory。
- 每靶点 2 个 decoy 的锚定阈值：样本不足以估计分布，不能作为有效校准。
- pose stability 硬门：会拒绝大量真实 VHH binder。
- 多模型高置信投票、整体 pLDDT 当结合证据、批内 z-score/top-N 当在线 Reward：均不进入生产判定。
- Chai-1、Rosetta dG、序列先验和 family 加权分：当前只做诊断，没有足够证据升级为硬门。

完整证据见 `reward-rejected-indicators.md` 和 `reports/reward-v4-calibration-20261025.md`。

## 4. 调整 Reward 时必须遵守的流程

1. **先写清判定含义。** 新规则究竟评价结构完整性、结合、亲和力、目标表位还是可开发性；不同含义分别验收。
2. **冻结协议和版本。** 固定模型、MSA、模板、seed、样本选择、几何实现和单位；不得改写 V2 历史结果。
3. **校准数据与 campaign 候选隔离。** 不得用当前 Agent 生成候选反复调阈值，再对同一批候选宣称提升。
4. **按独立性去重和划分。** 近缘变体、同一父设计、同一专利/谱系不能当作独立证据；留出靶点/谱系在规则冻结前不可查看。
5. **靶点特异阈值需要足够标签。** 每个靶点至少 10 条独立正对照和 10 条独立负对照，并在留出数据上成立；不足时标为 `uncalibrated`，不拟合阈值。
6. **序列先验另设门槛。** 只有靶点具备至少 100 条独立湿实验标签时才考虑进入分数，稳定训练通常需要更多；不得把单靶点先验称为通用结合模型。
7. **验收看实验标签，不看通过率。** 同时报告灵敏度、误报率、Wilson 区间、重复性、留出迁移和固定预算下的富集；pass 数增加本身不是改进。
8. **保留逐设计不变性。** top-N、批内排名和 z-score 只能用于离线验证或确定预算后的送样，不进入生产 Reward。

此前预注册的参考线可作为专家制定新标准的起点，而不是当前已经达到的成绩：正对照灵敏度≥90%、负对照误报率≤10%（银标签≤20%）、三次判定一致率≥95%、留出靶点灵敏度≥80%且误报率≤20%、留出 AUC≥0.8 或 top-N 富集达到预注册要求。任何修改都必须在打开最终留出集之前冻结。

## 5. `calibration/` 里保留什么

| 路径 | 用途 | 注意事项 |
|---|---|---|
| `anchors/` | 现有 V4.1 代码读取的靶点卡 | 是运行依赖，但 2-decoy 方法已被否决；先改代码/配置再清理 |
| `affinity-panel/` | 33 个真实 VHH 复合物、Kd 和多协议结果 | 评估真实阳性召回与协议失效的核心面板 |
| `decoy-arms/` | 无关骨架等 decoy 的不同 MSA 臂结果 | 推定阴性与湿实验阴性分开解释 |
| `data/` | 已落地的外部数据及许可、provenance | 使用前核对标签方法、构建体和许可 |
| `panel-prep/` | 面板输入制备和转换记录 | 保留编号、序列和结构映射以便复核 |

这些目录不是训练要求，也不是 Agent 的策略层；它们是专家判断 Reward 何时会错的证据和复现材料。

## 6. 外部数据的适用边界

| 资源 | 可用于什么 | 不能直接支持什么 |
|---|---|---|
| SAbDab / SAbDab2 | 真实抗体复合物、结构和阳性面板 | 缺少统一阴性标签；还要考虑训练结构泄漏 |
| SKEMPI 2.0 / AB-Bind | 已知复合物上的突变效应 | 不能直接代表全新 VHH 的 binder/non-binder 判别 |
| IgDesign | SPR 二元标签和部分 Kd | 主要是 Fab/CDR 移植设计，不能直接外推 VHH |
| FLAb2 / AVIDa-hIL6 | 大规模 VHH bind/no-bind | 高通量标签噪声、单靶点和 CC BY-NC 许可限制 |
| AbBiBench / AbRank | 亲和力或强弱排序 | 主要为 Fv，测量类型和靶点划分必须分开 |
| CoV-AbDab / PLAbDab-nano / INDI | VHH 序列和部分结合证据 | 阴性不足，不能把序列库当作校准标签库 |
| POISK | 专利抗体–抗原、亲和力/表位注释及 VHH 正对照资源 | 主 folding benchmark 以 Fv 为主；decoy 是推定阴性，LLM 抽取记录需按 audit 过滤 |

共同纪律：SPR/BLI、展示筛选、Kd/KA、IC50/EC50、不同构建体和实验条件不能不加区分地合并；空值、未测、表达失败、未知和明确不结合必须保留不同状态。

## 7. 详细证据入口

- V4 六轮校准与实现：`reports/reward-v4-calibration-20261025.md`
- 最新 10 靶点 Adaptyv 目标内分析：`reports/adaptyv-family-report-10targets-20261027.md`
- V4 实战比较：`reports/v4-field-comparison-20261026.md`
- 已否决与延后指标：`reward-rejected-indicators.md`

具体判定以对应 run 的 journal 和原始 artifacts 为准；报告只提供阅读入口。
