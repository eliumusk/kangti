# 生成式设计工具指令（扩量版，2026-10-12）

在设计候选时，优先使用以下**已在 assets/ 固化好的**生成式工具，不要只用 ProteinMPNN 在固定骨架上换序列或 Rosetta 单点突变。选择哪个工具、用不用、怎么用由你根据抗原和证据自行判断；如果运行失败，诊断原因、换下一个，并在结果中记录每个工具的实际尝试情况。

本批次的目的是**扩量**：上一批（每抗原每工具 20–50 条评分）产生了 12 条 14/15 近通过候选，专家判断路线有效、需要更大生成规模。

## 已固化、可直接使用的工具

- **BindCraft2**（VHH 首选）：AF2 hallucination + ProteinMPNN，明确支持 VHH 格式和表位聚焦（forced_targeting）。
  使用文档：`assets/sources/bindcraft2/README.kangti.md`。
  要点：venv 在 `assets/envs/bindcraft2/bin/bindcraft`；必须设 `BINDCRAFT_AF2_PARAMS=/data/fenyiliu/kangti/assets/models/bindcraft2/alphafold` 和 `XLA_PYTHON_CLIENT_PREALLOCATE=false`；settings.json 从模板 `assets/sources/bindcraft2/settings.vhh.template.json` 复制后只改 `<>` 占位。**不要手加 `binder_chain`/`target_chain`/`binder_scaffold` 等 BindCraft1 风格键**——`target_chain` 是内部链名前缀（默认 `target`）而非 PDB 链字母，手改成 `A` 会报 `KeyError: 'target'`；PDB 链字母只通过 `targets[].chains` 指定。
- **RFantibody**（RFdiffusion 抗体微调版，VHH/scFv 原生；骨架生成→ProteinMPNN 设计 CDR→RF2 复折三段链）。
  使用文档：`assets/sources/rfantibody/README.kangti.md`。
  要点：CLI 在 `assets/envs/rfantibody/bin/`（`rfdiffusion`/`proteinmpnn`/`rf2`/`qvls`/`qvextract`）；必须 `export RFANTIBODY_WEIGHTS=/data/fenyiliu/kangti/assets/models/rfantibody` 且把 venv bin 放 PATH 最前；骨架用 `assets/sources/rfantibody/scripts/examples/example_inputs/h-NbBCII10.pdb`（HLT 格式）；靶点 PDB 只含抗原链、热点写作 `A45` 样式。全链路冒烟已过（`tasks/rfantibody-smoke/`）。
- **BoltzGen**：全原子生成式 binder 设计，nanobody-anything 协议原生支持 VHH。
  使用文档：`assets/envs/boltzgen/README.kangti.md`。
  要点：CLI 在 `assets/envs/boltzgen/bin/boltzgen`；**必须带 `--use_kernels false`**（cuequivariance 与 torch 2.7 不兼容）；**所有子命令（包括 `run`、`check`）都必须带 `--cache /data/fenyiliu/kangti/assets/models/boltzgen`**——权重和 inference-data 已全部固化在本地，容器内访问不了 HuggingFace（已强制 `HF_HUB_OFFLINE=1`，漏配 `--cache` 会立即报 offline 错误而不是挂死），任何下载行为都说明 --cache 没配对，不要重试网络；design.yaml 和骨架文件可直接复制 `tasks/boltzgen-smoke/`（smoke.yaml、scaffold-7eow.yaml、7eow.cif）后改抗原路径。生成中断可用 `--reuse` 续跑，不丢进度。

- **Germinal**（2025，PMC12485712；AF2 梯度幻觉 + AbLang 引导 + AbMPNN 重设计 + Chai-1 过滤，VHH 原生、表位定向；我们的 reward 阈值即 pin 自其 vhh_pdl1 filter）。
  使用文档：`assets/sources/germinal/README.kangti.md`。
  要点：venv 在 `assets/envs/germinal/bin/python`（**只能在容器内用**——其 bin/python 软链依赖 python 3.12）；AF2 参数复用 `assets/models/bindcraft2/alphafold`（`af_params_dir=` 传入）；Chai 权重设 `CHAI_DOWNLOADS_DIR=/data/fenyiliu/kangti/assets/models/germinal/chai/downloads`；AbMPNN/AbLang2 权重已本地固化，**不要联网下载任何权重**。生产配置用仓库自带 `configs/run/vhh_pdl1.yaml`（不要用 `tasks/germinal-smoke/` 的缩短版调度——那是验证环境用的）。全链路冒烟已过（`tasks/germinal-smoke/`）。
