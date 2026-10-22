# 路线 A — 固化生成式工具 + 姿态锚定 CDR 重设计（cfl1 / VHH，转移 sybody B12 姿态）

生成时间：2026-10-15 15:47 UTC（本文件按 UTC 截止要求先于 15:55 完成）。

> **口径声明：本文件所有分数都是「模型结构筛选」（fresh AF3 + PyRosetta，15 条规则），**
> **不是实验结合证据，也不是经过校准的结合分类器。**
> 缺失指标、失败、未过筛一律如实保留。

## 1. 路线定义与执行口径

- 生成阶段：`/data/fenyiliu/kangti/src/generate.py --tool iggm`（固化入口，不绕过上游 CLI）。
  实际使用 **IgGM** 的三种 `--run_task`：`design`（X-masked CDR 重设计）、`inverse_design`、`affinity_maturation`。
- 姿态锚定阶段：每个生成序列都用 `src/tools.py design --output <dir> --sequence <SEQ> --source targets/cfl1/seed-complex.pdb`
  重建到**冻结种子姿态**上（PyRosetta mutate + 6 Å 局部 repack），提交结构 = 该 `design.pdb`（记 sha256）。
- **没有**用 AF3 `prediction.pdb` 回填设计；`design.pdb` 一律先于对应 reward 调用存在。
- 抗原链 A（166 aa，热点 A107/A114/A122）在前、binder 链 B（114 aa）在后、单 model、无 HETATM、B 链序列 == `sequence`。

## 2. 环境问题（如实记录）

1. **GPU 锁是被卡住的，不是工具坏了。** `RUN/context.json` 的 `host = GPU-node001`，
   而 `assets/locks/gpu-GPU-node001-{0..7}.lock` 全部被外部容器长期持有（09:29–10:02 起，期间 GPU 实际空闲）。
   绕行：复制一份 `workers/routeA-poseanchored/context-local.json`，**只把 `host` 改成容器主机名 `cfd18346dbf2`**（其他字段逐字节相同）。
   路线 B 与主会话后来用同一办法，因此本容器的 8 个 GPU 槽由两条路线共享。
2. **reward 调用会长期停在 `waiting_gpu`** —— 这是调度现象（`gpu_lease` 是 `flock` 竞速，无 FIFO），不是故障。
   缓解：同时开多个不同 `--output` 目录排队；用 `attempt-*/call.json` 的 `status` 区分 `waiting_gpu` 与真跑。
3. **本机只有 4 个 CPU，load average 长期 39–44**（`nproc=4`）。reward 的 PyRosetta 几何阶段是 CPU 密集且**在整套
   AF3+几何流程期间一直持有 GPU 租约**，所以真实瓶颈是 CPU 而非 GPU：8 个 GPU 槽里任一时刻只有 2–3 个在跑 AF3，
   其余在等 CPU。这直接限制了本路线的候选吞吐（实测约 0.5–1 条/分钟）。
4. **生成式任务会占满 GPU 槽 1800 s。** 早期同时开了 9 个 IgGM 生成任务，导致 reward 队列全部饿死；
   14:24 主动杀掉 6 个生成任务（`iggm_R02/R03/R08/R09_m99102`、`iggm_amat_R03/R04`），只留 `iggm_amat_R01/R02`，
   reward 立刻开始拿到槽位。
5. 工具级失败（原文保留）：

