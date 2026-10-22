两条路线都已跑完并收尾（原生 2 并发子智能体，无嵌套派发；均由我独立从 `metrics.json` 复算 15 项核验过）。

**做了什么**
- 路线 A `workers/route-a-anchored/`：BoltzGen `nanobody-anything` 锚定在 15/15 家族 chain B 骨架上，5 个 campaign 共 208 条 CDR 重设计（CDR2-only / CDR1+CDR2 / 全 CDR，含/不含插入），全部 cif→PDB + 链序自校验，再送 fresh `reward`。
- 路线 B `workers/route-b-conservative/`：以 r1a 的 15/15 姿态（`design-histfix.pdb`）为锚点，补评 r1a 从未评分的 paratope-preserving 设计池（历史复用），并针对 `surface_hydrophobicity` / `interface_shape_comp` 做定向突变矩阵。
- 我另做了 3 轮证据侦察与反馈文件（`feedback-01/02/03.md`），并在收尾前纠正了子智能体一份与 metrics 矛盾的结论。

**结果证据（模型结构筛选分数，非实验结合证据）**
- 完成评分 **67 条（66 唯一，1 条换目录复算得逐位相同值）**，`error 0`，**6×15/15、28×14/15、13×13/15**。
- 5 条新 15/15：
  - `main-cdr2_design-cdr2_13` — sc 3.86 / ipsae 0.696 / shape 0.64（`workers/route-a-anchored/reward/batch-02b/metrics.json`）
  - `main-cdr2_design-cdr2_15` — sc 2.45 / ipsae 0.633 / shape 0.62（同上）
  - `hf-par-mpnn-019` — shape 0.64 / surf 0.40（`workers/route-b-conservative/reward-b01/metrics.json`；r1a 设计、本 run 首次评分）
  - `hf-v19-110q`、`hf-v19-30s110q` — shape 0.60 / surf 0.36–0.38（`workers/route-b-conservative/reward-b04/metrics.json`）
- 1 条**复现对照**（不计新候选）：`hf-b046-r30r110r114s115s` 序列与锚点逐字相同，15 项与 r1a 逐位一致，证明协议确定性。

**未通过 / 卡点**
- 主瓶颈已从 `surface_hydrophobicity` 转为 **`interface_shape_comp`**：21/23 条路线 B 的 14/15 只差这一条（0.54–0.59 vs ≥0.6），锚点本身正好临界 0.60。
- 其余近通过：`surface_hydrophobicity` 0.41–0.43、`interface_hydrophobicity` 43.75–44.44。
- 可复核的负面证据：CDR1 参与界面（B27/B32），CDR1+CDR2 重设计全部崩（sc 7.8–60、ipsae 0–0.31）；全 CDR + 插入会把锚定姿态顶飞（sc 56.6–62.5、热点全丢）；BoltzGen 自产 co-fold 姿态与 AF3 姿态**非系统性**不一致，必须逐条 reward 验证；设计姿态代理预筛与官方值相关性弱。
- 机制性发现：**114 位 A↔S 是开关**，真正起作用的是 **T53K+S114A 组合**（单独搬 53 位无效）。
- **56 条 `pending` 是排队未跑，不是未过筛**；8 把 GPU 锁再次被容器外进程"占锁不用卡"。

**下一步建议**
- 续跑：路线 A `batch-04/batch-05`（CDR2 面板最高产）、路线 B `reward-b05/b06`（019 邻域饱和 + 53×115 矩阵）；命令见 `workers/route-a-anchored/result.md:119` 与 `workers/route-b-conservative/result.md:163`。
- 最短次路径：`hf-par-mpnn-035`（shape 0.60 已过、surf 0.41，保持 114=A 再压表面疏水）；`main-cdr2_design-cdr2_22`（shape 0.60 已过、ihyd 43.75）。
- 排产前先清理 stale GPU lock，否则本靶点算力上限仍受制于租约饥饿。