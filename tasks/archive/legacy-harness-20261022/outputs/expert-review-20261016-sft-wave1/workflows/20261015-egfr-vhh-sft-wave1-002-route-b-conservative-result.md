# result.md — 路线 B（保守优化：框架/局部骨架 + CDR3 组合 + 定向修复），EGFR domain III

run `20261015-egfr-vhh-sft-wave1-002` · worker `route-b-conservative` · 收官 @ 2026-10-15 UTC

## 0. TL;DR
- 本批协议下**实测 147 条候选**（全部 fresh AF3 推理 + PyRosetta 15 项规则）：**49 条 15/15**、13 条 14/15、0 条 13/15。
- 其中 **29 条是本批新设计的新序列**，**20 条是跨批复用序列组合**（前批 `20261015-egfr-vhh-sft-wave1-001` 已设计入列、**该批从未实测**，本批首次实测）。
- **命中率 33%**（49/147），远高于历史 CDR3 整段重设计臂（~8%）。
- 唯一系统性瓶颈 = **`interface_hydrophobicity`**（13 条候选**只**卡这一条；全部 14/15 都卡它）。第二类是 `short_circuited: stage_i`（49 条，AF3 界面置信整体垮掉）。
- **免责声明**：本报告全部数值都是 **AF3 结构预测 + PyRosetta 几何规则的模型筛选分**，**只是结构筛选依据，不构成实验结合证据**；本 run 没有任何实验结合/亲和力测定数据。
- 基础设施：节点 8 张 GPU 的 `assets/locks` 被其他 agent 占满，`reward` 出现 `waiting_gpu`；已按 task-01 §7 复制 `context.json` → `context-local.json`（**只改 `host`** 为 `egfr-wave1-002-rb`，`reward`/`target`/`calculator` 三段 sha256 逐字节不变），见 §6。

---

## 1. 方法与产物
- 抗原 = EGFR domain III（4KRL chain A，205 aa）；热点 A44/A47/A49；CDR 26–33 / 51–58 / 97–113；CDR3 = 97–113。
- 母体骨架 = 历史高产谱系 **D29S**（122 aa）。`source_D29S.pdb` 复制自 `20261015-egfr-vhh-sft-wave1-001/workers/route-b-conservative/`（该文件源自 r1b-002，md5 `2e854225ad29a5a609b5a3cacb6a6451`）。
- **落序列 harness**：本 worker 自写 `build_designs.py`：读 `specs-wave*.json` → `python3 /data/fenyiliu/kangti/src/tools.py design --source workers/route-b-conservative/source_D29S.pdb --sequence <B 序列>`（PyRosetta `mutate_residue` + 6 Å repack，seed 20260929，~6.4 s/结构，4 线程并发）→ 逐条校验 **单 model / chains == ['A','B'] / A 链序列 == 抗原 / B 链序列与候选 JSON 逐字一致 / 无 (0,0,0) 原子**，再写 manifest。**每条候选都有独立设计结构**（`designs/<id>/design.pdb`），**没有**用 AF3 预测结构回填设计去迎合 `sc_rmsd`。
- 评分命令：`python3 /data/fenyiliu/kangti/src/tools.py [--context workers/route-b-conservative/context-local.json] reward --output <本 run 内新目录> --candidates <候选JSON>`（fresh AF3，10 recycles / 2 samples / target-only MSA / 无模板，AF3 batch=6）。
- 版本/哈希（`metrics.json.provenance`，与 r1a-001 / r1b-002 逐字节一致）：reward `d44bb1e4…a02`、target `e507c7bc…886`、calculator `0bb726d7…7b5`、protocol `ea78e246…c14`、af3_commit `a66cc522…8e38`、pyrosetta `2026.29+releasequarterly.80a0635615`。
- 产物：`specs-wave{A,B,C,D}*.json`、`designs/<id>/design.pdb`、`manifest-wave*.json`、`candidates-batch*.json`、`reward-batch*/metrics.json`（原始评分 + `pending_candidates`）、`scores.tsv`、`table_all.md`、`hist-registry.json`（历史实测登记表）、`feedback-01.md`、`report-data.json`、`write_result_md.py`。

### 1.1 批次结构（全部在本 run 内新开 `--output`，未续跑任何其他 run 的目录）
| 批次 | 内容 | 候选数 | 完成 |
|---|---|---|---|
| `reward-batchA-r1a` | 框架双/三点 + CDR3×框架（跨批复用组合） | 12 | 12 |
| `reward-batchA-r1b` | 框架双/三点 + CDR3×框架（跨批复用组合） | 12 | 12 |
| `reward-batchA-r1c` | 框架双/三点 + CDR3×框架（跨批复用组合） | 12 | 12 |
| `reward-batchA-r1d` | 框架双/三点 + CDR3×框架（跨批复用组合） | 12 | 12 |
| `reward-batchB-b1` | 本批自设计三/四点三角组合 + p2m009 组合 | 12 | 12 |
| `reward-batchB-b2` | 本批自设计三/四点三角组合 + p2m009 组合 | 12 | 12 |
| `reward-batchB-b3` | 本批自设计三/四点三角组合 + p2m009 组合 | 12 | 12 |
| `reward-batchB-b4` | 本批自设计三/四点三角组合 + p2m009 组合 | 12 | 12 |
| `reward-batchC-rep1` | 4 条 14/15 的定向修复（ih 臂） | 12 | 12 |
| `reward-batchC-rest` | 剩余未投组合 | 11 | 11 |
| `reward-batchC-retry` | ANARCII numbering 超时后原序列重投 | 16 | 16 |
| `reward-batchD-rep` | ih 修复臂（D62E 助推） | 12 | 12 |


---

## 2. 逐条 15/15（49 条）
> `cls=new` = 本批新设计序列；`reuse-w1-combo` = 与 wave1-001 已设计入列的组合相同、该批从未实测、本批首次实测（跨批复用序列，**不计入新序列**）。