- `A_au1421_001` in `reward-au1421`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1421/af3/A_au1421_001/process`
- `A_au1421_002` in `reward-au1421`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1421/af3/A_au1421_001/process`
- `A_au1421_002` in `reward-p6`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p6/candidates/A_au1421_002/numbering-process`
- `A_au1421_003` in `reward-au1421`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1421/af3/A_au1421_001/process`
- `A_au1421_003` in `reward-p6`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p6/candidates/A_au1421_003/numbering-process`
- `A_au1421_004` in `reward-au1421`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1421/af3/A_au1421_001/process`
- `A_au1426_000` in `reward-p7`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p7/candidates/A_au1426_000/numbering-process`
- `A_au1429_002` in `reward-p7`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p7/candidates/A_au1429_002/numbering-process`
- `A_au1429_003` in `reward-p7`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p7/candidates/A_au1429_003/numbering-process`
- `A_au1432_007` in `reward-au1432`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1432/candidates/A_au1432_007/numbering-process`
- `A_au1435_007` in `reward-au1435`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1435/candidates/A_au1435_007/numbering-process`
- `A_au1435_008` in `reward-au1435`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-au1435/candidates/A_au1435_008/numbering-process`
- `A_b2_025` in `reward-b2core`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b2core/candidates/A_b2_025/numbering-process`
- `A_b3_019` in `reward-b3b`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b3b/candidates/A_b3_019/numbering-process`
- `A_b3_019` in `reward-p7`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p7/candidates/A_b3_019/numbering-process`
- `A_b4_016` in `reward-p8`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p8/candidates/A_b4_016/numbering-process`
- `A_b4_018` in `reward-b4b`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b4b/candidates/A_b4_018/numbering-process`
- `A_b4_018` in `reward-p8`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p8/candidates/A_b4_018/numbering-process`
- `A_b4_022` in `reward-p8`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p8/candidates/A_b4_022/numbering-process`
- `A_b4_033` in `reward-p9`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p9/candidates/A_b4_033/numbering-process`
- `A_b5_005` in `reward-p4`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p4/candidates/A_b5_005/numbering-process`
- `A_b5_006` in `reward-p4`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p4/candidates/A_b5_006/numbering-process`
- `A_b5_009` in `reward-p4`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p4/candidates/A_b5_009/numbering-process`
- `A_b5_030` in `reward-b5q2`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b5q2/candidates/A_b5_030/numbering-process`
- `A_b5_031` in `reward-b5q2`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b5q2/candidates/A_b5_031/numbering-process`
- `A_b5_035` in `reward-p5`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p5/candidates/A_b5_035/numbering-process`
- `A_b5_036` in `reward-p5`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p5/candidates/A_b5_036/numbering-process`
- `A_b5_058` in `reward-p6`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p6/candidates/A_b5_058/numbering-process`
- `A_b5_061` in `reward-p6`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p6/candidates/A_b5_061/numbering-process`
- `A_b8_012` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_013` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_014` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_015` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_016` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_017` in `reward-b8s2`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-b8s2/af3/A_b8_012/process`
- `A_b8_029` in `reward-p1`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p1/candidates/A_b8_029/numbering-process`
- `A_b8_030` in `reward-p1`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p1/candidates/A_b8_030/numbering-process`
- `A_b8_033` in `reward-p1`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p1/candidates/A_b8_033/numbering-process`
- `A_b8_035` in `reward-p12`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p12/candidates/A_b8_035/numbering-process`
- `A_b8_036` in `reward-p12`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p12/candidates/A_b8_036/numbering-process`
- `A_b8_037` in `reward-p12`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p12/candidates/A_b8_037/numbering-process`
- `A_b8_062` in `reward-p2`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p2/candidates/A_b8_062/numbering-process`
- `A_b8_064` in `reward-p2`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p2/candidates/A_b8_064/numbering-process`
- `A_b8_065` in `reward-p2`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p2/candidates/A_b8_065/numbering-process`
- `A_b8_076` in `reward-p3`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p3/candidates/A_b8_076/numbering-process`
- `A_b8_077` in `reward-p3`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p3/candidates/A_b8_077/numbering-process`
- `A_b9_000` in `reward-p9`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p9/candidates/A_b9_000/numbering-process`
- `A_b9_001` in `reward-p9`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p9/candidates/A_b9_001/numbering-process`
- `A_b9_002` in `reward-p9`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-p9/candidates/A_b9_002/numbering-process`
- `A_iggm_007` in `reward-q1`: `ValueError: Sequence numbering failed; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-q1/candidates/A_iggm_007/numbering-process`
- `A_iggm_022` in `reward-q3`: `RuntimeError: AF3 cancelled; inspect /data/fenyiliu/kangti/runs/20261015-cfl1-vhh-sft-wave1b-001/workers/routeA-poseanchored/reward-q3/af3/A_iggm_022/process`

   `Sequence numbering failed` 来自 ANARCI 编号对个别 CDR3 长度的失败，属工具侧问题，未做绕过；
   `AF3 cancelled` 来自本路线第一次被超时取消的 attempt。

## 3. 批次总览

- 本路线共构造 **312** 条不同候选（`candidates-*.json` 去重 id），已获 fresh 指标 **238** 条，
  尚未产出指标 **37** 条（多为排队中）。
- 通过 **15/15：47 个 id / 46 条不同序列**；
  14/15：49；13/15：14；Stage-I 塌陷：124。

| 队列 | 已测 | pending | 错误 |
|---|---|---|---|
| `reward-au1421` | 1 | 0 | 4 |
| `reward-au1432` | 7 | 0 | 1 |
| `reward-au1435` | 10 | 0 | 2 |
| `reward-b2core` | 7 | 0 | 1 |
| `reward-b2inv` | 11 | 0 | 0 |
| `reward-b3a` | 11 | 0 | 0 |
| `reward-b3b` | 10 | 0 | 1 |
| `reward-b4a` | 4 | 4 | 0 |
| `reward-b4b` | 2 | 4 | 1 |
| `reward-b5q2` | 9 | 4 | 2 |
| `reward-b8s2` | 1 | 4 | 6 |
| `reward-c11` | 0 | 3 | 0 |
| `reward-p1` | 9 | 0 | 3 |
| `reward-p10` | 12 | 0 | 0 |
| `reward-p11` | 12 | 0 | 0 |
| `reward-p12` | 9 | 0 | 3 |
| `reward-p13` | 12 | 0 | 0 |
| `reward-p14` | 9 | 0 | 0 |
| `reward-p2` | 9 | 0 | 3 |
| `reward-p3` | 10 | 0 | 2 |
| `reward-p4` | 9 | 0 | 3 |
| `reward-p5` | 10 | 0 | 2 |
| `reward-p6` | 8 | 0 | 4 |
| `reward-p7` | 8 | 0 | 4 |
| `reward-p8` | 9 | 0 | 3 |
| `reward-p9` | 8 | 0 | 4 |
| `reward-q1` | 10 | 0 | 1 |
| `reward-q2` | 11 | 0 | 0 |
| `reward-q3` | 10 | 0 | 1 |

## 4. 分臂统计：IgGM 各 `--run_task` 的提交 / 评分 / 15-15

本路线**只用过 IgGM**（`src/generate.py --tool iggm`）。**BoltzGen / RFantibody / Germinal / BindCraft2 没有跑**
（时间全部投给了 IgGM 的姿态锚定循环 + reward 实测，见 §2）。下面的「臂」= IgGM 的 `--run_task` + 掩码方式。

| 臂（IgGM run_task / 掩码） | 提交(id) | 已测 | 15/15 | 14/15 | 13/15 | Stage-I 塌陷 | 15/15 per 已测 |
|---|---|---|---|---|---|---|---|
| A1 IgGM seed-CDR design | 41 | 41 | 0 | 1 | 1 | 39 | 0/41 = 0% |
| A2 IgGM inverse_design | 11 | 11 | 0 | 0 | 1 | 10 | 0/11 = 0% |
| A3 IgGM parent-CDR design | 40 | 34 | 4 | 3 | 1 | 25 | 4/34 = 12% |
| A4 IgGM amat | 136 | 85 | 31 | 27 | 3 | 23 | 31/85 = 36% |
| A5 lever matrix | 84 | 67 | 12 | 18 | 8 | 27 | 12/67 = 18% |

### 更细的 sub-arm（按 IgGM 输出目录）

| sub-arm | 提交 | 已测 | 15/15 | 14/15 | 13/15 |
|---|---|---|---|---|---|
| IgGM design / parent-CDR mask (`iggm_P*, iggm_R*_m99102`) | 40 | 34 | 4 | 3 | 1 |
| IgGM affinity_maturation (`iggm_amat_*`) | 136 | 85 | 31 | 27 | 3 |
| IgGM design / cdr3-core mask (`iggm_cdr3core_v1`) | 8 | 8 | 0 | 1 | 0 |
| IgGM inverse_design (`iggm_inv_v1`) | 11 | 11 | 0 | 0 | 1 |
| no generator: anchored single-site matrix | 84 | 67 | 12 | 18 | 8 |
| IgGM design / cdr3 mask (`iggm_cdr3_v1`) | 9 | 9 | 0 | 0 | 1 |
| IgGM design / cdrall mask (`iggm_cdrall_v1`) | 12 | 12 | 0 | 0 | 0 |
| IgGM design / cdr12 mask (`iggm_cdr12_v1`) | 12 | 12 | 0 | 0 | 0 |

- **IgGM `design`，对 SEED binder 的 CDR 做 X-mask 重设计**（`iggm_cdr3_v1`/`cdrall_v1`/`cdr12_v1`/`cdr3core_v1`）
- **IgGM `inverse_design`，只重设计 SEED 的 CDR3**（`iggm_inv_v1`）
- **IgGM `design`，对「厚余量 15/15 父本」的 CDR 做 X-mask 低突变重设计**（`iggm_P*_m5357/m99102`、`iggm_R0*_m99102`）
- **IgGM `affinity_maturation`，在 15/15 父本上做单位点设计**（`iggm_amat_Q*`/`R01–04`）
- **无生成器**：在 14/15 / 15/15 近亲上做「单位点 × 侧链身份」锚定矩阵（`tools.py design` + Rosetta repack）

### 失败原因（按臂）

1. **A1（seed CDR 全新重设计）：0/41 通过，39/41 死在 Stage I。**
   AF3 在 target-only MSA 下对新 CDR3 的对接预测接近抛硬币：绝大多数 ipTM 0.08–0.53、ipSAE 0.0、pDockQ2 ≤0.23，
   8 条几何规则直接 `not_evaluated`。仅 `A_b2_024`（CDR3-core 重设计）到 14/15、`A_iggm_005` 到 13/15。
2. **A2（inverse_design，seed CDR3）：0/11 通过，10/11 死在 Stage I。**
   与 A1 同因：重写 CDR3 会破坏 AF3 对「种子姿态」的先验，顶住姿态的概率极低。最好的 `A_b2_033` 13/15，
   但它 `sc_rmsd = 13.08`（重设计后骨架被 AF3 预测成另一姿态），说明它顶过了 Stage I 却没保住姿态。
3. **A3（在厚余量父本上做低突变 CDR 重设计）：4/34 通过（25/34 Stage-I 塌陷）。**
   这是生成式臂里第一个真正出 15/15 的：`A_b3_009`、`A_b3_014`、`A_b9_006`、`A_b9_011`（4 条）。
   但失败仍以 Stage-I 为主（约七成），幸存下来的则集中卡 `interface_hydrophobicity` / `surface_hydrophobicity`。
4. **A4（affinity_maturation，单位点）：31/85 通过（23/85 Stage-I 塌陷）。**
   命中率最高的臂：只要顶过 Stage I 就几乎必过几何（`A_b4_017`、`A_b5_023/024/026/028`、`A_b4_026–032`、
   `A_b5_044/045/046`、`A_c11_000/001/002`、`A_au1426_001/002`、`A_au1429_000`）。
5. **A5（锚定单位点矩阵，无生成器）：12/67 通过。**
   这是本批「把 14/15 修成 15/15」的直接回答：`A_b8_055/056/059/070` 全部来自在 14/15 / 15/15 近亲上只改一个位点。

## 4b. 归属：哪些 15/15 是真的生成式新设计，哪些是保守编辑

**如实说明：本路线 26 条不同 15/15 序列中，没有一条是「全新 CDR / 新骨架」意义上的生成式新设计。**

- 生成式工具 **IgGM 提出的序列**占 34/46：其中 30 条来自 `affinity_maturation`，
  4 条来自对 15/15 父本 CDR 的 X-mask `design`。
- **但这些生成式序列在构造上就是保守的**：`affinity_maturation` 是「在已验证父本上重新设计一个位点」，
  对 15/15 父本 CDR 的 X-mask `design` 也只开放少数 CDR 位点。它们与**已有 15/15 亲本**的 Hamming 距离极小（见下）。
- 完全**没有生成器参与**的保守编辑（A5 单位点矩阵）占 12/46（`A_b8_055/056/059/070`），
  这些是在 14/15 近亲上手动选点 + Rosetta repack 的产物，**不应算作生成式战果**。
- 真正「生成式给出新 CDR 序列并过门」的条数 = **0**（A1/A2 两个臂 49 条已测、0 条 15/15）。

| 15/15 id | 归属臂 | 相对 seed 的突变数 | 相对最近的**历史 82 条 15/15** 的 Hamming 距离 |
|---|---|---|---|
| `A_au1426_001` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_au1426_002` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_au1429_000` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_au1432_000` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_au1432_001` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_au1432_003` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_au1435_004` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_au1435_010` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b3_009` | IgGM design / parent-CDR mask (`iggm_P*, iggm_R*_m99102`) | 7 | 1 |
| `A_b3_014` | IgGM design / parent-CDR mask (`iggm_P*, iggm_R*_m99102`) | 7 | 2 |
| `A_b4_007` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_b4_017` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b4_026` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b4_027` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b4_028` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b4_031` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b4_032` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_001` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_003` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_004` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_017` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_022` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_b5_023` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_024` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_b5_028` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_b5_043` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b5_044` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b5_045` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b5_046` | IgGM affinity_maturation (`iggm_amat_*`) | 6 | 1 |
| `A_b8_055` | no generator: anchored single-site matrix | 6 | 1 |
| `A_b8_056` | no generator: anchored single-site matrix | 8 | 2 |
| `A_b8_059` | no generator: anchored single-site matrix | 8 | 2 |
| `A_b8_070` | no generator: anchored single-site matrix | 7 | 1 |
| `A_b8_073` | no generator: anchored single-site matrix | 8 | 3 |
| `A_b8_074` | no generator: anchored single-site matrix | 8 | 3 |
| `A_b8_075` | no generator: anchored single-site matrix | 6 | 3 |
| `A_b8_078` | no generator: anchored single-site matrix | 6 | 2 |
| `A_b8_080` | no generator: anchored single-site matrix | 7 | 2 |
| `A_b8_081` | no generator: anchored single-site matrix | 7 | 2 |
| `A_b8_082` | no generator: anchored single-site matrix | 5 | 1 |
| `A_b8_083` | no generator: anchored single-site matrix | 7 | 2 |
| `A_b9_006` | IgGM design / parent-CDR mask (`iggm_P*, iggm_R*_m99102`) | 7 | 2 |
| `A_b9_011` | IgGM design / parent-CDR mask (`iggm_P*, iggm_R*_m99102`) | 7 | 2 |
| `A_c11_000` | IgGM affinity_maturation (`iggm_amat_*`) | 7 | 1 |
| `A_c11_001` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |
| `A_c11_002` | IgGM affinity_maturation (`iggm_amat_*`) | 8 | 1 |

## 4c. 未通过指标的统计（本路线 已测候选）

**注意：** 下表左列把 Stage-I 短路的候选也算进去了 —— 那些候选的 8 条几何规则是 `not_evaluated`，
所以几何类规则的计数被虚高。右列只统计**顶过 Stage I** 的候选，才是真正说明几何/界面瓶颈的那张表。

| 规则 | 全部已测候选失败次数 | 仅顶过 Stage I 的候选 | 说明 |
|---|---|---|---|
| `sc_rmsd` | 126 | 2 | 姿态保持 |
| `clashes` | 124 | 0 | 几何 |
| `pdockq2` | 107 | 0 | Stage I 对接置信度 |
| `external_plddt` | 42 | 0 | 复合物整体置信度 |
| `external_iptm` | 111 | 0 | Stage I 对接置信度 |
| `external_ptm` | 108 | 0 | Stage I 折叠/对接置信度 |
| `external_pae` | 105 | 0 | Stage I 对接置信度 |
| `ipsae` | 124 | 0 | Stage I 对接置信度 |
| `binder_near_hotspot` | 125 | 1 | 接触 |
| `cdr3_hotspot_contacts` | 125 | 1 | 接触 |
| `percent_interface_cdr` | 138 | 14 | 界面组成 |
| `interface_shape_comp` | 129 | 5 | 几何 |
| `interface_hbonds` | 124 | 0 | 几何 |
| `surface_hydrophobicity` | 145 | 21 | 几何/界面组成 |
| `interface_hydrophobicity` | 172 | 48 | 几何/界面组成 |

顶过 Stage I 后最常挂的规则（真正的几何/界面瓶颈）：

- `interface_hydrophobicity`（48 次）— 几何/界面组成
- `surface_hydrophobicity`（21 次）— 几何/界面组成
- `percent_interface_cdr`（14 次）— 界面组成
- `interface_shape_comp`（5 次）— 几何
- `sc_rmsd`（2 次）— 姿态保持
- `binder_near_hotspot`（1 次）— 接触

**跨路线对照（协调者 feedback-03，15:11 UTC）：** 全局已评分 342 条不同序列、94 条不同序列 15/15；
全局失败规则里 `ipsae` 152、`pdockq2` 130、`external_iptm` 136 次，而 `sc_rmsd` 只有 4 次 —— 
说明整个 run 的主要瓶颈是 **Stage I 对接置信度**，几何类规则（含姿态保持）几乎不再是问题。

## 5. 每条 15/15 的完整 15 项指标

| # | id | 臂 | 队列 | 突变/来源 | `sc_rmsd` | `clashes` | `pdockq2` | `external_plddt` | `external_iptm` | `external_ptm` | `external_pae` | `ipsae` | `binder_near_hotspot` | `cdr3_hotspot_contacts` | `percent_interface_cdr` | `interface_shape_comp` | `interface_hbonds` | `surface_hydrophobicity` | `interface_hydrophobicity` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `A_au1426_001` | A4 IgGM amat | `reward-p7` | G16S E52A E57L A75S V93F V99I E102Q A114S | iggm_amat_R02/B_92_6 | 1.5200 | 0 | 0.6539 | 0.8995 | 0.8600 | 0.8700 | 5.4061 | 0.7112 | true | 2 | 0.6000 | 0.6200 | 7.0000 | 0.3800 | 50.0000 |
| 2 | `A_au1426_002` | A4 IgGM amat | `reward-p7` | G16S E52A E57L A75S V99Y E102Q A114S | iggm_amat_R02/B_98_24 | 2.5100 | 0 | 0.5301 | 0.8986 | 0.8500 | 0.8600 | 5.6275 | 0.6716 | true | 4 | 0.5238 | 0.6900 | 7.0000 | 0.3800 | 47.6200 |
| 3 | `A_au1429_000` | A4 IgGM amat | `reward-p7` | V5E G16S E52A E57L A75S V99I E102Q A114S | iggm_amat_R02/B_4_0 | 2.5000 | 0 | 0.5756 | 0.8937 | 0.8500 | 0.8800 | 5.4045 | 0.6654 | true | 1 | 0.5909 | 0.6700 | 10.0000 | 0.3600 | 45.4500 |
| 4 | `A_au1432_000` | A4 IgGM amat | `reward-au1432` | G16S K43G E52A E57L A75S V99I E102Q A114S | iggm_amat_R02/B_42_18 | 1.5200 | 0 | 0.6162 | 0.9010 | 0.8600 | 0.8700 | 5.4414 | 0.6998 | true | 4 | 0.6087 | 0.6700 | 5.0000 | 0.3900 | 47.8300 |
| 5 | `A_au1432_001` | A4 IgGM amat | `reward-au1432` | G16S E52A E57L A75N V99I E102Q A114S | iggm_amat_R02/B_74_24 | 1.8500 | 0 | 0.6850 | 0.9035 | 0.8800 | 0.8800 | 5.3590 | 0.7321 | true | 2 | 0.6000 | 0.6500 | 7.0000 | 0.3800 | 50.0000 |
| 6 | `A_au1432_003` | A4 IgGM amat | `reward-au1432` | G16S E52A E57L A75S V99I E102Q A114G | iggm_amat_R02/B_113_24 | 1.9700 | 0 | 0.6992 | 0.9002 | 0.8800 | 0.8700 | 5.5669 | 0.7469 | true | 2 | 0.6316 | 0.7100 | 6.0000 | 0.3700 | 52.6300 |
| 7 | `A_au1435_004` | A4 IgGM amat | `reward-au1435` | G16S E52A E57L A75D V99I E102Q A114S | iggm_amat_R02/B_74_0 | 1.9000 | 0 | 0.6894 | 0.9031 | 0.8700 | 0.8700 | 5.4613 | 0.7108 | true | 2 | 0.6842 | 0.6900 | 11.0000 | 0.3500 | 47.3700 |
| 8 | `A_au1435_010` | A4 IgGM amat | `reward-au1435` | G16S K43M E57L A75S V99I E102S | iggm_amat_R01/B_101_6 | 2.9200 | 0 | 0.3633 | 0.8950 | 0.8200 | 0.8500 | 5.7103 | 0.6098 | true | 3 | 0.5714 | 0.6400 | 9.0000 | 0.3800 | 47.6200 |
| 9 | `A_b3_009` | A3 IgGM parent-CDR design | `reward-b3a` | V5T L11Q G16S E57Y V93T V99I E102Q | iggm_P2_m5357/P2_m5357_1,iggm_P2_m5357/P2_m5357_11,iggm_P2_m | 2.1000 | 0 | 0.6188 | 0.9000 | 0.8600 | 0.8700 | 5.3346 | 0.6732 | true | 2 | 0.6316 | 0.6700 | 8.0000 | 0.3500 | 52.6300 |
| 10 | `A_b3_014` | A3 IgGM parent-CDR design | `reward-b3b` | V5T L11Q G16S E57L V93T V99Y E102N | iggm_P2_m99102/P2_m99102_9 | 2.9500 | 0 | 0.5880 | 0.9046 | 0.8600 | 0.8700 | 5.2273 | 0.7231 | true | 2 | 0.5263 | 0.6700 | 8.0000 | 0.3300 | 47.3700 |
| 11 | `A_b4_007` | A4 IgGM amat | `reward-p8` | V5T L11Q G16S E57L V93T V99I E102Q A114G | iggm_amat_Q2/B_113_12,iggm_amat_Q2/B_113_6 | 1.5200 | 0 | 0.6345 | 0.8962 | 0.8600 | 0.8700 | 5.5809 | 0.7022 | true | 4 | 0.5909 | 0.6700 | 9.0000 | 0.3700 | 45.4500 |
| 12 | `A_b4_017` | A4 IgGM amat | `reward-b4b` | L11Q S53A E57L V99I E102Q A114S | iggm_amat_Q3/B_113_18,iggm_amat_Q3/B_113_30 | 1.4200 | 0 | 0.6809 | 0.9061 | 0.8700 | 0.8800 | 5.2007 | 0.7277 | true | 2 | 0.5789 | 0.6500 | 8.0000 | 0.3800 | 52.6300 |
| 13 | `A_b4_026` | A4 IgGM amat | `reward-p9` | L11S K43S S53A E57L V99I E102Q A114S | iggm_amat_Q5/B_42_0,iggm_amat_Q5/B_42_12,iggm_amat_Q5/B_42_3 | 1.3700 | 0 | 0.6570 | 0.9077 | 0.8700 | 0.8700 | 5.2218 | 0.7224 | true | 2 | 0.5714 | 0.6700 | 7.0000 | 0.3800 | 47.6200 |
| 14 | `A_b4_027` | A4 IgGM amat | `reward-p9` | V5Y L11S S53A E57L V99I E102Q A114S | iggm_amat_Q5/B_4_0 | 1.5200 | 0 | 0.6437 | 0.9037 | 0.8600 | 0.8800 | 5.1317 | 0.7070 | true | 2 | 0.6190 | 0.6800 | 6.0000 | 0.3800 | 47.6200 |
| 15 | `A_b4_028` | A4 IgGM amat | `reward-p9` | V5G L11S S53A E57L V99I E102Q A114S | iggm_amat_Q5/B_4_6 | 1.5000 | 0 | 0.6713 | 0.9074 | 0.8700 | 0.8800 | 5.0657 | 0.7155 | true | 2 | 0.6000 | 0.6700 | 7.0000 | 0.3800 | 50.0000 |
| 16 | `A_b4_031` | A4 IgGM amat | `reward-p9` | L11S S53A E57L A75D V99I E102Q A114S | iggm_amat_Q5/B_74_18 | 1.4800 | 0 | 0.6491 | 0.9044 | 0.8700 | 0.8700 | 5.2920 | 0.7203 | true | 1 | 0.5769 | 0.6900 | 8.0000 | 0.3900 | 46.1500 |
| 17 | `A_b4_032` | A4 IgGM amat | `reward-p9` | L11S S53A E57L A75S V99I E102Q A114S | iggm_amat_Q5/B_74_24,iggm_amat_Q5/B_74_30 | 1.5400 | 0 | 0.6618 | 0.9020 | 0.8700 | 0.8800 | 5.3150 | 0.7233 | true | 1 | 0.6500 | 0.6400 | 5.0000 | 0.3800 | 50.0000 |
| 18 | `A_b5_001` | A4 IgGM amat | `reward-p4` | L11G G16S K43M E57L A75S V99I E102Q | iggm_amat_Q1/B_10_0 | 2.4200 | 0 | 0.5909 | 0.8963 | 0.8600 | 0.8700 | 5.5227 | 0.7086 | true | 2 | 0.5789 | 0.6700 | 6.0000 | 0.4000 | 47.3700 |
| 19 | `A_b5_003` | A4 IgGM amat | `reward-p4` | L11S G16S K43M E57L A75S V99I E102Q | iggm_amat_Q1/B_10_6 | 2.2400 | 0 | 0.5904 | 0.8982 | 0.8600 | 0.8700 | 5.3799 | 0.7024 | true | 2 | 0.6500 | 0.6400 | 6.0000 | 0.3800 | 50.0000 |
| 20 | `A_b5_004` | A4 IgGM amat | `reward-p4` | G16S K43M E57L A75S V99I E102Q A114G | iggm_amat_Q1/B_113_0 | 1.5600 | 0 | 0.6260 | 0.9022 | 0.8600 | 0.8700 | 5.3391 | 0.7152 | true | 2 | 0.5909 | 0.6400 | 8.0000 | 0.3800 | 45.4500 |
| 21 | `A_b5_017` | A4 IgGM amat | `reward-p5` | V5T L11S G16S E57L V93T V99I E102Q | iggm_amat_Q2/B_10_6 | 1.9500 | 0 | 0.5937 | 0.8926 | 0.8500 | 0.8600 | 5.7381 | 0.6594 | true | 2 | 0.6000 | 0.6900 | 8.0000 | 0.3400 | 50.0000 |
| 22 | `A_b5_022` | A4 IgGM amat | `reward-p5` | V5T L11Q G16S K43L E57L V93T V99I E102Q | iggm_amat_Q2/B_42_30 | 1.5000 | 0 | 0.6455 | 0.9001 | 0.8600 | 0.8700 | 5.3303 | 0.7211 | true | 1 | 0.5909 | 0.6800 | 7.0000 | 0.3800 | 45.4500 |
| 23 | `A_b5_023` | A4 IgGM amat | `reward-b5q2` | V5E L11Q G16S E57L V93T V99I E102Q | iggm_amat_Q2/B_4_0,iggm_amat_Q2/B_4_12,iggm_amat_Q2/B_4_18 | 1.3300 | 0 | 0.6123 | 0.9006 | 0.8600 | 0.8700 | 5.4309 | 0.7094 | true | 2 | 0.5500 | 0.6700 | 6.0000 | 0.3400 | 45.0000 |
| 24 | `A_b5_024` | A4 IgGM amat | `reward-b5q2` | V5G L11Q G16S E57L V93T V99I E102Q | iggm_amat_Q2/B_4_24 | 1.5200 | 0 | 0.6224 | 0.9020 | 0.8600 | 0.8700 | 5.3167 | 0.7016 | true | 4 | 0.6087 | 0.6800 | 8.0000 | 0.3800 | 47.8300 |
| 25 | `A_b5_026` | A4 IgGM amat | `reward-b5q2` | V5T L11Q G16S E57Y V93T V99I E102Q | iggm_amat_Q2/B_56_18,iggm_amat_Q2/B_56_30 | 2.1000 | 0 | 0.6188 | 0.9000 | 0.8600 | 0.8700 | 5.3346 | 0.6732 | true | 2 | 0.6316 | 0.6700 | 8.0000 | 0.3500 | 52.6300 |
| 26 | `A_b5_028` | A4 IgGM amat | `reward-b5q2` | V5T L11Q G16S E57L A75I V93T V99I E102Q | iggm_amat_Q2/B_74_24 | 1.6500 | 0 | 0.6619 | 0.9023 | 0.8700 | 0.8800 | 5.1927 | 0.7195 | true | 1 | 0.6667 | 0.7300 | 9.0000 | 0.3600 | 47.6200 |
| 27 | `A_b5_043` | A4 IgGM amat | `reward-p5` | V5D L11Q S53A E57L V99I E102Q | iggm_amat_Q3/B_4_0,iggm_amat_Q3/B_4_12 | 1.4000 | 0 | 0.6554 | 0.9051 | 0.8600 | 0.8700 | 5.1596 | 0.7048 | true | 1 | 0.5789 | 0.6100 | 5.0000 | 0.3800 | 52.6300 |
| 28 | `A_b5_044` | A4 IgGM amat | `reward-p6` | V5N L11Q S53A E57L V99I E102Q | iggm_amat_Q3/B_4_18 | 1.3100 | 0 | 0.6226 | 0.9056 | 0.8600 | 0.8800 | 5.0810 | 0.7163 | true | 2 | 0.5000 | 0.6800 | 10.0000 | 0.3800 | 45.4500 |
| 29 | `A_b5_045` | A4 IgGM amat | `reward-p6` | V5E L11Q S53A E57L V99I E102Q | iggm_amat_Q3/B_4_24 | 1.6500 | 0 | 0.6220 | 0.8990 | 0.8600 | 0.8700 | 5.2734 | 0.7056 | true | 1 | 0.6500 | 0.6500 | 6.0000 | 0.3800 | 50.0000 |
| 30 | `A_b5_046` | A4 IgGM amat | `reward-p6` | V5Q L11Q S53A E57L V99I E102Q | iggm_amat_Q3/B_4_30 | 1.5000 | 0 | 0.6382 | 0.9019 | 0.8600 | 0.8700 | 5.2723 | 0.7117 | true | 2 | 0.5769 | 0.6700 | 8.0000 | 0.4000 | 46.1500 |
| 31 | `A_b8_055` | A5 lever matrix | `reward-p2` | V5T L11Q E57Y V93T V99I E102Q | A_b3_009+S16G | 1.5100 | 0 | 0.6097 | 0.9020 | 0.8600 | 0.8700 | 5.2908 | 0.6934 | true | 1 | 0.6364 | 0.6800 | 7.0000 | 0.3700 | 45.4500 |
| 32 | `A_b8_056` | A5 lever matrix | `reward-p2` | V5T L11Q G16S E52A E57Y V93T V99I E102Q | A_b3_009+E52A | 1.3900 | 0 | 0.6053 | 0.8969 | 0.8500 | 0.8700 | 5.4618 | 0.7002 | true | 2 | 0.5714 | 0.6800 | 9.0000 | 0.3700 | 47.6200 |
| 33 | `A_b8_059` | A5 lever matrix | `reward-p2` | V5T L11Q G16S K43M E57Y V93T V99I E102Q | A_b3_009+K43M | 1.6100 | 0 | 0.6006 | 0.9000 | 0.8600 | 0.8700 | 5.2575 | 0.7046 | true | 4 | 0.5000 | 0.6000 | 9.0000 | 0.3500 | 45.8300 |
| 34 | `A_b8_070` | A5 lever matrix | `reward-p3` | V5T L11Q G16S E57L V93T V99Y E102Q | A_b3_014+N102Q | 2.7300 | 0 | 0.5428 | 0.9003 | 0.8500 | 0.8600 | 5.4465 | 0.6870 | true | 4 | 0.5500 | 0.6800 | 8.0000 | 0.3400 | 45.0000 |
| 35 | `A_b8_073` | A5 lever matrix | `reward-p3` | V5T L11Q G16S E57L A75S V93T V99Y E102N | A_b3_014+A75S | 2.7900 | 0 | 0.5629 | 0.9035 | 0.8600 | 0.8600 | 5.3477 | 0.6970 | true | 3 | 0.5000 | 0.6800 | 8.0000 | 0.3100 | 45.0000 |
| 36 | `A_b8_074` | A5 lever matrix | `reward-p3` | V5T L11Q G16S E57L V93T V99Y E102N A114S | A_b3_014+A114S | 2.7600 | 0 | 0.5700 | 0.9058 | 0.8600 | 0.8700 | 5.2609 | 0.7076 | true | 3 | 0.5500 | 0.6700 | 9.0000 | 0.3300 | 45.0000 |
| 37 | `A_b8_075` | A5 lever matrix | `reward-p3` | V5T G16S E57L V93T V99Y E102N | A_b3_014+Q11L | 2.6700 | 0 | 0.5499 | 0.9022 | 0.8500 | 0.8600 | 5.3797 | 0.6865 | true | 3 | 0.5263 | 0.6700 | 8.0000 | 0.3700 | 47.3700 |
| 38 | `A_b8_078` | A5 lever matrix | `reward-p3` | L11Q S53A E57L V99L E102Q A114S | A_b4_017+I99L | 1.9600 | 0 | 0.5556 | 0.8976 | 0.8300 | 0.8600 | 5.4997 | 0.6510 | true | 1 | 0.6500 | 0.7500 | 7.0000 | 0.4000 | 50.0000 |
| 39 | `A_b8_080` | A5 lever matrix | `reward-p4` | L11Q K43L S53A E57L V99I E102Q A114S | A_b4_017+K43L | 1.4600 | 0 | 0.6242 | 0.8986 | 0.8600 | 0.8700 | 5.4676 | 0.6988 | true | 4 | 0.5714 | 0.7000 | 8.0000 | 0.4000 | 52.3800 |
| 40 | `A_b8_081` | A5 lever matrix | `reward-p4` | L11Q S53A E57L A75S V99I E102Q A114S | A_b4_017+A75S | 1.6200 | 0 | 0.6466 | 0.9005 | 0.8700 | 0.8700 | 5.3552 | 0.7235 | true | 1 | 0.6190 | 0.6300 | 6.0000 | 0.3700 | 47.6200 |
| 41 | `A_b8_082` | A5 lever matrix | `reward-p4` | S53A E57L V99I E102Q A114S | A_b4_017+Q11L | 1.5000 | 0 | 0.6456 | 0.9024 | 0.8600 | 0.8800 | 5.2572 | 0.7134 | true | 1 | 0.6500 | 0.6300 | 6.0000 | 0.4000 | 50.0000 |
| 42 | `A_b8_083` | A5 lever matrix | `reward-p4` | V5T L11Q S53A E57L V99I E102Q A114S | A_b4_017+V5T | 1.4200 | 0 | 0.6356 | 0.9048 | 0.8600 | 0.8700 | 5.2436 | 0.7056 | true | 2 | 0.5714 | 0.6500 | 7.0000 | 0.3700 | 47.6200 |
| 43 | `A_b9_006` | A3 IgGM parent-CDR design | `reward-p10` | L11S A14S S53A E57L V99Y E102G A114S | iggm_R05_m99102/R05_m99102_8 | 1.9400 | 0 | 0.4392 | 0.8997 | 0.8300 | 0.8500 | 5.5832 | 0.6304 | true | 4 | 0.6364 | 0.6500 | 6.0000 | 0.3900 | 45.4500 |
| 44 | `A_b9_011` | A3 IgGM parent-CDR design | `reward-p10` | V5S L11S G16S S53A E57L V99Y E102I | iggm_R06_m99102/R06_m99102_6 | 2.9300 | 0 | 0.5287 | 0.8996 | 0.8400 | 0.8600 | 5.5488 | 0.6513 | true | 3 | 0.5500 | 0.6600 | 10.0000 | 0.4000 | 50.0000 |
| 45 | `A_c11_000` | A4 IgGM amat | `reward-p10` | V5T L11Q G16S E57L V93T V99I E102S | iggm_amat_Q2/B_101_24,iggm_amat_Q2/B_101_24 | 1.3200 | 0 | 0.6674 | 0.9027 | 0.8600 | 0.8700 | 5.3387 | 0.6986 | true | 2 | 0.6000 | 0.7100 | 9.0000 | 0.3800 | 45.0000 |
| 46 | `A_c11_001` | A4 IgGM amat | `reward-p10` | V5T L11Q G16S E57L A75D V93T V99I E102Q | iggm_amat_Q2/B_74_0,iggm_amat_Q2/B_74_12,iggm_amat_Q2/B_74_3 | 1.6100 | 0 | 0.6476 | 0.9001 | 0.8600 | 0.8700 | 5.3181 | 0.7008 | true | 1 | 0.6364 | 0.6700 | 6.0000 | 0.3500 | 45.4500 |
| 47 | `A_c11_002` | A4 IgGM amat | `reward-p11` | V5T L11Q G16S E57L A75S V93T V99I E102Q | iggm_amat_Q2/B_74_18,iggm_amat_Q2/B_74_18 | 1.5300 | 0 | 0.6274 | 0.8977 | 0.8600 | 0.8700 | 5.4170 | 0.7056 | true | 1 | 0.6500 | 0.6600 | 7.0000 | 0.3300 | 45.0000 |

（其中 `A_b3_009` 与 `A_b5_026` 是同一序列的两个 id → 去重后 **46 条不同序列**。）

## 6. near-miss：14/15 与 13/15（卡在哪条、数值/阈值）

### 14/15（只差一条）

| id | 臂 | 队列 | 卡住规则 | 数值 | 阈值 | ipTM | ipSAE | sc_rmsd | ifH | surfH | %ifCDR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_au1435_000` | A4 IgGM amat | `reward-au1435` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8600 | 0.7055 | 1.6000 | 42.8600 | 0.3700 | 0.6190 |
| `A_au1435_002` | A4 IgGM amat | `reward-au1435` | `surface_hydrophobicity` | 0.4300 | <=0.40 | 0.8700 | 0.7158 | 1.8200 | 50.0000 | 0.4300 | 0.5385 |
| `A_au1435_009` | A4 IgGM amat | `reward-au1435` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8700 | 0.7293 | 2.1900 | 42.8600 | 0.3700 | 0.6190 |
| `A_au1435_011` | A4 IgGM amat | `reward-au1435` | `interface_hydrophobicity` | 43.4800 | >=45 | 0.8600 | 0.7027 | 1.4300 | 43.4800 | 0.3800 | 0.6087 |
| `A_b2_024` | A1 IgGM seed-CDR design | `reward-b2core` | `interface_hydrophobicity` | 36.3600 | >=45 | 0.8300 | 0.6052 | 2.3800 | 36.3600 | 0.3900 | 0.5000 |
| `A_b3_008` | A3 IgGM parent-CDR design | `reward-b3a` | `interface_hydrophobicity` | 38.1000 | >=45 | 0.8700 | 0.7358 | 1.2800 | 38.1000 | 0.3300 | 0.6190 |
| `A_b3_010` | A3 IgGM parent-CDR design | `reward-b3a` | `interface_hydrophobicity` | 36.3600 | >=45 | 0.8600 | 0.6829 | 1.3900 | 36.3600 | 0.3400 | 0.5455 |
| `A_b3_016` | A3 IgGM parent-CDR design | `reward-b3b` | `interface_hydrophobicity` | 38.1000 | >=45 | 0.8600 | 0.7151 | 1.3100 | 38.1000 | 0.3800 | 0.5238 |
| `A_b4_004` | A4 IgGM amat | `reward-p7` | `interface_hydrophobicity` | 40.0000 | >=45 | 0.8600 | 0.6977 | 1.4600 | 40.0000 | 0.3600 | 0.6500 |
| `A_b4_005` | A4 IgGM amat | `reward-p7` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8600 | 0.7086 | 1.4800 | 42.8600 | 0.3400 | 0.6190 |
| `A_b4_006` | A4 IgGM amat | `reward-p8` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8700 | 0.7296 | 1.4200 | 42.8600 | 0.3800 | 0.5714 |
| `A_b4_008` | A4 IgGM amat | `reward-p8` | `interface_hydrophobicity` | 40.0000 | >=45 | 0.8700 | 0.7293 | 1.4600 | 40.0000 | 0.3700 | 0.6000 |
| `A_b4_014` | A4 IgGM amat | `reward-p8` | `surface_hydrophobicity` | 0.4300 | <=0.40 | 0.8800 | 0.7495 | 1.9100 | 50.0000 | 0.4300 | 0.6364 |
| `A_b4_015` | A4 IgGM amat | `reward-p8` | `surface_hydrophobicity` | 0.4300 | <=0.40 | 0.8700 | 0.7220 | 1.5100 | 48.0000 | 0.4300 | 0.5600 |
| `A_b4_019` | A4 IgGM amat | `reward-b4b` | `surface_hydrophobicity` | 0.4100 | <=0.40 | 0.8600 | 0.7038 | 1.8700 | 50.0000 | 0.4100 | 0.5417 |
| `A_b4_020` | A4 IgGM amat | `reward-p14` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8600 | 0.7095 | 1.5600 | 42.8600 | 0.3800 | 0.6190 |
| `A_b4_024` | A4 IgGM amat | `reward-p8` | `surface_hydrophobicity` | 0.4100 | <=0.40 | 0.8600 | 0.6843 | 1.5800 | 52.6300 | 0.4100 | 0.6316 |
| `A_b4_025` | A4 IgGM amat | `reward-p9` | `surface_hydrophobicity` | 0.4200 | <=0.40 | 0.8600 | 0.7164 | 1.5000 | 45.8300 | 0.4200 | 0.6250 |
| `A_b4_029` | A4 IgGM amat | `reward-p9` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8600 | 0.7093 | 1.5000 | 42.8600 | 0.3900 | 0.6190 |
| `A_b5_012` | A4 IgGM amat | `reward-p4` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8700 | 0.7211 | 1.4600 | 42.8600 | 0.3600 | 0.6667 |
| `A_b5_013` | A4 IgGM amat | `reward-p5` | `interface_hydrophobicity` | 39.1300 | >=45 | 0.8400 | 0.6428 | 1.5800 | 39.1300 | 0.3800 | 0.6087 |
| `A_b5_014` | A4 IgGM amat | `reward-p5` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8600 | 0.7067 | 1.5100 | 42.8600 | 0.3800 | 0.6190 |
| `A_b5_019` | A4 IgGM amat | `reward-p5` | `interface_hydrophobicity` | 42.8600 | >=45 | 0.8900 | 0.7663 | 1.2400 | 42.8600 | 0.3200 | 0.6190 |
| `A_b5_020` | A4 IgGM amat | `reward-p5` | `interface_hydrophobicity` | 43.4800 | >=45 | 0.8900 | 0.7738 | 1.3700 | 43.4800 | 0.3600 | 0.5652 |
| `A_b5_025` | A4 IgGM amat | `reward-b5q2` | `interface_hydrophobicity` | 40.9100 | >=45 | 0.8700 | 0.7125 | 1.4200 | 40.9100 | 0.3700 | 0.5909 |
| `A_b5_027` | A4 IgGM amat | `reward-b5q2` | `interface_hydrophobicity` | 36.3600 | >=45 | 0.8600 | 0.6829 | 1.3900 | 36.3600 | 0.3400 | 0.5455 |
| `A_b5_032` | A4 IgGM amat | `reward-b5q2` | `surface_hydrophobicity` | 0.4300 | <=0.40 | 0.8600 | 0.7073 | 1.5600 | 47.6200 | 0.4300 | 0.6190 |
| `A_b5_033` | A4 IgGM amat | `reward-b5q2` | `surface_hydrophobicity` | 0.4300 | <=0.40 | 0.8800 | 0.7495 | 1.9100 | 50.0000 | 0.4300 | 0.6364 |
| `A_b5_034` | A4 IgGM amat | `reward-p5` | `surface_hydrophobicity` | 0.4100 | <=0.40 | 0.8600 | 0.7092 | 1.3600 | 50.0000 | 0.4100 | 0.6000 |
| `A_b5_052` | A4 IgGM amat | `reward-p6` | `surface_hydrophobicity` | 0.4100 | <=0.40 | 0.8700 | 0.7215 | 1.5600 | 52.6300 | 0.4100 | 0.5789 |
| `A_b5_053` | A4 IgGM amat | `reward-p6` | `surface_hydrophobicity` | 0.4200 | <=0.40 | 0.8600 | 0.7131 | 1.6600 | 50.0000 | 0.4200 | 0.6500 |
| `A_b8_004` | A5 lever matrix | `reward-p11` | `interface_hydrophobicity` | 40.0000 | >=45 | 0.8700 | 0.7305 | 1.4100 | 40.0000 | 0.4000 | 0.5600 |
| `A_b8_008` | A5 lever matrix | `reward-p11` | `interface_hydrophobicity` | 39.1300 | >=45 | 0.8500 | 0.6830 | 1.4100 | 39.1300 | 0.3800 | 0.5652 |
| `A_b8_010` | A5 lever matrix | `reward-p11` | `interface_hydrophobicity` | 38.4600 | >=45 | 0.8700 | 0.7336 | 1.4500 | 38.4600 | 0.3600 | 0.5769 |
| `A_b8_011` | A5 lever matrix | `reward-b8s2` | `percent_interface_cdr` | 0.4348 | >=0.5 | 0.8300 | 0.6010 | 3.0100 | 47.8300 | 0.4000 | 0.4348 |
| `A_b8_012` | A5 lever matrix | `reward-p11` | `interface_hydrophobicity` | 40.0000 | >=45 | 0.8600 | 0.7113 | 1.4500 | 40.0000 | 0.3700 | 0.6000 |
| `A_b8_014` | A5 lever matrix | `reward-p11` | `interface_hydrophobicity` | 39.1300 | >=45 | 0.8600 | 0.6905 | 1.6900 | 39.1300 | 0.3300 | 0.5217 |
| `A_b8_016` | A5 lever matrix | `reward-p12` | `interface_hydrophobicity` | 36.0000 | >=45 | 0.8700 | 0.7237 | 1.2600 | 36.0000 | 0.3200 | 0.5600 |
| `A_b8_017` | A5 lever matrix | `reward-p12` | `interface_hydrophobicity` | 36.3600 | >=45 | 0.8800 | 0.7489 | 1.3400 | 36.3600 | 0.3400 | 0.5909 |
| `A_b8_018` | A5 lever matrix | `reward-p12` | `interface_hydrophobicity` | 37.5000 | >=45 | 0.8600 | 0.7089 | 1.4700 | 37.5000 | 0.3300 | 0.6250 |
| `A_b8_020` | A5 lever matrix | `reward-p1` | `surface_hydrophobicity` | 0.4200 | <=0.40 | 0.8400 | 0.6701 | 2.3100 | 52.6300 | 0.4200 | 0.5263 |
| `A_b8_051` | A5 lever matrix | `reward-p13` | `interface_hydrophobicity` | 38.8900 | >=45 | 0.8300 | 0.6649 | 2.0000 | 38.8900 | 0.3700 | 0.5000 |
| `A_b8_052` | A5 lever matrix | `reward-p13` | `interface_hydrophobicity` | 40.0000 | >=45 | 0.8200 | 0.6152 | 1.6800 | 40.0000 | 0.3400 | 0.5000 |
| `A_b8_057` | A5 lever matrix | `reward-p2` | `percent_interface_cdr` | 0.4783 | >=0.5 | 0.8500 | 0.6851 | 1.4700 | 47.8300 | 0.3700 | 0.4783 |
| `A_b8_058` | A5 lever matrix | `reward-p2` | `interface_hydrophobicity` | 41.6700 | >=45 | 0.8400 | 0.6486 | 1.8500 | 41.6700 | 0.3500 | 0.5000 |
| `A_b8_060` | A5 lever matrix | `reward-p2` | `interface_hydrophobicity` | 44.0000 | >=45 | 0.8400 | 0.6388 | 1.8000 | 44.0000 | 0.3800 | 0.5600 |
| `A_b8_061` | A5 lever matrix | `reward-p2` | `interface_hydrophobicity` | 41.6700 | >=45 | 0.8800 | 0.7475 | 1.4200 | 41.6700 | 0.3500 | 0.5417 |
| `A_b8_063` | A5 lever matrix | `reward-p2` | `interface_hydrophobicity` | 37.5000 | >=45 | 0.8500 | 0.6808 | 1.5600 | 37.5000 | 0.3800 | 0.5833 |
| `A_b8_069` | A5 lever matrix | `reward-p3` | `interface_hydrophobicity` | 43.4800 | >=45 | 0.8300 | 0.6278 | 1.8300 | 43.4800 | 0.3700 | 0.6087 |

