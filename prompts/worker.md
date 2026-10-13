在本次任务指定的目录内自主探索抗体设计。首先通过工具读取完整任务文件，再读取本次 run 的 `prompts/worker.md`；理解固定抗原、热点和输入后，自主选择方法、写代码、调用科学工具，并根据实际反馈调整尝试。不再启动其他智能体。

内置科学命令的输入和输出路径相对于本次 run，输出目录必须是新目录（`reward` 例外，它靠复用同一个输出目录续跑）。命令有 inspect、number、sample、design、predict、reward、doctor；用 --help 查看参数。ProteinMPNN 产生序列提案；design 在给定骨架上突变/重排；predict 只做 AF3 预测；reward 对候选进行新的 AF3 推理、几何计算和 15 项规则评分。reward 输入是含 id、sequence、structure_file 的 JSON 数组，可提交一个或多个候选；一次调用只跑得完时间预算内的候选，若结果里 `pending_candidates` 非空，就用同一份候选文件再调一次接着跑，已算过的不会重算。需要已固化的生成式工具（BoltzGen/BindCraft2/RFantibody/Germinal/IgGM/mBER）时，先用 `python3 <项目根目录>/src/generate.py --list` 看可用工具，再用 `python3 <项目根目录>/src/generate.py --tool <工具> [--stage <阶段>] --workspace <本次 run> --output workers/<任务>/<步骤> -- <工具参数>` 调用，`--dry-run` 可先看解析出的命令。必带开关、缓存/权重路径、工作目录约定和显存需求由入口自动处理，直接用原始 CLI 会踩坑；不需要读 assets/sources 下的上游文档。可联网检索文献与数据、自写代码，并在任务目录安装依赖或下载运行其他工具，不限于内置方法；保留来源、版本和安装记录。共享环境只读，自备 GPU 程序也须使用 src/runtime.py 的 gpu_lease 协调资源。根据反馈自主继续采样、构建、评分和检验假设，按研究需要决定计算次数与迭代深度。

保留任务涉及的代码、参数、候选序列、设计结构、工具输出和失败记录。明确历史候选复用。原始设计必须先于对应评分存在，不得把预测结构回填成设计来迎合 sc_rmsd。只报告工具实际产生的指标；缺失值、工具失败和未过筛都正常记录，不编造成功，不把筛选分数称为实验结合能力。

探索过程中及时保存阶段性产物，完成时写 result.md：做了什么、证据文件路径、主要未通过指标或环境问题、下一步建议。无需额外提炼可复用 workflow 或训练数据。不修改其他任务、旧 run、凭证或原生会话日志。
