**结论**：两条路线都进了 `reward`，其中保守优化路线产出了本批唯一一条 15/15 候选（**1 条候选、3 次独立通过**），生成式路线系统性失败；同时查出一个此前未知、可核查的关键混淆因素：**同一条候选的 15/15 与否与 `calculator.jax_cache` 配置一一对应**。所有数值都是结构筛选读数，不是实验结合证据。

**15/15 候选**
- `rb_d13_A14S_A23S`（120 aa，B 链）：`QLQLVETGGGQVQSGGSLRLSCSASGRTFAGLSVKWFRQPPGAEREWVAHST...`（完整序列见 result.md §3，sha256 前 16 位 `436e9662d00de7d1`），= 历史 13/15 候选 `m2-003-l11q` + `A14S` + `A23S`（两个框架表面 Ala→Ser）
- 三次独立通过、数值一致：`sc_rmsd 4.39` / `pdockq2 0.7788` / `iptm 0.86` / `ptm 0.84` / `pae 5.80` / `ipsae 0.678` / `pct_cdr 0.59` / `ifhyd 45.45` / `sfhyd 0.37`
- 证据：`workers/routeB/reward-ctlp2/reward-report.json`、`workers/routeB/reward-px/reward-report.json`、`workers/routeB/reward-v1/reward-report.json`（均 `failed_rules=[]`, `unavailable_rules=[]`）

**两条路线各自的结果**
- B 保守优化（`workers/routeB/result.md`）：69 条已测事件、27 份报告、**3 次通过事件（1 条唯一候选）**。判据是先用 CPU 复刻 `interface_hydrophobicity`/`surface_hydrophobicity` 代理筛选，再定向做「1×埋藏界面极性→疏水 + 2×非界面暴露 apolar→极性」。我的界面复算（`geometry.py` 同函数）与 reward 记录逐位一致，已作为 `feedback-01.md` 回灌。
- A 姿态锚定生成式（`workers/routeA/result.md`）：**34 条已测事件、0 通过**。BoltzGen nanobody-anything 8 套配置 + RFantibody 部分扩散的产物，AF3 一律判为另一姿态：`sc_rmsd 14.8–66 Å`、`ipsae 0.00`、`ipTM 0.08–0.26`。**"姿态锚定"在本目标上没有自动成立**，这是本批最明确的负结果。

**关键发现：结果与 `jax_cache` 一一对应（此前未记录）**
- `rb_d13` 全部 17 条记录：`pass 3 / fail 7 / healthy 13–15 1 / AF3 -9 或未完成 6`
- 空自建缓存（`workers/routeB/cache/jax-private`、`cache/jax-v1`）→ **3/3 pass**
- 共享 `assets/cache/jax` → **0/5 pass，且失败分支逐位相同**（`sc 2.49 / ipsae 0.0 / ifhyd 42.11`）
- 交叉验证：`reward` 的 provenance 只哈希 target/reward/candidates/protocol，**不含 `jax_cache`**；routeA 做单变量诊断（只换缓存目录）把同一条候选从 fail 变成 **14/15**（`workers/routeA/rep-diag-02/reward-report.json`）。routeA 的 rep-01/02/03 共 12 次复评全部正常收尾、`returncode=0`、0 通过，即都在共享缓存分支。
- 另一条正面证据：`refcheck_m2-003-l11q` 与 20261003 记录**逐位复现**（`workers/routeB/reward-refcheck/reward-report.json`），说明差异不是"协议随机"，而是运行配置决定的姿态吸引子。
- 裕量提醒：pass 分支 `ifhyd 45.45`（10/22）、diag 分支 `40.91`（9/22），差一个 4.0 Å 边界接触残基，属压线通过。

**未通过指标（routeB 全部 fail 事件频次）**
`ipsae 65`、`external_ptm 62`、`external_pae 62`、`pdockq2 59`、`external_iptm 59`、`external_plddt 49`、`sc_rmsd 48`、`binder_near_hotspot 41`、`interface_shape_comp 35`、`interface_hydrophobicity 34`、`percent_interface_cdr 23`、`surface_hydrophobicity 17`。大多数 fail 是整体姿态掉进诱饵分支，而非单条规则差一点。
- 最接近的 13/15：`rb_f06_E104L_A23S`（差 `ipsae` + `surface_hydrophobicity`）、`rb_d13`（fail 分支）、`refcheck_m2-003-l11q`（差 `surface_hydrophobicity 0.42` + `ifhyd 41.67`）
- 最有裕量的健康分支：`rb_d08_E104L_A14S_A23S`（`ifhyd 50.0 ✓`、`sfhyd 0.35 ✓`、`sc 1.69`），只差 `ipsae/pae/ptm`

**环境问题（如实保留，非候选阴性）**
- 并发过量触发 cgroup 32 GB OOM：AF3 `returncode=-9`（SIGKILL），routeA 3 条 + routeB 多批
- `waiting_gpu` / `cancelled` 残留记录（`reward-batch-01..06`、`reward2-*`）已记为未执行
- **resume 陷阱**：`reward` 续跑会跳过 `metrics.json` 已记录项，**包括 `-9` 失败的**，重试必须换新 `--output`

**下一步建议**
1. 复现 15/15 必须固定 `calculator.jax_cache`；建议把该字段纳入协议/报告，否则同一个"15/15"在不同 worker 间不可比。current 结论应写成"**在空自建 `jax_cache` 下达成**"。
2. 把 "AF3 是否认可界面" 当第一道筛（`iPTM < 0.6` 直接判该次采样无效，不计候选阴性），再谈序列优化。
3. 稳健交付物应把 `ifhyd` 做到 ≥50（例如 `S53L + T100L` 叠加表面极性化），避免压线；`rb_d08` 家族值得继续救 `ipsae`。
4. 生成式路线需要工具层面的复合物整体局部扩散（RFdiffusion partial diffusion + motif 固定），本轮分开给 `-t/-f` 的锚定方式已被证伪。
5. 任何后续实验都要用同末端/同标签构建体做 BLI/SPR + SEC-MALS，来源论文的 101.2 nM 不能赋给本构建体。