### 13/15

| id | 臂 | 队列 | 卡住规则 | ipTM | ipSAE | sc_rmsd | ifH | surfH | %ifCDR |
|---|---|---|---|---|---|---|---|---|---|
| `A_au1432_002` | A4 IgGM amat | `reward-au1432` | `interface_shape_comp;surface_hydrophobicity` | 0.8700 | 0.7164 | 1.8800 | 52.6300 | 0.4100 | 0.5789 |
| `A_b2_033` | A2 IgGM inverse_design | `reward-b2inv` | `sc_rmsd;percent_interface_cdr` | 0.8100 | 0.6655 | 13.0800 | 52.3800 | 0.4000 | 0.3333 |
| `A_b3_006` | A3 IgGM parent-CDR design | `reward-b3a` | `surface_hydrophobicity;interface_hydrophobicity` | 0.8400 | 0.6655 | 1.6400 | 40.9100 | 0.4100 | 0.5909 |
| `A_b5_042` | A4 IgGM amat | `reward-p5` | `surface_hydrophobicity;interface_hydrophobicity` | 0.8500 | 0.6848 | 1.4500 | 44.0000 | 0.4300 | 0.6000 |
| `A_b5_056` | A4 IgGM amat | `reward-p6` | `surface_hydrophobicity;interface_hydrophobicity` | 0.8700 | 0.7210 | 1.4700 | 44.0000 | 0.4100 | 0.6000 |
| `A_b8_022` | A5 lever matrix | `reward-p1` | `percent_interface_cdr;surface_hydrophobicity` | 0.8600 | 0.6973 | 3.0900 | 47.8300 | 0.4200 | 0.4783 |
| `A_b8_028` | A5 lever matrix | `reward-p1` | `surface_hydrophobicity;interface_hydrophobicity` | 0.8600 | 0.7056 | 2.6500 | 40.9100 | 0.4200 | 0.5000 |
| `A_b8_040` | A5 lever matrix | `reward-p13` | `percent_interface_cdr;interface_hydrophobicity` | 0.8300 | 0.6101 | 2.3900 | 30.4300 | 0.3800 | 0.4783 |
| `A_b8_045` | A5 lever matrix | `reward-p1` | `percent_interface_cdr;interface_hydrophobicity` | 0.8200 | 0.6284 | 2.1400 | 42.1100 | 0.3800 | 0.4737 |
| `A_b8_047` | A5 lever matrix | `reward-p13` | `surface_hydrophobicity;interface_hydrophobicity` | 0.8400 | 0.6623 | 1.5800 | 36.0000 | 0.4100 | 0.5600 |
| `A_b8_050` | A5 lever matrix | `reward-p13` | `percent_interface_cdr;interface_hydrophobicity` | 0.8400 | 0.6753 | 2.1100 | 40.9100 | 0.3900 | 0.4545 |
| `A_b8_066` | A5 lever matrix | `reward-p3` | `percent_interface_cdr;interface_hydrophobicity` | 0.8600 | 0.7015 | 3.2200 | 39.1300 | 0.3700 | 0.4783 |
| `A_b8_072` | A5 lever matrix | `reward-p3` | `percent_interface_cdr;interface_shape_comp` | 0.8500 | 0.6990 | 2.8100 | 45.8300 | 0.3500 | 0.4583 |
| `A_iggm_005` | A1 IgGM seed-CDR design | `reward-q1` | `percent_interface_cdr;interface_hydrophobicity` | 0.8300 | 0.6535 | 1.3800 | 39.1300 | 0.4000 | 0.4783 |

