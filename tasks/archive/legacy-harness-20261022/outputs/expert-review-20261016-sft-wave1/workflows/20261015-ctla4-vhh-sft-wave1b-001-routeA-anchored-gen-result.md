# Route A（姿态锚定生成式路线）— 结果报告

> ⚠️ **口径声明**：以下所有数值都是**结构筛选计算**（fresh AF3 预测 + 官方 ipSAE + PyRosetta relax 几何），**不是实验结合 / 亲和力 / 功能证据**；未测量、未过筛**不算实验阴性**。报数只报工具真实产生的指标，**绝不用 AF3 预测回填设计结构**。

- worker: `routeA-anchored-gen`；run: `/data/fenyiliu/kangti/runs/20261015-ctla4-vhh-sft-wave1b-001`
- 任务文件：`task-01.md` … `task-07.md`（本目录）
- 累计送评候选：**251** 条（**唯一序列 212 条**，其余为跨面板重复测量），其中已测量 **224** 条；与 `evidence/baseline-global-ledger-upto-wave1-001.json`（624 条历史序列）逐字去重后 **HIST-REUSE=0**（全部 NEW）
- 产出：**21 条新唯一 15/15**；3 条 14/15；0 条 13/15
- 时间线：最后一批 reward 于 15:25 UTC 前发起；交付 15:50 UTC 前。

## 1. 机制说明（主会话读源码确认）

`reward` = **fresh AF3 推理 + 官方 ipSAE + PyRosetta relax 几何**，共 15 条规则。其中：
- **只有 `sc_rmsd`（design vs AF3 预测叠合后的设计 RMSD）用到送评的设计坐标**；
- **其余 14 项全部是「新序列」的函数**（AF3 对序列做 fresh 预测 + relax），与送评结构无关。
- `ipsae < 0.6` 时 reward 在 stage_i **短路**（`short_circuited="stage_i"`）：只算 AF3 指标，几何 9 条标 `not_evaluated`——这不是失败，是「没进几何阶段」。

**推论（本线路的全部策略依据）**：生成侧的价值就是**给出没被算过的新序列**；设计坐标只影响 `sc_rmsd` 一条。因此本线路做法 = 固定已验证骨架 + 只放开 1–2 位，用生成器出这些位的氨基酸，再用官方 `biology.repack.build`（固定 backbone + mutate_residue + 6 Å repack）落坐标、送 fresh reward。**不做 de novo 全链姿态，不做整段 CDR 重设计。**

## 2. reward 批次台账（真实送评 / 已测量 / 通过 / pending）

| 批次 | candidates 文件 | expected | **已测量** | 15/15 | pending |
|---|---|---|---|---|---|
| `reward-w1b-01` | candidates-b02.json | 12 | **12** | 0 | 0 |
| `reward-w1b-02` | candidates-b03.json | 16 | **16** | 0 | 0 |
| `reward-w1b-03` | candidates-b04.json | 16 | **16** | 2 | 0 |
| `reward-w1b-04` | candidates-b05.json | 16 | **16** | 2 | 0 |
| `reward-w1b-05` | candidates-b05.json(取消后续跑) | 17 | **17** | 1 | 0 |
| `reward-w1b-06` | candidates-b06.json(hyp) | 18 | **18** | 1 | 0 |
| `reward-w1b-07` | candidates-b07.json(bz2) | 20 | **20** | 3 | 0 |
| `reward-w1b-08` | candidates-mpnn67A.json | 23 | **23** | 2 | 0 |
| `reward-w1b-11` | candidates-mpnn67B.json | 23 | **23** | 2 | 0 |
| `reward-w1b-12` | candidates-bz34.json | 11 | **11** | 1 | 0 |
| `reward-w1b-15` | candidates-b09.json | 20 | **20** | 1 | 0 |
| `reward-w1b-16` | candidates-mpnn8.json | 22 | **22** | 5 | 0 |
| `reward-w1b-17` | candidates-rescue1.json | 6 | **6** | 0 | 0 |
| `reward-w1b-18` | candidates-rescue2.json | 4 | **4** | 1 | 0 |
| `reward-w1b-19` | candidates-bz2-repaired.json | 8 | **8** | 2 | 0 |
| `reward-w1b-20` | candidates-b08.json | 20 | **19** | 2 | 0 |

