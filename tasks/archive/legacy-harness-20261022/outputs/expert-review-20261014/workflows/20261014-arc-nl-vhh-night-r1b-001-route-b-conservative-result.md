# route-b-conservative（任务 B）结果

**生成时间**：2026-10-14 05:05 UTC（冻结时刻）。本 lane 目录 `workers/route-b-conservative/`。
**口径**：15 项结构筛选规则与阈值取自本 run `context`/`reward.json`（`germinal-af3-arc-nl-target-msa-screening-20261003`），
全部为 fresh AF3 推理 + PyRosetta/Germinal 几何算出的**模型筛选分数，不是实验结合证据**。数字优先原样引用官方
`reward-report.json`；该流尚未 flush 的 round-2 候选取自工具自身 `metrics.json`（逐行 `src` 列标注）。`pending_candidates` 一律记为 **incomplete**（既不记通过也不记失败）。

## 0. 一句话结论

本 lane 用「历史近通过候选复用 + 在已过门母本上做**单点**疏水替换的定向再采样」实测 **149 条 → **59 条 15/15**；
其中 **52 条来自本 run 新建的 `psp-*` 家族（母本单点再采样）**，7 条来自历史复用。
`ipsae` 仍是首要瓶颈（80 次失败）；`sc_rmsd` 爆掉的候选其 ipsae 同时归零。

## 1. 做了什么（命令可复核）

1. **历史复用立即送评**（零设计成本）：把 n006 `cons-b-repair/reward-repair` 的 35 条 `pending_candidates`
   结构拷入 `reuse/design-<id>/design.pdb`，写成 `candidates-reuse.json`，分 3 片并行 reward：
   `python3 $ROOT/src/tools.py reward --candidates workers/route-b-conservative/candidates-reuse-<1|2|3>.json --output workers/route-b-conservative/reward-reuse-<1|2|3>`
   → 实测 35 条，**7 条 15/15**（`reward-reuse-1` 4、`-2` 2、`-3` 1）。
2. **母本单点再采样（本 run 主力，`psp-*`）**：从 8 个 hyd-fail 母本（`mpnn-048/041/031/001/035-s2`、`if1-60`、`if1-31`、`gen2-b01_spec_h11_31`）的**官方界面极性残基**出发，
   每个位点做 1 个疏水替换（PRIMARY + 少数 SECOND），`tools.py design --source <母本 pose> --sequence <新序列>` 重建 + 6 Å repack，
   共 200 条（`parent-sp/`，脚本 `run_designs_psp.sh`，作业表 `design_jobs_psp.txt`）。
3. **14/15 近通过母本再采样**：对 5 条 ipsae-1-fail 母本做 MPNN CDR 重采样（`sample-ipsae-*` → `ipsae-designs/`，70 条，`ips-*`）；
   另在同一批母本上做单点枚举（`sp-designs/`，70 条，`sp-*`）。
4. **蛋白质再采样队列**：把 n006 `sample/` 的 119 条 ProteinMPNN 重采样（`sample/`，`res` 前缀）与 r3 队列拷入本 lane 排序备用。
5. **持续喂 reward**：把上述候选取优排序、分 3 片（`candidates-q1/2/3.json`）用 `run_stream.sh` 循环续跑同一 `--output`。

## 2. 实测候选（官方 `reward-report.json`，共 149 条）

来源分布：historical-reuse=35, new-parent-singlepoint=114；15/15 来源：historical-reuse=7, new-parent-singlepoint=52。

### 2.1 15/15 全过（59 条）

```
rp-mpnn031s2-d2                    ipsae=0.686     hyd=59.09   sc_rmsd=2.21   parent=mpnn-031-s2
rp-mpnn031s2-d3                    ipsae=0.7683    hyd=54.55   sc_rmsd=2.19   parent=mpnn-031-s2
rp-mpnn031s2-t2                    ipsae=0.709     hyd=58.33   sc_rmsd=2.68   parent=mpnn-031-s2
rp-mpnn041s2-t1                    ipsae=0.719     hyd=56.52   sc_rmsd=2.87   parent=mpnn-041-s2
rp-mpnn041s2-t2                    ipsae=0.7705    hyd=58.33   sc_rmsd=2.53   parent=mpnn-041-s2
rp-mpnn048s2-d2                    ipsae=0.6117    hyd=54.17   sc_rmsd=2.1    parent=mpnn-048-s2
rp-mpnn048s2-t2                    ipsae=0.6953    hyd=60.87   sc_rmsd=1.88   parent=mpnn-048-s2
psp-gen2b01spech1131-P108V         ipsae=0.6966    hyd=45.83   sc_rmsd=4.01   parent=gen2-b01_spec_h11_31
psp-gen2b01spech1131-S102L         ipsae=0.621     hyd=52.17   sc_rmsd=3.21   parent=gen2-b01_spec_h11_31
psp-if131-P102M                    ipsae=0.6422    hyd=52.17   sc_rmsd=2.15   parent=if1-31
psp-if131-P28I                     ipsae=0.641758  hyd=46.15   sc_rmsd=2.76   parent=if1-31
psp-if131-S102I                    ipsae=0.6052    hyd=46.15   sc_rmsd=1.64   parent=if1-31
psp-if160-P106L                    ipsae=0.6994    hyd=47.83   sc_rmsd=2.34   parent=if1-60
psp-if160-P108A                    ipsae=0.7705    hyd=48.15   sc_rmsd=2.17   parent=if1-60
psp-if160-P57V                     ipsae=0.734296  hyd=52.0    sc_rmsd=2.04   parent=if1-60
psp-if160-S100I                    ipsae=0.7282    hyd=54.17   sc_rmsd=2.04   parent=if1-60
psp-if160-S108V                    ipsae=0.7015    hyd=52.0    sc_rmsd=1.97   parent=if1-60
psp-if160-S112V                    ipsae=0.7012    hyd=48.0    sc_rmsd=2.38   parent=if1-60
psp-mpnn001s2-P105I                ipsae=0.7442    hyd=48.0    sc_rmsd=2.81   parent=mpnn-001-s2
psp-mpnn001s2-P108V                ipsae=0.685     hyd=50.0    sc_rmsd=2.33   parent=mpnn-001-s2
psp-mpnn001s2-P109M                ipsae=0.71      hyd=45.83   sc_rmsd=2.9    parent=mpnn-001-s2
psp-mpnn001s2-P53L                 ipsae=0.68976   hyd=48.0    sc_rmsd=3.09   parent=mpnn-001-s2
psp-mpnn001s2-P57L                 ipsae=0.687691  hyd=50.0    sc_rmsd=2.91   parent=mpnn-001-s2
psp-mpnn001s2-S100V                ipsae=0.6441    hyd=50.0    sc_rmsd=2.58   parent=mpnn-001-s2
psp-mpnn001s2-S105V                ipsae=0.7439    hyd=50.0    sc_rmsd=2.77   parent=mpnn-001-s2
psp-mpnn001s2-S106V                ipsae=0.6597    hyd=52.17   sc_rmsd=2.85   parent=mpnn-001-s2
psp-mpnn001s2-S108L                ipsae=0.673182  hyd=52.17   sc_rmsd=2.46   parent=mpnn-001-s2
psp-mpnn001s2-S109L                ipsae=0.707397  hyd=45.83   sc_rmsd=3.01   parent=mpnn-001-s2
psp-mpnn001s2-S99M                 ipsae=0.6779    hyd=48.0    sc_rmsd=2.21   parent=mpnn-001-s2
psp-mpnn031s2-P108L                ipsae=0.747     hyd=47.83   sc_rmsd=2.17   parent=mpnn-031-s2
psp-mpnn031s2-P28V                 ipsae=0.721718  hyd=50.0    sc_rmsd=2.57   parent=mpnn-031-s2
psp-mpnn031s2-P53L                 ipsae=0.660424  hyd=52.17   sc_rmsd=2.5    parent=mpnn-031-s2
psp-mpnn031s2-S100V                ipsae=0.7543    hyd=54.55   sc_rmsd=2.12   parent=mpnn-031-s2
psp-mpnn031s2-S105M                ipsae=0.7028    hyd=54.55   sc_rmsd=2.47   parent=mpnn-031-s2
psp-mpnn031s2-S53V                 ipsae=0.735093  hyd=50.0    sc_rmsd=2.11   parent=mpnn-031-s2
psp-mpnn031s2-S57I                 ipsae=0.777023  hyd=57.14   sc_rmsd=2.41   parent=mpnn-031-s2
psp-mpnn035s2-P109L                ipsae=0.7169    hyd=45.83   sc_rmsd=2.03   parent=mpnn-035-s2
psp-mpnn035s2-P54L                 ipsae=0.706723  hyd=46.15   sc_rmsd=2.46   parent=mpnn-035-s2
psp-mpnn035s2-S100V                ipsae=0.6053    hyd=47.83   sc_rmsd=3.97   parent=mpnn-035-s2
psp-mpnn035s2-S105V                ipsae=0.6422    hyd=47.83   sc_rmsd=3.8    parent=mpnn-035-s2
psp-mpnn035s2-S106V                ipsae=0.6347    hyd=48.0    sc_rmsd=2.06   parent=mpnn-035-s2
psp-mpnn035s2-S109V                ipsae=0.709956  hyd=45.83   sc_rmsd=2.04   parent=mpnn-035-s2
psp-mpnn041s2-P106L                ipsae=0.6691    hyd=50.0    sc_rmsd=2.7    parent=mpnn-041-s2
psp-mpnn041s2-P108V                ipsae=0.7365    hyd=50.0    sc_rmsd=2.54   parent=mpnn-041-s2
psp-mpnn041s2-P53L                 ipsae=0.7064    hyd=52.17   sc_rmsd=2.53   parent=mpnn-041-s2
psp-mpnn041s2-P57M                 ipsae=0.741829  hyd=50.0    sc_rmsd=2.69   parent=mpnn-041-s2
psp-mpnn041s2-S100V                ipsae=0.7449    hyd=52.17   sc_rmsd=2.63   parent=mpnn-041-s2
psp-mpnn041s2-S105M                ipsae=0.6691    hyd=50.0    sc_rmsd=2.55   parent=mpnn-041-s2
psp-mpnn041s2-S106V                ipsae=0.7118    hyd=48.0    sc_rmsd=2.52   parent=mpnn-041-s2
psp-mpnn041s2-S108L                ipsae=0.736     hyd=45.0    sc_rmsd=2.33   parent=mpnn-041-s2
psp-mpnn041s2-S52L                 ipsae=0.714718  hyd=48.0    sc_rmsd=2.35   parent=mpnn-041-s2
psp-mpnn048s2-P106L                ipsae=0.6821    hyd=45.45   sc_rmsd=2.64   parent=mpnn-048-s2
psp-mpnn048s2-P56V                 ipsae=0.7764    hyd=47.83   sc_rmsd=2.28   parent=mpnn-048-s2
psp-mpnn048s2-P57M                 ipsae=0.605536  hyd=52.17   sc_rmsd=2.52   parent=mpnn-048-s2
psp-mpnn048s2-S100V                ipsae=0.7512    hyd=48.0    sc_rmsd=2.02   parent=mpnn-048-s2
psp-mpnn048s2-S105M                ipsae=0.7445    hyd=52.17   sc_rmsd=2.5    parent=mpnn-048-s2
psp-mpnn048s2-S108L                ipsae=0.738352  hyd=45.0    sc_rmsd=1.78   parent=mpnn-048-s2
psp-mpnn048s2-S53V                 ipsae=0.774243  hyd=46.15   sc_rmsd=1.78   parent=mpnn-048-s2
psp-mpnn048s2-S99L                 ipsae=0.7038    hyd=52.17   sc_rmsd=1.77   parent=mpnn-048-s2
```

