# 路线 A：姿态锚定的生成式 CDR 重设计 + 定向疏水化（CEP164-NTD / VHH，night-n006）

**最终快照 2026-10-13 17:58 UTC。** 所有 reward 数值均来自各 `reward-*/metrics.json` 的**全新 AF3 推理 +
PyRosetta 几何**（`prediction_executed=true`），未复用任何旧预测、未用 AF3 结构回填设计。

## 一句话结论
1. **主配方复现 + 扩量**（A1）：cognate 36Z scaffold + 全 CDR 生成式重设计，**180 条 design**，已评测 93 条 →
   **10 条 15/15、29 条 14/15**（其中 25 条只差 `interface_hydrophobicity`）。
2. **定向攻克 `interface_hydrophobicity` 成功**（A2）：以 14/15 近通过的**设计骨架**为起点做界面 CDR 保守疏水化 +
   固定骨架 repack（新序列/新结构先于评分独立存在）→ **77 条突变体全部评完，27 条 15/15**，
   `interface_hydrophobicity` 失败率从原始设计的 51/93 降到 13/77。
3. **合计 37 条 15/15**（10 原始 + 27 突变体）。并发现一条**新的边界张力**：疏水化会外溢到
   `surface_hydrophobicity`（≤0.40），是本批 14/15 的**头号剩余卡点**；用"desurface+疏水化"串联已能修掉其中一部分。

## 固定输入核对（与 context.json 一致）
- 抗原 chain A（103 aa，必须在前）：
  `AGRPLRIGDQLVLEEDYDETYIPSEQEILEFAREIGIDPIKEPELMWLAREGIVAPLPGEWKPCQDITGDIYYFNFANGQSMWDHPCDEHYRSLVIQERAKLS`
- 骨架/种子 chain B（36Z，117 aa）：
  `QVQLQESGGGLVQAGGSLNLSCVASGSSHFNSMGWYRQAPGKQRDLVADISNDGVTNYADSVKDRFTISTNNAKNAVYLQMNNLKPEDTAVYYCNAVAVAGRAFSYWGQGTQVTVSS`
- CDR（1-based）：CDR1 26–32、CDR2 50–56、CDR3 95–106；热点 A:1,6,21 → BoltzGen `binding: '1,21,6'`。
- 骨架文件 = `targets/cep164-ntd/seed-complex.pdb` + `include: chain B`；全 CDR 设计区、**无插入删除、全部 117 aa**。

## 最终计数
| 支 | 生成 | 已评测 | 15/15 | 14/15 | 13/15 | 未评(pending) | error |
|---|---|---|---|---|---|---|---|
| cognate 36Z + 全 CDR（e1–e5；reward-a0..a7） | 180 | 93 | **10** | **29** | 3 | 81 | 6 |
| A2 疏水化/desurface 突变体（reward-m0..m8） | 77 | 77 | **27** | **19** | 1 | 0 | 0 |
| **合计** | **257** | **170** | **37** | **48** | 4 | 81 | 6 |

- 生成多样性：180 条全部唯一；相对 seed 突变数 12–19（中位 15，均值 15.1）；唯一 CDR3(95–106) 153 种。
- 原始 design 15/15（10 条）：`an1_design_00`、`an1_design_20`、`an2_design_12`、`an2_design_13`、`an3_design_03`、
  `an3_design_22`、`an4_design_28`、`an5_design_04`、`an5_design_19`、`an5_design_29`。
- 突变体 15/15（27 条）：`m09n2,m09n3,m12n2,m16n2,m19n2,m04n3,m23n3`、`v11_an1_design_12,
  v11_an2_design_04,v11_an2_design_19,v11_an3_design_16,v11_an3_design_23,v22_an1_design_12,v22_an3_design_16`、
  `w5_an1_design_12,w5_an3_design_19,w5_an3_design_27,w5_an5_design_18,w13_an2_design_06`、
  `z41_an1_design_01,z41_an1_design_25,z41_an2_design_16,z41_an5_design_18`、`ds_an1_design_23,ds_an4_design_19`、
  `ch_an3_design_27,ch2_an5_design_18`。
- **单条成功率**：原始 10/93 = **10.8%**；突变体 27/77 = **35.1%**（按 GPU-分钟计，突变体约为原始的 4 倍效率）。

