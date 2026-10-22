# 夜间实测报告：扁平工具面、多抗原流程测试与新指标（2026-10-23）

**状态**：进行中（随做随记，凌晨开始）
**Worktree**：`/data/fenyiliu/kangti-dev`（分支 `dev/harness`；主工作区未动，pose pilot 已全部完成）
**任务来源**：用户授权过夜自主测试（"扩工具 + 多抗原测流程 + 新指标看效果 + 记录全部动作"）

## 目标

1. **工具面扩展**：按 `boltzgen.py` 模板实现 `rfantibody`、`iggm` adapter（契约测试 + GPU 冒烟）。
2. **多抗原流程实测**：扁平 CLI 在 arc-nl（富饶对照，有历史）和 tnf（完全冷启动，无历史）跑真实 campaign。
3. **新指标审计**：不只 pass 率——有效独立数（participation ratio）、打磨度（lineage depth）、fresh、Stage-I 存活、逐工具用量。
4. **过程即修**：发现的问题当场修、当场记。

## 基线（对照用）

| 指标 | arc-nl 20261022-lab-003（旧界面） | 来源 |
|---|---:|---|
| candidates / evaluated | 223 / 223 | 五靶点报告 |
| pass / fresh / fresh CDR3 | 56 / 54 / 54 | 同上 |
| CDR3 Hamming 均值/中位 | 6.38 / 6 | 同上 |
| 最大 parent 占比 | 59.3% | 同上 |
| Stage-I 存活 | 33.2% | 同上 |
| **有效独立 CDR3（新指标）** | **2.15 / 56 pass** | lab audit（本夜实测） |
| **打磨度 one-shot（新指标）** | **2/56 = 3.6%** | 同上 |
| 工具调用形态 | design×220 逐条 / sample×3 | journal 统计 |

## 时间线

### 02:25 侦察
- 三个 pose-discovery pilot 全部完成（3465s / 3217s / 5318s）；8×4090 全空；磁盘余 3.1T。
- 冷启动靶点确认：`tnf`（无任何 run 历史；binder 127 aa、17 位 CDR3、hotspots [133,61,17]、seed 齐全）。
- 归档的 `tool_registry.py` 保留了全部生成器调用约定（rfantibody 三段链 + hydra 目录、iggm cwd 权重、mber 停用原因）——adapter 直接按它写。

### （后续时间线条目随进展追加）

## 结果汇总

（campaign 结束后填充）

## 发现与修复

（过程追加）

## 建议

（最终写）
