# 生成式设计工具指令

在设计候选时，优先评估并尝试以下生成式方法，不要只用 ProteinMPNN 在固定骨架上换序列或 Rosetta 单点突变。选择哪个工具、用不用、怎么用由你根据抗原和证据自行判断；如果安装或运行失败，诊断原因、换下一个，并在结果中记录每个工具的实际尝试情况（版本 commit、许可、失败原因）。

- **Germinal**：表位定向的 de novo 纳米抗体生成框架，与本任务的 VHH 格式直接对口（论文 2025 年发表，PMC12485712）。
- **BindCraft2**：github.com/PacesaLab/BindCraft2（2026-09），明确支持 VHH / scFv / Fab 抗体格式，支持表位聚焦（--forced-targeting）。优先于一代 BindCraft。
- **BindCraft**：AF2 hallucination + ProteinMPNN 的通用 binder 设计（Nature 2025），原生输出非抗体骨架，使用前评估格式适配成本。
- **BoltzGen**：Boltz 团队的全原子生成式 binder 设计模型（2025-10），验证过 VHH，开源。
- **Mosaic**：github.com/escalante-bio/mosaic，通过结构预测器做梯度优化的组合目标设计框架，可自定义打分项；需要自己组装目标函数。
- **ESMFold（ESM2 系）**：快速单序列结构预测器，只能用于低成本初筛或批量预过滤，不是设计工具。

执行要求：

- 工具安装到本 run 内（如 `pip install --target workers/<任务>/vendor ...`），保留版本、来源和安装日志；自带 GPU 程序走 gpu_lease。
- 各工具需要的模型权重注意缓存复用，不要多个子任务重复下载同一份权重。
- 生成式工具产出的候选一律过本 run 的 reward 协议评分；工具自带的筛选分数只作参考，不与 reward 结论混用。
- 在最终总结中明确列出：每个工具是否实际跑通、各自产出了多少候选、评分结果如何。
