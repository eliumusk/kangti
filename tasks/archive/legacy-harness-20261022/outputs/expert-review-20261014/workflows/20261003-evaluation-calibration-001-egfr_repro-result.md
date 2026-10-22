# EGFR/7D12 冻结候选复现

四条历史全过候选在两个新 seed 的 best-of-two 筛选中保留 4/8 个候选×seed 事件：seed20261003 为 2/4，seed20261004 为 2/4。只有 `mpnn-018` 在两个 seed 都全过。当前联合筛选对这一历史选择集部分可重复，但不能把单次全过当作稳定筛选结果。

所有六条输入冻结不变，共6次AF3调用、2个新seed/调用、每seed2个sample＝24个新原生样本。每个样本均用原生产函数完整计算15项；主要端点为每seed按CSV完整精度排名选中的1个样本，共12次选样；未选样本完整保留。另分析12个历史样本。未生成或改动候选序列/设计结构、未加模板。

**这是按既往结果选定的开发集合，不是真盲测，也不能消除选择偏倚。** 4条全过、1条近过和7D12来自同一结构/谱系背景；8个事件不是8个独立抗体或实验重复。这些分数仅是模型结构筛选证据，不是实验结合。

## 冻结身份、序列与原始设计

|简号|原始ID|来源|原seed状态|原设计SHA256|
|---|---|---|---|---|
|E1|mpnn-018|A-run-001-roundA|pass|`3c3d5889829ed1b03f074fc548e65b80cb2f7ca22a59d3b1ae601e3e202e0dd4`|
|E2|mpnn-031|A-run-001-roundA|pass|`0fbb84880ca462bce229106db0590e9f575b2910194b5ef20e7d55f06dda4af7`|
|E3|bb3_combo_mpnn1_f47y_y60t|A-run-002-roundA|pass|`f5fd4feceb95bcc8cf4b2597ec480adc986510b0d98d923e2b1837ef2f7709a5`|
|E4|bb3_control_mpnn1_f47y|A-run-002-roundA|pass|`d977181f368949a7c66030689c220e4f705daca3147f4b52151438c077333c9b`|
|E5|seq_fw021_a100v|B-run-near-pass|fail|`b6f9f6fef4379b829f7cfc8817a64c595924437f037640bc252861274971cc5e`|
|E6|7d12_reference|reference|fail|`51c1dc4a4bd4e3938f563b6c13baa930b76f88ca67222ecfd26e6ca70ce8b030`|

完整原始路径、sequence SHA256、编号、历史15项、原排名及协议哈希见 [frozen-provenance-01/candidates.json](frozen-provenance-01/candidates.json)。原路径设计字节、历史reward内设计副本、历史metrics记载SHA256与本轮冻结副本全部一致。原构建/提交资料及时间证据见 [provenance-supplement-01/design-before-prediction.json](provenance-supplement-01/design-before-prediction.json)。

**E1 `mpnn-018`，122 aa；原结构 `/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-001/workers/task04_mpnn_sequence/design_mpnn-018/design.pdb`。**

```text
MVTLTESGGGEVKPGGSTTLSCAASGDIDRPFGYGWWRQKPGQEEEYVAGISWDGARTDVHPSFKGRASISTDRAAKTTTLTLRDLTPEDTAVYYCGAAAGEDLYSNSQYYDFWGQGTQLTV
```

**E2 `mpnn-031`，122 aa；原结构 `/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-001/workers/task04_mpnn_sequence/design_mpnn-031/design.pdb`。**

```text
MVSITESGGGSVAPGGSTTLTCTVSGDVNRPFGYSWWRQAPGKDLEFVAGISYDGSTTAVNSAFAGRFSISRNLAAKTVTLQMTNLTPADTATYYCGLSSGTNLYTTASYVDFWGSGTALTV
```

**E3 `bb3_combo_mpnn1_f47y_y60t`，122 aa；原结构 `/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/backbone/final_combo_local.pdb`。**

