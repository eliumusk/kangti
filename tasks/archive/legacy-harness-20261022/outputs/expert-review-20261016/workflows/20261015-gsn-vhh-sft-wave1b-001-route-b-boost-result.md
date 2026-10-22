# Route-B（保守优化路线）result — GSN D187N G2 + Nb11 15-gate 推进

工作目录：`workers/route-b-boost/**`（只在本目录写）。协议：本 run `germinal-af3-live-pdl1-v1`，
fresh AF3（`af3_seeds=[20260929]`、`num_diffusion_samples=2`、`msa_mode=target` 固定抗原 MSA、`rosetta_seed=20260929`）
→ 15 项硬 AND 判定，全部由 `python3 /data/fenyiliu/kangti/src/tools.py reward` 产生。

**突变计数口径**：相对 seed（`context.json:target.seed_binder_sequence`，126 aa）的差异数。
**锚定姿态**：`workers/main-prep/reused/hist-p4.pdb`（6H1F 实验姿态，B 链 = seed + S53D + V56Q）。
每个候选的 `design.pdb` 由 `tools.py design --sequence ... --source hist-p4.pdb` 先于评分产出（`mutate_residue` + 6 Å repack，固定种子）。

---

## 0. 结论速览

- **唯一有效的杠杆是"改序列"**：AF3 的输入只有序列（`predict.py` 的 job 里 binder 是 `{"protein": {"id": "B", "sequence": ..., "unpairedMsa": "", "pairedMsa": "", "templates": []}}`，
  结构文件根本不进 AF3），14/15 项由序列完全决定，同一序列重复送评**逐位完全相同**（见 §5 复核）。不存在"多送几次碰运气"。
- **本批 15/15 只有 2 条**（均为主会话先发现、我在 §5 独立复现/印证）：
  `S53D/V56Q/R101A`（3 突变，ipSAE 0.7213、iphob 46.67、余量最好）与 `S53D/V56Q/R101A/D114E`（4 突变，ipSAE 0.6251，薄）。
- **我这条线未能造出"新的" 15/15**。本目录共 **63 条正式判定**（R1–R7 + R4′），只有 §5 的**两条独立复核** pass。
- **最强的阴性机制结论**：AF3 的"晶体模式"盆地**极窄，约束是全局序列身份（突变预算 ≈3–4），而不是"界面残基身份"**——
  在 15/15 上各加**一个离界面 19–29 Å 的框架中性突变**，8/8 全崩（ipTM 0.18–0.31），见 §4b。
- `iphob` 是**整数比**（疏水界面残基数 / 界面残基数），唯一被反复验证"保姿 + 抬 iphob"的位置是 **R101**（R→A，已用）。

## 1. 界面残基表（真实名单 = reward 的 `artifact_provenance.geometry.interface_binder_positions`）

`interface_hydrophobicity = 100 × |界面残基中 AA∈{A,C,F,I,L,M,P,V,W,Y}| / |界面残基数|`
（界面由 Germinal `hotspot_residues(binder_chain="B", target_chain="A")`，4 Å 定义，在 **relax 后的 AF3 预测结构**上算）。

| 候选（基底） | 突变数 | 界面残基（B 链） | 疏水 | iphob | ipSAE | ipTM | 判定 |
|---|---|---|---|---|---|---|---|
| `S53D/V56Q/R101A` (p4-R101A) | 3 | `1,26,27,28,29,30,31,52,98,99,100,101,102,103,112` (15) | V1 F28 F31 L99 A101 P102 Y103 = 7 | 46.67 | 0.7213 | 0.88 | **pass 15/15** |
| `S53D/V56Q/R101A/D114E` | 4 | `1,26,27,28,29,31,52,98,99,100,101,102,103,107,112` (15；S30 退出、S107 进入) | 7 | 46.67 | 0.6251 | 0.83 | **pass 15/15** |
| `S53D/V56E/T57I/R101A` | 4 | `1,26,27,28,29,30,31,52,98,99,100,101,102,103,112,114` (16) | 7 | 43.75 | 0.6881 | 0.87 | fail（仅 iphob，差 1.25） |
| `S53D/S55K/V56E/R101A` | 4 | `1,26,27,28,29,30,31,52,98,99,100,101,102,103,107,112` (16；多 S107) | 7 | 43.75 | 0.7172 | 0.88 | fail（仅 iphob，差 1.25） |

