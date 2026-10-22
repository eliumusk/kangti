# ARC N-lobe VHH：IgGM + RFantibody 生成式扩量（第 1 轮）结果

固定输入未改：抗原 A 链 67 aa、热点 A13/A16/A35、CDR B26–33/B51–58/B97–115、CDR3 B97–115；
reward 协议 `germinal-af3-live-pdl1-v1`（15 项）。**模型评分只是结构筛选证据，不是实验结合证据。**
本文件区分三块：①IgGM（生成式，主角）②RFantibody（生成式，有界）③**非生成式兜底 lane（任务文件授权，单独统计，不与生成式混算）**。

## 0. 环境诊断（影响本 lane 的关键事实）

- **IgGM 入口损坏且不可修**：`src/generate.py --tool iggm` 在 `tool_registry.entry()` 处抛
  `FileNotFoundError: Installed entry missing`。原因是 `assets/envs/iggm/bin/python` 是指向
  `/home/fenyi/.local/share/uv/python/cpython-3.10-.../python3.10` 的**悬空软链**（该路径在本容器不存在，`/home` 只读），
  而 `assets/` 整体只读挂载（`touch` 报 Read-only file system），无法修复软链。
- 变通（已记录为环境绕行，非改共享资产）：`workers/gen-iggm-rfab/run_iggm.py` 复刻入口契约
  （`gpu_lease` 租卡、workspace cwd 使 `./checkpoints` 软链生效、HF/offline 环境、`PYTHONPATH` 指向 iggm site-packages），
  用 rfantibody 环境自带的 CPython 3.10（`assets/envs/rfantibody/_python310/bin/python3.10`）运行**未改动的**
  `assets/sources/iggm/design.py`。weights `assets/models/iggm/checkpoints/*`（torch 2.0.1+cu118）加载正常。
- IgGM 运行目录的 `checkpoints` 软链由我建在 run 根（`./checkpoints -> assets/models/iggm/checkpoints`）。
- **RFantibody 入口可用但上游脚本写只读源树**：`proteinmpnn`/`rf2` 的 CLI 用
  `subprocess.run(cmd, cwd=PROJECT_ROOT)`，其内部脚本会向 cwd 写 `temp.pdb`；PROJECT_ROOT=`assets/sources/rfantibody`
  只读，故全部 pose 立即失败（`OSError: Read-only file system: 'temp.pdb'`，首轮 12 个 pose 全灭）。
  变通：设 `RFANTIBODY_ROOT=workers/gen-iggm-rfab/rfab/projroot`（可写目录，内 symlink `scripts/`、`src/`、`test/`），
  子进程 cwd 变为可写，proteinmpnn 随即成功。
- gpu_lease/flock 在本容器可用（早期历史 run 记录的 NFS local_lock 问题此处未复现）。
- **容器内存上限 32 GB 且长期 OOM**：`/sys/fs/cgroup/memory.max=32G`，`memory.events.oom_kill` 持续增长；
  兄弟 run 并发时 AF3（JAX）被 OOM-killer 杀（AF3 `returncode -9`）。这是本 lane 多个候选
  “AF3 failed … -9”的原因，已如实保留为 error（incomplete，不是失败、更不是通过）。
- 宿主 CPU 4 核被同批多个 run 严重超订（loadavg 70–130），PyRosetta FastRelax/几何步骤被拖到每候选 2–4 分钟，
  严重压缩了 reward 吞吐。
- **GPU 租约紧张（收尾期）**：本 run 的 host 为 `GPU-node005-2404`，其 8 个 `assets/locks/gpu-GPU-node005-2404-*.lock`
  在收尾期被兄弟 lane 的 AF3 任务长期占满；新 reward 调用需要排队等槽位（`reward-fallback-03` 13:45 起排队，
  13:47 拿到释放的槽位后开跑）。独占排队会显著延长起跑延迟，是收尾期 reward 吞吐的主要不确定因素。

## 1. IgGM（生成式主角）—— 0 通过

