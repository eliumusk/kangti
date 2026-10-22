两条路线都已跑完并收尾（两个子会话均已终止，无残留进程）。独立复核后的最终结果：

**做了什么**
- 双路线并行、都送进 `reward`，评分全是本次 run 的真实口径（`src/biology/reward.json` 15 条；`measure.py` 两段漏斗：Stage I 6 项全过才跑 Stage G 9 项，未过时后者记 `not_evaluated` 而非 fail）。
- 路线 A（姿态锚定生成式，`workers/route-a-anchored-gen/`）：`generate.py --tool rfantibody` 在 `targets/rfk/seed-complex.pdb` 上做 RFdiffusion partial_T=5（`-l H1:7,H2:6,H3:8-16 -h T67,T78,T107`）→ ProteinMPNN → 128 条锚定设计（B 链 CA 相对 seed 0.65–1.04 Å）；随后只用 `tools.py design` 在母本姿态上做远端表面极性化，共 18 个 reward 批、162 条实测。
- 路线 B（保守优化，`workers/route-b-conservative/`）：以兄弟 run 的 14/15 母本 `19d0-T28S`/`m46a-015`/`081` 为起点，用 PyRosetta mutate+repack 做"远端表面层疏水→极性、多点同时改"，6 个 reward 批、82 条实测。
- 主会话独立复核：`workers/orchestration/aggregate.py` → `aggregate.json`（按序列去重、逐条重算 15 条规则）。

**结果（我复核后的数字）**
- 244 条实测 / 222 条唯一序列；**15/15 = 84 条唯一序列（路线 A 57、路线 B 27）**，其中 `b1-19d0-M3a` 与兄弟 run 历史 15/15 `t28s-M3a` 序列相同（作为复现对照），故本 run 新建 **83 条**。
- 路线 A 有 **22 条落在自己生成的 g05d0 骨架上**（该家族命中 22/38 ≈58%；该 lane 其它 MPNN 骨架 0/44）。
- **14/15 = 4 条**：`ctl-raw-d0` surf 0.44、`nk-M3` surf 0.41（均 ≤0.40）、`g05d1-s` iface_hyd 42.86、`b1-19d0-E` iface_hyd 40.91（均 ≥45）。
- 58/84 条有舒适余量（`ipsae ≥0.62`、`surf ≤0.38`、`iface_hyd ≥48`）；最强几条：`b6-T28S-b` ipsae 0.764、`b5-N102K-d` 0.738、`g05d0-f4` 0.724。

**机理与未解决问题**
- 关键机理：母本自身姿态上把远端表面层（距链 A >5–8 Å）疏水残基极性化，2–4 点同时改可压 `surface_hydrophobicity` 到 ≤0.40 且常同时抬 Stage I；单点算术上过不去；但改哪个点不可加和（同位换不同氨基酸可从 15/15 翻到 0/6）。
- 本靶点 AF3 只吃序列（binder MSA=none）：`sc_rmsd`/`ipsae` 是序列性质，故"复现种子姿态"不可靠地跨骨架迁移。
- 46a/081 母本上 21 条设计返回塌缩模型（ipsae 0、plddt 0.55–0.79）→ 已用 `diag-*` 对照确认为**序列/scaffold 性质**，非基础设施问题，未计为阴性。
- 环境问题：`ANARCII` 编号子进程 120 s 超时导致 10+ 条 `Sequence numbering failed`（换新 `--output` 重投后约 4 成成条、其余真阴）；一个子会话曾因 API 层错误中断，已用 `task-02.md` 换新会话接管完成。

**证据路径**
- `workers/orchestration/{aggregate.py,aggregate.json}`
- `workers/route-a-anchored-gen/{result.md,scorecard.json,report-table.md,progress.md}` + `reward-p1..p18/`
- `workers/route-b-conservative/{result.md,scorecard.json,result-tables.md,progress.md}` + `reward-01..06/` + `diag-*/`
- 任务文件：`workers/route-a-anchored-gen/task-01.md`、`workers/route-b-conservative/{task-01.md,task-02.md}`

**下一步建议**
- 交付时优先选余量大的：`b6-T28S-b`、`b5-N102K-d`、`b6-N102K-a`、`g05d0-f4/f1`。
- 继续在 g05d0 骨架上做表面集合重采样（命中率 ~58%，远高于换骨架）；`ipsae` 只能实测，不能靠本地估计。
- 若再上 BoltzGen，必须强制骨架+热点约束并预留 ≥30 条实测配额（de novo 全链历史 0/49 过 `sc_rmsd`）。
- 所有分数都是结构筛选依据，`seed` 的 SPR（8.65/9.01 nM）是对 campaign 靶蛋白、不是这个晶体构象的实验结合证据。