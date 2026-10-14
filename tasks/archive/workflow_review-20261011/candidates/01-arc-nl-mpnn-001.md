# arc-nl / `mpnn-001`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`arc-nl` / `arc-nl-vhh-exploration`
- 运行：`runs/20261003-arc-nl-vhh-panel50-001`
- 候选 ID：`mpnn-001`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[ProteinMPNN 全 CDR 第一轮](../workflows/arc-nl.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGDHFQAYQMGWFRQAPGKEREFVAAISNDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPRNVSNPENYQYWGQGTQVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`R27D, T28H, S30Q, A33Q, W53N, S54D, N56S, S57K, R99A, K100T, M102L, R104P, V105R, D106N, I107V, K109N, G110P, Q111E, D114Q`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|2.53|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.717|> 0.23|
|`external_plddt`|0.9214|≥ 0.8|
|`external_iptm`|0.87|≥ 0.75|
|`external_ptm`|0.88|≥ 0.8|
|`external_pae`|3.7704|< 8|
|`ipsae`|0.6455|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|6|≥ 1|
|`percent_interface_cdr`|0.75|≥ 0.5|
|`interface_shape_comp`|0.72|≥ 0.6|
|`interface_hbonds`|12|≥ 3|
|`surface_hydrophobicity`|0.32|≤ 0.4|
|`interface_hydrophobicity`|50|≥ 45|

## 实际 workflow

1. 上游路线：[ProteinMPNN 全 CDR 第一轮](../workflows/arc-nl.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/design.pdb](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/design.pdb)
- [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/call.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-arc-nl-vhh-panel50-001/reward-panel1`
- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/metrics.json)
- [设计快照](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/candidates/mpnn-001/design.pdb)
- [AF3 输入](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/candidates/mpnn-001/af3/input.json)
- [原始设计结构](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-001/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
