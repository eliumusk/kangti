# Adaptyv pilot：family score vs ipSAE-only（2026-10-26）

## 设置

- 40 条设计（20 正 + 20 负，按靶点分层），4 路并行，PyRosetta 几何。
- 39 条可分析；1 条 `tnfalphanano_19838` 的 design CIF 不是两链（`expected two
  chains in design CIF`），按错误记录，未纳入。
- 标签：Adaptyv BLI/SPR binding call（`manifest.json`）。
- 分数：`lab.verify` 的 `binding_evidence`（AF3 0.50 + physical 0.35 +
  epitope 0.15，锚点见 `src/biology/reward_v5.json`）。
- 注意：pilot 的 prevalence 是 **51%**（20/39），远高于真实筛选的 ~1–20%；
  这里的 sens/spec 不能直接外推到生产。

## 结果

| 分数 | AUC | sens@FPR5% | sens@FPR10% |
|---|---:|---:|---:|
| `ipsae` 单指标 | 0.586 | 0.10 | 0.25 |
| AF3 family | 0.580 | 0.15 | 0.20 |
| `binding_evidence` | **0.618** | 0.20 | 0.20 |

- top-5 precision（binding_evidence）= **0.80**，prevalence 0.51；
  top-10 precision = 0.60。
- 分数分布：pos median 0.413，neg median 0.324；强 band（6 条）里 4 正 2 负，
  弱 band（31 条）里 15 正 16 负——**band 几乎没有分离度**。

## 逐靶点：信号是靶点特异的

| 靶点 | n | pos | median(pos) | median(neg) | 读法 |
|---|---:|---:|---:|---:|---|
| pdl1 | 12 | 6 | 0.610 | 0.387 | 方向正确 |
| idi2 | 2 | 1 | 0.932 | 0.216 | n=1，不可读 |
| rfk | 4 | 2 | 0.411 | 0.345 | 弱正 |
| hnmt | 3 | 1 | 0.358 | 0.272 | 弱正 |
| phhy | 2 | 1 | 0.394 | 0.287 | n=1 |
| mzb1 | 2 | 1 | 0.282 | 0.322 | 反向，n=1 |
| **pmvk** | 14 | 8 | **0.340** | **0.506** | **反向；拉低整体 AUC** |

top-6 里有 2 个强负例，都是 pmvk（0.906、0.768）——这不是随机噪声，是
**family score 在 pmvk 上学到了与 binding 相反的东西**。

## 结论

1. **family score 只比 ipSAE 略好（0.618 vs 0.586），且主要靠 pdl1；
   pmvk 反向。** 这不是一个可用的 binding classifier，最多是一个有靶点依赖的
   第二意见。
2. 按 review §33 的判定：**full V5.1 没有稳定跑赢 ipSAE-only，不应再堆 reward
   复杂度**；也不应把 pilot 扩到 110 条来"再试一次"——问题不是样本量，是
   target-specific 信号。
3. **V4 verdict 仍是唯一的门**；`lab verify` 保持 advisory，不改变任何判定。
4. 下一步 reward 的方向不是加指标，而是：
   - 靶点级校准（每靶 ≥10 正/10 负后才有资格）；
   - 或换一个真正独立的信号类别（序列先验/亲和力模型/湿实验），
     而不是在 AF3/Rosetta 这一族里继续加特征。

## 复现

```bash
python3 tasks/tools/adaptyv_binding_score.py \
  --geometry-root tasks/outputs/adaptyv-geometry-pilot-20261026 \
  --csv /tmp/adaptyv-pilot.csv
```

## 限制

- n=39，CI 很宽；prevalence 51% 是富集的 pilot，不是生产分布。
- 1 条 tnf 设计 CIF 结构异常；pmvk 的负例只有 6 条。
- 分数权重/锚点是先验默认值，没有在 pilot 上拟合；即便拟合，n=39 也会过拟合。