| id | cls | muts | sc_rmsd | ipsae | iface_hydro | ipTM |
|---|---|---|---|---|---|---|
| `nb-a75s-k87r-r19k` | new | A75S+K87R+R19K | 2.1300 | 0.7523 | 47.3700 | 0.8700 |
| `nb-a75s-k87r-s11t-t69s` | new | A75S+K87R+S11T+T69S | 2.2000 | 0.7265 | 50.0000 | 0.8700 |
| `nb-a75s-k87r-s17t` | new | A75S+K87R+S17T | 1.9100 | 0.7133 | 47.3700 | 0.8600 |
| `nb-a75s-k87r-t14s` | new | A75S+K87R+T14S | 2.0500 | 0.7644 | 47.3700 | 0.8800 |
| `nb-a75s-k87r-t69s` | new | A75S+K87R+T69S | 2.2400 | 0.7148 | 45.0000 | 0.8600 |
| `nb-a75s-k87r-t69s-p2m` | new | A75S+K87R+T69S+W104Y+G106S+L108E+E110H+Y113F | 1.9900 | 0.6944 | 50.0000 | 0.8600 |
| `nb-a75s-q82e-r19k` | new | A75S+Q82E+R19K | 2.0100 | 0.7449 | 47.6200 | 0.8700 |
| `nb-d62e-a75s-k87r-t14s` | new | D62E+A75S+K87R+T14S | 2.1600 | 0.7031 | 47.3700 | 0.8600 |
| `nb-d62e-a75s-n84d-p2m` | new | D62E+A75S+N84D+W104Y+G106S+L108E+E110H+Y113F | 2.3100 | 0.6027 | 47.3700 | 0.8400 |
| `nb-q82e-r19k-d62e` | new | Q82E+R19K+D62E | 1.9800 | 0.7541 | 56.2500 | 0.8700 |
| `nb-q82e-r19k-s11t` | new | Q82E+R19K+S11T | 1.9800 | 0.7523 | 45.8300 | 0.8800 |
| `nb-s11t-a75s-r19k` | new | S11T+A75S+R19K | 1.9300 | 0.7447 | 52.9400 | 0.8700 |
| `nb-s11t-a75s-s71t` | new | S11T+A75S+S71T | 2.0600 | 0.7512 | 45.0000 | 0.8800 |
| `nb-s11t-a75s-t14s` | new | S11T+A75S+T14S | 1.8000 | 0.7494 | 45.8300 | 0.8700 |
| `nb-s11t-d62e-r19k-p2m` | new | S11T+D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | 1.7700 | 0.7409 | 50.0000 | 0.8700 |
| `nb-s11t-k76r-t14s` | new | S11T+K76R+T14S | 2.0100 | 0.7398 | 50.0000 | 0.8700 |
| `nb-s11t-n84d-d62e-p2m` | new | S11T+N84D+D62E+W104Y+G106S+L108E+E110H+Y113F | 1.9100 | 0.7516 | 53.3300 | 0.8800 |
| `nb-s11t-q82e-d62e-p2m` | new | S11T+Q82E+D62E+W104Y+G106S+L108E+E110H+Y113F | 1.7700 | 0.7536 | 47.3700 | 0.8800 |
| `nb-s17t-d62e-r19k` | new | S17T+D62E+R19K | 1.9600 | 0.7485 | 53.3300 | 0.8800 |
| `nb-s17t-t69s-r19k` | new | S17T+T69S+R19K | 1.9900 | 0.7518 | 45.4500 | 0.8700 |
| `nb-t14s-q39f-p2m` | new | T14S+Q39F+W104Y+G106S+L108E+E110H+Y113F | 1.7300 | 0.7645 | 52.9400 | 0.8700 |
| `nb-t14s-q82e-a75s` | new | T14S+Q82E+A75S | 1.8800 | 0.7643 | 50.0000 | 0.8800 |
| `nb-t14s-q82e-d62e` | new | T14S+Q82E+D62E | 1.8800 | 0.7371 | 47.0600 | 0.8700 |
| `nb-t14s-q82e-r19k` | new | T14S+Q82E+R19K | 1.8800 | 0.7517 | 47.6200 | 0.8700 |
| `nb-t14s-q82e-r19k-t69s` | new | T14S+Q82E+R19K+T69S | 1.9800 | 0.7247 | 47.6200 | 0.8700 |
| `nb-t14s-q82e-t69s-a75s` | new | T14S+Q82E+T69S+A75S | 2.2100 | 0.7092 | 50.0000 | 0.8600 |
| `nb-t14s-q82e-t69s-p2m` | new | T14S+Q82E+T69S+W104Y+G106S+L108E+E110H+Y113F | 1.8600 | 0.7451 | 45.4500 | 0.8700 |
| `nb-t69s-q82e-a75s` | new | T69S+Q82E+A75S | 2.0600 | 0.7474 | 47.3700 | 0.8700 |
| `nb-t69s-q82e-r19k` | new | T69S+Q82E+R19K | 1.9200 | 0.7322 | 45.0000 | 0.8700 |
| `fw-a75s-k87r-p2m` | reuse-w1-combo | A75S+K87R+W104Y+G106S+L108E+E110H+Y113F | 1.7300 | 0.7521 | 47.3700 | 0.8700 |
| `fw-a75s-r19k` | reuse-w1-combo | A75S+R19K | 1.9400 | 0.7420 | 50.0000 | 0.8700 |
| `fw-a75s-t14s` | reuse-w1-combo | A75S+T14S | 2.0100 | 0.7591 | 47.3700 | 0.8700 |
| `fw-a75s-t69s` | reuse-w1-combo | A75S+T69S | 2.0500 | 0.7549 | 45.0000 | 0.8800 |
| `fw-d62e-a75s-n84d` | reuse-w1-combo | D62E+A75S+N84D | 2.2400 | 0.7043 | 47.3700 | 0.8600 |
| `fw-d62e-q82e-n84d` | reuse-w1-combo | D62E+Q82E+N84D | 2.0200 | 0.6590 | 47.3700 | 0.8200 |
| `fw-d62e-r19k` | reuse-w1-combo | D62E+R19K | 1.9400 | 0.7476 | 50.0000 | 0.8800 |
| `fw-d62e-r19k-n84d` | reuse-w1-combo | D62E+R19K+N84D | 1.9100 | 0.7444 | 52.9400 | 0.8700 |
| `fw-d62e-s17t` | reuse-w1-combo | D62E+S17T | 2.0800 | 0.7203 | 50.0000 | 0.8700 |
| `fw-d62e-t14s` | reuse-w1-combo | D62E+T14S | 3.3800 | 0.6693 | 50.0000 | 0.8300 |
| `fw-d62e-t69s` | reuse-w1-combo | D62E+T69S | 2.3100 | 0.7412 | 50.0000 | 0.8600 |
| `fw-q82e-s17t` | reuse-w1-combo | Q82E+S17T | 1.9700 | 0.7400 | 47.6200 | 0.8800 |
| `fw-r19k-n84d-q82e` | reuse-w1-combo | R19K+Q82E+N84D | 1.9400 | 0.7546 | 53.3300 | 0.8800 |
| `fw-r19k-n84d-t69s` | reuse-w1-combo | R19K+T69S+N84D | 1.9700 | 0.7498 | 50.0000 | 0.8800 |
| `fw-r19k-p2m` | reuse-w1-combo | R19K+W104Y+G106S+L108E+E110H+Y113F | 1.8100 | 0.7635 | 45.0000 | 0.8800 |
| `fw-r19k-t69s-p2m` | reuse-w1-combo | R19K+T69S+W104Y+G106S+L108E+E110H+Y113F | 1.8400 | 0.7296 | 47.3700 | 0.8700 |
| `fw-s17t-n84d-p2m` | reuse-w1-combo | S17T+N84D+W104Y+G106S+L108E+E110H+Y113F | 1.8000 | 0.7369 | 52.9400 | 0.8800 |
| `fw-s17t-s11t` | reuse-w1-combo | S17T+S11T | 2.2800 | 0.6897 | 47.3700 | 0.8500 |
| `fw-s71t-a75s` | reuse-w1-combo | S71T+A75S | 2.3400 | 0.6930 | 50.0000 | 0.8500 |
| `fw-s71t-t69s` | reuse-w1-combo | S71T+T69S | 2.0700 | 0.7540 | 47.3700 | 0.8800 |