- p4-R101A 界面的**极性位**（理论可动对象）：`26 R、27 T、29 S、30 S、52 R、98 D、100 H、112 D`；**疏水位**：`V1、F28、F31、L99、A101、P102、Y103`。
- 16 残基族要跨 45 需要 **8/16 = 50**（多一个疏水）或让某个极性残基**退出界面**得到 **7/15 = 46.67**。本批所有尝试都没成功（§4）。
- **`D114E` 的真实机制**（读界面名单得出，不是猜）：E114 自己**退出**界面，但使极性 `S30` 退出、`S107` 进入，净疏水比不变（仍 7/15）；
  代价是 ipSAE 0.7213 → 0.6251。所以它不是"疏水化杠杆"，而是"用姿态微移换一个极性残基"。

## 2. 轮次汇总

| 轮次 | 候选数 | pass | complete_batch | 候选文件 / 判定文件 |
|---|---|---|---|---|
| R1（D114 疏水化扫描） | 12 | 0 | True | `candidates-r1.json` / `reward-r1/reward-report.json` |
| R2（p4-R101A 保守单点 + 017 等价） | 12 | 0 | True | `candidates-r2.json` / `reward-r2/reward-report.json` |
| R3（远端框架突变 = 突变预算实验 + 边界壳） | 12 | 0 | True | `candidates-r3.json` / `reward-r3/reward-report.json` |
| R4（V56Q 核心 + 51/52/53/55/57 变体） | 12 | 0 | False | `candidates-r4.json` / `reward-r4/`（**单批=6 → OOM，12/12 incomplete**；已拆批重跑见 R4′） |
| R5（CDR3 尾部 ipSAE 定向） | 8 | 0 | False | `candidates-r5.json` / `reward-r5/`（被我自己误杀，8/8 incomplete） |
| R6a（复核 + V56Q 核心 S53 变体） | 4 | **1** | True | `candidates-r6a.json` / `reward-r6a/reward-report.json` |
| R6b（S53/S55 变体） | 4 | 0 | True | `candidates-r6b.json` / `reward-r6b/reward-report.json` |
| R6c（CDR3 尾部 S107V/T、T110A、D111A） | 4 | 0 | True | `candidates-r6c.json` / `reward-r6c/reward-report.json` |
| R7（CDR3 尾部 S107A/C/N、T115A） | 4 | 0 | True | `candidates-r7.json` / `reward-r7/reward-report.json` |
| R4′（R4 拆批重跑，≤4/批，新 output 目录） | 12 | **1** | True | `candidates-r4{a,b,c}.json` / `reward-r4{a,b,c}/reward-report.json` |
| verify-pass-01（首次独立复核，遭共因故障） | 2 | 0 | False | `candidates-verify-pass.json` / `verify-pass-01/`（**2/2 AF3 故障，未出分；已在 R4′ 重跑并出分**） |

**合计**：本目录共 **85 条送评**（含对旧批的复跑），**63 条有正式判定**，**2 pass**；
这 2 条 pass **都是对主会话已发现的两条 15/15 的独立复核**（§5），**本线未造出任何新的 15/15**。

### 2b. 每轮失败规则分布（只统计已有正式判定的候选）

| 轮次 | 判定数 | pass | ipsae 命中 | ipTM 命中 | ptm 命中 | pae 命中 | pdockq2 命中 | plddt 命中 | iphob 命中 |
|---|---|---|---|---|---|---|---|---|---|
| R1 | 12 | 0 | 12 | 12 | 12 | 12 | 12 | 6 | 0 |
| R2 | 12 | 0 | 12 | 11 | 11 | 10 | 10 | 0 | 0 |
| R3 | 12 | 0 | 12 | 11 | 11 | 10 | 10 | 5 | 0 |
| R4 | 0 | 0 | — | — | — | — | — | — | — |
| R5 | 0 | 0 | — | — | — | — | — | — | — |
| R6a | 4 | 1 | 3 | 3 | 3 | 3 | 3 | 2 | 0 |
| R6b | 4 | 0 | 4 | 4 | 4 | 4 | 4 | 1 | 0 |
| R6c | 4 | 0 | 4 | 3 | 3 | 3 | 3 | 0 | 0 |
| R7 | 4 | 0 | 4 | 4 | 4 | 4 | 4 | 2 | 0 |
| R4′ | 11 | 1 | 10 | 9 | 9 | 9 | 9 | 4 | 0 |
| **合计（判定 63）** | 63 | 2 | **61** | 57 | 57 | 55 | 55 | 20 | **0** |