```text
QVKLEESGGGSVQTGGSLRLTCAASGDTNRPFGMGWFRQAPGKEREYVSGISYDGSKTGTADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGDDFYSTPSQYDFWGQGTQVTV
```

**E4 `bb3_control_mpnn1_f47y`，122 aa；原结构 `/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-a-002/workers/backbone/final_f47y_local.pdb`。**

```text
QVKLEESGGGSVQTGGSLRLTCAASGDTNRPFGMGWFRQAPGKEREYVSGISYDGSKTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCGLAAGDDFYSTPSQYDFWGQGTQVTV
```

**E5 `seq_fw021_a100v`，122 aa；原结构 `/data/fenyiliu/kangti/runs/20261002-egfr-vhh-prompt-b-001/workers/sequence/task02_refinement/seq_fw021_a100v.pdb`。**

```text
QITLTESGGGTVAPGGSITLTCTASGRTSRSYGYGWFRQAPGKEREFVAGISWRGDSTGVAAAFAGRATISLDRSANTVTLTLANLTPADTAVYYCAAAVGSAWYGTLYEYDYWGQGVEVTV
```

**E6 `7d12_reference`，122 aa；原结构 `/data/fenyiliu/kangti/targets/egfr/seed-complex.pdb`。**

```text
QVKLEESGGGSVQTGGSLRLTCAASGRTSRSYGMGWFRQAPGKEREFVSGISWRGDSTGYADSVKGRFTISRDNAKNTVDLQMNSLKPEDTAIYYCAAAAGSAWYGTLYEYDYWGQGTQVTV
```

所有设计均为A205/B122连续局部编号：A1–205对应4KRL作者307–511，B1–122，实际逐序列ANARCII IMGT编号保留在各 frozen-provenance 子目录。参考B22/B96为IMGT23/104。构建体与历史生产输入完全匹配；不是完整实验登记A214/B133（未解析VDKHHHHHH/SSALEHHHHHH尾部），也无糖基化、膜环境。实验7D12结合证据不能把所有改造赋为阳性。各候选CDR范围使用自身ANARCII结果，完整列表在geometry-01/samples.json；框架为对应非CDR CA。

## 协议与实现偏差

固定AF3 commit a66cc5226d5fbcf7b08af4495af6fd7262178e38、权重SHA256 74d0258616917cd122f5eab6d076afe4a8930e96823851e65e4f777dfb1f33ff；A target-only MSA SHA256 92c74fd61290eeb8978ef9ea92a44f0f3af8436baf61ad3a28b161f25cd983b5；无B/paired MSA、无模板；10 recycles、2 diffusion samples/seed、bucket384、triton、best、single relax、Rosetta20260929、原热点A49/A47/A44及当前15条规则均不变。

顶层当前run context是PD-L1，不能用于EGFR。实际调用使用显式派生EGFR context。原历史四来源target/reward protocol均相同，且15条规则与本run默认逐字一致；全部差异记录于 [context-audit.json](frozen-provenance-01/context-audit.json)。AF3新输入与对应历史输入除modelSeeds外完全相同，六份实际output data也核验过，见 [prediction-audit-03/audit.json](prediction-audit-03/audit.json)。

初始`reward-seeds0304`调用有两个实现偏差：两个seed合并导致从4样本选1个；派生context错误设置Rosetta20261029。原始context、调用、输出和pooled reward全部保留，**不用于主保留率**。按事前 [experiment-01.md](experiment-01.md) 修正，仅对24个已生成样本使用未改动生产confidence/ipSAE/germinal/rules函数及原Rosetta20260929重新算分，再按每seed max完整CSV排名取best-of-two；未新跑AF3。每个样本的context、源CIF/JSON SHA、调用、stderr/stdout、relaxed PDB、15项值和判定保留于 `per-sample-production-01/`。

