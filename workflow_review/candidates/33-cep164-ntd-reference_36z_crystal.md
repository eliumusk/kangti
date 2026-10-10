# cep164-ntd / `reference_36z_crystal`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`cep164-ntd` / `cep164-ntd-vhh-exploration`
- 运行：`runs/20261003-cep164-ntd-vhh-panel50-001`
- 候选 ID：`reference_36z_crystal`
- 序列分类：`site_seed_reference`
- workflow 路线：[参考结构校准](../workflows/cep164-ntd.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
QVQLQESGGGLVQAGGSLNLSCVASGSSHFNSMGWYRQAPGKQRDLVADISNDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVAVAGRAFSYWGQGTQVTVSS
```


## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|2.26|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.4035|> 0.23|
|`external_plddt`|0.8819|≥ 0.8|
|`external_iptm`|0.86|≥ 0.75|
|`external_ptm`|0.87|≥ 0.8|
|`external_pae`|5.2027|< 8|
|`ipsae`|0.7702|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|4|≥ 1|
|`percent_interface_cdr`|0.6364|≥ 0.5|
|`interface_shape_comp`|0.63|≥ 0.6|
|`interface_hbonds`|15|≥ 3|
|`surface_hydrophobicity`|0.36|≤ 0.4|
|`interface_hydrophobicity`|45.45|≥ 45|

## 实际 workflow

1. 上游路线：[参考结构校准](../workflows/cep164-ntd.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/seed-reference.pdb](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/seed-reference.pdb)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/invocation.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/invocation.json)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/call.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01`
- [reward-report.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/reward-report.json)
- [request.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/request.json)
- [metrics.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/metrics.json)
- [设计快照](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/candidates/reference_36z_crystal/design.pdb)
- [AF3 输入](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/reward-reference-01/candidates/reference_36z_crystal/af3/input.json)
- [原始设计结构](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/reference/seed-reference.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
