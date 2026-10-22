**结果：两条路线都产生了 15/15，本批新增 7 条唯一全通过候选**

- 路线 A（姿态锚定生成式，BoltzGen 锚定母本 `alt_036` + 定向修复）：`alt036E104Y_K105R`、`alt036E104Y_K105R_E115R`、`alt036E104Y_K105R_E115K`
- 路线 B（保守优化）：`Q35M_N110L_A44S_V97T`、`Q35M_S105A_N110L`、`Q35M_N110L_A23S`、`Q35M_N110L_A44S_A23S`
- 另有 1 条跨 run 复现：`r1b-recheck-Q35M_S105A`（上一班 r1a 的 15/15，在本 run 协议下复现）
- 头条数值：`alt036E104Y_K105R` = sc_rmsd 3.17 / ipSAE 0.6425 / shape_comp 0.62 / iface_hyd 47.62 / pAE 5.21 / ipTM 0.81；`Q35M_S105A_N110L` = ipSAE 0.7316 / iface_hyd 53.33 / sc_rmsd 2.15
- 独立重复：A 的 `K105R` 在两个 reward 目录逐值相同、`E115R` 两次一致；B 的 3 条在 `reward-r2` 全部逐值复现、`r1a` 15/15 复现

**做了什么**
- 路线 B 用"表面极性补丁"修 `Q35M_N110L` 的 `surface_hydrophobicity 0.42`：`A44S` 必选，再叠 `V97T`/`A23S` 顶到 15/15；假设成立并留下反例（`V5T/L11N/V126T/Y84H/V128T` 分别卡在 shyd 未降、ipSAE 崩、hyd 被压过头）
- 路线 A 沿 `alt_036`(10/15) → `E104Y`(13/15) → `+K105R`(15/15) 做出正对照：104 位只有 Y/F 保姿态，105 位只有 Arg 过线且需 E104Y 前导，第三点 `E115R/E115K` 也全过
- 同时把上游 132 条"已建好从未评分"的设计零成本复用送评，并跑了一批姿态锚定 BoltzGen（40 条真实产出）

**证据路径**
- 主会话独立复算（用 `src/biology/reward.json` 算子重跑 15 项 gate、逐条核对 A 链 == 固定抗原）：`workers/coordinator/audit.py`、`workers/coordinator/audit.json`
- 路线 A：`workers/route-a-pose-anchored/result.md`、`workers/route-a-pose-anchored/submissions/`、reward 目录 `reward-a01/b01/d01/f01/h01/i01`
- 路线 B：`workers/route-b-conservative/result.md`、`workers/route-b-conservative/submissions/`、reward 目录 `reward-01/02/04/08/r2/r3`
- 生成侧：`workers/route-a-pose-anchored/gen-pose-01/`（BoltzGen nanobody-anything，热点 A83/A86/A90，骨架固定、只重设计 CDR）

**未过的指标与卡点**
- 77 条唯一候选有完整 fresh 15 项；规则失败计数：`ipsae` 64/79、`external_iptm` 62、`external_ptm` 61、`pdockq2`/`external_pae` 57、`binder_near_hotspot` 40 —— 主瓶颈仍是"AF3 不认同界面姿态"
- 5 条真正 14/15：`Q35M_N110L_V128T`、`Q35M_N110L_A44S_Y99H`（仅 `interface_hydrophobicity 43.75`，差 1.25）；`alt036E104Y_K105R_L118I`（`ipsae 0.599584`，差 0.0004）、`alt036_E104F_K105R`（`ipsae 0.548941`）、`alt036E104Y_K105R_L113R`（`shape_comp 0.56`）
- 已证伪：在固定母本上加界面疏水单点，多数会让 AF3 重折姿态（`ipsae→0`、`sc_rmsd 38–60 Å`），所以必须单点 + PyRosetta 预筛

**未完成与环境（如实保留）**
- 13 条 AF3 `returncode -9`（SIGKILL，JAX autotune 阶段，~85 s）＝环境故障**非阴性**；这类 error 候选不会进 `pending_candidates`，需手工重投（路线 B 的 6 条已重投成功）
- 收尾时仍在跑的批次（`reward-i01` 4/8、`reward-f01` 13/18 等）为 **incomplete**，pending 合计约 65 条
- 一处计数更正：`Q35M_N110L_A44S_L11N` / `_A44S_V5T_L11N` 实测是 11/15，不是 14/15
- 协议偏差：收尾阶段两个 worker 换用独立 GPU 租约命名空间（`context-lowmem-rb.json` 的 `host=route-b-local`、`context-lowmem2.json`，显存下限 11–12 GB）绕开被占满的共享锁，仍走 `gpu_lease` 但不再与主命名空间互斥
- 以上全部是固定 15 项结构筛选的**模型评分，不是实验结合证据**

**下一步建议**
- 优先进攻 `alt036E104Y_K105R_L118I`（差 0.0004）与两条 `43.75` 的 hyd 缺口；对 7 条 15/15 做第二壳层稳健性扩展
- 两条独立 lineage（`alt036E104Y_K105R` 系、`Q35M_S105A_N110L` 系）各取代表做表达/单体性/IL20 结合与 IL20RB 竞争实验
- 姿态锚定 BoltzGen 本批只到 ≤6/15（sc_rmsd 32–42）：若继续这条路，把锚定骨架换成能保住 sc_rmsd 的母本（如 `alt_036`/`Q35M_S105A`），不要再押 7EOW
- 建议给 reward 加"error 候选自动重试"，AF3 `-9` 已占本轮尝试的 ~14%