# AI 接手：当前状态与下一步

更新于 2026-09-30 17:00 左右（北京时间）。先读取实际 state/events，本文是交接时快照。用户已授权一轮 v2 真实探索、轨迹收集和必要工程整理，不需再次询问是否继续这一轮；不要额外启动 campaign 或恢复旧 series。

## 当前运行

- 服务器：`fenyi@60.165.238.191`，项目根目录 `/data/fenyiliu/kangti`。
- 本地 Git：`/Users/musk/Desktop/抗体/implementation`，分支 `feat/real-antibody-pilot`。
- 当前 run：`runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000`。
- 实际执行源码：`2cf62953bfb40f3a0becc24c508d3948a966e5db`；部署清单同名 JSON 位于 `verification/deployments/`，run 内有原始清单和219文件快照。
- 后台 runner 启动 PID 243189（交接时核实仍运行，操作前再次核对进程命令和 run 路径）。
- 预算：最多2轮×2任务；首轮每任务7200秒、8次昂贵调用，第二轮由主 Agent在同一配置上限内分配；单任务上限10800秒，总计28800秒，预留600秒交付。
- 模型：原生 Codex CLI 0.158.0 / gpt-6-astra；外层 runner 并行，CLI 内关闭 multi_agent。
- 旧自动化 `automation` 保持 PAUSED，避免本线程与接手 AI 双重操作。后台 runner 自行执行本轮剩余任务，无需自动化才能推进。

08:59 UTC 核查：第一轮完成16次内部完整15项评测，全部未过线；折叠分支完成一次隔离重跑与完整外部评测，0/1。界面分支已保留可执行方法和8次内部结果，但因最终状态填 blocked 被跳过独立评测，不能计为0/2外部失败。第二轮两个 worker 已启动，主 Agent 明确引用 rescue4、cooperative-010、periphery-042 的逐项反馈改写任务。

正在运行的原始 rollout 有6份，其中4个已结束会话的哈希清单和角色导出已核对，2个正在运行的会话仍在写入，尚不能声称最终全部轨迹验收完成。所有已检查的16份真实 AF3 input 中：抗原 A 的 MSA 哈希正确，B 的 MSA 为空、无模板、seed=20260929。证据：`verification/handoff-v2-20260930.json`。

## Reward 的最终定位

当前版本 `germinal-af3-pdl1-target-msa-v2-screening-20260930`，配置 `configs/rewards/pdl1-target-msa-v2-candidate.json`，锁 `configs/rewards/releases/pdl1-v2-target-msa-screening.lock.json`。

保留 v1 全部15项公式和门槛，只将固定 target-only MSA 纳入 AF3 输入。MSA 路径 `shared/data/msa/pdl1-domain-uniref-20260930.a3m`，SHA-256：
`97de0054fa7ff7a9c0f80ae2fb2b20be0d0548a909ba20784a4c5b7addc25c9f`。
它是子 Agent 只读资源；输入缺失、错哈希或不匹配会报错，不能退回无 MSA。

七个论文阳性的六项置信条件保留改善为7/7、6/7、6/7；11个实验突变负例在首个seed仍有3/11满足14项可算条件，缺原设计坐标时不能算 sc_rmsd。因此这不是结合概率或实验成功标签。用户确认会做湿实验，决定用该筛选协议继续有界探索；无需把评分器完善到能替代实验才运行。计算通过、方法重跑完整、实验结合结果必须分开。训练准入仍禁用。

校准数据都是开发集，未封存盲测集；不把目前相关样本或连续自适应搜索当独立统计重复。详细来源和限制见 [Reward 校准](reward-calibration.md)。v1 旧结果与 v2 分数不能直接混排；经验检索按 Reward 哈希隔离，v2 首轮不自动读取 v1 经验是当前规则。

## 已知问题及准备好的修正

1. **blocked 状态丢失独立复核**：首轮界面分支原始 final 指向 candidates.json/pipeline.json，但把用完8次调用、尚未过线写成 blocked。旧 runner 直接跳过重跑。原始 answer/status 保留；其方法包标为 pipeline_unsubmitted，第二轮仍收到其内部测量和只读包。
2. **修正已完成，尚未生产部署**：提交 `9126788` 保留原 blocked 回答，但对明确声明候选和方法文件的任务执行正常校验、隔离重跑、独立评分；无文件仍 blocked，坏方法仍 workflow_failed。提示/schema 澄清 completed 是交付完成，不能等同 Reward 通过；报告同步识别已交付状态。
3. **修正的验证**：本地 metrics-local Python运行79项，78通过、1 Docker跳过；服务器独立目录 `runs/validation-handoff-status-v2-20260930/code-snapshot` 运行79项全部通过（5.781秒）。日志 `../tests.log`，完整源码归档 `../source.tar`，未调用新的模型或生物预测，未替换生产代码。
4. **旧描述文字**：当前运行快照的 prompt 和 toolbox catalog 残留“v1/no-MSA”文字。原生计划、worker研究记录及真实输入表明它们读到了 task.json 中正确的 v2 协议；这是描述缺陷，不能改本轮快照。9126788已修 prompt；toolbox.py 中两条 catalog 文案留待下次接口修订，改受锁文件时另建接口锁，不覆盖旧锁。
5. 第二轮会继续使用原执行版本，可能再次发生 blocked 跳过复核。先保全最终记录；需要补测时另建诊断目录、只重跑已保存方法并评分，不冒充原 campaign 完成，不自动追加模型搜索。