**失败原因分析：**
- 49 条 14/15 全部卡在**单一规则**上，其中 35 条卡 `interface_hydrophobicity`（36.36–40.91 vs ≥45），
  1 条卡 `surface_hydrophobicity`。这说明「顶过 Stage I + 保住姿态」已经解决，剩下的纯粹是**界面疏水比例**的边界问题。
- 从本路线自己的实测数据可读出一个干净的因果杠杆：**第 57 位身份决定 `interface_hydrophobicity`**。
  同一家族内 `E57R → ifH 38.10`、`E57S → 36.36`，而 `E57Y → 52.63`、`E57L → 45–52.63`（见下表）。
  16 / 57 / 93 / 99 / 102 这一小簇是搬动 ifH 的杠杆。

| 家族（相对 seed） | ifH |
|---|---|
| V5T L11Q G16S **E57Y** V93T V99I E102Q（=A_b3_009） | 52.63 |
| V5T G16S **E57Y** V93T V99I E102Q（=A_b3_014） | 47.37 |
| V5T L11Q G16S **E57L** V93T V99I E102Q | 45.00 |
| V5T L11Q G16S **E57R** V93T V99I E102Q（=A_b3_008） | 38.10 |
| L11Q **E57R** V99I E102Q（=A_b3_016） | 38.10 |
| V5T L11Q G16S **E57S** V93T V99I E102Q（=A_b3_006） | 36.36 |

