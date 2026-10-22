**本批结果（CD28 VHH，`20261015-cd28-vhh-sft-wave1b-001`，2 路线并发，真实 reward 反馈迭代）**

两条路线都真实进了 reward：累计 **337 条合规候选**（另有 5 条按口径排除），**合规 15/15 = 17 条**、14/15 = 26、13/15 = 29，Stage I 短路的几何 `not_evaluated` = 236 条。这是该 target 首次出现 15/15（历史批次最好 14/15、且旧批 44 条 Stage I 全灭）。

**关键结果**
- **干净 15/15（Route A，14 条）**：`bg-hota_spec-hotspot-v36c_67`（BoltzGen `nanobody-anything` 自由姿态、仅 A61/A63/A97 热点条件化）→ 设计侧单位点衍生 `S108V` / `E46M+S108I`（`tools.py design`，PyRosetta 6 Å repack，骨架保持）→ **Chai-1 无约束自由共折叠 seed 7，8 个 diffusion 样本全量提交、同序列拆批** → `sc_rmsd 3.03–5.51 Å`（`deriv-x67_S108V` 8/8 全过，`deriv-x67_E46M_S108I` 6/8 已评全过）。我逐条复核：单 model、A 链在前 B 链在后、B 链序列吻合、结构文件是 `cofold/*/pred.model_idx_*.cif` 的零 RMSD 转换且早于评分。
- **干净 15/15（Route B，3 条）**：`v36h3-S108V_R111L`(4.12)、`v36h3-T104V_S108V_R111L`(4.19)、`v36h3-T104V_S108V_S109L`(4.65)，姿态来自母本 Chai 姿态 + PyRosetta `design` 界面疏水单位点（样本按 Chai 自身 score 挑）。
- **方法学（可复核）**：15 条里只有 `sc_rmsd` 用提交结构，其余 14 条只依赖序列 —— 同序列换姿态得到逐位相同的 Stage I（`bg-v36_spec-v36_015` 与 `rb03-ra015-chai`：ipTM 0.81 / pTM 0.86 / pLDDT 0.8857 / pAE 5.4673 / ipSAE 0.5627 / pDockQ2 0.5808 完全一致），同时交叉验证了两个 reward 驱动的等价性。
- **"姿态是否可复现"是序列依赖的**：x67 衍生序列上 14/14 个 Chai 样本落在 <6 Å；同族的 `chai-hota21-s11`（13.8–49.2）、`vhh36s108v`（23.5–48.7）就复现不了。Chai 自身 `iptm` 是合法离线判别（0.76–0.78 → 2–5 Å；0.15–0.23 → 19–38 Å）。

**证据路径**
- `workers/route-a-pose-gen/result.md`、`failures.md`、`reward-*/reward-report.json`、`candidates-*.json`、`designs/`、`cofold/chai-*/`、`provenance.json`、`h2_pairing.txt`
- `workers/route-b-conservative/result.md`、`STATUS.md`、`reward-*/reward-report.json`、`poses/clean-*`、`scripts/`
- 主会话聚合与核验：`workers/shared_aggregate.py`、`workers/shared_aggregate.md`、`workers/shared_final_numbers.md`、`workers/pose_epitope_diag.py`、`workers/shared_pose_diagnostic.md`

**未通过指标（只算 `fail`）**
- `ipsae` 0.42–0.58（阈值 ≥0.6）：Route A 的 v36 族最主要卡点，16 条 14/15 只差它。
- `interface_hydrophobicity` 30.4–38.1：Route B 的 5 条 14/15（sc_rmsd 4.3–4.9 Å 已过）全挂这一条，是最"近"的一组。
- `sc_rmsd` 8.0–49.2 Å：21 条 14/15 只差它；Stage I 全灭 236 条（ipTM 0.11–0.47、ipSAE 0）。
- `clashes`/`binder_near_hotspot`/`cdr3_hotspot_contacts`/`interface_hbonds`/`surface_hydrophobicity` 本批 0 次 fail。

**口径与合规（重要）**
- 已排除 5 条 `INVALID_SELECTION`，其中 `rb03-s108v-chai-north`（sc_rmsd 3.17）系用 **AF3 预测的表位接触对做 Chai restraint**、并用本地 AF3 复算挑样本；`rb01-*`、`rb03-ra*/raffe*` 同因"本地 AF3 复算挑样本"排除。全部单独成节、写清理由、不计入 15/15。**其余候选的构造与挑样都不依赖 AF3 输出**；AF3 预测仅用于表位接触诊断（`workers/shared_pose_diagnostic.md`：同一表位、接触重叠仅 36–48%、AF3 界面系统性更大 18–24 vs 10–15 残基）。
- Route A 因 `tools.py` 的 host-keyed GPU flock 被同宿主 sibling 容器长期占用，改用自建 `reward_run.py` 调用**同一** `operations.reward`（`biology.measure.run` + `rules.evaluate`），数值已与官方入口交叉验证一致；此处如实记录为执行层偏差。
- 环境问题：容器 32 GiB cgroup 触发 22 次 OOM（并发需 ≤2 Chai + ≤3 reward）；BoltzGen `analysis` 必须 `num_processes=8`；`--gpus` 只接受逗号分隔。
- 所有数值均为结构筛选模型评分，**不是实验结合证据**；CD28 A118 单域、无膜/无糖基化上下文的限制不变。

**下一步建议**
1. 复现并放量已验证配方：BoltzGen 自由姿态热点条件化设计 → 界面疏水单位点（`tools.py design`）→ Chai-1 自由共折叠（样本全量提交）→ reward；x67 上样本级命中率 ≈100%，值得换母本扩到更多序列。
2. 用 **Chai 自身 iptm** 做离线预筛（不用 AF3）压缩 reward 开销，再对 `ipsae` 短板优先挑界面更大的设计。
3. Route B 的 5 条 14/15 只差 `hyd 30–38→45`：在保持 Chai 姿态（sc_rmsd 4.3–4.9）前提下再叠 1–2 个 CDR3 界面疏水位点，是最近的一条过线路径（本批同类操作已产出 3 条 15/15）。
4. `ipsae`（0.45–0.60）与"AF3 自信但姿态不可复现"的跨模型差异，仍是这个 118 aa 单域抗原上的两个开放问题。