全部子智能体已进入终态（2 个 completed、1 个因 API 侧错误 errored 后由替代会话收尾），无遗留进程，GPU 已释放。

**本批结论**
- 两条路线并行，共 **274 条 fresh reward 评测**（30 个 reward 目录、**258 条唯一序列**），**新增 9 条全新 15/15**（均不在历史 290 条评测 / 285 条唯一序列内），另有 **6 条 14/15、1 条 13/15**。`reward_version` 全部 = `germinal-af3-il20-target-msa-screening-20260930`，A 链 152 aa 全部校验通过。
- 我用自己的算子复算了全部 15 项 gate（不采信子会话自述）：`workers/coordinator/audit.py` → `audit.json`、`final_summary.json`；反作弊检查 `check_design_vs_prediction.py` → **0/274 设计结构与 AF3 预测逐字节相同**，无回填。

**新增 15/15（9 条，全部新序列）**
- 路线 A（A 系 137 aa，母本 `alt036E104Y_K105R` + 1 个远离 paratope 的框架表面点）：`L18V`（ipsae 0.663）、`S25T`（0.630）、`G44E`（0.625）、`R73K`（0.649）、`L87V`（0.645，hbonds 11）；sc_rmsd 2.64–3.25、ipTM 0.80–0.81。
- 路线 B（B 系 129 aa，从已知 15/15 母本积累有效点）：`b1_S105A_A23S`（ipsae 0.6735）、`b1_A23S_N110L_A53S_Y99H`（0.7003）、`b2_A23S_S105A_Y84H`（shyd 0.30）、`b4_A23S_S105A_Y84H_S30A`（**ipSAE 0.7372 / hyd 53.33 / shyd 0.35，唯一满足 hyd≥48 且 ipSAE≥0.63 的安全边际**）。
- 另有 1 条 15/15 是已知母本的独立重复（`r2-a-pose-00`），已单独标注为复核。

**未通过指标与卡点**
- **失败几乎全部发生在 AF3 推断阶段**：243/274 行 `short_circuited="stage_i"`；规则失败计数 `ipsae` 243、`ipTM` 230、`pTM` 224、`pdockq2` 221、`pAE` 220、`pLDDT` 132；真正测到的几何失败只有 `interface_hydrophobicity` 5 条、`interface_shape_comp` 3 条。
- 最近的 14/15：路线 A `V94I` 只差 `shape_comp 0.59`（差 0.01）、`R78K` 0.57；路线 B `b1_A23S` hyd 40.0（差 5.0）、`b2_A23S_S105A_{A92S,L11N,V128T}` hyd 43.75（差 1.25）。13/15 `alt_design-alt_097` 卡 shape 0.53 + hyd 27.27。
- **A 系单点改动极度脆弱**：118/113/116/117/119 等 23 个单点全部在推断阶段崩（ipTM 0.09–0.45、ipSAE≈0）；可行方向只有"母本 + 远端框架表面点"。路线 B 同样：`E116→疏水` 13/13 全崩、`A53S` 与 `S105A` 同现即崩。

**重要口径变化（影响与历史对比）**
- 今天的评测器在 Stage I（AF3+ipSAE）已挂推断 gate 时**有意 early-exit**，跳过 PyRosetta，9 项几何 gate 记为 `not_evaluated`（`src/biology/measure.py`）。这些几何值是**未测量，不是测得失败**，且此类候选不可能达 15/15；昨天的 run 对每个候选都算满 15 项，对比时要区分。`artifact_provenance.mutations=["different_length_from_reference"]` 只是与 seed 长度不同的注解，与成败无关。

**生成式路线的真实结论**
- BoltzGen `nanobody-anything` 在母本 scaffold 上"只重设计 CDR1/CDR2"**并不能锚住姿态**（产出≈母本序列、整体漂移 20–40 Å，`analysis` 步会挂）——这是本批最有价值的负面证据。池子复用（panel2 已建未评的 220 个 A/B 复合物）与生成式设计批量送评，产量远低于"母本 + 表面点"的局部重设计。

**未完成 / 工具失败**
- `workers/route-b-conservative/reward-b3a` 仍有 1 条 `pending`：子会话的构建 bug（sequence 与 PDB 不一致）已修并在 `reward-b3a2` 重投（8/8 完成，0 过线）——保留不删，**非阴性**。3 条 ANARCII 编号失败已在 `reward-b5` 重投并跑通。无 AF3 `returncode -9`。路线 A 原会话因 API 错误中断，最终 `result.md` 由替代会话定稿。
- 未做路线 B 的 `r2-b-` 独立重复（时间全部用于扩量）。

**证据路径**
- 子会话报告：`workers/route-a-pose-anchored/result.md`、`workers/route-b-conservative/result.md`
- 主会话复核：`workers/coordinator/{audit.py,audit.json,final_summary.json,history_sequences.json,build_history_seqs.py,check_design_vs_prediction.py,design_vs_prediction.json}`
- 设计结构与评分：路线 A `workers/route-a-pose-anchored/{designs/,reward-*/,summary-table.txt}`；路线 B `workers/route-b-conservative/{designs-b*/,reward-*/,analysis/summary.json}`

**下一步建议**
- 优先补 `V94I` 的 `shape_comp 0.59`（差 0.01，全 run 最近）与 `b2_A23S_S105A_{A92S,L11N}` 的 hyd 43.75（各差 1.25）；`b4_A23S_S105A_Y84H_S30A` 是当前边际最厚、最适合送实验验证的候选。
- 若继续扩量，走"已验证母本 + 单个远端表面点/极性→Ala"的局部重设计，不要投算力在 CDR 重采样或 de novo 姿态上；`ipsae 0.5992–0.5940` 这条 0.6 天花板需要靠改变母本而不是加修饰来突破。
- 以上全部只是固定 15 项结构筛选的**模型评分，不是实验结合证据**。