# 交接：当前状态（2026-10-21 UTC）

项目是什么、怎么跑，见 `README.md`。这份只记**现在在哪、下一步做什么**；历史快照看 Git。

## 2026-10-21：第二波验证完成（重复性 + 泛化性）

六站波次结果见 `tasks/reports/loop-v1r2-20261020.md`：重复性成立（arc-nl 175→143、
cfl1 44→46）；泛化呈站点依赖（肥沃姿态站点高效，贫瘠站点 GPU 效率仍高 3-5 倍但绝对数
低于基线）；lyz/il13 阴性对照成立。几何并行吞吐 27.7 → 93-112 候选/GPU时。
驱动层两代架构、失败模式与两因子计划（搜索效率 + 送样多样性；surrogate 与湿实验线
暂缓）见 `docs/harness.md`。

**下一步（策略 v1）**：低产姿态冷却轮换、exploit 枯竭时 de novo 生成器自动接管、
每父代动作上限与多样性指标、ANARCII 编号并行化。代码结构：契约模块
（view/budget/action schema）+ 策略参数配置化。

注：10-20 晚曾有一份 loop 原子化重构 + 双司机的工作区改动，已按用户要求整体撤回，
备份在 `git stash@{0}`（如不再需要可 drop）。

## 2026-10-20：闭环搜索器 `src/loop/` 上线并首夜对照

新 harness：候选池（append-only 事件流）→ near-miss 策略（可插拔，未来接 LLM/MASS）→
算子（MPNN 姿态重采样 / CDR3 替换 / 定向点突变 / de novo / 复现对照）→ reward → 回池。
`python3 -m loop run --target ... --policy near-miss --candidates N --hours H`，支持
`--resume` 断点续跑与 `--warm-start N`（历史通过序列带姿态入库）。首夜 cfl1 + arc-nl
结果与基线对比见 `tasks/reports/loop-v1-20261020.md`：arc-nl 新建通过 175（基线 123），
cfl1 44（repro arm 22）。测试 131 项全过。

## 正在跑

**没有正在跑的 fleet、run、reward 审计、抗原制备或校准进程。**

- `sft-wave1` / `sft-wave1b` 均已收尾；批次日志仍在 `tasks/batches/fleet-sft-wave1-20261015/` 与
  `tasks/batches/fleet-sft-wave1b-20261015/`。
- 150 个新增抗原的 a–k wave 已全部制备完成并 validated；不需要重启 `prepare_ext*.py`。
- 当前实测：`PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests` = **97 项全过**。

## 2026-10-18：Adaptyv 湿实验校准结论（重要）

**V3 作为 binding gate 被拒绝。** 当前 15 规则无法在湿实验 bind/no-bind 标签上同时达到
90% 灵敏度/90% 特异度；单靶点阈值也无法泛化。

- 数据：Adaptyv/BoltzGen 14 靶点、195 nano 设计、37 正/150 负；已准备 8 靶点 110 设计，
  留出 IL-7RA/Insulin/PDGFR 40 设计。
- V2 协议：已准备集灵敏度 5.0%、特异度 97.7%；留出集 52.9%/69.6%。
- PDL1 最好 0.500/0.667，PMVK 0.000/0.167，IL-7RA 0.429/0.625，Insulin 0.250/0.091，
  PDGFR 0.333/0.000（sens@spec≥.9 / spec@sens≥.9）。
- 靶点特异阈值 5 折 CV：训练折强制 90% 灵敏度，测试折特异度 0.04/0.00。
- binder MSA：8 靶点集灵敏度升到 33.3%、特异度降到 67.8%、pooled AUC 反而下降；
  留出 3 靶点 ipSAE AUC 从 0.588 升到 0.670，但特异度 69.6%→60.9%、top-10
  precision 仍是 60%，仍无靶点达到 90/90。
- 几何规则 8 正 8 负：正/负各 2 条通过，AUC 0.47–0.59。
- 重复性：12/12 判定一致，连续指标 CV=0%；不是 AF3 噪声。
- 留出集 V3 排序 top-25% precision 45.5%，低于 V2 硬门 56.3%：**放宽 reward 会提高
  通过率，但降低命中率。**

报告：`tasks/reports/calibration-adaptyv-20261018.md`；策略：
`calibration/v3-ranking-policy-20261018.json`；预注册验收：
`calibration/v3-acceptance-20261018.md`；裁决与“校准好了”的 operational
definition：`calibration/v3-verdict-20261018.md`。

下一步：保持 `src/biology/reward.json` V2 不动；reward 保持“完整性硬门 + 逐设计
独立计算”的形态（不做批内 z-score、不做 top-N）；新增 binding/affinity-aware 模型
（Boltz-2 affinity 等）；每个目标靶点至少 10 正/10 负后再谈靶点特异阈值。

