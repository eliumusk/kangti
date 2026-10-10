# 失败案例：仅 sc_rmsd 超过严格门槛的近通过

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`arc-nl` / `arc-nl-vhh-exploration`
- 候选：`cdr3-17`
- 通过项：14/15
- 失败规则：`sc_rmsd`
- workflow：[全 CDR 扫描](../workflows/arc-nl.md)

## 序列

```text
EVQLLESGGGLVQAGDSLRLSCAASGRTFSAYAMGWFRQAPGKEREFVAAISWSGNSTYYADSVKGRFTISRDNAKNTVYLQMNSLKPEDTAIYYCAAATPLYPRDISDPANYSYWGQGTQVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|6.12|< 6|
|`external_iptm`|0.86|≥ 0.75|
|`ipsae`|0.6449|≥ 0.6|
|`percent_interface_cdr`|0.8|≥ 0.5|
|`interface_hydrophobicity`|55|≥ 45|

## 该案例说明

该候选其余 14 项都通过，只有 sc_rmsd=6.12 Å 超过严格的 <6 Å 门槛；它适合作为近通过对照，但不能改阈值计为通过。

## 可追溯产物

- [reward-report.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/reward-report.json)
- [request.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/request.json)
- [metrics.json](../../runs/20261003-arc-nl-vhh-panel50-001/workers/broad_scan/artifacts/reward_panel3/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