## 每个seed的完整联合结果

|ID|历史929|20261003 best/sample；结果|20261004 best/sample；结果|
|---|---|---|---|
|E1|15/15|s1，15/15；全过|s0，15/15；全过|
|E2|15/15|s1，15/15；全过|s0，13/15；ipsae, interface_hydrophobicity|
|E3|15/15|s0，14/15；interface_hydrophobicity|s0，13/15；sc_rmsd, interface_hydrophobicity|
|E4|15/15|s1，9/15；pdockq2, external_iptm, external_ptm, ipsae, percent_interface_cdr, interface_hydrophobicity|s0，15/15；全过|
|E5|14/15|s1，14/15；interface_hydrophobicity|s0，14/15；interface_hydrophobicity|
|E6|3/15|s1，5/15；sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity|s1，6/15；sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, surface_hydrophobicity, interface_hydrophobicity|

## 全部24个新样本

下表完整保留CSV ranking_score字符串；*是每seed best-of-two。RMSD均为Å。pose为全205个target CA对齐后binder CA相对4KRL；FW为框架自身fit；CDR3用该FW变换；Fnat为42对4KRL重原子≤5 Å残基接触的恢复比例。它们不是生产all-heavy sc_rmsd的替代定义。 对E1–E5改造序列，4KRL是共同几何参考，不是这些改造候选已由实验确定的天然复合物；对应原设计的独立比较也完整保存在geometry-01/samples.json。

|ID|seed|sample|best|ranking_score 原始值|pose|FW|CDR3/FW|Fnat|binder pLDDT|
|---|---:|---:|---|---|---:|---:|---:|---:|---:|
|E1|20261003|0||0.8592058635492309|2.273|0.580|0.943|0.786|92.434|
|E1|20261003|1|*|0.8863676891468235|2.664|0.522|1.075|0.810|93.066|
|E1|20261004|0|*|0.8714730494343469|2.865|0.707|0.727|0.833|92.036|
|E1|20261004|1||0.8647614749813867|2.214|0.714|0.882|0.810|91.918|
|E2|20261003|0||0.870444619819968|3.448|1.074|0.992|0.762|92.390|
|E2|20261003|1|*|0.8738945439760909|3.506|1.065|0.967|0.810|92.701|
|E2|20261004|0|*|0.823298516370419|5.390|2.685|1.804|0.762|90.851|
|E2|20261004|1||0.8199870318857143|4.512|2.697|1.860|0.762|90.518|
|E3|20261003|0|*|0.8968454246256805|1.998|0.498|0.446|0.833|94.271|
|E3|20261003|1||0.8887235435465447|1.903|0.466|0.518|0.762|94.032|
|E3|20261004|0|*|0.8526752140641753|5.815|3.280|3.013|0.786|86.885|
|E3|20261004|1||0.8432473918671964|5.291|3.503|3.603|0.762|86.004|
|E4|20261003|0||0.6007852862339611|5.831|0.605|1.769|0.500|88.901|
|E4|20261003|1|*|0.6388606435778458|5.472|0.654|1.717|0.500|89.600|
|E4|20261004|0|*|0.8919621569257781|2.291|0.457|0.499|0.786|94.488|
|E4|20261004|1||0.880657123197805|1.102|0.463|0.599|0.738|94.030|
|E5|20261003|0||0.813479576217366|2.384|0.460|0.357|0.881|93.032|
|E5|20261003|1|*|0.8623528245141578|2.516|0.425|0.339|0.905|93.776|
|E5|20261004|0|*|0.8580749335215523|2.869|0.454|0.322|0.833|93.618|
|E5|20261004|1||0.82688723295215|2.314|0.436|0.313|0.857|93.073|
|E6|20261003|0||0.2373735263895554|21.040|8.204|14.826|0.000|52.198|
|E6|20261003|1|*|0.2859564724170205|12.738|7.886|14.062|0.024|54.083|
|E6|20261004|0||0.2560740936977879|21.330|7.965|15.484|0.000|47.546|
|E6|20261004|1|*|0.260283861049031|12.139|8.494|12.108|0.143|48.833|