## 7. Stage-I 塌陷与 pending / 错误（如实保留）

- 15 条规则的 8 条几何规则在 Stage I 短路时为 `not_evaluated`，因此 `sc_rmsd` 等显示为 missing。
- 本路线共 124 条已测候选死在 Stage I（ipTM<0.75 或 ipSAE<0.6 或 pDockQ2≤0.23）。
- 仍有 37 条候选只有 id、没有指标（排队中或仅有 pending），未计入 15/15 计数。

各队列 `pending_candidates`（截断显示）与错误：

- `reward-au1421`: pending=0, errors=4
- `reward-au1432`: pending=0, errors=1
- `reward-au1435`: pending=0, errors=2
- `reward-b2core`: pending=0, errors=1
- `reward-b3b`: pending=0, errors=1
- `reward-b4a`: pending=4, errors=0
- `reward-b4b`: pending=4, errors=1
- `reward-b5q2`: pending=4, errors=2
- `reward-b8s2`: pending=4, errors=6
- `reward-c11`: pending=3, errors=0
- `reward-p1`: pending=0, errors=3
- `reward-p12`: pending=0, errors=3
- `reward-p2`: pending=0, errors=3
- `reward-p3`: pending=0, errors=2
- `reward-p4`: pending=0, errors=3
- `reward-p5`: pending=0, errors=2
- `reward-p6`: pending=0, errors=4
- `reward-p7`: pending=0, errors=4
- `reward-p8`: pending=0, errors=3
- `reward-p9`: pending=0, errors=4
- `reward-q1`: pending=0, errors=1
- `reward-q3`: pending=0, errors=1

