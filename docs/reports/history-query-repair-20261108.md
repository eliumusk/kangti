# 事实经验与研究日志查询修复

`show history --verdict pass --limit 1` 此前会额外返回所有授权 campaign 的假设、笔记和结论，分页只约束事实行。现在 `history` 与 `summary` 只提供事实和对应的 `journal_command`；`show journal <campaign-id>` 读取该 campaign 的研究记录。没有增加 include-notes 或 notes-limit 开关。

研究日志默认每页 20 条，沿用已有 `--offset/--limit`，以 `next_offset` 指示后续页。它保留记录 ID、时间、Experiment 状态、原文和证据引用，只访问当前 campaign 或已授权的冻结历史前缀。日志是 Experiment/Note 对象的视图，不是原始事务日志。

实现上，`lab/history.py` 保留来源范围、前缀校验和历史导入；`lab/queries/history.py` 管理事实查询与启动摘要；`lab/queries/journal.py` 管理研究日志分页。启动摘要直接从所有授权来源选取每个结构最新评价中的最近示例（pass/fail/incomplete 最多 3/3/2 条），无需先构造完整 results。示例不是最佳候选排名或独立家族。

## 验证

50 个针对性测试和全量 258 个测试通过。新增覆盖：笔记体积不影响事实页、日志默认分页与跨页完整性、仅投影页内正文、冻结前缀不泄漏后续笔记/结论、隔离范围、过滤排序后分页、四种输出格式、启动摘要能选取第一页以外的发现。沿用的测试还覆盖历史导入、warm 轮继承和 V4。

以提交 `b576240` 的查询实现为基线，使用 `runs/20261108-vhh-skills-fleet-001` 原始数据执行只读回放。统计为 JSON 字符数，不是 token 数。

| 查询一条 pass 事实 | 修复前 | 修复后 | 原先自动附带的解释记录 |
|---|---:|---:|---:|
| GSN | 56,483 | 11,150 | 57 |
| CEP164 | 65,128 | 22,974 | 48 |

返回的候选事实行、匹配数和 campaign 科学统计逐项相等；全部 57/48 条解释记录都能沿授权 campaign 的日志入口取回，原文和证据引用一致。查询前后所有涉及的科学 journal 哈希相同。结构化证据见 [history-query-replay-20261108.json](history-query-replay-20261108.json)。

## 边界

此次没有修改 V4、运行新 GPU 推理或启动科研 Agent。验证结果证明读取合同改善，不能据此宣称探索效率已经提高。Store 仍需重放授权 journal，事实查询仍会构造事实行以全局过滤/排序；未声称实现数据库级分页或返回体的固定字节上限。大规模查询性能应依据后续运行数据再优化。
