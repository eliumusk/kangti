两条路线均已跑完，无残留进程；全部评分为全新 AF3 推理 + PyRosetta 几何。

**结论**
- 本批共 **225 条候选完成 fresh reward，64 条 15/15 全通过（28.4%）**，另有 59 条 14/15。对照 panel2 的 6/115、seed 邻近的 6/40，产出显著提高。
- **路线 A（生成式·姿态锚定）** `workers/boltzgen-anchor/`：BoltzGen `nanobody-anything`，scaffold = seed 36Z B 链、设计区全 CDR `26-32,50-56,95-106`、热点 `1,6,21`，保持 117 aa。生成 180 条 → 已评 93 条得 10× 15/15；再对 14/15 父母的**设计骨架**做界面 CDR 保守疏水化 + 定点 repack（77 条突变体）得 **27× 15/15**。合计 **37/170**。
- **路线 B（保守优化）** `workers/seed-conservative/`：36Z 骨架 + ProteinMPNN 采样 269 条唯一序列，PyRosetta `mutate+6 Å repack` 建独立设计结构，按"界面朝向 CDR 疏水含量"排序后送评 → 已评 55 条中 **27× 15/15（49%）**。
- 代表 15/15（全部指标见各 `reward-*/metrics.json`）：`w13_an2_design_06`（ipTM 0.87/ipSAE 0.785/sc 2.07）、`an2_design_12`（0.87/0.771/1.42）、`seedadj_t010_mpnn-057`（0.87/0.783/2.05）、`seedadj_t012_mpnn-048`（0.87/0.761/1.70）。

**未通过指标（59 条 14/15 的分解）**
- `interface_hydrophobicity` 34 条（多在 43.3–44.8，阈值 ≥45）；`surface_hydrophobicity` 23 条（多为 **0.41**，阈值 ≤0.40）；`ipsae` 1 条（0.590）；`interface_shape_comp` 1 条。
- 新发现的边界：疏水化攻克 `interface_hydrophobicity` 后会**外溢**到 `surface_hydrophobicity`（0.41–0.44），成为本批头号剩余卡点；已用"desurface + 疏水化"串联突变体跑出通过项。

**失败与环境记录（如实）**
- 主要瓶颈是 GPU 竞争而非候选量：本机 `assets/locks/gpu-GPU-node006-2404-*.lock` 被其他容器长期占用、20 GB 空闲阈值常不满足，多数时间只有 ≤2 张卡可用；因此路线 A 仍有 81 条原始设计 pending，路线 B 有 85 条 r 分片 + 54 条定向库 pending。
- 路线 A 有 6 条候选 AF3/几何报错（空 metrics，未判通过）；BoltzGen `design/structure_groups` 块必须放在 scaffold 实体文件里（放错会静默产出全 cognate 序列，浪费一波）；reward 并发 8 触发 OOM，≤6 更稳。
- 模型评分均为结构筛选依据，**不是实验结合/亲和力证据**；未用 AF3 输出回填设计。

**证据路径**
- `workers/boltzgen-anchor/result.md`、`final-summary.json`；配置/脚本 `design.yaml`、`scaffold-seed.yaml`、`run_design.py`、`build_candidates.py`、`hydrophobize.py`、`context-anchor.json`；生成 `e1/…e5/`（180 designs），reward `reward-a0..a7`、`reward-m0..m8`。
- `workers/seed-conservative/result.md`、`final-summary.json`；采样 `sample-*/sequences.json`，设计 `designsA/`（269 PDB），reward `reward-r0..r6`、`reward-t0`，脚本 `scripts/`。

**下一步建议**
1. 先续跑 `workers/seed-conservative/reward-t0`（`candidates-t0.json`，54 条定向库：界面疏水化 + 表面亲水化），最可能把 14/15 顶过线。
2. 用各自已有的 `candidates` 文件 + 同一个 `--output` 续跑 pending（路线 A `batch-a*.json`/`batch-mut*.json`，路线 B `candidates-r0..r3.json`），并发保持 ≤6。
3. 把排序改成双分数（界面疏水 vs 非界面表面 CDR 疏水）同时压住两条疏水边界；对 `surface_hydrophobicity=0.41` 的 14/15 做 CDR 局部 relax 验证能否降到 ≤0.40 而不动 `sc_rmsd`。