### 2.2 14/15 近通过（单规则失败，28 条）

```
psp-gen2b01spech1131-P112L         fail=interface_hydrophobicity ipsae=0.6815    sc_rmsd=3.35   hyd=42.31   parent=gen2-b01_spec_h11_31
psp-gen2b01spech1131-P52V          fail=interface_hydrophobicity ipsae=0.600547  sc_rmsd=3.26   hyd=44.0    parent=gen2-b01_spec_h11_31
psp-if131-P108L                    fail=interface_hydrophobicity ipsae=0.6694    sc_rmsd=2.42   hyd=42.86   parent=if1-31
psp-if131-P53L                     fail=ipsae                  ipsae=0.530497  sc_rmsd=3.26   hyd=48.0    parent=if1-31
psp-if131-S57I                     fail=ipsae                  ipsae=0.536047  sc_rmsd=1.88   hyd=50.0    parent=if1-31
psp-if160-P112L                    fail=ipsae                  ipsae=0.5245    sc_rmsd=3.9    hyd=52.0    parent=if1-60
psp-if160-P52V                     fail=ipsae                  ipsae=0.572626  sc_rmsd=2.39   hyd=52.0    parent=if1-60
psp-if160-P53V                     fail=sc_rmsd                ipsae=0.624424  sc_rmsd=7.17   hyd=50.0    parent=if1-60
psp-if160-P54V                     fail=ipsae                  ipsae=0.582033  sc_rmsd=3.0    hyd=52.17   parent=if1-60
psp-if160-S52L                     fail=interface_hydrophobicity ipsae=0.705871  sc_rmsd=3.63   hyd=44.0    parent=if1-60
psp-if160-S53L                     fail=ipsae                  ipsae=0.513085  sc_rmsd=2.7    hyd=54.17   parent=if1-60
psp-mpnn001s2-P106L                fail=ipsae                  ipsae=0.5733    sc_rmsd=3.0    hyd=50.0    parent=mpnn-001-s2
psp-mpnn001s2-P52V                 fail=ipsae                  ipsae=0.446139  sc_rmsd=4.82   hyd=54.17   parent=mpnn-001-s2
psp-mpnn001s2-S52L                 fail=ipsae                  ipsae=0.525457  sc_rmsd=5.18   hyd=46.43   parent=mpnn-001-s2
psp-mpnn031s2-P57M                 fail=external_ptm           ipsae=0.63756   sc_rmsd=5.7    hyd=47.37   parent=mpnn-031-s2
psp-mpnn048s2-S106V                fail=ipsae                  ipsae=0.564     sc_rmsd=3.52   hyd=47.37   parent=mpnn-048-s2
rp-gen2b01spech1131-d1             fail=ipsae                  ipsae=0.5622    sc_rmsd=3.27   hyd=52.0    parent=gen2-b01_spec_h11_31
rp-gen2b01spech1131-d2             fail=sc_rmsd                ipsae=0.6992    sc_rmsd=8.93   hyd=50.0    parent=gen2-b01_spec_h11_31
rp-gen2b01spech1131-t2             fail=sc_rmsd                ipsae=0.6956    sc_rmsd=6.84   hyd=50.0    parent=gen2-b01_spec_h11_31
rp-if131-d1                        fail=ipsae                  ipsae=0.5927    sc_rmsd=5.45   hyd=48.15   parent=if1-31
rp-if131-t1                        fail=ipsae                  ipsae=0.5496    sc_rmsd=3.55   hyd=52.38   parent=if1-31
rp-if160-d1                        fail=sc_rmsd                ipsae=0.7207    sc_rmsd=7.54   hyd=50.0    parent=if1-60
rp-mpnn001s2-d2                    fail=ipsae                  ipsae=0.4759    sc_rmsd=4.3    hyd=48.0    parent=mpnn-001-s2
rp-mpnn001s2-t1                    fail=ipsae                  ipsae=0.4658    sc_rmsd=4.38   hyd=52.0    parent=mpnn-001-s2
rp-mpnn001s2-t2                    fail=ipsae                  ipsae=0.4481    sc_rmsd=4.72   hyd=55.56   parent=mpnn-001-s2
rp-mpnn031s2-t1                    fail=ipsae                  ipsae=0.5818    sc_rmsd=2.56   hyd=62.5    parent=mpnn-031-s2
rp-mpnn041s2-d2                    fail=ipsae                  ipsae=0.5921    sc_rmsd=2.64   hyd=52.0    parent=mpnn-041-s2
rp-mpnn048s2-t1                    fail=ipsae                  ipsae=0.5435    sc_rmsd=2.2    hyd=60.87   parent=mpnn-048-s2
```