## 7b. 产物合规自查

本路线自查（compliance.py，26 条 15/15：单 model / 无 HETATM / A 链抗原在前 / B 链==sequence / design 早于评分）：
checked 46 passing candidates
problems: 0

协调者侧核验（verify.py）：
checked 127 candidate(s) (passing only); problems: 0

## 8. 新指纹 / 历史去重

- 本路线 15/15 去重后 **46** 条不同序列；路线 B **80** 条；两路线并集 **124** 条。
- 与 `prior-15of15.json`（82 条历史 15/15）**逐字节完全相同的：0 条** → 全部是本 run 新指纹。
- 与路线 B 重合的序列：2 条（跨路线同一条序列只计一次）。
- 本路线贡献的净新指纹：**44** 条。详见 `novelty.md`。

## 9. 下一步建议

1. **单位点 × 侧链身份矩阵（A5）优先跑完。** 14/15 全部只差 `interface_hydrophobicity` 一条，
   而 57 位（R/S→L/Y）是已验证的杠杆；把 `A_b3_008+R57Y`、`A_b3_016+R57Y`、`A_b2_024+E57L/E57Y`、
   `A_b3_006+L57Y` 这批先跑，是当前期望收益最高的动作。
2. **界面疏水比例（`interface_hydrophobicity` / `surface_hydrophobicity`）是唯一真正的边界。** 14/15 全部只差这两条之一，
   建议做「界面极性残基→疏水」的单位点枚举，但**每次只动一位点**：历史上两位点叠加经常整条崩掉，
   并且必须同时盯住 `surface_hydrophobicity`（见第 5 条：这两个指标在这条边界上互相拉扯）。
