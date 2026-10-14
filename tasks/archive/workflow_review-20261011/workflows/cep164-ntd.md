# CEP164-NTD / 36Z：参考校准、MPNN 锚点和模块拆分

## 实际路线

1. 固定 CEP164 NTD–36Z 晶体复合物，inspect / ANARCII number 验证 A=103 aa、B=117 aa 和热点。
2. 先对未改动 36Z 做一次 reward 参考校准；再用 ProteinMPNN 在指定 CDR/热点锚点位置采样。
3. 选择 MPNN 提案后用 PyRosetta design（mutate_residue + 6 Å repack）生成完整候选结构，再调用 reward。
4. 根据第一轮结果拆分 CDR1 与 CDR2/3 模块，并测试少量保守单点/组合；每个分支都重新调用 reward。
5. 观察到大多数失败只卡在 interface_hydrophobicity，或某些 CDR 背景导致全局折叠/姿态崩溃；在固定规则下停止并保留这些失败对照。

## 证据文件

- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/result.md](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/result.md)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/result.md](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/result.md)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/result.md](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/result.md)
- [runs/20261003-cep164-ntd-vhh-panel50-001/summary.md](../../runs/20261003-cep164-ntd-vhh-panel50-001/summary.md)

## 复核边界

36Z 参考的通过是输入参考通过；新序列通过只说明在固定计算筛选协议下满足 15 项规则。

## reward 内部固定子流程

每次正式 `reward` 都会复制提交设计、检查序列/链和 ANARCII 编号，然后执行 fresh AF3；之后提取 AF3 置信度、计算 ipSAE/pDockQ2，转换预测结构并执行 PyRosetta 几何/界面指标，最后按 15 项规则判定。此处的 `predict` 是 reward 内部步骤，不能把它误记为每条候选都有独立的外部 `predict` 调用。