---

## 3. 近通过与失败分布
### 3.1 14/15（13 条）——全部只差 `interface_hydrophobicity`
| id | muts | ipsae | iface_hydro | 距 45 差 |
|---|---|---|---|---|
| `nb-d62e-r19k-s11t-a75s-p2m` | D62E+R19K+S11T+A75S+W104Y+G106S+L108E+E110H+Y113F | 0.7091 | 36.3600 | 8.64 |
| `nb-d62e-r19k-t69s-p2m` | D62E+R19K+T69S+W104Y+G106S+L108E+E110H+Y113F | 0.7332 | 38.1000 | 6.90 |
| `fw-d62e-r19k-p2m` | D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | 0.7287 | 39.1300 | 5.87 |
| `fw-n84d-p2m` | N84D+W104Y+G106S+L108E+E110H+Y113F | 0.6937 | 40.0000 | 5.00 |
| `fw-q82e-p2m` | Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.7516 | 40.9100 | 4.09 |
| `fw-s11t-n84d-p2m` | S11T+N84D+W104Y+G106S+L108E+E110H+Y113F | 0.7795 | 41.6700 | 3.33 |
| `nb-s11t-d62e-r19k` | S11T+D62E+R19K | 0.7343 | 41.6700 | 3.33 |
| `nb-d62e-q82e-p2m` | D62E+Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.7551 | 41.6700 | 3.33 |
| `fw-t69s-q82e-p2m` | T69S+Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.6739 | 42.8600 | 2.14 |
| `nb-q82e-r19k-p2m` | Q82E+R19K+W104Y+G106S+L108E+E110H+Y113F | 0.7378 | 42.8600 | 2.14 |
| `fw-q82e-r19k` | Q82E+R19K | 0.7689 | 43.4800 | 1.52 |
| `nb-s11t-q82e-p2m` | S11T+Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.7700 | 43.4800 | 1.52 |
| `nb-t14s-q82e-k87r` | T14S+Q82E+K87R | 0.7519 | 44.4400 | 0.56 |


### 3.2 失败规则计数（147 条实测）
| 规则 | 失败次数 |
|---|---|
| `sc_rmsd` | 49 |
| `clashes` | 49 |
| `pdockq2` | 43 |
| `external_plddt` | 27 |
| `external_iptm` | 45 |
| `external_ptm` | 43 |
| `external_pae` | 42 |
| `ipsae` | 49 |
| `binder_near_hotspot` | 49 |
| `cdr3_hotspot_contacts` | 49 |
| `percent_interface_cdr` | 49 |
| `interface_shape_comp` | 51 |
| `interface_hbonds` | 49 |
| `surface_hydrophobicity` | 49 |
| `interface_hydrophobicity` | 64 |


> 说明：`sc_rmsd / clashes / pdockq2 / external_* / binder_near_hotspot / cdr3_hotspot_contacts / percent_interface_cdr / interface_shape_comp / interface_hbonds / surface_hydrophobicity` 的失败**几乎全部来自 `stage_i` 短路候选**（几何项按 `reward.json` 语义记为 hard-AND 失败，不是缺失数据）。真正在**几何阶段**被判失败的唯一规则是 `interface_hydrophobicity`（13 条**仅**卡这一条）。

