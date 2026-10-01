# 真实指标重算与验收

本阶段接通了 **AF3 原始文件读取 → 官方 ipSAE 计算 → Reward 判定 → 日志与报告**。不调用 Agent，不运行新的 AF3 推理；计算器与正式抗体 campaign 分离。

## 已核实的范围

| 项目 | 当前结果 | 能说明什么 |
|---|---|---|
| 15 项门槛及比较符 | 对齐固定 Germinal 配置，44 组边界交叉核验 | 判定规则实现正确 |
| ipSAE | 0.866498，与作者参考表一致 | 此公开 AF3 样本、10/10 Å 参数下复现成功 |
| pDockQ2 | 0.7120，与作者参考表一致 | 同上；不等同于实验结合概率 |
| external_plddt | 0.8987513257575758 | 全复合物 2640 个 atom_plddts 的均值 / 100 |
| external_pae | 5.273879205688519 Å | 完整 372 × 372 PAE 矩阵均值 |
| external_iptm、external_ptm | 不可用 | 公开例子未提供原始 AF3 summary_confidences，不能用其他分数补齐 |
| 其余 9 项 | 不可用 | 缺设计/松弛结构、抗体 CDR/热点上下文和经过验证的 PyRosetta 计算器 |
| 完整批次通过率 | null | 15 项未齐，保持 incomplete；训练准入关闭 |

后两项均值是从真实原始数组计算，并用手算单元样例核对公式；作者参考表只提供前两项的独立数值对照。不能把这次结果称为“15 项 Reward 全部验证通过”。

## 输入与来源