### 2.3 全部实测逐条官方指标与 failed_rules

| id | stream | failed_rules | ipsae | hyd | sc_rmsd | pdockq2 | iptm | ptm | pae | plddt | %ifcdr | hbonds | surf_hyd | shape | cdr3h | hotspot | parent | origin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| psp-gen2b01spech1131-P106L | reward-q1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity | 0.0 | 41.67 | 27.03 | 0.0138 | 0.19 | 0.66 | 11.3129 | 0.8407 | 0.7917 | 8.0 | 0.33 | 0.65 | 7 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-P53V | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.149646 | 54.55 | 13.42 | 0.0486 | 0.62 | 0.52 | 11.968117264893017 | 0.708268657675016 | 0.7727272727272727 | 11.0 | 0.33 | 0.74 | 8 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S100I | reward-q1 | ipsae,interface_hydrophobicity | 0.454 | 42.31 | 3.23 | 0.5661 | 0.82 | 0.84 | 4.377 | 0.9139 | 0.7692 | 13.0 | 0.34 | 0.69 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S108L | reward-q1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp,interface_hbonds | 0.0 | 62.5 | 47.05 | 0.0118 | 0.14 | 0.63 | 12.9941 | 0.8506 | 0.875 | 2.0 | 0.32 | 0.51 | 2 | False | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S52L | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity | 0.0 | 60.87 | 23.45 | 0.0101 | 0.13 | 0.39 | 18.488201025530888 | 0.5242241976893454 | 0.4782608695652174 | 5.0 | 0.47 | 0.69 | 1 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-if131-P106L | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity,interface_hydrophobicity | 0.0 | 33.33 | 25.64 | 0.0117 | 0.17 | 0.41 | 17.51 | 0.5568 | 0.4167 | 11.0 | 0.42 | 0.66 | 0 | True | if1-31 | new-parent-singlepoint |
| psp-if131-P57M | reward-q1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity | 0.0 | 40.74 | 25.36 | 0.0147 | 0.25 | 0.67 | 11.291132647856319 | 0.8388412820512821 | 0.7407407407407407 | 9.0 | 0.32 | 0.7 | 3 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S100I | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.2924 | 51.85 | 12.21 | 0.0967 | 0.74 | 0.62 | 10.4988 | 0.7168 | 0.7407 | 11.0 | 0.33 | 0.64 | 5 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S108M | reward-q1 | ipsae,interface_hydrophobicity | 0.5853 | 44.44 | 2.93 | 0.6384 | 0.85 | 0.87 | 4.1992 | 0.9074 | 0.7778 | 14.0 | 0.31 | 0.71 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S57I | reward-q1 | ipsae | 0.536047 | 50.0 | 1.88 | 0.5879 | 0.83 | 0.85 | 4.291368895809284 | 0.9114049999999999 | 0.75 | 15.0 | 0.31 | 0.68 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if160-P112L | reward-q1 | ipsae | 0.5245 | 52.0 | 3.9 | 0.4133 | 0.83 | 0.84 | 4.4488 | 0.903 | 0.76 | 13.0 | 0.35 | 0.73 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-P52V | reward-q1 | ipsae | 0.572626 | 52.0 | 2.39 | 0.5026 | 0.81 | 0.87 | 4.160321082445166 | 0.9067304347826086 | 0.76 | 14.0 | 0.35 | 0.7 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-P57V | reward-q1 | PASS15 | 0.734296 | 52.0 | 2.04 | 0.7845 | 0.9 | 0.9 | 3.3298289886976833 | 0.9301619078520441 | 0.8 | 14.0 | 0.36 | 0.71 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S106V | reward-q1 | external_iptm,ipsae | 0.3656 | 57.89 | 5.2 | 0.4542 | 0.73 | 0.83 | 4.7588 | 0.9053 | 0.7368 | 11.0 | 0.38 | 0.66 | 4 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S54L | reward-q1 | sc_rmsd,pdockq2,external_iptm,external_ptm,ipsae | 0.201535 | 45.45 | 9.16 | 0.096 | 0.64 | 0.76 | 7.001414803081962 | 0.843702140077821 | 0.9545454545454546 | 12.0 | 0.35 | 0.7 | 5 | True | if1-60 | new-parent-singlepoint |
| psp-mpnn001s2-P105I | reward-q1 | PASS15 | 0.7442 | 48.0 | 2.81 | 0.788 | 0.89 | 0.9 | 3.2351 | 0.933 | 0.76 | 14.0 | 0.33 | 0.74 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-P109M | reward-q1 | PASS15 | 0.71 | 45.83 | 2.9 | 0.7455 | 0.88 | 0.89 | 3.4244 | 0.9269 | 0.75 | 17.0 | 0.32 | 0.77 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-P57L | reward-q1 | PASS15 | 0.687691 | 50.0 | 2.91 | 0.7273 | 0.87 | 0.89 | 3.4695347526108082 | 0.9276457985888391 | 0.7916666666666666 | 14.0 | 0.33 | 0.73 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S105V | reward-q1 | PASS15 | 0.7439 | 50.0 | 2.77 | 0.7819 | 0.89 | 0.9 | 3.2528 | 0.9323 | 0.7917 | 15.0 | 0.31 | 0.73 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S109L | reward-q1 | PASS15 | 0.707397 | 45.83 | 3.01 | 0.7514 | 0.88 | 0.89 | 3.411978845069666 | 0.9293511210762331 | 0.75 | 18.0 | 0.32 | 0.75 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P108L | reward-q1 | PASS15 | 0.747 | 47.83 | 2.17 | 0.7846 | 0.9 | 0.89 | 3.6093 | 0.9218 | 0.8261 | 16.0 | 0.31 | 0.72 | 7 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P57M | reward-q1 | external_ptm | 0.63756 | 47.37 | 5.7 | 0.3483 | 0.86 | 0.77 | 5.6249107358586805 | 0.8636207073954983 | 1.0 | 9.0 | 0.35 | 0.73 | 5 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S105M | reward-q1 | PASS15 | 0.7028 | 54.55 | 2.47 | 0.757 | 0.88 | 0.89 | 3.4242 | 0.9298 | 0.8182 | 13.0 | 0.32 | 0.74 | 6 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S109V | reward-q1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts | 0.2485 | 47.06 | 37.07 | 0.1468 | 0.66 | 0.68 | 8.6827 | 0.8006 | 1.0 | 6.0 | 0.4 | 0.67 | 0 | False | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S57I | reward-q1 | PASS15 | 0.777023 | 57.14 | 2.41 | 0.8051 | 0.9 | 0.9 | 3.077830277322881 | 0.936129967845659 | 0.8571428571428571 | 13.0 | 0.33 | 0.76 | 6 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P108V | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp | 0.0 | 60.0 | 50.05 | 0.0121 | 0.2 | 0.45 | 15.5077 | 0.6768 | 0.6 | 5.0 | 0.4 | 0.59 | 2 | False | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P54L | reward-q1 | PASS15 | 0.706723 | 46.15 | 2.46 | 0.728 | 0.89 | 0.89 | 3.4675508067330667 | 0.9280067140090381 | 0.7692307692307693 | 11.0 | 0.34 | 0.74 | 6 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S100V | reward-q1 | PASS15 | 0.6053 | 47.83 | 3.97 | 0.508 | 0.86 | 0.84 | 4.7866 | 0.8899 | 0.7826 | 9.0 | 0.35 | 0.73 | 6 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S108L | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 57.14 | 28.7 | 0.0122 | 0.17 | 0.6 | 12.777886654675294 | 0.7963486782720826 | 0.8571428571428571 | 7.0 | 0.34 | 0.61 | 6 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P106L | reward-q1 | PASS15 | 0.6691 | 50.0 | 2.7 | 0.7393 | 0.87 | 0.89 | 3.6099 | 0.9251 | 0.75 | 17.0 | 0.33 | 0.76 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P52V | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_ptm,external_pae,ipsae | 0.4446 | 50.0 | 6.24 | 0.1655 | 0.82 | 0.6 | 10.9339 | 0.7292 | 0.7273 | 12.0 | 0.37 | 0.66 | 6 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P57M | reward-q1 | PASS15 | 0.741829 | 50.0 | 2.69 | 0.8163 | 0.9 | 0.9 | 3.343469623345593 | 0.9293000643915001 | 0.7916666666666666 | 19.0 | 0.32 | 0.73 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S105M | reward-q1 | PASS15 | 0.6691 | 50.0 | 2.55 | 0.7395 | 0.87 | 0.88 | 3.6827 | 0.9227 | 0.75 | 15.0 | 0.29 | 0.73 | 6 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S54V | reward-q1 | sc_rmsd,pdockq2,external_plddt,external_ptm,external_pae,ipsae | 0.47194 | 52.17 | 9.03 | 0.1563 | 0.83 | 0.61 | 11.010695589143333 | 0.7150460399227302 | 0.8695652173913043 | 16.0 | 0.35 | 0.71 | 8 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P106L | reward-q1 | PASS15 | 0.6821 | 45.45 | 2.64 | 0.7355 | 0.86 | 0.89 | 3.5371 | 0.9308 | 0.8182 | 13.0 | 0.36 | 0.75 | 7 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P56V | reward-q1 | PASS15 | 0.7764 | 47.83 | 2.28 | 0.802 | 0.9 | 0.9 | 3.138841311176139 | 0.9349341918866709 | 0.782608695652174 | 19.0 | 0.36 | 0.78 | 7 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S100V | reward-q1 | PASS15 | 0.7512 | 48.0 | 2.02 | 0.7986 | 0.89 | 0.9 | 3.3085 | 0.9309 | 0.76 | 13.0 | 0.36 | 0.77 | 6 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S108L | reward-q1 | PASS15 | 0.738352 | 45.0 | 1.78 | 0.7585 | 0.89 | 0.89 | 3.34208972052941 | 0.9301490990990992 | 0.95 | 13.0 | 0.37 | 0.8 | 6 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S53V | reward-q1 | PASS15 | 0.774243 | 46.15 | 1.78 | 0.7745 | 0.91 | 0.9 | 3.3725657064619186 | 0.9219133462282398 | 0.7692307692307693 | 16.0 | 0.36 | 0.76 | 7 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-gen2b01spech1131-P112L | reward-q2 | interface_hydrophobicity | 0.6815 | 42.31 | 3.35 | 0.6872 | 0.88 | 0.88 | 3.4433 | 0.9293 | 0.7692 | 13.0 | 0.32 | 0.67 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-P52V | reward-q2 | interface_hydrophobicity | 0.600547 | 44.0 | 3.26 | 0.5878 | 0.86 | 0.87 | 4.0490805122285165 | 0.9131927424534361 | 0.76 | 13.0 | 0.33 | 0.71 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-P57I | reward-q2 | ipsae,interface_hydrophobicity | 0.496498 | 41.67 | 3.85 | 0.4728 | 0.82 | 0.85 | 4.380871969717308 | 0.9088079640333976 | 0.8333333333333334 | 12.0 | 0.32 | 0.66 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S106V | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp | 0.0 | 50.0 | 51.9 | 0.015 | 0.15 | 0.65 | 11.8023 | 0.8543 | 0.9167 | 4.0 | 0.32 | 0.43 | 0 | False | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-if131-P102M | reward-q2 | PASS15 | 0.6422 | 52.17 | 2.15 | 0.6527 | 0.87 | 0.87 | 4.0298 | 0.9119 | 0.7826 | 13.0 | 0.3 | 0.67 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if131-P53L | reward-q2 | ipsae | 0.530497 | 48.0 | 3.26 | 0.5419 | 0.83 | 0.85 | 4.569693146124728 | 0.9017811659192826 | 0.76 | 11.0 | 0.33 | 0.67 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S106V | reward-q2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity | 0.0 | 41.67 | 24.01 | 0.0095 | 0.12 | 0.39 | 18.4037 | 0.5052 | 0.4167 | 8.0 | 0.38 | 0.57 | 2 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S53V | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 47.62 | 10.56 | 0.0178 | 0.27 | 0.64 | 11.379035678810169 | 0.8186478846153846 | 0.8571428571428571 | 10.0 | 0.32 | 0.71 | 4 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S99M | reward-q2 | ipsae,interface_hydrophobicity | 0.3573 | 39.13 | 5.25 | 0.3472 | 0.77 | 0.83 | 5.0531 | 0.8979 | 0.9565 | 12.0 | 0.28 | 0.7 | 8 | True | if1-31 | new-parent-singlepoint |
| psp-if160-P108A | reward-q2 | PASS15 | 0.7705 | 48.15 | 2.17 | 0.8179 | 0.91 | 0.9 | 3.163 | 0.9337 | 0.7778 | 15.0 | 0.34 | 0.75 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-P54V | reward-q2 | ipsae | 0.582033 | 52.17 | 3.0 | 0.4333 | 0.86 | 0.85 | 4.70909286155333 | 0.8810738481505517 | 0.8695652173913043 | 12.0 | 0.37 | 0.73 | 5 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S100I | reward-q2 | PASS15 | 0.7282 | 54.17 | 2.04 | 0.7806 | 0.9 | 0.9 | 3.3365 | 0.9303 | 0.7917 | 14.0 | 0.36 | 0.74 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S112V | reward-q2 | PASS15 | 0.7012 | 48.0 | 2.38 | 0.6844 | 0.89 | 0.88 | 3.5919 | 0.9221 | 0.8 | 15.0 | 0.34 | 0.74 | 7 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S53L | reward-q2 | ipsae | 0.513085 | 54.17 | 2.7 | 0.5313 | 0.83 | 0.85 | 4.296918038068136 | 0.9090402075226978 | 0.7916666666666666 | 15.0 | 0.34 | 0.72 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-mpnn001s2-P108V | reward-q2 | PASS15 | 0.685 | 50.0 | 2.33 | 0.746 | 0.88 | 0.88 | 3.5226 | 0.9266 | 0.7917 | 14.0 | 0.34 | 0.75 | 7 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-P53L | reward-q2 | PASS15 | 0.68976 | 48.0 | 3.09 | 0.7141 | 0.88 | 0.89 | 3.5138043974334883 | 0.9239244558258644 | 0.76 | 13.0 | 0.33 | 0.72 | 5 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S100V | reward-q2 | PASS15 | 0.6441 | 50.0 | 2.58 | 0.6766 | 0.85 | 0.87 | 3.7679 | 0.9206 | 0.7917 | 14.0 | 0.35 | 0.74 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S108L | reward-q2 | PASS15 | 0.673182 | 52.17 | 2.46 | 0.7234 | 0.87 | 0.88 | 3.5986925823512044 | 0.9266054987212278 | 0.782608695652174 | 12.0 | 0.33 | 0.76 | 7 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P106L | reward-q2 | pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.0541 | 52.0 | 2.15 | 0.0635 | 0.49 | 0.73 | 8.2917 | 0.8505 | 0.8 | 12.0 | 0.34 | 0.71 | 6 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P53L | reward-q2 | PASS15 | 0.660424 | 52.17 | 2.5 | 0.6563 | 0.87 | 0.86 | 4.040172890547397 | 0.9126847686375321 | 0.782608695652174 | 13.0 | 0.33 | 0.72 | 7 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S100V | reward-q2 | PASS15 | 0.7543 | 54.55 | 2.12 | 0.7975 | 0.9 | 0.89 | 3.3267 | 0.9298 | 0.8636 | 13.0 | 0.33 | 0.77 | 6 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S108V | reward-q2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 0.0 | 52.94 | 34.01 | 0.0113 | 0.24 | 0.44 | 15.4595 | 0.6883 | 1.0 | 4.0 | 0.38 | 0.63 | 1 | False | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S53V | reward-q2 | PASS15 | 0.735093 | 50.0 | 2.11 | 0.7448 | 0.89 | 0.88 | 3.68958092834707 | 0.9210706752411575 | 0.7916666666666666 | 16.0 | 0.3 | 0.72 | 7 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P106L | reward-q2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0127 | 50.0 | 19.32 | 0.0351 | 0.35 | 0.53 | 12.5216 | 0.7013 | 0.8333 | 8.0 | 0.35 | 0.74 | 11 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P52V | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 52.0 | 8.55 | 0.0145 | 0.31 | 0.63 | 11.684453273913395 | 0.8003305806451613 | 0.76 | 9.0 | 0.37 | 0.69 | 5 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S106V | reward-q2 | PASS15 | 0.6347 | 48.0 | 2.06 | 0.6862 | 0.84 | 0.87 | 3.9426 | 0.918 | 0.76 | 13.0 | 0.33 | 0.77 | 7 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S99L | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 47.62 | 6.51 | 0.0144 | 0.2 | 0.63 | 11.9207 | 0.8221 | 0.7143 | 13.0 | 0.32 | 0.67 | 4 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P54L | reward-q2 | sc_rmsd,external_plddt,external_ptm,ipsae | 0.564522 | 52.0 | 10.94 | 0.3622 | 0.85 | 0.7 | 7.910998952992026 | 0.7942476833976834 | 0.76 | 12.0 | 0.38 | 0.76 | 6 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S100V | reward-q2 | PASS15 | 0.7449 | 52.17 | 2.63 | 0.7889 | 0.9 | 0.9 | 3.3411 | 0.9281 | 0.7391 | 17.0 | 0.31 | 0.76 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S108L | reward-q2 | PASS15 | 0.736 | 45.0 | 2.33 | 0.7755 | 0.9 | 0.89 | 3.3696 | 0.9278 | 0.9 | 15.0 | 0.31 | 0.77 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S53V | reward-q2 | sc_rmsd,pdockq2,external_ptm,ipsae,interface_hydrophobicity | 0.550483 | 42.86 | 10.27 | 0.2182 | 0.84 | 0.76 | 6.237805041746087 | 0.8545281390856406 | 0.9047619047619048 | 14.0 | 0.37 | 0.7 | 5 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P105L | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp | 0.0 | 61.54 | 42.64 | 0.0148 | 0.17 | 0.63 | 11.8355 | 0.8368 | 0.9231 | 5.0 | 0.38 | 0.59 | 4 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P53L | reward-q2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_hydrophobicity | 0.0 | 36.36 | 54.9 | 0.0104 | 0.1 | 0.4 | 16.906690112486242 | 0.658032087628866 | 0.9090909090909091 | 4.0 | 0.36 | 0.63 | 0 | False | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S106V | reward-q2 | ipsae | 0.564 | 47.37 | 3.52 | 0.5842 | 0.86 | 0.85 | 4.3204 | 0.9073 | 0.9474 | 16.0 | 0.36 | 0.79 | 6 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S52L | reward-q2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.015058 | 50.0 | 19.35 | 0.0322 | 0.42 | 0.7 | 9.21427420870359 | 0.8398231016731016 | 0.8 | 8.0 | 0.36 | 0.67 | 5 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S99L | reward-q2 | PASS15 | 0.7038 | 52.17 | 1.77 | 0.7614 | 0.88 | 0.88 | 3.5949 | 0.9262 | 0.7826 | 14.0 | 0.34 | 0.76 | 7 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-gen2b01spech1131-P108V | reward-q3 | PASS15 | 0.6966 | 45.83 | 4.01 | 0.6405 | 0.88 | 0.87 | 3.5873 | 0.924 | 0.8333 | 12.0 | 0.35 | 0.7 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-P54I | reward-q3 | ipsae,interface_hydrophobicity | 0.580626 | 44.44 | 3.89 | 0.639 | 0.86 | 0.87 | 3.854551800048324 | 0.9206910083493898 | 0.7777777777777778 | 13.0 | 0.34 | 0.73 | 6 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S102L | reward-q3 | PASS15 | 0.621 | 52.17 | 3.21 | 0.7407 | 0.87 | 0.88 | 3.4892 | 0.9303 | 0.8261 | 9.0 | 0.33 | 0.75 | 6 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S112V | reward-q3 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity | 0.0114 | 39.13 | 4.26 | 0.0213 | 0.29 | 0.68 | 10.4749 | 0.8365 | 0.7391 | 11.0 | 0.31 | 0.63 | 5 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-gen2b01spech1131-S53L | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp,surface_hydrophobicity | 0.0 | 50.0 | 28.09 | 0.0093 | 0.09 | 0.37 | 18.707092807860615 | 0.5485720154043645 | 0.6 | 7.0 | 0.43 | 0.53 | 3 | True | gen2-b01_spec_h11_31 | new-parent-singlepoint |
| psp-if131-P108L | reward-q3 | interface_hydrophobicity | 0.6694 | 42.86 | 2.42 | 0.6955 | 0.87 | 0.87 | 3.9327 | 0.912 | 0.9048 | 13.0 | 0.31 | 0.69 | 7 | True | if1-31 | new-parent-singlepoint |
| psp-if131-P28I | reward-q3 | PASS15 | 0.641758 | 46.15 | 2.76 | 0.69 | 0.86 | 0.88 | 3.8957609600257728 | 0.9122617157490397 | 0.7692307692307693 | 11.0 | 0.3 | 0.72 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if131-P52V | reward-q3 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp,interface_hydrophobicity | 0.0 | 28.57 | 23.78 | 0.013 | 0.19 | 0.62 | 12.281462589599721 | 0.8070933418693982 | 0.6666666666666666 | 8.0 | 0.34 | 0.58 | 3 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S102I | reward-q3 | PASS15 | 0.6052 | 46.15 | 1.64 | 0.6534 | 0.84 | 0.87 | 3.9603 | 0.9141 | 0.7692 | 14.0 | 0.31 | 0.7 | 6 | True | if1-31 | new-parent-singlepoint |
| psp-if131-S52L | reward-q3 | sc_rmsd,ipsae | 0.51475 | 45.83 | 9.09 | 0.3641 | 0.84 | 0.82 | 5.344546162313082 | 0.8786476007677543 | 0.9166666666666666 | 13.0 | 0.35 | 0.68 | 8 | True | if1-31 | new-parent-singlepoint |
| psp-if160-P106L | reward-q3 | PASS15 | 0.6994 | 47.83 | 2.34 | 0.7297 | 0.88 | 0.89 | 3.5513 | 0.9246 | 0.8261 | 12.0 | 0.35 | 0.73 | 7 | True | if1-60 | new-parent-singlepoint |
| psp-if160-P53V | reward-q3 | sc_rmsd | 0.624424 | 50.0 | 7.17 | 0.3892 | 0.86 | 0.85 | 4.636937904373271 | 0.8853288773523685 | 0.9 | 9.0 | 0.37 | 0.76 | 5 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S108V | reward-q3 | PASS15 | 0.7015 | 52.0 | 1.97 | 0.7304 | 0.89 | 0.89 | 3.4996 | 0.9272 | 0.8 | 13.0 | 0.34 | 0.75 | 6 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S52L | reward-q3 | interface_hydrophobicity | 0.705871 | 44.0 | 3.63 | 0.596 | 0.88 | 0.88 | 3.804808182770007 | 0.9159455901426719 | 0.8 | 11.0 | 0.34 | 0.72 | 5 | True | if1-60 | new-parent-singlepoint |
| psp-if160-S99M | reward-q3 | sc_rmsd,interface_hydrophobicity | 0.6721 | 42.31 | 6.4 | 0.5569 | 0.87 | 0.88 | 3.7706 | 0.9149 | 0.7692 | 12.0 | 0.34 | 0.73 | 5 | True | if1-60 | new-parent-singlepoint |
| psp-mpnn001s2-P106L | reward-q3 | ipsae | 0.5733 | 50.0 | 3.0 | 0.6091 | 0.82 | 0.86 | 4.0906 | 0.9169 | 0.75 | 21.0 | 0.34 | 0.78 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-P52V | reward-q3 | ipsae | 0.446139 | 54.17 | 4.82 | 0.4361 | 0.81 | 0.84 | 4.645021342854841 | 0.9062247600767753 | 0.75 | 12.0 | 0.34 | 0.74 | 5 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S106V | reward-q3 | PASS15 | 0.6597 | 52.17 | 2.85 | 0.6961 | 0.85 | 0.88 | 3.6919 | 0.9232 | 0.7826 | 18.0 | 0.33 | 0.77 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S52L | reward-q3 | ipsae | 0.525457 | 46.43 | 5.18 | 0.4674 | 0.82 | 0.85 | 4.455716931998174 | 0.9083313299232736 | 0.75 | 11.0 | 0.33 | 0.71 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn001s2-S99M | reward-q3 | PASS15 | 0.6779 | 48.0 | 2.21 | 0.7142 | 0.88 | 0.88 | 3.575 | 0.9238 | 0.76 | 12.0 | 0.33 | 0.73 | 6 | True | mpnn-001-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P109L | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 47.37 | 34.12 | 0.011 | 0.23 | 0.44 | 15.7207 | 0.6807 | 0.9474 | 7.0 | 0.36 | 0.65 | 1 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P28V | reward-q3 | PASS15 | 0.721718 | 50.0 | 2.57 | 0.7657 | 0.89 | 0.89 | 3.628620902574566 | 0.9233992292870906 | 0.8181818181818182 | 15.0 | 0.31 | 0.71 | 7 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-P52V | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 53.33 | 29.72 | 0.01 | 0.09 | 0.44 | 15.719589787645306 | 0.6692985228002568 | 0.8666666666666667 | 5.0 | 0.34 | 0.65 | 8 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S106V | reward-q3 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot | 0.0 | 52.94 | 23.43 | 0.0142 | 0.17 | 0.63 | 12.0805 | 0.8336 | 0.7059 | 7.0 | 0.37 | 0.72 | 2 | False | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn031s2-S52L | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 54.17 | 17.2 | 0.0143 | 0.34 | 0.42 | 14.895830760557331 | 0.6535290757381259 | 0.8333333333333334 | 11.0 | 0.35 | 0.7 | 7 | True | mpnn-031-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P105I | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0126 | 45.45 | 12.79 | 0.0182 | 0.35 | 0.61 | 11.6323 | 0.7912 | 0.8636 | 9.0 | 0.37 | 0.62 | 5 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-P109L | reward-q3 | PASS15 | 0.7169 | 45.83 | 2.03 | 0.7395 | 0.89 | 0.88 | 3.6497 | 0.9221 | 0.75 | 12.0 | 0.33 | 0.72 | 7 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S105V | reward-q3 | PASS15 | 0.6422 | 47.83 | 3.8 | 0.571 | 0.85 | 0.87 | 4.1182 | 0.9063 | 0.8261 | 9.0 | 0.32 | 0.74 | 5 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S109V | reward-q3 | PASS15 | 0.709956 | 45.83 | 2.04 | 0.7412 | 0.89 | 0.88 | 3.6772772423420763 | 0.9224611757105943 | 0.75 | 10.0 | 0.32 | 0.75 | 6 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn035s2-S52L | reward-q3 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.015436 | 47.37 | 10.01 | 0.0308 | 0.48 | 0.65 | 10.257588123171093 | 0.8196767246937459 | 0.9473684210526315 | 11.0 | 0.32 | 0.65 | 5 | True | mpnn-035-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P108V | reward-q3 | PASS15 | 0.7365 | 50.0 | 2.54 | 0.7885 | 0.9 | 0.89 | 3.3879 | 0.9288 | 0.75 | 12.0 | 0.33 | 0.75 | 6 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-P53L | reward-q3 | PASS15 | 0.7064 | 52.17 | 2.53 | 0.7456 | 0.89 | 0.89 | 3.5837 | 0.9227 | 0.7391 | 13.0 | 0.32 | 0.75 | 6 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S106V | reward-q3 | PASS15 | 0.7118 | 48.0 | 2.52 | 0.7964 | 0.88 | 0.89 | 3.5 | 0.9274 | 0.8 | 19.0 | 0.31 | 0.73 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S52L | reward-q3 | PASS15 | 0.714718 | 48.0 | 2.35 | 0.7409 | 0.88 | 0.89 | 3.549622808666004 | 0.9223776349614395 | 0.76 | 18.0 | 0.32 | 0.76 | 7 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn041s2-S57I | reward-q3 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hbonds | 0.0 | 54.55 | 44.19 | 0.0151 | 0.18 | 0.61 | 12.107527718864935 | 0.8074102382485512 | 1.0 | 2.0 | 0.33 | 0.62 | 3 | True | mpnn-041-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P108V | reward-q3 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_hbonds,interface_hydrophobicity | 0.0145 | 42.86 | 34.1 | 0.0407 | 0.5 | 0.74 | 9.1122 | 0.8906 | 0.9286 | 2.0 | 0.36 | 0.63 | 1 | False | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P52V | reward-q3 | sc_rmsd,pdockq2,external_plddt,external_ptm,external_pae,ipsae,interface_hydrophobicity | 0.460369 | 44.44 | 15.14 | 0.1916 | 0.83 | 0.62 | 10.417353485999625 | 0.7325911139729555 | 0.9444444444444444 | 11.0 | 0.38 | 0.78 | 5 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-P57M | reward-q3 | PASS15 | 0.605536 | 52.17 | 2.52 | 0.6535 | 0.82 | 0.88 | 3.7990254771940184 | 0.9194644745325598 | 0.7391304347826086 | 15.0 | 0.36 | 0.75 | 6 | True | mpnn-048-s2 | new-parent-singlepoint |
| psp-mpnn048s2-S105M | reward-q3 | PASS15 | 0.7445 | 52.17 | 2.5 | 0.7811 | 0.89 | 0.9 | 3.2477 | 0.9332 | 0.7826 | 13.0 | 0.33 | 0.76 | 6 | True | mpnn-048-s2 | new-parent-singlepoint |
| rp-gen2b01spech1131-d3 | reward-reuse-1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity | 0.0 | 71.43 | 41.8 | 0.0114 | 0.21 | 0.45 | 15.8427 | 0.5598 | 0.3214 | 5.0 | 0.42 | 0.69 | 0 | False | gen2-b01_spec_h11_31 | historical-reuse |
| rp-if131-d2 | reward-reuse-1 | pdockq2,external_iptm,external_ptm,ipsae | 0.0983 | 57.89 | 3.37 | 0.0842 | 0.57 | 0.75 | 7.5405 | 0.8635 | 0.9474 | 10.0 | 0.31 | 0.6 | 5 | True | if1-31 | historical-reuse |
| rp-if131-t2 | reward-reuse-1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp | 0.0 | 53.85 | 32.03 | 0.015 | 0.16 | 0.62 | 12.194 | 0.8014 | 0.8462 | 3.0 | 0.37 | 0.54 | 5 | True | if1-31 | historical-reuse |
| rp-if160-d1 | reward-reuse-1 | sc_rmsd | 0.7207 | 50.0 | 7.54 | 0.6647 | 0.89 | 0.89 | 3.4898 | 0.9246 | 0.7692 | 10.0 | 0.36 | 0.75 | 5 | True | if1-60 | historical-reuse |
| rp-if160-t1 | reward-reuse-1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 78.57 | 29.19 | 0.0143 | 0.15 | 0.62 | 12.2609 | 0.7969 | 0.7857 | 3.0 | 0.4 | 0.72 | 7 | True | if1-60 | historical-reuse |
| rp-mpnn001s2-d3 | reward-reuse-1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 50.0 | 31.78 | 0.0098 | 0.11 | 0.37 | 18.0901 | 0.553 | 0.6667 | 5.0 | 0.38 | 0.6 | 8 | True | mpnn-001-s2 | historical-reuse |
| rp-mpnn031s2-d3 | reward-reuse-1 | PASS15 | 0.7683 | 54.55 | 2.19 | 0.8013 | 0.9 | 0.89 | 3.2835 | 0.9309 | 0.8182 | 12.0 | 0.34 | 0.75 | 6 | True | mpnn-031-s2 | historical-reuse |
| rp-mpnn035s2-d2 | reward-reuse-1 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae | 0.0 | 47.83 | 17.56 | 0.0134 | 0.21 | 0.62 | 12.1391 | 0.8139 | 0.8696 | 9.0 | 0.35 | 0.67 | 5 | True | mpnn-035-s2 | historical-reuse |
| rp-mpnn035s2-t2 | reward-reuse-1 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae | 0.1315 | 47.37 | 16.8 | 0.0869 | 0.61 | 0.64 | 9.8003 | 0.7815 | 0.8947 | 10.0 | 0.35 | 0.66 | 6 | True | mpnn-035-s2 | historical-reuse |
| rp-mpnn041s2-t1 | reward-reuse-1 | PASS15 | 0.719 | 56.52 | 2.87 | 0.684 | 0.9 | 0.88 | 3.8078 | 0.9098 | 0.7391 | 18.0 | 0.34 | 0.78 | 7 | True | mpnn-041-s2 | historical-reuse |
| rp-mpnn048s2-d2 | reward-reuse-1 | PASS15 | 0.6117 | 54.17 | 2.1 | 0.6851 | 0.85 | 0.87 | 3.939 | 0.9206 | 0.7917 | 14.0 | 0.35 | 0.75 | 7 | True | mpnn-048-s2 | historical-reuse |
| rp-mpnn048s2-t2 | reward-reuse-1 | PASS15 | 0.6953 | 60.87 | 1.88 | 0.7328 | 0.87 | 0.89 | 3.5788 | 0.9257 | 0.7826 | 16.0 | 0.37 | 0.76 | 7 | True | mpnn-048-s2 | historical-reuse |
| rp-gen2b01spech1131-d2 | reward-reuse-2 | sc_rmsd | 0.6992 | 50.0 | 8.93 | 0.4969 | 0.89 | 0.83 | 4.7265 | 0.8802 | 0.95 | 13.0 | 0.33 | 0.75 | 5 | True | gen2-b01_spec_h11_31 | historical-reuse |
| rp-gen2b01spech1131-t2 | reward-reuse-2 | sc_rmsd | 0.6956 | 50.0 | 6.84 | 0.584 | 0.89 | 0.87 | 3.9499 | 0.9125 | 0.8636 | 9.0 | 0.37 | 0.7 | 5 | True | gen2-b01_spec_h11_31 | historical-reuse |
| rp-if131-d1 | reward-reuse-2 | ipsae | 0.5927 | 48.15 | 5.45 | 0.3467 | 0.84 | 0.83 | 4.8011 | 0.8918 | 0.8889 | 11.0 | 0.33 | 0.67 | 8 | True | if1-31 | historical-reuse |
| rp-if131-t1 | reward-reuse-2 | ipsae | 0.5496 | 52.38 | 3.55 | 0.4137 | 0.84 | 0.84 | 4.9118 | 0.8842 | 0.9524 | 8.0 | 0.34 | 0.74 | 7 | True | if1-31 | historical-reuse |
| rp-if160-d3 | reward-reuse-2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,surface_hydrophobicity | 0.0 | 73.91 | 24.41 | 0.012 | 0.22 | 0.44 | 16.2673 | 0.5355 | 0.4783 | 6.0 | 0.41 | 0.7 | 5 | True | if1-60 | historical-reuse |
| rp-mpnn001s2-d2 | reward-reuse-2 | ipsae | 0.4759 | 48.0 | 4.3 | 0.4958 | 0.8 | 0.84 | 4.4197 | 0.9097 | 0.8 | 9.0 | 0.34 | 0.7 | 5 | True | mpnn-001-s2 | historical-reuse |
| rp-mpnn001s2-t2 | reward-reuse-2 | ipsae | 0.4481 | 55.56 | 4.72 | 0.4314 | 0.8 | 0.82 | 4.9242 | 0.8981 | 0.7407 | 10.0 | 0.34 | 0.73 | 5 | True | mpnn-001-s2 | historical-reuse |
| rp-mpnn031s2-d2 | reward-reuse-2 | PASS15 | 0.686 | 59.09 | 2.21 | 0.7189 | 0.87 | 0.87 | 3.6702 | 0.9231 | 0.8636 | 13.0 | 0.35 | 0.73 | 7 | True | mpnn-031-s2 | historical-reuse |
| rp-mpnn031s2-t2 | reward-reuse-2 | PASS15 | 0.709 | 58.33 | 2.68 | 0.7134 | 0.89 | 0.88 | 3.7514 | 0.9203 | 0.7917 | 15.0 | 0.36 | 0.69 | 5 | True | mpnn-031-s2 | historical-reuse |
| rp-mpnn035s2-t1 | reward-reuse-2 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_hydrophobicity | 0.0 | 36.84 | 25.98 | 0.0129 | 0.22 | 0.63 | 12.1515 | 0.8083 | 0.7368 | 7.0 | 0.36 | 0.68 | 2 | True | mpnn-035-s2 | historical-reuse |
| rp-mpnn041s2-d3 | reward-reuse-2 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr | 0.0 | 60.0 | 29.57 | 0.0111 | 0.2 | 0.42 | 17.71 | 0.4915 | 0.3 | 4.0 | 0.36 | 0.6 | 0 | False | mpnn-041-s2 | historical-reuse |
| rp-mpnn048s2-t1 | reward-reuse-2 | ipsae | 0.5435 | 60.87 | 2.2 | 0.5634 | 0.82 | 0.85 | 4.3201 | 0.9115 | 0.7826 | 14.0 | 0.36 | 0.75 | 7 | True | mpnn-048-s2 | historical-reuse |
| rp-gen2b01spech1131-d1 | reward-reuse-3 | ipsae | 0.5622 | 52.0 | 3.27 | 0.6422 | 0.85 | 0.86 | 3.8344 | 0.9241 | 0.8 | 10.0 | 0.34 | 0.72 | 6 | True | gen2-b01_spec_h11_31 | historical-reuse |
| rp-gen2b01spech1131-t1 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_ptm,external_pae,ipsae | 0.3108 | 63.64 | 10.1 | 0.0522 | 0.76 | 0.51 | 13.671 | 0.6528 | 0.8636 | 8.0 | 0.38 | 0.67 | 8 | True | gen2-b01_spec_h11_31 | historical-reuse |
| rp-if131-d3 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr | 0.0 | 45.83 | 25.63 | 0.0102 | 0.19 | 0.39 | 18.5084 | 0.4887 | 0.3333 | 10.0 | 0.36 | 0.7 | 0 | False | if1-31 | historical-reuse |
| rp-if160-d2 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,cdr3_hotspot_contacts,percent_interface_cdr | 0.0 | 66.67 | 44.95 | 0.012 | 0.2 | 0.44 | 16.5564 | 0.5122 | 0.3333 | 3.0 | 0.4 | 0.69 | 0 | True | if1-60 | historical-reuse |
| rp-if160-t2 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,interface_shape_comp | 0.0 | 52.94 | 47.09 | 0.0123 | 0.18 | 0.43 | 15.7964 | 0.6163 | 0.7647 | 4.0 | 0.39 | 0.55 | 2 | False | if1-60 | historical-reuse |
| rp-mpnn001s2-t1 | reward-reuse-3 | ipsae | 0.4658 | 52.0 | 4.38 | 0.5059 | 0.8 | 0.84 | 4.4434 | 0.9073 | 0.8 | 9.0 | 0.35 | 0.68 | 5 | True | mpnn-001-s2 | historical-reuse |
| rp-mpnn031s2-t1 | reward-reuse-3 | ipsae | 0.5818 | 62.5 | 2.56 | 0.5627 | 0.85 | 0.86 | 4.1358 | 0.9094 | 0.75 | 13.0 | 0.38 | 0.78 | 6 | True | mpnn-031-s2 | historical-reuse |
| rp-mpnn035s2-d3 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp | 0.0 | 46.15 | 42.13 | 0.0097 | 0.09 | 0.4 | 16.7004 | 0.6101 | 0.9231 | 4.0 | 0.36 | 0.45 | 1 | True | mpnn-035-s2 | historical-reuse |
| rp-mpnn041s2-d2 | reward-reuse-3 | ipsae | 0.5921 | 52.0 | 2.64 | 0.6379 | 0.85 | 0.87 | 4.1051 | 0.9138 | 0.76 | 17.0 | 0.34 | 0.78 | 7 | True | mpnn-041-s2 | historical-reuse |
| rp-mpnn041s2-t2 | reward-reuse-3 | PASS15 | 0.7705 | 58.33 | 2.53 | 0.7984 | 0.9 | 0.9 | 3.2804 | 0.9293 | 0.75 | 17.0 | 0.34 | 0.76 | 7 | True | mpnn-041-s2 | historical-reuse |
| rp-mpnn048s2-d3 | reward-reuse-3 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr,interface_shape_comp | 0.0 | 50.0 | 46.98 | 0.01 | 0.11 | 0.39 | 18.4529 | 0.4899 | 0.4375 | 3.0 | 0.39 | 0.58 | 1 | False | mpnn-048-s2 | historical-reuse |