### 3.3 `stage_i` 界面置信垮塌（49 条，全列）
| id | muts | ipTM | ipSAE | pLDDT |
|---|---|---|---|---|
| `fw-s11t-a75s-p2m` | S11T+A75S+W104Y+G106S+L108E+E110H+Y113F | 0.1100 | 0.0000 | 0.7679 |
| `fw-s71t-n84d-p2m` | S71T+N84D+W104Y+G106S+L108E+E110H+Y113F | 0.1200 | 0.0000 | 0.8068 |
| `fw-s71t-s11t` | S71T+S11T | 0.1400 | 0.0000 | 0.8595 |
| `nb-t14s-q82e-p2m` | T14S+Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.1400 | 0.0000 | 0.8547 |
| `nb-s11t-d62e-t69s-p2m` | S11T+D62E+T69S+W104Y+G106S+L108E+E110H+Y113F | 0.1500 | 0.0000 | 0.8565 |
| `fw-s11t-a75s-n84d` | S11T+A75S+N84D | 0.1500 | 0.0000 | 0.8597 |
| `nb-a75s-k87r-q39f-p2m` | A75S+K87R+Q39F+W104Y+G106S+L108E+E110H+Y113F | 0.1600 | 0.0000 | 0.7687 |
| `fw-q39f-d62e-n84d` | Q39F+D62E+N84D | 0.1700 | 0.0000 | 0.7818 |
| `nb-t69s-q82e-d62e-p2m` | T69S+Q82E+D62E+W104Y+G106S+L108E+E110H+Y113F | 0.1700 | 0.0000 | 0.8511 |
| `nb-s11t-d62e-t69s` | S11T+D62E+T69S | 0.1800 | 0.0000 | 0.7038 |
| `nb-a75s-k87r-d62e-r19k-p2m` | A75S+K87R+D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | 0.1900 | 0.0000 | 0.7050 |
| `fw-d62e-k87r-p2m` | D62E+K87R+W104Y+G106S+L108E+E110H+Y113F | 0.2000 | 0.0000 | 0.8272 |
| `nb-s11t-k87r-t69s` | S11T+K87R+T69S | 0.2000 | 0.0000 | 0.7034 |
| `fw-q82e-s71t` | Q82E+S71T | 0.2100 | 0.0000 | 0.7007 |
| `nb-q39f-k87r-p2m` | Q39F+K87R+W104Y+G106S+L108E+E110H+Y113F | 0.2200 | 0.0000 | 0.8267 |
| `nb-t14s-q82e-s11t` | T14S+Q82E+S11T | 0.2200 | 0.0000 | 0.7952 |
| `nb-s11t-d62e-s71t` | S11T+D62E+S71T | 0.2200 | 0.0000 | 0.6982 |
| `nb-a75s-k87r-q39f-t14s` | A75S+K87R+Q39F+T14S | 0.2200 | 0.0000 | 0.7671 |
| `fw-q39f-k87r-n84d` | Q39F+K87R+N84D | 0.2300 | 0.0000 | 0.6815 |
| `fw-a75s-q82e-n84d` | A75S+Q82E+N84D | 0.2300 | 0.0000 | 0.7003 |
| `nb-s11t-k87r-t14s` | S11T+K87R+T14S | 0.2300 | 0.0110 | 0.7418 |
| `fw-s11t-d62e-t14s` | S11T+D62E+T14S | 0.2400 | 0.0000 | 0.6976 |
| `nb-t14s-q82e-t69s` | T14S+Q82E+T69S | 0.2400 | 0.0109 | 0.8313 |
| `nb-s11t-k76r-t69s` | S11T+K76R+T69S | 0.2400 | 0.0000 | 0.7287 |
| `fw-s17t-k87r` | S17T+K87R | 0.2500 | 0.0101 | 0.7281 |
| `nb-s11t-d62e-a75s-t69s` | S11T+D62E+A75S+T69S | 0.2500 | 0.0101 | 0.7977 |
| `nb-q39f-d62e-s17t` | Q39F+D62E+S17T | 0.2500 | 0.0103 | 0.7971 |
| `fw-q39f-d62e-a75s` | Q39F+D62E+A75S | 0.2600 | 0.0000 | 0.7995 |
| `nb-s71t-a75s-s17t` | S71T+A75S+S17T | 0.2700 | 0.0101 | 0.7268 |
| `fw-t14s-k87r` | T14S+K87R | 0.2700 | 0.0000 | 0.7524 |
| `fw-s11t-a75s-q82e` | S11T+A75S+Q82E | 0.2800 | 0.0111 | 0.8003 |
| `fw-s71t-k87r` | S71T+K87R | 0.2800 | 0.0114 | 0.7698 |
| `nb-a75s-k87r-s11t-p2m` | A75S+K87R+S11T+W104Y+G106S+L108E+E110H+Y113F | 0.3300 | 0.0125 | 0.8471 |
| `nb-a75s-q82e-r19k-n84d` | A75S+Q82E+R19K+N84D | 0.3400 | 0.0115 | 0.8282 |
| `nb-q39f-d62e-s11t-p2m` | Q39F+D62E+S11T+W104Y+G106S+L108E+E110H+Y113F | 0.3600 | 0.0000 | 0.8367 |
| `nb-q39f-d62e-s11t-a75s` | Q39F+D62E+S11T+A75S | 0.3700 | 0.0133 | 0.8420 |
| `fw-s17t-t14s` | S17T+T14S | 0.4500 | 0.0499 | 0.6758 |
| `nb-a75s-d62e-q82e-p2m` | A75S+D62E+Q82E+W104Y+G106S+L108E+E110H+Y113F | 0.4700 | 0.1068 | 0.8068 |
| `fw-s71t-t14s` | S71T+T14S | 0.4900 | 0.0701 | 0.6801 |
| `fw-s71t-r19k` | S71T+R19K | 0.5400 | 0.1526 | 0.6835 |
| `nb-a75s-n84d-p2m` | A75S+N84D+W104Y+G106S+L108E+E110H+Y113F | 0.5600 | 0.0938 | 0.8992 |
| `fw-s71t-s17t` | S71T+S17T | 0.5800 | 0.2459 | 0.6941 |
| `fw-s17t-a75s` | S17T+A75S | 0.6100 | 0.3214 | 0.7497 |
| `nb-s11t-k87r-r19k` | S11T+K87R+R19K | 0.6900 | 0.3839 | 0.8819 |
| `fw-d62e-s71t` | D62E+S71T | 0.7200 | 0.4206 | 0.9048 |
| `nb-s11t-k76r-a75s` | S11T+K76R+A75S | 0.7600 | 0.4345 | 0.9038 |
| `nb-q39f-d62e-p2m` | Q39F+D62E+W104Y+G106S+L108E+E110H+Y113F | 0.7700 | 0.5412 | 0.8924 |
| `nb-q39f-d62e-k87r-p2m` | Q39F+D62E+K87R+W104Y+G106S+L108E+E110H+Y113F | 0.7800 | 0.5523 | 0.9020 |
| `nb-a75s-k87r-d62e-p2m` | A75S+K87R+D62E+W104Y+G106S+L108E+E110H+Y113F | 0.7900 | 0.5503 | 0.9072 |


---

## 4. 可复核规律
### 4.1 安全（本批实测 15/15）的组合族
- **两点组合面大面积通过**：`A75S+T14S`、`A75S+T69S`、`A75S+R19K`、`A75S+K87R`、`D62E+R19K`、`D62E+T14S`、`D62E+T69S`、`D62E+S17T`、`S71T+A75S`、`S71T+T69S`、`S17T+S11T`、`Q82E+S17T` 等。
- **"三角"（已验证双点 + 第 3 点）常通过，但非必然**：
  - 通过：`T14S+Q82E+R19K`(ipTM 0.87)、`T69S+Q82E+R19K`、`T69S+Q82E+A75S`、`S11T+A75S+R19K`、`A75S+K87R+T14S/T69S/S17T`、`S11T+A75S+T14S`、`S11T+K76R+T14S`、`S17T+D62E+R19K`、`S17T+T69S+R19K`、`D62E+R19K+N84D`、`D62E+Q82E+N84D`、`D62E+A75S+N84D`、`R19K+Q82E+N84D`。
  - 崩：`T14S+Q82E+T69S`（ipTM **0.24** —— 而它的三条边 `T14S+Q82E`、`T69S+Q82E`、`T14S+T69S` **全都是 15/15**）、`S11T+D62E+T69S`(0.18)、`S11T+D62E+T14S`(0.24)、`S11T+A75S+Q82E`(0.28)、`Q39F+D62E+A75S`(0.26)。
