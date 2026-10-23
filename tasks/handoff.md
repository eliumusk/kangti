# 交接：当前状态（2026-10-23 UTC）

项目入口与运行方式见 `README.md`；架构见 `docs/agent-lab.md` 和
`docs/agent-pipeline.drawio`。这份只记当前状态与下一步。

## 当前版本

生产路径只有 **agent-native lab**：Codex 是唯一搜索算法，`src/lab/` 提供 campaign、
append-only journal、memory projection、可插拔 science tools、固定 evaluator 和 launcher。
不启动子智能体，不设 bandit/三臂/搜索时间预算，不让程序替 agent 选择父代或停止时机。

工具面已扁平化：每个科学命令是顶级 `lab <动词>`（inspect/number/design[批量]/sample/
predict/reward/doctor/perturb 八个原子 + boltzgen/rfantibody/iggm 三个生成器），加只读
投影 `lab audit`（有效独立数、打磨度、fresh、Stage-I 存活）与 `lab peers`（跨 campaign
认领/结论）。`builtin-science` 与 `lab tool run` 元命令已废除。

## 最新实测（2026-10-23 扁平工具面 + flock/组合四站）

白天两站 + 晚上四站全部完成，全部在扁平 CLI 上：

- **arc-nl 对照**（`20261023-arcnl-flat-cli-001`）：82 候选，有效独立数 2.42
  （基线 2.15，+12.6%），perturb 形成跨盆地分离（CDR3 Hamming 11.05）。
- **tnf 冷启动**（`20261023-tnf-flat-cli-coldstart-001`）：首个 15/15 pass；新指标揭示
  7 pass = 1 序列 + 6 姿态变体（effective 1.0、打磨度 4.86）。赢家过生物物理检查
  （三热点 2.6–2.9 Å、247 接触对、seed 同姿态），但新引入 2 个 N-糖基化模体。
- **组合实验**（`20261023-arcnl-combo-001`，2h 看门狗截断）：431 候选 / 30 pass /
  **effective 3.98（+64%）** / 7 姿态簇。主力 = perturb×MPNN 重采样；生成器直出
  全灭（BoltzGen 0/16、RFantibody 0/32、IgGM 0/32）。
- **Flock 试点**（agent-1/2/3 预分配序列/姿态/骨架三轴）：**3 条互不重叠轨迹、
  0 共享谱系**。agent-3 用 BoltzGen 128→64 规模拿到 **seed H11 家族外第一个过门
  backbone `bz7-50`**（Cα RMSD 10.7 Å、one-shot、无糖基化模体）；agent-1 拿到
  8 Hamming CDR3 逃逸者；agent-2 姿态轴诚实负结果（0 新姿态族）。跨 agent 协调
  真实发生（agent-3 通过 peers 避开 agent-1 已证死的 IgGM 路线）。

完整口径见 `tasks/reports/lab-overnight-flat-cli-20261023.md` 与
`tasks/reports/lab-combo-flock-20261023.md`。同日 arc-nl 合计 8 个姿态簇。

## 工程状态

- `dev/harness` 已合并回 main（`90609dd`，含扁平化、perturb、rfantibody/iggm adapter、
  audit/peers 投影、worktree 符号链接修复）。138 项测试全过。
- dev worktree（`/data/fenyiliu/kangti-dev`）保留，assets 符号链接共享，GPU 锁物理同源。
- 遗留接口缺口：iggm adapter 只能从 campaign seed binder 构造 FASTA，不能用于生成
  骨架；evaluator 拒绝同序列批量注册（姿态扫描绕路）；combo 的 7 个实验因看门狗未关闭。

## 下一步

1. **修两个接口缺口**：iggm 支持 `--source`（生成骨架上的 CDR 重设计）；同序列不同
   结构的显式注册（姿态探针不再被预检拒绝）。
2. `bz7-50` 与 agent-1 逃逸者是首批**跨家族候选**：做正交验证（新 AF3 seed / 独立
   predictor），并纳入湿实验锚点批次（tnf 赢家 + arc-nl 各簇代表）。
3. 生成器路线要规模（flock 128→1 命中 vs combo 16→0）：下一轮任务书把 BoltzGen
   的 num-designs 默认提高，rfantibody 的 near-miss 修复谨慎使用（0/32 教训）。
4. flock 的可扩展形态已验证（3 轨迹/0 共享）；等 N>10 时再做增量索引与 GPU 队列。
