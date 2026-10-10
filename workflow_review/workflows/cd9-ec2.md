# CD9-EC2：构象/局部柔性假设与配对验证

## 实际路线

1. 固定 CD9 EC2 截域和来源 VHH 输入，先检查截域、缺失原子和链/编号契约。
2. 用结构接触和局部构象诊断提出 conservative、backrub、工程二硫键和框架/环变体。
3. 先用 design/backrub 或局部 Cartesian 结构构建，再逐条调用 reward；修复缺原子只另存修复结构，不静默改写来源。
4. I57V 背景上的 G111A 达到 14/15，仅 ipSAE 未过；将其作为近通过机制对照，不能称为成功。

## 证据文件

- [runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/result.md](../../runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/result.md)
- [runs/20261003-cd9-ec2-vhh-panel50-001/summary.md](../../runs/20261003-cd9-ec2-vhh-panel50-001/summary.md)

## 复核边界

CD9-EC2 是截域输入，膜、跨膜螺旋和伙伴环境未进入该评分；近通过仍需实验和独立重复。

## reward 内部固定子流程

每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。
