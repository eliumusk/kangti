# arc-nl / `confirm-09`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`arc-nl` / `arc-nl-vhh-exploration`
- 运行：`runs/20261003-arc-nl-vhh-panel50-001`
- 候选 ID：`confirm-09`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[全 CDR 留出确认](../workflows/arc-nl.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGDHFSAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAASTPLYPMDISNPENYKFWGQGTQVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`R27D, T28H, A33R, W53N, S54D, N56S, S57K, R99S, K100T, M102L, R104P, V105M, K109N, G110P, Q111E, D114K, Y115F`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|2.58|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.7807|> 0.23|
|`external_plddt`|0.9268|≥ 0.8|
|`external_iptm`|0.89|≥ 0.75|
|`external_ptm`|0.89|≥ 0.8|
|`external_pae`|3.4475|< 8|
|`ipsae`|0.7321|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|6|≥ 1|
|`percent_interface_cdr`|0.75|≥ 0.5|
|`interface_shape_comp`|0.75|≥ 0.6|
|`interface_hbonds`|18|≥ 3|
|`surface_hydrophobicity`|0.29|≤ 0.4|
|`interface_hydrophobicity`|50|≥ 45|

## 实际 workflow

1. 上游路线：[全 CDR 留出确认](../workflows/arc-nl.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/design.pdb](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/design.pdb)
- [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/call.json)
- [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm`
- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/metrics.json)
- [设计快照](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/candidates/confirm-09/design.pdb)
- [AF3 输入](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_confirm/candidates/confirm-09/af3/input.json)
- [原始设计结构](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/design_confirm-09/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