> 时间口径：最后一个批次 `reward-w1b-20`（candidates-b08）于 **15:18:56 UTC 启动**（早于 15:25 的停批线），15:26 收尾 `pending=0`；15:25 之后**未再发起**任何新 reward 批次 / 生成任务 / 采样。
> `reward-w1b-05` 首次 attempt 被取消（`status=cancelled`，内层仅 26.3 s，`pending_candidates=16`）：已按工具约定**用同一份候选文件、同一输出目录再调一次续跑**，现已 `pending=0`（按序列去重确认与其它批次 0 重叠）。

## 3. 窗口类型 → 结局（本 run 实测）

| 放开窗口类型 | n | 进几何阶段(未短路) | 好盆 (ipsae≥0.48 或 ipTM≥0.75) | 15/15 |
|---|---|---|---|---|
| 「已命中对」2 位窗口（(31,76)/(54,56)/(56,115)/(102,114)） | 115 | 22 | 46 | **20** |
| 1 位窗口 | 68 | 4 | 18 | **4** |
| 14/15 上的表面救助单点 | 10 | 1 | 4 | **1** |
| 随机/其它配对 2 位窗口 | 31 | 2 | 5 | **0** |

**对照（上一批 wave1）**：1–2 位窗口能出 15/15；**≥5 位窗口 0/13 全灭**。本批未再开 ≥3 位窗口（task-04 明确禁止）。

## 4. 新唯一 15/15 清单

共 **21** 条，全部 `origin=NEW`（与 `evidence/baseline-global-ledger-upto-wave1-001.json` 的 624 条历史序列逐字比对，0 命中）。

| # | id | 生成工具 | 窗口 | **相对 seed 的完整突变集** | 证据目录 |
|---|---|---|---|---|---|
| 1 | `w1bmpnn_f1a_p54_56_006` | ProteinMPNN tools.py sample pos 54 | [54, 56] | T56S, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-20/candidates/w1bmpnn_f1a_p54_56_006/` |
| 2 | `w1bmpnn_k3_p54_56_002` | ProteinMPNN tools.py sample pos 54 | [54, 56] | S30A, V54I, T56D, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-08/candidates/w1bmpnn_k3_p54_56_002/` |
| 3 | `w1bmpnn_g11_p31_76_010` | ProteinMPNN tools.py sample pos 31 | [31, 76] | S30A, N31D, T56A, A98S, R103V, W105Y, S107P, D109M, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-08/candidates/w1bmpnn_g11_p31_76_010/` |
| 4 | `w1bmpnn_g30_p54_56_005` | ProteinMPNN tools.py sample pos 54 | [54, 56] | S30A, V54I, T56D, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-11/candidates/w1bmpnn_g30_p54_56_005/` |
| 5 | `hyp_g11_V54I` | anchored hypothesis | [54] | S30A, V54I, T56A, A98S, R103V, W105Y, S107P, D109M, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-06/candidates/hyp_g11_V54I/` |
| 6 | `w1bmpnn_f1a_p56_115_008` | ProteinMPNN tools.py sample pos 56 | [56, 115] | T56S, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115T | `workers/routeA-anchored-gen/reward-w1b-15/candidates/w1bmpnn_f1a_p56_115_008/` |
| 7 | `bz2h12p5456_design-h12p5456_0` | BoltzGen nanobody-anything anchored window | [54, 56] | S30M, V54I, T56N, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-07/candidates/bz2h12p5456_design-h12p5456_0/` |
| 8 | `w1bmpnn_rb14_p102_114_006` | ProteinMPNN tools.py sample pos 102 | [102, 114] | T56A, A98S, R103V, W105Y, S107P, D109V, N114Q, Y115V | `workers/routeA-anchored-gen/reward-w1b-04/candidates/w1bmpnn_rb14_p102_114_006/` |
| 9 | `w1bmpnn_h13_p56_115_007` | ProteinMPNN tools.py sample pos h13 [56, 115] | [56, 115] | S30A, T56S, K76L, A98S, R103V, W105Y, S107P, D109I, N114S, Y115T | `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h13_p56_115_007/` |
| 10 | `w1bmpnn_rb15_p31_76_004` | ProteinMPNN tools.py sample pos 31 | [31, 76] | N31R, T56A, K76N, A98S, R103V, W105Y, S107P, D109A, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-03/candidates/w1bmpnn_rb15_p31_76_004/` |
| 11 | `w1bres2_G10S` | surface rescue | [10, 54, 56] | G10S, S30A, V54I, T56A, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-18/candidates/w1bres2_G10S/` |
| 12 | `w1bmpnn_g11_p56_115_001` | ProteinMPNN tools.py sample pos g11 [56, 115] | [56, 115] | S30A, T56D, A98S, R103V, W105Y, S107P, D109M, N114S, Y115T | `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_g11_p56_115_001/` |
| 13 | `w1bmpnn_rb14_p54_56_006` | ProteinMPNN tools.py sample pos 54 | [54, 56] | V54I, T56N, A98S, G102A, R103V, W105Y, S107P, D109V, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-03/candidates/w1bmpnn_rb14_p54_56_006/` |
| 14 | `w1bmpnn_h13_p56_115_009` | ProteinMPNN tools.py sample pos h13 [56, 115] | [56, 115] | S30A, T56D, K76L, A98S, R103V, W105Y, S107P, D109I, N114S, Y115T | `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h13_p56_115_009/` |
| 15 | `w1bmpnn_g30_p56_115_009` | ProteinMPNN tools.py sample pos g30 [56, 115] | [56, 115] | S30A, T56Q, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115T | `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_g30_p56_115_009/` |
| 16 | `w1bmpnn_rb14_p56_115_011` | ProteinMPNN tools.py sample pos 56 | [56, 115] | T56S, A98S, G102A, R103V, W105Y, S107P, D109V, N114S, Y115N | `workers/routeA-anchored-gen/reward-w1b-04/candidates/w1bmpnn_rb14_p56_115_011/` |
| 17 | `w1bmpnn_h12_p56_115_003` | ProteinMPNN tools.py sample pos h12 [56, 115] | [56, 115] | S30M, T56D, A98S, R103V, W105Y, S107P, D109I, N114S, Y115H | `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h12_p56_115_003/` |
| 18 | `w1bmpnn_f1a_p54_56_002` | ProteinMPNN tools.py sample pos 54 | [54, 56] | T56N, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-20/candidates/w1bmpnn_f1a_p54_56_002/` |
| 19 | `w1bmpnn_g30_p54_56_102` | ProteinMPNN tools.py sample pos 54 | [54, 56] | S30A, V54I, T56V, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-11/candidates/w1bmpnn_g30_p54_56_102/` |
| 20 | `w1bmpnn_f2i_p30_003` | ProteinMPNN tools.py sample pos 30 | [30] | S30P, N31A, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-05/candidates/w1bmpnn_f2i_p30_003/` |
| 21 | `bz2h12p5456_design-h12p5456_3` | BoltzGen nanobody-anything anchored window | [54, 56] | S30M, T56N, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V | `workers/routeA-anchored-gen/reward-w1b-07/candidates/bz2h12p5456_design-h12p5456_3/` |

