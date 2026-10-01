# Reward 计算器协议 v2

本页的 v2 指 JSON 数据契约 contract_version=2，不等同于科学 Reward v2；两者分别版本化。当前科学版本为 target-MSA v2，历史 v1 仍可按原快照读取。除规则版本外，输出 provenance 必须包含 `candidate_sha256`、`target_sha256`、`reward_sha256`，分别对请求中的 candidates、target、reward 使用 `kangti.io.digest` 计算。存在 `measurement_protocol` 时，还必须包含该对象的 `protocol_sha256`。不包含 workspace 路径作为单独的信任依据，实际输入文件在 target 中带内容哈希。

当前生物 Reward 额外要求 `evaluator=germinal-af3-live` 和固定 `definition_revision`。这不是通过填写字符串就能获得科学认证；计算器责任人仍须完成 [来源审计](reward-audit.md) 中的公开样例复现，并记录工具/权重版本和原始输出。Runner 独立启动计算器；不读取子 Agent 自报指标。

`measurement_protocol.metric_rounding_decimals=4` 指定默认舍入方式；规则中的 `rounding_decimals=2` 对齐上游 PyRosetta 界面指标和 RMSD 的提前舍入；报告同时保留 raw_value 与 value。任何协议或舍入变化都必须发布新的 Reward 版本。

Runner 将已提交的候选复制到 `evaluation/candidates.json`，生成 `request.json`，再运行配置中的外部命令。实现应根据序列和结构文件计算指标，而不是相信 Agent 提交的 metrics 字段。

输入包含 `target`、`candidates`、`reward`、`expected_count` 和只读 `workspace` 路径。候选至少包含唯一的 `id`；抗体候选还应包含真实 `sequence` 和所需结构文件路径。实际结构计算器必须校验结构文件存在、路径属于任务工作区、序列和链标识匹配。

输出结构如下，数值仅展示协议，不是实验结果：

```json
{
  "reward_version": "example-v1",
  "provenance": {
    "evaluator": "registered-metric-calculator",
    "version": "git-commit-or-release",
    "model_weights": "model-version",
    "candidate_sha256": "digest-of-request-candidates",
    "target_sha256": "digest-of-request-target",
    "reward_sha256": "digest-of-request-reward",
    "protocol_sha256": "digest-of-measurement-protocol",
    "definition_revision": "pinned-definition-commit"
  },
  "candidates": [
    {
      "id": "candidate-001",
      "metrics": {"external_iptm": 0.81},
      "metric_models": {"external_iptm": "AF3"}
    }
  ]
}
```

- `reward_version` 必须与本轮固定版本一致，`provenance.evaluator/version` 必填。
- 候选 ID 不能重复或越出提交集合；缺少任一启用指标，标记 incomplete，不能算通过。
- 数值必须是有限数字，布尔指标必须为真正的 JSON boolean，字符串和数值 0/1 不会自动转换。
- 规则规定来源模型时，`metric_models` 必须匹配。例如 Boltz-2 的 ipTM 不按 AF3 阈值验收。
- 配置中声明的最小/最大值用于防止明显量纲错误；计算器负责更完整的归一化与结构语义校验。
- 批次数量或评测数量不完整时，汇总 `pass_rate` 为 null；保留已评测数、通过数和缺失原因。
- stdout/stderr 与外部指标 JSON 均原样归档。非零退出、超时和非法输出按运行错误处理。

诊断 replay 请求额外包含快照后的 `calculator`，provenance 记录其 `calculator_sha256`、运行库版本及 `prediction_executed=false`；这套入口尚未接入生产 campaign。观测可提供 `unavailable_reasons`，判定报告在 unavailable 检查下保留为 detail，不改变缺失判定。真实参考输入与来源约束见 [指标复现](metric-reproduction.md)。

指标实现、阈值或模型版本变化应发布新的 Reward 版本，并对比较集合重新评测；不要在正在运行的轮次中修改验收标准。
