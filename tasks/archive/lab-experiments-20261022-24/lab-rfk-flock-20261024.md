# rfk 5+1 Flock：germinal 首战 + finisher 收割（2026-10-24）

**设计**：6 agent（5 互斥探索轴 + 1 补完者），rfk，2h 各自看门狗，共享 8 GPU。
5 < 8：**零 GPU 争用中止**（对比 il12b 10 站的 44 个中止评估）。
germinal 首次参战（a2 迭代设计轴）。

## 结果

| agent | eval | pass | fresh | eff_cdr3 | one-shot | stage1 | GPU-h |
|---|---:|---:|---:|---:|---:|---:|---:|
| a1 框架修复 | 97 | 0 | 0 | — | — | 1.0% | 0.90 |
| a2 germinal 迭代 | 20 | 0 | 0 | — | — | 0.0% | 0.25 |
| a3 姿态枚举 | 129 | 1 | 1 | 1.00 | 0% | 3.1% | 1.36 |
| a4 生成器骨架 | 50 | 0 | 0 | — | — | 0.0% | 0.64 |
| a5 CDR3 高温 | 86 | 2 | 2 | 1.36 | 50% | 3.5% | 1.08 |
| fin 补完者 | 65 | 2 | 2 | 1.13 | 0% | 15.4% | 1.24 |
| **合计** | **447** | **5** | **5** | | | | **5.47** |

**对照 20261022 单 agent 基线**（旧界面，66 eval / 3 pass / max parent 66.7%）：
6 agent 拿到 **+67% pass**（3→5），**零谱系共享**，且 finisher 的 2 个 pass 直接来自
收割 a3/a5 的近失——三段接力（a3 姿态发现 → a5 双突变上位 → fin 定点修复）再次成立。

## 关键发现

1. **a5 的双突变上位效应（epistasis）**：I101P 单独全 Stage-I 过但 sc_rmsd 6.65（几何差），
   P103A 单独仍 Stage-I 失败，**组合才 15/15**——两个残基必须同时改。这解释了为什么
   rfk 的 motif"强约束"：序列空间的有效通道极窄，单点优化走不通。
2. **fin 的主动纠错**：A74S 被标注为"非新增糖基化位点"（N73-S74-K75 不匹配 N-X-[ST]
   模体），并做了消融验证（A74S→G collapse 到 Stage-I，是承重界面残基）——
   agent 对先验教训做独立复核而非盲从。
3. **a2 germinal 首战**：20 评估全 Stage-I（0 pass），但 `--trajectories 8` 在 2h 看门狗
   内只完成了约 1/3 预算（每轨迹 ~6 分钟 × germinal 自带过滤拒绝率高）。产出 0 但
   管道干净跑完，工具面验证通过。
4. **5+1 GPU 经济**：6 agent 共 5.47 GPU-h，零争用中止。10 agent 的争用问题
   在 5+1 下自然消失——**5+1 是 8 卡的正确集群尺寸**（用户的直觉完全正确）。
5. **rfk 本质**：唯一姿态簇（5 pass 全在 cluster 1），CDR3 距离仅 2——
   "单 motif 窄通道"靶点的典型画像。agent 一致建议下一步换 backbone/pose
   而非继续抛光同 CDR3 家族。

## 与基线对比（rfk 全历史）

| | 20261022 单 agent | 20261024 5+1 flock |
|---|---:|---:|
| evaluated | 66 | 447 |
| pass | 4（含 1 seed） | 5 |
| fresh pass | 3 | 5 |
| 最大 parent 占比 | 66.7% | 单簇（但 3 站独立发现） |
| GPU-h | ~1 | 5.47 |

## 复现

```bash
for a in a1 a2 a3 a4 a5 fin; do
  PYTHONPATH=src python3 -m lab --root runs/20261024-rfk-flock-$a audit --history-root runs
done
PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/flock_trajectory_analysis.py \
  --root runs/20261024-rfk-flock-a1 --root runs/20261024-rfk-flock-a2 \
  --root runs/20261024-rfk-flock-a3 --root runs/20261024-rfk-flock-a4 \
  --root runs/20261024-rfk-flock-a5 --root runs/20261024-rfk-flock-fin
```
