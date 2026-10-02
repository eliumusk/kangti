# Kangti

用 Codex 原生多智能体探索抗体设计，保存可供以后分析和 SFT 整理的执行轨迹。主智能体写任务、分派子智能体、阅读实际反馈、改进下一轮提示词；Python 只负责启动、科学工具、资源控制和记录。

```text
src/       启动器、工具、科学计算和必要测试
prompts/   main.md 和 worker.md
targets/   抗原输入、结构来源、热点和评分协议
assets/    已安装环境、模型、第三方源码、Codex 和缓存
runs/      全部探索数据
```

## 运行

本机的 `assets/` 已配置好。需要 Python 3.12、Docker、NVIDIA Container Toolkit、可用 GPU，以及宿主机 Codex 的登录状态。依赖环境和模型不提交到 Git；新机器需要按 `config.toml` 和 `assets/manifests/` 安装这些依赖。本项目不再维护部署和发布系统。

```bash
python src/run.py --target pdl1 --workers 4 --gpus 0,1
python src/run.py --target il20 --site il20-il20rb-site --workers 4 --gpus 2,3
```

用 `--task path/to/task.md` 提供额外任务，`--label explore` 设置目录名中的用途（默认 `explore`），`--name my-run` 覆盖整个新运行名。IL20 默认选 IL20RA 位点；两个位点的输入都保留。`--gpus ''` 可运行纯 CPU 的任务。模型和默认资源在 `config.toml`，探索行为在两份提示词里修改。

现有 16 种抗原、17 个位点输入：PD-L1、IL-3、IL-4、IL-20、EGFR、CD47、GM-CSF、LIF、IL-1β、IL-2、IL-6、IL-13、IL-18、IL-21、IL-22、IL-33。输入来源、构建体、起始 VHH 和 MSA 见 [targets/README.md](targets/README.md)。每个目标都保留坐标/序列映射、热点依据和固定 MSA；实验突变、标签、结构域截取及跨物种受体参考均单独标注。

默认没有 run 总时长、候选总数或评分次数上限，每个 run 默认可同时打开 4 个原生子智能体。agent 根据真实反馈持续探索并决定何时完成。只有显式传入 `--hours N` 才设置总时长；Ctrl-C/SIGTERM 可随时停止并保留已有轨迹。单次工具进程仍有故障超时，GPU 排队不占用工具执行时间。

每次运行只有一个容器，主/子智能体共享本次工作目录。源码、输入、模型和历史 run 只读；本次 run、缓存和 GPU 锁可写。不继续分派孙智能体是提示词约定。GPU 工具按调用获取共享锁，可以在不同终端并发启动多个抗原 run，共用 GPU 时自动排队。停止运行时清理整个容器。

## 工具

```bash
python src/tools.py --help
python src/tools.py --workspace runs/check doctor --output doctor
python src/tools.py --workspace runs/check sample --positions 28-30 --count 2 --output sample
```

在智能体容器内，工具自动读取本次 run 的固定 context。宿主机单独调用时可用 `--context runs/<name>/context.json`，或 `--target`、`--site`、`--workspace`。所有候选、结构、输出路径相对于工作目录；每次输出必须选择新目录。

| 工具 | 作用 |
| --- | --- |
| inspect / number | 检查结构链和序列 / ANARCII IMGT 编号 |
| sample / design | ProteinMPNN 提案 / PyRosetta 在给定骨架上突变重排 |
| predict | 按目标协议重新运行 AF3 |
| reward | 新 AF3 推理、几何计算、15 项规则评分 |
| doctor | 检查安装、编号环境和 CUDA |

`reward --candidates candidates.json --output score-01` 的输入示例：

```json
[{"id":"candidate-01","sequence":"完整VHH氨基酸序列","structure_file":"workers/001/design.pdb"}]
```

真实输入须使用标准氨基酸序列，与 A/B 结构匹配。固定规则在 `src/biology/reward.json`；每个目标的 MSA、随机种子和推理设置在 `targets/<target>/target.json`。评分是结构筛选结果，不能当作实验结合能力。PD-L1/KN035 与 EGFR/7D12 保留已知复合物；其余目标中的初始 VHH 是供探索使用的几何摆放支架，并非这些抗原的已知结合抗体。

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

`console.jsonl` 不能替代子会话记录。启动器保留整个原生 sessions 目录，以 `session_meta.id` 区分线程，按 `parent_thread_id` 关联；父子共享的 `session_id` 不用于去重。部分智能体通信和推理内容是加密的，因此每次分派都先写不可变任务文件，子智能体通过工具读取。保存的是运行时实际提供的可观察记录，不保证获得隐藏推理正文。

工具每次保存 invocation、stdout/stderr、返回结果和失败原因。完整评分还保存原始指标、候选结构、预测结构，以及每条规则的值、阈值和通过状态。这些数据用于研究“被哪个指标卡住”；管线不自动提炼 workflow 或导出 SFT，也不要求方法包或强制重放。需要时在 run 结束后另写手工复盘，保留原始产物。

超时记录保留，索引中的 `incomplete` 表示未完成的轮次、未配对调用或损坏尾行。若主会话正常退出时子会话仍未完成，整次 run 也标为 `incomplete`。主机崩溃后先确认 run.json 中的容器已经停止，再运行 `python src/run.py --index runs/<name>` 重建索引。它不会修补或丢弃原始日志。

`runs/` 不进入 Git，需要单独备份。旧数据已移入 `runs/archive/20261002-pre-cleanup/`，文件内容保留；其中 `path-map.json` 记录重构时环境与输入的前缀迁移。历史文件中的旧 `runs/<name>/` 路径现在对应 `runs/archive/20261002-pre-cleanup/<name>/`。旧源码保存在 Git 基线提交 `315084a`，旧 campaign 的 resume 不再支持。

## 验证

```bash
PYTHONPATH=src assets/envs/biology/bin/python -m unittest discover -s src/tests -v
```

测试覆盖数值回归、输入校验、原生线程关联和进程收尾。实际原生多智能体验收、完整科学评分及超时证据见 `runs/archive/20261002-pre-cleanup/mvp-validation-20261002/`。新布局的真实探索见 `runs/20261002-pdl1-vhh-explore-001/`，手工复盘入口为其中 `review.md`。长会话真实压缩和主机断电尚未验收；索引测试确认压缩记录和不完整尾行原样保留。
