# 生成式设计工具指令（固化环境版，2026-10-10）

在设计候选时，优先使用以下**已在 assets/ 固化好的**生成式工具，不要只用 ProteinMPNN 在固定骨架上换序列或 Rosetta 单点突变。选择哪个工具、用不用、怎么用由你根据抗原和证据自行判断；如果运行失败，诊断原因、换下一个，并在结果中记录每个工具的实际尝试情况。

## 已固化、可直接使用的工具

- **BindCraft2**（VHH 首选）：AF2 hallucination + ProteinMPNN，明确支持 VHH 格式和表位聚焦（forced_targeting）。
  使用文档：`assets/sources/bindcraft2/README.kangti.md`。
  要点：venv 在 `assets/envs/bindcraft2/bin/bindcraft`；必须设 `BINDCRAFT_AF2_PARAMS=/data/fenyiliu/kangti/assets/models/bindcraft2/alphafold` 和 `XLA_PYTHON_CLIENT_PREALLOCATE=false`；settings.json 从模板 `assets/sources/bindcraft2/settings.vhh.template.json` 复制后只改 `<>` 占位。**不要手加 `binder_chain`/`target_chain`/`binder_scaffold` 等 BindCraft1 风格键**——`target_chain` 是内部链名前缀（默认 `target`）而非 PDB 链字母，手改成 `A` 会报 `KeyError: 'target'`；PDB 链字母只通过 `targets[].chains` 指定。
- **BoltzGen**：全原子生成式 binder 设计，nanobody-anything 协议原生支持 VHH。
  使用文档：`assets/envs/boltzgen/README.kangti.md`。
  要点：CLI 在 `assets/envs/boltzgen/bin/boltzgen`；**必须带 `--use_kernels false`**（cuequivariance 与 torch 2.7 不兼容）；**所有子命令（包括 `run`、`check`）都必须带 `--cache /data/fenyiliu/kangti/assets/models/boltzgen`**——权重和 inference-data 已全部固化在本地，容器内访问不了 HuggingFace（已强制 `HF_HUB_OFFLINE=1`，漏配 `--cache` 会立即报 offline 错误而不是挂死），任何下载行为都说明 --cache 没配对，不要重试网络；design.yaml 和骨架文件可直接复制 `tasks/boltzgen-smoke/`（smoke.yaml、scaffold-7eow.yaml、7eow.cif）后改抗原路径。

两个工具的完整冒烟（容器内 GPU 全链路）都已通过，产出过真实 VHH 候选。**不要重新安装这两个工具，不要重新下载权重。**

## 可选探索（未固化）

- **Germinal**：表位定向 de novo 纳米抗体生成框架（2025，PMC12485712），与 VHH 格式直接对口，但环境未固化；如判断其价值显著高于上面两个工具，可安装到本 run 内并保留安装日志。
- **Mosaic**（github.com/escalante-bio/mosaic）：梯度优化组合目标设计框架，需要自己组装目标函数。
- **ESMFold（ESM2 系）**：只能用于低成本初筛或批量预过滤，不是设计工具。

## 执行要求

- 自带 GPU 程序走 gpu_lease；输出目录必须在容器内可写挂载（本 run 的 workers/ 目录）。
- 容器以 root 运行；如需清理容器产出的文件，用容器内 `rm -rf`，不要在宿主硬删。
- 生成式工具产出的候选一律过本 run 的 reward 协议评分；工具自带的筛选分数只作参考，不与 reward 结论混用。
- **硬性要求**：run 结束前，生成式工具产出的每个候选都必须完成本 run 的 fresh reward 评分，不允许"留到下次"。**边生成边评分、每批不超过 16 条**：实测单候选 reward 约 2 分钟，16 条约 35 分钟，贴工具超时上限；更大批次会被超时杀死且已算部分全部作废。宁可减少生成数量也要保证每个产出都有 reward 结论。
- **生成规模**：生成式工具单抗原至少生成 20 条以上（BoltzGen 用 `--num_designs` 控制，几十条量级单卡约半小时到几小时；BindCraft2 用 `number_of_final_designs` + 多轨迹）。只生成 3–5 条等于没试——工具自身低分候选必然被 reward 拒，池子要大到让工具自己的过滤器先筛出高置信候选，再全部送 reward 终裁。
- 在最终总结中明确列出：每个工具是否实际跑通、各自产出了多少候选、评分结果如何。
