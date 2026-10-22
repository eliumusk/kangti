# Reference calibration and conservative neighborhood probes — round 1

未修改 36Z 晶体参考通过固定 15/15 规则。另正式测试 4 条独立新单点序列，2 条全通过；其余未过筛不等于实验结合阴性。本路线还本地构建了与 hotspot 路线重合的 S51T，但没有重复正式评分，该本地结构单列为未测。

所有结果限定于固定 CEP164 103 aa N-terminal-domain A、固定热点 1/21/6 和给定 36Z 邻域。模型筛选不是结合实验；不能推断全长、细胞或 TTBK2 招募功能。

## Work and provenance

1. 读取任务、worker prompt、context 与 inspect/number/design/reward help；复制未修改完整重原子晶体为 seed-reference.pdb，保存来源及 SHA256。inspect 确认固定 A 与117-aa B；ANARCII 2.0.8/IMGT给出的CDR定义与context一致。
2. 对参考完成一次全新正式reward。晶体、原始AF3与relaxed结构分别进行只读接触/氢键/CA对齐诊断。没有重复参考reward。
3. 原始晶体 B32 Ser 与 A11/A13 Leu 接触、没有已分配的跨链羟基氢键；测试S32T保留OH增加甲基，S32A侧链删除，S32H拆分通过的MPNN多点背景。B55 Val位于A1–A5接触区，测试V55I保守体积增加。
4. 五个本地变体均由独立原晶体输入经 PyRosetta mutate_residue/6Å侧链重排构建；四个非重复序列提交正式reward。原始设计在各自reward开始前存在，从未用AF3输出回填或优化提交坐标。

来源/时间/哈希：reference-provenance.json、probe-provenance-01.json、probe-provenance-02.json。provenance-audit.json 核对全部原始设计哈希与正式评分副本相同、设计时间先于评分、编号保持固定定义。构建文件及方法：candidates.json/tsv 与各 design-*/result.json。正式调用目录：reward-reference-01、reward-probes-01、reward-probes-02。无工具失败、无环境修补、无依赖安装；本地诊断均明确不是正式reward。

## Observed formal results

| Candidate | Kind | Status | Failed rules | Original design | Formal report |
|---|---|---|---|---|---|
| reference_36z_crystal | reference | measured_pass | — | workers/reference/seed-reference.pdb | workers/reference/reward-reference-01/reward-report.json |
| ref_S32T | new | measured_fail | interface_hydrophobicity | workers/reference/design-ref_S32T-01/design.pdb | workers/reference/reward-probes-01/reward-report.json |
| ref_S51T | new | untested | — | workers/reference/design-ref_S51T-01/design.pdb | not submitted here |
| ref_V55I | new | measured_fail | interface_hydrophobicity | workers/reference/design-ref_V55I-01/design.pdb | workers/reference/reward-probes-01/reward-report.json |
| ref_S32A | new | measured_pass | — | workers/reference/design-ref_S32A-01/design.pdb | workers/reference/reward-probes-02/reward-report.json |
| ref_S32H | new | measured_pass | — | workers/reference/design-ref_S32H-01/design.pdb | workers/reference/reward-probes-02/reward-report.json |

All measured values below are actual formal metrics (raw precision from metrics.json). Threshold decisions are in reward-report.json.

| Metric | reference_36z_crystal | ref_S32T | ref_V55I | ref_S32A | ref_S32H |
|---|---:|---:|---:|---:|---:|
| sc_rmsd | 2.26 | 1.52 | 2.5 | 1.84 | 2.04 |
| clashes | 0 | 0 | 0 | 0 | 0 |
| pdockq2 | 0.4035 | 0.3418 | 0.2998 | 0.3842 | 0.5882 |
| external_plddt | 0.8819014526438117 | 0.8858540650406505 | 0.8738992450638793 | 0.8803089534883722 | 0.9032634782608696 |
| external_iptm | 0.86 | 0.85 | 0.84 | 0.86 | 0.88 |
| external_ptm | 0.87 | 0.86 | 0.85 | 0.86 | 0.88 |
| external_pae | 5.202669421487603 | 5.2323739669421485 | 5.707355371900826 | 5.368768595041322 | 4.381654958677686 |
| ipsae | 0.77019 | 0.763001 | 0.735987 | 0.776683 | 0.793934 |
| binder_near_hotspot | True | True | True | True | True |
| cdr3_hotspot_contacts | 4 | 4 | 4 | 3 | 4 |
| percent_interface_cdr | 0.6363636363636364 | 0.7 | 0.6896551724137931 | 0.625 | 0.65625 |
| interface_shape_comp | 0.63 | 0.7 | 0.65 | 0.66 | 0.64 |
| interface_hbonds | 15.0 | 16.0 | 15.0 | 14.0 | 13.0 |
| surface_hydrophobicity | 0.36 | 0.38 | 0.36 | 0.38 | 0.36 |
| interface_hydrophobicity | 45.45 | 43.33 | 41.38 | 46.88 | 46.88 |