六项置信值：pLDDT为整体原子均值/100；PAE为完整矩阵均值，不是interface PAE。ipSAE/pDockQ2使用固定官方脚本、PAE10/distance10、A/B Type=max行。

|ID|seed/sample|pLDDT|ipTM|pTM|PAE|ipSAE|pDockQ2|
|---|---|---:|---:|---:|---:|---:|---:|
|E1|20261003/0|0.924648|0.85|0.89|4.670417|0.673982|0.7156|
|E1|20261003/1*|0.930026|0.88|0.91|4.191409|0.752786|0.7936|
|E1|20261004/0*|0.924792|0.86|0.90|4.398729|0.728404|0.7487|
|E1|20261004/1|0.923577|0.86|0.89|4.503159|0.718049|0.7381|
|E2|20261003/0|0.924225|0.86|0.90|4.686122|0.698402|0.7254|
|E2|20261003/1*|0.925486|0.87|0.90|4.621817|0.704251|0.7417|
|E2|20261004/0*|0.914563|0.81|0.87|5.406461|0.546187|0.5519|
|E2|20261004/1|0.912164|0.81|0.87|5.533511|0.536762|0.5454|
|E3|20261003/0*|0.936658|0.89|0.91|3.928164|0.801668|0.8163|
|E3|20261003/1|0.933196|0.88|0.91|4.182112|0.775469|0.7993|
|E3|20261004/0*|0.907783|0.84|0.89|5.337032|0.680258|0.7815|
|E3|20261004/1|0.902478|0.83|0.88|5.642077|0.676872|0.7657|
|E4|20261003/0|0.895784|0.56|0.78|7.808276|0.090298|0.0693|
|E4|20261003/1*|0.899842|0.60|0.79|7.288181|0.161334|0.0934|
|E4|20261004/0*|0.936168|0.89|0.91|4.055799|0.769164|0.8140|
|E4|20261004/1|0.932430|0.88|0.90|4.258111|0.746143|0.7814|
|E5|20261003/0|0.924492|0.80|0.87|5.344011|0.552281|0.5085|
|E5|20261003/1*|0.929940|0.85|0.89|4.600745|0.684239|0.6920|
|E5|20261004/0*|0.931162|0.85|0.89|4.638226|0.662888|0.6877|
|E5|20261004/1|0.925307|0.82|0.87|5.142539|0.588054|0.5653|
|E6|20261003/0|0.733906|0.14|0.63|15.419630|0.000000|0.0101|
|E6|20261003/1*|0.741536|0.19|0.65|14.150070|0.000000|0.0111|
|E6|20261004/0|0.716104|0.15|0.64|15.253206|0.000000|0.0104|
|E6|20261004/1*|0.721060|0.17|0.64|14.959015|0.000000|0.0105|

全部九项几何值及失败状态（hot为binder_near_hotspot；C3为唯一CDR3热点接触残基数；%CDR为0–1比例；hydIF为0–100百分比）。所有新样本15项均齐全，missing=0；未列入失败清单者逐条pass。原始全精度和逐条pass/fail/missing在 [all-rule-status.tsv](summary-01/all-rule-status.tsv) 与 [all-36-samples.json](summary-01/all-36-samples.json)。

