**本批做了什么**

3 小时窗口（02:08–05:08Z）内用 2 个原生子智能体并行跑了两条路线，两条都送 `reward`，子会话均已正常结束、无残留进程。

- **路线 A（姿态锚定生成式 + 定向修补）** `workers/route-a-anchored/`：BoltzGen `nanobody-anything`，scaffold = seed 36Z B 链、设计区全 CDR `26-32,50-56,95-106`、热点 `1,6,21`，4 臂共 **160 条唯一 design**（相对 seed 突变 12–19）；再对 14/15 父母做 `desurface`/`hydrophobize`/串联修补。
- **路线 B（保守优化）** `workers/route-b-conservative/`：复用 n006 的 131 条已建未评候选 + 新建「补一刀」单点补丁库 + ProteinMPNN 双分数库。
- 我先做了一条 **seed 36Z 参考测量**（`workers/main/reward-ref/metrics.json`）做基线校准，它复现了历史值（15/15，`interface_hydrophobicity` 45.45）。

**结果证据**

- Run 级独立重算（`workers/main/aggregate.py` → `all-scored.json`、`final-tally.json`）：**223 条完成 fresh AF3+PyRosetta 计分 → 104 条 15/15、43 条 14/15、1 条 13/15**，3 条空指标错误，**199 条 pending**（时间预算）。
- 104 条通过=**104 条唯一序列**；其中 **103 条是本批新设计/新衍生物**，1 条是我的 seed 参考。相对 seed 突变 6–11（保守）与 12–19（生成）。
- 分路线：路线 A 新候选 **37 条**（raw 生成 5/37=13.5% vs 定向修补 32/70=**45.7%**）；路线 B **66 条**（复用 54/99=54.5%，新补丁 12/18=66.7%）。
- 提交格式经我独立复核（`workers/main/verify_passed.py`）：全部单 model、A 链抗原 103 aa 在前、B 链 117 aa 在后、序列与 B 链逐字一致，**0 格式问题、0 重复序列**；所有 `structure_file` 都是设计 PDB，**无一条取自 AF3 输出**。
- 细节：`workers/route-a-anchored/result.md`、`workers/route-b-conservative/result.md`、各自 `final-summary.json`、`workers/main/near-pass-report.md`。

**未通过的指标（`workers/main/near-pass-report.md`）**

- 失败分两类。**整组 AF3 置信度失败**（设计没落回 cognate 姿态，不可修补）：`ipsae` 76、`pdockq2` 75、`external_ptm` 74、`external_iptm` 73、`external_plddt`/`external_pae` 70、`sc_rmsd` 69 —— 主要在路线 A 的 raw 生成与复用池里的低排序分片。
- **差一条疏水规则**（可修补）：`surface_hydrophobicity` 39（路线 A 的 14/15 有 14 条卡在 **0.41–0.42**）、`interface_hydrophobicity` 33（复用池 14/15 有 17 条卡在 **41.9–44.83**）。`clashes` 0 条失败。
- 新的可复核发现：本 reward 的 AF3 输入**无模板、binder 无 MSA**（`af3/input.json` 里 B 链 `unpairedMsa` 为空、`templates: []`），因此 15 项里 14 项基本由序列决定，**只有 `sc_rmsd` 用到设计结构** —— 局部骨架 relax 无法移动疏水指标。路线 B 据此改用**框架表面极性化**（`L11T/A14S/V23T/A39S`）解决 0.41，12/12 通过。

**环境问题（如实）**

- 默认 GPU 锁命名空间 `GPU-node006-2404-*` 被外部容器占满而显卡空闲，两个 worker 都按任务书授权用了降阈值 fallback context（`min_free=16000`、独立 host 标签），已在各自 `result.md` 标注为**资源适配而非标准路径**。真实瓶颈是 4 CPU（~3 min/候选）。无 OOM、无 SIGKILL。

**下一步建议**

1. 把路线 B 验证过的**框架表面极性化补丁**迁移到路线 A 那 14 条 `surface=0.41` 的 14/15 上——这是当前最便宜的一批 15/15。
2. 复用池里 `interface_hydrophobicity` 41.9–44.8 的 17 条只差 0.17–3 分，补一个埋藏/边界疏水位点即可（`surface` 余量 0.38–0.39 够用）。
3. 未评完的 199 条已按目录留 `pending_candidates`，可直接续跑（命令见两份 `result.md`）：路线 B `batches/new-1.json`（40 条双分数新序列）与 `cdrrelax-manifest.json`（3 条 CDR-relax，已建但可行性未验证，如实记为未提交）。
4. 全部分数只是结构筛选依据，**不是实验结合、亲和力或功能证据**；需在匹配抗原构建体上做结合/表达/单分散性实验，并与原 36Z 对照。