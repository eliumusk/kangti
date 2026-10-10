# arc-nl / `mpnn-011`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`arc-nl` / `arc-nl-vhh-exploration`
- 运行：`runs/20261003-arc-nl-vhh-panel50-001`
- 候选 ID：`mpnn-011`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[ProteinMPNN 全 CDR 第一轮](../workflows/arc-nl.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGDHFSAYSMGWFRQAPGKEREFVAAISTDGSKTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGARTPLYPTDISDPENYQFWGQGTQVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`R27D, T28H, A33S, W53T, S54D, N56S, S57K, A97G, K100T, M102L, R104P, V105T, K109D, G110P, Q111E, D114Q, Y115F`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|2.07|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.7795|> 0.23|
|`external_plddt`|0.9207|≥ 0.8|
|`external_iptm`|0.9|≥ 0.75|
|`external_ptm`|0.89|≥ 0.8|
|`external_pae`|3.5804|< 8|
|`ipsae`|0.7351|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|6|≥ 1|
|`percent_interface_cdr`|0.7391|≥ 0.5|
|`interface_shape_comp`|0.77|≥ 0.6|
|`interface_hbonds`|14|≥ 3|
|`surface_hydrophobicity`|0.29|≤ 0.4|
|`interface_hydrophobicity`|47.83|≥ 45|

## 实际 workflow

1. 上游路线：[ProteinMPNN 全 CDR 第一轮](../workflows/arc-nl.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/design.pdb](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/design.pdb)
- [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/call.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/invocation.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/invocation.json)
- [runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/call.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-arc-nl-vhh-panel50-001/reward-panel1`
- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/metrics.json)
- [设计快照](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/candidates/mpnn-011/design.pdb)
- [AF3 输入](../../runs/20261003-arc-nl-vhh-panel50-001/reward-panel1/candidates/mpnn-011/af3/input.json)
- [原始设计结构](../../runs/20261003-arc-nl-vhh-panel50-001/design-mpnn-011/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
