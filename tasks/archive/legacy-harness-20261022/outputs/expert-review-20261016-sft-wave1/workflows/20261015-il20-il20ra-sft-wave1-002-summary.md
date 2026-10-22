两条路线均已收尾（`list_agents` 确认两个子智能体都是 completed，无 running，无 pending 队列）。

**做了什么**
- 并发 2 个原生子智能体、两条路线并行，各自独立把候选送 fresh `reward`（协议 `germinal-af3-il20-target-msa-screening-20260930`，15 项规则，阈值只读 `src/biology/reward.json`）；无嵌套 Codex、无下级派发。
- 路线 A `workers/route-a-anchored/`：BoltzGen `nanobody-anything` **姿态锚定 + 只重设计 CDR2(51..58)**（c1/c3 新 campaign）；补评 16 条历史从未评分的 CDR2 面板设计；对只差 `sc_rmsd` 的候选做**姿态移植（transplant）**；把 error 记录换新 `--output` 重评。
- 路线 B `workers/route-b-conservative/`：以 15/15 锚点姿态（`hist14`）与 `019` 母本做 ProteinMPNN 重采样（22 个库/528 序列）+ 定向单点饱和；并做了跨 run 去重与失败分类。
- 我（主会话）：先侦察 r1a/r1b/wave1-001 的真实 metrics，写两份自包含任务文件，再建跨 run 去重索引 `workers/_coord/scored-index.json`（键 = 序列 + 结构哈希），并发 4 份 `workers/_coord/feedback-0*.md` 做定向反馈与**一次自我更正**。

**结果证据**
- 全 run 共 **184 条候选记录**：**111 条完整 15 项评分**（`workers/*/reward*/metrics.json`）、**38 条 `Sequence numbering failed` 工具失败**（`metrics: {}`）、**35 条部分指标**（塌缩姿态，缺热点接触三项）。
- **28 条唯一 (序列, 结构) 15/15**（全覆盖去重后无重复）：路线 A **19**（`route-a-anchored/result.md`）、路线 B **9**（`route-b-conservative/result.md` §5.1）；另有 **53 条 14/15**。
- 15/15 来源拆分：历史 CDR2 面板复用 6、transplant 换姿态 5、numbering error 重评 4、新 campaign 序列 3、框架突变 1（路线 A）；路线 B 9 条全为本 run 新造序列（如 `b10-q107l-75s93n`：shape 0.61 / ipsae 0.691 / ihyd 57.14，边距最宽）。
- 两条被证实的机制：① **同一序列换新姿态即可过线**（`b01-019-114n23s` 是工具失败，同序列新姿态 `b09-019-114n23s` = 15/15）；② **框架位替换抬 `interface_shape_comp`**（75 A→S、93N/D、81S/76S）——这是本批把近通过候选顶过线的主要杠杆。

**未通过 / 卡点**
- 主瓶颈仍是 `interface_shape_comp`（≥0.6，锚点本身正好 0.60）：路线 B 49 条完整评分里 39 条卡它；其后是 `interface_hydrophobicity`、`percent_interface_cdr`、`surface_hydrophobicity`。
- 过线边距很薄：多条 15/15 的 shape 正好 0.60、surf 正好 0.40、ipsae 仅 0.6045（`b01-019-114n75s`）→ 换姿态很可能掉回 14/15，**不等于稳健候选**。
- 38 条 numbering 工具失败（宿主 CPU 争用下 120 s 超时）——**不是 0/15、也不是未过筛**；已重评的部分里出了 4 条 15/15。

**下一步建议**
- 先补评"已生成未评分"的纯增量池：路线 A `candidates/c2b-fresh.json`(20)、`round2-a.json`(13)；路线 B `sample19noniface-*`、`batch-b06.json`。
- 继续用已验证的高产手段：近过者 **transplant 换姿态**（5/5 成功）、error 换新目录重评、位置 **93/75 饱和**。
- 优先把 shape 从 0.60 推到 ≥0.62 的候选，避免"擦线过"的脆弱设计。
- 所有数字都是模型结构筛选分数（fresh AF3 + PyRosetta/ipSAE），**不是实验结合或 IL20RA 阻断证据**；种子 B 链只是刚体摆放的 KN035 支架、无结合证据，15/15 也不代表真实 binder。