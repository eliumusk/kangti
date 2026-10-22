All agents are in terminal states, no processes or lanes held, and no pending candidates remain. Final accounting below.

**结果**

- **本批首次产出 15/15：68 条评分记录全 15 项实测通过（65 条不同序列）**，来自三条路线并行：路线 B 37 条、路线 C（面板多样化）27 条、路线 A（姿态锚定生成式）4 条。
- 总评分数 126：`pass 68 / fail 49 / incomplete（编号超时或 AF3 测量失败）9`；`pending_candidates` 全空。
- 完整清单：`workers/pools/passes-15of15-final.json`（65 条不同序列 + 各自 surface/ipSAE/sc_rmsd/lane）；逐条 15 项数值与来源见三份 `result.md`。

**过门机制（H1 成立）**

历史 `mpnnv08`（14/15，唯一未过 `surface_hydrophobicity 0.46`）**只把朝溶剂、远离界面的框架 apolar 残基换成极性残基（界面接触位完全冻结）**即可过线：
- `rtb01-six-polar-small` = 15/15（`L11S A23T A40S A74S V92T L119K`）：surf 0.39、ipSAE 0.643、ipTM 0.83、plddt 0.869、sc_rmsd 2.76，证据 `workers/route-b-conservative/reward-h1a/metrics.json`。
- 余量最大 `rtb50`：surf **0.30**、ipSAE 0.625、sc_rmsd 1.79。全批 surf 0.30–0.40，ipSAE 最低 0.6026。

**失败与边界（已写成可复核记录）**

- **BoltzGen 全 CDR 重设计在锚定位姿上保不住 AF3 界面置信度**（ipTM 0.08–0.60、ipSAE≈0）→ 路线 A 改为限制外围改动才拿到 15/15（`workers/route-a-anchored-gen/result.md`）。
- 危险改动：A23/A40 引入 D/E → 界面全崩（`rtb03/04/13`）；同位置换 N/Q 掉到 0.41/0.54；第 10 个置换 `L47T` ipSAE 0.337；`Y94N`/`pol8ST` 也崩。**位点与化学身份都必须逐条实测，不能外推**（`workers/route-b-conservative/result.md` §4）。
- CDR 容差：`V96I/V98I/L101I/Q111N` 单点及部分双/三点可共存，`I100V/T112S` 挂 ipSAE；容差依背景不同（`workers/route-c-panel/result.md`）。
- 历史 `mpnnv16–34` 未评分池只有 `mpnnv26`=14/15，其余 0–5/15；`other` 池 77 条未投预算。
- 9 条 incomplete：ANARCI 编号超时（同序列换 id 重跑成功）与 `rtb43` 的 AF3 测量失败，均如实保留、未计为通过。
- 口径更正：reward 在 stage I 短路时后 9 项不评测，按"实测通过项数"直接数会严重高估；本报告一律**分母固定 15**。

**已核验的坑**

历史 `candidates-mpnnv2.json` 里 `mpnnv08` 的 `structure_file`（`poses-mpnn/mpnnv08.pdb`）与 `sequence` **不是同一条序列**；真正评分结构是 `design-mpnn-8/design.pdb`（sha256 `374f2729…` 与历史 metrics 的 `design_sha256` 一致），历史 14/15 结论有效。复用历史候选必须逐位核对 PDB B 链序列 —— 由路线 A 发现、主会话复核，记录在 `workers/provenance-correction-01.md`。

**下一步建议**

1. 优先挑**余量较大**的少数不同 CDR3 家族（如 `rtb50`/`rtb49`，surf 0.30–0.32）做独立表达与结合测定；擦线项要标注：37 条中 10 条距阈值 ≤0.01。
2. 面板 65 条序列中 CDR3 只有 14 种、CDR1+CDR2 只有 6 种 → 若要真正多样的 panel，仍需在**保住 CDR3 核心接触位**的前提下扩展。
3. 仍未解决：`mpnnc02` 家族的 `ipsae`（0.51–0.52）未被抬过 0.6；`other` 池 77 条未评。

**以上全部为 AF3 + PyRosetta 结构筛选分数，不是实验结合证据。**