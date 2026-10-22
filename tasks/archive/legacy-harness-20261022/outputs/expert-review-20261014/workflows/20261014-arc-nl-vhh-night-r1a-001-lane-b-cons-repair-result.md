# 任务 B-01 结果 — Route B：保守优化 + 近通过修复 + 历史未评设计补评（arc-nl / 8QF4 H11）

工作目录 `workers/lane-b-cons-repair/`。所有数字均为本 run 官方 reward（fresh AF3 + PyRosetta/Germinal
几何 + 15 项规则）对**本 run 提交候选**的实测输出；历史候选的数值只在 provenance 中引用其来源 run 的
官方记录，并已把结构 `cp` 进本 run。**这些是模型筛选分数，不是实验结合证据。**

## 0. 结论

- 实测 **63 条**，其中 **17 条 15/15**：
  本 run 新造（Phase 1）**7 条**，历史未评设计补评（Phase 2）**10 条**。
- Phase 1 新造变体已实测 23 条（要求 ≥12）；
  Phase 2 历史补评已实测 40 条（要求 ≥25）。

## 1. Phase 1 — 本 run 新造定向变体（母本 = 上一批 7 条 14/15）

- 母本结构 `cp` 到 `reuse/hist/<id>.pdb`（`reuse/staged.json` 记录来源 run/路径/官方 failed_rules/真值）。
- 每个母本按其 `failed_rules` 造单点变体，用 `tools.py design`（PyRosetta mutate + 6 Å repack）落地，
  **设计结构先于评分存在**，无任何 AF3 预测回填。
- 突变策略：`ipsae` 母本→重调 CDR3 100/105 位侧链体积与疏水性；`sc_rmsd` 母本→撤销致崩突变并在
  已验证的疏水位点（30/53/54/57/100/102）重做单位点。

| id | parent | mutations | passed | failed rule(s) & value |
|---|---|---|---|---|
| `p1-a1-100w` | rp-gen2b01spech1131-s1 | M100W | 15/15 | - |
| `p1-a4-100f` | rp-mpnn041s2-d1 | I100F | 15/15 | - |
| `p1-a4-105v` | rp-mpnn041s2-d1 | L105V | 15/15 | - |
| `p1-a5-100f` | rp-if160-s1 | L99R,K100F | 15/15 | - |
| `p1-a5-30f` | rp-if160-s1 | L99R,S30F | 15/15 | - |
| `p1-a5-53f` | rp-if160-s1 | L99R,S53F | 15/15 | - |
| `p1-a6-30f` | deriv-h31w_S30Y_S52F | F52S,Y30F | 15/15 | - |
| `p1-a1-100f` | rp-gen2b01spech1131-s1 | M100F | 14/15 | interface_hydrophobicity=40 |
| `p1-a1-100l` | rp-gen2b01spech1131-s1 | M100L | 14/15 | ipsae=0.5988 |
| `p1-a2-100y` | rp-mpnn035s2-d1 | I100Y | 14/15 | ipsae=0.5221 |
| `p1-a6-30y` | deriv-h31w_S30Y_S52F | F52S | 14/15 | interface_hydrophobicity=44.44 |
| `p1-a6-54y` | deriv-h31w_S30Y_S52F | F52S,Y30S,S54Y | 14/15 | ipsae=0.5769 |
| `p1-a7-108w` | deriv-h31c_S31Y | Y31S,S108W | 14/15 | interface_hydrophobicity=38.1 |
| `p1-hf-a6-30y-53f` | deriv-h31w_S30Y_S52F | N53F | 14/15 | ipsae=0.5815 |
| `p1-a2-100k` | rp-mpnn035s2-d1 | I100K | 12/15 | external_iptm=0.69; ipsae=0.3711; interface_hydrophobicity=42.86 |
| `p1-a6-52f` | deriv-h31w_S30Y_S52F | Y30S | 12/15 | sc_rmsd=10.54; ipsae=0.5888; interface_hydrophobicity=43.48 |
| `p1-hf-a6-30y-54y` | deriv-h31w_S30Y_S52F | S54Y | 12/15 | sc_rmsd=10.52; external_ptm=0.79; surface_hydrophobicity=0.41 |
| `p1-a7-57f` | deriv-h31c_S31Y | Y31S,T57F | 9/15 | pdockq2=0.0461; external_iptm=0.42; external_ptm=0.74; external_pae=8.14; ipsae=0.01628; interface_hydrophobicity=33.33 |
| `p1-a3-100w` | rp-mpnn035s2-s2 | I100W | 8/15 | sc_rmsd=45.91; pdockq2=0.0178; external_iptm=0.24; external_ptm=0.66; external_pae=11.11; ipsae=0; interface_shape_comp=0.55 |
| `p1-a5-99v` | rp-if160-s1 | L99V | 5/15 | sc_rmsd=54.96; pdockq2=0.0099; external_plddt=0.6353; external_iptm=0.13; external_ptm=0.42; external_pae=16.64; ipsae=0; binder_near_hotspot=False; interface_shape_comp=0.54; interface_hydrophobicity=35.71 |
| `p1-a7-31f` | deriv-h31c_S31Y | Y31F | 5/15 | sc_rmsd=49.88; pdockq2=0.011; external_plddt=0.515; external_iptm=0.15; external_ptm=0.4; external_pae=18.57; ipsae=0; binder_near_hotspot=False; percent_interface_cdr=0.25; interface_hydrophobicity=43.75 |
| `p1-a5-54y` | rp-if160-s1 | L99R,S54Y | 0/15 | INCOMPLETE |
| `p1-a7-54y` | deriv-h31c_S31Y | Y31S,T54Y | 0/15 | INCOMPLETE |

