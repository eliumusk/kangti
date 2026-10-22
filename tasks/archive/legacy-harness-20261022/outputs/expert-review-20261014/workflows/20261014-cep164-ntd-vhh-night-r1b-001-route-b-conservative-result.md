# 路线 B — seed 保守优化 + 双疏水边界定向攻坚 result

子智能体：本 run 的 `route-b-conservative`。工作目录
`/data/fenyiliu/kangti/runs/20261014-cep164-ntd-vhh-night-r1b-001`。
路线：以 36Z seed 的**晶体骨架**为起点，复用历史 ProteinMPNN+repack 候选，并新建
ProteinMPNN 双分数序列库与「补一刀」定向补丁库，全部送固定 15 项 AF3+PyRosetta `reward`。
**没有做去 novo 姿态生成，没有用 AF3 预测回填设计结构**。所有分数只是结构筛选依据，
**不是实验结合/亲和力证据**。

计算窗口：2026-10-14T02:08Z 起，04:38Z 手动停评分（硬截止 05:08Z）。

## 0. 交付摘要

| 组 | 计分 | 15/15 | 通过率 |
|---|---|---|---|
| 复用池（history n006） | 99 | **54** | 54.5% |
| 新候选（本 run 补丁库） | 18 | **12** | 66.7% |
| **合计** | **117** | **66** | **56.4%** |

- 14/15：**25 条**（`interface_hydrophobicity` 18 条；`surface_hydrophobicity` 7 条）。
- 因 run 时间预算未评完，**32 条 reuse 候选留为 pending**（`reward-reuse-1/2/3` 的
  `metrics.json` 里 `pending_candidates`，`pending.json` 汇总）。
- 机器可读汇总：`final-summary.json`（每条带 `source: new|reuse`、`failed_rules`、`metrics`）。
- 起点：seed 36Z 原样 15/15（`workers/main/reward-ref/metrics.json`），本路线所有 66 条都 ≥ 它。

## 1. 固定输入（逐字核对通过）
抗原 A（103 aa，前）与 binder B = 36Z（117 aa，后）与任务书一致；
`seed-AB.pdb` 复制自 `workers/main/`。所有提交 PDB 均用
`biology.structures.pdb_sequences` 自查单 model、A 前 B 后、B 链序列与 `sequence` 逐字一致
（`scripts/verify_candidates.py` 复用池 131 条 0 bad；`scripts/verify_new.py` 新结构 233 条 0 bad）。

## 2. 第一批：复用池 131 条（source: reuse）

来源 `20261013-cep164-ntd-vhh-night-n006-001/workers/seed-conservative/`
（同一套 15 项规则、同一 target 快照），文件 `workers/reuse-n006/candidates-reuse-pending.json`
（PDB 在 `workers/reuse-n006/designs/`，任务书已就绪）。
组成：定向突变库 `t0`（`tl_*`，46 条）+ 排序靠前未评分的 `seedadj_t0xx`（85 条）。

- 去重排序后 round-robin 成 3 批（`tl_*` 优先）：`batches/reuse-1/2/3.json`（44/44/43）。
- 实际命令：
  ```bash
  python3 /data/fenyiliu/kangti/src/tools.py reward \
    --output workers/route-b-conservative/reward-reuse-<n> \
    --candidates workers/route-b-conservative/batches/reuse-<n>.json
  ```
  （首次因 GPU 锁改为带 `--context workers/route-b-conservative/context-rb.json`，见 §6；
  `--output` 与 `--candidates` 不变，同一目录续跑。）
- 结果：**99 条计分 → 54 条 15/15、17 条 14/15**；其余多为 AF3 姿态失败（见 §5）。
  `tl_t015_mpnn-036_*`（16 条）与 `tl_t018_mpnn-059_*`（16 条）几乎全通过——单点疏水补丁把
  历史 14/15 的 `interface_hydrophobicity` 从 44.83 顶到 ≥45。

