# Memory 架构思考（2026-10-24，设计稿，未实施）

## 现状盘点

已有的三层"记忆"实际上各管一件事：

| 层 | 命令 | 数据源 | 回答什么问题 | 问题 |
|---|---|---|---|---|
| campaign 内 | `experiment show` | 单 journal | 我在哪个实验里，看到过什么 | 完备 |
| campaign 间 | `peers` | 多 journal | 别人在做什么 | 只显示 claims/conclusions，无聚合 |
| 靶点级 | `priors` | 同靶点全部 journal | 这个靶点上什么死过什么活 | 只有 route 粒度，无失败原型 |

## 缺什么（从 8 个靶点的实测提炼）

**1. 跨靶点失败原型（cross-target failure archetypes）**

每个靶点都撞了 ipSAE 墙（arc-nl ×800、il12b ×557、vegfa ×488），但先验卡只报告
本靶点的数字。没有一个地方能查"ipSAE 墙在哪些靶点上出现过、哪个路线突破过它、
哪些靶点根本没有这道墙"。

**2. 干预有效性先验（intervention effectiveness priors）**

"框架修复轴"在 tnf（成功）、il12b（成功+15/15）、rfk（证伪）三个靶点上的结果
不同。目前的先验卡是逐靶点的，没有回答"这个干预在类似靶点上的历史成功率"。

**3. 候选质量模型（candidate quality model）**

pDockQ2 0.24 的 tnf pass 和 pDockQ2 0.77 的 il12b pass 被同等计为"pass"。
没有地方记录"厚的 pass 和薄的 pass"在后续实验中的存活率差异。

## 架构原则（对齐宪法）

1. **投影不缓存**：所有 memory 层都是 journal 的只读投影，删掉后可重建。
   不引入第二事实源。这是宪法红线。
2. **蒸馏判断不蒸馏事件**：沉淀的单位是**判断**（"这个路线死了，因为 X"），
   不是原始事件（"第 473 次 evaluation 失败了 ipsae"）。Journal 里已有全部
   原始事实；memory 的价值是压缩后的可检索判断。
3. **层级查询而非平铺**：agent 按需查询三层——"这个靶点"（先验卡）、
   "类似靶点"（跨靶点原型）、"这类干预"（干预先验）。不是一个巨大的知识库。

## 提议的四层架构

```
L1  campaign 内     experiment show（完备，不动）
L2  靶点级          lab priors --target X（已有，需升级）
L3  跨靶点原型      lab archetypes（新增：失败原型 × 干预先验）
L4  候选质量        audit 已有 polish/one-shot，升级为 pass 质量分布
```

**L2 升级（lab priors）**：
- 当前只列 route 粒度。增加失败原型维度：把 `failed_rules` 的 top-3 映射到
  原型标签（ipSAE 墙 / 界面疏水边界 / Stage-I 折叠崩溃 / 几何失败 / motif 约束）。
- 输出："本靶点主失败原型 = ipSAE 墙；同类靶点上突破此墙的路线 = 框架修复（tnf、il12b）"

**L3 新增（lab archetypes）**：
- 扫描全部靶点的全部 journal，按原型聚类。
- 每个 prototype 记录：出现的靶点列表、每靶点的最大通过率、突破它的路线、
  失败的路线。
- 查询接口：`lab archetypes --failure ipsae-wall` 或 `lab archetypes --list`

**L4 升级（pass 质量分布）**：
- audit 已有 `polish`（lineage depth、one-shot share）和 `pass_attribution`。
- 升级为：对每个 pass 标注"薄/厚"（pDockQ2 > 0.5 = 厚、ipSAE > 0.65 = 厚），
  报告本 campaign 的厚/薄比例。厚的 pass 是湿实验优先候选。

## 实施约束

- 所有层都是 `src/lab/` 的只读投影，测试覆盖。
- 不引入 embedding/SQLite（等真实查询变慢再加，当前 203 个靶点 × 少量 journal，
  纯 Python 扫描毫秒级）。
- 先验卡在 launch 时自动注入 L2；L3 按需查询（agent 决定什么时候查）。
- 每层的输出是 markdown + JSON 双格式（同 render_card 模式）。

## 不做的事

- 不做自动策略层（"根据先验自动选择路线"）——宪法红线。
- 不做 embedding 索引（203 靶点用不到）。
- 不做实时推送/订阅（拉取式已够用，N < 50）。
- 不做 campaign 间的 agent-to-agent 消息（peers 的 claims 模型已够用）。

## 下一步

等 50 靶点批量筛查完成后（~4h），用真实数据验证：
1. 失败原型的分布是否真的聚成 5-6 类（ipSAE 墙 / 折叠崩溃 / 疏水边界 / ...）
2. 每类原型是否有明确的"突破路线"模式
3. 厚/薄 pass 比例是否有区分度

有了这些数据，L3 的原型标签集合就不是拍脑袋定的，而是数据驱动的。
