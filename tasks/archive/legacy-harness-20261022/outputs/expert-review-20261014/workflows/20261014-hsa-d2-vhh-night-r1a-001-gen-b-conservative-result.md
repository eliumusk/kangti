# Worker B (`gen-b-conservative`) — 保守优化（序列 + 局部骨架）— result

Run: `20261014-hsa-d2-vhh-night-r1a-001`（夜间 r1a）。抗原 HSA domain II（A 链 188 aa，固定），binder = MY6321 VHH 血统。
Reward = fresh AF3 推理（target-only MSA，seed 20260929，num_recycles=10，2 diffusion samples，无模板）
+ PyRosetta InterfaceAnalyzer/几何 + ipSAE，用 `context.json` 里冻结的 **15 条规则** 判定。
本目录下所有 pass/fail 都由 `analyze.py` 按冻结阈值重算（不采信任何自报分数）。
**所有数字都是结构筛选证据，不是实验结合证据。**

**TL;DR**：从 20261013 的 15/15 / 14/15 父本出发做**单点疏水替换 + `tools.py design` 移植**，
本轮新增 **8 条 15/15**（其中 4 条是把历史上 14/15 的不同血统真正顶过 15/15），
并把"哪个 CDR 位点能容错"做成了可复核的表 —— **`G55`、`G56`、`S100` 三个位点容错，`G99`/`T101`/`S103`/`S52`/`K110` 单点即崩，两个容错单点叠加大多也崩**。

---

## 1. 做法与可复现参数

| 项 | 值 |
|---|---|
| 起点 | 20261013 panel2 的 candidate `design.pdb`，复制为 `parents/*.design.pdb`（7 个父本 + 3 个补充血统） |
| 序列提案 A | **自写定点枚举**（`variants.py` + `plan-g*.json`）：只改"界面接触 + 极性"的位点，替换成疏水残基（A/V/L/I/M/F/W/Y） |
| 序列提案 B | `tools.py sample`（ProteinMPNN v_48_020，CPU，seed 20260929，T=0.2 / 0.35，positions 26-33,51-58,97-111，count 64）× 6 组 |
| 结构移植 | `python3 src/tools.py design --output <新目录> --source <父本 design.pdb> --sequence <seq>` = PyRosetta `mutate_residue` + 6 Å repack（`method` 字段见各 `thread-*/<id>/design.design.json`） |
| 并行 | `thread.py`（2 并发移植）；reward 用 `slot_reward.sh` 抢 `workers/_locks/reward-{1,2,3}.lock` |
| 送评 | `[{id,sequence,structure_file}]`，`structure_file` **必须是先于评分存在的移植设计模型**（`thread-*/<id>/design.pdb`），绝不用 AF3 预测结构回填；`candidates-0*.json` 原文保留 |
| 判定 | `python3 workers/gen-b-conservative/analyze.py` → `scored-candidates.csv`（含 `parent`、`mutations`、15 项指标、`passed_rules`、`failed_rules`） |
| 环境 | `assets/envs/biology/bin/python`，PyRosetta 2026.29+releasequarterly.80a0635615，AF3 commit a66cc522…（与 `context.json` 断言一致，`reward-*/metrics.json.provenance` 已记录） |

辅助脚本：`extract.py`(PDB→序列)、`contacts.py`(4 Å 接触面快算)、`relaxed_iface.py`(从 reward 的 `geometry/relaxed.pdb` 复算**被判分时**的界面)、`mkcands.py`、`mine.py`/`mineall.py`(MPNN 挖掘)。
**本地骨架松弛（PyRosetta 受限 relax）没有做**：见 §6 原因。

---

## 2. 链路自证：6 条历史候选逐位复现（reward-00-controls）