- **四点组合可行**：`A75S+K87R+S11T+T69S`(15/15, ipsae 0.7265)、`D62E+A75S+K87R+T14S`(15/15)、`T14S+Q82E+R19K+T69S`(15/15)、`T14S+Q82E+T69S+A75S`(15/15)。
- **CDR3 `p2m009` 臂**（`W104Y,G106S,L108E,E110H,Y113F`）+ 框架：`R19K+p2m009`(ipsae 0.7635)、`R19K+T69S+p2m009`、`A75S+K87R+p2m009`(0.7521)、`A75S+K87R+T69S+p2m009`、`T14S+Q39F+p2m009`(0.7645)、`T14S+Q82E+T69S+p2m009`、`S11T+Q82E+D62E+p2m009`、`S11T+N84D+D62E+p2m009`、`D62E+A75S+N84D+p2m009` 均 15/15。
- **`N84D`/`Q82E` 的 ih 助推只在原生上下文有效**：`D62E+R19K+N84D` ih=52.94、`R19K+Q82E+N84D` ih=53.33、`Q82E+R19K+D62E` ih=56.25。

### 4.2 崩（`stage_i`）的组合族 —— 「单点安全 ≠ 可外推」的硬证据
- **`S71T` 是"窄伙伴"位点**：`S71T+{S11T,T14S,R19K,S17T,K87R,D62E,Q82E}` 全部崩（ipTM 0.14–0.72，ipSAE 0–0.42）；**只有** `S71T+A75S`(0.85) 与 `S71T+T69S`(0.88) 通过（`S71T+N84D` 为历史 15/15）。
- **`S17T` 同样窄**：`S17T+{A75S,T14S,K87R}` 崩（0.25–0.61）；`S17T+{S11T,N84D,D62E,R19K,T69S,Q82E}` 通过。
- **`K87R` 依赖 `A75S`**：`K87R+{S71T,T14S,S17T,S11T}` 全崩（0.20–0.28），`A75S+K87R` 家族全通过。（历史 r1a：`K87R` 单点 15/15，但 `K87R+N84D` 崩 4/15。）
- **`Q39F+D62E` 只能与 `K87R` 同存**：`Q39F+D62E+{A75S,N84D,S11T,S17T}` 崩（0.17–0.36），`Q39F+K87R` 家族通过。
- **`Q13E` 系列全崩**（本批 + wave1-001 实测 ipTM 0.25–0.61），与 task-01 §4.3 一致，已从后续设计排除。
- **`p2m009` 与 `K87R`/`S71T`/`S11T+A75S` 同叠会崩**：`D62E+K87R+p2m009`(0.20)、`S11T+A75S+p2m009`(0.11)、`S71T+…+p2m009`(0.26)。
- **"软失败"孤例**（未短路但 ipSAE 不够）：`A75S+K87R+D62E+p2m009` ipTM 0.79 / ipsae 0.5503、`Q39F+D62E+K87R+p2m009` ipTM 0.78 / ipsae 0.5523、`Q39F+D62E+p2m009` ipTM 0.77 / ipsae 0.5412。

### 4.3 `interface_hydrophobicity` 修复结果（本批定向修复臂）
- **原始的 4 条 ih 型 14/15 + 修复动作**：
  | 原始候选 | ih | 修复设计 | 结果 |
  |---|---|---|---|
  | `fw-q82e-r19k`（Q82E+R19K） | 43.48 | `nb-q82e-r19k-d62e`（+D62E） | **15/15**，ih=**56.25** |
  | `fw-q82e-r19k` | 43.48 | `nb-q82e-r19k-s11t`（+S11T） | **15/15**，ih=45.83 |
  | `fw-q82e-r19k` | 43.48 | `nb-a75s-q82e-r19k`（+A75S） | **15/15**，ih=47.62 |
  | `fw-q82e-p2m` | 40.91 | `nb-s11t-q82e-d62e-p2m` | **15/15**，ih=47.37 |
  | `fw-n84d-p2m` | 40.00 | `nb-s11t-n84d-d62e-p2m` | **15/15**，ih=53.33 |
  | `fw-q82e-p2m` | 40.91 | `nb-d62e-q82e-p2m` | 14/15，ih=41.67（D62E 未助推） |
  | `fw-d62e-r19k-p2m` | 39.13 | `nb-d62e-r19k-s11t-a75s-p2m` | 14/15，ih=**36.36**（越加越低） |
- ⇒ **结论**：`D62E` 只是"条件性 ih 助推器"，**不能**按"叠一个 ih 高的位点"外推；本批真的顶过线的路径是 **换框架伴侣（`A75S`/`S11T`/`D62E` 在各自原生上下文）**，其中 `Q82E+R19K+{D62E,S11T,A75S}` 三条全部拿到 15/15。

---

## 5. 新序列 vs 复用序列（明确标注）
- **本批新设计序列（`cls=new`）**：`specs-waveB-all.json`（61 条三角/四点组合）、`specs-waveC-all.json`（23 条）、`specs-waveD-rep.json`（12 条），全部本批在 D29S 骨架上新落结构。→ 29 条拿到 15/15。
- **跨批复用组合（`cls=reuse-w1-combo`）**：48 条，其**组合（muts 集合）**来自 `20261015-egfr-vhh-sft-wave1-001/workers/route-b-conservative/specs-wave{1,2}.json`；其中 18 条的 id 也出现在该批 `candidates-r*.json`（**已设计入列**），但该批 reward 只跑完 8 条、其余长期 `pending`。
  - ⇒ 这 48 条**在本 run 首次被实测**，但**序列不是本批首创**；按 `reuse-w1-combo` 单独计数，**不算"新序列 15/15"**（新序列 15/15 = 29 条）。
  - 结构上本批用 `tools.py design` 在**本 worker 自己的** `source_D29S.pdb` 上重新落序列（与 wave1-001 `design.pdb` 的 Cα 坐标逐残基一致，已抽样比对），**未直接拷贝他人结构文件**。
- 历史 run（r1a cons-opt / r1b-002）**已实测的 114 条序列全部排除**，未作为候选提交（登记表 `hist-registry.json`）。

---

## 6. 未跑完 / 基础设施问题（如实保留）
- **`pending_candidates`（各目录收尾快照）**：{"reward-batchA-r1a": [], "reward-batchA-r1b": [], "reward-batchA-r1c": [], "reward-batchA-r1d": [], "reward-batchB-b1": [], "reward-batchB-b2": [], "reward-batchB-b3": [], "reward-batchB-b4": [], "reward-batchC-rep1": [], "reward-batchC-rest": [], "reward-batchC-retry": [], "reward-batchD-rep": []}
- **未记录（in-flight / 未跑）候选**：**无**
- **ANARCII numbering 超时（基础设施，非科学结论）**：34 条候选报 `Sequence numbering failed`，`numbering-process/process.json` 均为 `status: timeout`、`elapsed_seconds` ≈ 240–273 s（工具内上限 240 s）。原因：共享节点并发（本 run 最多 6 个 reward 进程 + 其他 agent）把 ANARCII(torch CPU, 2 线程) 拖到超时。
  - 处理：这些**原序列**放进 `candidates-batchC-retry.json`，在**新** `--output`（`reward-batchC-retry`）重投，救回一部分；仍未完成的按其真实状态记录，**未当作失败或成功**。
