# route-a-anchored — 生成式路线（姿态锚定）结果

工作目录：`workers/route-a-anchored/**`；workspace = `/data/fenyiliu/kangti/runs/20261015-gsn-vhh-sft-wave1b-001`
时间窗：2026-10-15 13:13–14:00 UTC（硬截止 16:04:42）。

## 0. 结论摘要

- **真的跑了生成式工具并送进 `reward` 拿到正式判定**：本批新跑 IgGM 6 个 lane（全部跑完，
  272 个样本、124 条唯一 B 链）；BoltzGen 本批**零产出**（GPU 租约饥饿，见 §4.3）；
  另复用上一 run 已固化的 BoltzGen/IgGM 序列库（标注为历史复用）。
- 按 task-01 §5.3 + feedback-01/02 过滤后，共 **26 条**候选（分 3 批）送 `reward`：
  **26/26 全部 `fail`，0 条 15/15**；**26 条全部在 stage-i 短路**（先评 6 条预测类规则，
  一旦 `ipsae` 不过就跳过 Rosetta 阶段的 9 条界面规则），`ipsae` 26/26 未过。
- 最佳生成式候选（只差 `ipsae` 一项，其余 5 条预测规则全过、9 条界面规则因短路未评）：
  `gp-S53D_V56E-R101A`（ipTM 0.81、ipSAE 0.4817、pDockQ2 0.6195、pAE 4.95、pLDDT 0.926）、
  `gp-S53N_V56E-R101A`（0.79 / 0.4557 / 0.4562 / 5.30）、`gp-S53D_V56S-R101A`（0.79 / 0.4267 / 0.4285 / 5.57）。
- **核心机制发现**：生成式工具（IgGM/BoltzGen）能提出 `S53D`，但**从未提出 `V56Q`**
  （位置 56 的提案分布：S×160、D×37、I×20、T×16、P×15、G×10、L×9、E×6、N×3、K×1，Q×0）。
  而 `V56Q` 恰好是唯一能把 ipSAE 抬过 0.6 的残基（p4=`S53D/V56Q` ipSAE 0.7213，其余 56 位替换仅 0.43–0.48）。
  → **生成式路线在“≤3 突变窗口”内无法复现唯一有效配方**；它提出的 CDR2 组合要么整体崩姿态（50/52/55/57），
  要么保姿但卡在 `ipsae`（53+56 但 56≠Q）。

> **§0 结论在追加任务 02 后被细化（见 §7–§9，原结论保留不删）**：`V56Q` 并非 56 位唯一能过
> `ipTM/ipSAE` 的残基 —— `V56K`（ipSAE 0.7122）与 `V56Y`（ipSAE 0.6852）同样合格；
> 但两者都卡在 `interface_hydrophobicity` 43.75（14/15），**只有 `V56Q` 同时过 iphob（46.67）→ 15/15**。
> 另：§7 的流水线对照 `ctrl-p4-R101A` 已复现 15/15，证明本路线的锚定 repack 与评分链路正常。

## 1. 生成式工具实际调用与产出

### 1.1 IgGM（本批新生成）
入口：`python3 /data/fenyiliu/kangti/src/generate.py --tool iggm --gpus 0,1,2,4,6,7 --workspace <WS>
--output workers/route-a-anchored/gen-iggm-fresh/<lane> -- --fasta <masked fasta>
--antigen workers/main-prep/seed-complex-repaired.pdb --epitope 74 83 85 --num_samples N
--temperature t --run_task design`（`--epitope` 号从 1 起、按抗原链顺序）

