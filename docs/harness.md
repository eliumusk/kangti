# Harness 演进：从开放探索到闭环搜索

这份文档讲清楚 kangti 的"驱动层"经历了什么、为什么变、现在长什么样。
奖励链、工具、靶点输入始终没变——变的只有**谁来决定每一步试什么**。

## 两代架构

### 第一代：Codex 开放探索（2026-09 → 10）

```text
prompts/main.md → Codex 主智能体 → spawn 子智能体 → 自主调用 tools.py / generate.py
→ reward 评分 → 主智能体读结果、即兴决定下一轮 → 3 小时墙钟收尾
```

- 策略存在于 LLM 的即时推理里，没有任何结构保证它执行某种搜索算法。
- 同样的模型、reward、预算，不同 run 的新建通过量相差 5 倍
  （arm 对表：基线的 18%–117%，见 `../tasks/reports/arm-repro-wave1-20261017.md`）。
- 产出记账要事后用 `tasks/tools/reuse_split.py` 才能拆开新建与复用。
- 价值：证明工具链和 reward 可用，产出了全库 1997 条 15/15 与 SFT 轨迹；
  以及 prompt 工程经验（任务文件自包含、不嵌套分派、收尾纪律）。

### 第二代：闭环搜索器（2026-10-20 起）

```text
候选池（失败画像/谱系/新颖性，append-only 事件流，崩溃可重建）
 → 策略 plan(池子快照, 预算) → 动作列表          # 纯函数，可插拔
 → 算子（MPNN 位点重采样 / 定向点突变 / de novo / 复现对照）
 → tools.py design+number 建结构 → reward 面板（Stage I 短路 + Stage G 并行）
 → 结果回池 → 下一轮；预算耗尽或池尽则停
```

- 状态（候选池）、反馈（逐规则失败）、预算（配额/上限/deadline）、记账
  （四类指标）由程序保证，不依赖任何模型的记性。
- 策略是纯函数接口 `plan(view, budget) -> [Action]`，schema 版本化——
  这是未来 LLM/MASS 元优化器接入的唯一边界。
- 产物落标准 run 目录，`fleet.tally`、reward 审计、专家复核包全部兼容。
- `--resume` 断点续跑；`--warm-start N` 用历史通过/近通过姿态启动。

### 数据对比（history=all 口径）

| 站点 | codex 基线新建通过（3h×8卡） | loop-v1 两夜 | 效率（新建/GPU时） |
|---|---:|---:|---:|
| arc-nl | 123 | 175 / 143 | 16.7 → 51.6（几何并行后） |
| cfl1 | 121 | 44 / 46 | 低于基线，姿态贫瘠站点 |
| rfk | 83 | 47 | 同上 |
| lyz / il13 | 0 | 0 | 阴性对照成立 |

详见 `../tasks/reports/loop-v1-20261020.md` 与 `../tasks/reports/loop-v1r2-20261020.md`。

## 设计原则（两代共用，第二代固化）

1. **工具层不变性**：`tools.py` / `generate.py` / `biology/` 是环境的"物理"，永远不含策略。
2. **磁盘是唯一事实源**：run 目录只追加；驱动层状态都能从磁盘重建。
3. **每层一个可替换接口**：驱动（codex run / env episode / loop）、策略（启发式 / LLM）、
   算子（注册表）各自可换，互不重写。
4. **失败照实记**：缺失、失败、未过筛一律保留，不补默认值。
5. **对照是预算的一部分**：reproduce/warmstart 配额让"评分链漂移"有报警器。

## 明确不做的

- reward 阈值不调（校准已交专家，证据在 `../tasks/reports/threshold-evidence-*.md`）。
- 新生物工具不进硬门（校准 AUC ≤0.64，见 `../calibration/v3-verdict-20261018.md`）。
- MASS 等元优化框架短期不接——先手工把策略迭代扎实。