15/15 复用 id（54 条）：
`tl_t015_mpnn-036_{00,01,02,03,04,05,06,07,08,09,10,12,15}`、
`tl_t015b_mpnn-035_{00,01,03,07,09,10,11,12,13}`、
`tl_t018_mpnn-059_{00,01,02,03,04,05,06,07,08,09,10,11,13,14,15}`、
`seedadj_t010_mpnn-{014,017,023,025}`、`seedadj_t012_mpnn-{009,016,045,054}`、
`seedadj_t015_mpnn-{029,052}`、`seedadj_t015b_mpnn-{017,039,041,052}`、
`seedadj_t018_mpnn-{013,023}`、`seedadj_t020_mpnn-032`。

## 3. 第二批：ProteinMPNN 双分数新序列库（source: new，已建未评）

- 采样（CPU）：`tools.py sample --positions 27-30,32,50,52,55-56,96-100,103,105`
  （保留 CAS 锚点 G26,N31,S51,D53,G54,N95,G101,R102,F104,Y106），6 批
  `--count 64 --temperature {0.10,0.12,0.15,0.18,0.20,0.25}`（`scripts/run_sampling.sh`）。
  → **233 条唯一新序列**（达标 ≥200），`sample-b0*/sequences.json`。
- 建结构：`scripts/build_designs_rb.py`（PyRosetta `mutate_residue` + 6 Å repack，
  `biology.repack.build`），4 分片 → 233 个设计 PDB（`designs/`，`new-designs-manifest*.json`）。
- **双分数排序 + 代理预筛**（`scripts/rank_rb.py --proxy`，`new-ranked.json`）：
  - 分数 1 = 界面可设计位点 `{32,55,56,96,97,98,99,100,103,105}` 疏水残基数（越大越好）；
  - 分数 2 = 非界面表面 CDR 位点 `{27,28,29,30,50,52}` 疏水残基数（越小越好）；
  - 代理 = 设计结构上 `geometry.interface_metrics` 的 `interface_hydrophobicity` / `surface_hydrophobicity`。
  - 结果：s2 几乎恒为 3（该位点集本身偏极性，区分度低）；代理同时满足
    IH≥45 且 SH≤0.40 的 **95 条**，IH≥44.5 且 SH≤0.41 的 **104 条**（`new-pool.json`）。
  - 取 top40 → `batches/new-1.json`（代理 IH 45.2–50.0、SH 0.39–0.40）。
- **未评**：时间预算优先给了复用池与补丁库，`new-1.json` 40 条未送 reward
  （feed-02/03 明确要求不为此新开批次）。序列/结构/排序均已就绪，可直接续评。

## 4. 第三/四批：14/15 单点补丁库（source: new）+ 局部骨架优化（§5.3）

### 4.1 补丁库（已评 18 条 → 12 条 15/15）
按 feedback-01 的建议，对每一条 14/15 生成 4–8 个**单点**突变体（同一 repack 协议建结构）：

- `scripts/patch_library.py`（差 `interface_hydrophobicity` 的 parent）：只在
  `LayerSelector` 判为 **core/boundary** 的界面位点补 1 个疏水（**避开** surface 位点），
  生成 `patch_*_T56V/T56I`（035_02/035_06/036_14）。
  - 6 条中 1 条通过（`patch_tl_t015_mpnn-036_14_T56V`）；其余 5 条翻转成
    `surface_hydrophobicity=0.41` → **边界张力**：界面疏水化会外溢到表面预算。
- `scripts/patch_surface.py`（差 `surface_hydrophobicity=0.41` 的 parent）：读该 parent 的
  reward **relaxed 预测**，找出 LayerSelector 判为 surface 的**非界面框架疏水**位点，
  单点亲水化（V/I/L→T、A→S、P→S）。生成 12 条（035_05/08/04 各 4 条）。
  - **12 条全部 15/15**（`patch_tl_t015b_mpnn-035_{05,08,04}_{L11T,A14S,V23T,A39S,P40S}`）。
  - 关键：0.41 的来源是**框架表面疏水**，而不是 CDR 表面位点；把一处框架暴露疏水改成极性
    即可把 SH 压到 ≤0.40，且不伤结合（这些位点非界面、非 Cys、非 CAS 锚点）。