### 逐项失败计数（已评测候选，同一套阈值）
| 指标 | 原始 design (n=93) | 疏水化突变体 (n=77) |
|---|---|---|
| sc_rmsd (<6) | 40 | 28 |
| clashes (<1) | 0 | 0 |
| pdockq2 (>0.23) | 50 | 30 |
| external_plddt (≥0.8) | 39 | 27 |
| external_iptm (≥0.75) | 50 | 29 |
| external_ptm (≥0.8) | 50 | 30 |
| external_pae (<8) | 46 | 28 |
| ipsae (≥0.6) | 54 | 30 |
| binder_near_hotspot | 13 | 13 |
| cdr3_hotspot_contacts (≥1) | 8 | 10 |
| percent_interface_cdr (≥0.5) | 16 | 18 |
| interface_shape_comp (≥0.6) | 26 | 11 |
| interface_hbonds (≥3) | 1 | 0 |
| surface_hydrophobicity (≤0.4) | 12 | **20** |
| interface_hydrophobicity (≥45) | **51** | **13** |

失败呈**双峰**：要么整组 AF3 置信度挂（ipTM/pTM/pae/pdockq2/ipsae 同时失败 = 设计没落回 cognate 姿态），
要么置信度很好、只卡疏水化那一条。`clashes` 与 `interface_hbonds` 几乎全过。

## 实际做了什么（每条实际命令）
```bash
# ① 生成：5 个 design-only 支（reward 只用 diffusion 全产物，跳过 inverse_folding/folding/analysis/filtering）
bash launch_arms.sh     # e1,e2,e3=默认双 ckpt；e4=adherence-only；e5=diverse-only；各 36 条
#   等价单支：python3 run_design.py --design design.yaml --out eN --num-designs 36 --num-workers 2
#   （run_design.py 内 src/runtime.py gpu_lease，直接调 assets/envs/boltzgen/bin/boltzgen，
#     必带 --use_kernels false --cache .../boltzgen）

# ② 转候选：diffusion intermediates -> 严格 A(抗原103aa)在前 / B(binder117aa)在后 单 model PDB
/data/fenyiliu/kangti/assets/envs/biology/bin/python build_candidates.py \
    --arms e1:an1 e2:an2 e3:an3 e4:an4 e5:an5 --out-name candidates-all.json      # 180 条唯一序列

# ③ fresh reward：8 个并行调用，各自独立 --output 目录，同一 candidates 文件可续跑
bash run_reward_all.sh 8    # -> reward-a0..a7（a6/a7 后因显存/时间被手动结束）
#   续跑（示例）：python3 /data/fenyiliu/kangti/src/tools.py --context <...>/context-anchor.json \
#       --workspace <run> reward --output workers/boltzgen-anchor/reward-a0 --candidates .../batch-a0.json

# ④ A2 疏水化 / desurface / 串联
PYTHONPATH=/data/fenyiliu/kangti/src /data/fenyiliu/kangti/assets/envs/biology/bin/python \
  hydrophobize.py --id <parent> --pdb designs/<parent>.pdb --n-mut 3 --seed S --out-prefix designs/<newid>
  # --mode desurface  : 把表面暴露的非界面疏水位点改成极性（降 surface_hydrophobicity）
  # 串联：先 --mode desurface 生成 ds1_<parent>.pdb，再以它为 --pdb 跑疏水化 -> ch_/ch2_*
#   -> batch-mut0..8.json（77 条），分别送 reward-m0..m8
```

## 关键实现发现 / 踩坑（复现要点）
1. **`design`/`structure_groups`/`reset_res_index` 必须写在 scaffold 实体文件里，不是顶层 `design.yaml`。**
   第一版把这三段放在 `design.yaml`：`intermediate_designs/*.cif` **全部是 cognate 序列**（CDR 未被动），
   整批会白跑。移到 `scaffold-seed.yaml`（= panel2 的写法，已逐字 diff 确认）后每条 design 相对 seed 有 12–19 个突变。
   证据：`d1/…d5/`（错误版，全 cognate）已保留。
2. **design-only 足够**：reward 用的是 `intermediate_designs/*.cif`（diffusion 全原子侧链完整）；
   `before_refolding`/`intermediate_designs_inverse_folded` 侧链被置 0（panel2 记录的 sc_rmsd 假失败来源），本批未用。
3. **`tools.py` 全局参数必须放在子命令之前**：`tools.py --context X --workspace W reward --output …`。
   写成 `tools.py reward --context …` 会 argparse 报错、整批 0 产出（本批踩过一次，immediately fixed）。