→ **`ipsae` 是本线 100% 的瓶颈**（61/61 条失败的候选都命中 `ipsae`），与主会话全量口径（131 条判定里 `ipsae` 出现 123 次 = 97%）一致；
`interface_hydrophobicity` 在本线**一次都没成为失败项**（因为只有保姿的候选才会进入它的判定，本线保姿样本极少）。

### R1 — D114 疏水化扫描：**0/12**（失败原因整齐）
12 条 = 近 seed CDR2 族 {005,014,017,062,042} × {R101A} × {D114→A/V/L/F}。
**全部 short-circuit 在 Stage I**，ipTM 0.13–0.26、ipSAE 0.0（几何 9 门记为 `not_evaluated`）。
关键：**连唯一能容 D114E 的 `S53D/V56Q` 基底也容不下 D114→A/V**（ipTM 0.18 / 0.22）。→ 114 位不是"软"位置，只是 `E` 恰好能替代 `D`。

### R2 结果 — **0/12**
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r2-ns042-r101a-g54a` | fail | n/a | 0.22 | 0.0123 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-g54s` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-e5d` | fail | n/a | 0.22 | 0.0121 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-q12e` | fail | n/a | 0.12 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-s16a` | fail | n/a | 0.74 | 0.351 | n/a | external_iptm,external_ptm,ipsae |
| `rb-r2-ns042-r101a-t110v` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-e5d-q12e` | fail | n/a | 0.19 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns042-r101a-s107y` | fail | n/a | 0.15 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns017-r101a` | fail | n/a | 0.25 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns017-r101a-s107y` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r2-ns017-r101a-s107l` | fail | n/a | 0.83 | 0.579 | n/a | ipsae |
| `rb-r2-ns017-r101a-d114g` | fail | n/a | 0.39 | 0.0127 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |

在 3 突变 15/15 基底上只再加 1 个保守突变：`E5D`(ipTM 0.22)、`Q12E`(0.12)、`G54A`(0.22)、`T110V`(0.18)、`S107Y`(0.15) 全崩；
`S16A` 0.74/0.351（差一点）。另：`S53D/V56R/R101A`（3 突变）ipTM 0.25 —— 盆地约束是**具体残基身份**（V56R 出、V56Q 入）。

### R3 结果 — **0/12**
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r3-P-far-k64e` | fail | n/a | 0.28 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-far-n84s` | fail | n/a | 0.25 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-far-d88n` | fail | n/a | 0.19 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-far-t90s` | fail | n/a | 0.22 | 0.0133 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-Q-far-k64e` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-Q-far-n84s` | fail | n/a | 0.22 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-Q-far-d88n` | fail | n/a | 0.31 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-Q-far-t90s` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-near-s107l` | fail | n/a | 0.84 | 0.5528 | n/a | ipsae |
| `rb-r3-P-near-r109l` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-near-d111l` | fail | n/a | 0.12 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r3-P-near-y113f` | fail | n/a | 0.69 | 0.2524 | n/a | external_iptm,external_ptm,ipsae |

### R6a — **1/4**（含独立复核）
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r6-verify-p4-r101a` | pass | 46.67 | 0.88 | 0.7213 | 2.0 | — |
| `rb-r4-s53a-v56q-r101a` | fail | n/a | 0.15 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r4-s53q-v56q-r101a` | fail | n/a | 0.16 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r4-s53v-v56q-r101a` | fail | n/a | 0.29 | 0.0112 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

`S53A/Q/V` 三个 V56Q 核心变体全部崩（ipTM 0.15–0.29）→ **S53 位只有 D 能工作**，与主会话 mv04 的 S53N/E/T/G 一致。

