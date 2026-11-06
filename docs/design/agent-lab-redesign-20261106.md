# Agent / Lab 重构边界与方案

日期：2026-11-06。本文保留重构时的设计讨论。实现已落地，最终接口见根 README 和 `lab --help`，实际验证范围见 `../reports/agent-lab-acceptance-20261106.md`。

用户最新要求：本次重构不维护历史兼容层。旧 runs 原样留档，新 Lab 只使用新 schema 和 CLI；历史成果通过显式 import 复用。实施合同见 `agent-lab-implementation-plan-20261106.md`。

## 已确认的约束

1. 现行科学评价只使用 V4；不恢复 V5，也不在新流程中使用 V2/V3。
2. Reward 阈值由用户修改，科研 Agent 不得自行改变科学判据。
3. 外部文献、公开抗体、复合物结构和历史实验均可作为参考或起点；保留来源及派生关系。
4. 允许深度重构，以更好的科学决策、执行效率和可解释记录为目标。

## 生物学概念与当前输入

- 抗原：希望抗体结合的分子。当前项目主要处理蛋白或它的片段，而不总是完整天然蛋白。
- 表位：特定抗体在抗原上识别的表面区域；空间上相邻的残基不一定在序列中连续。
- Hotspot：设计时希望接触的重点残基，用于指定预期结合区域；几个 hotspot 不等于完整、已验证的表位。
- VHH：当前设计的单域抗体，通常由一个结合面接触一个空间区域。该区域可能跨越蛋白结构域；这不等于已经设计出能同时抓住两个分离表位的多特异性分子。

当前一次 campaign 绑定一个 `target + site`，并包含抗原序列/结构、hotspots、任务约束、seed 复合物、预测协议及 Reward 配置。比如 `arc-nl` 是 67 aa 的 ARC N-lobe 构建体，hotspots 为局部 A 链编号 16、13、35，不是任意完整 ARC 构象。

当前 207 个 target 配置中，206 个有一个 site，`il20` 有两个 site：`il20-il20ra-site` 与 `il20-il20rb-site`，使用同一长度的抗原和不同热点。数据结构容许多 site，但一次 launch 只选择其中一个。

多 site 支持尚不完整：例如 BindCraft2 默认热点读取 `spec["targets"][0]`，不是按 campaign.site 选择；当前历史先验主要按 target 聚合，不能默认不同表位的失败结论可直接互换。重构应修正这些具体语义，而非仅重命名命令。

## 建议的任务层次

```text
研究目标：为抗原 X 找到可用 VHH
  ├─ 指定构建体/构象
  │   ├─ campaign A：探索区域 A，固定该任务的 V4 评价合同
  │   │   ├─ 实验：检验某种 scaffold 或 pose
  │   │   └─ 实验：修复某个候选
  │   └─ campaign B：探索区域 B，独立结果与判定
  └─ 汇总：不同表位覆盖、独立候选、来源及成本
```

推荐一个抗原总目标下有多个表位探索任务。任务之间共享结构、文献和候选来源，但失败结论及通过结果保留构建体/site/协议身份。跨表位使用候选时是新的任务证据，不继承旧 site 的 pass。

任务与 Agent session 不应等同：session 是一次或一段推理运行；一个任务可以恢复多个 session，同一个 Agent 也可以依次服务不同任务。是否并行运行多个 Agent 是资源和调度选择，并非表位数决定。

如果用户只要求“找到能结合该抗原的候选”，可在任务开始时允许 Agent 选择预先登记的区域，或探索可接近表面并提出新的区域。新区域在正式评价前登记并冻结；这属于搜索目标的展开，不是看到失败后改掉原任务的热点。全表面探索必须有明确评价合同，不能临时禁用 V4 的 hotspot 相关规则。

如果目标是让同一个分子同时结合不同表位或抗原，则是多特异性/多价设计问题，需要新的分子构型、连接方式和相应评价。当前 A/B 单 VHH 评价不能宣称支持这种任务。

## 当前执行方式：已核对的事实

