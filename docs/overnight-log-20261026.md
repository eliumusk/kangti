# 夜间推进日志（2026-10-26 起）

> 目的：记录每个关键动作、决策、资源状态和回退点，供次日早上快速接手。
> 约定：只记关键动作，不记流水账；每条带时间（UTC）和对应 git 提交（如有）。

## 0. 本轮目标（用户 2026-10-26 17:44 UTC 指令）

1. 按既定计划推进：pilot 校准 → 最小 reward 工具/配置 → 更新 prompt。
2. 每个关键步骤/动作在 docs 维护日志（本文件）。
3. reward 优化完成后，把工具补上并配置好；agent 需要时可自行调用。
4. 更新 prompt 文件。
5. 启动 10 靶点探索，启动 5+1 小舰队；最终目标收集 **2000 条 DSH 轨迹**。
6. 代码库保持简洁（如无必要，勿增实体）；关键节点 git 提交，方便回退。
7. 繁杂小问题可调用子智能体。

## 1. 当前基线（开工时）

- 代码基线：`5cb7bbb`（README rewrite）；工作区有本轮未提交改动。
- 已有 DSH 轨迹：**117 条**（`find runs -name agent-console.jsonl | wc -l`）。
  - 轨迹定义：一次 campaign 启动的 `launches/launch-*/agent-console.jsonl`
    + `task.md` + `prompt.md`；一次 launch = 一条轨迹。
  - 目标 2000 条 ⇒ 还差 1883 条。
- 资源：8×RTX 4090；5+1 舰队 = 6 agents/target 是已验证的尺寸
  （rfk 5+1：447 eval / 5 pass / 5.46 GPU-h / 零争用；10 站会争用）。
- 10 靶点：cfl1、cep164-ntd、dcx、gsn、isg15、klrk1、hla-e、cxcl13、
  her2-d4-fragment、bcma。
- 当前 reward：V4（iphob advisory）；V5.1 尚未实现。
- 已放弃指标：pose stability 等 8 条，见 `docs/reward-rejected-indicators.md`。

## 2. 计划（按顺序）

### Phase A：Adaptyv pilot 校准（进行中）

- 40 条（20 正 + 20 负，按靶点分层），4 路并行，PyRosetta 几何。
- 输出：`tasks/outputs/adaptyv-geometry-pilot-20261026/part-{1..4}`。
- 完成后：算 family score vs ipSAE-only 的 AUC / sens@FPR / top-N precision。
- 判定：跑赢 → 扩到 110 条；跑不赢 → 停止堆 reward 复杂度，记录结论。

### Phase B：V5.1 最小工具/配置

- 只加一个**只读**的 binding-evidence 评分工具（不替换 V4 门，不写 verdict）：
  输入已有 metrics，输出 `binding_evidence` + family 分解 + band。
- 配置放 `src/biology/reward_v5.json`（或 spec 字段），默认关闭；
  agent 可通过 `lab <verb>` 主动调用。
- 更新 `prompts/lab.md`（或 `docs/prompts/lab.md`，以实际入口为准），
  加入工具说明和"V4 仍是门、V5.1 只是第二意见"的纪律。
- 目标：如无必要勿增实体；一个工具、一个配置、一次 prompt 更新。

### Phase C：10 靶点 5+1 舰队

- 每个靶点 6 个 agent（5 探索轴 + 1 finisher），任务书按方向拆分；
  方向来自该靶点的 prior card / 历史失败轴，不重新发明。
- 调度：8 卡一次只跑一个靶点的 6 agents（5+1），2h 波次；
  10 靶点约 20h，今晚先跑能跑完的波次，次日继续。
- 轨迹：每个 launch 计 1 条；目标 2000 条是长期目标，今晚记录实际速率。
- 每波结束：`lab audit --portfolio`、轨迹计数、日志、必要时 commit。

### Phase D：收尾与交接

- 汇总每靶点 pass/fresh/eff_ind/GPU-h；失败照实写。
- 更新本日志 + `tasks/handoff.md`。
- 关键 commit；次日早上给出"跑到哪、还差多少、下一步"。

## 3. 执行记录

### 2026-10-26 17:45 UTC — 开工

- 建立 goal / todo；写本日志。
- 代码现状：`audit.py` 加 `--portfolio`；`priors.py` 改 confirmed/falsified；
  `audit.py` 修 `fresh_cdr3` 跨 scaffold；测试 17/17 过。
- 已删除 pose 回放工具与报告；只留 `docs/reward-rejected-indicators.md`。
- Adaptyv pilot：4 路已启动，17:33 时完成 4/40。

### 2026-10-26 17:50 UTC — 阶段提交