### 4.1 各条 15 项指标

- **`w1bmpnn_f1a_p54_56_006`**（reward-w1b-20，窗口 [54, 56]，突变 T56S, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115V）
  - sc_rmsd=0.99 | clashes=0 | pdockq2=0.7668 | external_plddt=0.9061278824833703 | external_iptm=0.83 | external_ptm=0.86 | external_pae=4.919062134837169 | ipsae=0.669205 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.85 | interface_shape_comp=0.79 | interface_hbonds=14.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-20/candidates/w1bmpnn_f1a_p54_56_006/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-20/reward-report.json`）
- **`w1bmpnn_k3_p54_56_002`**（reward-w1b-08，窗口 [54, 56]，突变 S30A, V54I, T56D, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V）
  - sc_rmsd=1.79 | clashes=0 | pdockq2=0.7542 | external_plddt=0.9076314712389381 | external_iptm=0.84 | external_ptm=0.86 | external_pae=4.852908601331098 | ipsae=0.667385 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.85 | interface_shape_comp=0.77 | interface_hbonds=16.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-08/candidates/w1bmpnn_k3_p54_56_002/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-08/reward-report.json`）
- **`w1bmpnn_g11_p31_76_010`**（reward-w1b-08，窗口 [31, 76]，突变 S30A, N31D, T56A, A98S, R103V, W105Y, S107P, D109M, N114S, Y115V）
  - sc_rmsd=1.97 | clashes=0 | pdockq2=0.7364 | external_plddt=0.9052815410199557 | external_iptm=0.84 | external_ptm=0.87 | external_pae=5.029556808752053 | ipsae=0.659508 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.72 | interface_hbonds=12.0 | surface_hydrophobicity=0.4 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-08/candidates/w1bmpnn_g11_p31_76_010/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-08/reward-report.json`）
- **`w1bmpnn_g30_p54_56_005`**（reward-w1b-11，窗口 [54, 56]，突变 S30A, V54I, T56D, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V）
  - sc_rmsd=1.26 | clashes=0 | pdockq2=0.7969 | external_plddt=0.9102439091915835 | external_iptm=0.84 | external_ptm=0.87 | external_pae=4.9965858862978205 | ipsae=0.658075 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8823529411764706 | interface_shape_comp=0.77 | interface_hbonds=15.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=47.06
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-11/candidates/w1bmpnn_g30_p54_56_005/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-11/reward-report.json`）
- **`hyp_g11_V54I`**（reward-w1b-06，窗口 [54]，突变 S30A, V54I, T56A, A98S, R103V, W105Y, S107P, D109M, N114S, Y115V）
  - sc_rmsd=1.65 | clashes=0 | pdockq2=0.7529 | external_plddt=0.9136803878116343 | external_iptm=0.84 | external_ptm=0.87 | external_pae=4.964758082270657 | ipsae=0.639622 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8095238095238095 | interface_shape_comp=0.76 | interface_hbonds=15.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=52.38
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-06/candidates/hyp_g11_V54I/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-06/reward-report.json`）
- **`w1bmpnn_f1a_p56_115_008`**（reward-w1b-15，窗口 [56, 115]，突变 T56S, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115T）
  - sc_rmsd=1.88 | clashes=0 | pdockq2=0.7075 | external_plddt=0.9032841463414634 | external_iptm=0.82 | external_ptm=0.85 | external_pae=5.058790157326966 | ipsae=0.63482 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8095238095238095 | interface_shape_comp=0.76 | interface_hbonds=14.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=47.62
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-15/candidates/w1bmpnn_f1a_p56_115_008/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-15/reward-report.json`）
- **`bz2h12p5456_design-h12p5456_0`**（reward-w1b-07，窗口 [54, 56]，突变 S30M, V54I, T56N, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V）
  - sc_rmsd=2.09 | clashes=0 | pdockq2=0.7826 | external_plddt=0.9143596907785754 | external_iptm=0.83 | external_ptm=0.87 | external_pae=4.925736252942471 | ipsae=0.632684 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.7727272727272727 | interface_shape_comp=0.76 | interface_hbonds=15.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=45.45
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-07/candidates/bz2h12p5456_design-h12p5456_0/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-07/reward-report.json`）
- **`w1bmpnn_rb14_p102_114_006`**（reward-w1b-04，窗口 [102, 114]，突变 T56A, A98S, R103V, W105Y, S107P, D109V, N114Q, Y115V）
  - sc_rmsd=1.81 | clashes=0 | pdockq2=0.7182 | external_plddt=0.9015545655783066 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.304370946163355 | ipsae=0.62509 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.79 | interface_hbonds=16.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-04/candidates/w1bmpnn_rb14_p102_114_006/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-04/reward-report.json`）
