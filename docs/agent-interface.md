# 探索工具与方法交付接口

本文件说明接口；本次目标、输入路径、来源、预算和评分协议以 task.json 及入口索引引用的配置为准。历史结果留在原 workspace，按需读取。

## 工具

通过 `python3 -m kangti tools list` 查看当前工具，`python3 -m kangti tools <工具名> --help` 查看参数。上下文由环境提供；`tools doctor --output <目录>` 检查安装情况，`tools budget` 返回时间、提交预留时间和昂贵调用余额。

每次 `--output` 使用新的 workspace 相对路径；`--source`、`--structure`、`--candidates` 也是 workspace 相对路径。需要检查只读输入结构时，先复制到当前 workspace。共享模型已经安装，额外方法可用原生 Python/PyRosetta 实现。

- `sample`：在参考或 `--source` 骨架上用 ProteinMPNN 采样；抗原 A 固定，`--positions` 为 B 链从 1 开始的位置/范围或 all。它不是抗体专用模型，模型似然不等于结合质量。
- `design`：等长突变和 Rosetta 侧链重排。不同长度/骨架可由其他真实构建程序生成，仍可送入 Reward。
- `inspect`：检查单模型 A/B 链、标准残基、连续编号及完整骨架；`number`：从完整 VHH 序列获得 IMGT 编号。
- `reward`：对候选执行新 AF3 推理和固定的全部门槛。输入检查失败会在扣昂贵调用额度前返回；完整报告、结构和日志在本次 output 中。
- `predict`：单独 AF3 诊断，也使用昂贵调用预算。CPU 采样不占该额度。

候选 JSON 是数组，每项包含 `id`、`sequence`、`structure_file`。例如：

```json
[{"id":"candidate-1","sequence":"完整大写氨基酸序列","structure_file":"build/design.pdb"}]
```

单次候选数由工具配置限定，最终提交数见 task.json。结构须为抗原 A 在前、VHH B 在后，各链从 1 连续编号且骨架完整，序列与提交候选和固定抗原一致。Reward 从序列重新编号；用户注释不能替代编号。

AF3 使用序列与固定 MSA/协议，不把设计 PDB 用作模板；仅改变设计坐标不会改变序列预测输入。设计结构参与部分比较项。解释反馈时先确认指标依赖的输入，保持构建产物和测量证据真实。

## 可重跑交付

接口为：

```bash
python3 workflow.py --task task.json --parameters parameters.json --output candidates.json --seed 20260929
```

从 task.json 的目标输入路径与共享工具生成候选，不硬编码本次 runs 的绝对路径或依赖探索目录。复现最终选中的生成方法即可，无需重新搜索全部失败分支。

`pipeline.json` 示例：

```json
{"schema_version":1,"name":"vhh-design","version":"1","method":"方法说明","change_summary":"本次变化","parent_sha256":"","entrypoint":"workflow.py","parameters":"parameters.json","files":["workflow.py","parameters.json"]}
```

entrypoint 是 files 中的 Python 文件名，不是命令；parameters 是 files 中独立的 JSON 文件。依赖的小型源码/配置全部列入 files，不包含模型权重、大型结构或预测文件。指定父任务时 parent_sha256 使用其 pipeline.content_sha256，否则为空。

持续保存当前可运行版本，为交付预留时间。最终 JSON 的 pipeline_file 和 candidates_file 指向实际文件。宿主将源码/参数复制到干净 workspace，禁用网络与模型凭证，独立重跑并评分；提交与重跑的候选 ID、序列必须一致。

completed 表示真实交付了候选和方法，不要求计算通过；blocked 表示无法交付，需说明实际障碍。内部反馈、最终外部复核及父候选复用应如实区分。
