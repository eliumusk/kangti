# 失败案例：MPNN 锚点组合导致 binder 折叠和姿态崩溃

> 失败表示未通过固定计算筛选规则，不表示实验不结合。

## 基本信息

- 抗原：`cep164-ntd` / `cep164-ntd-vhh-exploration`
- 候选：`anchor-mpnn-007`
- 通过项：6/15
- 失败规则：`sc_rmsd`, `pdockq2`, `external_plddt`, `external_iptm`, `external_ptm`, `external_pae`, `ipsae`, `percent_interface_cdr`, `interface_hydrophobicity`
- workflow：[ProteinMPNN 锚点面板](../workflows/cep164-ntd.md)

## 序列

```text
QVQLQESGGGLVQAGGSLNLSCVASGSVSANYMGWYRQAPGKQRDLVADISKDGNTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNITQLAGRAFSYWGQGTQVTVSS
```

## 关键指标

|指标|值|门槛|
|---|---:|---:|
|`sc_rmsd`|19.66|< 6|
|`pdockq2`|0.0144|> 0.23|
|`external_plddt`|0.6308|≥ 0.8|
|`external_iptm`|0.36|≥ 0.75|
|`external_ptm`|0.49|≥ 0.8|
|`external_pae`|14.9114|< 8|
|`ipsae`|0.0133|≥ 0.6|
|`percent_interface_cdr`|0.48|≥ 0.5|
|`interface_hydrophobicity`|40|≥ 45|

## 该案例说明

该 MPNN 锚点组合同时损失 binder pLDDT、ipTM、pTM、PAE 和 ipSAE；后续回退 CDR3 模块后整体姿态恢复，提示背景依赖。

## 可追溯产物

- [reward-report.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/reward-anchor-mpnn-007/reward-report.json)
- [request.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/reward-anchor-mpnn-007/request.json)
- [metrics.json](../../runs/20261003-cep164-ntd-vhh-panel50-001/workers/mpnn/reward-anchor-mpnn-007/metrics.json)

## 复核提示

应将该案例作为失败机制或边界案例阅读；不要把失败自动解释为抗原不可成药、候选实验不结合或路线完全无效。