| lane | 屏蔽位置(1-based) | num_samples | T | 样本文件 | 唯一B | 唯一非seed | ≤3 CDR差异 | 唯一进窗(§5.3) |
|---|---|---|---|---|---|---|---|---|
| cdr2_t10 | 50..57 | 64 | 1.0 | 64 | 35 | 35 | 21 | — |
| cdr2_t15 | 50..57 | 64 | 1.5 | 64 | 32 | 32 | 21 | — |
| cdr12_t10 | 25..32,50..57 | 48 | 1.0 | 48 | 46 | 46 | 1 | — |
| focus5356 | 53,56 | 32 | 1.0 | 32 | **1** | 0 | 0 | — |
| focus5256 | 52,56 | 32 | 1.0 | 32 | **1** | 0 | 0 | — |
| focus_c2tip | 53,55,56,57 | 32 | 1.0 | 32 | 9 | 9 | 9 | 3 |

原始产物：fasta+pdb 在 `<workspace>/outputs/<lane>_{n}.fasta|.pdb`（因入口 `--output` 不转发给工具，见 §4.2），
`step.json`/stdout/stderr 在 `gen-iggm-fresh/<lane>/`。

**关键观察**：只屏蔽 2 个位置（53,56 或 52,56）时 IgGM 在 **32/32 样本里全部还原野生型 S53/V56**，
不产生任何提案；放宽到 4 位（53,55,56,57）时变化只落在 **55/57**。

### 1.2 BoltzGen `nanobody-anything`（本批尝试，零产出）
本批自建配置（指向只读 seed，A 链=抗原、B 链=修好的 seed 骨架）：
`gen-config/spec_cdr2.yaml`+`scaffold_cdr2.yaml`（`design.res_index: 50..57`）与
`spec_cdr12.yaml`（`25..32,50..57`）。命令（`--gpus 3,5`）：
```
python3 src/generate.py --tool boltzgen --gpus 3,5 --workspace <WS> \
  --output workers/route-a-anchored/gen-boltzgen-fresh/cdr2-r2 \
  -- run --protocol nanobody-anything --num_designs 88 --budget 88 --devices 1 --num_workers 0 \
     --output <...>/gen-boltzgen-fresh/cdr2-r2 <...>/gen-config/spec_cdr2.yaml
```
**实际产出 0 条**：先长期停在 `waiting_gpu`，最终 `step.json` 终态为
`cdr2-r2 → failed`（拿到 gpu 3 后其内部 `main.py ... folding.yaml` 被 **SIGKILL(-9)** 杀死，
原文：`subprocess.CalledProcessError: ... died with <Signals.SIGKILL: 9>`，即同容器 OOM）、
`cdr12-r2 → timeout`（gpu 5，1 h 超时），
`intermediate_designs_inverse_folded/*.cif` 计数均为 0（`gen-boltzgen-fresh/*/step.json`、`*.nohup.log`）。
原因见 §4.3（`GPU-node002` 租约命名空间 8 锁全被同宿主并发 run 持有 + 需 ≥24 GB 空闲卡）。

### 1.3 复用历史生成式产物（只读，标注“历史复用 ≠ 本批新生成”）
- `.../20261013-gsn-vhh-panel2-001/workers/gen-iggm-rfab/iggm-unique.json`（160 条）与
  `iggm-cdr12-unique.json`（64 条）→ 已复制到 `input-library/`。
- `.../20261015-gsn-vhh-sft-wave1-001/workers/route-a-gen/iggm-{cdrall,cdr2,cdr12}/out/*_*.fasta`（89 条唯一非 seed）
  与 `gen-a0{1..4}/out/intermediate_designs_inverse_folded/*.cif`（142 条唯一非 seed）——
  上一 run 的 BoltzGen 姿态锚定产物（其中 `gen-a04` 用的就是 CDR2-only spec）。

## 2. 前置筛选与落回锚定姿态

脚本：`filters/library_filter.py`（汇总+窗口过滤）、`filters/build_panel{,_fresh,_trim}.py`（构候选）、
`prep-scripts/repack_batch.py`（PyRosetta `mutate_residue`，pack_radius=6.0，`-constant_seed -jran 20260929`）。
全部去重后 **428 条唯一非 seed 序列**（见 `filters/library-all.json`）。