- `src/lab/launch.py` 直接通过 subprocess 启动 DSH/Codex，不为每个 session 创建 Docker。近期 launch.json 中实际 argv 也是直接的 DSH 调用；外部是否另有包装需按具体启动方式判断。
- 没有计算池时，工具使用本机独立 Python 环境及 GPU 锁。
- `scripts/gpu_pool.py` 对本机 worker 直接启动进程，对远端 worker 创建 Docker。worker 可服务多个 Agent/session；常驻模型与 worker 生命周期相关，不与 session 一一绑定。
- 远端 worker 容器只读挂载项目根目录，另将 runs、模型缓存和 GPU 锁目录挂为可写；镜像提供系统/CUDA/解释器等基础环境，项目源码、工具环境和大权重主要通过共享路径访问。
- 因此，实验文件主要存储在宿主/共享文件系统，不是只存在某个 session 容器的临时层中。
- 当前 DSH profile 是全访问模式；本机 Agent 与 worker 没有自动获得上述远端容器的只读边界。当前 compute 接口接受通用进程请求，不能把它直接当作受限的科研操作接口。

## 建议的分层

```mermaid
flowchart TB
    O[用户：任务范围与 V4 配置] --> L[可信 Lab 服务：校验、记录、正式评价]
    A[Agent：理解证据并选择行动] --> N[通用工具：搜索、文件、Python]
    A --> C[Lab CLI 或函数工具适配器]
    C --> L
    L --> Q[计算调度与模型适配器]
    Q --> W[共享 CPU/GPU workers]
    L --> D[持久存储：输入、候选、来源、结果]
    W --> D
```

层次的含义是职责和依赖关系，不是强制科学工作流：Agent 可以生成、测量、查文献、局部修复、评价或停止，不强迫每个候选依次使用所有模型。

通用能力保留在 harness：bash/Python、文件读写、搜索和网页读取。项目特有科学动作通过 Lab；CLI 是 Lab 的一种调用方式，未来可以由函数工具调用同一套 API。不要在 CLI、函数工具和脚本之间复制科学实现。

搜索可以直接使用 DSH 原生工具，将实际使用的来源通过 `lab import --kind evidence` 登记。若未来跨 harness 需要统一检索，也可在同一证据接口增加 search/fetch 适配器；没有必要为了统一前缀先重复建设整个搜索服务。

## 建议的命令组织

以下是 2026-11-06 进一步收敛的建议接口，替代此前较分散的命令草案；尚未实现。日常工具菜单先呈现六个科研动作，配套管理分组显示。按实际含义合并入口，不以命令数量越少越好为目标。

### 六个科研动作

| 命令 | 回答的问题 | 方法或子操作 | 输出与必要限制 |
|---|---|---|---|
| `lab inspect` | 输入是否合法、序列和结构是什么？ | 链序列、ANARCII 编号、链映射、结构合同检查 | 返回检查结果；不等于预测结合或通过 Reward |
| `lab generate` | 下一批候选序列/结构怎么产生？ | `--method boltzgen/rfantibody/iggm/germinal/bindcraft2/mpnn` | 返回候选集合；MPNN 只产生序列，其他方法可同时产出结构，字段明确表示有无结构；不自动把序列伪装成完整设计 |
| `lab structure` | 如何准备或改变一份结构？ | `prepare` / `repack` / `perturb` | prepare 做可验证的格式、链和编号规范化；repack 是现有 PyRosetta 等长替换；perturb 是现有姿态变体。原文件不覆盖，结构变化有来源记录 |
| `lab predict` | 给定序列，某个模型预测什么结构？ | `--model af3/chai/mol1` | 返回预测结构和模型原生指标；不写正式 verdict；不默认连续调用多个模型 |
| `lab measure` | 有没有值得补充的单项测量？ | 第一版 `--method esmfold2` | 返回当前 base300M 距离分布派生指标；不输出结构、不宣称已校准的快筛阈值；只有有明确用途时调用 |
| `lab evaluate` | 候选是否通过当前 V4？ | 固定 V4，无 Agent 可修改的规则参数 | 唯一正式判定入口；内部执行 AF3、ipSAE、Rosetta/几何与固定规则，保留现行科学语义 |