| id | 判定 | sc_rmsd | ipTM | ipSAE | pDockQ2 | hyd |
|---|---|---|---|---|---|---|
| ctrlb_ctrl_hotspot_y32_s30v | **15/15** | 2.39 | 0.88 | 0.790 | 0.811 | 45.45 |
| ctrlb_mp_hotspot_y32_s30v__mpnn-004 | **15/15** | 1.80 | 0.84 | 0.706 | 0.729 | 47.62 |
| ctrlb_m2_m004__m004b__mpnn-004 | **15/15** | 1.94 | 0.90 | 0.815 | 0.841 | 47.83 |
| ctrlb_ctrl_cdr2-broad012 | 14/15 | 1.78 | 0.87 | 0.751 | 0.803 | 42.86 |
| ctrlb_mp_hotspot_y32_s30v__mpnn-024 | 14/15 | 1.79 | 0.86 | 0.752 | 0.772 | 42.86 |
| ctrlb_m2_m004__m004b__mpnn-027 | 14/15 | 2.00 | 0.88 | 0.794 | 0.811 | 38.89 |

与 20261013 历史值**逐项完全一致**（AF3 seed 固定 ⇒ 同序列重评是确定性的）⇒ 移植→AF3→Rosetta→ipSAE 链路无漂移；
14/15 的唯一未过项确实只有 `interface_hydrophobicity`。

---

## 3. 本轮新增 15/15（8 条，全部先有移植模型再评分）

| id | 父本（原判定） | 替换 | sc_rmsd | ipTM | ipSAE | pDockQ2 | hyd | surf |
|---|---|---|---|---|---|---|---|---|
| `g1_mp024_S100A` | mp_hotspot_y32_s30v__mpnn-024 (14/15) | S100A | 2.02 | 0.81 | 0.672 | 0.680 | **52.38** | 0.39 |
| `g1_mp024_G55A` | mp…mpnn-024 (14/15) | G55A | 1.92 | 0.88 | 0.782 | 0.808 | **47.62** | 0.38 |
| `g5_mp024_G56A` | mp…mpnn-024 (14/15) | G56A | 2.13 | 0.82 | 0.673 | — | **50.00** | 0.38 |
| `g5_m2027_G55A` | m2_m004__m004b__mpnn-027 (14/15) | G55A | 2.03 | 0.88 | 0.791 | 0.810 | **50.00** | 0.35 |
| `g6_ctrl012_S100A` | ctrl_cdr2-broad012 (14/15) | S100A | 1.98 | 0.87 | 0.760 | 0.776 | **45.45** | 0.38 |
| `g6_m2004_S100A` | m2_m004__m004b__mpnn-004 (15/15) | S100A | 1.80 | 0.88 | 0.786 | — | **50.00** | 0.39 |
| `g6_mp004_G56A` | mp_hotspot_y32_s30v__mpnn-004 (15/15) | G56A | 2.29 | 0.86 | 0.762 | — | **47.62** | — |
| `g5_m2004_S100A-G55A` | m2_m004__m004b__mpnn-004 (15/15) | S100A+G55A | 1.97 | 0.88 | 0.785 | — | **47.62** | 0.39 |

**4 条是真正"顶过门"的不同血统**（父本原本 14/15、只差 hyd）：
`mp_hotspot_y32_s30v__mpnn-024`（S100A / G55A / G56A 三条独立路线）、`m2_m004__m004b__mpnn-027`（G55A）、`ctrl_cdr2-broad012`（S100A）。
其余 4 条是在已经 15/15 的父本上把 hyd 余量做大（45.45→50、47.62→50 等），用于抗打分噪声。

