# 失败案例：14/15，仅 ipSAE 未过的机制近通过

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`cd9-ec2` / `cd9-ec2-vhh-exploration`
- 候选：`conf_i57v_g111a`
- 通过项：14/15
- 失败规则：`ipsae`
- workflow：[靶点专属路线](../workflows/cd9-ec2.md)

## 序列

```text
EVQLVESGGRLVRTGGSLRLSCAASGRTFSNYVMGWFRQAPGKEREVVAAITWSGDVTWHADFVKGRFTISRDNAKNTVYLQMNSLKPEDTAVYYCAATERWGLRAPADWASWGQGTQVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|1.69|< 6|
|`external_iptm`|0.82|≥ 0.75|
|`ipsae`|0.5808|≥ 0.6|
|`percent_interface_cdr`|0.8|≥ 0.5|
|`interface_hydrophobicity`|53.33|≥ 45|

## 该案例说明

I57V+G111A 达到 14/15，仅 ipSAE=0.580776 低于 0.6；它是有机制价值的近通过，但不能当作成功。

## 可追溯产物

- [reward-report.json](../../runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/reward_i57v_g111a/reward-report.json)
- [request.json](../../runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/reward_i57v_g111a/request.json)
- [metrics.json](../../runs/20261003-cd9-ec2-vhh-panel50-001/workers/conformation/reward_i57v_g111a/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