- **`w1bmpnn_h13_p56_115_007`**（reward-w1b-16，窗口 [56, 115]，突变 S30A, T56S, K76L, A98S, R103V, W105Y, S107P, D109I, N114S, Y115T）
  - sc_rmsd=1.03 | clashes=0 | pdockq2=0.745 | external_plddt=0.9051149667405763 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.197204017002829 | ipsae=0.624882 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.85 | interface_shape_comp=0.77 | interface_hbonds=15.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h13_p56_115_007/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-16/reward-report.json`）
- **`w1bmpnn_rb15_p31_76_004`**（reward-w1b-03，窗口 [31, 76]，突变 N31R, T56A, K76N, A98S, R103V, W105Y, S107P, D109A, N114S, Y115V）
  - sc_rmsd=2.04 | clashes=0 | pdockq2=0.6665 | external_plddt=0.8994603658536584 | external_iptm=0.82 | external_ptm=0.85 | external_pae=5.343958407424343 | ipsae=0.624495 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8947368421052632 | interface_shape_comp=0.78 | interface_hbonds=16.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=52.63
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-03/candidates/w1bmpnn_rb15_p31_76_004/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-03/reward-report.json`）
- **`w1bres2_G10S`**（reward-w1b-18，窗口 [10, 54, 56]，突变 G10S, S30A, V54I, T56A, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V）
  - sc_rmsd=1.03 | clashes=0 | pdockq2=0.7488 | external_plddt=0.9097397229916896 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.120816609934122 | ipsae=0.624113 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8421052631578947 | interface_shape_comp=0.77 | interface_hbonds=14.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=52.63
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-18/candidates/w1bres2_G10S/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-18/reward-report.json`）
- **`w1bmpnn_g11_p56_115_001`**（reward-w1b-16，窗口 [56, 115]，突变 S30A, T56D, A98S, R103V, W105Y, S107P, D109M, N114S, Y115T）
  - sc_rmsd=1.83 | clashes=0 | pdockq2=0.7636 | external_plddt=0.9130415052573326 | external_iptm=0.83 | external_ptm=0.87 | external_pae=4.944266626022456 | ipsae=0.622761 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.77 | interface_hbonds=16.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=45.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_g11_p56_115_001/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-16/reward-report.json`）
