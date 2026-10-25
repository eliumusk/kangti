# 10-靶点优先级选择 + Reward 合理性评估（2026-10-25，外部格局已核实）

基于 50-target 批处理数据 + 种子证据分级 + finisher 转化结果 + 外部格局调研
（2026-10-25 联网核实，来源见各条）。

## 核心发现：种子证据等级是最强的单变量预测器

| 种子类型 | 数量 | T1/T2 | 比率 |
|---|---|---|---|
| experimental_cognate_complex（真实 Nb-抗原复合物） | 6 | 3 | 50% |
| cognate_vhh_pose_transferred（转移的真实姿态） | 2 | 1 | 50% |
| experimental_cognate_single_domain_complex | 8 | 1 | 12.5% |
| unrelated_scaffold_unknown_binding（虚构姿态） | 31 | **0** | **0%** |

"天生好做"在本管线的定义：**①有真实复合物种子 ② AF3 能重新确认它（ipTM ≥0.8 区间）**。
全部 6 个 T1/T2 满足这两条；31 个虚构姿态零产出。

## 选定的 10 个（3 收割 + 2 再攻 + 1 深挖 + 2 信号 + 2 价值）

| # | 靶点 | 层级 | 管线证据 | 外部格局（2026-10-25 核实） |
|---|---|---|---|---|
| 1 | cfl1 | T1 | 6 fresh pass，厚 0.76 | 肿瘤转移标志物；研究抗体市场 |
| 2 | cep164-ntd | T1 | 8 pass（4 fresh） | 纤毛病/DNA 损伤研究工具，niche 稳定 |
| 3 | dcx | **T1（finisher 转化）** | 2 fresh 厚 pass（pDockQ2 0.63/0.65） | **DCX 抗体是神经发生 IHC 广用标记**，"important research tools for neuroscience"（JBC 有 DCX-抗体复合物晶体，即我们种子 5IP4 的来源）——可售研究工具 |
| 4 | gsn | T2（局部修补已证伪） | 增量饱和 28.57；下一轮：生成器疏水偏置 CDR3 重设计 | **凝胶蛋白淀粉样变 Nb 治疗概念已存在**：ER 靶向 Nb 小鼠模型改善病症（FAF Nb2-MSA21），我们的 near-miss 正在 D187N 第二域=疾病相关域 |
| 5 | isg15 | T2（局部修补已证伪） | 姿态召回门；下一轮：姿态+序列协同设计 | **活动性 TB 严重度生物标志物**（ISG15/IL-10 轴）；NK 增殖因子；诊断抗体角度 |
| 6 | klrk1/NKG2D | T3 | 15 规则差 3 条，119 evals | **NKG2D 配体（MICA）Nb CAR-NK 已发表**（PNAS Nexus 2024）；MICA 特异 Nb 诊断+免疫治疗 |
| 7 | hla-e | T4 最佳信号 | ipTM 0.77，差 2 条 Stage-I | **CD94/NKG2A-HLA-E 轴临床热**（monalizumab ph2/3；HLA-E 肿瘤免疫逃逸轴综述 2026） |
| 8 | cxcl13 | T4 | ipTM 0.69 | **TJX7（I-Mab）抗 CXCL13 中和抗体管线 + 广阔专利格局**（自免/淋巴瘤） |
| 9 | her2-d4-fragment | T4 | ipTM 0.63，68 evals | HER2=最大市场；D4 片段=对 trastuzumab(D1)/pertuzumab(D2) 差异化 |
| 10 | bcma | T4（8HXQ 真实种子） | AF3 重预测 ipTM 0.12——见 reward 问题 1 | **2025 年多个 Nb-CAR 临床**（SL1703 双特异 Nb CAR NCT07003555、S103 Nb CAR-T、NPB5005-V283）——Nb 形态正是主流 |

候补：cd38（daratumumab 市场）、tnfrsf8/CD30、cd3e、caix。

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