按主会话反馈 01，已把 IgGM **约束到实验姿态**（只用 `inverse_design` / CDR 重设计，框架固定、`targets/arc-nl/seed-complex.pdb`
（8QF4 种子复合物）为结构输入、`--epitope 13 16 35`），并加大采样量。生成（全部 `design.py`，warm 后 ~6–18 s/样本）：
- `iggm-design-01/`：`--run_task design`，X=全 CDR（35 位），`num_samples 4`，T=1.0 → 4 个设计（PDB+fasta）。
- `iggm-design-02/`：同上 `num_samples 24` → 24 个设计。
- `iggm-inv-01/`：`--run_task inverse_design`，`num_samples 24` → 24 条序列（该任务只写 fasta）。
- `iggm-cdr12-01/`：X=CDR1+2（26–33/51–58，保留种子 CDR3），`num_samples 12` → 12 个设计。
- 合计 52 条唯一 IgGM binder 序列（12–25 处相对种子突变）；IgGM 的 CDR3 变化极激进（常 16/19 位）。

送评（两条模式，均把 IgGM 序列锚定到实验姿态，或直接用 IgGM 自有姿态）：
- **Mode A “IgGM 序列 repack 回种子晶体骨架”**（`tools.py design`，PyRosetta mutate+6 Å repack）：
  `reward-cal-01` **4/4 完成，0 通过**。证据 `reward-cal-01/{metrics.json,reward-report.json}`、`repack2-design_CDRall_*/`。
  - `iggm-repack-design_CDRall_0` sc_rmsd 44.62、pDockQ2 0.0109、ipTM 0.15、ipSAE 0；
    CDRall_1 31.46/0.0166/0.25/0.0103；CDRall_2 24.68；CDRall_3 43.81。
- **Mode B “IgGM 自有生成姿态”**（IgGM 只输出主链 N/CA/C；用 `fit_sidechains.py`（PyRosetta pose_from_pdb + 全残基 repack）
  补全为全原子，保持 IgGM 主链姿态）：
  `reward-ownpose-01` 4/4：**3 完成、1 incomplete（AF3 OOM），0 通过**。`iggm-ownpose-d01-s0` sc_rmsd 44.88、ipTM 0.15；
  s1 30.46；s2 24.88。证据 `iggm-ownpose/`、`fitted-d01-s*.pdb`、`fit_sidechains.py`。
- 追加的全 CDR IgGM repack 批（`reward-iggmfc-01`，5 条，`iggm-fullcdr-candidates.json`）与 CDR1+2-only
  批（`reward-iggmc12-01`，6 条，`iggm-cdr12-candidates.json`）：首条即 AF3 OOM（incomplete），
  为给兜底 lane 让出被 CPU/内存挤占的资源，在记录后终止，剩余候选**未评分**（`pending`；未评分≠失败≠通过）。证据同目录 metrics.json。

**IgGM 结论**：本协议下 IgGM 无任何候选通过；两种模式 sc_rmsd 24–45 Å、ipTM ≤0.25、ipSAE ~0。
已按批量反馈锚定到实验姿态后仍系统性崩溃，故**停止续跑 IgGM**（不反复烧 GPU）。

## 2. RFantibody（生成式，有界尝试）—— 0 通过、1 近通过

三段链（入口 `src/generate.py --tool rfantibody --stage ...`，cwd=step 目录，故所有路径用绝对）：
- `rfab/step1-rfdiffusion`：`rfdiffusion -t rfab/antigen-A.pdb -f h-NbBCII10.pdb -q rfab/1_rfdiffusion.qv -n 12 -l "H1:7,H2:6,H3:5-13" -h "A13,A16,A35" --no-trajectory` → 12 个 de novo 骨架。
- `rfab/step2c-proteinmpnn`：`-q 1_rfdiffusion.qv --output-quiver 2_proteinmpnn.qv -n 4 -t 0.2 -l "H1,H2,H3"` → 48 条序列（12×4）。
- `rfab/step3b-rf2`：`-q 2_proteinmpnn.qv --output-quiver 3_rf2.qv -r 10 --hotspot-show-prop 0.0` → `3_rf2.qv`、`3_rf2.sc`（27 条打分）。
- `rfab/step5-extract`：`qvextract ... -o rfab/final_pdbs/` → 31 个复折 PDB（H=binder、T=antigen）。
- 注意：RFDiffusion 目标是 ARC A 链 + **无关骨架 NbBCII10**，属 de novo 姿态，预期通过率低。