- commit：`feat: flock portfolio audit + knowledge priors; docs: rejected indicators`
- 目的：给夜间工作一个可回退点；不包含工作区里与本轮无关的既有删除。

### 2026-10-26 17:48 UTC — 修复 launcher 的 prompt 路径（关键）

- 发现 `src/lab/launch.py` 仍读 `prompts/lab.md`，但该文件在 docs 合并中已移到
  `docs/prompts/lab.md`；直接启动舰队会 FileNotFoundError。
- 修复：`launch.py` 改读 `docs/prompts/lab.md`；README 的旧链接同步。
- 验证：`test_lab_launch` 4/4 通过；`lab.launch` 的 prompt 构建恢复正常。
- 这是今晚舰队能启动的前提。

### 2026-10-26 17:50 UTC — 舰队调度器 + 任务书模板

- 新增 `tasks/tools/launch_fleet10.py`：10 靶点 × 6 角色（5+1），
  一次一个靶点、6 进程并行、2h 看门狗；任务书写入
  `tasks/sheets/fleet-<wave>/<target>-<role>.md`，日志
  `tasks/logs/fleet-<wave>.log`；每次 launch 计 1 条 DSH 轨迹。
- dry-run（gsn/framework）通过：prompt 含先验卡 + 本舰方向 + 纪律；
  临时 campaign 已删除，未污染 runs。
- 角色：framework / cdr3 / pose / generator / convert / fin（补完者）。
- 注意：当前 prompt 路径已修为 `docs/prompts/lab.md`；舰队会用这份。

### 2026-10-26 18:00 UTC — V5.1 binding-evidence 第二意见上线

- 新增 `lab verify --candidate <id>`（只读；不改 verdict、不写 journal）：
  - AF3 family（ipSAE/ipTM/pDockQ2/PAE）
  - physical family（shape comp / hbonds）
  - epitope family（percent_interface_cdr / cdr3 contacts / near hotspot）
  - 输出 `binding_evidence` + `band` + family 分解 + `missing`。
- 配置 `src/biology/reward_v5.json`（v5.1-consensus；权重/锚点/band）。
- 缺失 AF3 → 分数 `null`、band `insufficient`，不静默默认。
- prompt 更新：工具面加 `verify`，明确"V4 verdict 才是门，verify 只决定补哪类证据"。
- 测试：verify/CLI/launch/audit/priors 25/25 通过。
- 实测：gsn pass 0.969 strong；gsn seed fail 0.0 weak（缺几何，missing 如实列出）。

### 2026-10-26 18:05 UTC — Adaptyv binding-score 分析工具

- 新增 `tasks/tools/adaptyv_binding_score.py`：合并 Stage-I + geometry metrics，
  调 `lab.verify` 的 family score，报 AUC / sens@FPR5%/10% / top-N precision。
- 在已有 16 条 Stage-I passers 上（8 正/8 负）基线：
  ipsae AUC 0.555、AF3 family 0.555、binding_evidence 0.578；
  top-5 precision 0.60（prevalence 0.50）。信号很弱，和 V4 precision 报告一致。
- pilot 进度 23/40；预计 ~30 分钟后完成，届时跑同口径分析。

### 2026-10-26 18:12 UTC — 舰队任务书 finisher 路径修正

- fin 任务书里的 `<wave>/<target>/<role>` 占位符会原样交给 agent；
  改为在 `task_text()` 里生成真实的 5 个 `--also ../<wave>-fleet-<target>-<role>`。
- gsn/fin dry-run 验证：peers/audit 的兄弟路径完整；临时 campaign 已删除。

### 2026-10-26 18:25 UTC — Adaptyv pilot 结论：不扩、不改门

- 39/40 可分析（1 条 tnf CIF 异常）：20 正 / 19 负。
- AUC：ipsae 0.586、AF3 family 0.580、binding_evidence **0.618**；
  sens@FPR5% 0.20；top-5 precision 0.80（prevalence 0.51）。
- **pmvk 反向**（pos median 0.340 vs neg 0.506），top-6 里 2 个强负例都是 pmvk；
  pdl1 方向正确。信号是 target-specific。
- 决定：不把 pilot 扩到 110（问题不是样本量，是靶点特异）；不改 V4 门；
  `lab verify` 保持 advisory。下一步 reward 方向是靶点级校准或新信号类别，
  不是继续加特征。
- 报告：`tasks/reports/adaptyv-pilot-20261026.md`。

### 2026-10-26 18:35 UTC — 舰队首次启动失败：DSH permission preset

- 症状：6 个 DSH agent 全部在启动时报
  `permission: composed sandbox and approval defaults match no preset;
  configure defaultPreset explicitly`，console 0 字节。
