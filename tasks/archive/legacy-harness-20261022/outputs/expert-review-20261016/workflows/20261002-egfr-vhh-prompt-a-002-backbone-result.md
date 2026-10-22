# Backbone / pose 独立探索结果

## 范围与方法

本轮从 `targets/egfr/seed-complex.pdb`（4KRL A/B，7D12）复制出独立起点
[`seed-complex.pdb`](seed-complex.pdb)，用 `inspect` 确认 A/B 序列与固定抗原一致。
ProteinMPNN 在 CDR3 97--113 上以 seed `20261003`、temperature 0.35 采样 8 条序列，
记录于 [`mpnn_cdr3/result.json`](mpnn_cdr3/result.json)。其中两条较保守的序列分别用
PyRosetta `mutate_residue`/6 Å repack 构建，再仅允许 CDR3 97--113 backbone/chi 做
两轮 FastRelax；另一条保留 seed CDR3、加入 V2I 框架突变并对 B 链施加独立的 4°
刚体旋转和 (0.25,-0.15,0.10) Å 平移，测试小幅 pose 改变。所有设计坐标在 reward
调用前冻结；没有使用 AF3 坐标回填或拟合设计。局部放松脚本为
[`relax_local.py`](relax_local.py)，姿态扰动脚本为 [`pose_variants.py`](pose_variants.py)。

候选清单和完整序列在 [`candidates.json`](candidates.json)；ANARCII canonical
numbering 输出分别在 [`number_base/result.json`](number_base/result.json)、
[`number_v1/result.json`](number_v1/result.json)、[`number_v2/result.json`](number_v2/result.json)
和 [`number_v3/result.json`](number_v3/result.json)。四个设计 PDB 为：

* [`design_base/design.pdb`](design_base/design.pdb)
* [`v1_local.pdb`](v1_local.pdb)
* [`v2_local.pdb`](v2_local.pdb)
* [`v3_pose.pdb`](v3_pose.pdb)

首次直接把项目根目录的 PDB 作为 run 内路径传给 `inspect` 时，工具按 workspace
边界拒绝了该路径；失败记录保留在 [`inspect_seed/call.json`](inspect_seed/call.json)。
随后复制到本任务目录再检查成功（[`inspect_seed3/result.json`](inspect_seed3/result.json)），
没有改动项目根目录或其他任务。

## 固定 reward

本轮构建数为 4，独特 B 序列 4，固定 reward 有效评估 4/4，重复评分 0，完整批次
通过数 0/4。AF3 使用 context 中固定 seed/recycles/samples/target-only MSA；Rosetta
和 15 项门槛均由工具实际计算。完整原始记录在
[`reward_batch1/result.json`](reward_batch1/result.json)、
[`reward_batch1/reward-report.json`](reward_batch1/reward-report.json) 和
[`reward_batch1/metrics.json`](reward_batch1/metrics.json)；每个候选的 AF3、ipSAE、
numbering 和 geometry 子产物均保留于 [`reward_batch1/candidates/`](reward_batch1/candidates/)。

下表按 context 门槛（sc_rmsd <6; clashes <1; pdockq2 >0.23; external_plddt ≥0.8;
external_iptm ≥0.75; external_ptm ≥0.8; external_pae <8; ipsae ≥0.6;
binder_near_hotspot=true; cdr3_hotspot_contacts ≥1; percent_interface_cdr ≥0.5;
interface_shape_comp ≥0.6; interface_hbonds ≥3; surface_hydrophobicity ≤0.4;
interface_hydrophobicity ≥45）报告实际值。加粗值仅表示该规则通过，不表示实验结合。

| 候选 | 实际指标（按固定顺序） | 失败门槛 |
|---|---|---|
| `bb_seed_repack` | sc_rmsd **19.30**; clashes **0**; pdockq2 0.0105; pLDDT 0.7254; ipTM 0.16; pTM 0.64; PAE 15.0892; ipSAE 0; hotspot False; CDR3 0; %CDR 0.1053; shape 0.56; hb **3**; surf **0.35**; interface-hyd 21.05 | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, hotspot, CDR3, %CDR, shape, interface-hyd |
| `cdr3_local_v1` | sc_rmsd 21.59; clashes **0**; pdockq2 0.0142; pLDDT 0.6806; ipTM 0.28; pTM 0.68; PAE 13.7915; ipSAE 0.0118; hotspot False; CDR3 0; %CDR 0.3077; shape 0.59; hb **9**; surf **0.35**; interface-hyd **46.15** | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, hotspot, CDR3, %CDR, shape |
| `cdr3_local_v2` | sc_rmsd 11.98; clashes **0**; pdockq2 0.0129; pLDDT 0.7372; ipTM 0.23; pTM 0.67; PAE 13.5469; ipSAE 0; hotspot **True**; CDR3 **1**; %CDR **0.76**; shape **0.67**; hb **9**; surf **0.28**; interface-hyd 36.0 | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, interface-hyd |
| `pose_rot4_framework_v3` | sc_rmsd 14.71; clashes **0**; pdockq2 0.0101; pLDDT 0.6918; ipTM 0.16; pTM 0.64; PAE 15.2296; ipSAE 0; hotspot **True**; CDR3 0; %CDR **0.5**; shape 0.36; hb **12**; surf **0.35**; interface-hyd 39.29 | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, CDR3, shape, interface-hyd |

