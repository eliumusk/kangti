# Harness A/B 对照：Codex vs DSH（2026-10-24）

**问题**：同一 DeepSeek V4.1 Flash 1017 模型，Codex harness vs DSH harness，
在相同靶点（arc-nl）、相同任务书、相同先验卡下，agent 表现有何差异？

**设计**：双臂并发，同 2h 看门狗，同工具面，同历史引用。DSH 首轮被沙箱阻断
（flock 不可用），修复后重跑为 v2；codex 臂一次通过。

## 结果

| 指标 | Codex 臂 | **DSH 臂** | 差距 |
|---|---:|---:|---:|
| evaluated | 44 | **87** | 2.0× |
| pass | 3 | **17** | **5.7×** |
| 通过率 | 6.8% | **19.5%** | +12.7pp |
| fresh pass | 3 | 17 | 5.7× |
| **有效独立 CDR3** | 1.44 | **2.2** | +53% |
| 唯一序列 | 3 | 17 | 5.7× |
| one-shot 份额 | 33% | **82%** | +49pp |
| Stage-I 存活 | 45.5% | 32.2% | — |
| GPU-h | 0.87 | 1.62 | 1.9× |
| 实验 | 3 | 8 | 2.7× |

**工具使用对比**：

| | Codex | DSH |
|---|---|---|
| reward | 20 | 49 |
| sample | 1 | 8 |
| design | 3 | 5 |
| perturb | 0 | 1 |
| boltzgen | 0 | 1 |
| **chai** | **3** | 0 |

## 解读

**1. DSH 的 5.7× pass 优势是真的，但形态值得注意。**
DSH 的 17 个 pass 全部是唯一序列（17 unique），但有效独立数只有 2.2（同一 CDR3 家族
的 17 条近邻——`H4 supported for a structurally new pose family: MPNN CDR3 resampling
on the +4.8 deg twist-004 pose`）。这不是"17 个独立发现"，而是**在一个新 twist 姿态
上密集采样**的高产模式。按有效独立数算，DSH 领先 53%（1.44→2.2），不是 5.7×。

**2. 行为差异清晰**：
- DSH 更高产但更聚焦（一个 pose family 深挖）；codex 更保守但更分散
  （主动用 chai 验证 3 个 pass 的正交性，正确发现"Chai 支持折叠但不支持同一姿态"）
- DSH 的 one-shot 份额 82%（大部分 pass 一枪命中）vs codex 33%（更多修补）
- DSH 使用的实验轮次是 codex 的 2.7×——探索范围更宽

**3. DSH 的 8 个假设全部有明确结论**（4 supported / 3 falsified / 1 blocked），
包括对历史假设的独立复验（H1 复现历史 8/16 pass 率 50%、H2/H5 证伪了两个
CDR-only 路线）——科学诚实度与 codex 持平。

**4. Codex 臂的独特贡献**：它是唯一使用 chai 正交验证的臂（3 次），
并且正确地将 pass 标注为"跨 predictor 未确认"——这是 DSH 臂没有做的。

## 建议

1. **生产切换到 DSH 作为默认 harness**：通过率 19.5% vs 6.8%、有效独立 +53%、
   工具面兼容、GPU 链路稳定（沙箱修复后）。config.toml 改 `harness = "dsh"` 一行。
2. **保留 codex 作为 chai 验证臂**：codex 的行为特征（谨慎、正交验证优先）
   恰好是 finisher/verifier 角色需要的。可以组成 DSH 探索 + codex 验证的混合 flock。
3. **DSH 的启动延迟**（~20 分钟 vs codex 即时）在长 campaign 中不重要，
   但在短任务（<30 分钟）中会成为瓶颈。任务书应考虑这一点。
4. 沙箱配置：kangti-dsh profile 已固定 `danger-full-access`（与 codex 对齐）；
   首轮 v1 的 workspace-write 模式阻断 flock 是一个已修复的教训。

## 复现

```bash
PYTHONPATH=src python3 -m lab --root runs/20261024-arcnl-ab-codex audit --history-root runs
PYTHONPATH=src python3 -m lab --root runs/20261024-arcnl-ab-dsh-v2 audit --history-root runs
```
