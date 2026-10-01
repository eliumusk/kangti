这是 Harness 基础设施自检，与抗体或蛋白设计无关，不需要网络或 GPU。

任务：创建并实际运行一个仅使用 Python 标准库的 generate.py，生成 10 个不同的数值 x。
保存 candidates.json，内容是数组，每项包含字符串 id 和数值 x。不要计算或填写评测分数。
目标函数由外部评测器独立计算，见任务描述和 Reward。按主 Agent 的探索方向选择采样方式。
第一轮采用宽范围基线；后续阅读 parent 的实测反馈与已有代码，调整策略后重新运行。
用 workflow.md 简述方法及本次变化。最后返回 completed、简短 summary、workflow 说明、candidates_file 和空 blockers。
保持任务小而直接，不安装依赖，不做其他工作。