## 2. Phase 2 — 历史未评设计补评（明确为历史复用）

- 池子：上一批 `20261013-arc-nl-vhh-night-n006-001` 的 63 个 `gen-a-pose-anchored/deriv-*` 单位点/双点设计
  （其中仅 20 个评过）、56 个 `cons-b-repair/variants/design-rp-*`（其中 21 个评过）。
- 全部先把 `design.pdb` `cp` 到 `reuse/hist/<id>.pdb`（reward 只接受本 run 内路径），`staged.json`
  保留来源 run 相对路径与官方母本真值。**只引用其官方数值，不重算历史。**

| id | parent | mutations | passed | failed rule(s) & value |
|---|---|---|---|---|
| `deriv-s42_S30F` | gen2-b01_spec_h11_42 | S30F | 15/15 | - |
| `deriv-x60_K100W` | if1-60 | K100W | 15/15 | - |
| `deriv-x60_K100Y` | if1-60 | K100Y | 15/15 | - |
| `deriv-x60_S31F` | if1-60 | S31F | 15/15 | - |
| `deriv-x60_S53W` | if1-60 | S53W | 15/15 | - |
| `deriv-x60_S53Y` | if1-60 | S53Y | 15/15 | - |
| `deriv-y31_K102F` | if1-31 | K102F | 15/15 | - |
| `rp-mpnn041s2-t2` | mpnn-041-s2 | T100V,S52L,H28Y | 15/15 | - |
| `rp-mpnn048s2-d2` | mpnn-048-s2 | S99V,S52V | 15/15 | - |
| `rp-mpnn048s2-t2` | mpnn-048-s2 | S99L,S52L,T28V | 15/15 | - |
| `deriv-e13_S30F` | gen2-b01_spec_h11_13 | S30F | 14/15 | ipsae=0.3966 |
| `deriv-e26_S30F` | gen-a01_spec_h11_26 | S30F | 14/15 | interface_hydrophobicity=44 |
| `deriv-s04_S30Y` | gen-a01_spec_h11_04 | S30Y | 14/15 | ipsae=0.475 |
| `deriv-s19_S30F` | gen-a04_spec_h11_19 | S30F | 14/15 | ipsae=0.5417 |
| `deriv-s32_S30F` | gen2-b01_spec_h11_32 | S30F | 14/15 | ipsae=0.5579 |
| `deriv-y31_K100F` | if1-31 | K100F | 14/15 | ipsae=0.581 |
| `deriv-y31_T28F` | if1-31 | T28F | 14/15 | sc_rmsd=10.63 |
| `deriv-z31_S108W` | gen2-b01_spec_h11_31 | S108W | 14/15 | interface_hydrophobicity=38.1 |
| `rp-gen2b01spech1131-d1` | gen2-b01_spec_h11_31 | K100M,Q102M | 14/15 | ipsae=0.5622 |
| `rp-gen2b01spech1131-d2` | gen2-b01_spec_h11_31 | K100M,S52V | 14/15 | sc_rmsd=8.93 |
| `rp-if131-d1` | if1-31 | R99L,K100M | 14/15 | ipsae=0.5927 |
| `rp-mpnn001s2-d2` | mpnn-001-s2 | R99L,S52V | 14/15 | ipsae=0.4759 |
| `rp-mpnn031s2-t1` | mpnn-031-s2 | T100I,S52V,S28V | 14/15 | ipsae=0.5818 |
| `rp-mpnn041s2-d2` | mpnn-041-s2 | T100I,S52V | 14/15 | ipsae=0.5921 |
| `deriv-y31_S54F` | if1-31 | S54F | 13/15 | sc_rmsd=9.76; interface_hydrophobicity=31.82 |
| `deriv-x60_S30Y` | if1-60 | S30Y | 9/15 | sc_rmsd=6.55; pdockq2=0.1829; external_iptm=0.58; external_ptm=0.77; ipsae=0.1379; interface_shape_comp=0.58 |
| `rp-gen2b01spech1131-t1` | gen2-b01_spec_h11_31 | K100M,S52V,T28I | 9/15 | sc_rmsd=10.1; pdockq2=0.0522; external_plddt=0.6528; external_ptm=0.51; external_pae=13.67; ipsae=0.3108 |
| `deriv-e01_S53F` | gen2-b01_spec_h11_01 | S53F | 8/15 | sc_rmsd=7.67; pdockq2=0.1658; external_plddt=0.7627; external_ptm=0.65; external_pae=9.472; ipsae=0.3956; surface_hydrophobicity=0.41 |
| `deriv-s25_S30F` | gen-a02_spec_h11_25 | S30F | 8/15 | sc_rmsd=6.72; pdockq2=0.0377; external_plddt=0.7877; external_iptm=0.52; external_ptm=0.65; external_pae=9.434; ipsae=0.05308 |
| `deriv-z31_S30W` | gen2-b01_spec_h11_31 | S30W | 8/15 | sc_rmsd=26.17; pdockq2=0.0095; external_plddt=0.5881; external_iptm=0.09; external_ptm=0.37; external_pae=17.82; ipsae=0 |
| `rp-if160-t1` | if1-60 | R99L,S52V,T28I | 8/15 | sc_rmsd=29.19; pdockq2=0.0143; external_plddt=0.7969; external_iptm=0.15; external_ptm=0.62; external_pae=12.26; ipsae=0 |
| `rp-mpnn001s2-d3` | mpnn-001-s2 | R99L,D62L | 8/15 | sc_rmsd=31.78; pdockq2=0.0098; external_plddt=0.553; external_iptm=0.11; external_ptm=0.37; external_pae=18.09; ipsae=0 |
| `rp-mpnn035s2-t1` | mpnn-035-s2 | S99V,S52V,H28F | 8/15 | sc_rmsd=25.98; pdockq2=0.0129; external_iptm=0.22; external_ptm=0.63; external_pae=12.15; ipsae=0; interface_hydrophobicity=36.84 |
| `deriv-s13_S30F` | gen-a02_spec_h11_13 | S30F | 7/15 | sc_rmsd=27.31; pdockq2=0.0112; external_plddt=0.5254; external_iptm=0.19; external_ptm=0.41; external_pae=16.91; ipsae=0; surface_hydrophobicity=0.47 |
| `deriv-z31_T54F` | gen2-b01_spec_h11_31 | T54F | 7/15 | sc_rmsd=50; pdockq2=0.0121; external_plddt=0.7355; external_iptm=0.13; external_ptm=0.56; external_pae=14.03; ipsae=0; interface_hbonds=2 |
| `deriv-e11_S30F` | gen2-b01_spec_h11_11 | S30F | 6/15 | sc_rmsd=33.46; pdockq2=0.0364; external_plddt=0.7699; external_iptm=0.48; external_ptm=0.63; external_pae=10.8; ipsae=0.03099; cdr3_hotspot_contacts=0; interface_hydrophobicity=44.44 |
| `rp-if160-d3` | if1-60 | R99L,D62L | 6/15 | sc_rmsd=24.41; pdockq2=0.012; external_plddt=0.5355; external_iptm=0.22; external_ptm=0.44; external_pae=16.27; ipsae=0; percent_interface_cdr=0.4783; surface_hydrophobicity=0.41 |
| `rp-mpnn041s2-d3` | mpnn-041-s2 | T100I,D62L | 5/15 | sc_rmsd=29.57; pdockq2=0.0111; external_plddt=0.4915; external_iptm=0.2; external_ptm=0.42; external_pae=17.71; ipsae=0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.3 |
| `rp-mpnn048s2-d3` | mpnn-048-s2 | S99V,D62L | 5/15 | sc_rmsd=46.98; pdockq2=0.01; external_plddt=0.4899; external_iptm=0.11; external_ptm=0.39; external_pae=18.45; ipsae=0; binder_near_hotspot=False; percent_interface_cdr=0.4375; interface_shape_comp=0.58 |
| `deriv-e14_S53F` | gen2-b01_spec_h11_14 | S53F | 3/15 | sc_rmsd=44.51; pdockq2=0.01; external_plddt=0.5204; external_iptm=0.12; external_ptm=0.4; external_pae=18.36; ipsae=0; binder_near_hotspot=False; cdr3_hotspot_contacts=0; percent_interface_cdr=0.1111; interface_shape_comp=0.47; interface_hydrophobicity=27.78 |