## 3. 失败规则直方图与卡点分析

```
ipsae                        80
sc_rmsd                      57
external_ptm                 55
pdockq2                      53
external_pae                 50
external_iptm                49
external_plddt               31
interface_hydrophobicity     21
binder_near_hotspot          13
interface_shape_comp         11
percent_interface_cdr        9
cdr3_hotspot_contacts        8
surface_hydrophobicity       5
interface_hbonds             3
```
- **ipsae 仍是第一瓶颈（80 次）**：失败里 28 条的 `sc_rmsd<6` 但 `ipsae` 0.44–0.59，只差 0.01–0.16。
- **`sc_rmsd` 崩溃是最具破坏性的失败（57 次）**：一旦姿态漂到 10–47 Å，`ipsae` 同时→0（pdockq2→0.01），整条候选作废。
- **hyd 基本已被单点策略解决**：`interface_hydrophobicity` 仅 21 次失败（且多为 `P52V/P112L/P108L` 这类把界面疏水**推过头或改塌**的少数位点）。
- **母本单点（psp）通过率最高**：8 个母本逐条统计（eval/pass）：gen2-b01_spec_h11_31 2/14, if1-31 3/15, if1-60 6/15, mpnn-001-s2 11/14, mpnn-031-s2 7/15, mpnn-035-s2 6/13, mpnn-041-s2 9/14, mpnn-048-s2 8/14。
- 规律：**同一母本换单点，`ipsae` 可在 0.0–0.77 之间剧烈摆动**（例：`mpnn-031-s2` 上 `P108L`→0.747 过，`P109L`→0.0 崩；
  `if1-31` 上 `P102M`→0.642 过，`P106L`/`S99M` 崩）。因此「在已过门母本上枚举单点、用 reward 实测挑 ipsae」是可行且高产的路线。

