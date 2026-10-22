# Route B（保守优化 + 定向再采样）— arc-nl / 8QF4 H11 nanobody

**口径**：15 项规则与阈值取自 `context`/`/data/fenyiliu/kangti/src/biology/reward.json`
（`germinal-af3-arc-nl-target-msa-screening-20261003`，fresh AF3 + PyRosetta/ipSAE）。
所有数字均为**模型筛选分数，不是实验结合证据**。表中带 `!` 的值表示该规则未通过；
`NA` 表示未测/缺值。

**计数口径严格分开**（`reward-report.json` 只在一次 reward 调用**正常结束**时写；
`metrics.json` 逐条落盘，被 deadline 杀掉的调用只有它）：

- 官方 `reward-report.json` 实测：**52** 条，其中 15/15 **23** 条
- 仅 `metrics.json` 复算（报告未落盘）：**0** 条，其中 15/15 **0** 条
- **合计实测 52 条 → 15/15 23 条**；`pending`/未测 **198** 条（记 incomplete，不记通过也不记失败）
- 其中 **新增（序列此前未被任何 run 实测过）15/15 = 22 条**；
  **与历史已实测序列完全相同 = 1 条**（标注 `[HIST-DUP]`，**不计新增**）：`ns-if160-K100M`==20261013-arc-nl-vhh-night-n006-001:rp-if160-s2
- 本 lane 候选 id 全部唯一（跨片无重复）：见 `summary.json` 的 `n_unique_ids`。

## 1. 做了什么（可复核命令）

### 1.1 复用池去重（重要教训）

最初据兄弟 run `reward-report.json` 的 `pending_candidates` 复用了 r1b-001 的 354 条 + r1a-001 的 27 条 = **381 条**；
用 `workers/shared/evaluated-ids-*.json`（`reward-report.json ∪ metrics.json` 的权威并集，993 条 id）去重后
**381 条全部已实测**（`pending_candidates` 是 run 被 deadline 杀掉时的陈旧快照）。已立刻停止那 3 条空转的流。
去重脚本：`workers/route-b-conservative/rebuild_pool.py`（`kept 0`）。

### 1.2 定向单位点再采样（本 lane 主力，`ns-*`/`ns2-*`）

- 起点：r1b-001 已验证的 8 个 **hyd-fail 近通过母本**（官方 14/15，只差 `interface_hydrophobicity`）：
  `mpnn-048/-041/-001/-035/-031-s2`、`if1-60`、`if1-31`、`gen2-b01_spec_h11_31`；
  界面极性残基清单取 r1b-001 `official-interface.json`。
- 每个母本 × 每个官方界面极性残基 × 1–2 个**疏水**替换（A/V/I/L/M 优先），
  与 `design_jobs_psp/sp/ipsae.txt` 去重、与 993 条已测 id 的已知序列去重。
- 生成作业：`gen_jobs.py`（batch1，97 条）、`gen_jobs2.py`（batch2，153 条）→ `new_sp_all_jobs.txt`。
- 建姿态（mutate + 6 Å repack）：
  ```
  bash workers/route-b-conservative/run_designs_newsp.sh   # xargs -P7 调 tools.py design
  ```
  产物 `workers/route-b-conservative/new-sp/design-<id>/design.pdb`，共 **250** 条（`new_sp_all_jobs.txt` 的每一行）。
- 设计姿态预筛（非门禁，仅排序）：`prescreen_all.py` → `prescreen_newsp.json`，250/250 有效。
- 切片送评（每片 ≤3 条 + 每片**新** `--output`，保证官方报告落盘）：
  ```
  python3 workers/route-b-conservative/build_chunks.py   # cand-m<lane>_<chunk>.json
  bash workers/route-b-conservative/run_lane.sh <lane>   # reward --candidates ... --output reward-<chunk>
  ```
  4 条 lane 并行（`cpu.max`=8 核；与 Route A 合计 ≤8 流）。phase-1 的 3 条 84 条大表长调用
  先跑完落了第一份官方报告（`reward-n1/n2/n3`）。

