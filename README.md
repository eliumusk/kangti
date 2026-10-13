# Kangti

用 Codex 原生多智能体探索抗体设计，保存可供以后分析和 SFT 整理的执行轨迹。主智能体写任务、分派子智能体、阅读实际反馈、改进下一轮提示词；Python 只负责启动、科学工具、资源控制和记录。

```text
src/            启动器、工具、科学计算和必要测试（模块地图见 src/README.md）
prompts/        main.md 和 worker.md
targets/        抗原输入、结构来源、热点和评分协议
assets/         已安装环境、模型、第三方源码、Codex 和缓存
tasks/          任务书、启动脚本、批次与冒烟目录（见 tasks/README.md）
workflow_review/ 给评审的打包产物
runs/           全部探索数据
```

读文档的顺序：本文件 → `src/README.md`（代码怎么组织）→ `AGENTS.md`（改代码的规矩）
→ `tasks/README.md`（实验怎么起、批次怎么归档）。

## 运行

本机的 `assets/` 已配置好。需要 Python 3.12、Docker、NVIDIA Container Toolkit、可用 GPU，以及宿主机 Codex 的登录状态。依赖环境和模型不提交到 Git；新机器需要按 `config.toml` 和 `assets/manifests/` 安装这些依赖。本项目不再维护部署和发布系统。

```bash
python src/run.py --target pdl1 --workers 4 --gpus 0,1
python src/run.py --target il20 --site il20-il20rb-site --workers 4 --gpus 2,3
```

用 `--task path/to/task.md` 提供额外任务，`--label explore` 设置目录名中的用途（默认 `explore`），`--name my-run` 覆盖整个新运行名。IL20 默认选 IL20RA 位点；两个位点的输入都保留。`--gpus ''` 可运行纯 CPU 的任务。模型和默认资源在 `config.toml`，探索行为在两份提示词里修改。

智能体后端只有 Codex 原生多智能体（`config.toml` 的 `runtime.backend` 固定为 `codex`，实现在 `src/agent.py`）；曾用过的 Kimi/Claude 后端已退役，历史 run 的原始会话仍完整保留。

独立提示词比较可用 `--main-prompt path/to/main.md --history none`：模板会复制到本次run，容器只挂载本次run，无法读取旧run或其他实验组结果。默认仍为 `--history all`。2026-10-02夜间校准、提示词对照与输入扩充见 [实验计划](runs/archive/studies/20261002-overnight-study/plan.md)，实际启动/排队状态见 [launch.json](runs/archive/studies/20261002-overnight-study/launch.json)。

提示词的稳定原则、精简候选与比较方法见 [prompts/README.md](prompts/README.md)；候选仅用于独立对照，默认提示词保持原版。评分适用范围、历史校准证据与研究次序见 [targets/calibration-plan.md](targets/calibration-plan.md)。

现有 **50 种抗原、51 个位点输入**，IL20 的两个位点算同一种抗原。输入来源、构建体、起始单域抗体和 MSA 见 [targets/README.md](targets/README.md)。每个目标保留坐标/序列映射、热点依据和固定 MSA；实验突变、标签、结构域截取及跨物种受体参考均单独标注。输入包括对应实验复合物、截域、移植姿态和无关支架，不能混为同一证据等级；CD40 使用人源单重链域 dAb，其余使用 VHH/sybody。输入校验通过不代表全原子完整、姿态合理或实验结合成功。

2026-10-03 扩样批次已于 **2026-10-04 22:12 UTC 全部完成**：50 种抗原、51 个位点探索，另有1项独立校准和1项总复盘。2,074条完整评分中的41条通过记录去重为34个site–序列组合（含1个输入参考），不是实验结合率。见 [总复盘与逐项证据](runs/20261003-panel50-review-001/review.md)、[最终队列](runs/archive/studies/20261003-panel50-study/launch.json)、[输入复核](runs/archive/studies/20261003-panel50-study/input-audit.json) 和 [下一轮改进方案](runs/archive/studies/20261003-panel50-study/next-step-20261008.md)。该批次采用最多3个主智能体并发，每项最多同时分派4个子智能体。

