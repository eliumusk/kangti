# IL6：生成式 backbone/pose 路线与全原子修复

## 实际路线

1. 固定 IL6–VHH 输入，先检查目标构建体、编号、链顺序和设计结构完整性。
2. 运行 RFantibody/RFdiffusion 生成 target-conditioned nanobody backbone，再用 ProteinMPNN 采样序列。
3. 对初始 backbone-only 产物做 PyRosetta 补全侧链、声明二硫键和局部 Cartesian 松弛，重新检查 A/B 顺序与序列。
4. 对修复后的完整设计调用 reward，内部执行 AF3、ipSAE、几何和 15 项门槛；生成路线的最佳候选仍未过全局界面门槛。

## 证据文件

- [runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/result.md](../../runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/result.md)
- [runs/20261003-il6-vhh-panel50-001/summary.md](../../runs/20261003-il6-vhh-panel50-001/summary.md)

## 复核边界

该案例包含 backbone-only 和链顺序等输入契约问题，最终完整全原子 batch 与早期不完整 batch 分开计数。未通过不等于 IL6 实验不结合。

## reward 内部固定子流程

每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。
