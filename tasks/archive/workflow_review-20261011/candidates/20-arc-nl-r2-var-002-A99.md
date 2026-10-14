# arc-nl / `r2-var-002-A99`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`arc-nl` / `arc-nl-vhh-exploration`
- 运行：`runs/20261003-arc-nl-vhh-panel50-001`
- 候选 ID：`r2-var-002-A99`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[局部序列第二轮](../workflows/arc-nl.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGDHFAAYRMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPTDISNPENYQYWGQGTQVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`R27D, T28H, S30A, A33R, W53N, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105T, K109N, G110P, Q111E, D114Q`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|1.86|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.7906|> 0.23|
|`external_plddt`|0.9319|≥ 0.8|
|`external_iptm`|0.89|≥ 0.75|
|`external_ptm`|0.9|≥ 0.8|
|`external_pae`|3.2578|< 8|
|`ipsae`|0.7427|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|7|≥ 1|
|`percent_interface_cdr`|0.75|≥ 0.5|
|`interface_shape_comp`|0.75|≥ 0.6|
|`interface_hbonds`|9|≥ 3|
|`surface_hydrophobicity`|0.35|≤ 0.4|
|`interface_hydrophobicity`|54.17|≥ 45|

## 实际 workflow

1. 上游路线：[局部序列第二轮](../workflows/arc-nl.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/design.pdb](../../runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/design.pdb)
- [runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/call.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-arc-nl-vhh-panel50-001/reward-panel2`
- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/metrics.json)
- [设计快照](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/candidates/r2-var-002-A99/design.pdb)
- [AF3 输入](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel2/candidates/r2-var-002-A99/af3/input.json)
- [原始设计结构](../../runs/20261003-arc-nl-vhh-panel50-001/design-r2-var-002-A99/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