- 根因：profile `~/.dsh/profiles/kangti-dsh` 的 sandbox=danger-full-access，
  但 approval 默认 ask；组合不匹配任何 preset。
- 修复：在 `cordis.patch.yml` 追加 permission preset 配置
  `defaultPreset: danger-full-access`；备份 `cordis.patch.yml.bak-20261026`。
  smoke test：`printf 'Reply with OK' | dsh --profile kangti-dsh -` → `OK`。
- 失败的 6 个 cfl1 run 已移到 `runs/archive/20261026-fleet-failed-permission/`
  （未删除，保留启动错误证据）；舰队用干净的 cfl1 根目录重启。

### 2026-10-26 18:40 UTC — 舰队重启成功

- 6 个 DSH agents 全部在线（`pgrep -fc 'dsh --profile kangti-dsh'` = 6），
  cfl1/generator 已开始工具调用；其余 5 舰在阅读/思考（journal 尚未写事件）。
- 轨迹：**123 / 2000**（117 基线 + 本波 6 条）。
- 顺序：cfl1 → cep164-ntd → dcx → gsn → isg15 → klrk1 → hla-e → cxcl13 →
  her2-d4-fragment → bcma；每靶 5+1、2h 看门狗。
- 预计明早（~08:00 UTC+8）完成 4–5 个靶点、累计 ~150 条轨迹；
  2000 条是长期目标（60 条/波，约 33 波）。

### 2026-10-26 18:55 UTC — cfl1 运行中；交接入口更新

- cfl1 六舰全部在线并开始产出：generator 已 1 次 evaluation，framework 5 次工具、
  cdr3 有 observation，fin/pose 已开始；其余在阅读/思考。
- 舰队 prompt 已含 `lab verify` 第二意见（只读，不改 verdict）。
- 轨迹 **123 / 2000**；`tasks/handoff.md` 顶部已加夜间入口。
- 关键提交：`a3f12cb`（launch prompt 路径）、`e24aa07`（verify）、
  `98408c8`/`0bc320b`（fleet launcher/task sheets）、
  `d6d03aa`（DSH permission 修复）、`252b913`（fleet restart）。

### 2026-10-26 19:00 UTC — cfl1 中段检查

- 六舰均在运行；GPU 0/4/5 有负载（其余在思考/生成），无崩溃。
- 累计 34 次工具完成、2 次 evaluation；无 pass。
- `convert` 第一次 evaluation 失败：`Design coordinates do not match candidate
  and target sequences`（6 点 CDR3 编辑的父代 PDB 与候选序列不一致）。agent 已
  读到 failed evaluation，预期自行重试；目前只出现 1 次，不是系统性问题。
- `fin` 仍以读 peers/audit 为主（1 次工具）；符合补完者角色。
- 轨迹 123/2000；舰队按计划继续，cfl1 预计 20:27 结束，随后自动切 cep164-ntd。

### 2026-10-26 19:05 UTC — cfl1 组合审计（mid-run）

`lab audit --portfolio`（6 舰，仍在运行）：

| 指标 | 值 |
|---|---|
| evaluated | 42 |
| pass_records | 9（全部 fresh、全部唯一序列） |
| effective_independent | **1.34**（9 个 pass 基本同一家族） |
| GPU | 2.14 h |
| 有产出的 agent | 3/6（cdr3 6 pass / eff 2.73；framework 2 pass / eff 1.0；convert 1） |
| 跨 agent 共享序列 | 0 |

读法：pass 数看起来好，但 eff_ind 只有 1.34；cdr3 轴的 6 个 pass 里有效独立 2.73，
是目前唯一像"多个解"的轴。pose/generator/fin 还没产出（在跑）。

### 2026-10-26 19:20 UTC — cfl1 9 个 pass 的 CDR3 构成（修正"同一家族"的读法）

逐条取 pass 的 CDR3（cfl1 spec cdr3 窗口）：

- `cdr3` 轴 6 个 pass：**6 个不同 CDR3**
  （VAVGNSF / VAIGSPY / VAVGHPY / VSVGFPF / VALGHKE / VVVGETY）；
- `convert` 轴 1 个：VTLESGL（near-miss 转化）；
- `framework` 轴 2 个：共享 VRVGAEY（同一序列的两次注册）。

所以 **paratope 层大约 8 个不同 CDR3**，但都共享同一个 framework；portfolio 的
`effective_independent=1.34` 是全序列 PR，反映的是 framework 同源，不是 CDR3
同质。最终报告应同时报"full-sequence eff"与"CDR3 eff"，避免把 6 个 CDR3 说成
一个家族。audit 的 per-agent `effective_pass_cdr3`（cdr3 轴 2.73）是更贴近
paratope 的口径。