窗口规则：
1. 与 seed 总差异 ≤3（含 R101A；feedback-02 §1.1）；
2. CDR2（50..57）内差异 ≤2；
3. CDR2 不得引入带正电（K/R）或体积过大（≥167 Å³ ≈ F/Y/W/K/R）侧链。
   注：若按“不得比 seed 更大”字面执行会连已验证 15/15 的 `S53D` 都排除，故采用宽口径，
   并在 `library-all.json` 同时记录 `cdr2_bad_strict`/`cdr2_bad` 供复核。

淘汰计数：历史库 399 条唯一非 seed → 8 条进窗；本批新生成 122 条唯一非 seed → 7 条进窗；
另投影出 5 个 BoltzGen CDR2 对（去掉它同时引入的 R52 改动）。共 repack **26 条**
（`repack-anchored-hp4/` 13 条、`repack-fresh-hp4/` 7 条、`repack-trim-hp4/` 6 条），
`--source workers/main-prep/reused/hist-p4.pdb`（与 `seed-complex-repaired.pdb` 的 A/B CA 坐标逐原子一致，max dev 0.000 Å）。
所有 design.pdb 通过校验：链序 A→B、B 链序列与提交 `sequence` 完全一致、`clashes_ca=0`、
`cdr3_hotspot_contacts=10`、`percent_interface_cdr≈0.95`。

`R101A` 为默认叠加（feedback-01/02）；**未使用 `D114E`**（feedback-01：它只在 `V56Q` 背景保姿，
且把 ipSAE 从 0.7213 压到 0.6251）。

## 3. 送评与正式判定（26/26 fail）

| 批次 | 候选文件 | reward 目录 / report | 条数 | pass |
|---|---|---|---|---|
| 1 | `candidates-01.json` | `reward-01/reward-report.json` | 13 | 0 |
| 2 | `candidates-02.json` | `reward-02/reward-report.json` | 7 | 0 |
| 3 | `candidates-03.json` | `reward-03/reward-report.json` | 6 | 0 |

全部 `complete_batch=true`、`pending_candidates=[]`、`short_circuit_counts={"stage_i": N}`。
逐条指标汇总：`results-all.tsv` / `results-all.json`。失败规则频次：`ipsae` 26、`pdockq2` 23、
`external_iptm` 23、`external_ptm` 23、`external_pae` 22、`external_plddt` 8。

**批次 1（13 条，`R101A` + 2 个 CDR 位）：**
| id | B 链改动 | 失败项 | pdockq2 | ipTM | ipSAE | pAE | pLDDT |
|---|---|---|---|---|---|---|---|
| gp-S53D_V56E-R101A | S53D,V56E,R101A | ipsae | 0.6195 | 0.81 | 0.4817 | 4.95 | 0.926 |
| gp-S53N_V56E-R101A | S53N,V56E,R101A | ipsae | 0.4562 | 0.79 | 0.4557 | 5.30 | 0.915 |
| gp-S53D_V56S-R101A | S53D,V56S,R101A | ipsae | 0.4285 | 0.79 | 0.4267 | 5.57 | 0.914 |
| gv-boltzgen-R52P_V56T-R101A | R52P,V56T,R101A | pdockq2,iptm,ptm,pae,ipsae | 0.0975 | 0.59 | 0.1388 | 8.08 | 0.883 |
| gp-S53D_V56T-R101A | S53D,V56T,R101A | pdockq2,iptm,ptm,pae,ipsae | 0.0389 | 0.43 | 0.0117 | 10.24 | 0.867 |
| gv-boltzgen-R52S_V56E-R101A | R52S,V56E,R101A | pdockq2,iptm,ptm,pae,ipsae | 0.0349 | 0.26 | 0.0139 | 10.21 | 0.846 |
| gp-S55G_V56T-R101A | S55G,V56T,R101A | +plddt | 0.0105 | 0.13 | 0.0000 | 16.86 | 0.626 |
| gv-boltzgen-R52G_V56S/T、R52S_V56S/T、gv-iggm-I50T_T57S、I50V_T57N | (见 results-all.tsv) | +plddt(部分) | 0.011–0.016 | 0.13–0.25 | 0.0000 | 13.1–17.4 | 0.59–0.83 |

