# 校准证据：pristine seed 与同表位 decoy（2026-10-18）

## 结论（先看这里）

1. **Stage I 当前不是结合分类器，而是“AF3 高置信姿态”过滤器。**
   62 个未改动的真实 cognate seed 只有 5 个通过 Stage I；124 个同靶点、同表位、
   无关 VHH 支架 decoy 有 0 个通过。特异度接近 100%，灵敏度 8%。
2. **在 seed 与 decoy 之间，Stage I 连续指标几乎没有区分力。**
   ipSAE / ipTM / pTM / pAE / pLDDT / pDockQ2 的 AUC 全部在 0.35–0.55 之间。
   这不是阈值偏松或偏紧，而是指标排序本身不携带“真结合 vs 同表位无关支架”的信息。
3. **继续调 Stage I 阈值没有出路。** 把阈值放松到能救回真实 seed，会同时放进
   大量 decoy；收紧则只会进一步漏掉真阳性。必须先改测量协议。
4. **binder MSA 是目前唯一被证明能大幅改变结果的可控变量。**
   同一 seed、同一 AF3 设置，只给 binder 加 UniRef MSA：
   `arc-nl` ipSAE 0.013→0.809，`cdk7` 0.0→0.823，`cd9-ec2` 0.0→0.639，
   `cep164-ntd` 0.0→0.786。  
   但 binder MSA 不是万能：`bcma`、`cd38`、`cd8a` 等仍为 0.0，说明还依赖
   靶点/表位/序列本身的可预测性。

## 数据与口径

- 正对照：`targets/*/seed-complex.pdb` 中未改动的实验 cognate 复合物，共 62 个；
  每个跑一次完整 V2 reward（fresh AF3 + PyRosetta）。
- 负对照：对同一 62 个靶点，各生成 2 个“同靶点、同表位、无关 VHH 支架”
  复合物（`7D12`、`VHH2`），共 124 个；只做刚性摆放，不是实验证实的非结合体，
  标签为 `computational_negative_same_epitope_unrelated_scaffold`。
- 输出：
  - `runs/archive/studies/stage1-control-full-20261018/`
  - `runs/archive/studies/stage1-decoy-control-20261018/`
- “Stage I”指 6 条 AF3/ipSAE 规则：`pdockq2`、`external_plddt`、
  `external_iptm`、`external_ptm`、`external_pae`、`ipsae`。

## 结果

| 对照 | n | Stage I 通过 | 完整 V2 通过 | Stage I 失败主因 |
|---|---:|---:|---:|---|
| pristine seed | 62 | 5 (8.1%) | 2 (3.2%) | ipSAE 57、ipTM 56、pDockQ2 56、pTM 55、pAE 55 |
| 同表位 decoy | 124 | 0 | 0 | ipSAE 122、ipTM 122、pAE 122、pTM 121、pDockQ2 119 |

Stage I 连续指标区分度（seed=正，decoy=负）：

| metric | AUC | 方向 |
|---|---:|---|
| `ipsae` | 0.541 | 越高越好 |
| `external_iptm` | 0.542 | 越高越好 |
| `external_ptm` | 0.510 | 越高越好 |
| `external_pae` | 0.453 | 越低越好 |
| `external_plddt` | 0.354 | 越高越好 |
| `pdockq2` | 0.472 | 越高越好 |

AUC 0.5 意味着与随机排序无异。decoy 被拒不是因为“界面指标差”，而是因为
AF3 对无关支架的复合物普遍给出低置信度；真实 seed 也普遍低置信度。两者
在当前协议下不可分。

## 规则级假阴性

Stage I 通过、但被几何规则单独拒掉的真实 seed：

| seed | 唯一失败规则 | 指标 |
|---|---|---|
| `idi2` | `interface_hydrophobicity` | 38.89 < 45 |
| `isg15` | `interface_hydrophobicity` | 26.09 < 45 |
| `gp6` | `sc_rmsd` | 6.0 Å 边界 |

这三个是“规则含义”问题的直接证据：真实实验复合物不应因为一个与结合
无关的界面疏水比例而整体判负。

## binder MSA A/B（12–16 个真实 seed）

只改 binder 链的 MSA，其他 AF3 参数不变：

| seed | ipSAE | ipTM | 判定 | 失败规则 |
|---|---:|---:|---|---|
| `arc-nl` | 0.809 | 0.91 | pass | — |
| `cdk7` | 0.823 | 0.91 | pass | — |
| `cd9-ec2` | 0.639 | 0.85 | pass | — |
| `cep164-ntd` | 0.786 | 0.87 | pass | — |
| `4-1bb` | 0.718 | 0.83 | fail | `external_ptm`, `external_pae` |
| `cd40` | 0.713 | 0.86 | fail | `external_ptm` |
| `bcma` | 0.020 | 0.35 | fail | Stage I |
| `c1qb` | 0.000 | 0.14 | fail | Stage I |
| `cd38` | 0.000 | 0.19 | fail | Stage I |
| `cd8a` | 0.000 | 0.15 | fail | Stage I |
| `cd1d` | 0.015 | 0.45 | fail | Stage I |
| `cavin1` | 0.014 | 0.28 | fail | Stage I |
| `cdkn2a` | 0.000 | 0.13 | fail | Stage I |
| `cfl1` | 0.000 | 0.12 | fail | Stage I |
| `cfp` | 0.000 | 0.18 | fail | Stage I |

`4-1bb` 与 `cd40` 的界面已经很好（ipSAE 0.71+、ipTM 0.83+），失败来自
全局 `pTM`/`pAE` 门槛，而不是界面本身。这支持把全局置信度降级、把
界面指标（ipSAE/ipTM/pDockQ2）作为主门。

## 解释边界

- 同表位 decoy 是计算负对照，不是实验证实的非结合体；它证明的是
  “当前指标不能区分这两类计算输入”，不是“这些支架一定不结合”。
- pristine seed 是实验复合物，但 AF3 从序列重新预测时不一定能复现该姿态；
  seed 失败说明协议漏真阳性，不说明实验复合物不真实。
- 以上结论只覆盖 Stage I；几何规则另有 `seed-geometry-control-20261018`。
- 下一步必须用 Adaptyv 的湿实验 bind/no-bind 标签做候选级校准，而不是继续
  用 pristine seed 当阳性尺子。
