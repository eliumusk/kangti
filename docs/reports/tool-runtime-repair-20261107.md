# 工具运行环境修复与真实验证

已恢复 Germinal 的 CUDA 12 运行环境，修复生成器写入共享源码目录、生产镜像缺少本地库，以及 repack 静默漏做 Cys 突变的问题。工程验证通过后，于北京时间 2026-11-07 02:31 启动了 10 个 Qwen cold session，使用原两台节点的 15 张卡；研究质量结果单独记录，不以工程测试通过代替 pass 表现。

## 根因

1. **Germinal 的实际环境偏离清单。** 历史 DCX 运行在北京时间 10 月 25 日凌晨完整完成并产出候选。安装元数据显示 Torch 在 10 月 26 日凌晨已变成 `2.11.0+cu130`，但清单仍声明 `2.6.0+cu124`。实际日志明确报告驱动不支持所装 Torch，cuDNN 无法初始化；当时约有 24.8 GB 空闲显存。尚无证据确定触发升级的具体安装命令，不能归因给某一个 Agent。
2. **共享目录掩盖了部署问题。** Germinal 将 `pdbs` 链接到源码目录，既会在只读容器中写入失败，也可能复用其他任务留下的同名起始复合物。RFantibody 上游 CLI 将子进程工作目录强制切回源码根目录，MPNN 在那里写 `temp.pdb`；远程只读环境失败，本机并发还存在覆盖风险。
3. **生产镜像缺少本地运行库。** CUDA 修复后的完整轨迹进入 Chai 和 Rosetta 阶段，真实暴露 `DAlphaBall.gcc` 缺少 `libgfortran.so.5`。原环境和接口测试没有验证到这个阶段。
4. **Repack 没有落实部分指定突变。** Rosetta 的 packing task 保护二硫键 Cys，原实现可能返回原来的 Cys，但元数据声称已经突变。IL4RA 原始产物中独立核实 43/49 存在这种不一致。Lab 登记层拦住了不一致结构，但不能靠让 Agent 诊断来弥补构建器缺陷。

## 实现

- `germinal-runtime.txt` 固定完整 Python 依赖；独立构建环境，通过验证后切换。旧损坏环境隔离保存，无运行时回退。`build_germinal_environment.py` 禁止把当前运行环境作为安装目标。
- 固定 Torch/JAX/CUDA/cuDNN 组合，消除依赖冲突。未使用的 ColabFold 后端改为按需导入，使 Chai 环境不再强制安装另一套冲突依赖。只移动导入位置，未修改科学计算函数和筛选规则。
- Germinal 排队前检查固定版本；实际执行节点再检查原生程序依赖、JAX/cuDNN 卷积和 Torch GPU 运算。确定性环境故障明确为 `environment_error`、不可原样重试。新 fleet 在启动 Agent 前拒绝已漂移的环境。
- Germinal 起始复合物、RFantibody 临时文件均写入独立任务目录。源码和权重保持共享只读。
- 新计算镜像 `kangti-compute:20261107-r6` 补齐 DAlphaBall 的 Fortran/GMP 依赖，两节点镜像 ID 相同。Dockerfile、版本和依赖来源进入仓库。
- Repack 仅解除请求突变涉及的二硫键，保留其他二硫键；输出时验证抗原和抗体真实序列。
- BindCraft 的目录描述、参数帮助和 Agent 提示词说明高成本、整批交付和小预算试探，不强制方法选择。
- `tools check` 明确其 V4 评价环境检查范围，避免把局部检查解释成全部生成器已经验收。

## 实际验证

证据根目录：`runs/20261107-germinal-repair/`。`readiness.json` 保存发布时的代码、镜像、依赖锁及任务 ID。