当前运行读的是生产模块，源码快照用于留证而不是独立运行解释器路径。因此**运行中不要部署9126788、改共享源码、配置、prompt、MSA或环境**。本次只追加交接文档和小型核验记录；文档覆盖清单独立保存为 `verification/deployments/handoff-docs-20260930.json`，原执行清单与快照不改。旧部署清单不再用于新启动（文档有后续更新）；下一次部署须生成新清单。

## 目录与负责人边界

| 路径 | 职责 |
|---|---|
| `kangti/agents/`、container.py、process.py、trajectories.py | 原生 CLI、隔离执行、原始轨迹与角色导出 |
| `kangti/toolbox.py`、`kangti/design/` | 科学工具 CLI、ProteinMPNN、构建、编号 |
| `kangti/metrics/`、reward.py、evaluation.py | 真实指标、固定规则、独立评分 |
| `kangti/runner.py`、pipelines.py、experience.py | 主 Agent 调度、方法包与重跑、经验 |
| `configs/`、`prompts/` | 分离的模型/预算/运行环境/靶点/工具/Reward配置与提示 |
| `data/` | 小型原始输入和来源，当前 PD-L1/KN035 在 pilots/pdl1-kn035 |
| `shared/` | 只装一次的环境/模型/上游工具、缓存、MSA、经验；不复制给每个任务 |
| `runs/` | 每次实验、诊断、归档的原始证据，不属于源码垃圾 |
| `scripts/`、`tests/` | 入口与验收脚本、明确标记的工程fixture |
| `verification/` | 小型来源/环境/部署/测试/审计记录 |
| `docs/` | 交接、接口、校准与按时间保留的worklog |
| `toolchain/` | 固定 CLI 二进制 |

根目录已仅保留 README.md、pyproject.toml、Git辅助文件和标准目录。两个人工调试脚本移至 `runs/manual-debug-archive-20260930/`，附README及哈希；没有删除原始证据。08:59 UTC 对 configs/docs/kangti/prompts/scripts/tests/data 检查，无部署清单之外的非缓存文件。旧版本配置仍用于历史回归或来源追溯，不应凭文件名批量删除。

## 接手操作

先只读检查，**不要重复运行 launch 或 resume**：

```bash
cd /data/fenyiliu/kangti
python3 -m kangti status runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000
tail -30 runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000/events.jsonl
```

需要 SSH 时使用本机 `/Users/musk/.ssh/id_santa`、IdentitiesOnly、BatchMode、ConnectTimeout=10、ControlPath=none；一次SSH失败不等于计算任务失败。无关 VS Code Codex app-server 和其他项目容器不操作。

每个任务 attempt：
- `control/stdin.txt` / `stdout.jsonl`：实际 prompt 与原生 CLI 公开事件。
- `control/codex-sessions/`：后台原生 rollout JSONL；不是 Agent自写的研究日志。
- `control/conversation.jsonl` / `trajectory-manifest.json`：结束后导出 user/assistant/tool 和哈希；运行中未导出不等于没采集。
- `work/hypotheses.md`：Agent研究摘要，权威等级低于实际评分。
- `work/tool-runs/*/`：call/request/metrics/reward-report/AF3原始文件。
- `pipeline-bundle/`、`pipeline-execution/`、`evaluation/`：冻结方法、隔离重跑、最终独立复核；缺任一项应如实标记。

campaign完成或停止后，用**当时生产版本**生成首次报告：

```bash
python3 -m scripts.report_autonomous runs/pdl1-autonomous-tools-v2-target-msa-2026-09-30T074839.961631-0000
```

核对会话归属/哈希/成本、方法包、候选与重跑一致性、全部15项外部评分、内部改进轨迹和实际计划。缺外部评分不能写成生物学失败；源码或pLDDT改变不等于结合改善。成本中缓存输入是input的子集；中断会话记下限，不累加重复累计事件。

将完整run和新增shared/experience同步本地，使用rsync但不加--delete，结束后生成逐文件SHA-256归档核对。本地现有run是进行中的镜像，不能当最终完整归档。再更新worklog和小型verification摘要。

最后确认无本项目进程/容器后，部署9126788或后续经验证提交，重新生成部署清单；不要仅复制runner一个文件形成混合版本。文档和修正源码的版本区别必须保持明确。是否新增campaign留给新的预算决定，本次授权不意味着无限续跑。