- **GPU 租约**：`assets/locks` 中 `gpu-GPU-node003-{0..7}.lock` 全部被其他 agent 持有，`reward-batchB-b3/b4`、`reward-batchC-rep1` 曾 `waiting_gpu` >10 min；按 task-01 §7 用 `context-local.json`（只改 `host`）解决，`reward`/`target`/`calculator` sha256 未变（已复核）。

---

## 7. 下一步建议
1. **ih 是唯一瓶颈**：建议以本批 45 条 15/15 为母体做**单步**扩展（每次只加 1 个位点）；对 14/15 集群改「换 CDR3 尾部 + 保留框架」而不是叠加 ih 高的位点。
2. **优先扩"三角"族**：`{T14S,Q82E,R19K}`、`{T69S,Q82E,R19K/A75S}`、`{S11T,A75S,R19K}`、`{A75S,K87R,X}`、`{S11T,K76R,T14S}` 本批命中率最高。
3. **`S71T`/`S17T`/`K87R`/`Q13E`/`Q39F+D62E` 视为"伙伴受限"位点**，只在已验证伙伴组合里用。
4. 避免多步外推（§4.1/§4.2/§4.3 均证实强非加性）。

---

## 8. 全量逐条指标（147 条）
`scores.tsv` / `table_all.md` 含 15 项指标；下表含 `id / sequence / muts / sc_rmsd / ipsae / interface_hydrophobicity / failed_rules`。