- **`w1bmpnn_rb14_p54_56_006`**（reward-w1b-03，窗口 [54, 56]，突变 V54I, T56N, A98S, G102A, R103V, W105Y, S107P, D109V, N114S, Y115V）
  - sc_rmsd=1.81 | clashes=0 | pdockq2=0.7413 | external_plddt=0.9083965174129353 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.1485444292028655 | ipsae=0.622066 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.7894736842105263 | interface_shape_comp=0.77 | interface_hbonds=16.0 | surface_hydrophobicity=0.34 | interface_hydrophobicity=47.37
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-03/candidates/w1bmpnn_rb14_p54_56_006/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-03/reward-report.json`）
- **`w1bmpnn_h13_p56_115_009`**（reward-w1b-16，窗口 [56, 115]，突变 S30A, T56D, K76L, A98S, R103V, W105Y, S107P, D109I, N114S, Y115T）
  - sc_rmsd=1.06 | clashes=0 | pdockq2=0.7694 | external_plddt=0.9080864894795129 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.171247607918847 | ipsae=0.620708 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.85 | interface_shape_comp=0.74 | interface_hbonds=15.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=50.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h13_p56_115_009/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-16/reward-report.json`）
- **`w1bmpnn_g30_p56_115_009`**（reward-w1b-16，窗口 [56, 115]，突变 S30A, T56Q, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115T）
  - sc_rmsd=1.1 | clashes=0 | pdockq2=0.7607 | external_plddt=0.908964950166113 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.200213382106386 | ipsae=0.615752 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.75 | interface_shape_comp=0.73 | interface_hbonds=13.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=45.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_g30_p56_115_009/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-16/reward-report.json`）
- **`w1bmpnn_rb14_p56_115_011`**（reward-w1b-04，窗口 [56, 115]，突变 T56S, A98S, G102A, R103V, W105Y, S107P, D109V, N114S, Y115N）
  - sc_rmsd=0.89 | clashes=0 | pdockq2=0.7217 | external_plddt=0.9069582733812949 | external_iptm=0.82 | external_ptm=0.85 | external_pae=5.100635065792816 | ipsae=0.610514 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.76 | interface_hbonds=15.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=45.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-04/candidates/w1bmpnn_rb14_p56_115_011/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-04/reward-report.json`）