**批次 2（7 条，本批新生成 IgGM 窗口内 + R101A）：** 全部 `stage_i` 短路（`ipsae` 0–0.068、
ipTM 0.15–0.49）。逐条见 `results-all.tsv`；最接近的是 `gf-S55G_T57A-R101A`（pdockq2 0.0776、ipTM 0.49、ipSAE 0.0679）。

**批次 3（6 条，把多突变生成设计裁剪到“单个最小 CDR2 改动 + R101A”，feedback-02 §1.2）：**
`gt-V56T-R101A` 是唯一保住了部分姿态的（pdockq2 0.216、ipTM 0.69、pAE 6.85、pLDDT 0.900，仍 `ipsae` 0.2618 不过）；
其余 `R52P/R52S/S53D/I50V/S55G + R101A` 全部崩（ipTM 0.17–0.22）。

> 说明：`stage_i` 短路意味着表中“失败项”只是 6 条预测类规则里实际未过的；Rosetta 阶段的 9 条
> （sc_rmsd、clashes、iphob、hbonds、shape_comp、percent_interface_cdr、binder_near_hotspot、
> cdr3_hotspot_contacts、surface_hydrophobicity）**因短路未评估**（`not_evaluated_rules`）。
> 因此“只差 ipsae”≠14/15，而是“6 条预测规则里过了 5 条”。

## 4. 环境/工具问题（原文摘要）

1. **`src/generate.py --gpus` 默认 `0,1`**：最初 5 个生成 lane（3 个 IgGM focus + 2 个 BoltzGen）全挤在 0/1 号卡上（`step.json` `gpu_index`
   为 None/0/1），长期 `waiting_gpu`。显式传 `--gpus 0,1,2,4,6,7` 后 IgGM 立刻拿到 2/4/0 号卡并跑完。
2. **入口 `--output` 不转发给工具**：它只是“步骤目录”；工具的 `--output` 必须写在 `--` 之后。
   否则 IgGM 按默认落到 `<workspace>/outputs/`（本批已实际踩到，产物 100% 保留在 `outputs/`，未覆盖/删除）。
3. **GPU 租约饥饿（零产出）**：`GPU-node002` 命名空间的 8 个锁实测全部 HELD（卡本身多为空闲，
   2.5 GB 上下文）；BoltzGen 需 `minimum_free_gpu_mb=24000`，系统里已无 ≥24 GB 空闲卡 →
   5 个 BoltzGen 提交（含重试）全部停在 `waiting_gpu`，**零产出 0 条**，未收到任何工具报错。
   本 run 内 3 个 reward 调用（`route-a-anchored/reward-01`、`route-b-boost/reward-r2`、`main-verify/reward-0{2,3}`）
   也争同一批锁：reward-02/03 分别于 13:35:23/13:51:29 抢到 GPU7 并完成，reward-01 排队 21 分钟后于 13:45 拿到 GPU0。
4. 入口对非 reward 工具要求输出目录必须是新目录（重复用同一目录 → `FileExistsError`），
   故 BoltzGen/IgGM 重试用 `-r2` 目录；失败目录原样保留。

## 5. 机制分析

1. **ipSAE 是本路的“卡门”**：26/26 候选都先撞 `ipsae`。生成式候选分两类——(a) 改动落在
   CDR2 的 50/52/55/57 → AF3 直接崩（ipTM 0.13–0.59、pAE >8）；(b) 改动落在 53+56（BoltzGen 的
   `S53D/V56{X}` 投影）→ 保住晶体模式（ipTM 0.79–0.81、pAE 5.0–5.6、pDockQ2 0.43–0.62），
   但 ipSAE 只有 0.43–0.48 < 0.6。
