# Lab 评价复用与科学归因修复

五项改造已完成。V4 阈值、硬门/参考属性、样本选择、编号定义、Rosetta 设置和锚定配置未调整；原生产 campaign 的 journal 与科学产物未改写。

## 定位与生产核对

| 功能 | 实现 |
|---|---|
| `evaluate` 请求、幂等与任务 | `src/lab/cli.py`、`api.py`、`jobs.py` |
| V4 评价编排与对象登记 | `src/lab/operations.py` |
| AF3 输入、预测、测量 | `src/biology/predict.py`、`measure.py`、`operations.py` |
| `show results` | `src/lab/facts.py`、`api.py`、`views.py` |
| `show summary` / `show history` | `src/lab/lab.py`、`history.py` |
| `tools show` | `src/lab/registry.py`、`cli.py` |
| 新增复用与提示实现 | `src/biology/prediction_cache.py`、`src/lab/transparency.py`、`interaction.py` |

只读核对 `runs/20261108-vhh-skills-fleet-001/gsn/campaign`：

- `cand-fa96ed15b7cb6e879bb05b83` 有 18 份评价、18 个设计结构，18 份 AF3 full-confidence 文件只有一种内容哈希。
- `cand-a4f1f363fc16d48e8b3c7aad` 有 5 份通过评价、5 个结构，仍然只有一条序列；其 AF3 full-confidence 文件也只有一种内容哈希。

这些事实不证明其他结合模式不可检验，也不能作为独立重复实验的方差估计。本次未重新核算或更改已经按序列去重的 336 条新增结果。

## 行为与数据合同

1. **两级复用。** 完整评价按 candidate/structure/contract 复用；AF3 单独按真实输入序列、MSA 内容、种子、模型权重与配置缓存。设计坐标、structure ID、实验 ID 不进入 AF3 键。最多六条缺失预测仍合批执行。跨进程文件锁、原子清单和内容哈希保护复用，未提交或失败的预测不作为命中，损坏缓存明确报错。
2. **指标来源清楚。** AF3 Prediction 与其输出 Structure 正式登记；各设计 Evaluation 关联 Prediction。编号、ipSAE、八项预测几何指标可复用；`sc_rmsd` 仍分别执行原有的设计抗原对齐与抗体 RMSD 计算。`show results` 区分 `design_input`、`model_prediction`、`design_vs_prediction_consistency`，并说明预测原始坐标与松弛后坐标的指标来源。
3. **复用不冒充新实验。** Job 幂等命中与完整评价命中均有明确提示，简短输出不会丢掉 `[CACHE HIT]` / `[SHARED PREDICTION]`。`EvaluationUse` 只记录请求归因，不新增 Evaluation、Candidate 或科学结论。结果行的 `evaluation_reused` 表示最近一次已记录请求；查看结果本身不做计算。混合批次逐项报告复用，顶层布尔值只有全部评价命中才为 true。
4. **去重统计。** `show results` 的单一 JSON 合同变为 `{summary, matching_rows, rows}`，统计在筛选后、分页前计算。`summary` 和 `results` 同时区分通过评价记录、通过结构、唯一序列和父骨架，并高亮同序列多结构。父骨架按记录的来源链根节点计数，相同根文件哈希合并；不是几何聚类或结合模式数。
5. **历史解释与循环提醒。** 显式 `show summary/history` 把笔记、假设和结论放入 `unverified_historical_notes`，带未验证解释警告。自动启动材料继续只继承客观事实。CDR3 分布仅使用已保存的 IMGT 编号，未知值单列。连续至少三次同命令且无实质状态变化会附加 `[LOOP WARNING]`；心跳、revision 和评价访问记录不重置计数，新阶段、产物或笔记会重置。服务使用认证会话区分计数，宿主直接调用使用会话标识或终端会话。

`--new-attempt` 只新建任务尝试，不能绕过固定条件的评价和预测复用。工具说明支持 `lab tools show evaluate`、`lab tools show structure repack`，也支持完整 operation 名。

缓存作用域为当前 campaign，可跨该 campaign 的会话和进程重启复用。旧运行没有保存 Prediction ID 的记录保持“未记录”，不补造共享身份，不自动迁入新缓存。保留的 V4 必需来源字段 `prediction_executed: true` 表示证据确实来自已执行的 AF3；新增的逐候选复用字段说明当前调用是否新算。

## 验收证据

完整自动测试：

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests
```

**245 项通过**。新增用例验证双姿态、完全重放、并发、预测条件变化、缓存损坏、预测失败后重试、取消、四种输出格式、去重分页、历史解释隔离及会话循环提醒。现有 repack 测试还验证了主链坐标只存在 PDB 精度范围内的数值误差。

真实产物回放保存在 `runs/20261108-lab-transparency-acceptance/`，campaign 类型为 `test`。来源是 GSN 的 `eval-a2dbb0c92de84d53`，显式导入原设计；AF3 边界返回原生产产物，并逐项确认真实 AF3 请求与产物哈希一致，**未执行新的 GPU 推理**。编号、ipSAE、Rosetta 和 RMSD 使用真实实现。

| 验收项 | 实际结果 |
|---|---|
| 原设计重算 | 所有 V4 指标与生产记录一致 |
| 抗体沿 x 平移 1 Å | 共享同一 Prediction；RMSD 从 2.41 变为 2.09 |
| 两个姿态 | AF3 边界只调用一次；两份独立设计评价 |
| 同结构重放 | 返回已有 Evaluation，明确 `[CACHE HIT]` |
| 去重汇总 | 2 个通过结构、1 条唯一序列、1 个父骨架 |
| 新进程读取缓存 | AF3 调用为 0，预测几何复用，全部指标不变 |
| 真实 CLI | 独立 Job 进程的评价命中、幂等重放、results JSON 和两个 tools show 均通过 |

机器可读证据见 [lab-transparency-acceptance-20261108.json](lab-transparency-acceptance-20261108.json)。其中列出真实输出路径、Evaluation/Prediction ID、复用标记、CLI 输出文件和原生产 journal 未变的核对结果。
