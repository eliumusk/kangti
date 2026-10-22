# Interface direction, stage 1 complete

本阶段完成了基于实验界面化学的定点 VHH 改造、结构保存和两批固定协议 reward。固定抗原 A 和连续编号按任务定义；所有设计在相应 AF3 评分前由实验种子 `workers/interface/seed-complex.pdb` 经 PyRosetta `mutate_residue`（6 Å repack，seed 20260929）独立构建，未用 AF3 坐标回填或优化。

## 结构接触与假设

`contact_analysis.py`/`contact_analysis.txt` 对种子重原子接触的诊断显示：B51/B53 直接接触 A1，B36/B49 参与 A6 邻域，B98/B106 位于 A21 邻域；B31、B95 和 B106 的原有极性网络被保留。D53N 是 A1 N 端局部电荷化学探针，A98V 是 A21 芳环下方体积/疏水包装探针；S32A（A11/A13 Leu 边缘）和 S105A（A65/A71 边缘）去除未确证为必需的羟基，作为较小回退对照。完整假设及未测提案见 `hypotheses-01.md`。

## 正式 reward 结果

协议为 `germinal-af3-cep164-ntd-target-msa-screening-20261003`，每个候选均执行了新的 AF3（target-only MSA、10 recycles、2 samples、best、single relaxation）和固定 PyRosetta 几何计算。完整 15 项机读结果：`metrics_summary.json`；原始请求/指标/报告：`reward-01/{request,metrics,reward-report,result}.json` 与 `reward-02/{request,metrics,reward-report,result}.json`。

|候选|变更|状态|sc_rmsd|pdockq2|iptm|shape|hbonds|surface hydro|interface hydro|未通过|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
|interface_D53N|D53N|fail|1.41|0.2381|0.84|0.67|16|0.38|41.38|interface_hydrophobicity|
|interface_A98V|A98V|fail|2.27|0.3678|0.85|0.64|16|0.36|38.71|interface_hydrophobicity|
|interface_D53N_A98V|D53N+A98V|fail|2.50|0.3486|0.85|0.68|16|0.37|40.00|interface_hydrophobicity|
|interface_S32A|S32A|**pass 15/15**|1.84|0.3842|0.86|0.66|14|0.38|46.88|—|
|interface_S105A|S105A|**pass 15/15**|2.17|0.2838|0.85|0.61|20|0.40|45.16|—|

所有候选的 `clashes=0`、`external_plddt` 0.8748–0.8884、`external_ptm` 0.84–0.87、`external_pae` 5.03–5.68、`ipsae` 0.7466–0.7767、`binder_near_hotspot=true`、`cdr3_hotspot_contacts=3–4`，其余门槛均通过。S32A 具有较大的 shape/hydrophobicity 余量；S105A 在 shape=0.61、surface=0.40、interface hydro=45.16% 处于边界，应作为较弱备选。

设计序列和坐标：

- `design_d53n/design.pdb`、`design_a98v/design.pdb`、`design_combo/design.pdb`
- `design_s32a/design.pdb`、`design_s105a/design.pdb`
- `candidates-01.json`、`candidates-02.json`
- 设计哈希与来源：`design_provenance-01.json`、`design_provenance-02.json`

## 直接热点诊断（额外指标）

`hotspot_diagnostics-01.txt` 和 `hotspot_diagnostics-02.txt` 报告 AF3 selected `prediction.pdb` 中 A1/A6/A21 到 B 的最小重原子距离。这是 heavy-atom 诊断，不替代正式的全原子 relaxed 扩展热点规则：

- S32A：A1 10.335 Å、A6 2.553 Å、A21 1.992 Å。
- S105A：A1 6.418 Å、A6 2.605 Å、A21 2.200 Å。
- D53N：A1 3.556 Å、A6 3.576 Å、A21 1.993 Å。
- A98V：A1 4.161 Å、A6 2.827 Å、A21 2.316 Å。
- D53N+A98V：A1 5.268 Å、A6 2.388 Å、A21 2.001 Å。

A1 直接接触在 AF3 中可因 N 端柔性丢失；正式热点判定针对 5.3 Å 扩展 patch，并不要求三个原始点逐一接触。不能从这些结构筛选值推断实验亲和力或全长 CEP164 功能。 `contacts_summary.json` 进一步记录每个 AF3 selected/relaxed 结构相对原生重原子接触的保留率（4 Å 诊断阈值；非正式指标）：核心 A23–103 接触保留率约 0.931–0.966。

## 阶段判断和后续建议

第一轮强改动（D53N、A98V 及组合）全部只失败界面疏水比例，说明去电荷或增大 A21 邻位体积没有在 AF3-relaxed 界面中稳定提高正式疏水分数。两个小体积 Ser→Ala 对照均 15/15 通过，S32A 是本阶段首选新候选；S105A 可作为较低余量的匹配备选。本方向五个已构建新候选均已完成正式评分；没有额外未测结构候选。更早考虑的 S28 芳香侧链扩展未实施，不计为候选。

初始 `inspect_seed` 因使用绝对路径失败，`inspect_seed2` 因误将项目相对路径当作 run 相对路径失败；`inspect_seed3` 使用本目录种子副本成功。另一次同名输出目录调用被工具拒绝，没有覆盖旧输出。上述调用日志保留。所有正式 design/reward 成功完成；没有未结束科学进程。

本阶段完成。