2. **`V56Q` 不可替代且生成式工具不可及**：位置 56 的生成式提案里 **Q 出现 0 次**；
   而 56 位换任何其它残基（S/T/E/N/I…）ipSAE 都掉到 0.43–0.48，只有 `V56Q` 给 0.7213。
   与此对照，位置 53 生成式工具**能**提出 `D`（10 个设计）——所以生成式路线“会找 53、不会找 56”。
   把生成式的 `S53D` 单独拿出来（`gt-S53D-R101A`）反而崩（ipTM 0.21）：**必须与 V56Q 成对**才有效。
3. 这与 feedback-01/02 的定量边界一致并给出因果补充：AF3 晶体模式盆地 = 与 seed 差 ≤3 个残基，
   且盆地内的“存活坐标”非常窄；本路线证明**盆地内的存活点不是“离 seed 近”就能命中**，
   而是要求 CDR2 恰好落在 `S53D/V56Q` 这一对特异性组合上。
4. `interface_hydrophobicity` 定义已核对 `src/biology/geometry.py:89`：
   `100 × |{A,C,F,I,L,M,P,V,W,Y}| / |界面残基|`（界面 = AF3 relax 复合物中 B 链距 A 链 ≤6 Å 的残基）。
   `R101A` 有效是因为 101 位本就在界面名单里，R→A 相当于 +1 疏水而不增加界面残基数（7/15=46.67）；
   任何多出来的界面残基都会把比例压到 43.75（差 1.25）。

## 6. 下一步建议

1. **生成式工具在这个靶点上缺少保守提案能力**：若仍要生成-驱动，须把先验写进 mask
   （例如把 57 固定为野生型 T、只放开 53 与 56 并要求侧链体积不增），或改用
   `tools.py sample --positions 53,56` 的本地位点提案；否则 IgGM/BoltzGen 的多样性永远落在 50/55/57。
2. 若还要提 15/15：唯一有证据的配方是 `S53D/V56Q[-like] + R101A`（±`D114E` 只在 V56Q 背景），
   与生成式路线的产出正交；建议由保守路线继续扫 53 位 + 56=Q 核心。
3. 本 run 内 reward 调用应按 run 级串行化（或更早占位），避免同 run 3 个 reward 互相抢 `GPU-node002` 锁；
   BoltzGen 这类 24 GB 工具需要预留空闲卡，否则必然零产出。
4. 保留所有失败记录：`reward-01/02/03/`、`repack-*-hp4/`、`gen-iggm-fresh/`、`gen-boltzgen-fresh/`、
   `<workspace>/outputs/`、`filters/`、`results-all.{tsv,json}`。

---

# 追加任务 02（位置 56 的 ipSAE 景观）— 已完成

## 7. 流水线对照（control）

为验证“0/26”不是我的落姿态/repack 管线的伪影，用**历史已验证配方**（非生成式设计）做了一次对照：
`ctrl-p4-R101A` = `S53D/V56Q/R101A`（3 突变），`--source workers/main-prep/reused/hist-p4.pdb`，
候选文件 `candidates-04.json`，判定 `reward-04/reward-report.json`。

**结果：pass 1/1 → 15/15**，与历史逐项一致：
sc_rmsd 2.00、clashes 无、pDockQ2 0.8473、pLDDT 0.9368、ipTM 0.88、pTM 0.90、pAE 3.7261、
**ipSAE 0.7213**、iphob 46.67、hbonds 12、shape_comp 0.79、surface_hydrophobicity 0.29。
→ 说明 §2 的锚定 repack 管线与评分链路正常，前 26 条生成式候选的 fail 是序列本身的性质。

## 8. 56 位扫描：固定 `S53D/V56X/R101A`，X 全谱