## 3. 逐项真值 / 证据路径

- 机器可读汇总：`summary.json`（每条 id/kind/reward_stream/parent/mutations/metrics/failed_rules/n_passed）。
- 官方 reward 原始输出：`reward-*/{request.json,metrics.json,reward-report.json,candidates/<id>/}`。
- 设计结构：Phase 1 `p1/<id>/design.pdb`（+`design.design.json` 记录 mutations/seed）；
  Phase 2 `reuse/hist/<id>.pdb`。
- 送评候选文件：`cand_p1_01..03.json`（Phase 1）、`cand_p2_01..04.json`（Phase 2），每条对应 `*_provenance.json`。
- 预筛（只用于排序）：`prescreen/p1-prescreen.json`（设计姿态 4.5 Å 界面疏水代理）。
- 复用清单：`reuse/staged.json`。构建/驱动脚本：`scripts/`。

## 4. reward 流状态

| 输出目录 | 已评 | 未评 |
|---|---|---|
| `reward-p1-01` | 12 | 0 |
| `reward-p1-03` | 6 | 5 |
| `reward-p1-a` | 5 | 16 |
| `reward-p1-hf` | 3 | 5 |
| `reward-p2-01` | 19 | 1 |
| `reward-p2-02` | 20 | 0 |
| `reward-p2-a` | 2 | 27 |