**暂不启动 V3 生成批次**：新批次的 in-silico 通过率是自指的，放宽门控必然上升；
离线留出集 V3 top-25% precision 已低于 V2。新批次只接受两种验收：未参与拟合的
Adaptyv 留出靶点，或 V2/V3 两臂 blinded 湿实验 top-N 命中率。样本量估算见报告
“为什么现在不直接跑新一批”。

**独立信号筛查（2026-10-18）**：Chai-1 ipTM pooled AUC 0.519，与 AF3 集成 0.639；
Rosetta 界面 dG 0.634（IL-7RA 仅 0.357，不迁移）；最佳组合 top-25% 54.5%，仍低于
V2 硬门 56.3%。当前本地信号的 AUC 上限约 0.64，**不接入 reward 硬门**。详见
`tasks/reports/calibration-signals-20261018.md`。

**序列先验（2026-10-18）**：AVIDa-hIL6 去重后 38,599 条唯一 VHH，3-mer 基线在
hIL6 内部 AUC 0.951、top-5% 92.9%；跨到 5 个可校准 Adaptyv 靶点只有 0.579，
与 AF3 集成 0.655、top-25% 61.1%（同集合 V2 52.9%），且靶点间差异极大
（Insulin 0.818、PDGFR 0.875、PMVK 0.375）。**结论：序列信号存在但靶点特异；
需要 10³–10⁴ 级靶点标签才能稳定，不能当通用结合 oracle。** 工具：
`tasks/tools/sequence_prior_adaptyv.py`，输出 `tasks/outputs/sequence-prior-20261018/`。

V4 提案：`calibration/v4-reward-proposal-20261018.md`。短期只做“完整性硬门 +
逐设计绝对分数”；top-N 只是湿实验送样口径，不进入 reward。序列先验在靶点有
≥100 条独立标签前只做诊断，不进分数。结合判定仍等新 oracle 或 ≥10 正/≥10 负的
靶点数据。

## 最近完成（2026-10-16 → 10-17）：第一个 arm 对表

- 用连接层 `python -m env run` 在 node005/node006 各一条 lane 跑了 4 个站点
  （`arc-nl`/`cfl1`/`rfk`/`lyz`），配置与 10-15 基线一致（`--workers 2 --hours 3 --history all`），
  四个 episode 全 completed、无截断、无端点故障。结果与结论见
  `tasks/reports/arm-repro-wave1-20261017.md`：**新建通过序列 230 vs 基线 327（70%）**，
  `arc-nl` 117%、`rfk` 77%、`cfl1` 18%（它把预算换成了复现控制 + 新 CDR3 路线）、`lyz` 仍 0。
- 对表口径已修正：`fleet.tally` 统一按"最有信息量的判定"合并重复候选，
  `fleet.summarize` 与 `src/env/episode.py` 共用，基线因此 891 → 905。逐候选序列级拆分用
  `tasks/tools/reuse_split.py --distinct`。

## 给生物专家的最新复核包

**给专家用这份（批次口径）**：`tasks/outputs/expert-review-20261016-sft-wave1/`；压缩包
`tasks/outputs/expert-review-20261016-sft-wave1.zip`。范围只含 `label=sft-wave1` 与 `label=sft-wave1b`。
`tasks/outputs/expert-review-20261016/` 是全库内部审计版，**不要误发给专家**；旧包 `expert-review-20261014/`
保留作历史证据。

专家包基于 2026-10-16 全库重扫后按 label 过滤：**19,691 条已评分候选 / 1,364 条 15/15（6.9%）/
889 条 14/15 近通过 / 2,649 条 ≥13/15**。其中 `sft-wave1` 通过 645 条、`sft-wave1b` 通过 719 条。

包内内容：

- `results.tsv`：范围内全部 1,364 条通过候选，一条一行，含序列、15 项实测值、seed 相似度、最脆弱规则。
- `pass-rates.md`：范围内总体与逐 site 通过率。
- `reward-audit.md`：由 `reward_audit.py` 同一套函数生成的**范围内**审计，不是全库报告。
- `tool-chains.tsv`：范围内全部通过候选的工具链索引（归因工具、证据强弱、生成步输出、reward 报告与尝试）。
- `candidates/`：60 张抽样详细卡片，含每条实际工具调用链与会话里直接跑过的命令。
- `prompts/`：当前 `prompts/main.md` / `worker.md` 原文；哈希已与当前文件核对一致。
- `workflows/`：产生通过候选的 run/worker 的路线原文。
- `controls/`：真实/已发表抗体对照。
- `tool-attribution.md`：按强弱证据归因。当前批次口径：MPNN/Rosetta 767、BoltzGen 516、未标注 81；
  只有候选文件 `generator` 字段和生成步 provenance 算一手证据。

边界必须带上：15/15 是 fresh AF3 + Rosetta 的**结构筛选**，不是实验结合/亲和力/功能证据。多数通过候选仍是
seed 骨架上的 CDR 级重设计，不是新骨架 binder。`interface_hydrophobicity >= 45` 仍等专家判断，**阈值未改**。

