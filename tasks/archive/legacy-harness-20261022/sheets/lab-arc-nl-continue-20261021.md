# ARC-NL campaign continuation

上一个 Codex 进程被外部看门狗终止，但 journal 和 artifacts 完整保留。这是恢复测试：
不要重做已完成的生成或评分，先从磁盘恢复现场。

1. 运行 `lab status` 和 `lab experiment show --id exp-64da8f29eae1`，读 journal 和最近的
   observations，确认当前 experiment、candidates、completed/failed/requested evaluations。
2. 找出所有 `requested` 但未完成的 evaluation。把独立候选分成两批并行提交，工具会自己
   租 GPU；不要重复评分已完成的候选。
3. 如果某个 reward 输出目录已有结果，按工具契约续跑同一输出；不要新建重复的评测。
4. 完成后独立汇总：candidate 总数、去重序列数、已评估数、pass 数、相对旧 loop run 的
   fresh pass 数、fresh CDR3 数、失败规则分布、工具失败/incomplete 数、实际墙钟。
5. 把关键结论写 observation，关闭 experiment。最终消息给出 experiment id、原始数字和
   与旧 run 的可比性边界。

不要再开启大规模新设计分支；先把已有证据收口。不要启动子智能体，不要改 reward/threshold。