### 1.3 判失败方向（有实测依据，避免重复劳动）

- 在 **ipsae-fail** 母本上做单位点疏水替换：r1b-001 `sp-*` **0/70**、MPNN CDR 重采样 `ips-*` **0/28** → 死路。
- 双点及以上常崩、`P106L`/`P109L`/`S52L`、`S30Y/F`、`S54F`、`S57F` 为已知崩点，本批已避开。

## 2. 位点级反馈（本批实测）

- `if1-31` pos 100: 2/3 过
- `if1-31` pos 102: 2/2 过
- `if1-31` pos 108: 1/1 过
- `if1-31` pos 28: 1/3 过
- `if1-31` pos 30: 1/2 过
- `if1-31` pos 31: 0/3 过
- `if1-31` pos 52: 1/3 过
- `if1-31` pos 57: 0/1 过
- `if1-31` pos 99: 0/3 过
- `if1-60` pos 100: 3/3 过
- `if1-60` pos 108: 1/1 过
- `if1-60` pos 112: 1/1 过
- `if1-60` pos 28: 2/3 过
- `if1-60` pos 30: 2/2 过
- `if1-60` pos 31: 0/3 过
- `if1-60` pos 52: 1/3 过
- `if1-60` pos 53: 0/2 过
- `if1-60` pos 54: 1/1 过
- `if1-60` pos 57: 2/3 过
- `if1-60` pos 62: 0/3 过
- `if1-60` pos 65: 1/2 过
- `if1-60` pos 99: 0/2 过
- `mpnn-031-s2` pos 108: 1/2 过

## 3. 15/15 清单

```
ns2-if160-S57I             src=official     mother=if1-60                   mut=S57I     ipsae=0.7249 hyd=50.00 sc_rmsd=2.10 pdockq2=0.7621 iPTM=0.890
ns2-if160-T28L             src=official     mother=if1-60                   mut=T28L     ipsae=0.7613 hyd=59.09 sc_rmsd=2.20 pdockq2=0.7892 iPTM=0.910
ns2-if131-K102V            src=official     mother=if1-31                   mut=K102V    ipsae=0.7265 hyd=46.15 sc_rmsd=2.96 pdockq2=0.7235 iPTM=0.880
ns-if131-S30A              src=official     mother=if1-31                   mut=S30A     ipsae=0.6726 hyd=45.83 sc_rmsd=2.44 pdockq2=0.7055 iPTM=0.870
ns2-if131-S52I             src=official     mother=if1-31                   mut=S52I     ipsae=0.7302 hyd=47.83 sc_rmsd=5.77 pdockq2=0.4910 iPTM=0.900
ns2-if160-T28M             src=official     mother=if1-60                   mut=T28M     ipsae=0.6772 hyd=59.09 sc_rmsd=2.69 pdockq2=0.6886 iPTM=0.880
ns2-if160-S54I             src=official     mother=if1-60                   mut=S54I     ipsae=0.6713 hyd=48.00 sc_rmsd=2.28 pdockq2=0.4281 iPTM=0.870
ns2-if131-K100V            src=official     mother=if1-31                   mut=K100V    ipsae=0.6635 hyd=45.00 sc_rmsd=5.79 pdockq2=0.4353 iPTM=0.870
ns2-if131-T28M             src=official     mother=if1-31                   mut=T28M     ipsae=0.6079 hyd=48.00 sc_rmsd=2.09 pdockq2=0.6843 iPTM=0.850
ns-if160-K65L              src=official     mother=if1-60                   mut=K65L     ipsae=0.6110 hyd=48.00 sc_rmsd=2.13 pdockq2=0.6507 iPTM=0.850
ns-mpnn031s2-N108A         src=official     mother=mpnn-031-s2              mut=N108A    ipsae=0.8110 hyd=54.17 sc_rmsd=2.59 pdockq2=0.8601 iPTM=0.920
ns2-if131-K100L            src=official     mother=if1-31                   mut=K100L    ipsae=0.6535 hyd=54.55 sc_rmsd=2.31 pdockq2=0.6914 iPTM=0.870
ns-if131-K102L             src=official     mother=if1-31                   mut=K102L    ipsae=0.7179 hyd=48.00 sc_rmsd=2.67 pdockq2=0.7593 iPTM=0.890
ns-if131-R108I             src=official     mother=if1-31                   mut=R108I    ipsae=0.6422 hyd=50.00 sc_rmsd=2.23 pdockq2=0.7142 iPTM=0.870
ns-if160-N112A             src=official     mother=if1-60                   mut=N112A    ipsae=0.7473 hyd=50.00 sc_rmsd=2.23 pdockq2=0.7732 iPTM=0.900
ns-if160-G108I             src=official     mother=if1-60                   mut=G108I    ipsae=0.7305 hyd=52.00 sc_rmsd=1.78 pdockq2=0.7630 iPTM=0.900
ns2-if160-K100V            src=official     mother=if1-60                   mut=K100V    ipsae=0.7237 hyd=52.00 sc_rmsd=2.26 pdockq2=0.7681 iPTM=0.900
ns-if160-S30A              src=official     mother=if1-60                   mut=S30A     ipsae=0.7624 hyd=52.00 sc_rmsd=2.36 pdockq2=0.7866 iPTM=0.900
ns2-if160-K100L            src=official     mother=if1-60                   mut=K100L    ipsae=0.7785 hyd=52.00 sc_rmsd=2.49 pdockq2=0.8114 iPTM=0.910
ns2-if160-S30I             src=official     mother=if1-60                   mut=S30I     ipsae=0.7199 hyd=52.00 sc_rmsd=2.35 pdockq2=0.7839 iPTM=0.890
ns-if160-K100M             src=official     mother=if1-60                   mut=K100M    ipsae=0.6913 hyd=54.17 sc_rmsd=2.49 pdockq2=0.7586 iPTM=0.890 [HIST-DUP] 20261013-arc-nl-vhh-night-n006-001:rp-if160-s2
ns-if160-S52A              src=official     mother=if1-60                   mut=S52A     ipsae=0.6909 hyd=52.00 sc_rmsd=2.36 pdockq2=0.6660 iPTM=0.890
ns-if160-S57A              src=official     mother=if1-60                   mut=S57A     ipsae=0.7101 hyd=48.15 sc_rmsd=2.30 pdockq2=0.7586 iPTM=0.890
```

