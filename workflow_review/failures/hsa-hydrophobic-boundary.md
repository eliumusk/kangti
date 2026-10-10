# 失败案例：整体指标通过但 interface_hydrophobicity 不足

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`hsa-d2` / `hsa-d2-vhh-exploration`
- 候选：`cdr2-broad003`
- 通过项：14/15
- 失败规则：`interface_hydrophobicity`
- workflow：[先恢复折叠，再做热点变体](../workflows/hsa-d2.md)

## 序列

```text
EVQLVESGGGLVQPGGSLRLSCTASGPDASTYYMAWFRQPPGKGLEGVALISPLGGYTNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCAAGSTASFDVSKFRHWGQGTLVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|1.73|< 6|
|`external_iptm`|0.89|≥ 0.75|
|`ipsae`|0.7984|≥ 0.6|
|`percent_interface_cdr`|0.8696|≥ 0.5|
|`interface_hydrophobicity`|34.78|≥ 45|

## 该案例说明

整体折叠、界面置信度和热点规则都通过，但 interface_hydrophobicity=42.86% 低于 45% 门槛；这是一个清晰的边界失败。

## 可追溯产物

- [reward-report.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/reward_03_cdr2-broad003/reward-report.json)
- [request.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/reward_03_cdr2-broad003/request.json)
- [metrics.json](../../runs/20261003-hsa-d2-vhh-panel50-001/workers/cdr_sampling/reward_03_cdr2-broad003/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