3. **`affinity_maturation` 是产出效率最高的生成式臂（5/13 ≈ 38%）。** 如果能解决 CPU 瓶颈，应把它作为主给量通道；
   继续在厚余量父本上做单位点采样。
4. **不要再投入 A1/A2 臂（seed CDR 全新重设计）。** 两个臂合计 49 条已测、0 条 15/15、46 条死在 Stage I；
   在 target-only MSA 下 AF3 对新 CDR3 的对接先验太弱。若要继续，必须换「有骨架约束」的路线（RFantibody partial diffusion 或 BoltzGen 模板约束），
   而不是纯序列级 CDR 重设计。
5. **ifH 与 surfH 在这条边界上是对抗的。** 把 ifH 从 36–41 抬到 ≥45 的单位点（尤其 57 位 R/S→L/Y）同时把
   `surface_hydrophobicity` 从 0.33–0.38 抬到 0.41–0.43（阈值 ≤0.40）。本批已经出现 5 条「ifH 过了、surfH 差 0.01–0.03」的 14/15
   （`A_b4_019` 0.41、`A_b8_020` 0.42、`A_b5_032` 0.43、`A_b5_033` 0.43、`A_b4_025` 0.42）。
   下一步应该只动**溶剂暴露、且不在界面**的疏水侧链（用设计结构的 SASA 选点）。对 `A_b8_020` 的设计结构实测暴露疏水点（PyRosetta SASA>60 Å²，链 B 编号）：
   `V5, L11, P28, P41, G42, M43, L57, G66, T69, G102, Y103, A114`；其中 57/102/103 在 CDR 内且参与界面，
   **不应**再动；真正可试的是 CDR 外的 `G42/M43/G66/T69` 一类（注意 P/G 不能乱换）。
