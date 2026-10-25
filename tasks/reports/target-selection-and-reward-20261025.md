# 10-靶点优先级选择 + Reward 合理性评估（2026-10-25）

基于 50-target 批处理数据 + 种子证据分级 + 外部格局调研（知识库截至 2025 年中，
搜索插件 401 待修，标注 ⚠ 处需复核）。

## 核心发现：种子证据等级是最强的单变量预测器

| 种子类型 | 数量 | T1/T2 | 比率 |
|---|---|---|---|
| experimental_cognate_complex（真实 Nb-抗原复合物） | 6 | 3 | 50% |
| cognate_vhh_pose_transferred（转移的真实姿态） | 2 | 1 | 50% |
| experimental_cognate_single_domain_complex | 8 | 1 | 12.5% |
| unrelated_scaffold_unknown_binding（虚构姿态） | 31 | **0** | **0%** |

"天生好做"在本管线的定义：**①有真实复合物种子 ② AF3 能重新确认它（ipTM ≥0.8 区间）**。
全部 6 个 T1/T2 满足这两条；31 个虚构姿态零产出。

## 选定的 10 个（5 收割 + 1 深挖 + 2 信号 + 2 价值）

| # | 靶点 | 层级 | 管线证据 | 外部格局 |
|---|---|---|---|---|
| 1 | cfl1 | T1 | 6 fresh pass，厚 0.76 | cofilin-1，肿瘤转移标志物；研究抗体市场，商业上限中等 |
| 2 | cep164-ntd | T1 | 8 pass（4 fresh） | 纤毛病/DNA 损伤应答研究工具，7O0S；niche 但需求稳定 |
| 3 | gsn | T2 | finisher 转化中；near-miss pDockQ2 0.86 | 凝胶蛋白 D187N（遗传性凝胶蛋白淀粉样变性，正是种子的域）⚠芬兰 Nb 研究线 |
| 4 | isg15 | T2 | finisher 转化中 | 干扰素标志物，TB/脓毒症/肿瘤诊断抗体角度 |
| 5 | dcx | T2 | finisher 转化中 | doublecortin，神经发生/无脑回；神经科学研究抗体 |
| 6 | klrk1/NKG2D | T3 | 119 evals，深度 15 差 3 条 | NKG2D 轴免疫治疗热点（NKG2D CAR）⚠ |
| 7 | hla-e | T4 最佳信号 | best ipTM 0.77，差 2 条 Stage-I | 移植耐受 + 肿瘤免疫逃逸（NKG2A/CD94 轴）；HLA 结构生物学极厚 |
| 8 | cxcl13 | T4 | ipTM 0.69，差 2 条 | 自免（干燥/RA/MS）+ 淋巴瘤；小可溶蛋白=可做 ⚠临床管线待核 |
| 9 | her2-d4-fragment | T4 | ipTM 0.63，68 evals 高努力 | HER2=肿瘤最大市场；D4 片段=对 trastuzumab(D4)/pertuzumab(D2) 的差异化设计 |
| 10 | bcma | T4（8HXQ 真实种子） | AF3 不认真实复合物（0.12），见下节 | 骨髓瘤核心靶（ide-cel/cilta-cel/teclistamab 均重磅）⚠Nb 先例 |

候补：cd38（daratumumab 市场，MU10 转移种子但 T5）、tnfrsf8/CD30（Adcetris）、
cd3e（双抗引擎）、caix-catalytic（肾癌 ADC 浪潮）。

## Reward 合理性（对这 10 个）

### 不动 15 条的理由
- 可比性：50-target 筛查、A/B、flock 全在同一门下；分叉即失去度量系统。
- 校准语义：sens ~5% / spec ~97.7% = 高精度低召回筛选门——商业上正确（不送假阳性
  进湿实验），但 pass 率是"高置信通过率"不是 binder 率。

### 数据揭示的三个真实问题

**1. 对小/弱界面靶点的结构性偏差（最大问题）**：11 个真实复合物种子
（bcma/cd38/cd40/cd8a/cdkn2a/c1qb/cfp/clc/nectin4/tcn2/tor1a——全部是真实结晶复合物）
的 AF3 重预测 ipTM 仅 0.08-0.23。这些靶点不是没有好 binder（cd38=daratumumab、
bcma=teclistamab 都是上市重磅药），而是 ipTM≥0.75 对小界面的短程几何可达性问题：
**真实 binder 在我们门下无法被认证**。

**2. ipSAE 墙是生成器问题不是阈值问题**：真实 pass 的 ipsae 0.63-0.78（余量 +0.146），
阈值 0.6 合理。50/50 靶点撞墙的根源是生成器姿态不成立，不是门槛过高。**不改。**

**3. 疏水双规则是当前最紧的两条**：14 个 pass 贴线（interface_hydro 最低 45.00=阈值、
surface 最高 0.40=上限）；T2 三个全卡在这。三个 finisher 正在做活体校准——gsn 的
+18.3pp 差距是试金石：若全部证伪，说明 45 阈值对亲水位点靶点有系统性歧视。

### 建议行动（不动 15 条的前提下）

1. **靶点类可达性校准**：拿 20-30 个 FDA 已批抗体-抗原 PDB 复合物跑我们的 AF3 协议，
   看 ipTM/ipSAE 分布——直接回答"哪些靶点类我们从来就不可能认证"。1-2 天 GPU，
   结果给教授做 V3 决策依据。
2. **advisory 投影（只读，不进门）**：HLA 的肽槽语境 + hla-e/hla-g 交叉反应警告；
   CXCL13 的受体阻断 MOA 检查；入选 caix 时加糖盾距离检查。模式同 chai 二意见。
3. **L4 厚/薄标注**（已设计）：湿实验优先级用 pDockQ2>0.5 区分，cfl1 0.76 vs
   cep164 0.41 的优先序已经体现价值。

## 结论

10 靶点组合：前 5 是收割（2 已入库 + 3 转化中），klrk1 是最近的可深挖，
hla-e/cxcl13 是 T4 最佳信号，her2-d4/bcma 是价值最高但需要协议配合的攻坚。
Reward 本体（15 条）不动；真正要修的是**靶点类可达性**——这个用数据说话，
不拍脑袋。