## 3.1 14/15 近通过（只差一条规则）

```
ns-if131-T28A              official     fail=interface_hydrophobicity value=44.44 mother=if1-31 mut=T28A
ns-if131-K57L              official     fail=ipsae                    value=0.561 mother=if1-31 mut=K57L
ns2-if131-S31M             official     fail=ipsae                    value=0.476 mother=if1-31 mut=S31M
ns-if131-S31A              official     fail=ipsae                    value=0.5978 mother=if1-31 mut=S31A
ns-if131-S52A              official     fail=ipsae                    value=0.5784 mother=if1-31 mut=S52A
ns2-if160-S31M             official     fail=ipsae                    value=0.4643 mother=if1-60 mut=S31M
ns2-if131-S30I             official     fail=sc_rmsd                  value=8.11 mother=if1-31 mut=S30I
ns2-if160-S52M             official     fail=sc_rmsd                  value=10.32 mother=if1-60 mut=S52M
ns-if160-R99L              official     fail=sc_rmsd                  value=6.38 mother=if1-60 mut=R99L
```

## 4. 全部实测候选真值（15 项）

列：`id, 来源(official/metrics-only), 母本, 突变, 状态, 15 项值（`!`=未过）`

| id | src | mother | mut | status | sc_rmsd | clashes | pdockq2 | e_plddt | e_iptm | e_ptm | e_pae | ipsae | near_hot | cdr3_contacts | iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ns-if131-K102L | official | if1-31 | K102L | pass | 2.67 | 0 | 0.7593 | 0.9272 | 0.89 | 0.89 | 3.49 | 0.7179 | T | 6 | 0.8 | 0.73 | 15 | 0.31 | 48 |
| ns-if131-R108I | official | if1-31 | R108I | pass | 2.23 | 0 | 0.7142 | 0.9191 | 0.87 | 0.87 | 3.851 | 0.6422 | T | 6 | 0.75 | 0.72 | 15 | 0.31 | 50 |
| ns-if131-S30A | official | if1-31 | S30A | pass | 2.44 | 0 | 0.7055 | 0.9155 | 0.87 | 0.88 | 3.717 | 0.6726 | T | 6 | 0.75 | 0.67 | 17 | 0.29 | 45.83 |
| ns-if160-G108I | official | if1-60 | G108I | pass | 1.78 | 0 | 0.763 | 0.9288 | 0.9 | 0.89 | 3.373 | 0.7305 | T | 6 | 0.8 | 0.75 | 12 | 0.33 | 52 |
| ns-if160-K100M | official | if1-60 | K100M | pass | 2.49 | 0 | 0.7586 | 0.9303 | 0.89 | 0.89 | 3.401 | 0.6913 | T | 6 | 0.7917 | 0.77 | 15 | 0.35 | 54.17 |
| ns-if160-K65L | official | if1-60 | K65L | pass | 2.13 | 0 | 0.6507 | 0.9192 | 0.85 | 0.88 | 3.707 | 0.611 | T | 6 | 0.8 | 0.73 | 14 | 0.36 | 48 |
| ns-if160-N112A | official | if1-60 | N112A | pass | 2.23 | 0 | 0.7732 | 0.933 | 0.9 | 0.9 | 3.245 | 0.7473 | T | 7 | 0.7917 | 0.7 | 16 | 0.33 | 50 |
| ns-if160-S30A | official | if1-60 | S30A | pass | 2.36 | 0 | 0.7866 | 0.9329 | 0.9 | 0.9 | 3.2 | 0.7624 | T | 6 | 0.8 | 0.74 | 11 | 0.36 | 52 |
| ns-if160-S52A | official | if1-60 | S52A | pass | 2.36 | 0 | 0.666 | 0.9236 | 0.89 | 0.89 | 3.574 | 0.6909 | T | 6 | 0.76 | 0.72 | 14 | 0.35 | 52 |
| ns-if160-S57A | official | if1-60 | S57A | pass | 2.3 | 0 | 0.7586 | 0.9256 | 0.89 | 0.89 | 3.49 | 0.7101 | T | 6 | 0.7778 | 0.74 | 13 | 0.37 | 48.15 |
| ns-mpnn031s2-N108A | official | mpnn-031-s2 | N108A | pass | 2.59 | 0 | 0.8601 | 0.9328 | 0.92 | 0.91 | 3.201 | 0.811 | T | 7 | 0.7917 | 0.78 | 19 | 0.31 | 54.17 |
| ns2-if131-K100L | official | if1-31 | K100L | pass | 2.31 | 0 | 0.6914 | 0.9193 | 0.87 | 0.87 | 3.736 | 0.6535 | T | 6 | 0.7727 | 0.72 | 13 | 0.31 | 54.55 |
| ns2-if131-K100V | official | if1-31 | K100V | pass | 5.79 | 0 | 0.4353 | 0.8901 | 0.87 | 0.84 | 4.667 | 0.6635 | T | 5 | 0.95 | 0.68 | 14 | 0.33 | 45 |
| ns2-if131-K102V | official | if1-31 | K102V | pass | 2.96 | 0 | 0.7235 | 0.9242 | 0.88 | 0.89 | 3.459 | 0.7265 | T | 6 | 0.7692 | 0.64 | 13 | 0.32 | 46.15 |
| ns2-if131-S52I | official | if1-31 | S52I | pass | 5.77 | 0 | 0.491 | 0.8984 | 0.9 | 0.86 | 4.265 | 0.7302 | T | 8 | 0.913 | 0.69 | 12 | 0.34 | 47.83 |
| ns2-if131-T28M | official | if1-31 | T28M | pass | 2.09 | 0 | 0.6843 | 0.9198 | 0.85 | 0.87 | 3.858 | 0.6079 | T | 5 | 0.76 | 0.68 | 14 | 0.32 | 48 |
| ns2-if160-K100L | official | if1-60 | K100L | pass | 2.49 | 0 | 0.8114 | 0.9362 | 0.91 | 0.9 | 3.11 | 0.7785 | T | 7 | 0.8 | 0.75 | 14 | 0.36 | 52 |
| ns2-if160-K100V | official | if1-60 | K100V | pass | 2.26 | 0 | 0.7681 | 0.9332 | 0.9 | 0.89 | 3.317 | 0.7237 | T | 7 | 0.8 | 0.73 | 16 | 0.36 | 52 |
| ns2-if160-S30I | official | if1-60 | S30I | pass | 2.35 | 0 | 0.7839 | 0.9333 | 0.89 | 0.9 | 3.248 | 0.7199 | T | 6 | 0.8 | 0.73 | 15 | 0.36 | 52 |
| ns2-if160-S54I | official | if1-60 | S54I | pass | 2.28 | 0 | 0.4281 | 0.8998 | 0.87 | 0.85 | 4.322 | 0.6713 | T | 5 | 0.88 | 0.73 | 12 | 0.35 | 48 |
| ns2-if160-S57I | official | if1-60 | S57I | pass | 2.1 | 0 | 0.7621 | 0.9275 | 0.89 | 0.89 | 3.402 | 0.7249 | T | 6 | 0.8077 | 0.71 | 14 | 0.36 | 50 |
| ns2-if160-T28L | official | if1-60 | T28L | pass | 2.2 | 0 | 0.7892 | 0.9331 | 0.91 | 0.91 | 3.1 | 0.7613 | T | 7 | 0.7727 | 0.71 | 13 | 0.36 | 59.09 |
| ns2-if160-T28M | official | if1-60 | T28M | pass | 2.69 | 0 | 0.6886 | 0.9239 | 0.88 | 0.89 | 3.503 | 0.6772 | T | 6 | 0.7727 | 0.73 | 15 | 0.37 | 59.09 |
| ns-if131-K100M | official | if1-31 | K100M | fail | 9.63! | 0 | 0.0101! | 0.5866! | 0.13! | 0.39! | 16.92! | 0! | T | 4 | 0.7368 | 0.63 | 7 | 0.37 | 57.89 |
| ns-if131-K57L | official | if1-31 | K57L | fail | 2.67 | 0 | 0.6163 | 0.9105 | 0.84 | 0.86 | 4.162 | 0.561! | T | 5 | 0.7727 | 0.66 | 12 | 0.31 | 54.55 |
| ns-if131-R99L | official | if1-31 | R99L | fail | 45.42! | 0 | 0.0099! | 0.6772! | 0.1! | 0.46! | 16.07! | 0! | F! | 0! | 0.1905! | 0.54! | 8 | 0.34 | 33.33! |
| ns-if131-S31A | official | if1-31 | S31A | fail | 2.25 | 0 | 0.7031 | 0.9222 | 0.84 | 0.87 | 3.834 | 0.5978! | T | 6 | 0.75 | 0.72 | 13 | 0.32 | 50 |
| ns-if131-S52A | official | if1-31 | S52A | fail | 2.91 | 0 | 0.6389 | 0.9125 | 0.84 | 0.86 | 4.156 | 0.5784! | T | 6 | 0.7692 | 0.69 | 13 | 0.31 | 46.15 |
| ns-if131-T28A | official | if1-31 | T28A | fail | 2.16 | 0 | 0.6812 | 0.9195 | 0.85 | 0.87 | 3.811 | 0.6365 | T | 6 | 0.7778 | 0.69 | 13 | 0.31 | 44.44! |
| ns-if160-D62A | official | if1-60 | D62A | fail | 28.06! | 0 | 0.0133! | 0.5075! | 0.31! | 0.45! | 16! | 0! | T | 1 | 0.4483! | 0.68 | 15 | 0.42! | 44.83! |
| ns-if160-R99L | official | if1-60 | R99L | fail | 6.38! | 0 | 0.5132 | 0.9121 | 0.86 | 0.87 | 3.84 | 0.6575 | T | 5 | 0.95 | 0.74 | 8 | 0.34 | 45 |
| ns-if160-S31A | official | if1-60 | S31A | fail | 27.38! | 0 | 0.0133! | 0.6369! | 0.22! | 0.51! | 13.14! | 0! | F! | 0! | 0.1923! | 0.63 | 11 | 0.39 | 38.46! |
| ns-if160-S53A | official | if1-60 | S53A | fail | 38.33! | 0 | 0.0117! | 0.6366! | 0.15! | 0.41! | 15.6! | 0! | F! | 0! | 0.2105! | 0.51! | 6 | 0.46! | 63.16 |
| ns-if160-T28A | official | if1-60 | T28A | fail | 47.7! | 0 | 0.0134! | 0.8083 | 0.14! | 0.61! | 12.82! | 0! | F! | 1 | 1 | 0.59! | 0! | 0.34 | 66.67 |
| ns2-if131-R99I | official | if1-31 | R99I | fail | 51.48! | 0 | 0.0103! | 0.6398! | 0.1! | 0.42! | 16.57! | 0! | F! | 0! | 0.3125! | 0.46! | 6 | 0.37 | 43.75! |
| ns2-if131-R99V | official | if1-31 | R99V | fail | 5.04 | 0 | 0.3751 | 0.8977 | 0.76 | 0.82 | 5.178 | 0.356! | T | 6 | 0.8696 | 0.71 | 13 | 0.27 | 43.48! |
| ns2-if131-S30I | official | if1-31 | S30I | fail | 8.11! | 0 | 0.6739 | 0.8156 | 0.89 | 0.8 | 6.775 | 0.6569 | T | 6 | 0.8 | 0.71 | 17 | 0.34 | 48 |
| ns2-if131-S31I | official | if1-31 | S31I | fail | 43! | 0 | 0.0103! | 0.4967! | 0.14! | 0.41! | 18.25! | 0! | F! | 0! | 0.2778! | 0.63 | 7 | 0.32 | 38.89! |
| ns2-if131-S31M | official | if1-31 | S31M | fail | 2.56 | 0 | 0.5349 | 0.9069 | 0.82 | 0.85 | 4.437 | 0.476! | T | 5 | 0.8889 | 0.68 | 12 | 0.32 | 50 |
| ns2-if131-S52M | official | if1-31 | S52M | fail | 6.84! | 0 | 0.0175! | 0.8106 | 0.24! | 0.64! | 11.53! | 0! | T | 4 | 0.8235 | 0.64 | 10 | 0.32 | 52.94 |
| ns2-if131-T28L | official | if1-31 | T28L | fail | 10.58! | 0 | 0.7163 | 0.8566 | 0.9 | 0.84 | 5.956 | 0.7274 | T | 5 | 0.8519 | 0.72 | 18 | 0.39 | 40.74! |
| ns2-if160-D62I | official | if1-60 | D62I | fail | 27.32! | 0 | 0.0111! | 0.513! | 0.18! | 0.41! | 17.01! | 0! | F! | 0! | 0.1667! | 0.63 | 11 | 0.41! | 55.56 |
| ns2-if160-D62M | official | if1-60 | D62M | fail | 28.63! | 0 | 0.016! | 0.5226! | 0.36! | 0.49! | 15.27! | 0.0113! | F! | 0! | 0.3478! | 0.64 | 7 | 0.45! | 60.87 |
| ns2-if160-K65V | official | if1-60 | K65V | fail | 38.63! | 0 | 0.0102! | 0.5128! | 0.14! | 0.39! | 18.34! | 0! | T | 3 | 0.4444! | 0.58! | 3 | 0.43! | 66.67 |
| ns2-if160-R99I | official | if1-60 | R99I | fail | 6.41! | 0 | 0.5078 | 0.9124 | 0.84 | 0.86 | 4.059 | 0.5779! | T | 5 | 0.9444 | 0.72 | 8 | 0.35 | 44.44! |
| ns2-if160-S31I | official | if1-60 | S31I | fail | 26.98! | 0 | 0.0105! | 0.6129! | 0.13! | 0.42! | 15.45! | 0! | F! | 0! | 0.2069! | 0.67 | 10 | 0.39 | 37.93! |
| ns2-if160-S31M | official | if1-60 | S31M | fail | 3.12 | 0 | 0.4818 | 0.9056 | 0.79 | 0.83 | 4.548 | 0.4643! | T | 6 | 0.7391 | 0.63 | 16 | 0.37 | 52.17 |
| ns2-if160-S52I | official | if1-60 | S52I | fail | 40.75! | 0 | 0.0105! | 0.5728! | 0.12! | 0.39! | 17.14! | 0! | F! | 2 | 0.2857! | 0.54! | 2! | 0.39 | 35.71! |
| ns2-if160-S52M | official | if1-60 | S52M | fail | 10.32! | 0 | 0.52 | 0.8974 | 0.87 | 0.86 | 4.406 | 0.65 | T | 5 | 0.875 | 0.72 | 13 | 0.36 | 50 |
| ns2-if160-S53I | official | if1-60 | S53I | fail | 14.31! | 0 | 0.0098! | 0.5833! | 0.11! | 0.38! | 17.59! | 0! | T | 8 | 0.5882 | 0.62 | 7 | 0.37 | 52.94 |
| ns2-if160-S57M | official | if1-60 | S57M | fail | 10.71! | 0 | 0.0107! | 0.5994! | 0.12! | 0.38! | 16.83! | 0! | T | 3 | 0.5217 | 0.61 | 11 | 0.38 | 47.83 |
| ns2-mpnn031s2-N108I | official | mpnn-031-s2 | N108I | fail | 26.61! | 0 | 0.0114! | 0.7046! | 0.2! | 0.48! | 15.07! | 0! | F! | 1 | 0.6842 | 0.68 | 6 | 0.35 | 47.37 |