## Mechanistic interpretation

The baseline supports recovery of a recognizable cognate complex under this fixed protocol: official all-heavy sc_rmsd 2.26 Å, ipTM 0.86, ipSAE 0.77019. The nearest reference gates are shape 0.63 (minimum0.60) and interface hydrophobicity45.45% (minimum45%). This is a calibration result, not a new candidate.

S32T and V55I each failed only the hydrophobic-residue fraction. S32T retained shape0.70, 16 H-bonds, ipTM0.85 and sc_rmsd1.52; V55I retained shape0.65, 15 H-bonds, ipTM0.84 and sc_rmsd2.50. Neither substitution changes its own binary hydrophobic class, so these gate failures arise from altered interface membership: reference15/33, S32T13/30, V55I12/29. Both lose Y58/A59 contacts and gain S27; V55I additionally loses F30. This is not evidence that the new sequences cannot bind.

Exact residue-identity versus membership arithmetic for all probes is saved in interface-composition-decomposition.json. Local design energies were recorded only as diagnostics and not used as binding measurements.

S32A and S32H each pass15/15. S32A has ipTM0.86, sc_rmsd1.84, shape0.66, 14 H-bonds and interface composition15/32=46.88%. Its direct Ser→Ala identity change contributes+3.125 percentage points; altered membership contributes−1.7045 points relative to the reference. Thus a single local deletion is compatible with the fixed modeled complex, but the pass is partly linked to the binary residue-count definition.

S32H has ipTM0.88, ipSAE0.793934, pDockQ2 0.5882, sc_rmsd2.04, shape0.64, 13 H-bonds, surface hydrophobicity0.36 and interface15/32=46.88%. His is not hydrophobic in this fixed interface classification, so its+1.4205-percentage-point ratio shift comes entirely from membership: relative to reference, T56/K63 leave and S27 enters. S32H is independently tolerated on the reference background. Because the unchanged reference also passes, this does not identify S32H as necessary for, or the cause of, MPNN-014 passage, nor show improved experimental affinity. Shape 0.64 remains relatively close to its cutoff.

Fixed upstream hotspot_residues uses all PDB atoms at4Å, including H in relaxed structures. Crystal and raw AF3 inputs have no H; cross-stage percentage changes therefore mix coordinate changes with atom-set changes. All formal reference/variant structures use the same H-containing relaxed definition. Heavy-only values in interface-boundary-analysis.json are diagnostic and never substitute for formal scores. Reference Y58 enters the count through its backbone O near A9 H (3.336Å), so the residue-identity ratio is not a hydrophobic buried-area measurement.

Crystal and relaxed AF3 do not retain every same local H-bond: the reference N31 network rearranges; A6→B49 crystal assignments are replaced by other partners after relaxation. Formal hotspot-region gates do not establish individual A1/A6/A21 contacts or exact H-bond retention. See diagnostic-crystal.json, diagnostic-reference-prediction.json, diagnostic-reference-relaxed.json and feedback-geometry-02.md / feedback-atomset-04.md.

## Limits and next informative comparison

No replicate-seed or experimental uncertainty has been measured. Subsequent work should compare both already-generated diffusion samples and direct hotspot contacts for S32H/S32A and the passing CDR1 multi-mutation background, keeping the original pre-score designs. Do not repeatedly add similar mutations merely to cross a single residue-count boundary. Experimental comparison should include cognate36Z and a selected ratio-only failure such as S32T to distinguish predictive screening passage from measured binding; all such measurements remain future work.

Machine-readable full ledger: candidates.json and candidates.tsv. S51T external same-sequence report is linked separately to workers/hotspot/reward_s51t_01/reward-report.json; it is not credited as a measurement of the locally unsubmitted structure.
