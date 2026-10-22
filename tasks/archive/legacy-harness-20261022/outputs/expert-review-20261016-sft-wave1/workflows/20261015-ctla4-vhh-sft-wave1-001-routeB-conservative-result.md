# routeB-conservative — result（run 20261015-ctla4-vhh-sft-wave1-001）

**口径声明（必读）**：本文所有分数来自 `python3 src/tools.py reward` = **fresh AF3 推理 + 官方 ipSAE + PyRosetta 几何的 15 项结构筛选**
（`src/biology/reward.json`，`definition_revision=germinal-af3-live-pdl1-v1`，`status=wet_lab_screening_reward_not_binding_classifier`）。
**它是结构筛选计算，不是实验结合/亲和力/功能证据**；未测量/未过筛的候选**不得**称为实验阴性。
所有设计坐标**先于**对应评分存在；**未**用 AF3 输出回填/对齐设计结构去迎合 `sc_rmsd`。

## 0. 结论摘要

| 项 | 值 |
|---|---|
| 送评批次 | `reward-01`(15)、`reward-02`(16)、`reward-03`(12)、`reward-04`(10)、`reward-05`(8) = 61 条 |
| 已评分数（唯一序列） | 61（全部 `pending=0`，无未评分残留） |
| **本 run 新 15/15** | **6**（全部 `origin=NEW`，与历史 21 条基线序列去重后互不相同） |
| ipsae 分布 | `==0`（AF3 界面崩解）39 条；`0–0.5` 2 条；`0.5–0.6` 13 条；`≥0.6` 7 条（6 过 + 1 只差 hyd） |
| 卡点记录 | 1 条 14/15（只差 hyd）；12 条 0.52–0.60 的真·卡边；39 条界面崩解 |
| **仍卡住的规则** | ① `ipsae`（≥0.6）——最主要：13 条 0.5–0.6 卡边 + 门槛处 short-circuit；② `interface_hydrophobicity`（≥45）——1 条 `h3_109V_56A` 仅差此项；③ 崩解型候选同时挂 `pdockq2/external_{iptm,ptm,pae,plddt}/ipsae`（成组、非阈值问题）；`sc_rmsd`/`clashes`/`percent_interface_cdr`/`interface_shape_comp`/`interface_hbonds`/`surface_hydrophobicity`/`binder_near_hotspot`/`cdr3_hotspot_contacts` **在全部已算几何的候选上均未失败** |

### 本 run 新 15/15 清单（`origin=NEW`，去重后；机读 `task-01-result.json`）

| # | id | 相对 seed 的突变（10 项以内） | non-mosaic 部分 | hyd | ipsae | ipTM | sc_rmsd | 证据目录 |
|---|---|---|---|---|---|---|---|---|
| 1 | `d15_31A_109A_76L_56A` | N31A T56A K76L A98S R103V W105Y S107P D109A N114S Y115V | N31A T56A K76L D109A | **60.0** | **0.663627** | 0.83 | 1.58 | `reward-01/candidates/d15_31A_109A_76L_56A` |
| 2 | `h12_109I_30M_56V` | S30M T56V A98S R103V W105Y S107P D109I N114S Y115V | S30M T56V D109I | 50.0 | 0.640732 | 0.84 | 2.13 | `reward-02/candidates/h12_109I_30M_56V` |
| 3 | `k3_109I_30A_56V` | S30A T56V A98S R103V W105Y S107P D109I N114S Y115V | S30A T56V D109I | 50.0 | 0.639243 | 0.83 | 2.19 | `reward-04/candidates/k3_109I_30A_56V` |
| 4 | `h13_109I_30A_76L_56V` | S30A T56V K76L A98S R103V W105Y S107P D109I N114S Y115V | S30A T56V K76L D109I | 50.0 | 0.628961 | 0.83 | 1.03 | `reward-02/candidates/h13_109I_30A_76L_56V` |
| 5 | `k9_109I_30M_56A_76L` | S30M T56A K76L A98S R103V W105Y S107P D109I N114S Y115V | S30M T56A K76L D109I | 54.55 | 0.614865 | 0.83 | 1.22 | `reward-04/candidates/k9_109I_30M_56A_76L` |
| 6 | `d14_F1_56A` | T56A A98S G102A R103V W105Y S107P D109V N114S Y115V | T56A G102A D109V | 47.62 | 0.606394 | 0.82 | 0.93 | `reward-01/candidates/d14_F1_56A` |