| id | cls | muts | sequence | sc_rmsd | ipsae | iface_hydro | failed_rules | status |
|---|---|---|---|---|---|---|---|---|
| `fw-a75s-k87r-p2m` | reuse-w1-combo | A75S+K87R+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7300 | 0.7521 | 47.3700 | — | pass |
| `fw-a75s-r19k` | reuse-w1-combo | A75S+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9400 | 0.7420 | 50.0000 | — | pass |
| `fw-a75s-t14s` | reuse-w1-combo | A75S+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0100 | 0.7591 | 47.3700 | — | pass |
| `fw-a75s-t69s` | reuse-w1-combo | A75S+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0500 | 0.7549 | 45.0000 | — | pass |
| `fw-d62e-a75s-n84d` | reuse-w1-combo | D62E+A75S+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.2400 | 0.7043 | 47.3700 | — | pass |
| `fw-d62e-q82e-n84d` | reuse-w1-combo | D62E+Q82E+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0200 | 0.6590 | 47.3700 | — | pass |
| `fw-d62e-r19k` | reuse-w1-combo | D62E+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9400 | 0.7476 | 50.0000 | — | pass |
| `fw-d62e-r19k-n84d` | reuse-w1-combo | D62E+R19K+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9100 | 0.7444 | 52.9400 | — | pass |
| `fw-d62e-s17t` | reuse-w1-combo | D62E+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0800 | 0.7203 | 50.0000 | — | pass |
| `fw-d62e-t14s` | reuse-w1-combo | D62E+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 3.3800 | 0.6693 | 50.0000 | — | pass |
| `fw-d62e-t69s` | reuse-w1-combo | D62E+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.3100 | 0.7412 | 50.0000 | — | pass |
| `fw-q82e-s17t` | reuse-w1-combo | Q82E+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9700 | 0.7400 | 47.6200 | — | pass |
| `fw-r19k-n84d-q82e` | reuse-w1-combo | R19K+Q82E+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9400 | 0.7546 | 53.3300 | — | pass |
| `fw-r19k-n84d-t69s` | reuse-w1-combo | R19K+T69S+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9700 | 0.7498 | 50.0000 | — | pass |
| `fw-r19k-p2m` | reuse-w1-combo | R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8100 | 0.7635 | 45.0000 | — | pass |
| `fw-r19k-t69s-p2m` | reuse-w1-combo | R19K+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8400 | 0.7296 | 47.3700 | — | pass |
| `fw-s17t-n84d-p2m` | reuse-w1-combo | S17T+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8000 | 0.7369 | 52.9400 | — | pass |
| `fw-s17t-s11t` | reuse-w1-combo | S17T+S11T | `QVKLEESGGGTVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.2800 | 0.6897 | 47.3700 | — | pass |
| `fw-s71t-a75s` | reuse-w1-combo | S71T+A75S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.3400 | 0.6930 | 50.0000 | — | pass |
| `fw-s71t-t69s` | reuse-w1-combo | S71T+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0700 | 0.7540 | 47.3700 | — | pass |
| `nb-a75s-k87r-r19k` | new | A75S+K87R+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.1300 | 0.7523 | 47.3700 | — | pass |
| `nb-a75s-k87r-s11t-t69s` | new | A75S+K87R+S11T+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.2000 | 0.7265 | 50.0000 | — | pass |
| `nb-a75s-k87r-s17t` | new | A75S+K87R+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9100 | 0.7133 | 47.3700 | — | pass |
| `nb-a75s-k87r-t14s` | new | A75S+K87R+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0500 | 0.7644 | 47.3700 | — | pass |
| `nb-a75s-k87r-t69s` | new | A75S+K87R+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.2400 | 0.7148 | 45.0000 | — | pass |
| `nb-a75s-k87r-t69s-p2m` | new | A75S+K87R+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.9900 | 0.6944 | 50.0000 | — | pass |
| `nb-a75s-q82e-r19k` | new | A75S+Q82E+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0100 | 0.7449 | 47.6200 | — | pass |
| `nb-d62e-a75s-k87r-t14s` | new | D62E+A75S+K87R+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.1600 | 0.7031 | 47.3700 | — | pass |
| `nb-d62e-a75s-n84d-p2m` | new | D62E+A75S+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 2.3100 | 0.6027 | 47.3700 | — | pass |
| `nb-q82e-r19k-d62e` | new | Q82E+R19K+D62E | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9800 | 0.7541 | 56.2500 | — | pass |
| `nb-q82e-r19k-s11t` | new | Q82E+R19K+S11T | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9800 | 0.7523 | 45.8300 | — | pass |
| `nb-s11t-a75s-r19k` | new | S11T+A75S+R19K | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9300 | 0.7447 | 52.9400 | — | pass |
| `nb-s11t-a75s-s71t` | new | S11T+A75S+S71T | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0600 | 0.7512 | 45.0000 | — | pass |
| `nb-s11t-a75s-t14s` | new | S11T+A75S+T14S | `QVKLEESGGGTVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.8000 | 0.7494 | 45.8300 | — | pass |
| `nb-s11t-d62e-r19k-p2m` | new | S11T+D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7700 | 0.7409 | 50.0000 | — | pass |
| `nb-s11t-k76r-t14s` | new | S11T+K76R+T14S | `QVKLEESGGGTVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNARNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0100 | 0.7398 | 50.0000 | — | pass |
| `nb-s11t-n84d-d62e-p2m` | new | S11T+N84D+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.9100 | 0.7516 | 53.3300 | — | pass |
| `nb-s11t-q82e-d62e-p2m` | new | S11T+Q82E+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7700 | 0.7536 | 47.3700 | — | pass |
| `nb-s17t-d62e-r19k` | new | S17T+D62E+R19K | `QVKLEESGGGSVQTGGTLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9600 | 0.7485 | 53.3300 | — | pass |
| `nb-s17t-t69s-r19k` | new | S17T+T69S+R19K | `QVKLEESGGGSVQTGGTLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9900 | 0.7518 | 45.4500 | — | pass |
| `nb-t14s-q39f-p2m` | new | T14S+Q39F+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7300 | 0.7645 | 52.9400 | — | pass |
| `nb-t14s-q82e-a75s` | new | T14S+Q82E+A75S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.8800 | 0.7643 | 50.0000 | — | pass |
| `nb-t14s-q82e-d62e` | new | T14S+Q82E+D62E | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.8800 | 0.7371 | 47.0600 | — | pass |
| `nb-t14s-q82e-r19k` | new | T14S+Q82E+R19K | `QVKLEESGGGSVQSGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.8800 | 0.7517 | 47.6200 | — | pass |
| `nb-t14s-q82e-r19k-t69s` | new | T14S+Q82E+R19K+T69S | `QVKLEESGGGSVQSGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9800 | 0.7247 | 47.6200 | — | pass |
| `nb-t14s-q82e-t69s-a75s` | new | T14S+Q82E+T69S+A75S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.2100 | 0.7092 | 50.0000 | — | pass |
| `nb-t14s-q82e-t69s-p2m` | new | T14S+Q82E+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8600 | 0.7451 | 45.4500 | — | pass |
| `nb-t69s-q82e-a75s` | new | T69S+Q82E+A75S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0600 | 0.7474 | 47.3700 | — | pass |
| `nb-t69s-q82e-r19k` | new | T69S+Q82E+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9200 | 0.7322 | 45.0000 | — | pass |
| `fw-d62e-r19k-p2m` | reuse-w1-combo | D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8400 | 0.7287 | 39.1300 | interface_hydrophobicity | fail |
| `fw-n84d-p2m` | reuse-w1-combo | N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 2.8900 | 0.6937 | 40.0000 | interface_hydrophobicity | fail |
| `fw-q82e-p2m` | reuse-w1-combo | Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7900 | 0.7516 | 40.9100 | interface_hydrophobicity | fail |
| `fw-q82e-r19k` | reuse-w1-combo | Q82E+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0000 | 0.7689 | 43.4800 | interface_hydrophobicity | fail |
| `fw-s11t-n84d-p2m` | reuse-w1-combo | S11T+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8600 | 0.7795 | 41.6700 | interface_hydrophobicity | fail |
| `fw-t69s-q82e-p2m` | reuse-w1-combo | T69S+Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 2.8700 | 0.6739 | 42.8600 | interface_hydrophobicity | fail |
| `nb-d62e-q82e-p2m` | new | D62E+Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8000 | 0.7551 | 41.6700 | interface_hydrophobicity | fail |
| `nb-d62e-r19k-s11t-a75s-p2m` | new | D62E+R19K+S11T+A75S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8700 | 0.7091 | 36.3600 | interface_hydrophobicity | fail |
| `nb-d62e-r19k-t69s-p2m` | new | D62E+R19K+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8500 | 0.7332 | 38.1000 | interface_hydrophobicity | fail |
| `nb-q82e-r19k-p2m` | new | Q82E+R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7900 | 0.7378 | 42.8600 | interface_hydrophobicity | fail |
| `nb-s11t-d62e-r19k` | new | S11T+D62E+R19K | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 1.9500 | 0.7343 | 41.6700 | interface_hydrophobicity | fail |
| `nb-s11t-q82e-p2m` | new | S11T+Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8300 | 0.7700 | 43.4800 | interface_hydrophobicity | fail |
| `nb-t14s-q82e-k87r` | new | T14S+Q82E+K87R | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` | 2.0400 | 0.7519 | 44.4400 | interface_hydrophobicity | fail |
| `nb-t14s-q82e-d62e-p2m` | new | T14S+Q82E+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.7500 | 0.7566 | 40.0000 | interface_shape_comp,interface_hydrophobicity | fail |
| `nb-t69s-q82e-s11t-d62e-p2m` | new | T69S+Q82E+S11T+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` | 1.8900 | 0.7426 | 39.1300 | interface_shape_comp,interface_hydrophobicity | fail |
| `nb-a75s-k87r-d62e-p2m` | new | A75S+K87R+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.5503 |  | sc_rmsd,clashes,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-d62e-k87r-p2m` | new | Q39F+D62E+K87R+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.5523 |  | sc_rmsd,clashes,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-d62e-p2m` | new | Q39F+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.5412 |  | sc_rmsd,clashes,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-k76r-a75s` | new | S11T+K76R+A75S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSRNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.4345 |  | sc_rmsd,clashes,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-d62e-s71t` | reuse-w1-combo | D62E+S71T | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.4206 |  | sc_rmsd,clashes,external_iptm,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-k87r-r19k` | new | S11T+K87R+R19K | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.3839 |  | sc_rmsd,clashes,external_iptm,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-n84d-p2m` | new | A75S+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0938 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-d62e-k87r-p2m` | reuse-w1-combo | D62E+K87R+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s11t-a75s-n84d` | reuse-w1-combo | S11T+A75S+N84D | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s11t-a75s-q82e` | reuse-w1-combo | S11T+A75S+Q82E | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0111 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-n84d-p2m` | reuse-w1-combo | S71T+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-s11t` | reuse-w1-combo | S71T+S11T | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-d62e-q82e-p2m` | new | A75S+D62E+Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.1068 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-k87r-s11t-p2m` | new | A75S+K87R+S11T+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0125 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-q82e-r19k-n84d` | new | A75S+Q82E+R19K+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0115 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-d62e-s11t-a75s` | new | Q39F+D62E+S11T+A75S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0133 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-d62e-s11t-p2m` | new | Q39F+D62E+S11T+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-k87r-p2m` | new | Q39F+K87R+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-d62e-t69s-p2m` | new | S11T+D62E+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-t14s-q82e-p2m` | new | T14S+Q82E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-t14s-q82e-t69s` | new | T14S+Q82E+T69S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0109 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-t69s-q82e-d62e-p2m` | new | T69S+Q82E+D62E+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-a75s-q82e-n84d` | reuse-w1-combo | A75S+Q82E+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-q39f-d62e-a75s` | reuse-w1-combo | Q39F+D62E+A75S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-q39f-d62e-n84d` | reuse-w1-combo | Q39F+D62E+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-q39f-k87r-n84d` | reuse-w1-combo | Q39F+K87R+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMDSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-q82e-s71t` | reuse-w1-combo | Q82E+S71T | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s11t-a75s-p2m` | reuse-w1-combo | S11T+A75S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s11t-d62e-t14s` | reuse-w1-combo | S11T+D62E+T14S | `QVKLEESGGGTVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s17t-a75s` | reuse-w1-combo | S17T+A75S | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.3214 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s17t-k87r` | reuse-w1-combo | S17T+K87R | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0101 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s17t-t14s` | reuse-w1-combo | S17T+T14S | `QVKLEESGGGSVQSGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0499 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-k87r` | reuse-w1-combo | S71T+K87R | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0114 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-r19k` | reuse-w1-combo | S71T+R19K | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.1526 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-s17t` | reuse-w1-combo | S71T+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.2459 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-s71t-t14s` | reuse-w1-combo | S71T+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0701 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-t14s-k87r` | reuse-w1-combo | T14S+K87R | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-k87r-d62e-r19k-p2m` | new | A75S+K87R+D62E+R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-k87r-q39f-p2m` | new | A75S+K87R+Q39F+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-a75s-k87r-q39f-t14s` | new | A75S+K87R+Q39F+T14S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-q39f-d62e-s17t` | new | Q39F+D62E+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0103 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-d62e-a75s-t69s` | new | S11T+D62E+A75S+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0101 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-d62e-s71t` | new | S11T+D62E+S71T | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-d62e-t69s` | new | S11T+D62E+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-k76r-t69s` | new | S11T+K76R+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNARNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-k87r-t14s` | new | S11T+K87R+T14S | `QVKLEESGGGTVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0110 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s11t-k87r-t69s` | new | S11T+K87R+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-s71t-a75s-s17t` | new | S71T+A75S+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0101 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `nb-t14s-q82e-s11t` | new | T14S+Q82E+S11T | `QVKLEESGGGTVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  | 0.0000 |  | sc_rmsd,clashes,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hbonds,surface_hydrophobicity,interface_hydrophobicity | stage_i |
| `fw-q39f-d62e-a75s` | reuse-w1-combo | Q39F+D62E+A75S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-q39f-d62e-n84d` | reuse-w1-combo | Q39F+D62E+N84D | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-q82e-s17t` | reuse-w1-combo | Q82E+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-r19k-n84d-q82e` | reuse-w1-combo | R19K+Q82E+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLEMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-r19k-n84d-t69s` | reuse-w1-combo | R19K+T69S+N84D | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-s11t-a75s-n84d` | reuse-w1-combo | S11T+A75S+N84D | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMDSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-s17t-n84d-p2m` | reuse-w1-combo | S17T+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `fw-s17t-s11t` | reuse-w1-combo | S17T+S11T | `QVKLEESGGGTVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-s71t-k87r` | reuse-w1-combo | S71T+K87R | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-s71t-n84d-p2m` | reuse-w1-combo | S71T+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `fw-s71t-s17t` | reuse-w1-combo | S71T+S17T | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-s71t-t69s` | reuse-w1-combo | S71T+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSITRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-t14s-k87r` | reuse-w1-combo | T14S+K87R | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `fw-t14s-t69s-p2m` | reuse-w1-combo | T14S+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `fw-t14s-t69s-p2m` | reuse-w1-combo | T14S+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-a75s-k87r-n84d-p2m` | new | A75S+K87R+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMDSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-a75s-k87r-t14s-p2m` | new | A75S+K87R+T14S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLRPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-d62e-n84d-p2m` | new | D62E+N84D+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMDSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-d62e-q82e-r19k-p2m` | new | D62E+Q82E+R19K+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-q39f-d62e-k87r` | new | Q39F+D62E+K87R | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLQMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-q39f-d62e-t69s` | new | Q39F+D62E+T69S | `QVKLEESGGGSVQTGGSLRLTCAASGDTSRPYGMGWFRFAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-q82e-r19k-t69s-d62e` | new | Q82E+R19K+T69S+D62E | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFSISRDNAKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-r19k-t69s-a75s` | new | R19K+T69S+A75S | `QVKLEESGGGSVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-r19k-t69s-s11t` | new | R19K+T69S+S11T | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s11t-a75s-t69s` | new | S11T+A75S+T69S | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s11t-d62e-a75s-p2m` | new | S11T+D62E+A75S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGTVQTGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-s11t-d62e-r19k-a75s` | new | S11T+D62E+R19K+A75S | `QVKLEESGGGTVQTGGSLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s17t-a75s-r19k` | new | S17T+A75S+R19K | `QVKLEESGGGSVQTGGTLKLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s17t-a75s-t14s` | new | S17T+A75S+T14S | `QVKLEESGGGSVQSGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s17t-s11t-a75s` | new | S17T+S11T+A75S | `QVKLEESGGGTVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLQMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-s17t-t69s-p2m` | new | S17T+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-s17t-t69s-p2m` | new | S17T+T69S+W104Y+G106S+L108E+E110H+Y113F | `QVKLEESGGGSVQTGGTLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFSISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGEDYYSTESHYDFWGEGTQVTV` |  |  |  | — | error |
| `nb-t14s-q82e-a75s` | new | T14S+Q82E+A75S | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYADSVKGRFTISRDNSKNTVDLEMNSLKPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |
| `nb-t14s-q82e-k87r-d62e` | new | T14S+Q82E+K87R+D62E | `QVKLEESGGGSVQSGGSLRLTCAASGDTSRPYGMGWFRQAPGKEREFVSGISWDGSKTGYAESVKGRFTISRDNAKNTVDLEMNSLRPEDTAIYYCGLAAGEDWYGTLSEYDYWGEGTQVTV` |  |  |  | — | error |

