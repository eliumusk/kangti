# HSA-D2：先恢复 VHH 预测折叠，再做热点单点改造

## 实际路线

1. 固定白蛋白 domain II–MY6321 截域输入，先做结构、编号和构建体适用性检查。
2. 用 ProteinMPNN 采样 CDR/外围位置，分别探索 broad、anchored 和 peripheral 面板；用 PyRosetta design 构建完整候选。
3. 先用 reward 识别能恢复整体 binder fold/pose 的 CDR 背景；原始 MY6321 和多数局部单点在该协议下出现低置信折叠。
4. 在恢复折叠的 Y32restore 背景上，依据局部接触/包装诊断提出 S30V 等热点变体，再用 design → reward 重评。
5. 保留 15/15 通过候选，同时记录额外 seed 下的翻转结果；固定 seed 通过不等于跨 seed 稳定，也不等于实验结合。

## 证据文件

- [runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/result-02.md](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/result-02.md)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-02.md](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-02.md)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-03.md](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/result-03.md)
- [runs/20261003-hsa-d2-vhh-panel50-001/summary.md](../../runs/20261003-hsa-d2-vhh-panel50-001/summary.md)

## 复核边界

该输入是孤立 HSA domain II 截域；通过候选的实验折叠、亲和力和全长 HSA 适用性均未测量。hotspot_y32_s30v 的额外 seed 复核未保持 15/15。

## reward 内部固定子流程

每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。