- 全部 61 条的完整 15 项指标见 `all_results.json` / `task-01-result.json`；每条候选的 `sequence`、`structure_file`（本 run 新设计坐标）都在机读文件里。
- 设计坐标（本 run 新设计，**非**历史复用）：`design-1r2/{d14,d15}`、`design-2r2/{h12,h13}`、`design-4r1/{k3,k9}`。
- 每条送评前本地校验：单 model、A 链抗原在前 B 链 binder 在后、**B 链序列与送评 `sequence` 逐字一致**、A 链等于固定抗原序列。
- 与 `evidence/baseline-15of15-sequences.json`（21 条历史 15/15）**逐条序列比对，6 条全部不在基线内**（无历史复用）。
- **跨路线对照复现（不计入本 run 新增）**：路线 A（`workers/routeA-anchored-gen/reward-ctrl/`）的
  `ctrl_rb15_d15` 与 `ctrl_rb14_d14` 与我的 `d15_31A_109A_76L_56A`、`d14_F1_56A` **序列逐字相同**（已用 `design.pdb` B 链逐字比对确认），
  属**独立 fresh-reward 对照复现**（cross-route control），**不**作为新增 15/15 计数；本 worker 的新增数仍为 **6**。

### 历史复用（`origin=HIST-REUSE`，**不计入**本批新增）
本 run **没有**重新评分历史 15/15 序列；历史 15/15 与 near-pass 坐标仅作为本 run 新设计的 `--source` 骨架**只读复用**，
逐条登记于 `sources/REGISTRY.json`（`history_reuse_from` 为 run 根相对路径；`local_copy` 为只读副本）。

## 1. 重要更正：task-01.md §3.1 的 mosaic 定义漏了 `D109S`

§3.1 把 mosaic 写成 seed + 6 个突变（`A98S R103V W105Y S107P N114S Y115V`），
但 run 内更早、且与 `mosaic-proxy-cdr3-01` 序列一致的定义（`20261014-ctla4-vhh-night-r1a-001/.../task-01.md` 第 42–44、98 行）明确
**mosaic = seed + 7 个 CDR3 突变 `A98S R103V W105Y S107P D109S N114S Y115V`**。
mosaic 全长 B 链
`QVQLQESGGGSVQAGGSLTLSCAASGYANSNTCMGWFRQAPGKERERVAAISGVGTGTYYADSVKGRFTISRDNGKNTLFLQMNSLKPEDTAMYYCASAPEGVAYCPRSPSGYSVWGQGTQVTVS`
（CDR3 97–115 = `ASAPEGVAYCPRSP`+`SGYSV`）。历史全部「109X」一族都是**在 109S 基础上**做 D109S→X 命名，故 `D109S` 必须计入 mosaic。
本 worker 所有序列/突变集一律按 **seed 相对命名**，不受该笔误影响。

## 2. 方法

- **起点登记**：把历史 15/15 / near-pass 设计坐标只读复制到 `sources/`，`REGISTRY.json` 登记来源。
- **知识库**：`scripts/build_kb.py` 汇总 4 个历史 run 的 270 条「突变集 → 15 项指标」（`scripts/kb.json`），
  用 `scripts/query.py` 查单点效应与邻近已知通过者，用于规划（避免重复扫已崩组合）。
- **设计**：官方 `python3 src/tools.py design`（PyRosetta mutate_residue + 6 Å repack，`seed 20260929`），每条候选一个新目录。
- **评分**：`python3 src/tools.py reward`，每批 8–16 条，后台 + 日志（`logs/reward-*.log`）。
  `reward` 在 `ipsae<0.6` 处会 `short_circuited=stage_i`，**只算 AF3 项、几何 9 项不计算（正常门控，非工具失败）**。