六个动作不是六个必经阶段。生成器已有有效提交结构时，可直接选择候选进行 evaluate；有序列但缺结构时，先用符合场景的结构工具补齐输入。不能拿正式评价刚产生的 AF3 输出替换原始设计结构后回填为同次评价的输入，以免改变 sc_rmsd 的含义。

ANARCII、PyRosetta 和 ipSAE 不需要各自成为顶层模型命令。RFantibody 的 RFdiffusion → MPNN → RF2 链保留在 generate 的适配器内部；Germinal 的 AF2/AbLang/AbMPNN/Chai 以及 BindCraft2 的内部 AF2/MPNN 流程同理。嵌套流程可以展示内部阶段和产物，但不强迫 Agent 串联无独立决策价值的内部步骤。

### 五个配套命令组

| 命令组 | 第一版操作 | 合并的职责 |
|---|---|---|
| `lab tools` | list/show/check | help、方法能力、输入输出、成本和环境探测；check 继承 doctor 的显式检测职责 |
| `lab show` | campaign/target/candidate/prediction/evaluation/history/summary；支持同类对象比较 | status、各对象查询、priors、peers、audit 和已有评价的解释视图；只读，不触发隐藏推理 |
| `lab import` | `--kind candidate/structure/evidence` | 外部序列、结构和文献来源登记；指定父代和编辑记录即可导入手工提出的序列，无需先增设 mutate 命令 |
| `lab experiment` | start/note/close | 保留假设、观察、证据和结论；observation add 合并为 note |
| `lab job` | list/show/wait/cancel | 长任务、部分产物、取消和已记录进度；resume 仅在底层方法确实支持时提供，不假装所有模型都能续跑 |

启动/初始化属于可信 launcher 的管理能力，不需要放在已绑定 campaign 的科研 Agent 默认菜单。网络搜索和文件/Python 操作继续使用 harness 原生工具；实际采纳的外部来源通过 import evidence 保存。未来如需跨 harness 检索适配，仍复用同一证据合同。

### 当前入口如何迁移

| 当前命令 | 建议去向 | 原因 |
|---|---|---|
| inspect、number | inspect | 都是输入检查；保留可选择的检查项，不让每次都执行全部检查 |
| 五个生成器、sample | generate + 显式 method | 都产生候选；方法输入有区别，通过各方法 schema 明示 |
| design、perturb | structure repack/perturb | 准确区分侧链替换与姿态扰动，避免 design 被误解为从头设计 |
| predict、chai、mol1 | predict + 显式 model | 都从序列生成结构预测；保留原生分数和协议 |
| esmfold2 | measure --method esmfold2 | 当前输出是距离派生测量，不是完整结构预测 |
| reward、evaluation run | evaluate | 收敛到一个完整正式评价入口，避免漏记 Evaluation 或重复打分 |
| evaluation request/complete | 内部服务 | 不让科研 Agent 手动声明正式 verdict |
| verify | show evaluation 的解释视图 | 保留原始指标及已有辅助解释，不新增第二个官方分数或判据 |
| priors、peers、audit、status、各 list/show | show 的相应视图 | 都是已存记录的查询/汇总；表位与协议上下文仍需明确 |
| candidate register | 内部自动记录 + 外部 import | 工具输出自动留来源，Agent 只决定选哪些评价；避免反复手工拼 JSON |
| doctor | tools check | 是环境健康检查，不是抗体研究步骤 |

V5 的五模型投票整体退出活动工具目录。Protenix/Boltz-2 暂不加入默认 predict 列表；退出 V5 不代表这些模型无价值，未来有明确独立用途和成本证据时可作为可选 predict 适配器接入。历史代码保留在 Git，历史结果原样留档；新 Lab 不提供旧 schema 或旧命令兼容。

### 参数与结果约定