B 链序列（1 基编号，均直接从 `candidates-0*.json` 抄回，A 链为固定抗原）：
```
g1_mp024_S100A   EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGATNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGATMSSQVSDYKYWGQGTLVTVSS
g1_mp024_G55A    EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLAGATNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTMSSQVSDYKYWGQGTLVTVSS
g5_mp024_G56A    EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGAATNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTMSSQVSDYKYWGQGTLVTVSS
g5_m2027_G55A    EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLAGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTLSSDWSKYSYWGQGTLVTVSS
g6_ctrl012_S100A EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGYTNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGATASSDPSKYRYWGQGTLVTVSS
g6_m2004_S100A   EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGATMGSDASSYRYWGQGTLVTVSS
g6_mp004_G56A    EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLGAAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGSTLSSDVSKYRYWGQGTLVTVSS
g5_m2004_S100A-G55A EVQLVESGGGLVQPGGSLRLSCTASGPDAATYYMAWFRQPPGKGLEGVALISPLAGAVNYADSVKGRFTISRDNAKNTLYLQMNSLKPEDTARYYCALGATMGSDASSYRYWGQGTLVTVSS
```
（父本 CDR3 参照：mp024 = `ALGSTMSSQVSDYKY`、m2027 = `ALGSTLSSDWSKYSY`、mp004 = `ALGSTLSSDVSKYRY`、`m2004 = ALGSTMGSDASSYRY`、ctrl012 = `ALGSTASSDPSKYRY`。
（完整序列以 `candidates-0*.json` / `scored-candidates.csv` 为准；此处仅 CDR 区不同，可用 `variants.py` 反查。）

---

## 4. 逐位点"可容错性"表（本轮最有价值的中间结论）

统计口径：每一行是一条**真实评分过**的候选；"崩"= sc_rmsd 8–65 Å 且 ipTM ≤0.15、ipSAE 0.000（折叠/界面被 AF3 判为不存在）。

### 4.1 单点替换（按替换聚合，跨父本）

| 位点/替换 | 结果分布 | 典型证据 |
|---|---|---|
| **CDR2 55 G→A** | 9 条里 **5 条保折叠**：2× 15/15、3× 14/15、4× 崩 | ✅ `g1_mp024_G55A`(15/15, hyd 47.62)、`g5_m2027_G55A`(15/15, 50.00)；⚠️ `g5_mp004_G55A`(14/15, hyd 42.11)、`g5_m2004_G55A`(14/15, shape_comp 0.58)、`g5_ctrl012_G55A`(14/15, shape_comp 0.57) |
| **CDR2 56 G→A** | 5 条里 **3 条保折叠**：2× 15/15、1× 14/15、2× 崩 | ✅ `g5_mp024_G56A`(15/15, 50.00)、`g6_mp004_G56A`(15/15, 47.62)；⚠️ `g7_ctrl003_G56A`(14/15, hyd 40.0) |
| **CDR3 100 S→A** | 10 条里 4 条保折叠：3× 15/15、1× 界面丢失(10/15)、6× 崩 | ✅ `g6_m2004_S100A`(15/15, 50.00)、`g6_ctrl012_S100A`(15/15, 45.45)；⚠️ `g5_mp004_S100A`(10/15，**骨架保住 sc_rmsd 1.31 但界面丢**，ipTM 0.41) |
| CDR3 99 G→A | 崩 | ipTM 0.15 / sc_rmsd 17.8 |
| CDR3 101 T→A | 崩 | ipTM 0.14 / sc_rmsd 8.7 |
| CDR3 103 S→A | 崩 | ipTM 0.14 / sc_rmsd 8.1 |
| CDR2 52 S→A | 崩（与 S100A 组合） | sc_rmsd 65.7 |
| CDR3 110 K→M | 崩（与 S100A 组合） | sc_rmsd 59.1 |
| CDR3 108 K→M / 31 T→A / 74 N→A / 105 Q→F | **未评分**（时窗不够，模型已建好） | `thread-g6/g6_mp024_S100V`、`thread-g6/g6_mp004_S100V` 等 |

### 4.2 双点组合（只在两个"各自容错"的位点之间组合）

| 组合 | 父本 | 结果 |
|---|---|---|
| S100A + G55A | mp024 | ❌ 崩（ipTM 0.09、surf 0.43 触发另一条规则） |
| S100A + G55A | m2027 | ❌ 崩（ipTM 0.08） |
| S100A + G55A | mp004 | ❌ 崩（ipTM 0.24） |
| **S100A + G55A** | **m2004** | ✅ **15/15**（hyd 47.62、ipTM 0.88） |
| S100A + G56A | mp024 | ❌ 崩（ipTM 0.29） |
| S100A + S103A / S100A + K110M / S100A + S52A | mp024 | ❌ 崩（sc_rmsd 60–66） |
| G55A + G56A | mp024 | 未评分（`reward-05-g5/metrics.json` 记为 incomplete/pending） |

