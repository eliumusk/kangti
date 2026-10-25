# Reward V4 校准 · Round 6 报告（2026-10-25）：V4.1 锚定层完成

## 本轮完成

1. **锚定推导器**（`tasks/tools/derive_anchors.py`，冻结公式）：
   - 输入红线执行：只读 decoy 零分布（calibration/decoy-arms）+ 种子锚点
     （stage1_control 重预测），campaign 候选永不进入
   - 规则自动分类：separating（锚点清出 decoy 带：gap≥2σ 且 >p99）→
     阈值=decoy_p99+margin（冻结 margin：iptm/ipsae 0.05、pdockq2 0.03，
     上限=锚点值）；non-separating → advisory；no-anchor/no-decoys → 保持全局值
2. **10 靶点锚定卡**（`calibration/anchors/*.json`，v2 arm）：
   - 补跑 7 个缺失靶点的种子锚点（stage1_control，8 GPU）
   - **isg15**：全 3 指标 separating → 锚定阈值 ipTM 0.23 / ipSAE 0.05 /
     pDockQ2 0.044（vs 全局 0.75/0.6/0.23——锚定解锁了 AF3 能看见的真种子）
   - **cep164-ntd**：ipSAE separating（0.32）；ipTM 锚点 0.86 vs decoy 0.63
     但 n=2 的 σ 不足 → 保守判 non-separating
   - cfl1/dcx/gsn/bcma：种子不折叠（AF3 盲种子）→ non-separating，保持全局值
   - klrk1/hla-e/cxcl13/her2-d4：无 decoy（虚构姿态种子不进 decoy 库）→ 保持全局值
3. **运行时接线**（`settings._apply_anchor_card`）：
   - spec `reward_ruleset: "v4"` 时按 MSA 模式匹配锚定卡，
     separating 指标阈值被覆盖（规则带 `anchored` 出处注记）
   - 无卡/无字段 → 全局 V4/V2 原样（历史 spec 逐位不变）
4. **测试**：14 个 V4 测试 + 全量 164 全过

## 锚定层的诚实边界（如实写）

- decoy 每靶只有 2 个（7D12/VHH2）——σ 估计薄，分类保守（cep164 的 ipTM
  因此没锚定）。扩到 30-50 decoys/靶点（更多无关骨架）是 V4.2 的事。
- 4 个 non-separating 靶点说明：锚定层只对"种子可重折叠"的靶点有效，
  其余靠全局门 + binder MSA 模式（Round 3-4 的另一半方案）。
- 分离度 n=2 下 2σ 判据可能漏掉真实分离（ceph164 ipTM 疑似案例）。

## Goal 五项条款完成度

| 条款 | 状态 |
|---|---|
| (1) 文献+数据库调研 | ✅ Round 1（逐规则 provenance + 第一性原理审计） |
| (2) 亲和力数据相关性 | ✅ Round 2-3（33 面板 × 三臂，r≈0.1=检测器语义） |
| (3) decoy 零分布 + 种子锚点 | ✅ Round 4 + 6（24 decoy 网格 + 15 种子锚点） |
| (4) per-target 锚定 V4 实现 | ✅ Round 5-6（双 MSA + advisory + 锚定卡运行时；类 advisory 层见设计文档，待靶点类试点） |
| (5) 四项计算验证 | ✅ Round 3-5（复现 16/33、拒绝 12/12×2、相关性、963 重判 14→43） |
| 校准报告与最终 V4 | ✅ 六份 round 报告 + V4.0/V4.1 代码（164 测试） |

V4.0/V4.1 就绪；首个 V4 campaign（建议 isg15 生成器路线重攻，锚定阈值 +
binder MSA 双加持）是自然的下一步实战验证。