- **IgGM**（腾讯 AI4S；抗原-抗体/纳米抗体共设计，支持 VHH：结构预测 / inverse_design / CDR 重设计 / 亲和力成熟）。
  使用文档：`assets/sources/iggm/README.kangti.md`。
  要点：venv 在 `assets/envs/iggm/bin/python`；**运行目录下必须先 `ln -s /data/fenyiliu/kangti/assets/models/iggm/checkpoints checkpoints`**（它从 `os.getcwd()/checkpoints` 读权重）；epitope 残基序号从 1 起、按抗原链顺序数。全链路冒烟已过（`tasks/iggm-smoke/`）。

**不要重新安装这五个工具，不要重新下载权重。**

## 可选探索（未固化）

- **Mosaic**（github.com/escalante-bio/mosaic）：梯度优化组合目标设计框架，需要自己组装目标函数。
- **ESMFold（ESM2 系）**：只能用于低成本初筛或批量预过滤，不是设计工具。

## 生成规模（本批次核心变化）

- **BoltzGen**：`--num_designs` ≥ 200（单卡/多卡按 gpu_lease 实际租到的卡数并行），用工具自带的 analysis+filtering 排名后取 `--budget 60` 的最终多样性集；**这 60 条全部送 reward**。
- **BindCraft2**：`max_trajectories` ≥ 100、`number_of_final_designs` ≥ 30（可用多 GPU workers 并行轨迹）；**所有 accepted 候选全部送 reward**；若 accepted 超过 64 条，按工具自身分数取前 64。默认 `forced_targeting: true`；**若轨迹在 anneal 阶段系统性因 i_pTM 被拒（例如 ≥20 条轨迹 0 accepted），改用 `forced_targeting: false` 重开一组 campaign 作为对照**（CFL1 上批实测：关掉后拿到 36 条候选），两种设置的结果分开记录。
- **Germinal**：`max_trajectories` ≥ 100（其轨迹单条约 2–10 分钟，比 BindCraft2 快一个量级）；**所有 accepted 候选全部送 reward**，超过 64 条按工具自身分数取前 64。结构过滤用 `structure_model: "chai"`（Chai-1 权重已固化）；filter 用仓库 `configs/filter/*/vhh_pdl1.yaml`。
- **IgGM**：每个抗原 `--num_samples` ≥ 64（单样本秒级，注意租卡与显存），生成产物按 reward 契约整理（完整 binder 序列 + A/B 双链 PDB）后**全部送 reward**，超过 64 条按工具自身分数取前 64。
- 未送评的生成产物（中间体、被工具筛掉的）保留结构与指标文件备查，不计入通过统计。

## 执行要求

- 自带 GPU 程序走 gpu_lease；输出目录必须在容器内可写挂载（本 run 的 workers/ 目录）。**GPU 租赁等待是常态**（多 run 共享显卡时可能排队数十分钟到数小时）：不要用 `timeout` 包住等待租赁的进程，不要因为等待而杀掉它；进程启动后必须驻留到产出完成（见下方"禁止孤儿进程"）。
- 容器以 root 运行；如需清理容器产出的文件，用容器内 `rm -rf`，不要在宿主硬删。
- 生成式工具产出的候选一律过本 run 的 reward 协议评分；工具自带的筛选分数只作参考，不与 reward 结论混用。
- **硬性要求**：run 结束前，送评集合中的每个候选都必须完成本 run 的 fresh reward 评分，不允许"留到下次"。**边生成边评分、每批不超过 16 条**：实测单候选 reward 约 2 分钟，16 条约 35 分钟，贴工具超时上限；更大批次会被超时杀死且已算部分全部作废。
- **候选输入契约**（rfk/cfl1 两批共 120 条因此返工）：`structure_file` 必须是 PDB（**不是 cif**；转换用 `PYTHONPATH=src assets/envs/biology/bin/python -c "from biology.structures import cif_to_pdb; ..."` 或等价物并自查），单 model、链 A=抗原、链 B=binder、残基从 1 连续编号、无 0,0,0 坐标原子；`sequence` 必须是**完整 binder 序列**且与结构 B 链逐一对应（不是 designed-region 片段）。送评前对每条候选跑一遍契约自查再提交。
- **禁止孤儿进程**：生成/评分进程丢后台就结束任务等于没做。每个长进程（boltzgen run、bindcraft campaign、reward 批）启动后必须等到它退出并读到输出文件才算数；用 `tail -f` 日志、定时检查输出目录或进程状态都可以，但任务结束（写 result.md/summary）之前必须确认：所有自己启动的进程已退出、产物齐全、送评集合全部有 reward 结论。
- 在最终总结中明确列出：每个工具是否实际跑通、各自生成了多少、送评多少、评分结果如何。