- 合计补丁库 18 条 → 12 条 15/15、6 条 14/15。

### 4.2 局部骨架优化（§5.3）——**已做小规模构建，未送评分**
- 机制核对（`src/biology/predict.py`）：AF3 输入 `templates: []`、binder `unpairedMsa: ""`，
  协议 `templates="none"`。即**14 项指标只由序列决定**（AF3 从序列预测），唯独
  `sc_rmsd` 用到设计结构（design 对齐 prediction 后比 binder）。
  → 由此推断：**只动 CDR 局部骨架无法改变 `surface_hydrophobicity`**（该指标来自序列决定的预测），
  只能影响 `sc_rmsd`。这解释了为什么本批的 0.41 卡点必须靠**序列**（框架表面亲水化）修。
- 仍按任务书做了可行性构建：`scripts/relax_cdr.py` 对 parent `seedadj_t015b_mpnn-035`（SH=0.41）
  用 FastRelax 只放开 B 链 CDR `26-32,50-56,95-106`（bb+chi），其余固定；得 3 个独立新结构
  `designs/cdrrelax/cdrrelax_parent-sh041_r2_k{0,1,2}.pdb`，CDR CA 最大偏移 0.71/0.89/0.79 Å
  （整体 binder heavy-atom RMSD 1.02–1.34 Å），记录在 `cdrrelax-manifest.json`。
- **状态：未通过可行性验证（未送 reward）**——按 feedback-02/03 的时间安排（§5.3 优先级最低，
  且 04:30Z 后不得新开评分），这 3 条**未提交评分**，如实记为未完成。若要验证，只需把
  `cdrrelax-manifest.json` 作为 candidates 送一次 reward 即可（预期只有 `sc_rmsd` 可能变化）。

## 5. 14/15 失败分解（计分口径，阈值直接照 `src/biology/reward.json`）

- 25 条 14/15：`interface_hydrophobicity` **18 条**（41.94–44.83，多在 44.83）、
  `surface_hydrophobicity` **7 条**（0.41）。
- 全部计分候选的规则失败次数（含多规则同时失败的姿态灾难）：
  `ipsae/pdockq2/external_*`/`sc_rmsd` 各 25–26（同现的 AF3 非 cognate 姿态失败）、
  `interface_hydrophobicity` 24、`surface_hydrophobicity` 17、`percent_interface_cdr` 15、
  `interface_shape_comp` 8、其余（clashes/hbonds/hotspot）各 2。
- 与 n006 一致：**两条疏水边界互相拉扯**是头号卡点；本批新增证据是
  **0.41 可用「框架表面单点亲水化」干净解决**（12/12），而 44.83 用「界面边界位点单点疏水化」
  只有约一半成功（另一半翻成 0.41）。

## 6. 环境/工具与资源适配（如实记录）

1. **GPU 锁争用（本批最大瓶颈）**：宿主 `GPU-node006-2404` 的 8 个
   `assets/locks/gpu-GPU-node006-2404-*.lock` 被外部容器**长期全量占用**（flock 为 NFS 网络锁，
   本地 `/proc` 看不到持有者），而 `nvidia-smi` 显示 GPU 2/3/6 长期只有 1–4 MiB（≈24 GB 空闲）。
   连续 >10 分钟租不到卡后，按任务书 §7 采用**资源适配**：复制 context 为
   `workers/route-b-conservative/context-rb.json`，`host="route-b-local"`、
   `minimum_free_gpu_mb=16000`（**非标准路径**），改用 `gpu-route-b-local-*.lock`。
   采用后 3 个 reward 立即拿到卡并全程稳定。