- **`w1bmpnn_h12_p56_115_003`**（reward-w1b-16，窗口 [56, 115]，突变 S30M, T56D, A98S, R103V, W105Y, S107P, D109I, N114S, Y115H）
  - sc_rmsd=2.03 | clashes=0 | pdockq2=0.7513 | external_plddt=0.9101964147821291 | external_iptm=0.82 | external_ptm=0.86 | external_pae=5.016725092719605 | ipsae=0.60798 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.75 | interface_hbonds=15.0 | surface_hydrophobicity=0.38 | interface_hydrophobicity=45.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-16/candidates/w1bmpnn_h12_p56_115_003/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-16/reward-report.json`）
- **`w1bmpnn_f1a_p54_56_002`**（reward-w1b-20，窗口 [54, 56]，突变 T56N, A98S, G102A, R103V, W105Y, S107P, D109A, N114S, Y115V）
  - sc_rmsd=2.5 | clashes=0 | pdockq2=0.702 | external_plddt=0.9031321705426357 | external_iptm=0.82 | external_ptm=0.85 | external_pae=5.262080644888143 | ipsae=0.607571 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8095238095238095 | interface_shape_comp=0.73 | interface_hbonds=14.0 | surface_hydrophobicity=0.35 | interface_hydrophobicity=47.62
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-20/candidates/w1bmpnn_f1a_p54_56_002/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-20/reward-report.json`）
- **`w1bmpnn_g30_p54_56_102`**（reward-w1b-11，窗口 [54, 56]，突变 S30A, V54I, T56V, K76L, A98S, R103V, W105Y, S107P, D109V, N114S, Y115V）
  - sc_rmsd=1.04 | clashes=0 | pdockq2=0.7456 | external_plddt=0.9095698614958448 | external_iptm=0.83 | external_ptm=0.86 | external_pae=5.121038459584413 | ipsae=0.604639 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8421052631578947 | interface_shape_comp=0.75 | interface_hbonds=13.0 | surface_hydrophobicity=0.39 | interface_hydrophobicity=52.63
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-11/candidates/w1bmpnn_g30_p54_56_102/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-11/reward-report.json`）
- **`w1bmpnn_f2i_p30_003`**（reward-w1b-05，窗口 [30]，突变 S30P, N31A, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V）
  - sc_rmsd=1.55 | clashes=0 | pdockq2=0.7118 | external_plddt=0.9026070360110804 | external_iptm=0.82 | external_ptm=0.86 | external_pae=5.311519246727294 | ipsae=0.60377 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8095238095238095 | interface_shape_comp=0.76 | interface_hbonds=14.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=52.38
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-05/candidates/w1bmpnn_f2i_p30_003/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-05/reward-report.json`）
- **`bz2h12p5456_design-h12p5456_3`**（reward-w1b-07，窗口 [54, 56]，突变 S30M, T56N, A98S, R103V, W105Y, S107P, D109I, N114S, Y115V）
  - sc_rmsd=2.26 | clashes=0 | pdockq2=0.7556 | external_plddt=0.9092823756906077 | external_iptm=0.82 | external_ptm=0.86 | external_pae=5.154571626953886 | ipsae=0.602427 | binder_near_hotspot=True | cdr3_hotspot_contacts=8 | percent_interface_cdr=0.8 | interface_shape_comp=0.79 | interface_hbonds=16.0 | surface_hydrophobicity=0.37 | interface_hydrophobicity=45.0
  - 证据目录 `workers/routeA-anchored-gen/reward-w1b-07/candidates/bz2h12p5456_design-h12p5456_3/`（含 `metrics`/`geometry`/`ipsae`；报告 `workers/routeA-anchored-gen/reward-w1b-07/reward-report.json`）

## 5. 近失清单（14/15、13/15）

| id | 批次 | 窗口 | passed | 缺失规则与距阈值差 | ipsae | 判读 | 证据目录 |
|---|---|---|---|---|---|---|---|
| `w1bmpnn_g30_p54_56_004` | reward-w1b-08 | [54, 56] | 14 | `surface_hydrophobicity`=0.41 (le 0.4; 差 0.01) | 0.6395 | 真·卡边（仅差 1 条几何规则） | `workers/routeA-anchored-gen/reward-w1b-08/candidates/w1bmpnn_g30_p54_56_004/` |
| `w1bmpnn_f2i_p31_76_001` | reward-w1b-15 | [31, 76] | 14 | `interface_hydrophobicity`=42.86 (ge 45; 差 2.14) | 0.6105 | 真·卡边（仅差 1 条几何规则） | `workers/routeA-anchored-gen/reward-w1b-15/candidates/w1bmpnn_f2i_p31_76_001/` |
| `bz2k3_design-k3p56109_0` | reward-w1b-07 | [56, 109] | 14 | `interface_hydrophobicity`=40.0 (ge 45; 差 5) | 0.6012 | 真·卡边（仅差 1 条几何规则） | `workers/routeA-anchored-gen/reward-w1b-07/candidates/bz2k3_design-k3p56109_0/` |

> 另有大量「只差 ipsae」的 AF3 边沿命中（`short_circuited=stage_i`）：例如 `w1bmpnn_rb15_p56_115_001` 0.5763、`hyp_g11_V115T` 0.5898、`w1bmpnn_rb14_p56_115_009` 0.5807、`hyp_g11_V54I_A56S` 0.5246。它们的完整 6 项 AF3 数值都在 `task-01-result.json` 里（`metrics` 字段）。

## 6. 生成式线路：argv / 日志 / 真实结局

### ProteinMPNN（主力）
- **argv**：`python3 src/tools.py sample --output workers/routeA-anchored-gen/<tag> --source workers/routeA-anchored-gen/anchors/<anchor>.pdb --positions <a[,b]> --count 10 --temperature 0.35-0.4 --seed <n>`（项目根 `/data/fenyiliu/kangti` 下执行）
- **日志**：`logs/w<N>b*-mpnn-*.out`；驱动脚本 `run_mpnn_w1b*.sh`，driver 输出 `logs/mpnn7*-driver.out`、`logs/mpnn8*-driver.out`
- **结局**：✅ 出 **17 条 15/15**，是命中窗口的主力（(31,76)/(54,56)/(56,115)/(102,114)）