### 批次（假设 → 结果）
| 批次 | 设计目录 | 条数 | 假设 | 结果 |
|---|---|---|---|---|
| reward-01 | `design-1r2` | 15 | 在 F2I(31A+109I) 与 b2(31A+109G+76L) 上单点叠 `T56{A,V,I}`/`30{A,M}`/`59F` | **2 条 15/15**（d14,d15）；13 条崩解 |
| reward-02 | `design-2r2` | 16 | 修正后：主攻「无 N31A 骨架 + T56{A,V}」，并救援近通过 | **2 条 15/15**（h12,h13）；1 条 14/15(h3)；多条 0.55–0.60 |
| reward-03 | `design-3r1` | 12 | 109×56 二维网格（`102A+109X+56Y`）+ d15 单步扩展 | 0 条 15/15；`i2_102A_109M_56A` 0.579 最近 |
| reward-04 | `design-4r1` | 10 | 延伸「无 N31A + 56V/56A + 30A/30M/76L」新 motif | **2 条 15/15**（k3,k9）；1 条 14/15 级(k5 0.5905) |
| reward-05 | `design-5r1` | 8 | 在 h12/h13/d15 三条新 15/15 上各加 1 个单点 | 0 条 15/15；7 条崩解，`l5_h12_114N` 0.533 卡边 |

### 2.1 机制性发现（**可直接复用**）
1. **AF3 界面崩解是主失败模式**：61 条里 39 条 `ipsae=0`（ipTM 0.1–0.2、PAE>13、`sc_rmsd` 常远大于 6）。
   这不是阈值卡边，**微调无意义**；且「在已过 15/15 上再叠第 2 个位点」崩解率极高（reward-05：8/8 崩）。
2. **`T56`×`109` 是本轮唯一被验证有效的新杠杆方向**，且**是否存活取决于同骨架的 `109` 与是否有 `N31A`/`G102A`**：
   - **含 `N31A` 的骨架加 `T56A` 多崩**（31A+109I、31A+109G+76L、F1×F2 交叉 102A+31A 全崩）；
   - **不含 `N31A`** 时 `T56{A,V}` 可活，且 **`109I` 只容 `56A`/`56V`**（`56I/M/L` 全崩，kb 与 k1/k2/k6 均证）；
   - 通过组合：`56A×109A`(d15)、`56A×109V`(d14, h3)、`56V×109I`(h12,k3,h13,k9)、`56A×109I`(k9, 历史 r5_109I_56A)。
   - `56A×109G` 两次崩（d10、i3）；`102A+109X+56{V,I}` 除 `102A+109V+56A`(d14) 外全崩；`56V×109V` 崩（h1/h4）。
3. **`S30A/S30M` 是 `109I` 上与 `56V` 协同的关键伙伴**：`109I+30A+56V`(k3)、`109I+30M+56V`(h12)、`109I+30A+76L+56V`(h13) 均 15/15；
   但 `109I+30A/30M+56A` 崩（k1/k2）→ **30 位与 56 位存在配对偏好**。
4. **`K76L` 非单调**：`109A+31A+76L`(d15)、`109I+30A+76L`(h13)、`109I+30M+76L`(k9) 抬/保 ipsae；
   `109I+76L` 单点崩（kb），`109V+76L+56A` 卡边（k8 0.588）。
5. **`N114S` 不是普适有利**：`h12` 还原 114N → 0.533（崩）；`d15` 还原 114N → 0.559（崩）。114 位须按骨架单独判。
6. 真实界面（`scripts/iface.py` 从 `reward-01/.../geometry/relaxed.pdb` 6 Å 近邻算）：
   binder 非 CDR 界面残基 = **B47R、B50A、B59Y、B60Y、B71/72R、B73D、B74N、B75G、B76K/L**；
   这是抬 `interface_hydrophobicity` 而不牺牲 `percent_interface_cdr` 的杠杆位点。

## 3. 每条 14/15 · 卡边卡点（可复核）

