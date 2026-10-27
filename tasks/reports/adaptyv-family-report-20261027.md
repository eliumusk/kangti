# Adaptyv 目标内排序（Phase 1：7 个有正例靶点）

预注册判据：stable = pooled mean ≥0.65 且 CI 下限 >0.55 且 ≥6/8 靶点方向 >0.5；reversed = pooled ≤0.5 或 ≥5/8 靶点 <0.5；其余为 ambiguous。

## 逐靶点

| 靶点 | pos | neg | family | AUC(pos vs neg) | mean pos pct | top-3 precision | 方向 |
|---|---:|---:|---|---:|---:|---:|---|
| `hnmt` | 1 | 13 | af3 | 0.462 | 0.462 | 0.00 | negative |
| `hnmt` | 1 | 13 | physical | 0.769 | 0.769 | 0.00 | positive |
| `hnmt` | 1 | 13 | epitope | 0.385 | 0.385 | 0.00 | negative |
| `idi2` | 1 | 13 | af3 | 1.000 | 1.000 | 0.33 | positive |
| `idi2` | 1 | 13 | physical | 1.000 | 1.000 | 0.33 | positive |
| `idi2` | 1 | 13 | epitope | 1.000 | 1.000 | 0.33 | positive |
| `mzb1` | 1 | 14 | af3 | 0.143 | 0.143 | 0.00 | negative |
| `mzb1` | 1 | 14 | physical | 0.393 | 0.393 | 0.00 | negative |
| `mzb1` | 1 | 14 | epitope | 0.679 | 0.679 | 0.00 | positive |
| `pdl1` | 6 | 9 | af3 | 0.870 | 0.870 | 1.00 | positive |
| `pdl1` | 6 | 9 | physical | 0.481 | 0.481 | 0.33 | negative |
| `pdl1` | 6 | 9 | epitope | 0.611 | 0.611 | 0.33 | positive |
| `phhy` | 1 | 4 | af3 | 0.000 | 0.000 | 0.00 | negative |
| `phhy` | 1 | 4 | physical | 0.250 | 0.250 | 0.00 | negative |
| `phhy` | 1 | 4 | epitope | 0.875 | 0.875 | 0.33 | positive |
| `pmvk` | 8 | 6 | af3 | 0.333 | 0.333 | 0.33 | negative |
| `pmvk` | 8 | 6 | physical | 0.510 | 0.510 | 0.67 | positive |
| `pmvk` | 8 | 6 | epitope | 0.354 | 0.354 | 0.67 | negative |
| `rfk` | 2 | 12 | af3 | 0.708 | 0.708 | 0.33 | positive |
| `rfk` | 2 | 12 | physical | 0.729 | 0.729 | 0.33 | positive |
| `rfk` | 2 | 12 | epitope | 0.375 | 0.375 | 0.00 | negative |

## 8 靶点 sign consistency / pooled

| family | positives | pooled mean pos pct | 95% CI | positives >0.5 | sign p | targets >0.5 | verdict |
|---|---:|---:|---|---:|---:|---:|---|
| af3 | 20 | 0.545 | [0.391, 0.708] | 10/20 | 1.000 | 3/7 | **ambiguous** |
| physical | 20 | 0.542 | [0.419, 0.674] | 9/20 | 0.824 | 4/7 | **ambiguous** |
| epitope | 20 | 0.509 | [0.374, 0.650] | 11/20 | 0.824 | 4/7 | **ambiguous** |

## 单特征（same within-target percentile）

| feature | pooled mean pos pct | n |
|---|---:|---:|
| `ipsae` | 0.591 | 20 |
| `external_iptm` | 0.603 | 20 |
| `pdockq2` | 0.536 | 20 |
| `external_pae` | 0.559 | 20 |
| `interface_shape_comp` | 0.566 | 20 |
| `interface_hbonds` | 0.536 | 20 |
| `percent_interface_cdr` | 0.506 | 20 |
| `cdr3_hotspot_contacts` | 0.513 | 20 |
| `binder_near_hotspot` | 0.473 | 20 |

---

## Phase 1 数据口径与决策（2026-10-27）

**数据**：Adaptyv 制备面板 110 条（20 正 / 86 负 / 4 unknown）；几何成功 **95 条**，
其中 **91 条有 true/false 标签**：20 正 / 71 负；**7 个靶点有正例**
（pdl1、pmvk、rfk、hnmt、idi2、mzb1、phhy）。
14 条 TNFa 设计的 CIF 不是两链（`expected two chains in design CIF`），几何失败；
TNFa 本身 **0 个正例**，所以不影响排序分析，只损失一组负对照。

**结果**（预注册判据）：

| family | pooled mean pos pct | 95% CI | positives >0.5 | targets >0.5 | verdict |
|---|---:|---|---:|---:|---|
| af3 | 0.545 | [0.391, 0.708] | 10/20 | 3/7 | ambiguous |
| physical | 0.542 | [0.419, 0.674] | 9/20 | 4/7 | ambiguous |
| epitope | 0.509 | [0.374, 0.650] | 11/20 | 4/7 | ambiguous |

**没有一个 family 达到 stable；也没有出现“大量方向反转”**（pooled 都在 0.51–0.55，
不是 ≤0.5；正方向靶点 3–4/7，不是 ≥5/7 反向）。

**关键补充：信号被 pdl1 主导。** 用逐靶点 AUC × 正例数做 leave-one-target-out：

- AF3：全量 0.545；**去掉 pdl1 后 0.406**（反向）。pdl1 的 6 个正例贡献了
  5.22/10.9 的秩和。
- physical：全量 0.542；去掉 pdl1 后 **0.568**（略升，最稳）。
- epitope：全量 0.509；去掉 pdl1 后 0.466（略降）。

也就是说：**AF3 的“信号”主要来自 pdl1 一个靶点**；physical 在 pdl1 之外略稳，
但 pooled 仍只有 0.57，CI 跨 0.5。逐靶点的反转很具体：
pmvk AF3 0.333、epitope 0.354；mzb1 AF3 0.143；phhy AF3 0.000；rfk epitope 0.375。

**决策（按用户预注册 gate）**：ambiguous → **补 IL-7RA / Insulin / PDGFR**，
不进入“把它变成 reward”的阶段；也不触发“停止 universal binding reward”的
reversed 分支。补 3 个靶点后正例从 20 → 约 37，才有资格谈“大多数靶点”。