公开例子是 **AURKA/TPX2 蛋白复合物，不是抗体设计例子**。使用 [DunbrackLab/IPSAE](https://github.com/DunbrackLab/IPSAE/tree/6174cf9e71cb1bd660cc805856a18c4871a6dec3) 的 AF3 sample 0、full_data、mmCIF 和作者参考表。工具与数据固定到 commit `6174cf9e71cb1bd660cc805856a18c4871a6dec3`，每个原始文件保存 URL 和 SHA-256。

- A 链 AURKA：276 残基；B 链 TPX2：43 残基。构建体序列来自该 mmCIF，未替换为 UniProt 全长序列。
- A160、A161 为 TPO（磷酸化苏氨酸），在 target 配置中明确登记。父残基映射 TPO→T 仅用于序列核对；原始结构不做修改。AF3 将这两个修饰残基按原子拆成 token，输入校验保留这种对应关系。
- C/D/E 为非蛋白链。全局置信度均值包含它们；链对分数由固定官方工具处理，选取 A/B 的 `Type=max` 行。
- 生产输入另在 `data/antigens/`：PD-L1、IL-3、IL-20 的真实 UniProt 参考序列。正式构建体、结构和热点仍待确定，不能直接当成已验证的设计任务。

Germinal 的 Zenodo DOI 当前指向 [20221722](https://zenodo.org/records/20221722)，提供 BLI/SPR 等实验资料，并未提供本次所需的完整 AF3 原始预测包。

## 计算器边界

| 模块/配置 | 责任 |
|---|---|
| `kangti/metrics/af3.py` | 原始置信度数组、链/残基/token 校验和全局均值 |
| `kangti/metrics/artifacts.py` | 只读可信预测登记表、文件哈希、目标/候选序列及修饰匹配 |
| `kangti/metrics/ipsae.py` | 固定官方工具、隔离输出、显式链对选择 |
| `kangti/metrics/replay.py` | 组合真实指标、缺失原因及协议 v2 provenance |
| `kangti/metrics/verify.py` | 对照公开分数、调用统一 Reward、保存验收报告 |
| `configs/calculators/` | 工具版本、参数和可信预测登记表 |
| `configs/verification/` | 参考分数来源、容差与预期缺失项 |
| `configs/runtimes/metric-reference.json` | 固定容器镜像及资源限制 |
| `configs/rewards/af3-reference-diagnostic-v1.json` | 专用诊断规则，provided_sample / not_performed |

生产 `germinal-af3-v1.json` 仍要求 AF3/best/single-relax；本次不改变该版本、不连接正式 antibody evaluator。诊断配置保留 15 项门槛只用于验证缺失处理，**这些门槛没有在 AURKA/TPX2 上校准**。Replay 会拒绝声称 best sample、已松弛或允许训练的配置。

候选只引用 evaluator 登记的 prediction_id。Agent 自报 scores、序列不符的结构、错误的目标、修饰或被改动的文件都不能作为可信观测。登记表和工具也带哈希；每次执行保存代码哈希、请求快照、原始工具输出和运行库版本。只对受信任登记表做重算，不声称已经实现任意新候选的外部预测服务。

## 运行与产物

在服务器 `/data/fenyiliu/kangti`：

```bash
python3 scripts/verify_reference_container.py
```

该入口复用已有镜像 `openclaw:260426_bio`，实际按不可变 ID `sha256:76622c3a075ed4ff0fe7751d80366e2462428539688ae767798f84bcff1a1111` 启动。以当前非 root UID 执行，网络关闭、项目只读、仅此次运行目录可写，CPU 即可完成，不分配 GPU，不下载模型。运行配置与超时独立存放。

已装 NumPy/Biopython 的环境可直接运行：

```bash
python -m kangti verify-reference --run-dir runs/<new-reference-run>
python -m unittest discover -s tests -v
```

框架自身仍仅依赖标准库。`pyproject.toml` 的 `metrics` 可选依赖供专用环境安装；本地验证使用 `shared/envs/metrics-local`。服务器复用现有镜像，不为每个任务重复安装。

每次容器运行生成 `runs/metric-reference-<timestamp>/`：

- `runtime-config.json`、`container-process/`：镜像和容器命令/退出状态；容器超时后清理。
- `result/request.json`、`verification-config.json`、`source-files.json`：输入、所有计算/判定参数快照和代码哈希。
- `result/raw-metrics/`：源文件的计算副本、ipSAE 原始表、逐残基文件和进程日志；源数据不被工具覆盖。
- `result/metrics.json`、`reward-report.json`、`verification-report.json`：观测、判定、公开分数对照。
- `result/events.jsonl`：追加事件；失败写 `failure.json`，重跑必须创建新目录。

## 保留的差异与缺口

1. 固定工具算得 LIS=0.6565，公开旧表是 0.6560；记录差异，LIS 不参与这 15 项门槛，也不宣称整张表完全复现。
2. 缺 summary 时官方工具可能输出 `ipTM_af=0`；公开参考表中的值为 0.870。两者均不作为本项目的原生 AF3 external_iptm，后者仍为不可用。
3. Rosetta 固定源码 commit `369e400415dd5c585f80dcf7b647147ee520e8ba` 的 RMSDMetric.hh 211/213/216 行显示默认 all-heavy、robust matching、superimpose=false。证据保存在 `verification/sources/rosetta/`。实际 PyRosetta 环境尚未确认，不能将源码审阅当作运行复现。
4. 服务器已查的系统/个人环境和生物工具镜像未找到 AF3、AF3 权重或 PyRosetta。后续接通它们需已有授权资源或按官方流程获取；本次没有换用另一个预测器套 AF3 门槛。

## 下一阶段交接

1. **结构预测负责人**：提供可用 AF3 环境/权重或完整可追溯原始预测包；锁定模型版本、种子、样本选择及 GPU 资源。
2. **结构指标负责人**：接通 PyRosetta；用同一批结构复现松弛、热点/CDR、界面、RMSD 的原始数值，逐项给出容差。
3. **数据与实验负责人**：确定真实抗体构建体/热点；整理独立实验正例和负例、避免将未测试样本当成负例；评估误判和漏判。
4. **Agent/调度负责人**：上述 Reward 验收后，再实现 Kimi K2.8 后端和真实两轮探索。模型别名与现有安装见 `kimi-backend.md`。
