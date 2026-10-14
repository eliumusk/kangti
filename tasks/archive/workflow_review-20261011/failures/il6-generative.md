# 失败案例：生成骨架保留局部热点，但全局界面置信度仍不足

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`il6` / `il6-vhh-exploration`
- 候选：`rfab-v2-3-refined`
- 通过项：9/15
- 失败规则：`sc_rmsd`, `pdockq2`, `external_iptm`, `external_ptm`, `external_pae`, `ipsae`
- workflow：[靶点专属路线](../workflows/il6.md)

## 序列

```text
QVQLVESGGGLVQPGGSLRLSCAASGFDLSTEWMYWVRQAPGKGLEWVSEISPDGELTKYPDSVKGRFTISRDNAKNTLYLQMNSLKPEDTALYYCARTPDSPNRGQGTQVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|6.67|< 6|
|`pdockq2`|0.0354|> 0.23|
|`external_iptm`|0.4|≥ 0.75|
|`external_ptm`|0.69|≥ 0.8|
|`external_pae`|10.1555|< 8|
|`ipsae`|0.0118|≥ 0.6|
|`percent_interface_cdr`|0.6|≥ 0.5|
|`interface_hydrophobicity`|46.67|≥ 45|

## 该案例说明

RFantibody 生成路线保留热点和部分 CDR 接触，但 sc_rmsd、pDockQ2、ipTM、pTM、PAE 和 ipSAE 仍显示全局界面置信度不足。

## 可追溯产物

- [reward-report.json](../../runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/reward_generative04_fullatom/reward-report.json)
- [request.json](../../runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/reward_generative04_fullatom/request.json)
- [metrics.json](../../runs/20261003-il6-vhh-panel50-001/workers/pose/generative04/reward_generative04_fullatom/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
