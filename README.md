# Kangti

**Agent 是搜索算法，lab 是实验室。** Agent（DSH/Codex harness 均可）在一个可追溯的
campaign 工作区里观察证据、提出假设、选择干预、设计 VHH 候选并调用固定科学工具；
程序只提供工作区、工具、记录、查询、校验和运行边界，不替它选择父代、策略或停止时机。

当前实现是 `src/lab/`。**V4 校准后的 10 靶点实战：5/10 靶点通过、44 个 pass、
9 个厚 pass（pDockQ2>0.5）**（V2 基线为 2/10）。50 靶点批量筛查与 V2 vs V4 对比见
[`tasks/reports/lab-batch50-report-20261025.md`](tasks/reports/lab-batch50-report-20261025.md)
和 [`tasks/reports/v4-field-comparison-20261026.md`](tasks/reports/v4-field-comparison-20261026.md)；
V4 校准全记录见
[`tasks/reports/reward-v4-calibration-20261025.md`](tasks/reports/reward-v4-calibration-20261025.md)。

![Agent pipeline](docs/agent-pipeline.svg)

## 当前架构

```text
target + task + reward (V2 frozen / V4 by spec) + read-only history
                    │
                    ▼
          src/lab/launch.py  (--harness dsh|codex)
                    │  creates campaign, prompt + prior card, .bin/lab, seed snapshot
                    ▼
               Agent session
   observe → hypothesize → act → read feedback
                    │
          lab CLI / files / science tools
                    │
        ┌───────────┼────────────┐
        ▼           ▼            ▼
   journal.jsonl  artifacts   evaluations
     (facts)      (raw data)   (15-rule gate)
        │
        └── memory projection → next observation
```

- **Agent**：唯一决策者。直接读文件和 artifact，不启动子智能体，不依赖自动策略层。
- **Lab facade**：唯一事实写入入口；记录 experiment、candidate、evaluation、observation 和 tool run。
- **Journal**：append-only 事实流；memory 只是从 journal 重建的只读视图，不是第二事实源。
- **Tools（20 个平面命令）**：每个科学命令是一个原子工具，直接以 `lab <动词>` 暴露：
  - 科学原子：`inspect` `number` `sample` `design` `predict` `perturb` `reward` `doctor`
  - 生成器（"生成是假设，不是通过"）：`boltzgen` `rfantibody` `iggm` `germinal` `bindcraft2`
  - 正交预测器（第二意见，不是评分）：`chai`（Chai-1 全预测）、`esmfold2`（score-only 快速分诊）
  - 投影：`audit` `peers` `priors`（只读地图）
- **Evaluator**：15 规则结构 reward，版本化固定——V2 原文件不动（历史逐位不变）；
  V4 通过 spec 字段 `reward_ruleset: "v4"` 选择（iphob advisory + per-target 锚定卡，
  见 `src/biology/reward_v4.json` 与 `calibration/anchors/`）。
- **GPU**：认为资源充足；不设搜索时间预算或候选配额。超时只用于防止进程挂死。

可编辑流程图：[`docs/agent-pipeline.drawio`](docs/agent-pipeline.drawio)。架构与职责边界见
[`docs/agent-lab.md`](docs/agent-lab.md)，agent 提示词见 [`prompts/lab.md`](prompts/lab.md)。

## 目录

| 路径 | 内容 | 相关文档 |
|---|---|---|
| `src/lab/` | 当前 harness：campaign、journal、memory、工具、evaluation、launcher | `src/README.md` |
| `src/biology/` | 固定科学计算：AF3、ipSAE、Rosetta、ProteinMPNN、编号与 reward rules（V2/V4） | `src/README.md` |
| `prompts/` | 当前 agent 提示词 `lab.md` | `prompts/README.md` |
| `targets/` | 抗原面板与每个 site 的 target context（含 `reward_ruleset` 字段） | `targets/README.md` |
| `calibration/` | reward 校准、亲和力面板（33 真实复合物）、锚定卡、decoy 库 | `calibration/README.md` |
| `docs/` | 架构、流程图与文献 | `docs/README.md` |
| `assets/` | 固定环境、模型、上游源码（mosaic/bindcraft2/esmfold2 等）、缓存和 GPU 锁 | `assets/README.md` |
| `tasks/` | 任务书、报告、分析工具、日志与归档 | `tasks/README.md`、`tasks/handoff.md` |
| `runs/` | 当前 campaign 与只读历史轨迹（不进 Git） | `runs/README.md` |

## 跑一次 campaign

需要可用 GPU、固定的 biology 环境和 harness 凭证。依赖与模型不进 Git，布局见
`assets/README.md`。

```bash
# DSH harness（推荐；--harness codex 为 Codex 路径）
PYTHONPATH=src python3 -m lab.launch \
  --root runs/my-campaign-001 \
  --target gsn --site gsn-vhh-exploration \
  --task tasks/sheets/my-task.md \
  --harness dsh --timeout-seconds 7200
```

`--history` 可重复（传入历史 run 目录或报告），路径只给 agent 读取，不改变当前 journal。
靶点先验卡（历史经验蒸馏：主失败轴、路线 ✓/✗、实验台账）自动注入 prompt。
第一次建议加 `--dry-run` 先检查生成的 prompt。`--timeout-seconds` 只是进程 watchdog，
不是搜索预算。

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

1. `lab status` 和 `lab experiment show` 恢复当前状态；先读靶点先验卡，按需读取历史。
2. 提出可证伪假设：缺的是新 pose/表位，还是已有 pose 上的序列优化？
3. 选择生成器（扩散/梯度/迭代式）或科学原子工具，生成后先廉价分诊
   （metrics CSV / esmfold2 / chai），只把 top-K 送 `lab evaluation run` 评分。
4. 读逐规则失败画像和 artifact，判断是否改变父代、pose、生成器或局部修补。
5. 记录 observation，关闭 experiment 时写结论（含 audit 三指标：通过率/有效独立数/打磨度）；
   只有科学信息枯竭才停止。