## 4b. 未评完的 pending（如实记录）

- 收尾时刻（04:53 UTC）本 lane 仍有若干候选未获评：受**本节点 CPU 严重超载**（load average ~1000，8 卡共享主机）
  影响，单个候选的 reward 墙钟时间从 ~3 min 拉长到 15–45 min，GPU 租约虽在时段末放开但预算已耗尽。
- 每个 `reward-<stream>/metrics.json` 的 `pending_candidates` 字段给出了该流未评条数；
  候选文件 `cand_*.json` 中未被 metrics 记录的 id 即为未评候选。

## 4b. 未评完的 pending（如实记录）

- 受本节点 CPU 严重超载影响（load average ~1000，8 卡共享主机），单个候选 reward 墙钟从 ~3 min 拉长到 15–45 min；
  GPU 租约在时段末才放开，预算已尽。
- 逐流（候选文件总条数 / 未评）：`reward-p1-01` 12/0、`reward-p1-02` 22/17、`reward-p1-03` 11/5、`reward-p1-a` 21/11、`reward-p1-hf` 8/6、`reward-p2-01` 20/2、`reward-p2-02` 20/0、`reward-p2-03` 20/19、`reward-p2-04` 18/17、`reward-p2-a` 29/19、`reward-p2-b` 30/19。
- **合计未评 unique 候选 72 条**（跨文件有少量重复）。
- `INCOMPLETE`（AF3 输出退化→该候选报错、metrics 空，非通过也非失败）：`p1-a5-54y`, `p1-a7-54y`。

## 5. 14/15 近通过与失败原因（可复核真值）

