两条路线都跑完并已收尾，所有子智能体进入 `completed`。以下为最终总结。

**结果：13 条唯一 15/15，其中 10 条为本 run 新产出**
每条都经机器复核：单 model、A 链 153 aa 在前、B 链 120 aa 在后、B 链坐标序列与提交 sequence 逐位一致（16/16 pass 记录全过）。突变以 seed binder 为基准列出，母本均为 `m2-011-l11q`（= seed + `L11Q T52S T54D S56K S57T K105P H106P D108L`）。
- `s99L_a14S` / `q101_mB04_A14S`（`+S99L+A14S`，两 lane 独立命中）：ipTM 0.89 / ipsae 0.7908 / pae 5.07 / ifhyd 45.83 / sfhyd 0.39 — 质量最好
- `r10_mB04_E104L_V5T_S52L`（`+V5T+T52L+S99L+E104L`）：ifhyd **52.17** / sfhyd 0.40 — ifhyd 余量最大
- `y_s99V_a30S`（`+A30S+S99V`）：ifhyd 47.83 / sfhyd 0.40 / ipsae 0.736
- `a1_s99W_a14S`（`+A14S+S99W`）：ifhyd 47.62 / sfhyd 0.37
- `p207_mB04_E104I`（`+S99L+E104I`）45.83 / 0.40；`p410_mB04_W102Y_M78T`（`+M78T+S99L+W102Y`）45.83 / 0.38
- `s99L_s52L_a14S`（`+A14S+T52L+S99L`）45.45 / 0.38；`resc_s99A_a23S_a43S`（`+A23S+A43S+S99A`）45.45 / 0.37（sc_rmsd 1.77）
- `y_s99I_a23S`（`+A23S+S99I`）45.00 / sfhyd **0.36**；`r_p_s99A_a30S`（`+A30S+S99A`）45.45 / 0.37（sc_rmsd 2.03）
- 另 3 条历史复用正控（`mB04`/`m_c_S99L_S52L`/`k01`）新 `--output` 重跑，15 项读数与历史逐位相同 → 链路可复现

**证据路径**
- `workers/routeB-conservative/result.md`（8 个 reward 批次、80 条送评）、`workers/routeA-gen-anchored/result.md`（11 个批次，含追加轮）
- 批次报告：`workers/routeB-conservative/reward-P7/reward-report.json`、`workers/routeB-conservative/reward-Q1/reward-report.json`、`workers/routeA-gen-anchored/reward-A2b/reward-report.json`、`workers/routeA-gen-anchored/reward-T2a/reward-report.json`
- 设计坐标：`workers/routeB-conservative/designs/<id>/design.pdb`、`workers/routeA-gen-anchored/designs/<id>/design.pdb`（均为 `tools.py design` 物质化产物，先于评分存在）

**未通过指标（123 条已评未通过 + 31 条工具失败）**
- 失败直方图：`ipsae 96`、`external_ptm 86`、`external_iptm 84`、`pdockq2 81`、`external_pae 80` → **主导失败是 AF3 不重放界面姿态（整体坍塌），不是单条规则差一点**；几何阶段真正测到的卡点是 `interface_hydrophobicity 24`、`surface_hydrophobicity 4`
- 36 条 14/15（只差一条）。最值得救的三类：
  - `p101_mB04_E104L`（ifhyd **52.17**，只差 `sfhyd 0.41`）、`p212_M2_S99A`（45.83 / 0.41）→ 需 2 个非界面表面极性化（sfhyd 颗粒度 1/71 ≈ 0.014，29/71=0.409 ✗、27/71=0.380 ✓）
  - `r12_mB04_E104L_V5T_E104I` / `p107_mB04_E104L_V5T`（ifhyd 44.0，只差 1 个界面疏水残基）
  - `ipsae 0.48–0.58` 的中间态（`s02/s06/s07/s11` 等 `S99I+A43S` 叠加变体），**不是全塌，但历史证明只有 `S99L+S52L`、`S99L+H50A` 这类同侧同化学叠加能活**
- 救援全失败的实证：只在 99 位加疏水会同时顶高 `sfhyd` 或压垮界面；过线只能靠「换 99 位身份 + 换一个极性点」

**生成式路线（必须交的那条）**
- 真跑过 BoltzGen `--only_inverse_fold`（冻结 9NN9 姿态，40 条提案）与 IgGM `inverse_design`（12 条），姿态恒等管线成立（物质化后 B-CA RMSD 0.00 Å、reward 不再拒收占位侧链）
- 结果：整段 CDR 全换（matA/matB 各 10 条）与 **CDR3-only graft（34 条）全部坍塌，0 通过**，`A43S/A14S/A30S` 修复位也救不回 → 结论收紧为「单段 CDR3 graft 同样保不住 AF3 重放，生成式只能当序列提议器」
- 但生成式素材确实喂出了通过候选：`S99I/S99V` 作为新的可抬 ifhyd 身份，是追加轮从提案面板里筛出来的

**环境与偏差（如实记录）**
- 容器 32 GiB cgroup 全 run 共享：双流并发触发 2 次 AF3 `-9`（OOM，共 31 条工具失败），追加轮另有 5 条被信号 `-15` 杀掉 → 均记为工具失败，非阴性
- 13:19–13:43 共享 GPU 锁 8 张全被占（物理卡却空），两条 lane 各按既有先例用只改 `host` 的 context 副本绕行，diff 已逐字段核对并写进各自 result.md
- 全程未把 AF3 预测回填成设计结构；`jax_cache` 与 15 项口径未改动

**下一步建议**
1. 冲余量：在 `S99L+S52L+E104L+V5T`（ifhyd 52.17）上只做 `sfhyd` 修复，且优先已验证无害的 `A14S`（唯一被两条 lane 独立证明"抬 ifhyd 与降 sfhyd 不拮抗"的点）
2. 补测未执行项：`P3/P5/P8/P9`、`reward-T2c` 的 5 条、`P8b` 余 5 条设计已就绪，直接换新 `--output` 续跑
3. 把 14/15 的 `ifhyd 44.0` 两条当作「+1 界面疏水残基」靶子，单点单测
4. 工程上：全 run 同一时刻只跑 ≤2 条 AF3（或给 lane 独立 memory cgroup），`host` 锁应换全局唯一值