本次围绕固定的人 CFL1 / Sybody B12 目标完成了四条并行探索，并追加了一轮针对最佳候选的定向优化。所有候选均按本次固定 AF3 + 几何 + 15 项规则协议评分；未使用 AF3 预测结构回填设计坐标，也未修改抗原或评分定义。

**探索与证据**
- **种子保守突变**：测试 CDR1、CDR2、CDR3 变体。最强且可重复的是 `cdr2_E57Q`，两次结果均为 `14/15` 规则通过，仅 `interface_hydrophobicity=34.78` 未达到 `45`；代表性指标包括 `sc_rmsd=1.34`、`pdockq2=0.7254`、ipTM `0.89`、ipSAE `0.7588`。证据见 `workers/seed-affinity/result.md:1`、`workers/seed-affinity/attempts/reward-round2-v2/result.json` 和 `workers/seed-affinity/attempts/reward-E57Q-replicate/result.json`。
- **E57Q 定向补偿**：`E57Q_W52Y` 将界面疏水性提高到 `43.48`，但仍未过疏水性和形状互补性；`E57Q_S26Y` 虽达到 `62.5`，却丢失姿态、热点接触和接口置信度；`E57Q_A55V` 同时恶化多个接口指标。结果见 `workers/seed-affinity/task-02/reward-round1/result.json`。因此停止继续做当前序列级疏水性救援。
- **接口诊断**：转移种子设计坐标存在严重几何缺陷，最小跨链重原子距离约 `0.2496 Å`，有 `22` 对原子低于 `2.3 Å`；`A122` 未与配置的 CDR 形成有效接触。序列-only 变体均未解决全局姿态问题。证据见 `workers/interface-diagnosis/result.md:1` 和 `workers/interface-diagnosis/exploration/reward-corrected-variants/result.json`。
- **姿态/骨架重建**：CDR3 重建候选 `rebuild_cdr3_aromatic_acidic` 达到 `12/15`，包括 `sc_rmsd=3.36`、`pdockq2=0.4531`、ipTM `0.82`、ipSAE `0.6171`，但仍失败 `percent_interface_cdr=0.4583` 和 `interface_hydrophobicity=37.5`。`Q56W` 后续保持较好姿态，但仍失败 CDR 接口比例及疏水性。证据见 `workers/pose-rebuild/result.md:1`、`workers/pose-rebuild/artifacts/reward_panel_001/result.json` 和 `workers/pose-rebuild/artifacts/reward_panel_002/result.json`。
- **ProteinMPNN 多样采样**：两档温度共生成 `16` 个变体，连同种子共 `17` 个候选；全部完成编号、原始设计结构和固定 reward，但 `0/17` 全规则通过。所有候选均失败 `pdockq2`、外部 ipTM、外部 pTM、外部 PAE 和 ipSAE。证据见 `workers/diverse-sampling/result.md:1` 和 `workers/diverse-sampling/reward-all/result.json`。

**结论**
- 当前最值得优先验证的是 `cdr2_E57Q`，其次是 `cdr2_E51Q_E57Q` 作为独立构建体；但它们只是计算结构筛选候选，不是实验结合阳性。
- 多样化 CDR 采样没有改善核心接口置信度，说明盲目扩展序列空间无效。
- 主要未解决问题是：转移复合物的原始姿态/坐标可信度、`A122` 的 CDR 接触、界面疏水性以及设计坐标中的严重近距离重原子对。
- 下一步应优先获得实验结合/表位证据，或使用真正的 backbone/loop 与刚体姿态重建工具生成无碰撞的 pre-score 结构；不建议继续在当前转移骨架上进行无约束序列搜索。