## 4. 未完成（incomplete，`pending_candidates`）

本 lane 队列共 **452 条候选**，冻结时仍有 **303 条 pending**（reward-q1=102、reward-q2=103、reward-q3=98），
**全部记为 incomplete**：结构都已落盘（`parent-sp/`、`sp-designs/`、`ipsae-designs/`、`sample/`），
可用同一 `--output` 续跑 `run_stream.sh <none> <idx>`（reward 会从 `pending_candidates` 继续，已算过的不重算）。
未测候选包含 psp 尾部、`res`（119 条 ProteinMPNN 重采样，仅测到极少数）、`sp-*` 与 `ips-*` 两条 14/15 定向池的大部。

## 5. 环境问题

- GPU 严重不足：8 张卡与本 run 的 route-A lane 及并发 run 共享，`minimum_free_gpu_mb=20000`，本 lane 多数时段仅同时拿到 1–3 张；
  早期两条流长时间 `waiting_gpu`，round-2 起再次被挤到等待（q2 attempt-05 曾 `gpu=None`）。这是未测完的主因。
- 单条 reward 约 2.5–3.5 min（AF3 ~40–50 s + ANARCII numbering + PyRosetta relax/InterfaceAnalyzer 对齐）；4 CPU 共享时更慢。
- runbook 教训：`nohup python3 - <<'PY'` 的后台 heredoc 曾静默不执行；后台任务用 `setsid` + 独立脚本文件更稳。

