# ARC-NL / H11：全 CDR 联合设计与成功 motif 转移

## 实际路线

1. 固定 ARC N-lobe–H11 起始复合物，先用 inspect / ANARCII number 检查 A/B 链和 IMGT 编号。
2. 用 ProteinMPNN 在 CDR1/2/3 联合位置采样，再用 PyRosetta design（mutate_residue + 6 Å repack）把序列落实为完整 A/B 结构。
3. 调用 reward；reward 内部完成 ANARCII、fresh AF3（target-only MSA、2 samples、best）、ipSAE 和 PyRosetta 几何/界面计算，最后执行 15 项门槛。
4. 根据失败规则分支：CDR3-only 方案出现姿态塌陷，于是转向全 CDR 联合设计；局部序列轮次做 A99/E114 变体；文献路线把已通过的 MPNN motif 转移到文献/结构启发的候选。
5. 对通过候选做确认或复用评分；保留未通过和未测提案，停止于已有路线不再提供新推进证据时。

## 证据文件

- [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/result.md](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/result.md)
- [runs/20261003-arc-nl-vhh-panel50-001/workers/local_seq/result.md](../../runs/20261003-arc-nl-vhh-panel50-001/workers/local_seq/result.md)
- [runs/20261003-arc-nl-vhh-panel50-001/literature/result.md](../../runs/20261003-arc-nl-vhh-panel50-001/literature/result.md)
- [runs/20261003-arc-nl-vhh-panel50-001/summary.md](../../runs/20261003-arc-nl-vhh-panel50-001/summary.md)

## 复核边界

ARC-NL 的原始 H11 晶体参考在该无模板 AF3 协议下自身失败；通过记录是结构筛选证据，不是 H11 或新序列的实验结合证据。

## reward 内部固定子流程

每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。
