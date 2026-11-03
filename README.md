# Kangti

**Agent 是搜索算法，lab 是实验室。** Agent（DSH/Codex harness 均可）在一个可追溯的
campaign 工作区里观察证据、提出假设、选择干预、设计 VHH 候选并调用固定科学工具；
程序只提供工作区、工具、记录、查询、校验和运行边界，不替它选择父代、策略或停止时机。

当前实现是 `src/lab/`。**V4 校准后的 10 靶点实战：5/10 靶点通过、44 个 pass、
9 个厚 pass（pDockQ2>0.5）**（V2 基线为 2/10）。50 靶点批量筛查与 V2 vs V4 对比见
[`docs/reports/lab-batch50-report-20261025.md`](docs/reports/lab-batch50-report-20261025.md)
和 [`docs/reports/v4-field-comparison-20261026.md`](docs/reports/v4-field-comparison-20261026.md)；
V4 校准全记录见
[`docs/reports/reward-v4-calibration-20261025.md`](docs/reports/reward-v4-calibration-20261025.md)。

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
- **Tools（19 个平面命令）**：每个科学命令是一个原子工具，直接以 `lab <动词>` 暴露：
  - 科学原子：`inspect` `number` `sample` `design` `predict` `perturb` `reward` `doctor`
  - 生成器（"生成是假设，不是通过"）：`boltzgen` `rfantibody` `iggm` `germinal` `bindcraft2`
  - 正交预测器（第二意见，不是评分）：`chai`（Chai-1 全预测）、`esmfold2`（score-only 快速分诊）
  - 投影：`audit` `peers` `priors` `verify`（只读地图与第二意见）
- **Evaluator**：15 规则结构 reward，版本化固定——V2 原文件不动（历史逐位不变）；
  V4 通过 spec 字段 `reward_ruleset: "v4"` 选择（iphob advisory + per-target 锚定卡，
  见 `src/biology/reward_v4.json` 与 `calibration/anchors/`）。
- **GPU**：认为资源充足；不设搜索时间预算或候选配额。超时只用于防止进程挂死。

架构与职责边界见 [`src/README.md`](src/README.md)，agent 提示词见
[`docs/prompts/lab.md`](docs/prompts/lab.md)。

## 目录

| 路径 | 内容 |
|---|---|
| `src/lab/` | 当前 harness：campaign、journal、memory、工具、evaluation、launcher |
| `src/biology/` | 固定科学计算：AF3、ipSAE、Rosetta、ProteinMPNN、编号与 reward rules |
| `targets/` | 抗原面板与每个 site 的 target context |
| `calibration/` | 外部校准数据、亲和力面板、锚定卡与 decoy 库 |
| `docs/` | 架构、agent prompt、可复用任务输入、报告与文献 |
| `assets/` | 固定环境、模型、上游源码、缓存和 GPU 锁 |
| `scripts/` | 仍有现行用途的启动、审计与校准脚本；一次性脚本不保留 |
| `runs/` | campaign、分析研究与原始证据（不进 Git） |

实验事实只以 run 内的 `journal.jsonl` 和 artifacts 为准。`docs/reports/` 是派生的阅读材料，
不是第二事实源；可复用任务输入在 `docs/prompts/tasks/`，实际输入由启动器冻结在 run 内。

Run 目录建议命名为 `YYYYMMDD-<target>-<purpose>-NNN`，但名称只供人阅读。机器身份来自
`lab.json` 的 `campaign.target/site`。Campaign 只有两类：`experiment`（默认，进入靶点经验与
freshness）和 `test`（冒烟/临时测试，不进入历史）。例如 GLM warm 实验无论目录写
`arc-nl` 还是 `arcnl` 都按 `lab.json` 归入 `arc-nl`；`predict` smoke 启动时加
`--kind test` 即不会影响后续实验。空 journal 和 `archive/studies` 也不纳入经验。
`lab priors` 的 `sources` 列出实际经验来源。没有单独的 run 注册表或手工经验台账。

## 跑一次 campaign

需要可用 GPU、固定的 biology 环境和 harness 凭证。依赖与模型不进 Git，布局见
`assets/README.md`。

```bash
# DSH harness（推荐；--harness codex 为 Codex 路径）
PYTHONPATH=src python3 -m lab.launch \
  --root runs/my-campaign-001 \
  --target gsn --site gsn-vhh-exploration \
  --task docs/prompts/tasks/my-task.md \
  --harness dsh --timeout-seconds 7200
```

DSH 与 Codex 都通过 `--model` 实际选模；DSH 可选模型目录在 `config.toml` 的
`runtime.dsh.models`，省略时使用默认模型。`--history` 可重复（传入历史 run 目录或报告），
路径只给 agent 读取，不改变当前 journal。正式 experiment 默认自动注入靶点先验卡；
临时运行加 `--kind test`，完全不读历史则用 `--cold-start`（不能再传 `--history`）。

启动前可用 `PYTHONPATH=src python3 -m lab priors --target arc-nl` 查看实际经验来源，
其 `sources` 是完整列表。第一次建议加 `--dry-run` 检查 prompt；`--timeout-seconds`
只是进程 watchdog，不是搜索预算。

启动器会在 campaign 内留下：

```text
lab.json                 target/site/kind/context 冻结
journal.jsonl            append-only 事实流
inputs/seed-complex.pdb  target seed 快照
.bin/lab                 绑定当前 campaign 的 CLI
launches/launch-NNN/     task、prompt、console、stderr、final summary
artifacts/               工具原始产物与 reward 输出
```

## Agent 的工作循环

1. `lab status` 和 `lab experiment show` 恢复当前状态；非 cold-start 时先读先验卡，按需读历史。
2. 提出可证伪假设：缺的是新 pose/表位，还是已有 pose 上的序列优化？
3. 选择生成器（扩散/梯度/迭代式）或科学原子工具，生成后先廉价分诊
   （metrics CSV / esmfold2 / chai），只把 top-K 送 `lab evaluation run` 评分。
4. 读逐规则失败画像和 artifact，判断是否改变父代、pose、生成器或局部修补。
5. 记录 observation，关闭 experiment 时写结论（含 audit 三指标：通过率/有效独立数/打磨度）；
   只有科学信息枯竭才停止。
