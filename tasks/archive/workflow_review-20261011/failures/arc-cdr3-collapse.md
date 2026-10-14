# 失败案例：CDR3-only 设计导致 AF3 全局姿态/界面置信度塌陷

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`arc-nl` / `arc-nl-vhh-exploration`
- 候选：`cdr3-01`
- 通过项：4/15
- 失败规则：`sc_rmsd`, `pdockq2`, `external_plddt`, `external_iptm`, `external_ptm`, `external_pae`, `ipsae`, `cdr3_hotspot_contacts`, `percent_interface_cdr`, `interface_shape_comp`, `interface_hydrophobicity`
- workflow：[全 CDR 扫描](../workflows/arc-nl.md)

## 序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGRTFSAYAMGWFRQAPGKEREFVAAISWSGNSTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCGARTPLYPVDISNEANYQYWGQGTQVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|25.5|< 6|
|`pdockq2`|0.0122|> 0.23|
|`external_plddt`|0.4962|≥ 0.8|
|`external_iptm`|0.23|≥ 0.75|
|`external_ptm`|0.43|≥ 0.8|
|`external_pae`|17.351|< 8|
|`ipsae`|0|≥ 0.6|
|`cdr3_hotspot_contacts`|0|≥ 1|
|`percent_interface_cdr`|0.36|≥ 0.5|
|`interface_shape_comp`|0.57|≥ 0.6|
|`interface_hydrophobicity`|32|≥ 45|

## 该案例说明

只改 CDR3 的候选在该 ARC-NL 输入上反复出现 sc_rmsd、pDockQ2、ipTM、pTM、PAE 和 ipSAE 同时恶化；它说明 CDR3-only 不是这个起始背景下的稳健路线。

## 可追溯产物

- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