| id | 分 | 缺项 | ipsae | hyd | batch | 判读 |
|---|---|---|---|---|---|---|
| `h3_109V_56A` | **14/15** | `interface_hydrophobicity` | **0.602142** | **42.86** | reward-02 | **只差 hyd**（ipsae 已过）；需抬 hyd ≈ +2.2 |
| `h10_31A_109V_56A` | — | `ipsae` | 0.596177 | (未算) | reward-02 | 真·卡边，差 0.0038 |
| `d12_b2_56V` | — | `ipsae` | 0.590602 | (未算) | reward-01 | 真·卡边，差 0.0094 |
| `k5_109V_30A_56A` | — | `ipsae` | 0.590536 | (未算) | reward-04 | 真·卡边 |
| `k8_109V_56A_76L` | — | `ipsae` | 0.588013 | (未算) | reward-04 | 真·卡边 |
| `h8_31A_109M_56A` | — | `ipsae` | 0.583525 | (未算) | reward-02 | 真·卡边 |
| `i2_102A_109M_56A` | — | `ipsae` | 0.579096 | (未算) | reward-03 | 真·卡边（网格最好） |
| `h14_109W_31A_74S_56A` | — | `ipsae` | 0.570792 | (未算) | reward-02 | 真·卡边 |
| `k4_109V_30M_56A` | — | `ipsae` | 0.564778 | (未算) | reward-04 | 真·卡边 |
| `j3_d15_114N` | — | `ipsae` | 0.559356 | (未算) | reward-03 | 在 15/15 `d15` 上还原 114N → 0.559（**证 114S 在 d15 骨架上有利**）|
| `h7_31A_76L_109M_56A` | — | `ipsae` | 0.558350 | (未算) | reward-02 | 真·卡边 |
| `i11_31A_76L_109V_56V` | — | `ipsae` | 0.545439 | (未算) | reward-03 | 真·卡边 |
| `l5_h12_114N` | — | `ipsae` | 0.533133 | (未算) | reward-05 | 在 15/15 `h12` 上还原 114N → 崩 |
| `i10_31A_76L_109N_56A` | — | `ipsae` | 0.526708 | (未算) | reward-03 | 真·卡边 |
| 其余 39 条 | ≤10/15 | 多项 | ≈0 | — | 全部 | **AF3 界面崩解**（成组出现），不再微调 |

> 「(未算)」= 该候选在 `ipsae` 门槛处 short-circuit，几何 9 项（含 hyd）**未计算**，属正常门控，非工具失败。
> 未通过/未评分一律照实记录，不等同实验阴性。

## 4. 未解决问题 / 下一步建议
1. **hyd-only 救援**（最高性价比）：`h3_109V_56A`（ipsae 0.602、hyd 42.86）只差 hyd。
   建议在框架真实界面位点 B47/B59/B60/B74/B76 上做**单点疏水化**（如 `76K→L`，但需配 `30A/30M` 以免像 `109V+76L` 那样崩）。
2. **`109M/109F/109T/109N` 骨架 + 非 31A 的 56 组合**基本未测（`109M+56A` 0.579 已到卡边），是补齐网格的首选。
3. **ProteinMPNN 支线未做**（时间不足）：`python3 src/tools.py sample` 在 15/15 骨架上重设计 CDR + 框架界面位点，可能给出真正新的界面序列。
4. `T56` 之外的第二个可用杠杆仍未找到：已反复证实的「拟合子」只有 `N31A / K76L / S30{A,M} / G102A / Y59F / T56{A,V} / D109{X}`。
5. **`D109S` 定义更正**建议同步到 run 级 `task-01.md`/`§3.1`。

## 5. 已设计但**未评分**/失败的坐标（照实记录）
- `design-2r1/`（16 条）：一个被替换掉的批次方案（T56A 大量叠加于含 `N31A` 骨架），**未提交 reward**，故**无评分数据**。
  其中多条与后来提交的 h/k 批次**序列相同或相近**，以提交批次为准。
- `design-1r1/`（15 条）：首次尝试，因 `--source` 误用相对工作目录路径而**全部失败**（`error.json`: No such file or directory），
  无 PDB 产物；保留作失败记录。修正后于 `design-1r2/` 重跑成功。
- 以上目录**不代表**任何通过/未通过结论。

## 6. 产物索引
- `sources/`（历史复用只读副本 + `REGISTRY.json`）
- `scripts/`（`sequtil.py`、`build_kb.py`→`kb.json`、`query.py`、`iface.py`、`plan_batch{1,2,2b,2c,3,4,5}.py`、`run_design.py`、`make_candidates*.py`、`collect.py`、`finalize.py`）
- 设计坐标：`design-1r2/`(15)、`design-2r2/`(16)、`design-3r1/`(16)、`design-4r1/`(10)、`design-5r1/`(8)
- 送评 JSON：`usage-batch-01..05.json`；奖励产物（含 fresh AF3 `prediction.pdb`、ipSAE、PyRosetta 几何）：`reward-01..05/`
- 日志：`logs/design-*.log`、`logs/reward-*.log`
- 机读汇总：`all_results.json`、`task-01-result.json`
- 阶段性发现：`feedback-01.md`（主会话定向反馈）、`feedback-02.md`（主会话复算反馈）；本 worker 的机制发现见 §2.1 与本 README。