|ID|seed/sample|sc_RMSD|clash|hot|C3|%CDR|shape|HB|surfHyd|hydIF|失败规则|
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
|E1|20261003/0|2.60|0|True|7|0.7059|0.70|6|0.32|52.94|无|
|E1|20261003/1*|2.88|0|True|9|0.6818|0.75|8|0.32|50.00|无|
|E1|20261004/0*|3.11|0|True|10|0.7000|0.67|6|0.31|55.00|无|
|E1|20261004/1|2.51|0|True|10|0.6400|0.68|10|0.33|48.00|无|
|E2|20261003/0|3.58|0|True|10|0.6538|0.61|5|0.35|42.31|interface_hydrophobicity|
|E2|20261003/1*|3.64|0|True|9|0.6250|0.67|10|0.36|45.83|无|
|E2|20261004/0*|5.56|0|True|9|0.6667|0.68|7|0.32|42.86|ipsae, interface_hydrophobicity|
|E2|20261004/1|4.72|0|True|9|0.6500|0.72|5|0.33|45.00|ipsae|
|E3|20261003/0*|2.27|0|True|10|0.7273|0.74|9|0.27|40.91|interface_hydrophobicity|
|E3|20261003/1|2.19|0|True|9|0.5909|0.65|8|0.27|50.00|无|
|E3|20261004/0*|6.11|0|True|10|0.7273|0.64|9|0.26|40.91|sc_rmsd, interface_hydrophobicity|
|E3|20261004/1|5.49|0|True|9|0.6087|0.69|9|0.26|43.48|interface_hydrophobicity|
|E4|20261003/0|6.03|0|True|7|0.4194|0.57|16|0.22|45.16|sc_rmsd, pdockq2, external_iptm, external_ptm, ipsae, percent_interface_cdr, interface_shape_comp|
|E4|20261003/1*|5.67|0|True|7|0.4828|0.69|7|0.24|41.38|pdockq2, external_iptm, external_ptm, ipsae, percent_interface_cdr, interface_hydrophobicity|
|E4|20261004/0*|2.51|0|True|9|0.6250|0.60|12|0.26|45.83|无|
|E4|20261004/1|1.56|0|True|9|0.7143|0.71|10|0.26|47.62|无|
|E5|20261003/0|2.59|0|True|10|0.7143|0.66|12|0.38|42.86|ipsae, interface_hydrophobicity|
|E5|20261003/1*|2.65|0|True|8|0.6667|0.65|11|0.37|42.86|interface_hydrophobicity|
|E5|20261004/0*|3.00|0|True|9|0.6957|0.65|13|0.38|39.13|interface_hydrophobicity|
|E5|20261004/1|2.48|0|True|9|0.7143|0.70|9|0.37|42.86|ipsae, interface_hydrophobicity|
|E6|20261003/0|21.38|0|False|0|0.0435|0.54|9|0.35|21.74|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity|
|E6|20261003/1*|13.65|0|True|0|0.5652|0.59|10|0.37|39.13|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, cdr3_hotspot_contacts, interface_shape_comp, interface_hydrophobicity|
|E6|20261004/0|21.69|0|False|0|0.0526|0.55|11|0.38|21.05|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, binder_near_hotspot, cdr3_hotspot_contacts, percent_interface_cdr, interface_shape_comp, interface_hydrophobicity|
|E6|20261004/1*|12.84|0|True|4|0.6500|0.68|4|0.41|40.00|sc_rmsd, pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae, surface_hydrophobicity, interface_hydrophobicity|

## 稳定性与失败归因

输入差异：已排除本轮与历史生产构建体或提交设计不匹配；所有6个输入均合法，未发生隐式修补。完整assay构建体/标签/修饰仍非相同，故不能把此结论推广到实验亲和力。

采样：E1四个新sample均全过；E2在seed04两sample ipSAE都低于0.6，FW误差升至约2.7 Å；E4 seed03两sample ipTM仅0.56/0.60、ipSAE0.090298/0.161334，相对pose约5.5–5.8 Å，而seed04恢复高置信及全过。E3 seed04 FW3.28–3.50 Å、CDR3 3.01–3.60 Å，仍有ipTM0.83–0.84，提示高界面置信不保证内部结构完全稳定。

