已完成四个方向及追加验证，所有子智能体均正常结束。共采样128条MPNN提案、完成9条新序列的固定评分，并检查8个独立物理骨架。

**4条新候选通过15/15：S32A、S32N、anchor9、anchor8_S32。** 原36Z参考也通过，单独记录。其余5条新候选仅未通过界面疏水比例门槛（≥45%），所有正式评分均无缺失指标。

- **S32N**：单点候选，ipTM 0.88、ipSAE 0.8042；另一样本的疏水比例44.83%，略低于门槛。
- **anchor9**：两个既有AF3样本均满足全部门槛，但预测置信度低于S32N。
- S32A、anchor8适合作为机制对照。未测提案、失败及重试均已保留。

完整证据见[研究结果](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-001/workers/coordinator/result.md)、[全部评分](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-001/workers/coordinator/final-evidence/fixed-scores.csv)和[通过候选序列](/data/fenyiliu/kangti/runs/20261008-cep164-ntd-diagnosis-b-001/workers/coordinator/final-evidence/passing-candidates.fasta)。

已获得可继续验证的结构筛选候选，尚未证明结合或亲和力改善。下一步优先比较原36Z、S32N与anchor9的表达、稳定性和直接结合；需明确构建体端点与氧化条件，并保留晶体水网络、N端柔性和二硫键几何差异带来的限制。