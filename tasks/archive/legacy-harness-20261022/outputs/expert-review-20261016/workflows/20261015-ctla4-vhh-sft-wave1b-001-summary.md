Both explorers are in terminal state; all reward batches cleared (`pending_candidates = 0`). Final verification done.

**结论**
两条路线并行、冲着 `failed_rules` 迭代 5 轮后，本 run 用与 context 一致的评分口径（`germinal-af3-live-pdl1-v1`，fresh AF3 + 官方 ipSAE + PyRosetta 的 15 项结构筛选）评了 **391 条唯一新序列**（与 624 条历史账本逐字去重，`HIST-REUSE = 0`），拿到 **35 条 15/15 唯一新序列**、7 条 14/15，其余未过；另有 **48 条条目 `incomplete`**（AF3 推理失败/批次被取消，属未测量，不是阴性）。所有批次 `pending_candidates = 0`。

**两条路线的真实成绩**
- **B 保守优化（`workers/routeB-conservative`）**：178 条唯一序列送评，**14 条 15/15**。主力是「mosaic CDR3 核心 + 109 支点 + 30/56 配对」的新组合网格。
- **A 姿态锚定生成式（`workers/routeA-anchored-gen`）**：212 条唯一序列送评，**21 条 15/15**。命中窗口统计很干净：**已命中位点对 2 位窗口 20/115**（`(31,76)`/`(54,56)`/`(56,115)`/`(102,114)`）、**1 位窗口 4/68**、**随机配对 2 位窗口 0/31**。BoltzGen `nanobody-anything` 在锚定 15/15 骨架上只改 1–2 位可出 15/15（`hyp_g11_V54I`、`bz2h12p5456_*`）；ProteinMPNN（`tools.py sample`）贡献 16 条。
- 最好条目：`w1bmpnn_f1a_p54_56_006` ipsae **0.6692**、`w1bmpnn_k3_p54_56_002` 0.6674、`x05_retry_109I_30A_56A` 0.6651。

**未通过的指标（可复核）**
- 7 条 14/15 只差**两类各一条**规则：`interface_hydrophobicity` ≥45（5 条：40.0 / 42.86 / 42.86 / 42.86 / 40.0）、`surface_hydrophobicity` ≤0.40（2 条：均 0.41）。
- 系统性卡边带：`ipsae` ∈ [0.48, 0.6) 有 88 条；`ipsae = 0`（AF3 换表位崩解）241 条 —— 崩解不是阈值卡边，微调无用。
- 反面证据：框架界面疏水化（`h3q_{47,74,76,108}*`）**14 条全败**（把父本 0.602 拉到 0.48–0.574，7 条崩解）；`q02_56S_109G` 的 hyd 40.0 经 17 次定向尝试**仍未解决**。

**本次新增机制证据**
- 只有 `sc_rmsd` 使用提交的设计坐标，其余 14 项是「fresh AF3 序列预测 + PyRosetta relax」的函数（读源码确认）→ 本问题实质是纯序列搜索，坐标仅决定 `sc_rmsd`。
- **35/35 条 15/15 都落在 mosaic CDR3 核心（`A98S R103V W105Y S107P`）内**；109 位是支点（`V 8 / I 8 / M 8 / A 5 / T 2 / N 2 / S 1 / Q 1`）；`30×56×109` 兼容矩阵既有 5/13 的通过格，也有整片崩解格（如 `30M+56V+109{V,F,T,N}`）。
- 在已知 15/15 上再叠 1 个点：71 次尝试仅 **11 次过（15%）**；表面极性替换（`A23S`/`G66S`/`G42S`/`G10S`）是 `surface_hydrophobicity` 的可靠解（4 次成功），对 `interface_hydrophobicity` 无效。

**证据路径**
- 主会话汇总：`evidence/tally.py`、`evidence/all-scored-this-run.json`、`evidence/new-15of15-this-run.json`、`evidence/new-near-pass-this-run.json`、`evidence/baseline-global-ledger-upto-wave1-001.json`（624 条历史）
- 路线 A：`workers/routeA-anchored-gen/result.md`、`workers/routeA-anchored-gen/task-01-result.json`（251 条候选全指标）
- 路线 B：`workers/routeB-conservative/result.md`、`workers/routeB-conservative/task-01-result.json`、`workers/routeB-conservative/analysis/{15of15,near-pass,compat-matrix}.md`
- 分派与反馈记录：`workers/route{A,B}-*/task-01..07.md`（共 5 轮定向反馈，全部基于实测数值）

**下一步建议**
1. 攻 `interface_hydrophobicity ≥45` 且 `ipsae ≥0.6` 的组合：`z07_q02_76L_102A`（ipsae 0.6548 / hyd 42.86）余量最大，值得在**不改界面软化**的前提下换 `109` 与 `30/76` 组合。
2. 重跑 48 条 `incomplete`（AF3 推理失败/批次取消）——它们不是阴性。
3. 生成式侧只保留「锚定骨架 + 命中位点对」窗口：随机配对、≥4 位窗口、de novo 姿态已验证无产出；RFantibody（缺 Chothia framework 断言）、IgGM `inverse_design`（忽略抗原 PDB）、BindCraft2（i_pTM 0.09–0.27）、`bz4-g11p76`（`waiting_gpu` 未落盘）都留了 argv/日志，本 target 上仍不可用。
4. 所有分数都是结构筛选计算，**不是实验结合/亲和力/功能证据**；未用任何 AF3 预测回填设计坐标。