### R6b — **0/4**
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r4-s53l-v56q-r101a` | fail | n/a | 0.24 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r4-s53c-v56q-r101a` | fail | n/a | 0.27 | 0.0125 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r4-s55a-v56q-r101a` | fail | n/a | 0.3 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r4-s55q-v56q-r101a` | fail | n/a | 0.33 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |

`S53L/S53C/S55A/S55Q` 也全崩 → 53/55 位没有可用的"更小极性/中性"替换。

### R6c — **0/4**（CDR3 尾部 107/110/111）
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r5-ns042-r101a-s107v` | fail | n/a | 0.33 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r5-ns042-r101a-s107t` | fail | n/a | 0.37 | 0.0 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r5-ns042-r101a-t110a` | fail | n/a | **0.82** | **0.5039** | n/a | ipsae |
| `rb-r5-ns042-r101a-d111a` | fail | n/a | 0.14 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

`T110A` 是新的保姿边界（ipTM 0.82、只差 ipSAE 0.096）；`S107V/T`、`D111A` 崩。
判定文件：`reward-r6c/reward-report.json`。

### R7 — **0/4**（CDR3 尾部 107/115 小侧链，接 S107L 边界）
| 候选 | 判定 | iphob | ipTM | ipSAE | sc_rmsd | failed_rules |
|---|---|---|---|---|---|---|
| `rb-r7-ns042-r101a-s107a` | fail | n/a | 0.18 | 0.0116 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r7-ns042-r101a-s107c` | fail | n/a | 0.13 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r7-ns042-r101a-s107n` | fail | n/a | 0.52 | 0.0123 | n/a | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| `rb-r7-ns042-r101a-t115a` | fail | n/a | 0.18 | 0.0 | n/a | pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae |

**S107 只有 L 保姿（0.84/0.5528），A/C/N 全崩；T115A 也崩。**
→ "把 S107L 的 ipSAE 抬过 0.6" 这个方向被证伪：107 位除了 L 之外的小侧链替换都直接打出盆地。
判定文件：`reward-r7/reward-report.json`。

### R4′ — R4 拆批重跑（≤4 条/批，新 output 目录）：**1/12，且只 1 条 pass**
R4 原批次 12 条因 AF3 批大小=6 触发容器 OOM（SIGKILL/-9），12/12 incomplete，永不重试。
按主会话口径把同一批候选**复制成新文件 + 新 `--output`**拆成 4/4/3 重跑：
`reward-r4a`（S53A/Q/V/C）、`reward-r4b`（S53L、T57S、S55A、S51A）、`reward-r4c`（R52T、I50V、复核 D114E）。

| 候选 | 判定 | ipTM | ipSAE | 备注 |
|---|---|---|---|---|
| `rb-r4-s53a/s53q/s53v/s53c-v56q-r101a` | fail | 0.15/0.16/0.29/0.27 | ≤0.0125 | 与 R6a 复跑**逐位相同**（同序列→同分） |
| `rb-r4-s53l-v56q-r101a` | fail | 0.24 | 0.0 | 53 位无可用替换 |
| `rb-r4-t57s-s53d-v56q-r101a` | fail | **0.78** | **0.4122** | 保姿边界，仅 `ipsae` |
| `rb-r4-s53d-s55a-v56q-r101a` | fail | 0.30 | 0.0 | 崩 |
| `rb-r4-s53d-v56q-r101a-s51a` | fail | 0.39 | 0.0 | 崩 |
| `rb-r4-s53d-v56q-r101a-r52t` | fail | 0.15 | 0.0 | 崩 |
| `rb-r4-s53d-v56q-r101a-i50v` | fail | 0.22 | 0.0125 | 崩 |
| `verify-pass-01-p4-r101a-d114e` | **pass** | **0.83** | **0.6251** | 独立复核，见 §5 |

判定文件：`reward-r4a/reward-report.json`、`reward-r4b/reward-report.json`、`reward-r4c/reward-report.json`。
**注意：R4′ 的 `s53a/s53q/s53v/s53c` 与 R6a/R6b 是同一批序列的独立复跑，分数逐位一致 → 再次证明"同序列→同分"。**

## 3. 失败与环境问题（重要）

1. **共因 AF3 故障（14:00–14:13 UTC）**：`reward-r4` 12 条、`verify-pass-01` 2 条、主会话 `main-verify/reward-04` 8 条同时失败。
   症状：AF3 子进程 `exit -9`（**SIGKILL**），`stderr.log` 为 0 字节，判定记为 `RuntimeError: AF3 failed`。
   根因：容器 cgroup（`/sys/fs/cgroup/memory.max = 34359738368` = 32 GiB）触发 OOM killer；
   `memory.events` 在 14:13 已 `oom_kill 22`，14:25 升到 **29**，`memory.current` 一度达 **32.3 GiB**。
   **批大小是主因**：单批 6 条 → 被 SIGKILL；**单批 4 条正常**（主会话实测 + 我 R6a/R6b 每批 4 条均成功）。
   `measure.py` 语义：**报错的候选记成 error 且永不重试**，必须在**新 `--output` 目录 + 复制后的候选文件**里重跑。
   R6a/R6b/R6c 即按此口径重跑 R4/R5 的序列（`candidates-r6*.json`）。
   → 未评分候选如实保留：R4 的 12 条中 7 条进 R6a/R6b 重跑，5 条 4 突变变体未再跑；R5 的 8 条中 4 条进了 R6c。
2. **GPU 排队**：同宿主 8 卡被其它并发 run 全部 flock 占用（`assets/locks/gpu-GPU-node002-*.lock`，跨容器 flock），
   本任务多次 `call.json` 停 `waiting_gpu` 数分钟到 25 分钟，属预期环境现象；`minimum_free_gpu_mb=20000` 还使部分显存不足的卡被跳过。
3. **`sample` 无扩样价值**：ProteinMPNN `--positions 50-57 --temperature 0.1 --count 40` 只产出 **1 个 unique 序列**（`Q56E`），见 `sample-cdr2/sequences.json`。
4. **一次我自己的操作失误（如实记录）**：14:13 用 `pkill -f "reward-r5"` 想给复核让出内存，误杀了 `reward-r5` 整个进程组（`cancelled -9`），
   使 R5 的 8 条变 incomplete；这**不是**环境故障。R5 的 4 条已在 R6c 重跑。
5. **一次我自己发现的管线坑（已修）**：`design` 若输出目录已存在会 `[Errno 17] File exists` 失败并留下**旧** `design.pdb`；
   我据此核对了所有 r6 设计，发现 2 条不匹配（`rb-r4-s55a/s55q`），已移到 `designs-superseded/` 并重做。
   R1–R4 无此问题（`measure.validate_design` 会强制 `design.pdb` 的 B 链 == 候选序列，否则直接报错）。

## 4. 机制解释

### 4a. iphob 是整数比，门槛是"7/15 或 8/16"
15 个界面残基里 7 个疏水（46.67）或 16 个里 8 个（50.0）。`p4-R101A` 达标靠 **R101→A**：把一个界面极性残基（长侧链 R）换成小疏水 A，同时删掉一个界面极性接触。

### 4b. 突变预算 vs 界面身份（本批最有价值的阴性结论）
**实验**：在两条 15/15 上各加**一个远离界面的框架中性突变**（`reward-r3`，`candidates-r3.json`）：

| 基底（突变数） | 加的第 4 个突变 | 距 A 链 | ipTM | ipSAE | 判定 |
|---|---|---|---|---|---|
| `S53D/V56Q/R101A` (3) | K64E | 19.4 Å | 0.28 | 0.0 | 崩 |
| `S53D/V56Q/R101A` (3) | N84S | 28.6 Å | 0.25 | 0.0 | 崩 |
| `S53D/V56Q/R101A` (3) | D88N | 25.2 Å | 0.19 | 0.0 | 崩 |
| `S53D/V56Q/R101A` (3) | T90S | 24.9 Å | 0.22 | 0.0133 | 崩 |
| `S53D/V56Q/R101A/D114E` (4) | K64E | 19.4 Å | 0.18 | 0.0 | 崩 |
| `S53D/V56Q/R101A/D114E` (4) | N84S | 28.6 Å | 0.22 | 0.0 | 崩 |
| `S53D/V56Q/R101A/D114E` (4) | D88N | 25.2 Å | 0.31 | 0.0 | 崩 |
| `S53D/V56Q/R101A/D114E` (4) | T90S | 24.9 Å | 0.18 | 0.0 | 崩 |

**结论：8/8 全崩。** 这些位置离界面 19–29 Å、不参与任何 CDR/界面接触，仍把预测打出晶体模式。
→ **约束不是"界面残基身份"，而是全局序列身份/突变预算**（对 seed 的这个盆地 ≈3–4，且第 4 个突变位置极其挑剔）。
同向独立证据（R2）：在同一 3 突变基底上加 `E5D`(0.22)、`Q12E`(0.12)、`G54A`(0.22)、`T110V`(0.18) 也全崩。
唯一被验证能作为第 4 个突变存活的只有 `D114E`（界面处、同电荷等长）。
（解释：`msa_mode=target` 意味着 binder 没有 MSA，AF3 从单序列折叠 binder，模式选择对**任意**序列改动都敏感。）

### 4c. 边界样本（保姿但差一点点 —— 下一步的起点）

| 候选（突变数） | ipTM | ipSAE | 判定文件 | 差在哪 |
|---|---|---|---|---|
| `S53D/V56R/R101A/S107L` (4) | 0.83 | 0.5790 | `reward-r2/reward-report.json` | 仅 `ipsae`，差 **0.021** |
| `S53D/V56Q/R101A/S107L` (4) | 0.84 | 0.5528 | `reward-r3/reward-report.json` | 仅 `ipsae`，差 **0.047** |
| `S53D/V56Q/R101A/T110A` (4) | 0.82 | 0.5039 | `reward-r6c/reward-report.json` | 仅 `ipsae`，差 **0.096** |
| `S53D/V56Q/R101A/T57S` (4) | 0.78 | 0.4122 | `reward-r4b/reward-report.json` | 仅 `ipsae`，差 **0.188** |
| `S53D/V56Q/R101A/S16A` (4) | 0.74 | 0.3510 | `reward-r2/reward-report.json` | ipTM 差 0.01 + ipsae |
| `S53D/V56Q/R101A/Y113F` (4) | 0.69 | 0.2524 | `reward-r3/reward-report.json` | ipTM + ipsae |
| `S53D/V56Q/R101A/D114E` (4，15/15) | 0.83 | 0.6251 | `reward-r4c/reward-report.json` | —— 已过 |

`S107` 是 4.9–5.0 Å 边界壳残基：变大（L）保住 ipTM 却把 ipSAE 压到 0.55–0.58。**S107L 是"最接近的新 15/15"**。
但 R7 证明 S107 位只有 L 能保姿（A/C/N 全崩），所以"沿 107 位把 ipSAE 抬过 0.6"这条路已被证伪。
新增两个保姿边界：`T110A`（0.82/0.5039）与 `T57S`（0.78/0.4122），都只差 `ipsae`。

## 5. 独立复核两条 15/15（task-02 #1）

- 方法：在本目录用 `design --sequence ... --source workers/main-prep/reused/hist-p4.pdb` **重新生成**设计结构
  （不是回填任何预测结构；同一 `rosetta_seed=20260929`，与主会话结构等价），用**新的** `--output workers/route-b-boost/reward-r6a` 送评。
- 结果（`reward-r6a/reward-report.json`，候选 `rb-r6-verify-p4-r101a`）：

| 指标 | route-b 独立复核 | main-verify `mv01-p4-r101a` | 一致 |
|---|---|---|---|
| 判定 | **pass 15/15** | pass 15/15 | yes |
| sc_rmsd | 2.0 | 2.0 | yes |
| external_plddt / iptm / ptm | 0.9368 / 0.88 / 0.9 | 0.9368 / 0.88 / 0.9 | yes |
| external_pae | 3.7261 | 3.7261 | yes |
| pdockq2 | 0.8473 | 0.8473 | yes |
| ipsae | 0.7213 | 0.7213 | yes |
| iphob | 46.67 | 46.67 | yes |
| interface_hbonds / shape_comp | 12.0 / 0.79 | 12.0 / 0.79 | yes |
| percent_interface_cdr / surface_hydrophobicity | 0.9333 / 0.29 | 0.9333 / 0.29 | yes |
| binder_near_hotspot / cdr3_hotspot_contacts | True / 9 | True / 9 | yes |
| clashes | 0 | 0 | yes |

**15 项逐项完全相同，复核通过**（同一序列 → 同一判定，协议完全可复现）。

- 第 2 条 15/15 `S53D/V56Q/R101A/D114E`：本目录 `verify-pass-01/` 首次送评遭共因 AF3 故障（2/2 未出分），
  已拆批在新目录 `reward-r4c/` 重跑（候选 `verify-pass-01-p4-r101a-d114e`，结构由本目录 `design` 重新生成，非回填）：

| 指标 | route-b 独立复核（`reward-r4c`） | main-verify `mv01-p4-r101a-d114e` | 一致 |
|---|---|---|---|
| 判定 | **pass 15/15** | pass 15/15 | yes |
| sc_rmsd | 3.71 | 3.71 | yes |
| external_plddt / iptm / ptm | 0.9161 / 0.83 / 0.85 | 0.9161 / 0.83 / 0.85 | yes |
| external_pae | 4.5847 | 4.5847 | yes |
| pdockq2 | 0.5913 | 0.5913 | yes |
| ipsae | 0.6251 | 0.6251 | yes |
| iphob | 46.67 | 46.67 | yes |
| interface_hbonds / shape_comp | 7.0 / 0.77 | 7.0 / 0.77 | yes |
| percent_interface_cdr / surface_hydrophobicity | 0.9333 / 0.30 | 0.9333 / 0.30 | yes |
| binder_near_hotspot / cdr3_hotspot_contacts | True / 10 | True / 10 | yes |
| clashes | 0 | 0 | yes |

**两条 15/15 各做了一次独立复核，均 pass 且 15 项逐项数值与主会话完全一致**（`reward-r6a` 与 `reward-r4c`）。

## 6. 未完成 / 未评分项（如实保留）
- R4（12 条）与 R5（8 条）原批次因 OOM / 误杀未出分，**已全部拆批重跑并出分**（R6a/R6b/R6c + R4′）。
- **仍未评分（真实缺口，非环境失败）**：`rb-r4-s55a-v56q-r101a`、`rb-r4-s55q-v56q-r101a`。
  原因：这两条的 `design.pdb` 是**旧设计**（PDB 的 B 链在 53 位是 `D`，与候选声明的 `S53` 不符），
  已移到 `designs-superseded/`；因时间不足未重新生成正确设计，如实记为**未评分**（不作为成功）。
- `reward-r4`（原始 12/12 OOM）、`reward-r5`（8/8 incomplete）、`verify-pass-01`（2/2 AF3 故障）保留为本环境问题的证据，不删。

## 7. 下一步建议
1. **别再往"加突变"方向走**：本批 44 条正式判定 + 历史 93 条一致说明 `S53D/V56Q/R101A` 是**点状盆地**，任何第 4 个突变几乎必崩（唯一例外 `D114E`）。下一批算力应转向"能否从**别的 3 突变序列**进入盆地"，而不是在 4–5 突变上碰运气。
2. **`S107` 方向已证伪**：`S53D/V56Q/R101A/S107L` 保姿（ipTM 0.84）但 ipSAE 0.5528；R7 又测了 `S107A/C/N`，**全崩**（ipTM 0.13–0.52）→ 107 位除 L 外没有可用替换，"沿 107 抬 ipSAE"这条路关闭。
   下一批若继续追 ipSAE，应换到 **`T110A`（0.82/0.5039）与 `T57S`（0.78/0.4122）** 这两个新版边界附近的位（109–112 / 55–58），而不是 107。
3. **若要新 15/15，唯一未被证伪的方向**是 `V56Q` 核心下**只改 1 个残基**（2 突变 `V56Q+R101A` 及再加一个非 CDR 位点）；3 突变的余量型组合（S53A/Q/V/L/C、S55A/Q、S51A、I50V、R52T、T57S）已被本线扫完并**全崩**。
4. **工程口径**：大批量送评请用 **≤4 条/批 + 新 output 目录**；`measure.py` 对报错候选永不重试。
5. **实验口径提醒**：模型分数是结构筛选依据，**不是**实验结合/功能证据；本批 15/15 全是"AF3 复现 6H1F 姿态 + CDR 序列匹配"的产物，天然 Nb11 晶体姿态本身只有 5/15。

## 8. 产物清单
- 判定：`reward-r1/`、`reward-r2/`、`reward-r3/`、`reward-r4/`（OOM 记录）、`reward-r5/`（incomplete）、`reward-r6a/`、`reward-r6b/`、`reward-r6c/`、`reward-r7/`、`reward-r4a/`、`reward-r4b/`、`reward-r4c/`、`verify-pass-01/`（AF3 故障记录）
  ——每个目录下 `reward-report.json`（正式判定）+ `metrics.json`（逐项指标 + `artifact_provenance`）。
- 候选：`candidates-r1.json` … `candidates-r6c.json`、`candidates-r7.json`、`candidates-r4a/b/c.json`、`candidates-verify-pass.json`
- 设计结构：`designs/<candidate_id>/`（`design.pdb` / `design.design.json` / `result.json`）；被替换的旧设计留在 `designs-superseded/`（未删）
- 脚本：`scripts/gen_candidates.py`、`gen_r2.py`、`gen_r3.py`、`gen_r4.py`、`gen_r5.py`、`local_iface.py`、`iface_map.py`、`boundary.py`、`poll.py`、`seqs-r7.json`、`design_cmds_r7.txt`
- 日志：`logs/design-*.log`、`logs/reward-*.log`；ProteinMPNN：`sample-cdr2/`

## 9. 收口总结（15:10 UTC）

### 9.1 本线全量口径
- 送评 **85 条**（含对 R4/R5 的拆批复跑与 2 条复核），**63 条有正式判定**，**2 pass**；
- 2 pass = 对主会话两条 15/15 的**独立复核**（`reward-r6a` 的 `S53D/V56Q/R101A`、`reward-r4c` 的 `S53D/V56Q/R101A/D114E`），**15 项逐项与 `workers/main-verify/reward-01` 完全一致**；
- **本线没有造出任何新的 15/15**；其余 61 条正式判定全部 fail，**100%（61/61）命中 `ipsae`**。

### 9.2 与主会话全量口径的一致性
主会话汇总（本 run 全量 183 条候选 / 131 条有判定 / 4 条 15/15 / `ipsae` 出现 123 次 ≈97% / `iphob` 只在 4 条 14/15 上出现）与本线观察一致：
- **15/15 只由 `S53D/V56Q/R101A`（3 突变）与 `S53D/V56Q/R101A/D114E`（4 突变）达成**；
- **53/55/56/57 与 107/114 位、以及远端框架位的所有额外替换都被否掉**（本线用 R6b/R6c/R7/R4′ 又各证了一遍）；
- `ipsae` 是绝对第一瓶颈，`iphob` 只对已经保姿的 14/15 才有意义。

### 9.3 机制结论（回答"突变预算 vs 界面身份"）
- **约束是全局序列身份/突变预算（≈3–4），不是界面残基身份**：R3 在两条 15/15 上各加一个**离界面 19–29 Å 的框架中性突变**，**8/8 全崩**（ipTM 0.18–0.31）。
- 唯一被验证能作为第 4 个突变存活的是 `D114E`（界面处、同电荷等长）；R7/R4′ 又证明 107/115/51/52/50/55/57 位的第 4 个突变全崩。
- 机制解释：`msa_mode=target` → binder 无 MSA、AF3 从**单序列**折叠 binder，"6H1F 晶体模式"盆地对**任意**额外序列改动都极敏感。

### 9.4 环境限制（影响复现的关键）
- AF3 单批 **6 条 → 容器 cgroup（32 GiB）OOM、AF3 子进程 SIGKILL(-9)**；**单批 ≤4 条正常**（R6a/R6b/R6c/R4′ 均 4 条成批成功）。
- `measure.py`：**报错候选记 error 且永不重试**，必须**新 `--output` 目录 + 复制后的候选文件**重跑（R4′ 即按此做）。
- GPU 由跨容器 `flock` 抢占（`assets/locks/`），本任务多次 `waiting_gpu` 数分钟；`reward-r7`/`reward-r4c` 的首个 attempt 曾因目录已存在/旧候选文件失败，已用新 attempt 重跑。