**根因解读**（用 `relaxed_iface.py` 直接从各候选 `geometry/relaxed.pdb` 复算判分时的界面）：
- 父本 `mp024` 界面 21 残基中 9 疏水（42.86）。`S100A` 后界面仍 21 残基但疏水 11 个（52.38）——
  既把极性 100S 换成疏水 A，又让界面名单小幅重排（27P 进、98L/73D 出）。
- `G55A` 直接把界面里的极性 55G 换成 A（10/21 = 47.62）。
- `G99A` 则让界面**塌缩**到 15 残基、CDR3 侧接触消失（`binder_near_hotspot`/`cdr3_hotspot_contacts` 也掉）——
  99G 是 CDR3 "GST" 转角的结构必需残基。
- 🔴 **容错性不是"位点属性"而是"位点 × 替换 × 父本"的组合属性**：同一个 `S100A` 在 mp024/m2004/ctrl012 成功，
  在 m2027/ctrl_hotspot/ctrl003/ctrl005/m2_m004a 等则把界面打崩。**因此不能靠单点规则外推，必须逐血统实测。**

---

## 5. 负结果（如实保留）

1. **ProteinMPNN 采样对本靶点的 `interface_hydrophobicity` 无收益**：4 条父本骨架 × T∈{0.2,0.35} 共 6 组、384 条序列
   （`sample-*/sequences.json`），按"父本界面位点上的疏水残基数增加、且总突变 ≤5"筛选，**命中 0 条**。
   低 T 采样几乎复现父本自身，且多数提案落在 CDR3 104–108（那里不属于 AF3 判定的界面）。⇒ 序列多样性不解决界面化学问题。
2. **多点叠加大多失败**（见 §4.2），且叠加会把 `surface_hydrophobicity` 推过 0.4（`g5_mp024_S100A-G55A` = 0.43）。
3. **新的 14/15 失败模式**：`g5_m2004_G55A`、`g5_ctrl012_G55A` 的 hyd 已经过关（47.62 / 47.37），
   却卡在 `interface_shape_comp`（0.58 / 0.57 < 0.60）——说明 hyd 之外还有第二条脆边界，不能只盯 hyd。
4. **骨架保住 ≠ 界面保住**：`g5_mp004_S100A` sc_rmsd 仅 1.31 Å 却 ipTM 0.41 / ipSAE 0.010，
   说明该替换改变的是界面取向而非局部几何。筛查时不能只看 sc_rmsd。
5. 未评分（流程/时窗原因，**不是未通过**）：`g1_mp024_S100A-T101A`、`g1_mp024_G99A-S103A`（reward-01 被主动停止以腾出时窗，另有 11 条同批候选未开始）、
   `g5_mp024_G55A-G56A`（reward-05 预算用尽，记为 `pending`）、`g2` 留下的 15 条、以及 `g6_mp024_S100V` / `g6_mp004_S100V` / `mp024/mp004/m2004 × T31A / N74A / K108M / Q105F` 等（**设计模型都已建好**，在 `thread-g6/`，只是没排上 reward 队列）。
6. 关于 `ipsae`：本轮**没有任何候选**卡在 ipsae 边界（14/15 的近通过项要么卡 hyd、要么卡 shape_comp），
   因此 task-02 建议的"针对 ipsae 做局部骨架松弛"缺少适用对象，未执行（这也是 §1 "本地骨架松弛没做"的原因）。

---

## 6. 汇总与证据路径（绝对）