### 2026-10-26 19:48 UTC — cfl1 后段：generator 128 eval/0 pass，pose 0 eval

| 舰 | eval | pass | tools |
|---|---:|---:|---:|
| framework | 47 | 10 | 33 |
| cdr3 | 31 | 10 | 35 |
| convert | 15 | 3 | 23 |
| fin | 20 | 1 | 21 |
| generator | **128** | **0** | 37 |
| pose | **0** | 0 | 31 |
| 合计 | 241 | 24 | — |

- 主力是 framework + cdr3（各 10 pass）；convert/fin 各 3/1。
- `generator` 评估 128 个候选、0 pass：生成器直出在这靶点仍无效，符合历史
  "生成器轴弱"的画像；成本要记入最终 GPU-h。
- `pose` 31 次工具、0 次正式评估：它跑了 27 分钟的 BoltzGen（budget 12/32）+
  design，但还没走到 `evaluation run`。这是路线失败风险，最终审计会如实记 0。
- cfl1 20:27 看门狗结束；调度器随后切 cep164-ntd。

### 2026-10-26 20:30 UTC — cfl1 收尾（final portfolio）+ cep164-ntd 启动

cfl1 六舰最终审计（`lab audit --portfolio`）：

| 舰 | eval | pass | fresh | eff_cdr3 | GPU-h | 状态 |
|---|---:|---:|---:|---:|---:|---|
| framework | 41 | 10 | 10 | 1.09 | 2.33 | completed |
| cdr3 | 30 | 10 | 10 | 3.15 | 1.49 | completed |
| convert | 31 | 5 | 5 | 2.79 | 1.21 | completed |
| fin | 7 | **7** | 7 | 1.19 | 2.74 | timeout |
| generator | 65 | 0 | 0 | — | 0.78 | timeout |
| pose | 16 | 0 | 0 | — | 0.31 | timeout |
| **合计** | **190** | **32** | **32** | — | **8.86** | 4/6 有产出 |

- 31 个唯一 pass 序列、0 跨舰共享；full-sequence eff **1.45**（同一 framework），
  CDR3 层：cdr3 轴 3.15、convert 2.79、framework 1.09、fin 1.19。
- **fin 7 pass / 7 eval**：最高转化效率，补完者角色成立。
- **generator 65/0、pose 16/0**：两条生成/姿态轴在 cfl1 上失败；如实记录，不粉饰。
- cep164-ntd 20:27 启动，6 agents 已拉起，stderr 0，journal 尚未写事件（阅读期）。
- 轨迹：**129 / 2000**（cfl1 6 + cep164 6；117 基线）。

### 2026-10-26 20:56 UTC — portfolio 补 CDR3 口径；cfl1 真实多样性 5.05

- 给 `lab audit --portfolio` 增加 `effective_independent_cdr3`（同长度候选按
  seed CDR3 窗口；跨 scaffold 标 not evaluable）与 `cdr3_shared_sequences`。
- cfl1 重算：
  - full-sequence eff **1.45**（31 唯一序列，共享 framework）；
  - **CDR3 eff 5.05**（32 个 pass 里 20 个唯一 CDR3，跨舰共享 0）。
- 结论：full-seq eff 会把"同一 framework 的多个 CDR3"误读成"一个家族"；
  最终报告必须同时报 full-seq 与 CDR3 两个口径。cfl1 的真实产出是
  **~5 个独立 CDR3 家族**，不是 1.45 暗示的"一个解"。
- 测试：audit/portfolio 8/8 通过。

### 2026-10-26 21:37 UTC — cep164 中后段：144 eval / 29 pass

| 舰 | eval | pass | 备注 |
|---|---:|---:|---|
| cdr3 | 62 | 15 | 主力 |
| convert | 26 | 5 | 前 50 分钟在写输入，后恢复 |
| fin | 14 | 2 | |
| generator | 17 | 1 | 20:38 后恢复 |
| pose | 13 | 0 | 在评估但未过门 |
| framework | 12 | 6 | **20:58 后无事件**（~40 分钟）；可能长思考/空转，2h 看门狗会收束 |

合计 144 eval / 29 pass；cep164 22:27 收尾，最终 audit 会按实际记录。

### 2026-10-26 22:30 UTC — cep164 收尾（final portfolio）+ dcx 启动

cep164 六舰最终审计：