4. **cgroup 内存上限 32 GB**：并发 reward（本 run + 另一 worker）在 8+ 并发时 AF3 峰值触发 OOM，
   共 **5 次 `oom_kill`**；表现为候选在 AF3 推理完、写盘后被 SIGKILL(-9)，reward 记
   `RuntimeError: AF3 failed`（`af3/process/process.json` 里 `returncode=-9`）。降到 6–7 并发后不再新增 OOM。
   本批有 **6 条原始候选**因此记为 error：`an1_design_32, an4_design_21, an2_design_30, an4_design_10, an2_design_32`
   与 1 条 `an1_design_07`（`Sequence numbering failed`，ANARCII 编号步骤）。
5. **父进程会被会话回收 SIGKILL，但 AF3 子进程（`start_new_session=True`）存活**：实测
   `tools.py … reward` 父进程消失（`--invoke` 子进程 `ppid=1`），而 `metrics.json` 由子进程增量写盘、**进度不丢**；
   后续统一用 `setsid nohup` 启动以保留父进程。
6. **一次 reward 调用的预算在子进程内强制**（`budget_seconds = min(3600, deadline-now) - 120`）：
   原始 8 个 arm 在启动约 58 分钟后自动停在 pending，可用**同一 candidates 文件 + 同一 `--output`**续跑（本轮已续过 a0/a1）。
7. **共享锁命名空间被占满**：`assets/locks/gpu-GPU-node006-2404-{0..7}.lock` 被主控/保守路线长期持有，而多张卡
   实际空闲（0–8% util）→ 依 task-01 允许的 fallback，用 `context-anchor.json`（host=`boltzgen-anchor-local`、
   `minimum_free_gpu_mb=16000`）独立租卡。**这是资源适配，非标准协调路径，如实记录。**

## A2：定向攻克 `interface_hydrophobicity`（≥45）
### 方法（满足"新结构/新序列先于评分独立存在"）
`hydrophobize.py` 读入 **parent 的 BoltzGen diffusion 设计 PDB**（骨架=设计坐标，未修改）：
1. 用设计结构算 binder(B) 与抗原(A) 重原子 <5 Å 的界面位点（**CDR∩界面**）；
2. `--mode hydrophobize`：对**埋藏/边界**界面位点做保守疏水替换（S→A、T→V、G→A…，按尺寸就近），
   并**避开** PyRosetta `LayerSelector` 判为溶剂暴露的位点（防水外溢）；
   `--mode desurface`：把**表面暴露的非界面**疏水位点改成极性（V→T、P→S…）以降低 `surface_hydrophobicity`；
3. PyRosetta `MutateResidue` + 固定骨架 `PackRotamersMover`（RestrictToRepacking，只重排侧链）→ **新 PDB**；
4. 对该**新序列**跑**全新 reward**。全程未使用任何 AF3 坐标回填设计。

**方法自洽性校验**：设计结构算出的界面疏水比例与 reward 的 `interface_hydrophobicity` 逐条吻合
（例 `an3_design_09`：设计侧 41.4% ↔ reward 41.38%），说明按设计结构选点有效。

### 结果
- 官方 `reward-report.json`：`reward-m0` expected 4 → **2 pass**（`m09n2` 50.0%、`m09n3` 51.7%，ipTM 0.85、
  ipSAE 0.72/0.73、sc_rmsd 1.9/2.0，全 15 项 pass）；`reward-m1` expected 8 → **5 pass**。
- 汇总 77 条突变体：**27 条 15/15**；`interface_hydrophobicity` 失败 51/93 → **13/77**。
- **失败模式（如实记录）**：
  - **姿态崩塌**：部分 parent 上疏水化会破坏 cognate 姿态 —— 例 `m27n2`（an5_design_27 上 S31A,S51A）ipTM 0.15、
    sc_rmsd 21.2。突变体位点是 parent 特异的，必须逐条 fresh reward 验证（本批 28/77 突变体 sc_rmsd≥6）。
  - **`surface_hydrophobicity` 外溢（新边界）**：疏水化把 binder 表面疏水比例顶到 **0.41–0.44**（阈值 ≤0.40），
    是突变体 14/15 的**头号卡点（13/19）**，也是原始 design 的 3 条 14/15（`an1_design_23`,`an4_design_19`,`an2_design_28`）。
  - **修法已验证有效**：① `--mode desurface` 单独用 → `ds_an1_design_23`、`ds_an4_design_19` **两条 15/15**；
    ② "desurface + 疏水化"串联 → `ch_an3_design_27`、`ch2_an5_design_18` **两条 15/15**。
    但仍有 8 条突变体卡在 0.41–0.44（`an3_design_30` 家族最顽固，本身贴近上限）。