- 全量 43 行（含未评分行）：`workers/gen-b-conservative/scored-candidates.csv`
- 对照批次：`workers/gen-b-conservative/reward-00-controls/{metrics.json,candidates/}`
- 新 15/15 的完整产物（`design.pdb`=设计模型、`af3/`、`geometry/`(含 relaxed.pdb)、`ipsae/`、`numbering.json`、`prediction.pdb`）：
  - `reward-01-g1/candidates/g1_mp024_S100A/`、`reward-01-g1/candidates/g1_mp024_G55A/`
  - `reward-05-g5/candidates/g5_mp024_G56A/`、`reward-05-g5/candidates/g5_m2027_G55A/`、`reward-05-g5/candidates/g5_m2004_S100A-G55A/`
  - `reward-06-g6/candidates/g6_ctrl012_S100A/`、`reward-06-g6/candidates/g6_m2004_S100A/`
  - `reward-07-g7/candidates/g6_mp004_G56A/`
- 送评原文与设计计划：`candidates-00..07-*.json`、`plan-g1..g7.json`、`variants-g1..g7.json`、移植记录 `thread-g*/<id>/design.design.json`
- 采样：`sample-mp004-T0.2/sequences.json` 等 6 组，日志 `sample.log` / `sample2.log`
- 容错性分析：`contacts.py`、`relaxed_iface.py`、`iface-fast.log`、`iface-fast.json`
- reward 批次状态（真实）：reward-00-controls 6/6；reward-01-g1 提交 18、评分 5、2 条 incomplete、11 条未开始（被我主动停止）；reward-02-g2 提交 18、评分 3、15 条未开始（主动停止）；reward-05-g5 提交 15、评分 14、1 条 pending（工具预算用尽）；reward-06-g6 6/6；reward-07-g7 7/7。另外 `reward-03-g3` / `reward-04-g4` 两个批次**排到队前就被取消**（只留下 `reward-03.log` / `reward-04.log`，没有评分目录）。

## 7. 未通过指标 / 环境问题（如实）

- 未通过项集中在 `sc_rmsd`+`ipsae`+`external_iptm/ptm/pae`+`pdockq2` 的**联合崩塌**（单点替换把界面打崩），
  以及少数新的单一失败：`surface_hydrophobicity 0.43`、`interface_shape_comp 0.57–0.58`、`interface_hydrophobicity 40–42`。
- 环境/流程问题：本 run 3 个 reward 槽与 A 路线共用，实际观测到 A 路线长期占用 2 个槽，
  本人可用吞吐约 1 个槽（≈4–5 min/候选），因此**大量已建好的候选没排上队**；
  另外 `slot_reward.sh` 最初用裸 `nohup` 启动的作业被会话回收（进程组被杀）导致 flock 记账失真，
  后续统一改为 `setsid` 分离启动。
- 未做独立 AF3 seed 复跑（协议 seed 固定为 20260929）；**15/15 判定依赖单 seed**，这是本轮最大的方法论缺口。

## 8. 下一步建议（按价值排序）

1. **优先给已过门的 8 条做跨 seed / 跨协议复跑**（至少换 diffusion sample），确认 15/15 不是单 seed 偶然；
   `g1_mp024_S100A`（hyd 52.38）与 `g5_m2027_G55A`（50.00）余量最大，最可能稳。
2. **把 3 条"卡 shape_comp 的 14/15"（`g5_m2004_G55A`、`g5_ctrl012_G55A`）单独攻**：
   它们的 hyd 已达标，值得做局部骨架松弛（只放 CDR 环/界面）或换回 bulkier 疏水（V/L/I）来抬 shape complementarity。
3. **扩充"位点 × 替换"枚举**：本轮只测了 A 替换；`G55→V/L`、`G56→V`、`S100→V/L` 与
   `G55A + G56A`、`G56A + S100A` 等组合还没测，`G55A` 是命中率最高的位点，值得加密度。
4. **不要在 ctrl_hotspot / ctrl005 / ctrl003 / m2_m004a 血统上再花预算**：本轮这 4 条血统的 S100A/G55A/G56A 全部把界面打崩（0/9）。
5. 若要继续用生成式，请在**别的靶点**上验证完再回来；本靶点唯一稳定路线仍是"种子派生骨架 + 单点疏水替换 + 移植"。
6. 评测口径建议：把 `interface_shape_comp` 与 `surface_hydrophobicity` 一起纳入早期筛选（本轮 3 条近通过项就死在 shape_comp）。