结构生成（先于评分）：`prep-scripts/repack_batch.py --source workers/main-prep/reused/hist-p4.pdb`
（等价于 `tools.py design --sequence ... --source ...`：PyRosetta `mutate_residue`、pack_radius 6.0、
`-constant_seed -jran 20260929`），15 条全部 `ok`、`clashes_ca=0`（`repack-sb56-hp4/report.json`）。
候选 `candidates-08.json`（15 条；`note` 写明突变集与突变数=3）；判定 `reward-08/reward-report.json`。
背景 53=D、101=A 固定；X ∈ {N,D,H,Y,W,F,K,R,M,L,I,A,G,P,C}；S/T/E 三条来自任务 01 的 `gp-*`（不必重跑），Q 来自 mv01。

### 8.1 结果表：`S53D/V56X/R101A`，X 扫描（背景 53=D、101=A 固定；每条 n_mut=3）

`iphob` 仅在候选走到 Rosetta 阶段（未 stage-i 短路）时才有值；短路者如实记为 `not_evaluated`。
来源：X=S/T/E → 任务 01 的 `gp-S53D_V56X-R101A`（`reward-01`）；X=Q → 本文件 §7 的 `reward-04` 对照
（与主会话 `main-verify/reward-01` 的 `mv01-p4-r101a` 完全一致）；其余 X → `reward-08`。

| X (56位) | n_mut | 判定 | failed_rules | ipTM | ipSAE | pDockQ2 | pAE | 备注 |
|---|---|---|---|---|---|---|---|---|
| **Q** | 3 | **pass 15/15** | — | 0.88 | 0.7213 | 0.8473 | 3.73 | iphob 46.67、hbonds 12 |
| **K** | 3 | fail 1 项 | interface_hydrophobicity | 0.88 | 0.7122 | 0.8689 | 3.79 | **iphob 43.75**；sc_rmsd 2.24、hbonds 10、shape 0.77 |
| **Y** | 3 | fail 1 项 | interface_hydrophobicity | 0.87 | 0.6852 | 0.8287 | 4.00 | **iphob 43.75**；sc_rmsd 2.33、hbonds 12、shape 0.79 |
| E | 3 | fail | ipsae | 0.81 | 0.4817 | 0.6195 | 4.95 | 保姿但 ipSAE 不足 |
| L | 3 | fail | ipsae | 0.79 | 0.4625 | 0.3952 | 5.44 | 保姿 |
| S | 3 | fail | ipsae | 0.79 | 0.4267 | 0.4285 | 5.57 | 保姿 |
| W | 3 | fail | ipsae | 0.78 | 0.3830 | 0.4705 | 5.73 | 保姿 |
| A | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.59 | 0.0942 | 0.0522 | 9.57 | 半崩 |
| I | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.40 | 0.0110 | 0.0245 | 11.47 | 崩 |
| T | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.43 | 0.0117 | 0.0389 | 10.24 | 崩 |
| C | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.22 | 0.0000 | 0.0140 | 13.51 | 崩 |
| G | 3 | fail | 同上 | 0.28 | 0.0000 | 0.0155 | 12.10 | 崩 |
| P | 3 | fail | 同上 | 0.26 | 0.0000 | 0.0144 | 12.79 | 崩 |
| F | 3 | fail | 同上 | 0.22 | 0.0000 | 0.0123 | 14.31 | 崩 |
| M | 3 | fail | 同上 | 0.16 | 0.0000 | 0.0138 | 13.43 | 崩 |
| D | 3 | fail | +external_plddt | 0.17 | 0.0000 | 0.0137 | 13.46 | 崩 |
| H | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.16 | 0.0000 | 0.0132 | 13.41 | 崩 |
| N | 3 | fail | 同上 | 0.15 | 0.0000 | 0.0107 | 14.98 | 崩 |
| R | 3 | fail | pdockq2,iptm,ptm,pae,ipsae | 0.25 | 0.0000 | 0.0140 | 13.87 | 崩；`reward-08` 内被截断 → 用新 output `reward-09` 单条重跑补上 |

（除 `Q`/`K`/`Y` 外的 X 均在 stage-i 短路，故其 `iphob`/`hbonds`/`shape_comp`/`sc_rmsd` 等 9 条界面规则记为 `not_evaluated`，表中留空/不列。）

