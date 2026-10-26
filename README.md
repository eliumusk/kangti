# Kangti

**Codex 是搜索算法，harness 是实验室。** Codex 在一个可追溯的 campaign 工作区里观察证据、
提出假设、选择干预、设计 VHH 候选并调用固定科学工具；程序只提供工作区、工具、记录、查询、
校验和运行边界，不替它选择父代、策略或停止时机。

当前实现是 `src/lab/`。V4 校准后的 10 靶点实战：**5/10 靶点通过，44 个 pass，
9 个厚 pass（pDockQ2>0.5）**。50 靶点批量筛查 + V4 实战对比见
[`tasks/reports/lab-batch50-report-20261025.md`](tasks/reports/lab-batch50-report-20261025.md)
和 [`tasks/reports/v4-field-comparison-20261026.md`](tasks/reports/v4-field-comparison-20261026.md)。

![Agent pipeline](docs/agent-pipeline.svg)

## 当前架构

```text
target + task + fixed reward + read-only history
                    │
                    ▼
          src/lab/launch.py
                    │  creates campaign, prompt, .bin/lab, seed snapshot
                    ▼
               Codex session
   observe → hypothesize → act → read feedback
                    │
          lab CLI / files / science tools
                    │
        ┌───────────┼────────────┐
        ▼           ▼            ▼
   journal.jsonl  artifacts   evaluations
     (facts)      (raw data)   (15/15 gate)
        │
        └── memory projection → next observation
```

- **Codex**：唯一决策者。直接读文件和 artifact，不启动子智能体，不依赖自动策略层。
- **Lab facade**：唯一事实写入入口；记录 experiment、candidate、evaluation、observation 和 tool run。
- **Journal**：append-only 事实流；memory 只是从 journal 重建的只读视图，不是第二事实源。
- **Tools**：每个科学命令是一个原子工具，直接以 `lab <动词>` 暴露（`inspect / number /
  design / sample / predict / reward / doctor` 调用固定 `src/tools.py`，`boltzgen` 生成新
  VHH backbone/pose）；生成与设计都只是假设，过门仍由同一 evaluator 判定。
- **Evaluator**：固定 15 规则 reward；不改阈值、不补默认值、不隐藏失败。
- **GPU**：认为资源充足；不设搜索时间预算或候选配额。超时只用于防止进程挂死。

可编辑流程图：[`docs/agent-pipeline.drawio`](docs/agent-pipeline.drawio)。架构与职责边界见
[`docs/agent-lab.md`](docs/agent-lab.md)，agent 提示词见 [`prompts/lab.md`](prompts/lab.md)。

## 目录

| 路径 | 内容 | 相关文档 |
|---|---|---|
| `src/lab/` | 当前 harness：campaign、journal、memory、工具、evaluation、launcher | `src/README.md` |
| `src/biology/` | 固定科学计算：AF3、ipSAE、Rosetta、ProteinMPNN、编号与 reward rules | `src/README.md` |
| `prompts/` | 当前 agent 提示词 `lab.md` | `prompts/README.md` |
| `targets/` | 抗原面板与每个 site 的 target context | `targets/README.md` |
| `calibration/` | reward 校准与外部数据证据 | `calibration/README.md` |
| `docs/` | 架构、流程图与文献 | `docs/README.md` |
| `assets/` | 固定环境、模型、上游源码、缓存和 GPU 锁 | `assets/README.md` |
| `tasks/` | 任务书、报告、分析工具、日志与归档 | `tasks/README.md`、`tasks/handoff.md` |
| `runs/` | 当前 campaign 与只读历史轨迹（不进 Git） | `runs/README.md` |

## 跑一次 campaign

需要可用 GPU、固定的 biology 环境和 Codex 凭证。依赖与模型不进 Git，布局见
`assets/README.md`。

```bash
PYTHONPATH=src python3 -m lab.launch \
  --root runs/20261023-cfl1-vhh-lab-001 \
  --target cfl1 --site cfl1-vhh-exploration \
  --task tasks/sheets/my-campaign.md \
  --history runs/archive/20261022-pre-lab/20261020-cfl1-vhh-loop-v1r2-001
```

`--history` 可重复，路径只给 agent 读取，不改变当前 journal。第一次建议加 `--dry-run`，
先检查生成的 prompt。`--timeout-seconds` 只是进程 watchdog，不是搜索预算。

启动器会在 campaign 内留下：

```text
lab.json                 target/site/context 冻结
journal.jsonl            append-only 事实流
inputs/seed-complex.pdb  target seed 快照
.bin/lab                 绑定当前 campaign 的 CLI
launches/launch-NNN/     task、prompt、console、stderr、final summary
artifacts/               工具原始产物与 reward 输出
```

## Agent 的工作循环

1. `lab status` 和 `lab experiment show` 恢复当前状态，按需读取历史。
2. 提出可证伪假设：缺的是新 pose/表位，还是已有 pose 上的序列优化？
3. 调用科学工具或自己写科学变换，注册候选，经 `lab evaluation run` 评分。
4. 读逐规则失败画像和 artifact，判断是否改变父代、pose、生成器或局部修补。
5. 记录 observation，关闭 experiment 时写结论；只有科学信息枯竭才停止。
