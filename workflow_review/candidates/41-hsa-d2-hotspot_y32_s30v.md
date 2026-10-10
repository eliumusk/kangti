# hsa-d2 / `hotspot_y32_s30v`

> 这是固定 reward 协议下的计算筛选记录，不是实验结合、亲和力或功能结果。

## 结果摘要

- 抗原/位点：`hsa-d2` / `hsa-d2-vhh-exploration`
- 运行：`runs/20261003-hsa-d2-vhh-panel50-001`
- 候选 ID：`hotspot_y32_s30v`
- 序列分类：`nonreference_sequence_candidate`
- workflow 路线：[先恢复折叠，再做热点变体](../workflows/hsa-d2.md)
- 通过状态：`pass`（15/15）
- 重复标记：sequence_repeat=`False`, exact_structure_repeat=`False`, new_structure_same_sequence=`False`

## 候选序列

```text
EVQLVESGGGLVQPGGSLRLSCTASGPDAVTYYMAWFRQPPGKGLEGVALISPLGGATNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTLSDKVSEYRYWGQGTLVTVSS
```

- 设计方法：`PyRosetta mutate_residue, 6A repack`
- 相对来源的突变：`S30V`

## 15 项 reward 指标

|指标|实测值|门槛|
|---|---:|---:|
|`sc_rmsd`|2.39|< 6|
|`clashes`|0|< 1|
|`pdockq2`|0.8111|> 0.23|
|`external_plddt`|0.9117|≥ 0.8|
|`external_iptm`|0.88|≥ 0.75|
|`external_ptm`|0.9|≥ 0.8|
|`external_pae`|4.6643|< 8|
|`ipsae`|0.7901|≥ 0.6|
|`binder_near_hotspot`|true|= true|
|`cdr3_hotspot_contacts`|6|≥ 1|
|`percent_interface_cdr`|0.8636|≥ 0.5|
|`interface_shape_comp`|0.64|≥ 0.6|
|`interface_hbonds`|9|≥ 3|
|`surface_hydrophobicity`|0.37|≤ 0.4|
|`interface_hydrophobicity`|45.45|≥ 45|

## 实际 workflow

1. 上游路线：[先恢复折叠，再做热点变体](../workflows/hsa-d2.md)。
2. 候选设计结构先于本次 reward 保存；reward 重新执行候选序列检查、ANARCII 编号、AF3、ipSAE 和 Rosetta/几何评分。
3. 本条记录在 15 项规则上全部通过；没有把 AF3 输出回填到提交设计。
4. 特别限制：该候选固定 seed 通过，但 run 中额外 seed 诊断出现 4/15 和 14/15，不能称为跨 seed 稳定。

## 调用记录

- design source: [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/design.pdb](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/design.pdb)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/invocation.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/invocation.json)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/call.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/call.json)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/invocation.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/invocation.json)
- [runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/call.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/call.json)

## 可追溯产物

- reward 目录：`runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02`
- [reward-report.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/reward-report.json)
- [request.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/request.json)
- [metrics.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/metrics.json)
- [设计快照](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/candidates/hotspot_y32_s30v/design.pdb)
- [AF3 输入](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/reward-y32-s30v-02/candidates/hotspot_y32_s30v/af3/input.json)
- [原始设计结构](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/hotspot_design/design-y32-s30v-02/design.pdb)

## 解释边界

通过只表示这个候选在冻结的结构筛选协议和 15 项门槛下通过；还需要匹配构建体上的表达、单分散性、结合和功能实验。
