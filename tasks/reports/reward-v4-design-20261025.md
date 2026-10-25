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