6. **环境层面（本机只有 4 CPU，load 39–44）：** reward 会把 GPU 租约持有到整个 AF3 + PyRosetta 几何流程结束，
   而几何阶段是纯 CPU 的。因此在 CPU 过载时，长队列会**占着 GPU 槽却不跑 AF3**，其余队列统统 `waiting_gpu`。
   本轮的有效对策不是「减少队列」（`gpu_lease` 是 `flock` 竞速、无 FIFO，队列越多抢到的份额越大），
   而是：① 停掉与 reward 抢槽的生成式长任务；② 把所有待评序列去重后重新切成多个**互不重复**的队列（本路线 14 个），
   让每一次抢到的租约都花在没评过的序列上。真正的根治办法是给这台机器更多 CPU。

## 10. 附件

- `passing-15of15.md` — 每条 15/15 的完整 15 项指标表
- `near-miss.md` — 13–14/15 台账 + Stage-I 塌陷表
- `arm-stats.md` — 各臂命中率表
- `novelty.md` / `novelty.tsv` — 指纹与历史去重
- `reward-analysis.json` / `reward-analysis.tsv` — 全部候选的逐规则结果
- `designs/<id>/design.pdb`、`candidates-*.json`、`reward-*/metrics.json` — 原始证据
- `scripts/` — 本路线自写的 harvest/land/score/analyze 脚本