### 8.2 结论

1. **`Q` 不是 56 位唯一能过“ipTM ≥0.75 且 ipSAE ≥0.6”的残基——`K`（ipTM 0.88、ipSAE 0.7122）与
   `Y`（ipTM 0.87、ipSAE 0.6852）同样合格。** 三者的 `sc_rmsd`（2.00–2.33）、`pDockQ2`（0.83–0.87）、
   `pAE`（3.73–4.00）都在同一水平：56 位换成 Y/K 仍能把 AF3 锁在“晶体模式”盆地。
2. **但 `Q` 是 56 位唯一同时能过 `interface_hydrophobicity` 的残基**：`K`/`Y` 都卡在 **iphob 43.75**
   （界面残基数 15→16、疏水数仍 7、`percent_interface_cdr` 0.9333→0.9375），即 14/15。
   与 feedback-01 里 `S53D/V56E/T57I/R101A`、`S53D/S55K/V56E/R101A` 的失败模式完全同型（多 1 个界面残基）。
3. 因此在本测量协议下，**“15/15 的 56 位选择”确实是 `Q` 唯一**；而“能否保住晶体模式姿态”的 56 位集合是
   {Q, K, Y}（外加 E/L/S/W 保姿但 ipSAE 差 0.12–0.34，属“保姿但界面得分不足”）。
4. 位置 56 的 ipSAE 景观（在本 3 突变背景下）不是单调的“疏水越好/越小越好”，而是少数几个能形成
   特定界面氢键网络的残基（Q/K/Y）才能过阈值；A/I/T/C/G/P/F/M/D/H/N 全部塌到 ipSAE ≤0.09。
   这也解释了为什么生成式工具（56 位提案 S×160、D×37、I×20、T×16、P×15、G×10、L×9、E×6、N×3、K×1、**Y×0、Q×0**）
   里只有 `K`（1/160 次）偶然落在合格集合内，而 `Q`/`Y` 从未被采样。

### 8.3 53 位对照（引用主会话，非本路线产出）

主会话 `main-verify/reward-04`（`V56Q` 核心 + 53 位扫描 + R101A）在本文件写入时
**全部 8 条 `incomplete`**（`complete_batch=false`，与 §9 的容器 OOM 同因），暂无判定可引用；
待主会话续跑后以其 `reward-report.json` 为准。（本路线自己的 53 位候选仅 `gt-S53D-R101A` 一条，
在【无 V56Q 背景】下于 `reward-03` 崩掉：ipTM 0.21、ipSAE 0.0——反证 53=D 必须与 56=Q/Y/K 配对。）

## 9. 追加任务 02 期间的环境问题

- 任务 01 结束时我一次性并发启动了 `reward-04/05/06/07` 四个 reward 调用（同容器），
  导致 AF3 子进程被 **SIGKILL（returncode -9）**：容器 32 GB 上限，`memory.events` 记录
  `oom_kill 28`；`reward-05/06/07` 的候选因此全部 `incomplete`（`metrics.json` 每条带
  `RuntimeError: AF3 failed`）。**教训：同容器内 reward 串行、且单批不宜过大。**
- 按环境提示，把 56 位扫描合成**单批 15 条**（`reward-08`）重跑：14 条拿到判定、
  `sb56-R` 在批末被截断为 `incomplete`（`evaluated 14 / submitted 15`，`pending_candidates=[]`）。
  按提示“报错的候选不会在同一 output 重试”，已用**新 output 目录 + 复制候选文件**
  （`candidates-09.json` → `reward-09`）单独重跑 `sb56-R`。
- 失败的 `reward-05/06/07` 目录与日志原样保留，未删改。
- 56 位扫描最终覆盖 **19 个残基**（Q + S/T/E + reward-08 的 15 个，含 `reward-09` 补跑的 R），
  全部有正式判定：`pass` 仅 `Q`（15/15）；`K`/`Y` 14/15（仅 iphob）；其余 fail。