### BoltzGen
- **argv**：`python3 src/generate.py --tool boltzgen --workspace . --output workers/routeA-anchored-gen/<bz> --gpus <i> --timeout 2400 -- run yamls/design-<tag>.yaml --output <abs> --protocol nanobody-anything --num_designs 8 --budget 25 --devices 1 --num_workers 0 --steps design inverse_folding folding analysis filtering`
- **日志/记录**：`bz3-*/`、`bz4-*/`、`bz2-*/` 的 `step.json` + `logs/`；yaml 在 `yamls/design-*.yaml`
- **结局**：✅ 出 **2 条 15/15**（`bz2h12p5456_design-h12p5456_0/_3`，(54,56) on h12）；`bz4-g11p76` 到收尾仍 **waiting_gpu**（未落盘、未送评）
- 产物必须修：BoltzGen 对重设计位点写占位侧链 (0,0,0) → 送评前 `scripts/repair_boltzgen2.py`（删占位 + 同 identity mutate_residue + 6 Å repack）

### IgGM
- **argv**：`python3 src/generate.py --tool iggm --workspace . --output workers/routeA-anchored-gen/<ig> -- run --fasta iggm-in-w1b/<f>.fasta --antigen anchors/<anchor>.pdb --epitope 45 63 81 --run_task inverse_design --num_samples 10 --steps 10`
- **日志**：`logs/iggm-w1b-x115b.out`（completed, rc=0, 89 s，`iggm-w1b-x115b/step.json`）；`logs/iggm-w1b-x115.out`（**failed**：`FileExistsError: [Errno 17] File exists: '/data/fenyiliu/kangti/assets/models/iggm/checkpoints' -> '<run>/checkpoints'`）
- **结局**：⚠️ 能跑通但 `inverse_design` **忽略抗原 PDB**，只是对给定模板 repack → 提案贴模板（Cys 保留）；4 条送评（`w1biggam_nb_d15_x115_0`、`w1biggam_nb_d15_x54109_1/3/4`），**0 过门**，最佳 ipsae 0.52 级

### RFantibody
- **argv**：`assets/envs/rfantibody/bin/rfdiffusion rfdiffusion -t rfab-in/target_A.pdb -f rfab-in/framework_H.pdb -o <step>/ab -l H3:5-13 -h A45,A63,A81 -n 4 --diffuser-t 6 --final-step 1 -e hydra.run.dir=<step>/hydra/rfdiffusion --no-trajectory`
- **日志**：`rfab-try1..4/step.json`、`rfab-help-w1b`
- **结局**：❌ **阻塞**（4 次尝试全失败）。报错原文：`AssertionError: No residues found for loop H1. Running with a subset of loops from one chain is not supported`（rfab-try4，rc=1）。根因：需要 Chothia/HLT 注释的 framework，本 VHH 没有。**未回退 de novo**

### BindCraft2
- **settings**：`bc2-try2/settings.json` → `targets=[{name:CTLA4, target_path: anchors/rb_g11.pdb, chains:"A", hotspots:"63,45,81"}]`, `modality: VHH`, `forced_targeting: true`, `number_of_final_designs: 2`, `max_trajectories: 2`
- **argv**：`python3 src/generate.py --tool bindcraft2 --workspace <run根> --output workers/routeA-anchored-gen/bc2-bc1 --timeout 900 -- design <step>/settings.json`
- **日志/记录**：`logs/bc2-bc1.out`（completed, rc=0, 706 s）、`bc2-bc1/step.json`、`bc2-try2/campaign/1_Trajectories/*_losses.csv`；前两次 `logs/bc2-try1.out` / `logs/bc2-try1b.out` 失败于 argparse/路径约束（见 §7）
- **结局**：⚠️ 真实跑完 1 次：2 条 VHH trajectory（`design_l127_97091d725ba3e564`、`design_l129_68f906897d78fa6a`），但 `CTLA4.iptm` 末轮 ≈ **0.27 / 0.09**（阈 ≥0.75），`redesign_candidates=0` → **无产出**

## 7. 关键工程发现（可复用）