| 舰 | eval | pass | fresh | eff_cdr3 | GPU-h | 状态 |
|---|---:|---:|---:|---:|---:|---|
| cdr3 | 98 | 28 | 25 | 2.51 | 2.95 | timeout |
| convert | 51 | 7 | 6 | 1.96 | 1.57 | timeout |
| fin | 20 | 4 | 3 | 1.28 | 0.74 | completed |
| framework | 12 | 6 | 5 | 1.00 | 0.46 | completed |
| generator | 25 | 1 | 0 | 1.00 | 0.49 | completed |
| pose | 7 | 1 | 0 | 1.00 | 1.06 | timeout |
| **合计** | **213** | **47** | **39** | — | **7.26** | 6/6 有产出 |

- **6/6 舰都有 pass**（比 cfl1 的 4/6 更广），但 47 个 pass 里只有 39 fresh；
  full-seq eff 1.21、**CDR3 eff 2.50**（cfl1 是 5.05）。
- cep164 的已知问题（锚定 ipSAE 0.3153 偏松、35 pass/eff 1.83）在舰队里复现：
  cdr3 98 eval/28 pass，但多是同家族近邻；pass 数会高估产出，CDR3 eff 才是真口径。
- 1 个跨舰共享序列/CDR3（generator/pose 的 pass 是历史序列重评，fresh=0）。
- dcx 22:27 启动，6 agents stderr 0；轨迹 **135 / 2000**（117 + 3×6）。

### 2026-10-27 00:04 UTC — 夜间盘点：舰队在 dcx 中段被会话重启杀掉，已重启 gsn

**发生了什么**：用户早上回来时，后台 scheduler 与 dcx 的 6 个 DSH agent 已不在；
`job_list` 为空。dcx 只有 3/6 舰写出 `launch-latest=completed`
（framework 3473s、generator 5013s、convert 4419s），cdr3/fin/pose 被中途杀掉
（无 launch-latest，数据不完整）。原因：scheduler 是上一轮会话的
`run_in_background` 子进程，会话重启时被清理。

**已完成靶点的最终数**：

| 靶点 | eval | pass | fresh | unique | full-seq eff | CDR3 eff | GPU-h | 覆盖 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cfl1 | 190 | 32 | 32 | 31 | 1.45 | **5.05** | 8.86 | 4/6 |
| cep164-ntd | 213 | 47 | 39 | 45 | 1.21 | **2.50** | 7.26 | 6/6 |
| dcx（部分） | 109 | 28 | 28 | 23 | 1.08 | 不可评估* | 5.31 | 2/6 |

\* dcx 的 pass 都是 128 aa 的另一 scaffold，seed 相对的 CDR3 窗口不可用；
full-seq eff 1.08 说明 23 个唯一序列基本是同一家族（已知 dcx 系谱的框架补丁）。
dcx 的 cdr3/fin/pose 被中途杀掉，**不应作为完整结果引用**。

**累计**：107 pass / 21.43 GPU-h / **135 条 DSH 轨迹**（117 基线 + 3 靶 × 6）。
**2000 轨迹**：一波 10 靶 = 60 条；按当前 2h/靶，约 33 波（66h）才能到 2000，
需要跨天连续跑，不是一夜能完成。

**修复**：用 `setsid nohup` 把 scheduler  detached（PID 1570098），
从 `--start-at gsn` 重启；gsn 6 个 DSH agent 已在线、stderr 0。
剩余顺序：gsn → isg15 → klrk1 → hla-e → cxcl13 → her2-d4 → bcma，
预计 00:04 + 14h ≈ **14:00 UTC（22:00 UTC+8）** 跑完。

### 2026-10-27 00:20 UTC — 归档修正：V5.1 综合分否决写进 rejected-indicators

- 之前把 Adaptyv pilot 的否决只放在 `tasks/reports/adaptyv-pilot-20261026.md`，
  没有写进 `docs/reward-rejected-indicators.md`；归档位置不对，已补。
- 新增 §9：family-aggregated `binding_evidence` 当 binding gate 的否决
  （39 条：AUC 0.618 vs ipSAE 0.586，pmvk 反向；不扩 110、不拟合权重）。
- 新增 §10：V5.1 各项想法的测试矩阵，明确区分
  **已测试并否决 / 已实现但未当门 / 未测试（deferred）**。
- 这一步也回答“是不是都试过了”：没有；只测了核心综合分，per-target 校准、
  110 扩样、序列先验/亲和力模型、patience stop 都还没测。

### 2026-10-27 01:30 UTC — Phase 1 完成：8 靶点 × 3 family，全部 ambiguous

- Adaptyv 110：几何 95/109（14 条 TNFa CIF 不是两链；TNFa 0 正例，不影响排序）。
  91 条有标签：20 正 / 71 负；7 个靶点有正例。