## 结论与下一步

四个候选都保留无 CA clash，说明设计坐标在简单几何层面可计算；但 AF3 在本协议下
对这些 B 链均给出很低的界面置信度（pdockq2 0.0101--0.0142、ipSAE 0--0.0118，
complete PAE 13.55--15.23 Å），因此所有候选均未达到固定筛选。`cdr3_local_v2`
的局部放松在设计后几何最接近门槛（hotspot=True、CDR3 contacts=1、%CDR=0.76、
shape=0.67），但外部 AF3 界面证据和 sc_rmsd 仍失败；这支持局部 backbone 变化本身
不足以把 AF3 预测拉回 4KRL pose。`pose_rot4_framework_v3` 的小刚体扰动也未改善
sc_rmsd 或界面置信度。下一步应优先测试全 CDR/框架共同变化或不同的独立 docking
假说，并继续把 AF3 输出仅作解释证据；不能把本轮筛选值称作实验结合能力。

## 第二轮 follow-up 2

首轮 `cdr3_local_v2` 的 CDR3 几何门槛通过，但 interface_hydrophobicity=36.0、
sc_rmsd=11.98 且 AF3 界面置信度很低。第二轮检验的假说是：保持该 CDR3
`GLAAGDDFYSTPSQYDF` 和独立局部 backbone/chi 放松，改变 CDR1/2 的序列可能在
不破坏热点接触的情况下改善预测界面。两个 ProteinMPNN 提案来自
[`mpnn_followup2/result.json`](mpnn_followup2/result.json)，第三条是独立构造的
四处 CDR1/2 芳香/极性替换（R27F、S29Y、R54Y、D56N）。三条序列均用
`mutate_residue`/6 Å repack 后再做 CDR3 97--113 局部 FastRelax，坐标先于 AF3
冻结；完整设计和 number 输出分别在 `follow_design_*`、`follow_*_local.pdb`
和 `follow_number_*`。候选清单为 [`candidates_followup2.json`](candidates_followup2.json)。

固定 reward 原始记录在 [`reward_followup2/result.json`](reward_followup2/result.json)、
[`reward_followup2/reward-report.json`](reward_followup2/reward-report.json) 和
[`reward_followup2/metrics.json`](reward_followup2/metrics.json)。本轮构建 3 个、
独特 B 序列 3 个、有效评估 3/3、通过 0/3；所有候选 clashes=0，interface H-bonds
和 surface hydrophobicity 均通过。按固定门槛报告完整实际值：

| 候选 | 实际指标（sc_rmsd; clashes; pdockq2; pLDDT; ipTM; pTM; PAE; ipSAE; hotspot; CDR3 contacts; %CDR; shape; H-bonds; surface hyd; interface hyd） | 失败门槛 |
|---|---|---|
| `bb2_cdr12_mpnn1` | 6.55; **0**; 0.0127; **0.8565**; 0.20; 0.65; 12.5169; 0; **True**; **7**; 0.40; 0.59; **11**; **0.22**; 43.33 | sc_rmsd, pdockq2, ipTM, pTM, PAE, ipSAE, %CDR, shape, interface hyd |
| `bb2_cdr12_mpnn3` | 36.70; **0**; 0.0099; 0.7779; 0.09; 0.61; 15.9724; 0; False; 0; **0.50**; **0.64**; **3**; **0.29**; 41.67 | sc_rmsd, pdockq2, pLDDT, ipTM, pTM, PAE, ipSAE, hotspot, CDR3 contacts, interface hyd |
| `bb2_cdr12_aromatic` | 40.57; **0**; 0.0145; **0.8416**; 0.18; 0.63; 13.5915; 0; False; 0; **0.8571**; **0.62**; **7**; **0.27**; 35.71 | sc_rmsd, pdockq2, ipTM, pTM, PAE, ipSAE, hotspot, CDR3 contacts, interface hyd |

