本批目标达成：**去重后 15/15 全通过候选 15 条**（此前各批次合计仅 1 条）。两条路线都并行送了候选进 `reward`，并各自写出了可复核记录。

**做了什么**
- 共 2 个子智能体（A 路线 `routeA-generative`、B 路线 `routeB-conservative`），先读任务文件，自主选方法与迭代深度；我按真实结果写了 4+5 份 feedback 文件推进（含从 panel50 25 条完整指标里挖出的"只差 0.01"线索）。
- **A 路线（固化生成式 + 保守两条都做）**：BoltzGen `nanobody-anything` 两个臂（A1 seed 复合物做脚手架、只开放 CDR；A2 panel2 的 7eow 脚手架配方）、ProteinMPNN CDR 重设计、种子姿态稀疏突变、表面极性修复；12 个批次共提交 149 条，`reward` 评分 67 条。
- **B 路线（保守优化）**：以 seed/E102Q 等历史近通过候选为起点，先在本地 PyRosetta 上**逐位标定** `ifH`/`surfH` 代理（在 panel50 的 25 个 relaxed 复合物上精确复现官方值），再定向枚举埋藏界面极性→疏水位点；提交 45 条，评分 37 条。

**结果（`reward` = fresh AF3 + PyRosetta + 15 条规则；模型结构筛选，不是实验结合证据）**
- 98 条互不相同序列：**15/15 共 15 条**（13 条本批新设计 + 1 条历史候选复现 + 1 条历史姿态上的 MPNN 变体）、14/15 共 21 条、13/15 共 4 条。
- 两条**相互独立**的过门机制：① 埋藏界面极性→疏水（`K43L/M`、`E57L+A75S+V99L+E102L`，ifH 42.86→45–50、surfH 仅 0.38–0.39）；② 表面极性/小残基修复（`V5T/L11Q/Y80T/V93T/V104T` 叠在 `E57L+V99I+E102Q` 上，同时把 surfH 压到 0.34–0.39、ifH 抬到 45–50）。最佳：`K43V+E57L+A75T+V99I+E102Q`（ipTM 0.87、ipSAE 0.728、sc_rmsd 1.77、%cdr 0.64、surfH 0.40、ifH 45.45）。
- 我独立核验 104 条候选的产物：design 早于 AF3 输入、reward 的设计副本与提交文件 hash 一致、单 model、A 链在前且等于抗原、B 链等于提交序列、无 HETATM —— **0 处问题**。

**未通过的指标**
- 起始 `seed` 本身只有 6/15（sc_rmsd 18.4、ipTM 0.31）。
- 14/15 的近失集中在两条边界规则：`interface_hydrophobicity`（30.4–42.9，阈值 ≥45，7 条）与 `surface_hydrophobicity`（0.41，阈值 ≤0.40，2 条）；2 条只差 `ipsae`（0.48，阈值 ≥0.6）。
- **A1（任务明确要求的 seed 脚手架 + 只重设计 CDR）失败**：BoltzGen 并未钉住链间姿态 —— 设计对 seed 骨架 RMSD 中位 24 Å（15.5–32 Å），reward 端 sc_rmsd 16–57 Å，最好 12/15；`A1_seedanchor_ifold_47` 甚至 ipTM 0.84 / ipSAE 0.673 但 sc_rmsd 17.87（高置信 ≠ 姿态对）。A2（7eow 脚手架）最好 9/15、0 条过门；ProteinMPNN CDR 重设计最好 12/15。
- 保守路线的关键负结果：CDR2 及邻近框架的极性→疏水替换（T58I/E52L/E44L 等）几乎全部毁姿态（sc_rmsd 23–64）；同一 `102→L` 在 V99L 背景 15/15、在 V99I 背景姿态崩 —— 该杠杆**位点/侧链/背景高度特异**，K43 仅 L/M 过线，I/W/V 各差一项。
- 未完成（如实保留）：A 路线 83 条 pending、B 路线 8 条 pending；宿主 load average ≈1000 拖慢了 Rosetta relax；两条线都只改了 `context-local.json` 的 `host` 字段（GPU 锁命名空间），原 `context.json` 与旧 run 未改动。

**证据路径**
- `workers/routeA-generative/result.md`、`reward-analysis.csv|json`、`reward-0{1..12}/metrics.json`、`candidates-batch-0{1..12}.json`、`candidates/`
- `workers/routeB-conservative/result.md`、`passing-15.json`、`results-all.tsv`、`proxy/calib-relaxed.json`、`reward-0*/metrics.json`
- `workers/_coordinator/final_table.py`（按序列去重的跨路线汇总）、`workers/_coordinator/verify.py`（产物核验）

**下一步建议**
1. 续跑 pending：同一候选文件 + 同一 `--output` 直接再调 `reward`（已算过的不重算）；B 路线还有 18 条（含 `E102Q+K43L`）已定义未评分。
2. 对 15/15 候选做**实验**结合/亲和力、特异性、单体性与表达验证——模型分数不能替代结合证据。
3. 把 A1/A2 的负结果当作口径依据：生成式路线下一轮应改成"把 binder 相对姿态作为硬约束注入"（例如给定 B 链坐标做局部扩散/仅重采样侧链），而不是只固定框架可见性。
4. 在同一 seed 姿态上系统扫描"埋藏界面位点 × 疏水侧链身份"与"表面暴露位点 × 极性替换"的组合矩阵，并注意 `ifH ≥45` 与 `surfH ≤0.40` 是成对约束。