2026-10-08 已启动 [冻结候选复测与主提示词对照](runs/archive/studies/20261008-reliability-study/plan.md)，实时状态见 [实验队列](runs/archive/studies/20261008-reliability-study/launch.json)。42个冻结输入各用3个新AF3 seed复测；6个决策场景预筛完成后，自动启动6个抗原×两版提示词×两次独立运行的24项科学对照。新实验启动前，重构后各批次累计47条完整通过记录，去重为39条非参考候选序列和1条输入参考序列；旧生产探索另有1条不同的PD-L1设计通过。覆盖98个重构后探索目录及21个旧生产探索根目录，合计 **40条非参考候选序列和1条输入参考序列**；逐项15规则、旧实现边界与原始产物核对见 [累计台账](runs/archive/studies/20261008-reliability-study/count-audit/README.md)。这表示至少一次计算过筛，重复性尚需新实验验证。

默认没有 run 总时长、候选总数或评分次数上限，每个 run 默认可同时打开 4 个原生子智能体。agent 根据真实反馈持续探索并决定何时完成。只有显式传入 `--hours N` 才设置总时长；Ctrl-C/SIGTERM 可随时停止并保留已有轨迹。单次工具进程仍有故障超时，GPU 排队不占用工具执行时间。

每次运行只有一个容器，主/子智能体共享本次工作目录。源码、输入、模型和历史 run 只读；本次 run、缓存和 GPU 锁可写。不继续分派孙智能体是提示词约定。GPU 工具按调用获取共享锁，可以在不同终端并发启动多个抗原 run，共用 GPU 时自动排队。停止运行时清理整个容器。

整批题目用 `src/fleet.py` 派发：它从 `targets/` 读出全部 site（site id 不都是
`<target>-vhh-exploration`，以 `target.json` 为准），按 `config.toml` 的机器列表分 lane，
本机直接起、其他机器用 ssh 起，失败退避重试，跑完直接给一张按 site 的提交／评分／通过表。
`--label` 命名这批任务；同一个 label 已经完成的题默认跳过，`--rerun` 强制重跑。
`--dry-run` 先看命令，`--summary-only` 只看表。

## 工具

```bash
python src/tools.py --help
python src/tools.py --workspace runs/check doctor --output doctor
python src/tools.py --workspace runs/check sample --positions 28-30 --count 2 --output sample
```

在智能体容器内，工具自动读取本次 run 的固定 context。宿主机单独调用时可用 `--context runs/<name>/context.json`，或 `--target`、`--site`、`--workspace`。所有候选、结构、输出路径相对于工作目录；每次输出必须选择新目录，只有 `reward` 例外——它用同一个输出目录续跑。

| 工具 | 作用 |
| --- | --- |
| inspect / number | 检查结构链和序列 / ANARCII IMGT 编号 |
| sample / design | ProteinMPNN 提案 / PyRosetta 在给定骨架上突变重排 |
| predict | 按目标协议重新运行 AF3 |
| reward | 新 AF3 推理、几何计算、15 项规则评分 |
| doctor | 检查安装、编号环境和 CUDA |

这些是便捷的内置科学命令，不是方法白名单。原生子智能体可以运行shell/Python、检索公开文献和数据库、下载结构/源码，并在自己的任务目录安装依赖或运行其他研究工具。`4`表示每个run默认同时开放的子智能体数量，不是工具数量或固定研究方向。主提示词的分派也不固定为四类方法。

共享源码、环境与输入只读；依赖可用现有Python的 `pip install --target workers/<任务>/vendor ...` 等方式安装到本次run，保留版本、来源、安装日志与代码。容器非root，不能直接用apt修改系统环境。自带GPU程序也须使用 `src/runtime.py` 的 `gpu_lease`，绑定租用GPU后运行。

2026-10-03真实原生子会话已验证RCSB网页/REST联网、PyPI安装和从任务目录导入执行，见 [能力验收](runs/20261003-tool-access-check-001/workers/probe/result.md)。同一容器配置下的RCSB与Europe PMC关键词检索也已通过，见 [检索记录](runs/archive/studies/20261003-panel50-study/http-search-check/verification.json)。启动器显式请求 `web_search=live`，但当前执行后端未向该子会话暴露原生网页搜索工具；可用的是HTTP/数据库API/脚本检索，不能把配置值当作原生搜索已启用的证明。