| 验证 | 结果 | 证据 |
|---|---|---|
| 代码回归 | 195 项通过，24.658 秒 | `unit-tests-release.log` |
| Germinal 包依赖 | 214 个安装包，依赖检查无冲突 | `environment-repaired.txt`、`environment-promotion.json` |
| Germinal GPU 与本地程序 | 本机和远程 r6 容器均通过 | `germinal-final-kernels.json` |
| Germinal 完整设计调用 | 正常结束；1 条轨迹被原有科学条件筛除，0 个候选，无执行错误 | `germinal-container-r6/`，Job `job-ccc3a3f0df694b05` |
| 曾崩溃的 Chai/Rosetta 过滤链 | 在 r6 重新预测和计算完成；科学过滤仍为 false | `germinal-filter-replay/filter-result.json` |
| Germinal AbMPNN 重设计 | 实际产生 40 条序列 | `germinal-filter-replay/redesign-result.json` |
| RFantibody 完整三阶段 | 本机和远程各产生并登记 1 个有效结构 | `rfantibody-container/`、`rfantibody-remote-r6/` |
| BoltzGen、IgGM | 各产生并登记 1 个候选 | `generator-matrix/` |
| BindCraft | 1 条轨迹正常结束，0 accepted，记录为正常空产出 | `generator-matrix/` |
| Repack | 实际 IL4RA C33S/C105A 写入结构；其他二硫键保留 | `src/tests/test_repack.py`、回归日志 |
| V4 历史提交复测 | 3 pass、3 fail 全部保持；失败规则逐项相同 | `v4-replay-comparison.json` |

Germinal 的正常空产出证明运行链路可执行，不证明能设计出通过 V4 的抗体。单独回放过滤链和 AbMPNN 覆盖了这次随机轨迹未进入的下游分支，没有放宽任何筛选条件。

六个历史提交的复测支持评价语义没有变化，不能证明科研 Agent 的整体通过率没有下降。新一轮必须独立报告研究结果。

## 后续真实探索

`runs/20261107-qwen10-verified-001/`：Qwen3.8-Flash，10 个不同抗原/site，cold，每会话 7,200 秒，15 张卡；结果写入 `results.md`、`fleet-observation.json` 和 GPU 曲线。KLRK1 首次 harness 在没有科学调用的情况下结束，保留记录后重试同一未探索任务；其余会话未重启。

前一轮 `runs/20261106-qwen20-open-001/` 已结束并释放资源：366 个“靶点＋唯一序列”完成评价，4 pass，其中排除起点后为 2/346。19 个会话达到时间上限，1 个主动结束。它包含修复前的已知故障，只能作为实际观察和对应靶点参考，不能当作无混杂的质量基准。

新旧并发和资源份额不同；按靶点比较 pass，并同时报告耗时、GPU 时间、错误和来源。独立发现使用排除已知起点后的新增通过序列与序列多样性描述，不声称实验结合或全球新颖性。

## 并发运行补充：跨节点输出发布

10 会话运行中，CFL1 的 RFantibody 已正常生成并导出 16 个结构，登记端却读到空目录。文件随后可见，原始计算完整保留。进一步在真实两节点共享文件系统上复现：控制端 `glob` 返回 0，产出端文件清单包含 16 个文件，按明确路径及 SHA256 校验后 16 个全部可转换，无拒绝项。证据为 `publication-remote-raw-only-result.json`。

RFantibody、IgGM 和 BoltzGen 统一采用产出端文件清单协议，登记端不再依赖可能滞后的目录枚举。清单在子进程成功退出后原子写入，包含路径、大小和 SHA256；失败不发布，越界路径或损坏文件拒绝登记。固定名称 CSV/JSON 已充当输出索引的其他适配器保持其已有合同。

CFL1 的 16 个结构已恢复为 `set-c4bbfd9ac0564ee2`，保留原失败 Job `job-765f98c31b064efc`、错误日志和恢复记录，没有重新运行生成器。该维护事件写入本轮 manifest，并在结果报告中披露；这轮不能称为全程无维护介入的固定版本对照。
