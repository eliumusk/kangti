已完成全部 **126/126 次主评价、252 个 AF3 样本，以及阶段二 8 次新增几何计算**。0 missing、0 科学工具失败或重试；冻结输入、评分规则未改，所有子智能体均已正常结束。

原 34 个历史过筛组合的复测结果：

| 通过次数 | 0/3 | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|
| unit 数 | 6 | 6 | 7 | 15 |

全队列共 **65/126 次过筛**。15 个 3/3 全来自 ARC-NL；6 个输入参考与3个近通过对照均为0/3。CEP164参考同时属于原34个过筛组合，不重复计数。

证据支持两种变化并存：

- **预测不稳定**：HSA-D2历史过筛候选新AF3三次均失败，sc_rmsd为23.25–59.73 Å、ipSAE均为0；固定历史预测时，三个Rosetta条件却均通过。
- **后处理敏感**：CEP164参考固定AF3后，仅改变Rosetta seed，界面疏水比例从45.45%降至41.94%和41.18%，低于45%门槛。
- 其他主要未通过指标包括ipSAE、ipTM及sc_rmsd。全精度选样、上下文差异、哈希和几何对齐均经独立核验。

完整证据：[综合报告](/data/fenyiliu/kangti/runs/20261008-frozen-candidates-replication-001/results-analysis.md)、[126端点评分](/data/fenyiliu/kangti/runs/20261008-frozen-candidates-replication-001/replication-results.json)、[252样本索引](/data/fenyiliu/kangti/runs/20261008-frozen-candidates-replication-001/af3-sample-index.json)、[松弛实验](/data/fenyiliu/kangti/runs/20261008-frozen-candidates-replication-001/relaxation-results.json)、[逐unit余量与姿态](/data/fenyiliu/kangti/runs/20261008-frozen-candidates-replication-001/unit-evidence.tsv)。

建议优先结合门槛余量和姿态稳定性，对15个3/3候选做实验验证。这是历史筛选队列的计算重复性结果，不能视为实验结合率；参考未过筛也不代表实验不结合。