### 另一条边界 `ipsae`（阈值 ≥0.6）
- 已评测 170 条里 **84 条 ipsae<0.6**；但真正落在 **[0.45,0.60) 近通过带** 的只有 **6 条**，其余 78 条同时 ipTM 也很低
  （姿态整体失败，不是"只差一条"）。
- 唯一**只差 ipsae** 的 14/15 是 `an2_design_09`（ipsae=0.591，其余 14 项全过）。本批把算力优先给了 hydrophobicity，
  未做 ipsae 定向优化；建议后续单独攻。
- 相关带宽记录（全 170 条）：`interface_hydrophobicity` 落在 **[40,45) 46 条**、**[35,40) 12 条** —— 这是本靶点最厚
  的边界带，也是 A2 的靶心。

## 环境 / 工具问题（如实记录，不编造）
- `generate.py`（boltzgen）阈值 24000 在共享机租不到卡 → 用 `run_design.py`（`gpu_lease`，阈值 14000）+ 独立 host 命名空间。
- 累计 `oom_kill` 从 4 增至 5；共 6 条原始候选因 AF3 SIGKILL / 编号步骤报错记为 error，不判通过、不重试。
- `tools.py reward` 无进度输出，靠 `reward-*/metrics.json` 的 `pending_candidates` 判断是否跑完；
  `reward-report.json` 仅在该次调用**结束时**写。
- 模型评分（AF3 / BoltzGen）只是**结构筛选依据**，不是实验结合/亲和力证据；本批所有 reward 均为新的 AF3 + Rosetta 计算。

## 产物清单（均在 `workers/boltzgen-anchor/`）
- 配置：`design.yaml`（仅 entities）、`scaffold-seed.yaml`（含 design/structure_groups/reset_res_index）、`context-anchor.json`
- 脚本：`run_design.py`、`launch_arms.sh`、`build_candidates.py`、`run_reward_all.sh`、`hydrophobize.py`、
  `judge.py`、`summarize_reward.py`、`final_report.py`
- 生成：`e1/…e5/`（各含 `intermediate_designs/`、`config/`、`command.json`、`steps.yaml`）、`logs/e*.log`；
  另有错误版 `d1/…d5/`（design 规格放错文件、全 cognate，保留为负证据）
- 候选/溯源：`candidates-all.json`（180）、`candidates-all-provenance.json`、`designs/*.pdb`（180 原始 + 77 突变体）、
  `designs/*.json`（突变体元数据，含 parent/mutations/mode）、`batch-a*.json`、`batch-mut*.json`
- reward：`reward-a0..a7`、`reward-m0..m8`（各含 `metrics.json`、`candidates/`、`attempt-*/{call,result,invocation}.json`、`logs/`）
- 汇总：`final-summary.json`、`final_report.py` 输出

## 下一步建议
1. **续跑 82 条 pending 原始候选**（同一 candidates 文件 + 同一 `--output` 续；每次调用有 ~58 min 预算）：
   `python3 /data/fenyiliu/kangti/src/tools.py --context <run>/workers/boltzgen-anchor/context-anchor.json \
      --workspace <run> reward --output workers/boltzgen-anchor/reward-aN --candidates workers/boltzgen-anchor/batch-aN.json`
   （a2..a7 各还剩 10–20 条；a6/a7 基本未评）。预期再得 ~8 条 15/15。
2. **A2 收尾（最高优先）**：剩余 14/15 的头号卡点是 `surface_hydrophobicity∈[0.41,0.44]`（13 条突变体 + 3 条原始）。
   已验证的两条修法（`desurface` 单独、`desurface+疏水化` 串联）应系统性地对每个 &ge;0.41 的候选各来一版，
   保守估计能把其中 1/3–1/2 顶过线。
3. **攻 `ipsae`**：仅 6 条落在 [0.45,0.60)，可做小规模定向重采样（如对 `an2_design_09` 一族换 CDR3 长度保守变体）；
   其余 78 条属生成阶段姿态失败，不是"只差一条"。
4. **生成端扩量**：e1–e5 证明 default/adherence/diverse 三种 ckpt 都能产 15/15；若继续扩到 300+，请把 reward 并发
   控制在 **≤6**（cgroup 32 GB 上限）以避免 OOM 损失，并轮换 5×36 的多支并行设计。
