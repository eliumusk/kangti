# 部署与验证记录（2026-09-30）

部署：`fenyi@gpu_node_5:/data/fenyiliu/kangti`。本地源码：`/Users/musk/Desktop/抗体/implementation`。

## 当前入口

当前执行源码为 2cf62953bfb40f3a0becc24c508d3948a966e5db，219 个部署文件核对一致、服务器 78 项测试通过。正在运行 v2 campaign；最新状态与未部署修正见 [AI 交接](handoff.md)。正式入口为 `configs/pdl1-exploration.json`，使用 `germinal-af3-pdl1-target-msa-v2-screening-20260930`。v2 只增加经过哈希锁定的 PD-L1 target-only MSA，保留 v1 的 15 项公式和阈值，且明确是湿实验候选筛选信号。v1 锁文件和历史 runs 不修改，便于新 AI 按 run 快照复现。

当前运行入口和最新验收在 [自主探索](autonomous-exploration.md)。部署清单按提交保存在服务器 `verification/deployments/`，运行目录记录实际使用的源码提交。下面的42项测试和局部变体结果属于早期基线，不能代替当前自主工具系统的验收。

历史连续探索使用 `1917bf97bd4807a8495ea719df66d8e8f0efaee6`（58项测试通过），最多3次中启动1次后因子任务1800秒超时停止；4次完整内部Reward、1次独立复核，最终0/1通过。全部15项可用，原生会话及原始文件已归档，未补跑、未改Reward。见 [追加探索验收](../verification/pdl1-repeat-v1.json)。报告统计修正另在隔离目录通过3项回归，执行源码快照与原失败记录保留。

## 历史局部变体管线

实验执行提交为 `ab07bb6c4309930aa777f770fc2e526efee9ff7e`，当时 145 个源码/配置/输入文件哈希与本地一致。随后包含终端断连修复与结果文档的 `41f0103ce7200f06a1a2b9d9ce588ec3d9fbddbe` 已部署并核对 158 个文件。后续部署清单按提交保存在服务器 `verification/deployments/`；各运行使用自己的源码快照。完整真实运行目录为 `runs/pdl1-real-two-round-2026-09-29T082342.688837-0000`，结果以其 `state.json` 和详细验收报告为准。

该运行现已 **completed**：2 轮、4 个不同候选、60 个实算指标，证据核验 verified_complete。0/4 候选通过全部门槛，已知结合体对照也未通过。见 [完整结果](pilot-results.md)。原执行源码归档在 run 的 code-snapshot，后续终端断连修复单独提交，不改写实验计算。

- 全新 AF3 GPU 推理已执行；真实 S29T 变体的 15 项指标全部计算完成，complete_batch=true，通过率 0%。证据：`verification/live-diagnostic.json`。
- 真实 PyRosetta 正负几何对照通过，包括 100 Å 平移与侧链 RMSD 检查。证据：`verification/geometry-controls.json`。
- 服务器 biology 环境直接运行全部 **42 项测试，全部通过，无跳过**，包含 Docker 边界、超时清理与终端断连回归。证据：`verification/tests-live-remote.log`。
- AF3 官方固定版本、权重、CCD 和依赖已安装到 `shared/`，JAX 0.10.2 在 4090 上实算成功。版本与哈希在 `verification/environment/` 和 `verification/af3-freeze.txt`。
- PyRosetta 2026.29、NumPy 2.2.6、Biopython 1.85 安装于独立 biology 环境，子 Agent 只读复用。
- 此次主/子 Agent 均使用已实测可用的 Codex gpt-6-astra。Kimi K2.8 真实请求返回 401；此前 Luna 返回不支持模型。两者均保留失败日志。
- 首个任务为真实 PD-L1 / KN035 的局部改造；目前无 MSA、无模板的推理协议不代表完整论文方案，也未通过实验校准。训练准入禁用。

## 早期基线（保留历史）

工程框架、模块拆分、配置组合、输入/配置快照、追加日志、Reward 来源核对和公开 AF3 指标重算已部署。本次共 **37 项测试**：服务器宿主通过 34 项、跳过 3 项需生物库的测试；固定生物镜像通过 36 项、跳过 1 项需宿主 Docker 的测试。两组互补覆盖全部 37 项。证据：`verification/tests-metrics-remote-host.log` 和 `tests-metrics-remote-container.log`。

真实公开 AF3 例子成功重算 4 项指标，其中 ipSAE/pDockQ2 与作者参考表一致；完整 Reward 仍为 incomplete、通过率 null。实际运行：`runs/metric-reference-2026-09-29T063421.788782-0000/`，摘要证据 `verification/metric-reference-remote.json`。流程与边界见 [指标复现](metric-reproduction.md)。

上述段落描述接入完整计算器之前的基线，不代表当前环境。最新真实运行见 [真实管线](autonomous-exploration.md)。科学边界见 [Reward 审计](reward-audit.md)。

## 早期环境检查（后续安装见上）

- Ubuntu 24.04、Python 3.12.3，8 张 RTX 4090，每张 24 GB。
- GPU 0 的 CUDA driver 内存自检通过，未运行生物模型。证据：`verification/gpu-probe.json`。
- 项目 Codex 0.158.0；主 Agent 默认 gpt-6-astra，现有 Luna 子 Agent 配置被代理拒绝。
- 数值测试使用非 root Docker，避免宿主 bubblewrap 用户命名空间不兼容；没有修改全局系统设置。实际容器边界测试通过。
- Kimi Code 0.28.0 已安装，K2.8 配置别名已确认，尚未实际调用；见 [调研](kimi-backend.md)。
- 指标重算复用固定的 `openclaw:260426_bio` 镜像：Python 3.12.12、NumPy 2.3.5、Biopython 1.87；本地专用环境为 Python 3.12.14、NumPy 2.2.6、Biopython 1.85，两端结果一致。
- 已查环境未找到 AF3/权重和 PyRosetta；本次仅 CPU 重算已有预测，不声称运行了 4090 上的 AF3 推理。
- PD-L1、IL-3、IL-20 参考序列已下载，构建体、结构、表位尚未确定。

## 保留的历史证据

初版 19 项测试：`verification/tests-deployment.log`；上次重构 29/29：`verification/tests-refactor-remote.log`。Luna 真实尝试：`runs/synthetic-two-round-2026-09-29T042629.984305-0000`，日志 `runs/smoke-luna-docker.log`。

主 Agent 成功生成计划；子 Agent 收到 HTTP 404：Model "gpt-6-luna" is not supported by any configured account in this group。因此没有候选或独立评测通过率。

该旧运行的 completed 表示当时调度遍历结束，任务记录均为 runtime_failed；新版已改为运行错误停止本轮、运行状态 failed，恢复时仅重试失败任务。旧记录不事后改写。

平铺配置迁移归档：`runs/migrations/20260929-config-layout/manifest.json`。当前配置入口及记录约定见 [配置说明](configuration.md)。