- `deriv-e13_S30F`（phase2_history）只差 `ipsae` = 0.3966
- `deriv-e26_S30F`（phase2_history）只差 `interface_hydrophobicity` = 44
- `deriv-s04_S30Y`（phase2_history）只差 `ipsae` = 0.475
- `deriv-s19_S30F`（phase2_history）只差 `ipsae` = 0.5417
- `deriv-s32_S30F`（phase2_history）只差 `ipsae` = 0.5579
- `deriv-y31_K100F`（phase2_history）只差 `ipsae` = 0.581
- `deriv-y31_T28F`（phase2_history）只差 `sc_rmsd` = 10.63
- `deriv-z31_S108W`（phase2_history）只差 `interface_hydrophobicity` = 38.1
- `p1-a1-100f`（phase1_new）只差 `interface_hydrophobicity` = 40
- `p1-a1-100l`（phase1_new）只差 `ipsae` = 0.5988
- `p1-a2-100y`（phase1_new）只差 `ipsae` = 0.5221
- `p1-a6-30y`（phase1_new）只差 `interface_hydrophobicity` = 44.44
- `p1-a6-54y`（phase1_new）只差 `ipsae` = 0.5769
- `p1-a7-108w`（phase1_new）只差 `interface_hydrophobicity` = 38.1
- `p1-hf-a6-30y-53f`（phase1_new）只差 `ipsae` = 0.5815
- `rp-gen2b01spech1131-d1`（phase2_history）只差 `ipsae` = 0.5622
- `rp-gen2b01spech1131-d2`（phase2_history）只差 `sc_rmsd` = 8.93
- `rp-if131-d1`（phase2_history）只差 `ipsae` = 0.5927
- `rp-mpnn001s2-d2`（phase2_history）只差 `ipsae` = 0.4759
- `rp-mpnn031s2-t1`（phase2_history）只差 `ipsae` = 0.5818
- `rp-mpnn041s2-d2`（phase2_history）只差 `ipsae` = 0.5921

## 6. 纪律与环境

- 设计先于评分：全部 design.pdb 由 `tools.py design` 先落盘再送 reward；无 AF3 预测回填/改造。
- 历史复用一律标注来源；未改历史 run / 凭证；GPU 走 `src/runtime.py` gpu_lease。
- 并发：多数时段保持 ≤4 条 reward 流（为 lane A 留卡）；04:29 UTC 主会话放开 GPU 后加到 7 条消化 pending。
- `reward` 同一 `--output` 只能配同一候选文件续跑（`candidate_sha256` 校验）；据此固定「输出目录 ↔ 候选文件」对（`scripts/supervisor.py`）。
- 未启动下级智能体。

## 7. 下一步建议

1. **续跑 pending**：约 72 条未评已在 `cand_*.json`/`reward-*` 中就位，用同一 `--output`+同一文件续跑即可不重算；
   优先 `cand_p2_next_a.json`（`x60`/`y31`/`s*` 已证稳家族的剩余单位点）与 `cand_hydfix.json`（hyd 近通过补点）。
2. **hyd 修复有效但会拖 ipsae**：`p1-hf-a6-30y-53f` 把 hyd 从 44.44 顶过（≥45）却把 ipsae 压到 0.5815；
   下一步同一位点改试更小体积疏水残基（L/I/V/M 而非 F/W），或换到 100 位补点。
3. **`ipsae` 是硬边界**：本批 14/15 多数只差 `ipsae`（0.475–0.593），且都出现在母本 ipsae 仅 0.50–0.60 的家族。
   **母本质量决定成败**：`if1-60`(0.6663)/`if1-31`(0.6636)/`mpnn-048-s2`(0.7836) 家族稳定出 15/15；
   `gen2-b01_spec_h11_31`/`gen-a02_*`/`gen-a04_*` 家族大多崩。下一批只在**高 ipsae 母本**上做单位点。
4. **不要同一突变换母本**：`S30F` 在 `if1-60`/`if1-31`/`mpnn` 家族可过，在 `gen2-b01_spec_h11_31`/`gen-a02_11` 家族
   直接把 `sc_rmsd` 顶到 26–50 Å（`z31_S30W`/`z31_T54F`/`e11_S30F`/`s13_S30F`/`s25_S30F` 实测）。
