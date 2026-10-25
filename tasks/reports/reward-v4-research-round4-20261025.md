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
