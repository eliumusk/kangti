# 当前交接（2026-09-30）

本次优先级是工程模块整理和持续采集能力。保留现有 Reward，让后续实验推动策略、工具、指标与数据迭代；不把科学完美或独立盲测集成熟作为首批轨迹采集的前置条件。

## 当前协议

- 主配置：`configs/campaigns/pdl1.json`。
- Reward：`germinal-af3-pdl1-target-msa-v2-screening-20260930`，15 项规则。
- Reward digest：`f97e6d2a250ef9f3e121b38d224c326d61741a5422927f3001a26e15d7cf6691`。
- MSA：`shared/data/msa/pdl1-domain-uniref-20260930.a3m`；SHA256 `97de0054fa7ff7a9c0f80ae2fb2b20be0d0548a909ba20784a4c5b7addc25c9f`。
- 当前 `training_admission_allowed=false`：可持续探索和归档，不自动转为正式训练数据。

## 多抗原过夜探索

新增 `configs/campaigns/il3-overnight.json` 与 `il20-overnight.json`：分别使用 GPU 2/3 与 4/5/6/7，各 8 小时、2 轮。IL-3 一个固定热点区域、IL-20 两个受体接触区域；每区域每轮两个方法方向。输入来源、构建体、MSA 与初始姿态性质见 `data/targets/README.md`。15 条规则保持原值，各抗原的测量输入单独冻结。初始 VHH 仅为刚体放置的探索骨架，不是新抗原的已知阳性。

生产环境不再硬编码 PD-L1 MSA 挂载；容器从当前 Reward 协议加载对应只读 MSA。多目标 planner 必须满足 `minimum_tasks_per_target`，避免把全部探索分配到一个位点。跨抗原统计入口为 `kangti report --cohort runs/<night>`，可用 `--watch-seconds` 有界刷新；内部通过、独立复核与去重序列分别计数。实际是否启动以及通过数量以 `runs` 下 cohort/launcher/state/comparison 为准。

Codex 轨迹此前最小实测与 12 个已完成会话抽查通过了可见调用配对检查；原始日志可采集，但长会话压缩切分、工具契约快照和 SFT 格式验证仍属于待完善的数据工程，`captured` 不能直接当作训练就绪。

## 原生产运行

`runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000` 已于 09:51:03 UTC 完成两轮，耗时约 7342 秒。原版本验收显示源码与原始会话完整，有内部多次 Reward 调用和外层重规划；3 个方法独立重跑并评分，计算过筛 0 个。原版本跳过了一个 blocked 但保存了方法的分支；新版本已包含 blocked 提交仍独立重跑的修复。

这些结果说明链路可以运行，不能推出当前策略有效或无效。保留失败样本、方法和指标，供下一轮实验分析。

## 新工程边界

代码按 campaign / agents / tools / scoring / records / runtime 拆分；生产配置与实验历史分开。修复已知的崩溃续预算、嵌套进程超时残留、提交与重跑候选不一致检查。采用 release 目录和运行源码快照；历史旧代码完整归档。

当前入口与模块职责以本 docs 为准。原交接及各阶段材料保存在 `research/history/docs/`，其中路径、进度和建议代表当时状态，不应作为当前生产操作说明。

## 验证和运行状态的查找

验证结果查 `runs/engineering-*`；实际部署 commit 查 `current/deployment-manifest.json` 和 `releases/*.activation.json`。新探索查 `runs/pdl1-trajectories-v2-*` 或 campaign 的 `state.json`。这些运行状态不写死在源码文档中；任务是否已经发起以 launcher/state 为准。

## 接口收敛更新

当前 campaign 集中声明模型与预算，`configs/environments/biology.json` 集中声明运行与科学工具环境。生产测量使用 `kangti.scoring.measure`；公开参考复现使用 `research.reference`。任务实时状态与最终报告共用 `records.evidence`，运行中未结束的工具调用仍显示 running，任务退出后才标记 interrupted。

评分规则和计算器设置保持不变；新的实现锁为 `configs/releases/pdl1-v2-cohesive.lock.json`。此前的 modular 实现锁保存在 research 历史配置中。版本切换允许已经固定到独立 release 的旧任务继续运行；任务结果应按各自 execution.json 的版本解释。
