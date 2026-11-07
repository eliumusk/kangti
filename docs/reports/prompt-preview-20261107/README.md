# 当前 cold / warm 提示词预览

本文件现为修改前存档；当前精简版本见 [新版提示词说明](../prompt-optimized-20261107/README.md)。

这些文件由当前 `build_prompt()` 与 `task_text()` 展开，保留现行文本，没有趁预览修改搜索策略。未启动 Agent、模型推理、科学计算或 GPU worker。预览使用 CEP164-NTD、每轮 7200 秒。

每轮完整输入由四部分组成：公共 Lab 提示词、当前 campaign 合同与经验事实、开放探索任务书、本轮 cold/warm 条件。另外，DSH 会提供自己的通用运行指令；这里展示的是项目实际提交给 harness 的文本，不冒充整个模型请求。

| 文件 | 模式和内容 | 当前字符数 |
|---|---|---:|
| [cold-isolated.md](cold-isolated.md) | 纯冷启动：没有其他 campaign 的经验，提供 seed 和公共检索能力 | 7,579 |
| [first-round-shared.md](first-round-shared.md) | 当前默认“首轮”：新 campaign，已经载入同靶点两个历史 campaign | 14,268 |
| [warm-example.md](warm-example.md) | warm 文本样例，展示现有 CEP164 campaign 的真实累计事实 | 13,346 |

“cold”在默认 shared 模式下只是当前 campaign 的首轮，不代表没有同靶点经验。真正隔离的冷启动必须明确配置 `isolated`。

warm 样例引用 `runs/20261107-qwen10-verified-001/cep164-ntd/campaign` 已经完成的 cold/warm 累计记录，并只注入该 campaign 的事实。它展示的是实际数据下的格式，**不是新实验尚未发生的 cold 结果**。新实验的实际 warm 文本必须等上一轮完成后再生成。样例交接文件见 [warm-facts-example.md](warm-facts-example.md)。

新 campaign 的两个预览使用临时 `kind=test` 工作区，里面的 ID/路径仅用于展示，临时目录已清理；不能拿预览中的 CLI 路径直接运行实验。源文件哈希、生成时间和旧 journal 截止边界记录在 [manifest.json](manifest.json)。原实验 journal 未改写。

只想看每轮差异，可直接读取：

- [纯冷启动附加条件](cold-isolated-round.md)
- [默认首轮附加条件](first-round-shared-round.md)
- [warm 附加条件](warm-round.md)
- [公共提示词](common.md)
- [开放探索任务书](research-task.md)

预览发现的待讨论点：

1. BindCraft2 已从默认工具菜单隐藏，但公共提示词仍有一整条介绍，文字没有完全同步。
2. 公共提示词与任务书重复说明独立性、预算、来源和停止；当前文本比必要的执行规则长。
3. “独立候选”“有效序列多样性”仍是目标性描述，没有可操作的家族定义。本轮尚未修改该科学口径。
4. warm 主要通过事实反馈和现存对象恢复工作；其固定指令本身没有加入新的发现策略。继承更多事实并不自动保证探索更多独立家族。

建议的下一场观察实验：CEP164-NTD / Qwen3.8-Flash，1 轮纯 cold + 1 轮 warm，各最多 2 小时；warm 只继承这次 cold 的事实，保持同一 V4。这个条件适合先观察新查询和事实交接的实际使用，也避免把历史已有的几十条 pass 混成新成果。若主要想验证跨 campaign 的完整靶点经验池，则使用 shared 首轮，应如实称为有历史的启动。