几何门槛：E3的两个新seed选中样本均界面疏水40.91%失败；seed04还sc_rmsd6.11 Å越过6 Å阈值。E2 seed04选中样本同时受ipSAE与界面疏水门槛影响。此类设计偏好/自洽性门槛不能解释为实验无结合。

选样：E3 seed03未选中sample1全过，最高排名sample0因界面疏水性失败，说明完整筛选状态可受best selection影响；不据此改选结果。对24样本的12个seed对，rank-best取到最小实验pose RMSD仅3/12，但多数设计两sample差距很小；rank-best对Fnat最高/并列11/12。排名、pose、接触和15项状态需要分别报告，不能将其概括为全部选样错误。

近过E5：两个seed选中样本ipSAE均已≥0.6，但界面疏水仅42.86%/39.13%，故两者均14/15；历史同一构建体/序列是ipSAE0.587981失败而界面疏水45.00%刚好过线。门槛失败类别随sample/seed变化，不能称稳定接近全过。

7D12参考：四个新sample均有严重自身折叠和摆放误差，FW7.886–8.494 Å、CDR3/FW12.108–15.484 Å、pose12.139–21.330 Å、Fnat0–0.143，ipTM0.14–0.19。这是本固定模型配置下对已知binder的结构恢复失败，不是新的实验阴性证据。

选中样本跨seed（含历史929）的target-aligned binder RMSD及界面接触Jaccard全部见 [selected-pairwise-stability.json](geometry-01/selected-pairwise-stability.json)。历史未选样本补算六项置信和几何诊断，原九项relax规则标missing；未将它们伪称完整历史15项。


两个新seed选中样本之间的稳定性如下。接触Jaccard为两预测间共同接触/并集，不是相对实验参考的Fnat。

|ID|03与04的target-aligned binder CA RMSD（Å）|接触Jaccard|
|---|---:|---:|
|E1|0.657|0.778|
|E2|3.998|0.643|
|E3|4.956|0.800|
|E4|5.173|0.240|
|E5|1.664|0.811|
|E6|15.283|0.089|

E1跨seed位置和接触最稳定；E3保持较多接触，但内部构象变化使整体CA RMSD接近5 Å，故单独接触恢复不能代表整体结构稳定。

## 数值验证与失败保留

本worker独立row-vector Kabsch采用R=U D Vᵀ、t=cy−cx@R。identity、已知任意刚体旋转/平移和36个CIF的Bio.PDB.Superimposer坐标复核全部通过，最大坐标差1.42×10⁻¹⁴ Å；36个接触集刚体变换不变。参见 [geometry-01/validation.json](geometry-01/validation.json)。其他分支早期47–57 Å等RMSD来自已撤回旋转约定错误，未用于本报告。

科学计算：6/6 AF3调用完成、24/24冻结样本15项算分完成、0缺失。实现失败与更正保留在 [failures.json](failures.json)：初版pooled/Rosetta seed偏差；输入data审计将AF3自动添加空modifications误认成不一致（command-01），继而新输出目录冲突（command-02），command-03核对空字段后成功；早期路径/命令探查和本地副本命名错误也补记。没有覆盖科学输出或旧run。早期发现/准备命令没有全部单独保存worker本地日志，相关条目明确为依据工具返回的重建记录；不能声称早期本地日志完整。

## 建议

对该历史选中集，当前筛选只能称部分重复：E1最稳定；E2/E4对seed敏感；E3主端点两seed均未保留且存在选样导致的门槛翻转。保留固定best-of-two规则并同时报告完整sample/seed分布、每项余量；不为恢复通过数追加幸运seed、改阈值、重选结构或替换原设计。下一步若开展评分改进，需在未参与选取的新谱系/来源与匹配构建体上验证；本轮不建议据这些分数宣称实验结合或跨抗原筛选精确率。

最终完整性核验见 [verification-01/verification.json](verification-01/verification.json)；worker文件SHA256快照见 [artifact-hashes.json](artifact-hashes.json)。