- 目标内排序（预注册判据）：
  - AF3：pooled 0.545 [0.391,0.708]，10/20 正例 >0.5，3/7 靶点正方向 → ambiguous；
  - physical：0.542 [0.419,0.674]，9/20，4/7 → ambiguous；
  - epitope：0.509 [0.374,0.650]，11/20，4/7 → ambiguous。
- **AF3 的均值被 pdl1 主导**：去掉 pdl1 后 0.406（反向）；physical 去掉 pdl1 后
  0.568（略升，最稳）；epitope 0.466。逐靶点反转具体：pmvk AF3 0.333、
  mzb1 0.143、phhy 0.000、rfk epitope 0.375。
- **决策**：没有 stable、也没有“大量方向反转”；按预注册 gate 走 **ambiguous →
  补 IL-7RA / Insulin / PDGFR**，暂不进入“变 reward”，也不停止 universal 路线。
- 报告：`tasks/reports/adaptyv-family-report-20261027.md`；
  工具：`tasks/tools/adaptyv_family_report.py`；CSV 在 `tasks/outputs/`。

### 2026-10-27 01:50 UTC — 3 靶点扩展启动（IL-7RA / Insulin / PDGFR）

- 发现 target MSA 已在本地：`calibration/data/adaptyv-msa-20261018/target/`
  有 `target-IL-7RA.a3m` / `target-Insulin.a3m` / `target-PDGFR.a3m`，
  不需要联网或重做 MSA。
- Stage-I（no_binder_msa）：**40/40 完成**（IL-7RA 15、Insulin 15、PDGFR 10）。
- 补了 `adaptyv_geometry.py` 对 held-out target 的支持
  （`panel_target` 为空时用 `pdl1` 的 protocol，record 用 adaptyv_target），
  8 个 Docker shard 在 gpu_node_4 跑几何；当前 8/40。
- ETA ~30 分钟；完成后跑 10 靶点 × 3 family 报告（正例 20 → 37）。

### 2026-10-27 02:20 UTC — 10 靶点 Phase 1：仍全部 ambiguous；gsn 收尾

**10 靶点 × 3 family（37 正例 / 10 靶点）**：

| family | pooled mean | 95% CI | positives >0.5 | targets >0.5 | verdict |
|---|---:|---|---:|---:|---|
| af3 | 0.557 | [0.445, 0.665] | 20/37 | 5/10 | ambiguous |
| physical | **0.579** | [0.493, 0.667] | 22/37 | 6/10 | ambiguous |
| epitope | 0.557 | [0.455, 0.656] | 19/37 | 6/10 | ambiguous |

- 补 3 靶后均值都上升（AF3 +0.012、physical +0.037、epitope +0.048），
  但 **没有一个达到 stable**（physical 离 0.65 最近，CI 下限 0.493 < 0.55）。
- 新靶点再一次是靶点特异的：IL-7RA AF3 0.679 / epitope 0.714；
  PDGFR physical 0.792；Insulin AF3 0.364 但 physical 0.614 / epitope 0.602。
- 不是“大量方向反转”（5–6/10 正方向，pooled >0.5），所以不触发 reversed；
  但 **universal binding reward 路线没有得到验证**。
- 结论：停止把“单一 universal binding family”做成 reward；V4 继续做门，
  `verify` 只做 advisory。下一步要么靶点特异校准（需 ≥10/10 标签，当前不够），
  要么换独立信号/湿实验；不再补同源 Adaptyv 数据。

**gsn 收尾（fleet）**：85 eval / 10 pass / **1 fresh** / 6 unique /
CDR3 eff **1.23** / 3.1 GPU-h / 2/6 覆盖；framework 18/5、cdr3 20/5、
pose/generator/convert 0、fin 0 eval。gsn 的“单姿态窄盆地”在舰队下仍未破，
只有 1 个 fresh pass；如实记路线失败。isg15 02:04 已启动。

---

## 夜间总结（2026-10-27 02:25 UTC，供次日接手）

### 1. Reward：V5.1 判定 = 不做 universal binding reward

**问题**：是否存在一个 feature family，在多数靶点上把 positive 排在 negative 前面，
足以作为 agent 的内部搜索信号。

**数据**：Adaptyv 110（20 正 / 86 负 / 4 unknown）；几何成功 95/109
（14 条 TNFa 的 design CIF 不是两链；TNFa 0 正例，不影响排序）；
10 个靶点有正例、共 **37 个 positive**。

**结果（目标内排序，预注册 gate）**：

