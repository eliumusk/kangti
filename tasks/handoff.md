# 交接：当前状态（2026-10-22 UTC）

项目入口与运行方式见 `README.md`；架构见 `docs/agent-lab.md` 和
`docs/agent-pipeline.drawio`。这份只记当前状态与下一步。

## 当前版本

生产路径只有 **agent-native lab**：Codex 是唯一搜索算法，`src/lab/` 提供 campaign、
append-only journal、memory projection、可插拔 science tools、固定 evaluator 和 launcher。
不启动子智能体，不设 bandit/三臂/搜索时间预算，不让程序替 agent 选择父代或停止时机。

旧 `run.py`/`fleet.py`/子智能体、`loop-v1/v1r2`、旧提示词与旧报告已整体归档到
`tasks/archive/legacy-harness-20261022/`；2026-10-22 前的 567 个 run 归档到
`runs/archive/20261022-pre-lab/`。归档不参与测试和运行，只作只读历史。

## 最新实测（2026-10-22 五靶点波次）

`arc-nl` / `cfl1` / `cep164-ntd` / `rfk` / `lyz` 五个 campaign 已正常退出。合计 457 个
注册候选、456 个 journal 终局评估、80 个 pass、74 个 fresh exact-sequence pass、
74 个 fresh CDR3 pass。完整口径见 `tasks/reports/lab-five-targets-20261022.md`。

| 靶点 | fresh pass | 最大 parent 占比 | CDR3 Hamming | 结论 |
|---|---:|---:|---:|---|
| `arc-nl` | 54 | 59.3% | 6.38 | 比旧 loop 5.20 有改善，但仍依赖强势盆地 |
| `cfl1` | 12 | 50% direct / 66.7% lineage | 4.80 | 发现第三个 AF3-stable pose P3c |
| `cep164-ntd` | 5 | 40% | 4.60 | 4 个 parent，但 hydrophobicity 边界窄 |
| `rfk` | 3 | 66.7% | 2.67 | motif 强约束，near-miss 只能局部救回 |
| `lyz` | 0 | — | — | 阴性对照成立，agent 主动停止已证伪路线 |

`cfl1` 的 P3c 相对 P2 binder Cα RMSD 3.41 Å；`LLTSEAV`/`LLKKEAM` 两条独立 CDR3 均 15/15，
P3a 0/4。P2 内部仍有 6 个近邻 pass，所以“新 pose”和“pose 内多样性”必须分开报告。

## 工程状态

- `evaluation run` 默认幂等：复用同一 experiment/candidate/protocol 的 completed 或
  requested 记录；只有显式 `--reevaluate` 才重测。
- `tasks/tools/lab_campaign_audit.py` 已支持 archive 历史扫描、candidate-level/unique CDR3
  两种距离口径，以及混合长度序列的 edit distance。
- 全量测试通过；当前没有 `src/lab` campaign、reward 或 tool 进程。另有一个不属于本次波次的
  Arbor `egfr-vhh-exploration-pilot-001` 进程在跑，未触碰其目录或状态。

## 下一步

1. 暂不扩靶点。先把 parent/pose basin 覆盖、fresh CDR3 距离和重复 evaluation 做成 journal
   的只读 projection，固定进入每次 campaign 的收尾表。
2. `cfl1` 只测试 P2/P3c 之外的真正新姿态或 de novo backbone；不再对 P3c 做近邻重采样。
   `arc-nl` 做 CDR3-only 温度折中，`rfk` 转 pose/epitope 假设，`lyz` 暂停。
3. 把 launcher 接入现成 Docker 环境；campaign 可写，Codex 凭证只读挂载。
4. 等真实查询变慢后，再考虑 SQLite/embedding 只读索引；不改变 journal 的事实地位。
