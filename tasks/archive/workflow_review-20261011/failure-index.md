# 失败案例索引

这些案例用于帮助专家理解 reward 卡点和路线分支；它们都不是实验阴性标签。

|案例|抗原|通过项|失败规则|文档|
|---|---|---:|---|---|
|CDR3-only 设计导致 AF3 全局姿态/界面置信度塌陷|`arc-nl`|4/15|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity|[arc-cdr3-collapse](failures/arc-cdr3-collapse.md)|
|仅 sc_rmsd 超过严格门槛的近通过|`arc-nl`|14/15|sc_rmsd|[arc-near-pass](failures/arc-near-pass.md)|
|MPNN 锚点组合导致 binder 折叠和姿态崩溃|`cep164-ntd`|6/15|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, percent_interface_cdr, interface_hydrophobicity|[cep164-fold-collapse](failures/cep164-fold-collapse.md)|
|整体指标通过但 interface_hydrophobicity 不足|`hsa-d2`|14/15|interface_hydrophobicity|[hsa-hydrophobic-boundary](failures/hsa-hydrophobic-boundary.md)|
|14/15，仅 ipSAE 未过的机制近通过|`cd9-ec2`|14/15|ipsae|[cd9-ipsae-near-pass](failures/cd9-ipsae-near-pass.md)|
|生成骨架保留局部热点，但全局界面置信度仍不足|`il6`|9/15|sc_rmsd, pdockq2, external_iptm, external_ptm, external_pae, ipsae|[il6-generative](failures/il6-generative.md)|
