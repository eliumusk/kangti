Both sub-agents are in terminal state (`completed`), no reward processes remain, and all key artifacts verify. Final summary:

**结论**

两条路线并行跑完，本 run 用固定口径（`germinal-af3-cd9-ec2-target-msa-screening-20261003`，AF3 seed `20260929`，2 扩散样本选 best）fresh 评了 **263 条候选：0 error、0 pending**，做出 **3 条不同序列的 15/15（4 条通过记录）**：

| 序列（相对 seed 4E8） | 来源 | sc_rmsd | ipsae | ipTM | 其它 |
|---|---|---|---|---|---|
| `I57V+T58S+G111A` | route-b `reward-01` + route-a `reward-01`（**各自独立设计文件**复现） | 1.79 / 1.77 | 0.6292 | 0.83 | ifhyd 47.06 |
| `S54N+I57V+T58S+A106N+G111A+S112Y` | route-a `reward-06` `ra-nn2-112Y` | **1.66** | 0.6269 | **0.84** | pdockq2 0.8588、ptm 0.89、plddt 0.9206 |
| `V48I+I57V+T58S+G111A` | route-b `reward-06` `r10-v48i` | **1.57** | 0.6251 | 0.81 | ifhyd 50.0、pdockq2 0.8006 |

起点是上一批 `wave1-001` 在 09:40 被中断前**从未正式报出**的一条 15/15（`i57v-g111a-p58S`）。本 run 先把它逐位复现，再做出两条新序列。

**保留的 14/15（单条规则未过，未丢弃）**
- `S54N+I57V+T58S+T99S+A106N+G111A`（`ra-nn2-99S`）：唯一未过 `interface_hydrophobicity=43.75`（≥45）；`ipsae 0.628`、`sc_rmsd 5.61`、`pae 7.153`、其余全过。
- `S54N+I57V+T58S+A106N+G111A`（0.5787）、`S54N+I57V+T58S+A106D+A108S+G111A`（0.5711）、`S54N+I57V+T58S+A106N+A108S+G111A`（0.5689）：`ipTM 0.82`、`plddt 0.915–0.918`、`pdockq2 0.815–0.822`（与 15/15 同级），只差 `ipsae` 0.02–0.03，Stage I 短路未跑到几何阶段。

**两条路线实际做了什么**
- Route A（`workers/route-a-pose-anchored/result.md`）：BoltzGen `nanobody-anything`（rim-only 掩码 + 热点 48/62/64，两次生成）+ ProteinMPNN，**每个序列都用 PyRosetta 建在实验姿态上**（框架 CA RMSD 0.000 Å），72 条 measured、7 次 reward。证明工具能锚住**设计**姿态（refold 后 0.69–2.19 Å），墙在 AF3 从序列重预测。
- Route B（`workers/route-b-conservative/result.md`）：先复现 15/15，再做 58 位全系列定点替换、111 位、消融族、以及 15/15 背景上 50+ 框架/CDR 单点，162 条唯一序列、7 次 reward、154 个新建设计。

**为什么大部分候选过不去（可复核机制）**
- `ipsae` 是**单残基最大分**（不是界面平均）：抗原侧残基需 meanPAE ≤3.35、binder 侧 ≤2.60。失败时 `ipsae`/`ipTM`/`ptm`/`pdockq2`/`pae` **一起崩**——AF3 换了姿态，不是 4 条独立规则。
- 姿态锁极窄且上位：`I57V` 是必要使能；`G111A` 不接触抗原但必需；`S54N`+`A106N` **只有同时存在**才保姿态（各自单点都掀翻）；`S112Y` 只在那一对上起作用，`T99S`+`S112Y` 不叠加。15/15 母本邻域 59 个单点里只有 1 条仍 15/15，新 15/15 邻域 0/16。
- 抬抗原侧置信度（15/15 的扛分残基是 A48/A50）没有安全杠杆：接触 A48/A49/A50 的 binder 残基是 B53/B100/B101/B102/B30/B31，全在“一改就掀翻”的核心排。

**未通过指标 / 未解决问题**
- `ipsae` 是主要瓶颈（除三条例外，全靶点历史 421 条 measured 里只有 5 条 ≥15/15）；其次是 `interface_hydrophobicity`（`ra-nn2-99S` 43.75）与 `sc_rmsd`（`ra-nn2-99S` 5.61，离 6 仅 0.39）。
- 16 个生成式 + 全 CDR 重设计的组合 0 条过线；三台生成式工具都没能把“设计姿态锚定”转成“AF3 重预测姿态锚定”。

**环境问题（如实记录）**
本 run GPU 全排在 `GPU-node001`。59 次采样里 55 次 8 张卡全被同宿主其它 run 锁住，**只有 3/59 次存在可租卡**（free 锁且空闲 ≥20 GB），单次 `waiting_gpu` 最长 35 min；`GPU 0` 多次因空闲 19984 MiB（比阈值少 16 MiB）而不可租。未绕过 lease，全部排队时间记账在各自的 `reward-0N/attempt-*/call.json` 与 `result.md`。另有一个操作坑：候选 `id` 含 `+` 会让 `reward` 直接失败（`safe_id` 规则）。

**证据路径**
- 通过候选：`workers/route-b-conservative/reward-01/{reward-report.json,metrics.json}`、`workers/route-a-pose-anchored/reward-01/`、`workers/route-a-pose-anchored/reward-06/reward-report.json`、`workers/route-b-conservative/reward-06/reward-report.json`
- 全量汇总：`workers/shared/history-measured.csv`（421 行，脚本 `workers/shared/collect_history.py`）、`workers/shared/audit_no_backfill.py`（234 个设计 sha256 vs 715 个 AF3 产物，**0 条回填违规**）、`workers/shared/gpu-contention-note.md`、`workers/main-audit/gpu-watch.csv`
- 机制分析：`workers/shared/main-audit/ipsae_decompose.py`、`iface_contacts.py`、`pose_check.py`；主会话反馈 `workers/*/findings-from-main-0{1..5}.md`

**下一步建议**
1. 只在已过线母本上**滚动叠点**（本批证明单点命中率 ≈1.7%、新母本邻域 0/16，且必须按“过线后再叠”的顺序）。
2. 优先攻 `ra-nn2-99S` 的唯一未过规则：把 `T99S` 换成 `T99{F,Y,W}` 或叠加 `S112Y`（提亲水面），并守住 `sc_rmsd`/`pae` 余量。
3. 把 trio（`T58S`/`V48I`/`S54N`+`A106N`）当作三条独立“姿态使能路径”，看能否两两组合出余量更大的 15/15。
4. 若继续，先让运维清理 `GPU-node001` 的残留锁/复核 20 GB 阈值，否则任何路线都跑不动。
5. 以上全部是**结构筛选数值**，不是实验结合证据，也不能外推到全长膜 CD9。