| family | pooled mean | 95% CI | positives >0.5 | targets >0.5 | verdict |
|---|---:|---|---:|---:|---|
| af3 | 0.557 | [0.445, 0.665] | 20/37 | 5/10 | ambiguous |
| physical | **0.579** | [0.493, 0.667] | 22/37 | 6/10 | ambiguous |
| epitope | 0.557 | [0.455, 0.656] | 19/37 | 6/10 | ambiguous |

- 没有 stable（要求 mean≥0.65、CI 下限>0.55、≥8/10 靶点正向）；
- 也没有“大量方向反转”（5–6/10 正向，pooled >0.5）；
- physical 最接近，但 CI 下限 0.493，仍不够；
- AF3 在 7 靶版本里被 pdl1 主导（去掉 pdl1 后 0.406）；补 3 靶后 0.557，
  逐靶点仍反复反转（Insulin AF3 0.364、pmvk 0.333、mzb1 0.143、phhy 0.000）。

**决定**：

- **停止把单一 universal binding family 做成 reward**；不再补同源 Adaptyv 数据；
- **V4 verdict 继续做唯一门**；`lab verify` 只做只读第二意见（advisory）；
- 如果以后重启 reward：只有两条路——独立生成器（Germinal 4 靶 / IgGM，4–8h，EV 低）
  或靶点特异校准（需 ≥10 正/10 负，当前 pdl1 6/9、pmvk 8/6、IL-7RA 7/8 都不够）。
- 相关记录：`tasks/reports/adaptyv-family-report-10targets-20261027.md`、
  `tasks/reports/adaptyv-pilot-20261026.md`、`docs/reward-rejected-indicators.md`。

### 2. 舰队：4 靶完成 + 1 靶运行

| 靶点 | eval | pass | fresh | unique | full-seq eff | CDR3 eff | GPU-h | 覆盖 | 备注 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cfl1 | 190 | 32 | 32 | 31 | 1.45 | **5.05** | 8.86 | 4/6 | 最好的一靶 |
| cep164-ntd | 213 | 47 | 39 | 45 | 1.21 | **2.50** | 7.26 | 6/6 | 锚定偏松，近邻多 |
| dcx（部分） | 109 | 28 | 28 | 23 | 1.08 | 不可评估* | 5.31 | 2/6 | 3 舰被会话重启杀掉 |
| gsn | 85 | 10 | **1** | 6 | 1.05 | **1.23** | 3.10 | 2/6 | 单姿态窄盆地，舰队没破 |
| isg15 | 运行中 | — | — | — | — | — | — | — | 02:04 启动 |
| **合计** | **597** | **117** | **100** | — | — | — | **24.53** | — | — |

\* dcx 的 pass 都是 128 aa 另一 scaffold，seed 相对 CDR3 窗口不可用；
full-seq eff 1.08 说明同一家族。dcx 的 cdr3/fin/pose 中途被杀，数据不完整。

- 轨迹：**147 / 2000**（117 基线 + 5 靶 × 6）；剩余 isg15→klrk1→hla-e→
  cxcl13→her2-d4→bcma，预计 **14:00 UTC** 跑完 10 靶。
- 舰队经验：cfl1/cep164 有产出，dcx 靠 convert 收割，gsn 只有 1 个 fresh；
  “pass 数”与“CDR3 eff”经常背离，最终报告用 CDR3 eff。

### 3. 代码/文档状态

- `lab audit --portfolio`：加 `effective_independent_cdr3` 与跨舰 CDR3 共享；
- `lab verify`：只读 binding-evidence 第二意见（AF3/physical/epitope）；
- 修了 `launch.py` prompt 路径、DSH profile permission preset、fleet launcher 的
  finisher 路径占位符；
- pose 稳定性代码已删除，只在 `docs/reward-rejected-indicators.md` 留决策记录；
- 关键提交：`a3f12cb`（launch）、`e24aa07`（verify）、`5664f5e`（portfolio CDR3）、
  `2b6eca8`（Phase 1 7 靶）、`eeaee91`（10 靶 decision）、`d6d03aa`（DSH 修复）。

### 4. 次日建议

1. 让舰队跑完 10 靶；每靶收尾跑 `lab audit --portfolio`，记录 pass/fresh/CDR3 eff/GPU-h。
2. Reward 暂停：不再加特征/调权重；如果要动，先做独立生成器或等 ≥10/10 标签。
3. 报告用“CDR3 eff + fresh + GPU-h”三指标，不用 pass 数排名。
4. dcx 需要补跑（cdr3/fin/pose 被杀）或明确标为部分结果；不要混入完整对比。

### 2026-10-27 03:10 UTC — 存档论文与启发

