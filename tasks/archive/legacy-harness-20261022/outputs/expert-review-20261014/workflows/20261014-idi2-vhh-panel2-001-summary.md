All verified and processes clean. Here is the final summary.

**本批结论（IDI2 / VHH，model 结构筛选，非实验结合证据）**
- 本次 run 共 **90 条独特候选完成 fresh AF3 + PyRosetta 评分**（本次 context 的 15 项规则）：**9 条 15/15、33 条 14/15 → 42 条 ≥14/15（47%）**。上一批单 run 最高约 65 条 ≥14/15(118 评分)，本批命中率持平、并额外留下 **约 95 条已生成未评分**候选可续跑。
- 另有 **18 条失败记录**（14 条 `AF3 failed`、4 条 `AF3 cancelled`），全部来自并发过高被 OOM：容器 cgroup 上限 32 GiB、单个 AF3 常驻 ~5 GB，`/sys/fs/cgroup/memory.events` 记 17 次 `oom_kill`，AF3 子进程 `process.json returncode=-9`。失败记录保留、不计入评分。

**工具实际尝试**
- **BoltzGen**（主力，两个 worker）：`nanobody-anything`、仅 `--steps design`、只取 `intermediate_designs/*.cif`，seed-cognate 短窗长度不变。高产窗：**CDR3 115..121**（12 评 → 6×15/15+5×14/15）、114..120、116..122、CDR3 108..114（alt-gen，18 评 11 条 ≥14）、CDR2 51..56。证据：`workers/bg-scale/result.md`、`workers/alt-gen/result.md`。
- **RFantibody**：H3 最小窗 99–105，rfdiffusion→ProteinMPNN→RF2→qvextract 得 19 条独特设计，其中 **2 条 14/15**（唯一端到端跑通的备选工具）；整段 H3 重设计与 `partial_T` 绕行均为负结论（后者退化成聚甘氨酸）。
- **BindCraft2**：两次时间盒（13/15 min）只到 trajectory 1、**0 条 accepted**（`returncode=-9` 如实记录）。
- **IgGM / mBER**：入口 `bin/python` 是指向宿主 python3.10 的悬空软链，容器内不可运行；mBER 容器 python3.12+PYTHONPATH 绕行能 import，但 10 min 时间盒内卡在 ESMFold 加载，0 设计。
- **Germinal**：20 min 时间盒后所有结果 CSV 为空，0 设计。

**未过指标**
- 决定性卡点是 **`interface_hydrophobicity ≥45`**：33 条 14/15 中 31 条仅差这一项（seed 基线本身即 14/15、差 38.89）。15/15 的 ihb 集中在 45.0–50.0，`surface_hydrophobicity` 均 0.32–0.39。少数 14/15 另有 `ipsae`/`ipTM` 边缘。
- 第二轮"界面边缘单点疏水补丁"（K117L、S119L/F）为**负结论**：破坏载荷性极性接触，ipTM 0.08–0.25、sc_rmsd 20–26 Å。

**证据路径**
- 独立复算汇总（我从原始 `metrics.json` 重算）：`workers/_main/aggregate.json`
- 主 worker：`workers/bg-scale/result.md`、`progress.md`、`candidates-all.json`、`candidate-provenance-all.json`、`designs/`、`reward-{0..9,90..95}/metrics.json`
- 备选 worker：`workers/alt-gen/result.md`、`aggregate.json`、`designs/`、`reward-s*/metrics.json`
- 环境诊断与返工反馈：`workers/bg-scale/feedback-01.md`
- 抽检 3 条 15/15 PDB 合约：单 model、A=抗原 233 aa 在前、B=binder 134 aa 在后、B 序列与候选 JSON 一致 ✅；reward provenance `prediction_executed=true`、`evaluator=germinal-af3-live` ✅；结束无孤儿进程 ✅

**历史复用标注**：`bg-scale` 导入 `runs/20261013-idi2-vhh-panel2-004` 中 94 条**从未评分**的原始 BoltzGen 设计（id 前缀 `hist-`、逐条 provenance），未复用任何旧评分。

**下一步建议**
1. 继续用 BoltzGen 短窗 **114–122（CDR3）** 放大（本批最高产），维持每 worker ≤2 条 reward 流以避开 32 GiB OOM。
2. `workers/bg-scale/batch-manifest.json` 还有约 95 条已生成未评分候选，直接复用同一 `--output` 续跑即可，成本最低。
3. 不要再做单点界面疏水补丁；提高 `interface_hydrophobicity` 应通过生成式短窗在已保姿态的窗口内获得。
4. RFantibody 只保留 H3 99–105 最小窗；IgGM/mBER 若要启用需先修 python3.12 venv。