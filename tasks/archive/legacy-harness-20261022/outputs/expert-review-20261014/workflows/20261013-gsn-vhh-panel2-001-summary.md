**本批总结（gsn / GSN D187N G2 domain + Nb11，2 个子智能体并行，17:37 UTC 收尾）**

**结果**
- 本 run 用固定 15 项结构筛选（fresh AF3 + ipSAE + Rosetta，`definition_revision=germinal-af3-live-pdl1-v1`）评分 **97 条**候选，无缺失指标；**15/15 通过 2 条、14/15 通过 7 条、13/15 通过 4 条**（形式化判定 93 条见 `workers/aggregate-15gate.tsv`，另 4 条见下方 caveat）。
- `p4-R101A`（`S53D/V56Q/R101A`，锚定 6H1F 姿态）**15/15**：sc_rmsd 2.00、ipTM 0.88、ipSAE 0.7213、pDockQ2 0.8473、PAE 3.73、clashes 0、hbonds 12、interface_hydrophobicity 46.67。证据 `workers/gen-iggm-rfab/reward-01/reward-report.json`。
- `h1d-r101a-d114e`（`S53D/V56Q/R101A/D114E`，主会话 probe）**15/15**：sc_rmsd 3.71、ipTM 0.83、ipSAE 0.6251（余量仅 0.025）、iphob 46.67、pDockQ2 0.5913。**caveat**：`workers/main-anchor/reward-h1d-01/metrics.json` 是本 run reward 的 fresh AF3 指标，但该批次被我中途停止，没有生成 `reward-report.json`，这份 15/15 是我按公开阈值对已记录原始指标的复核，不是正式判定文件。
- 7 条 14/15：`ns-cdr2b-mpnn-005/014/017/042/062`（BoltzGen 臂近 seed CDR2 变体，sc_rmsd 2.3–2.7、ipTM 0.86–0.88，**唯一未过项恒为 `interface_hydrophobicity` 37.5–40**）、`p4R101A-S29A`（iphob 50，仅挂 ipSAE 0.4205）、`hist-p4`（历史复用，同协议逐项复现）。13/15：`p4-D98A`×2、`h1c-r101g`、`hist-pc1`。

**实际尝试了什么**
- **BoltzGen 0.3.2 姿态锚定**（`workers/gen-boltzgen/result.md`）：以修复后 seed 的 Nb11 chain B 为 scaffold、只就地重设计 CDR `25..32,50..57,96..115`，2 shard × 44 = **88 条设计**（另 CDR3-only/变长变体因 GPU 争用 0 产出）；本臂共评 38 条（含 near-seed MPNN 兜底线）。BoltzGen 本征设计最好仅 8/15（sc_rmsd 30 Å）。
- **IgGM**：环境入口 `assets/envs/iggm/bin/python` 是悬空软链（指向容器外 python3.10），用 rfantibody 的同版本 python + `PYTHONPATH` + `runtime.gpu_lease` 绕过，生成 **160 条唯一 CDR 序列**（epitope 74/83/85），repack 到锚定姿态后送评，已出分 1 条 `iggm12-77` = **5/15**。
- **RFantibody** 四段链（rfdiffusion→proteinmpnn→rf2→qvextract，`-h A74,A83,A85`）跑通并产出 **24 个 PDB**；修复了 proteinmpnn 子进程 cwd 落在只读源码树的 OSError，以及候选 PDB 编号/链序 bug（曾致 reward-02 前 97 次调用秒败）。已出分 1 条 = **3/15**。
- **BindCraft2 / Germinal / mBER 本批未运行**（时间与 8 卡租约耗尽），不做任何推断。
- 主会话：修复 seed 缺失重原子（`workers/main-prep/seed-complex-repaired.pdb`，0 残基缺原子）、复现历史 p4/pc1/Nb11 锚点、并做 30 条 H1 单点/双点 probe（`workers/main-anchor/findings-anchor.md`）。

**未通过的指标与机制**
- `interface_hydrophobicity` 是 14/15 组的唯一短板；但 H1（用疏水替换抬高该比例）**被证伪**：能过 45 的替换（S30F 46.7、D112L 50.0、R52L+D114L 52.2…）全部把 ipTM 打到 0.11–0.47、sc_rmsd 打到 27–54 Å；保姿的 D98A/D112L 组合 iphob 反而降到 37.5。
- 真正卡门的是 **AF3 是否复现设计姿态**（sc_rmsd/ipTM/pTM/pAE/ipSAE/pDockQ2 一组）：天然 Nb11 晶体姿态本身只有 5/15（sc_rmsd 57.1），只有与 seed 差 2–3 个残基的序列能落回“晶体模式”；这解释了 de novo 与锚定生成设计的大范围失败。

**未完成与环境问题（如实保留）**
- 宿主 8 个 `assets/locks/gpu-GPU-node001-*.lock` 被同宿主其它并发 run 的长任务全程占用：多个 reward 调用长时间停在 `call.json.status=waiting_gpu`，最后 **52 条候选从未评分**（BoltzGen `b09` 剩 4、`b02` 16、`b03` 11、`b07` 5、`fb01` 13、batch04/06 未启动；IgGM 臂 `reward-03` 22 条未启动；我的 `h1d-r101a-t110v` 未评分），全部记为未评分、不算通过也不算失败。
- 容器 4 CPU/32 GiB 是实际瓶颈：两个 reward 进程各烧 30+ 分钟 CPU 做 Rosetta 松弛时，GPU 空闲仍排队。
- 未做实验验证；上述全部是模型结构筛选结果，**不是实验结合/功能证据**。

**下一步建议**
- 下一批直接测「近 seed CDR2 变体（`ns-cdr2b-mpnn-005/014/017/042/062`）+ R101A（+D114E）」组合——两条线各自只差 `interface_hydrophobicity`，预期能直接产出多条 15/15。
- 生成式线继续用姿态锚定，但**优先筛选与 seed 差异小的设计**；对 IgGM/RFantibody 用“距 seed 的 CDR 差异位数 + 自身置信度”做前置排序，避免把评分预算花在必然 sc_rmsd 崩塌的样本上。
- 需要扩容时先解决 GPU 租约竞争（同宿主并发 run 共享 8 把锁）与 4 CPU 限制，否则增加候选只会增加排队。