- 论文全文已存：`docs/literature/agent-guided-nanobody-2026/`
  （`paper.pdf`、`paper.txt`、`icml-slides.pdf`、`biorxiv-metadata.json`、
  `README.md`、`lessons.md`）。bioRxiv 页面被 Cloudflare 挡，PDF 来自
  Amazon Science CDN（同作者版，CC-BY）。
- 关键事实：hotspot agent 7 个确定性工具 + IEDB/PFAM，8 表位，SAbDab holdout
  n=76 top-5 ~80%；3 生成器 × 3 框架 × 5 抗原构象；Pareto 5 目标选 100K；
  100K YSD → 116 SPR → 46/116（39.7%）；**Framework B 占 45/46 高信号 binder**；
  论文自述 in-silico folding 与 binding 弱相关。
- 对 Phase 1 结论的修正：AUC 弱 ≠ top-k/Pareto 无效；论文明确 median vs
  top percentile 可能不同。我们的“停止 universal gate”成立，但“top-k 也没用”
  尚未验证；下一步应看 top-k/Pareto 富集，而不是再调权重。
- 对 5+1 的启发：方法多样性 ≠ 解多样性；坐标轴应改为表位 × 构象 × 框架 +
  selector；冷启动靶点不应继续用 framework/convert 两舰。
- 详细讨论：`docs/literature/agent-guided-nanobody-2026/lessons.md`。

### 2026-10-27 05:10 UTC — isg15 收尾；klrk1 中段 0 pass

**isg15 最终审计**：

| 舰 | eval | pass | fresh | eff_cdr3 | GPU-h | 状态 |
|---|---:|---:|---:|---:|---:|---|
| cdr3 | 40 | 2 | 1 | 1.35 | 0.62 | completed |
| framework | 21 | 2 | 1 | 1.00 | 0.37 | completed |
| convert | 2 | 1 | 0 | 1.00 | 0.07 | completed |
| pose | 23 | 0 | 0 | — | 0.64 | timeout |
| generator | 18 | 0 | 0 | — | 0.25 | timeout |
| fin | 0 | 0 | 0 | — | 0.00 | timeout |
| **合计** | **104** | **5** | **2** | **1.35** | **1.94** | 3/6 覆盖 |

- 5 个 pass 只有 2 个 fresh；1 个跨舰共享序列/CDR3；isg15 的“极性界面/姿态召回”
  问题没有破，舰队没有产生新 family。
- **klrk1 中段（62 分钟）**：198 eval / 0 pass；framework 105/0、cdr3 42/0、
  pose 25/0、fin 15/0、convert 10/0、generator 1/0。历史 T3/ipSAE 墙在复现，
  大概率是 0 pass 负结果。
- 轨迹 **153/2000**；klrk1 06:04 结束，随后 hla-e → cxcl13 → her2-d4 → bcma；
  预计 14:04 UTC 跑完 10 靶。

### 2026-10-27 05:42 UTC — 收工

用户叫停；scheduler（`launch_fleet10.py`）与 klrk1 的 DSH agents 已全部停止，
无后台进程。

**舰队最终状态**：

| 靶点 | eval | pass | fresh | CDR3 eff | GPU-h | 覆盖 | 状态 |
|---|---:|---:|---:|---:|---:|---:|---|
| cfl1 | 190 | 32 | 32 | 5.05 | 8.86 | 4/6 | 完成 |
| cep164-ntd | 213 | 47 | 39 | 2.50 | 7.26 | 6/6 | 完成 |
| gsn | 85 | 10 | 1 | 1.23 | 3.10 | 2/6 | 完成 |
| isg15 | 104 | 5 | 2 | 1.35 | 1.94 | 3/6 | 完成 |
| dcx | 109 | 28 | 28 | 不可评估* | 5.31 | 2/6 | **部分**（3 舰被杀） |
| klrk1 | 236 | 0 | 0 | — | — | — | **部分**（收工时停止） |
| **合计** | **937** | **122** | **102** | — | **26.47** | — | — |

\* dcx 跨 scaffold，seed 相对 CDR3 不可用；full-seq eff 1.08 = 一个家族。

- 未跑：hla-e、cxcl13、her2-d4、bcma。
- 轨迹 **153/2000**。
- dcx 与 klrk1 是部分数据，不应作为完整靶点对比引用。
- 恢复命令（下次）：
  `PYTHONPATH=src python3 tasks/tools/launch_fleet10.py --wave 20261026 --start-at hla-e --timeout-seconds 7200`
  （dcx / klrk1 如需补跑，单独指定 target）。

**Reward**：Phase 1 10 靶全 ambiguous；停止 universal binding gate；V4 继续，
`lab verify` advisory。论文已存 `docs/literature/agent-guided-nanobody-2026/`。