送评（`rfab-candidates2.json`，8 条，转换时把 T→A、H→B 并把残基号重编号为 1..N）：
- `reward-rfab-02`：3 完成、1 AF3 OOM(incomplete)、4 未评分（为让资源给兜底 lane 记录后未续跑）。
  - `rfab_samples_design_0_dldesign_0_best` sc_rmsd **5.90**（唯一过 sc_rmsd 门槛的候选），但 pDockQ2 0.013、
    ipTM 0.18、ipSAE 0 → 属**近通过**；其余规则如 interface_hbonds 6、interface_hydrophobicity 53.9 通过。
  - `rfab_samples_design_4_dldesign_1_best` sc_rmsd 13.29、ipTM 0.20。
- 首次尝试 `reward-rfab-01` 因转换残基号非连续被 validator 拒绝（`Pilot PDB must have consecutive local numbering`），
  已修复并重跑（`rfab/candidates2/`）。

**RFantibody 结论**：de novo 路线仅得 1 条近通过（sc_rmsd 过门，界面置信度全灭）；未继续烧 RFdiffusion。
主会话建议的“用 RFantibody proteinmpnn 直接在种子 H11 骨架上设计序列”因 reward 吞吐被占满而未执行（见下一步）。

## 3. 非生成式兜底 lane（任务文件授权，单独统计，不与生成式结果混算）

- 方法：内置 `tools.py sample`（ProteinMPNN v_48_020，种子 A/B 复合物，**全 CDR** 26-33,51-58,97-115）
  → 内置 `tools.py design`（PyRosetta 在种子晶体骨架上 repack 成完整 A/B）→ `reward`。
  为对抗 CPU 超订，repack 用 `batch_repack.py`（同一 PyRosetta 方法，一次加载跑整批）。
- 采样：`fallback-sample`（count 20，T=0.25，seed 20260929）；`fallback-sample-2`（count 24，T=0.3，seed 20261013）。
  采样序列见两份 `native/seqs/backbone.fa`；repack 见 `fallback-designs/`、`fallback2-designs/`。
- 送评：
  - `reward-fallback-01`（16 条，`fallback-batchA.json`）：**官方 reward-report.json：提交 16、完成评分 15、全门 15/15 通过 13**
    （`complete_batch=false`）。1 条 incomplete（fb-00，AF3 OOM），2 条 fail（fb-02、fb-08）。
  - `reward-fallback-02`（16 条，`fallback2-batchA.json`）：**官方 reward-report.json：提交 16、完成评分 16、全门 15/15 通过 12**
    （`complete_batch=true`）。4 条 fail（fb2-02、fb2-03、fb2-05、fb2-11）。
  - `reward-fallback-03`（8 条，`fallback2-batchB.json`）：**官方 reward-report.json：提交 8、完成评分 8、全门 15/15 通过 6**
    （`complete_batch=true`；13:45 提交、排队至 13:47 拿到 GPU 槽位后开跑、14:08 跑完）。2 条 fail（fb2-17、fb2-21）。
  - `reward-fallback-04`（4 条，`fallback-batchB.json`，sample-1 剩余）：未启动（收尾期不再发起新 reward，记为未评分）。
- 通过候选（15/15）实测（`reward-fallback-01` 全部为 AF3-seed 20260929 的新推理；节选 + 依据 `dump_metrics.py`）：
  - `fallback-fb-12` sc_rmsd 2.77、pDockQ2 0.827、ipTM 0.91、pTM 0.91、ipSAE 0.801、hbonds 12、interface_hydrophobicity 52.17（最佳）。
  - `fallback-fb-14` 2.64 / 0.810 / 0.90 / 0.765 / hbonds 20；`fallback-fb-09` 1.81 / 0.803 / 0.91 / 0.759；
    `fallback-fb-06` 1.49 / 0.773 / 0.90 / 0.731；`fallback-fb-01` 1.74 / 0.771 / 0.89 / 0.719；
    `fallback-fb-04` 2.36 / 0.768；`fallback-fb-03` 2.48 / 0.784；`fallback-fb-07` 2.74 / 0.785。
  - 未过：`fallback-fb-02`（sc_rmsd 6.99、ipSAE 0.416、interface_hydrophobicity 42.9）、
    `fallback-fb-08`（sc_rmsd 26.14、pDockQ2 0.017、ipTM 0.19、ipSAE 0）——CDR3 姿态崩溃，与历史一致。