## 6. 下一步建议

1. 用 `run_stream.sh` 续跑 `reward-q1/2/3`，优先把 **200 条 `psp-*`（母本单点）** 里未测的 100+ 条测完——这是本批通过率最高的家族。
2. 对 §2.2 的 14/15 近通过（尤其 ipsae 0.55–0.60 的 `rp-if131-d1`、`rp-gen2b01spech1131-d1`、`rp-mpnn041s2-d2`、`rp-mpnn031s2-t1`）
   **继续换单点而不是叠点**：本 lane 已证明单点可控、叠点极易把 `sc_rmsd` 打崩。
3. 避开已坍塌的位点（`P106L`@gen2b01/if131、`P109L`@031、`P108V`@048、`P105L`@048 等）。
4. 给 `res`（119 条 seed ProteinMPNN 重采样）留 GPU 验证「换起点的重采样能否稳定过 ipsae」。

## 7. 证据路径

- lane 级汇总（机器可读）：`workers/route-b-conservative/summary.json`（官方 report 数字原样引用）
- 逐条 markdown 表：`workers/route-b-conservative/report_table.md`（生成脚本 `build_summary.py`/`build_report.py`）
- 官方 reward 输出：`workers/route-b-conservative/reward-{reuse-1,reuse-2,reuse-3,q1,q2,q3}/reward-report.json` 与 `metrics.json`
- 设计结构：`reuse/`（35）、`parent-sp/`（200）、`sp-designs/`（70）、`ipsae-designs/`（70）、`sample/`（119）、`r3/`（60，含 `seed-wt-h11` 对照）
- 设计/排序脚本与作业表：`run_designs_psp.sh`、`run_designs_sp.sh`、`run_designs_ipsae.sh`、`design_jobs_*.txt`、
  `prescreen_pool.py`、`prescreen_*_designs.json`、`parent_sp_variants.json`、`singlepoint_variants.json`、`run_stream.sh`
- 历史来源（只读）：`$PRE/workers/cons-b-repair/{variants,sample,prescreen,reward-repair}`、`$PRE/workers/shared/aggregate.json`

## 8. 纪律说明

- 所有设计结构**先于**评分存在（`tools.py design` → 落盘 → 才 reward），未把 AF3 预测回填成设计。
- 提交 reward 的 PDB 均为单 model、A 链抗原在前、B 链 binder 在后、B 序列与候选一致（本 lane 已逐条校验）。
- 未启动任何下级智能体；只写本 lane 目录；历史 run 只读。
- 收尾时已确认本 lane 自行启动的进程全部停止（见 `result.md` 末尾说明）。