重新生成：

```bash
python3 tasks/tools/reward_audit.py                         # 全量重扫 runs/，约 12 分钟
python3 tasks/tools/expert_review.py --date 20261016 --labels sft-wave1,sft-wave1b \
  --output tasks/outputs/expert-review-20261016-sft-wave1
```

## SFT 第一波

2026-10-16 已导出 `dataset/sft-20261016/`（不进 Git）：

- 扫描 139 个 run / 259 个子智能体会话；
- 保留 **188 条样本**，覆盖 56 个 site；186 条带 `reasoning_content`；
- 丢弃 60 条截断会话、11 条重复样本；
- 明细见 `dataset/sft-20261016/manifest.json` 与 `dropped.json`。

10-15 的工具名修正已在 `prompts/main.md` 生效：真实接口是 `wait_agent`、`send_input`、
`spawn_agent(..., fork_context=false)`；不要再写 `list_agents`、`followup_task` 或 `fork_turns`。

## 抗原面板

当前 `fleet.panel('.')` 口径是 **206 种抗原 / 207 个 site**。扩增计划
`tasks/sheets/panel-expansion-plan-20261015.md` 已交付：wave-a 13、b 11、c 8、d–j 各 16、k 6，
合计 150，全部 validated。`il20` 一个靶点目录有两个 site，其余一个目录一个 site。

交付构成：37 条真实单域抗体复合物、108 条实验抗体表位上的无关支架摆放、5 条如实标注的非抗体实验界面。
5 处换员（`jun→plau`、`kras→ptch1`、`pdpn→cftr-nbd1`、`acvr1b→pcsk9`、`astl→gak`）与 a/c/h/j 的
MSA 整体重冻都写在 `targets/README.md`、计划书和各 wave `_notes/`；旧 MSA 批保留为
`targets/_msa/*.superseded-20261016`。

后续要打更多 SFT 轨迹，直接用 `src/fleet.py` 对新面板派批次即可；不要重跑制备。批量派发前先看
`targets/README.md` 和计划书，site id 一律读 `targets/*/target.json`，不要按目录名猜。

## 工程状态

- reward 性能改造 Phase 1–3 已完成：Stage I 短路、Stage I/G 流水线、AF3 批量入口；规范与等价性要求见
  `docs/reward-pipeline.md`。不要改 `src/biology/reward.json` 阈值或 AF3/PyRosetta 协议。
- `src/env/` 已把一次 run 包装成 RSI episode（`plan/run/results`），磁盘上的 `runs/` 仍是唯一事实源。
- 后端仍是 Codex 原生多智能体，模型 `deepseek-v4.1-flash`；六台 4090（48 卡）共享 `/data` NFS。
- `python3 src/generate.py --list` 是工具清单唯一事实源；mber 仍注释停用，iggm 入口已修但未单独深测。

## 待办（按优先级）

1. **把 `expert-review-20261016-sft-wave1.zip` 交给专家**，请他们判断：`interface_hydrophobicity` 阈值、
   “姿态锚定 + CDR 重设计”是否算目标成果、哪些 15/15 值得湿实验。
2. **起下一波 SFT**：面板已扩到 207 site；先定任务书与采样策略，再用 `fleet.py` 起批。
3. **SFT 质量检查**：抽查 188 条样本，按 wave1/wave1b 分开看 60 条截断原因，设计防泄漏的
   train/validation 划分。
4. **Benchmark 缺口**：补 `score-sequence` Eval-Only 入口、显式预算停止条件、已知序列防抄袭、
   生成产物 `designs.json` 台账。现有缺口见 `tasks/reports/benchmark-audit-20261014.md`（其中“无短路”
   是当时快照；当前行为以 `docs/reward-pipeline.md` 为准）。
5. **容器内存对照**：`config.toml` 仍是 `[docker] memory = "32g"`；做 32g vs 64g 对照再调，不要边跑边改。
6. **reward 缓存（可选）**：`docs/reward-pipeline.md` Phase 3b 的序列/结构缓存仍需重新评估 key 与风险。

## 常用命令

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests   # 96 项
tasks/tools/fleet-status.sh                                                       # 全舰队 GPU / 容器巡检
python3 src/fleet.py --label <批次> --summary-only                                 # 看批次进度
python3 tasks/tools/reward_audit.py --cached                                       # 用当前缓存秒级重切审计报告
```

## 禁区摘要

GPU 锁删前必须非阻塞 flock 验证；容器强制 HF 离线；不要自行调 reward 阈值；改 sha256 钉住的
`assets/sources/` 必须同步 manifest；`runs/` 只追加；`tasks/boltzgen-paper-targets/` 不能移动；
工具拒 `rm -f`，删除用 `shutil.rmtree`；venv 解释器只能落镜像 `/usr/bin`、venv 自带 `_pythonNNN/`
或项目内路径。