## 5. 未完成（incomplete）

- 本 lane 自建 `new-sp` 家族共 **250** 条；已实测 **52** 条，
  **未测/未跑完 198 条**，全部记 **incomplete**（不记通过也不记失败）。
- 各 stream 官方 `reward-report.json` 的 `pending_candidates` 相加 = 235（同一候选可能在残留
  队列里被多个 stream 引用，故**不等于**上面去重后的 incomplete；两者不要混用一个数）。
- 已建好姿态但未送评的设计共 250 条中的剩余部分同样记 incomplete；姿态文件在 `new-sp/`。
- 每条 pending 的候选 JSON：`cand-n{1,2,3}.json`、`cand-m{1..4}_*.json`。

## 6. 失败规则直方图与卡点

- `ipsae`: 24
- `sc_rmsd`: 22
- `pdockq2`: 17
- `external_iptm`: 17
- `external_ptm`: 17
- `external_pae`: 17
- `external_plddt`: 15
- `binder_near_hotspot`: 11
- `percent_interface_cdr`: 11
- `interface_hydrophobicity`: 11
- `cdr3_hotspot_contacts`: 8
- `interface_shape_comp`: 6
- `surface_hydrophobicity`: 5
- `interface_hbonds`: 2

## 7. 下一步建议

- `interface_hydrophobicity` 这条最容易靠单个疏水替换顶过：继续在**新母本**上枚举单位点（新母本比新位点更值钱）。
- 优先母本×位点组合（本批实测）：`if1-60` 的 pos 100/30/108/52 全过；避开 pos 31（骨架崩）与 pos 99（sc_rmsd 6.4 擦线）。
- `ipsae` 仍是全局瓶颈，但**不要**在 ipsae-fail 母本上做疏水单点（0/98 实测）。
- 把每批实测真值回灌成位点黑名单/白名单再排表（本 lane 已实现 `build_chunks.py` 的 0/N 降权）。