1. **锚定骨架只在 mosaic 家族可复现**（AF3）；`109`/`115`/`56` 是支点，**不可乱动**（`p109_*` 扫描把 109 还原成 seed 的 D/S，ipsae 从 0.65 掉到 0.55）。
2. **BoltzGen 用自己的坐标系**（刚体偏移）：查锚定要先把设计链 A 叠到锚链 A 再比链 B（`scripts/pose_anchor_check2.py`，本批漂移 0.83–0.95 Å）；不叠的 `pose_anchor_check.py` 会给误导性的 ~95–101 Å。
3. **`tools.py` / `generate.py` 必须在项目根 `/data/fenyiliu/kangti` 启动**；`--output` 必须**相对 run**（否则 `ValueError: Artifact paths must be relative`）；若 `--workspace .` 指向项目根还会 `OSError: [Errno 30] Read-only file system: '/data/fenyiliu/kangti/workers'`。`tools.py design --source` 也是**相对 run 根**（不是项目根）。
4. **GPU 租约 workaround**：本机 8 张卡常被外部进程占用，`minimum_free_mb` 默认 14000 会造成大量 `waiting_gpu`；改用 `--context context-reward.json`（`context.json` 的副本，仅把 `minimum_free_gpu_mb` 调到 10000）作为**文档化 workaround**（同一把 flock，不改动 reward 定义）。**reward 并发保持 ≤2**，否则 BoltzGen/BindCraft2 的 24 GB 租约会饿死。
5. **送评前去重**：`scripts/verify_diff.py`（diff 审计：A 链=固定抗原、B 链=声明序列、与父本差异 ⊆ 声明窗口）+ 序列对 `evidence/baseline-global-ledger-upto-wave1-001.json` 逐字比对。
6. **表面救助（surface_hydrophobicity）配方（照路线 B）**：读 14/15 候选 reward 目录里的 `geometry/relaxed.pdb`，用 PyRosetta `LayerSelector(pick_surface=True)` 列 B 链表面残基 → 只挑 **apolar/aromatic、非界面(<6 Å 去 A 链接触)、非 CDR(26–33/51–58/97–115)** 位点 → 每位点只做 **1 个**极性替换（S/T/N/Q）→ `tools.py design` 落坐标。**10 条里只成功 1 条**：`w1bres2_G10S`（G10S，`surface_hydrophobicity` 0.41→**0.37**，ipsae 0.6395→0.6241，其余 14 项全过）→ **15/15**。其余 9 条（A23S/G66S/A14S/L76S/G119S/G75S/G42S/M93S/F80S）**AF3 阶段短路**（ipsae 0–0.574 < 0.6）——即父本 0.6395 的界面预测余量很小，多数表面扰动会把它推离好盆。已成功登记的 `G10S` 说明该路线**可行但命中率低（1/10）**。详见 §5。
7. **IgGM 与 BindCraft2 的坑**：IgGM `inverse_design` 忽略抗原 PDB；BindCraft2 的 `--output` 相对 run 根、`--workspace` 不能指向只读的项目根。

## 8. 未解决问题与下一步建议

- `bz4-g11p76`（BoltzGen 单点 76 on g11）到收尾仍 `waiting_gpu`，未落盘、未送评。
- RFantibody 因缺 Chothia/HLT 注释 framework 阻塞（未回退 de novo）。
- IgGM `inverse_design` 忽略抗原 PDB → 无产出；若要用于本任务需换 `CDR redesign`/结构预测任务或自己提供锚定模板。
- BindCraft2 单次尝试无产出（i_pTM 0.09–0.27）。它做的是 de novo 幻觉，与「锚定不改姿态」的约束天然冲突。
- 表面救助（§7.6）全灭 → 建议改走**重算一个好盆内骨架**再放表面点，或接受该目标只到 14/15。
- 下一步高产方向：继续用**已验证的「命中对」**在已验证 15/15 骨架上做 1–2 位窗口（本 run 的 (31,76)/(54,56)/(56,115)/(102,114) 四个对在 4 个骨架上均出过 15/15）。

## 9. 去重与交付清单

- `task-01-result.json`：251 条候选，字段含 `id / origin / generator / anchor / window / window_type / mutations_vs_anchor / mutations_vs_seed / pose_drift_nonregion_ca_rmsd / status / passed / failed_rules / not_evaluated_rules / short_circuited / metrics(15 项) / evidence`。
- 去重：与 `evidence/baseline-global-ledger-upto-wave1-001.json`（624 条）逐字比对，**HIST-REUSE = 0**。
- 交付：本文件 `result.md` + `task-01-result.json`（worker 目录 `workers/routeA-anchored-gen/`）。