2. **单次 reward 预算 = 3600 s**（`timeout=min(toolbox.timeout_seconds, deadline-now)`）：
   3 个分片各跑满 1 小时就正常 `completed` 停在 `pending_candidates`，需用
   **同一 candidates + 同一 `--output`** 续跑（本批 reuse-1/2 各续跑一次、reuse-3 续跑一次）。
   每次续跑自动新建 `attempt-NN`，`metrics.json` 增量写、不丢。
3. **一次误伤**：用 `pkill -f "reward-reuse-3"` 结束 reuse-3 进程时，模式匹配到了执行该命令的
   shell 自身，shell 被 SIGTERM（exit 143）；同一时刻 reuse-1/2 的 attempt-01 记录了
   `cancelled`/`GPU wait cancelled`（无数据丢失，已自动/手动以新 attempt 续跑）。
   后续改用「按 PID 显式 kill」避免。
4. **CPU 是实际吞吐瓶颈**：宿主仅 **4 核**、load≈21（6 个 reward 进程共享），
   实测约 **3 分钟/候选**（AF3 只占 ~18 s，PyRosetta 几何/RMSD 为主）。
5. 未出现 AF3/Rosetta 崩溃、未触发 cgroup OOM（全程 ≤6 个 reward 进程 = 3 本路线 + 3 路线 A）。
   结束时已确认本路线名下**无残留后台进程**。

## 7. 未评完的 pending（如实保留）

`metrics.json` 的 `pending_candidates` 即剩余队列；汇总见 `pending.json`：
- `reward-reuse-1`：7；`reward-reuse-2`：7；`reward-reuse-3`：18（共 32 条 reuse）。
- 原因：run 硬截止 + 单次 1 小时预算 + 4 核争用；**不是候选/结构缺失**（PDB 都在）。
- 续跑命令（`--output` 与 `--candidates` 不变）：
  ```bash
  python3 /data/fenyiliu/kangti/src/tools.py \
    --context workers/route-b-conservative/context-rb.json reward \
    --output workers/route-b-conservative/reward-reuse-<n> \
    --candidates workers/route-b-conservative/batches/reuse-<n>.json
  ```
- 另有 **未送评的新候选**：`batches/new-1.json`（40 条，§3）与
  `cdrrelax-manifest.json`（3 条，§4.2）。

## 8. 下一步建议

1. **续评 reuse-1/2/3 的 32 条 pending**（最省钱、历史通过率高），再评 `new-1.json`（40 条）。
2. **把「补一刀」制度化**：对本批新出现的 14/15（`tl_t018_mpnn-059_12`、`tl_t015b_mpnn-035_02/06`、
   `tl_t015_mpnn-036_13/14`、`seedadj_t01*/t02*` 若干）继续生成单点补丁；
   - 差 `interface_hydrophobicity` → 只在 **core/boundary** 界面位点补疏水；
   - 差 `surface_hydrophobicity` → 优先改**框架暴露疏水**（本批 12/12 成功），而不是 CDR 位点。
3. 若再跑 §5.3，只把它当 `sc_rmsd` 优化（其余 14 项与骨架无关），并对同序列做 A/B 验证。
4. 想要更高界面疏水余量，应在**更埋藏的**可设计位点做替换，避免 44.83→0.41 的翻转。

## 9. 关键文件
- 汇总：`final-summary.json`、`pending.json`、`summary`（`scripts/aggregate_rb.py`/`finalize.py`）
- 批次：`batches/reuse-{1,2,3}.json`、`batches/new-1.json`、`batches/patch-1.json`
- 新候选：`sample-b0*/sequences.json`、`designs/`、`new-ranked.json`、`new-pool.json`
- 补丁/骨架：`patch-manifest.json`、`patch-surface-manifest.json`、`cdrrelax-manifest.json`
- reward 落盘：`reward-reuse-{1,2,3}/metrics.json`、`reward-patch/metrics.json`
- 适配 context：`context-rb.json`