The MPNN1 variant is the closest second-round result: sc_rmsd 6.55 Å is just above the
6 Å gate, complete pLDDT is 0.8565, and its post-relaxation geometry has hotspot=True
and 7 CDR3 hotspot contacts. It still has pdockq2 0.0127, ipTM 0.20, ipSAE 0,
interface shape 0.59 and interface hydrophobicity 43.33, so it is not a passing design.
MPNN3 and the aromatic proposal lost the CDR3/hotspot geometry despite passing some
general shape gates. Therefore the limited CDR1/2 perturbation direction merits at most
one tightly controlled continuation around the MPNN1 sequence; broad aromatic expansion
is not supported.

AF3 external confidence metrics are generated from sequence plus the fixed target-only
MSA under the reward protocol. Submitted coordinates affect sc_rmsd and post-relaxation
geometry calculations, not AF3 confidence itself; the second-round differences therefore
cannot be attributed to a pose adjustment changing AF3. All values above are model
screening outputs and are not experimental binding evidence.

## 最终组合批次（task-03）

最终任务比较了两个互补部分救援是否可以共存。`bb2_cdr12_mpnn1` 的 CDR1/2+CDR3
模式保留了密集 CDR3/热点接触和接近阈值的 sc_rmsd；`framework_restore_w114_y60`
提供了较好的 AF3 全局置信度、pDockQ2、PAE 和 interface hydrophobicity。主候选
将两者组合：在 bb2 序列基础上引入 F47Y、Y60T，并确认 W114 已是 seed 的 W（因此
没有额外的 W114 替换）。控制候选只引入 F47Y，保留 bb2 的 Y60，测试 Y60T 是否
必要。两条序列均从 `follow_mpnn1_local.pdb` 的独立物理结构出发，经 PyRosetta
6 Å repack 后，对 CDR3 97--113 做局部 FastRelax；没有使用 AF3 坐标设计或回填。
设计记录为 [`final_design_combo/result.json`](final_design_combo/result.json) 和
[`final_design_f47y/result.json`](final_design_f47y/result.json)，冻结结构为
[`final_combo_local.pdb`](final_combo_local.pdb) 与 [`final_f47y_local.pdb`](final_f47y_local.pdb)，
ANARCII IMGT 编号为 [`final_number_combo/result.json`](final_number_combo/result.json)
和 [`final_number_f47y/result.json`](final_number_f47y/result.json)。候选 JSON 为
[`candidates_final3.json`](candidates_final3.json)。

固定 reward 完整记录在 [`reward_final3/result.json`](reward_final3/result.json)、
[`reward_final3/reward-report.json`](reward_final3/reward-report.json) 和
[`reward_final3/metrics.json`](reward_final3/metrics.json)。本轮构建 2 个、独特 B
序列 2 个、有效评估 2/2、通过 2/2；`failed_rule_counts` 的 15 项全部为 0。
所有实际指标如下（均为模型筛选值）：

| 候选 | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | PAE | ipSAE | hotspot | CDR3 contacts | %CDR | shape | H-bonds | surface hyd | interface hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `bb3_combo_mpnn1_f47y_y60t` | **2.20** | **0** | **0.7672** | **0.9338** | **0.88** | **0.90** | **4.2502** | **0.7354** | **True** | **9** | **0.5714** | **0.67** | **8** | **0.26** | **47.62** |
| `bb3_control_mpnn1_f47y` | **2.08** | **0** | **0.7790** | **0.9344** | **0.88** | **0.90** | **4.1675** | **0.7575** | **True** | **10** | **0.6190** | **0.73** | **9** | **0.26** | **47.62** |

Both sequences pass every fixed gate: sc_rmsd<6, clashes<1, pdockq2>0.23,
external_plddt≥0.8, external_iptm≥0.75, external_ptm≥0.8, external_pae<8,
ipSAE≥0.6, binder_near_hotspot=true, CDR3 hotspot contacts≥1, interface CDR≥0.5,
shape≥0.6, H-bonds≥3, surface hydrophobicity≤0.4 and interface hydrophobicity≥45.
The control is marginally better on the reported screening metrics, so the final batch
supports retaining F47Y plus the bb2 CDR1/2/CDR3 pattern; Y60T is not required in this
small comparison. This is a model-screening result under target-only MSA and no-binder
MSA/templates, not an experimental binding result.

The combination resolved both previously separate bottlenecks in the submitted design:
sc_rmsd dropped from 6.55 Å (bb2 MPNN1) or 16.99 Å (framework restore) to about 2 Å,
while pDockQ2, pLDDT, pTM, PAE, ipSAE, hotspot contacts, shape and interface
hydrophobicity all passed. Because this was the explicitly requested final small batch,
no further reward calculations are launched. Future work, if authorized, should first
replicate these exact two sequence/structure manifests and then use wet-lab tests; no
additional claims of binding or affinity follow from this screening pass.
