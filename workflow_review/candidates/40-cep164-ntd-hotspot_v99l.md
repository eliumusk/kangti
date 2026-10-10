# cep164-ntd / `hotspot_v99l`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`cep164-ntd` / `cep164-ntd-vhh-exploration`
- 运行：`runs/20261003-cep164-ntd-vhh-panel50-001`
- 候选 ID：`hotspot_v99l`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[热点局部变体](../workflows/cep164-ntd.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
QVQLQESGGGLVQAGGSLNLSCVASGSSHFNSMGWYRQAPGKQRDLVADISNDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVALAGRAFSYWGQGTQVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`V99L`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|1.42|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.3012|> 0.23|
|`external_plddt`|0.8798|≥ 0.8|
|`external_iptm`|0.86|≥ 0.75|
|`external_ptm`|0.86|≥ 0.8|
|`external_pae`|5.4298|< 8|
|`ipsae`|0.767|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|4|≥ 1|
|`percent_interface_cdr`|0.6452|≥ 0.5|
|`interface_shape_comp`|0.68|≥ 0.6|
|`interface_hbonds`|14|≥ 3|
|`surface_hydrophobicity`|0.39|≤ 0.4|
|`interface_hydrophobicity`|45.16|≥ 45|

## 实际 workflow

1. 上游路线：[热点局部变体](../workflows/cep164-ntd.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。

## 调用记录

- design source: [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/design.pdb](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/design.pdb)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/invocation.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/invocation.json)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/call.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/call.json)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/invocation.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/invocation.json)
- [runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/call.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01`
- [reward-report.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/reward-report.json)
- [request.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/request.json)
- [metrics.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/metrics.json)
- [设计快照](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/candidates/hotspot_v99l/design.pdb)
- [AF3 输入](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/reward_v99l_01/candidates/hotspot_v99l/af3/input.json)
- [原始设计结构](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/hotspot/design_v99l/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