`reward --candidates candidates.json --output score-01` 的输入示例：

```json
[{"id":"candidate-01","sequence":"完整VHH氨基酸序列","structure_file":"workers/001/design.pdb"}]
```

真实输入须使用标准氨基酸序列，与 A/B 结构匹配。固定规则在 `src/biology/reward.json`；每个目标的 MSA、随机种子和推理设置在 `targets/<target>/target.json`。评分是结构筛选结果，不能当作实验结合能力。PD-L1/KN035、EGFR/7D12、CTLA4、BCMA、vWF-A1，以及本次新增的4-1BB和11项可溶蛋白/域输入保留对应实验抗原/VHH的选定坐标；CD40保留实验抗原/人源dAb对。HSA-D2为截域，CD38和CFL1为叠合移植，其余为无关探索支架。具体构建体、缺失侧链、姿态和装配体局限分别记录在各目标的provenance中，不能将所有起点视为完整全原子参照。

## 记录和后续分析

```text
runs/
  20261002-pdl1-vhh-explore-001/       当前可直接查看的 run
    README.md                          本次 run 的阅读入口
    summary.md                         主智能体完成时的总结
    run.json                           参数、源码版本、状态、线程索引
    context.json                       输入、评分规则和工具配置快照
    input.md                            用户任务
    prompts/main.md, worker.md         本次提示词快照
    logs/console.jsonl, process.json   启动器日志和收尾状态
    sessions/                           原生主/子会话完整文件
    workers/<task>/                     task-01.md、result.md、工具产物
  archive/20261002-pre-cleanup/         旧探索、验收和诊断 run
```

新目录名格式是 `YYYYMMDD-目标或位点-用途-序号`，例如 `20261002-pdl1-vhh-explore-001`、`20261002-il20-il20rb-explore-001`。序号只在同一天、同一目标和用途下递增，目录名不再包含随机 UUID；完整时间、Git commit 和运行参数仍在 `run.json`。

`console.jsonl` 不能替代子会话记录。启动器保留整个原生 sessions 目录，以 `session_meta.id` 区分线程，按 `parent_thread_id` 关联；父子共享的 `session_id` 不用于去重。当前端点的模型不返回推理内容，会话里只有消息与工具调用；分派仍先写不可变任务文件，因为它同时是审计留档和子智能体的输入。保存的是运行时实际提供的可观察记录，不保证获得隐藏推理正文。

工具每次保存 invocation、stdout/stderr、返回结果和失败原因。完整评分还保存原始指标、候选结构、预测结构，以及每条规则的值、阈值和通过状态。这些数据用于研究“被哪个指标卡住”；管线不自动提炼 workflow 或导出 SFT，也不要求方法包或强制重放。需要时在 run 结束后另写手工复盘，保留原始产物。

超时记录保留，索引中的 `incomplete` 表示未完成的轮次、未配对调用或损坏尾行。若主会话正常退出时子会话仍未完成，整次 run 也标为 `incomplete`。主机崩溃后先确认 run.json 中的容器已经停止，再运行 `python src/run.py --index runs/<name>` 重建索引。它不会修补或丢弃原始日志。

`runs/` 不进入 Git，需要单独备份。旧数据已移入 `runs/archive/20261002-pre-cleanup/`，文件内容保留；其中 `path-map.json` 记录重构时环境与输入的前缀迁移。历史文件中的旧 `runs/<name>/` 路径现在对应 `runs/archive/20261002-pre-cleanup/<name>/`。旧源码保存在 Git 基线提交 `315084a`，旧 campaign 的 resume 不再支持。

## 验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests -v
```

测试覆盖数值回归、输入校验、原生线程关联和进程收尾。实际原生多智能体验收、完整科学评分及超时证据见 `runs/archive/20261002-pre-cleanup/mvp-validation-20261002/`。新布局的真实探索见 `runs/20261002-pdl1-vhh-explore-001/`，手工复盘入口为其中 `review.md`。长会话真实压缩和主机断电尚未验收；索引测试确认压缩记录和不完整尾行原样保留。