- `generate --method`、`predict --model`、`measure --method` 明确选择一个方法，不设置默认自动全模型执行或暗中 fallback。
- `tools show` 对每个方法返回真实必需输入、支持的约束、返回结构是否存在、已知运行条件和已有耗时统计。相同名称的参数必须含义相同，不支持的参数明确拒绝。
- 核心动作接受已有对象/集合 ID 和可验证外部输入；序列、结构、预测、正式评价分别有身份和来源，工具产物自动记录。一个序列的多个 pose 不计为多个独立序列。
- 返回小型摘要、对象 ID、产物引用及执行状态；详细结构、日志、原生指标按需读取。区分执行成功、零候选、工程失败、未完成和科学 fail。
- 自动检查确定的格式和输入错误；结构修补、选择多个 model 中哪一个、改变链语义等需要科学选择的转换不能静默执行。
- 正式评价只执行用户发布的 V4。predict 不默认成为 evaluate 的前置步骤；跨调用复用必须满足 V4 对新预测、输入、模型、seed、协议和来源的要求，不能仅凭序列相同就跳过计算。
- ESMFold2、Chai、Mol-1 是可选测量/预测能力，历史运行速度不等于科学筛选收益，不能强制作为所有候选的前置筛选。

### 三种典型路径（建议接口示意）

1. 全新生成：generate 指定一种方法 → 查看候选集合 → evaluate 所选候选 → show evaluation。
2. 局部序列优化：generate --method mpnn 指定父代骨架和位点 → structure repack → evaluate。
3. 公开起点：原生搜索/抓取 → import 候选、结构与来源 → inspect → 根据输入完整性选择补结构、修改或直接 evaluate。

候选注册、必要格式检查和来源登记自动完成；Agent 仍负责选择方法、父代、位点、候选、后续实验和停止时机。

## Reward 权限边界

推荐把科研 Agent 与可信 Lab 执行层分开：

1. Agent 只能修改自己的笔记、脚本和草稿产物；通过 Lab 提交候选和请求计算。
2. 正式的源代码、V4 配置、target/site 合同、正式评价记录和历史资料对 Agent 只读。评价记录由可信执行层写入。
3. Campaign 绑定 V4 配置、协议、靶点与位点的不可变版本及哈希。启动后不因磁盘上全局配置变化而悄悄改规则。
4. 用户修改配置并发布新版本；新任务采用新版本，旧结果保留原版本解释。保持当前科学值，不在重构时自行修改阈值或锚定逻辑。
5. 不向 Agent 暴露 `evaluation complete --verdict ...` 或原始 worker 凭证/任意进程提交权限；Agent 调用的是经过校验的科学操作。

单独设置只读配置文件仍不足以满足以上边界：如果 Agent 可以修改 evaluator 代码、调用有写权限的宿主进程或通过原始计算接口执行任意命令，仍能绕过。需要让运行身份、挂载目录和服务接口共同执行用户规定的权限。

## 推荐的容器与数据安排

Agent session 可使用轻量容器隔离：放 harness、Lab 客户端及基本分析工具，允许联网与自己的 scratch。代码、任务合同与已有证据只读；不挂宿主 Docker 控制接口或运维凭证。

模型计算继续使用共享 worker 池，容器和模型复用，不为每个 Agent session 复制 AF3 等大模型。模型、输入和结果通过持久共享存储访问；计算池只接受可信 Lab 服务提交的任务。单机执行也遵守同样边界。

session 是否独立容器是部署策略；真正必须满足的是用户控制规则、Agent 可自由探索、工具统一记录、模型计算可复用。不能将“启动 Docker”本身当作这四点已经满足。

## 实现顺序与验收依据

1. 先统一 target/construct/site 身份和不可变评价合同；修复按错误 site 取热点、跨 site 混用历史等具体问题。
2. 分离候选序列、结构、预测、测量和评价对象；统一引用、批次、来源及合法输入转换。保留 V4 对提交结构等输入的现行要求。
3. 由同一操作注册表驱动 CLI、help 和可选函数工具；迁移调用者后移除冗余公共入口，不保留旧命令或旧 schema 兼容。
4. 落实科研 Agent 与可信执行层的权限边界，再启用新默认运行方式。
5. 统一 job 和可恢复产物，接入来源记录与现有网络工具；真实验证搜索及小规模科学链路。
6. 验证同一输入下 V4 结果语义保持一致、位点选择正确、Agent 无法写规则/正式 verdict、跨 session 恢复与共享模型计算正常。之后再用相同任务和预算比较有效独立候选与成本。

重构不得把多个昂贵第二意见默认串联成新的隐式 ensemble。额外测量必须服务于具体决策；V4 是默认主评价路径。