- `reward-fallback-02` 通过示例（AF3-seed 20260929 新推理）：`fallback-fb2-06` sc_rmsd 1.63、pDockQ2 0.747、ipTM 0.89、
  ipSAE 0.716、hbonds 14；`fallback-fb2-10` 2.10/0.803/0.90/0.750；`fallback-fb2-07` 2.02/0.775/0.91/0.757；
  `fallback-fb2-12` 1.97/0.783/0.90/0.732。未过：`fb2-11` 仅 interface_hydrophobicity 略低；
  `fb2-02/03/05` CDR3 姿态崩溃（sc_rmsd 20–37 Å、界面置信度全灭）。
- `reward-fallback-03` 通过示例：`fallback-fb2-18` sc_rmsd 2.06、pDockQ2 0.806、ipTM 0.90、ipSAE 0.733、hbonds 14；
  `fallback-fb2-23` 2.62/0.789/0.89/0.755；`fallback-fb2-20` 2.42/0.777/0.91/0.752；`fallback-fb2-16` 2.20/0.775/0.89/0.744。
  未过：`fb2-17`（sc_rmsd 与 ipSAE）、`fb2-21`（姿态崩溃，sc_rmsd 与界面置信度全灭）。
- 证据：`reward-fallback-01/`、`reward-fallback-02/`、`fallback-*/`、`fallback*-designs/`、`batch_repack*.log`、
  `dump_metrics.py`、`eval_gates.py`（只读的 15 门自查；官方判定以 reward 的 reward-report.json 为准）。
  送评用的 A/B PDB 在 `fallback-cand/`（sample-1）与 `fallback2-cand/`（sample-2）；repack 中间目录早期因路径 bug
  落在 run 根，已统一移入 `workers/gen-iggm-rfab/_runroot_moved/repack-fb-*`（候选文件引用的是 `fallback*-cand/`，未受影响）。

## 4. 送评/通过汇总

| lane | 生成数 | 送评 | 完成评分 | 全门 15/15 | 近通过 | 备注 |
|---|---|---|---|---|---|---|
| IgGM（生成式，序列 repack 种子骨架） | 52 唯一序列 | 4 | 4 | 0 | 0 | sc_rmsd 24–45 |
| IgGM（生成式，自有姿态） | 4 | 4 | 3 | 0 | 1 incomplete | sc_rmsd 24–45 |
| RFantibody（生成式，de novo） | 12 骨架/48 序列/31 PDB | 8 | 3 | 0 | 1 | sc_rmsd 5.90 过门，界面全灭 |
| **兜底 lane（非生成式）** | 44 序列 | 40(16+16+8) | 39(15+16+8) | **31(13+12+6)** | — | 单独统计；batch01 1 条 OOM 未完成；4 条未送评 |

（“未评分 ≠ 失败也 ≠ 通过”；OOM 保留为 incomplete/error，重复 ID 不再重算；生成式与非生成式分开统计。）

## 5. 下一步建议

1. 兜底 lane 已证明“全 CDR + 种子晶体姿态 + repack”是本靶点唯一高产模式，可继续加采样规模
   （T 0.25–0.3、不同 seed）以扩大通过池；成本主要在 reward，不是生成。本 lane 另有 4 条已 repack 好的候选
   （`fallback-batchB.json`）因收尾期不再发起新 reward 而未评分，下一轮可直接续跑。
2. IgGM：本协议下其 CDR3 分布与 AF3 姿态不可复现；若再用，需换约束（如只设计 CDR1/2 且保留能过门的 CDR3
   母本，或对 IgGM 姿态做冲突消除后二次 relax），但收益存疑。
3. RFantibody：可试“把 8QF4 种子复合物做成 quiver，用其 proteinmpnn（种子骨架）设计 CDR”，跳过 RFdiffusion 的
   de novo 姿态；这仍属固化生成式工具且直接锚定实验姿态。未在本轮执行。
4. 把已通过的兜底候选做表达/热稳定与 ARC N-lobe SPR/BLI/ITC，并用 A13/A16/A35 与 CDR 突变验证接触；
   继续计算时换独立 AF3 seed 复核。
5. 环境：修复 `assets/envs/iggm/bin/python` 悬空软链（或重建 iggm venv）；给 RFantibody 的 CLI 打补丁使
   其 temp 文件写工作目录而非只读源树；给容器内存/CPU 限流（同批多 run 并发导致 OOM 与 4 核超订）。
6. 调度：本 run 的 host 只有 8 个 GPU 租约，多个 lane 收尾并发时会把锁占满；后续应给每 lane 设定租约配额，
   或在收尾期主动让出锁，避免 reward 批在最后 40 分钟内无法起跑。
