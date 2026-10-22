# route-b-conservative — lane B 结果（接替 worker, task-02）

> 本 lane 的收尾报告。前一个子会话因 API 层错误中断，未写 `result.md`；磁盘产物完好。
> 本文件由接替会话 **核实**（重读全部 `reward-0*/metrics.json` + `reward-report.json`，独立重算）后重写，
> 所有数字以 `scorecard.json`（本会话重建，见 `scripts/build_scorecard.py`）为准。

## 0. 顶部速览

- **15/15 = 28 条记录 / 27 条唯一序列**（同一序列不同批只算一条）。
  其中 `b1-19d0-M3a` 是历史 15/15（兄弟 run `t28s-M3a`）的逐位复现对照 → **本 run 新建、独立的 15/15 突变集 = 26 条**。
- **15/15 id 列表（28）**：
  `b1-19d0-M3a`, `b1-19d0-B`, `b1-19d0-C`, `b2-N102K-D`, `b2-19d0-L`, `b2-19d0-M`,
  `b3-T28S-b`, `b3-T28S-d`, `b3-N102K-a`, `b3-N102K-b`, `b3-N102K-c`,
  `b4-T28S-b`, `b4-T28S-c`, `b4-T28S-d`, `b4-N102K-a`, `b4-N102K-d`,
  `b5-N102K-a`, `b5-N102K-c`, `b5-N102K-d`, `b5-N102K-e`, `b5-N102K-f`, `b5-T28S-a`,
  `b6-T28S-a`, `b6-T28S-b`, `b6-T28S-c`, `b6-T28S-d`, `b6-N102K-a`, `b6-N102K-c`
  （`b5-T28S-a` 与 `b3-T28S-d` 同序列 → 唯一序列 27）。
- **14/15 = 2 条**：`b1-19d0-E`（唯一 fail `interface_hydrophobicity 40.91`）、
  `b2-N102K-A`（唯一 fail `surface_hydrophobicity 0.41`）。
- **异常结论（必读）**：`m46a-015` / `bg8z8v_..._081` 上做的设计**全部**返回塌缩 AF3 预测
  （plddt 0.56–0.63、ipsae 0.0）；`diag-*` 对照证明这是**序列性质（scaffold/突变集）导致的预测退化**，
  **不是基础设施或输入问题**。见 §5。
- 规模：**提交 66 条，实测 59 条**；`status = {pass 28, fail 31, incomplete 7}`；Stage I 6/6 通过 30 条。
- 证据：`scorecard.json`、`result-tables.md`、`progress.md`、`reward-0*/{metrics,reward-report}.json`、`scripts/*`。
- 模型评分只是结构筛选依据，非实验结合证据；缺失/失败/未过筛如实保留（§5、§6）。

## 1. 评分口径（自己读代码确认，非转述）

`$ROOT/src/biology/reward.json`（15 条硬 AND）+ `$ROOT/src/biology/measure.py` = **两段漏斗**。

- **Stage I（6 项，numbering + fresh AF3 + ipSAE）**：`external_plddt ≥0.8`、`external_iptm ≥0.75`、
  `external_ptm ≥0.8`、`external_pae <8`、`pdockq2 >0.23`、`ipsae ≥0.6`。
- **Stage G（9 项，PyRosetta relax + InterfaceAnalyzer + LayerSelector）**：`sc_rmsd <6`、`clashes <1`、
  `binder_near_hotspot true`、`cdr3_hotspot_contacts ≥1`、`percent_interface_cdr ≥0.5`、
  `interface_shape_comp ≥0.6`、`interface_hbonds ≥3`、`surface_hydrophobicity ≤0.40`、`interface_hydrophobicity ≥45`。
- **Stage I 未全过时，Stage G 九项记 `short_circuited=stage_i` = `not_evaluated`，不是 fail**（`rules.evaluate`）。
  59 条实测中 **29 条短路**，其 9 项几何从未计算，**一律按 not_evaluated 汇报，不计为阴性**。
- 判定用 `rules.passes` 的取整口径（`rounding_decimals`）；本会话独立重算的结论与工具的
  `reward-report.json` **完全一致**（66 条记录 0 分歧）。

## 2. 做了什么（本会话）

1. **核实与汇总（必做）**：扫 `reward-01..06` 全部 `metrics.json`，逐条按 15 条规则重算
   pass / `failed_rules` / 具体数值，按序列去重，重建 `scorecard.json`；与兄弟 run 序列语料交叉标注历史/新建。
2. **异常核实（必做）**：读 `diag-*` 对照 + 全部塌缩条目的真实指标，给出结论（§5）。
3. **加量（可选）**：在 `m19d0-T28S` / `m19d0-N102K` 上再枚举新突变集 `reward-06`（10 条，本会话新建，§2.1）。
4. 写 `result.md`。

批次（母本姿态不变：`tools.py design --source <mother.pdb>` → PyRosetta mutate+repack → 自检
单 model / A 链 == target A / B 链 == 目标序列 → `tools.py reward`）：

| --output | 候选 | 母本 | 实测 |
|---|---|---|---|
| `reward-01` | 13 | 19d0-T28S / 46a-015 / 081 | 12（1 条 numbering 超时） |
| `reward-02` | 13 | 19d0-T28S / 19d0-N102K / 46a / 081 | 10（3 条 numbering 超时） |
| `reward-03` | 10 | 19d0-T28S / 19d0-N102K / 46a | 10 |
| `reward-04` | 10 | 19d0-T28S / 19d0-N102K | 9（1 条 numbering 超时） |
| `reward-05` | 10 | 19d0-T28S / 19d0-N102K | 9（1 条 numbering 超时） |
| `reward-06` | 10 | 19d0-T28S / 19d0-N102K | 9（1 条 numbering 超时） |

设计意图逐批在 `spec-01..06.json` / `batch-01..06.json`；reward 切片 `slice-01..06.json`。

### 2.1 reward-06（加量批，本会话新建）
新突变集，含 **3 个此前未用过**的远端表面疏水点 `Y79S`(distA 15.1 Å) / `L47S`(11.6 Å) / `V5S`(13.1 Å)。
**新 15/15 = 6**：`b6-T28S-a/b/c/d` 与 `b6-N102K-a/c`。
**新位置结论**：`Y79S` **可耐受**（`b6-T28S-b` surf 0.36/iface 54.17/ipsae 0.764；`b6-N102K-c` 0.35/50.0/0.700）；
`L47S`(`b6-T28S-e`)、`V5S`(`b6-N102K-e`) 与 `P41S` 组合(`b6-N102K-b`) 导致**塌缩**（ipsae 0）——见 §5.4。


共 27 条唯一序列（去重后；`b5-T28S-a` 与 `b3-T28S-d` 同序列）。

| id | mother | mutations | sc | clash | pdq2 | plddt | iptm | ptm | pae | ipsae | hot | cdr3 | cdr% | shape | hb | surf | iface |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `b1-19d0-B` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S | 2.33 | 0 | 0.3753 | 0.872 | 0.79 | 0.8 | 6.54 | 0.6286 | T | 11 | 0.9545 | 0.71 | 10 | 0.37 | 54.55 |
| `b1-19d0-C` | 19d0-T28S | L11S,G15S,G42S,G65S,L117S | 2.07 | 0 | 0.3295 | 0.8719 | 0.8 | 0.8 | 6.465 | 0.6375 | T | 11 | 1 | 0.69 | 12 | 0.37 | 50 |
| `b1-19d0-M3a` | 19d0-T28S | G10S,L11S,G15S | 1.76 | 0 | 0.3759 | 0.8732 | 0.8 | 0.81 | 6.219 | 0.6455 | T | 11 | 0.9 | 0.69 | 12 | 0.39 | 50 |
| `b2-19d0-L` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,L117S | 1.79 | 0 | 0.3738 | 0.8713 | 0.8 | 0.81 | 6.381 | 0.6508 | T | 10 | 0.913 | 0.69 | 11 | 0.36 | 47.83 |
| `b2-19d0-M` | 19d0-T28S | G10S,L11S,G15S,G44S,V92S,L117S | 1.66 | 0 | 0.3563 | 0.8718 | 0.8 | 0.81 | 6.273 | 0.6439 | T | 10 | 0.9 | 0.68 | 11 | 0.36 | 50 |
| `b2-N102K-D` | 19d0-N102K | G10S,L11S,G42S,P87S,L117S | 2.37 | 0 | 0.3691 | 0.8659 | 0.79 | 0.8 | 6.668 | 0.6253 | T | 10 | 0.9545 | 0.72 | 8 | 0.37 | 54.55 |
| `b3-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S | 2.75 | 0 | 0.4656 | 0.8756 | 0.82 | 0.83 | 6.014 | 0.6959 | T | 11 | 0.9565 | 0.71 | 11 | 0.36 | 52.17 |
| `b3-N102K-b` | 19d0-N102K | L11S,G15S,G42S,G44S,G65S,P87S | 2.34 | 0 | 0.4174 | 0.8708 | 0.8 | 0.8 | 6.51 | 0.626 | T | 10 | 0.9545 | 0.73 | 11 | 0.36 | 54.55 |
| `b3-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G65S,P87S | 2.36 | 0 | 0.504 | 0.8817 | 0.83 | 0.83 | 5.838 | 0.7224 | T | 10 | 0.9545 | 0.69 | 9 | 0.36 | 54.55 |
| `b3-T28S-b` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,P87S | 1.64 | 0 | 0.339 | 0.8682 | 0.79 | 0.81 | 6.503 | 0.6309 | T | 11 | 0.875 | 0.64 | 10 | 0.36 | 50 |
| `b3-T28S-d` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S,P87S | 1.72 | 0 | 0.3371 | 0.8742 | 0.8 | 0.81 | 6.327 | 0.642 | T | 11 | 0.9545 | 0.7 | 12 | 0.33 | 54.55 |
| `b4-N102K-a` | 19d0-N102K | G10S,L11S,G15S,P41S,G44S,G65S | 3.3 | 0 | 0.5138 | 0.8777 | 0.83 | 0.83 | 5.879 | 0.7124 | T | 11 | 0.9091 | 0.72 | 10 | 0.35 | 54.55 |
| `b4-N102K-d` | 19d0-N102K | L11S,G15S,G44S,G65S,P87S | 2.81 | 0 | 0.4738 | 0.8772 | 0.82 | 0.83 | 5.956 | 0.694 | T | 10 | 0.9545 | 0.72 | 11 | 0.37 | 54.55 |
| `b4-T28S-b` | 19d0-T28S | G10S,L11S,G15S,A40S,G44S,G65S | 1.98 | 0 | 0.3252 | 0.871 | 0.79 | 0.8 | 6.561 | 0.6054 | T | 11 | 1 | 0.72 | 13 | 0.36 | 47.37 |
| `b4-T28S-c` | 19d0-T28S | G10S,L11S,G42S,G44S,G65S,L117S | 2.32 | 0 | 0.3395 | 0.8706 | 0.79 | 0.8 | 6.567 | 0.6359 | T | 11 | 0.9565 | 0.68 | 12 | 0.36 | 47.83 |
| `b4-T28S-d` | 19d0-T28S | L11S,G15S,G42S,G65S,P87S,L117S | 1.81 | 0 | 0.3471 | 0.8722 | 0.8 | 0.8 | 6.475 | 0.6344 | T | 10 | 1 | 0.67 | 10 | 0.36 | 50 |
| `b5-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,P87S | 2.86 | 0 | 0.4576 | 0.8764 | 0.82 | 0.82 | 6.074 | 0.6928 | T | 11 | 0.95 | 0.68 | 8 | 0.35 | 50 |
| `b5-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,L117S | 2.41 | 0 | 0.3986 | 0.8696 | 0.81 | 0.82 | 6.385 | 0.666 | T | 11 | 0.95 | 0.67 | 10 | 0.35 | 55 |
| `b5-N102K-d` | 19d0-N102K | L11S,G15S,G42S,G44S,G65S,P87S,L117S | 2.62 | 0 | 0.5199 | 0.8826 | 0.84 | 0.84 | 5.698 | 0.7377 | T | 11 | 1 | 0.67 | 11 | 0.34 | 47.37 |
| `b5-N102K-e` | 19d0-N102K | G10S,L11S,G15S,P41S,G42S,G44S,G65S | 2.44 | 0 | 0.4111 | 0.8708 | 0.8 | 0.81 | 6.439 | 0.6513 | T | 10 | 0.9167 | 0.74 | 11 | 0.33 | 54.17 |
| `b5-N102K-f` | 19d0-N102K | G10S,L11S,G15S,A23S,G44S,G65S | 2.38 | 0 | 0.3885 | 0.8686 | 0.8 | 0.81 | 6.586 | 0.6378 | T | 10 | 1 | 0.65 | 11 | 0.35 | 47.37 |
| `b6-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,P87S,L117S | 2.86 | 0 | 0.5004 | 0.8794 | 0.84 | 0.84 | 5.73 | 0.7333 | T | 11 | 0.9091 | 0.71 | 10 | 0.34 | 54.55 |
| `b6-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G65S,Y79S | 2.59 | 0 | 0.4766 | 0.8744 | 0.83 | 0.83 | 6.087 | 0.7001 | T | 11 | 1 | 0.64 | 10 | 0.35 | 50 |
| `b6-T28S-a` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,P87S,L117S | 2.24 | 0 | 0.3263 | 0.8668 | 0.79 | 0.8 | 6.725 | 0.6332 | T | 11 | 0.9565 | 0.65 | 10 | 0.33 | 52.17 |
| `b6-T28S-b` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,Y79S | 2.55 | 0 | 0.6385 | 0.9011 | 0.85 | 0.86 | 4.765 | 0.7644 | T | 10 | 0.9167 | 0.64 | 7 | 0.36 | 54.17 |
| `b6-T28S-c` | 19d0-T28S | G10S,L11S,G15S,G65S,P87S,L117S | 1.65 | 0 | 0.324 | 0.8684 | 0.79 | 0.8 | 6.575 | 0.6184 | T | 11 | 0.9091 | 0.63 | 9 | 0.35 | 50 |
| `b6-T28S-d` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S,P87S,L117S | 1.55 | 0 | 0.3559 | 0.8725 | 0.8 | 0.81 | 6.321 | 0.656 | T | 10 | 0.9091 | 0.7 | 11 | 0.32 | 54.55 |

阈值：`sc<6`, `clash<1`, `pdq2>0.23`, `plddt>=0.8`, `iptm>=0.75`, `ptm>=0.8`, `pae<8`, `ipsae>=0.6`, `hottrue`, `cdr3>=1`, `cdr%>=0.5`, `shape>=0.6`, `hb>=3`, `surf<=0.40`, `iface>=45`


### 15/15 的完整 28 条记录（含跨批复现）

| id | mother | mutations | sc | clash | pdq2 | plddt | iptm | ptm | pae | ipsae | hot | cdr3 | cdr% | shape | hb | surf | iface |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `b1-19d0-M3a` | 19d0-T28S | G10S,L11S,G15S | 1.76 | 0 | 0.3759 | 0.8732 | 0.8 | 0.81 | 6.219 | 0.6455 | T | 11 | 0.9 | 0.69 | 12 | 0.39 | 50 |
| `b1-19d0-B` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S | 2.33 | 0 | 0.3753 | 0.872 | 0.79 | 0.8 | 6.54 | 0.6286 | T | 11 | 0.9545 | 0.71 | 10 | 0.37 | 54.55 |
| `b1-19d0-C` | 19d0-T28S | L11S,G15S,G42S,G65S,L117S | 2.07 | 0 | 0.3295 | 0.8719 | 0.8 | 0.8 | 6.465 | 0.6375 | T | 11 | 1 | 0.69 | 12 | 0.37 | 50 |
| `b2-N102K-D` | 19d0-N102K | G10S,L11S,G42S,P87S,L117S | 2.37 | 0 | 0.3691 | 0.8659 | 0.79 | 0.8 | 6.668 | 0.6253 | T | 10 | 0.9545 | 0.72 | 8 | 0.37 | 54.55 |
| `b2-19d0-L` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,L117S | 1.79 | 0 | 0.3738 | 0.8713 | 0.8 | 0.81 | 6.381 | 0.6508 | T | 10 | 0.913 | 0.69 | 11 | 0.36 | 47.83 |
| `b2-19d0-M` | 19d0-T28S | G10S,L11S,G15S,G44S,V92S,L117S | 1.66 | 0 | 0.3563 | 0.8718 | 0.8 | 0.81 | 6.273 | 0.6439 | T | 10 | 0.9 | 0.68 | 11 | 0.36 | 50 |
| `b3-T28S-b` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,P87S | 1.64 | 0 | 0.339 | 0.8682 | 0.79 | 0.81 | 6.503 | 0.6309 | T | 11 | 0.875 | 0.64 | 10 | 0.36 | 50 |
| `b3-T28S-d` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S,P87S | 1.72 | 0 | 0.3371 | 0.8742 | 0.8 | 0.81 | 6.327 | 0.642 | T | 11 | 0.9545 | 0.7 | 12 | 0.33 | 54.55 |
| `b3-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S | 2.75 | 0 | 0.4656 | 0.8756 | 0.82 | 0.83 | 6.014 | 0.6959 | T | 11 | 0.9565 | 0.71 | 11 | 0.36 | 52.17 |
| `b3-N102K-b` | 19d0-N102K | L11S,G15S,G42S,G44S,G65S,P87S | 2.34 | 0 | 0.4174 | 0.8708 | 0.8 | 0.8 | 6.51 | 0.626 | T | 10 | 0.9545 | 0.73 | 11 | 0.36 | 54.55 |
| `b3-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G65S,P87S | 2.36 | 0 | 0.504 | 0.8817 | 0.83 | 0.83 | 5.838 | 0.7224 | T | 10 | 0.9545 | 0.69 | 9 | 0.36 | 54.55 |
| `b4-T28S-b` | 19d0-T28S | G10S,L11S,G15S,A40S,G44S,G65S | 1.98 | 0 | 0.3252 | 0.871 | 0.79 | 0.8 | 6.561 | 0.6054 | T | 11 | 1 | 0.72 | 13 | 0.36 | 47.37 |
| `b4-T28S-c` | 19d0-T28S | G10S,L11S,G42S,G44S,G65S,L117S | 2.32 | 0 | 0.3395 | 0.8706 | 0.79 | 0.8 | 6.567 | 0.6359 | T | 11 | 0.9565 | 0.68 | 12 | 0.36 | 47.83 |
| `b4-T28S-d` | 19d0-T28S | L11S,G15S,G42S,G65S,P87S,L117S | 1.81 | 0 | 0.3471 | 0.8722 | 0.8 | 0.8 | 6.475 | 0.6344 | T | 10 | 1 | 0.67 | 10 | 0.36 | 50 |
| `b4-N102K-a` | 19d0-N102K | G10S,L11S,G15S,P41S,G44S,G65S | 3.3 | 0 | 0.5138 | 0.8777 | 0.83 | 0.83 | 5.879 | 0.7124 | T | 11 | 0.9091 | 0.72 | 10 | 0.35 | 54.55 |
| `b4-N102K-d` | 19d0-N102K | L11S,G15S,G44S,G65S,P87S | 2.81 | 0 | 0.4738 | 0.8772 | 0.82 | 0.83 | 5.956 | 0.694 | T | 10 | 0.9545 | 0.72 | 11 | 0.37 | 54.55 |
| `b5-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,P87S | 2.86 | 0 | 0.4576 | 0.8764 | 0.82 | 0.82 | 6.074 | 0.6928 | T | 11 | 0.95 | 0.68 | 8 | 0.35 | 50 |
| `b5-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,L117S | 2.41 | 0 | 0.3986 | 0.8696 | 0.81 | 0.82 | 6.385 | 0.666 | T | 11 | 0.95 | 0.67 | 10 | 0.35 | 55 |
| `b5-N102K-d` | 19d0-N102K | L11S,G15S,G42S,G44S,G65S,P87S,L117S | 2.62 | 0 | 0.5199 | 0.8826 | 0.84 | 0.84 | 5.698 | 0.7377 | T | 11 | 1 | 0.67 | 11 | 0.34 | 47.37 |
| `b5-N102K-e` | 19d0-N102K | G10S,L11S,G15S,P41S,G42S,G44S,G65S | 2.44 | 0 | 0.4111 | 0.8708 | 0.8 | 0.81 | 6.439 | 0.6513 | T | 10 | 0.9167 | 0.74 | 11 | 0.33 | 54.17 |
| `b5-N102K-f` | 19d0-N102K | G10S,L11S,G15S,A23S,G44S,G65S | 2.38 | 0 | 0.3885 | 0.8686 | 0.8 | 0.81 | 6.586 | 0.6378 | T | 10 | 1 | 0.65 | 11 | 0.35 | 47.37 |
| `b5-T28S-a` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S,P87S | 1.72 | 0 | 0.3371 | 0.8742 | 0.8 | 0.81 | 6.327 | 0.642 | T | 11 | 0.9545 | 0.7 | 12 | 0.33 | 54.55 |
| `b6-T28S-a` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,P87S,L117S | 2.24 | 0 | 0.3263 | 0.8668 | 0.79 | 0.8 | 6.725 | 0.6332 | T | 11 | 0.9565 | 0.65 | 10 | 0.33 | 52.17 |
| `b6-T28S-b` | 19d0-T28S | G10S,L11S,G15S,G42S,G65S,Y79S | 2.55 | 0 | 0.6385 | 0.9011 | 0.85 | 0.86 | 4.765 | 0.7644 | T | 10 | 0.9167 | 0.64 | 7 | 0.36 | 54.17 |
| `b6-T28S-c` | 19d0-T28S | G10S,L11S,G15S,G65S,P87S,L117S | 1.65 | 0 | 0.324 | 0.8684 | 0.79 | 0.8 | 6.575 | 0.6184 | T | 11 | 0.9091 | 0.63 | 9 | 0.35 | 50 |
| `b6-T28S-d` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S,P87S,L117S | 1.55 | 0 | 0.3559 | 0.8725 | 0.8 | 0.81 | 6.321 | 0.656 | T | 10 | 0.9091 | 0.7 | 11 | 0.32 | 54.55 |
| `b6-N102K-a` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,G65S,P87S,L117S | 2.86 | 0 | 0.5004 | 0.8794 | 0.84 | 0.84 | 5.73 | 0.7333 | T | 11 | 0.9091 | 0.71 | 10 | 0.34 | 54.55 |
| `b6-N102K-c` | 19d0-N102K | G10S,L11S,G15S,G42S,G65S,Y79S | 2.59 | 0 | 0.4766 | 0.8744 | 0.83 | 0.83 | 6.087 | 0.7001 | T | 11 | 1 | 0.64 | 10 | 0.35 | 50 |

## 4. 未过条目（38 条）：2 条 14/15（`b1-19d0-E`、`b2-N102K-A`），其余为 Stage I 未过 / 塌缩 / 管线错误

`n/e` = `short_circuited=stage_i`，是 **not_evaluated（未评估）不是 fail**。

| id | mother | mutations | sc | clash | pdq2 | plddt | iptm | ptm | pae | ipsae | hot | cdr3 | cdr% | shape | hb | surf | iface |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `b1-081-A` | m081 | T94V | n/e | n/e | 0.0093 | 0.5848 | 0.13 | 0.55 | 17.42 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-081-B` | m081 | S104I | n/e | n/e | 0.0093 | 0.5816 | 0.15 | 0.55 | 17.2 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-081-C` | m081 | Q38V | n/e | n/e | 0.0096 | 0.5585 | 0.14 | 0.55 | 17.73 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-081-D` | m081 | Q38V,S104A | n/e | n/e | 0.0106 | 0.5883 | 0.21 | 0.59 | 15.83 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-19d0-A` | 19d0-T28S | G10S,L11S,G15S,L117S | n/e | n/e | 0.3163 | 0.8663 | 0.78 | 0.79 | 6.726 | 0.5801 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-19d0-D` | 19d0-T28S | G10S,L11S,P14S,P87S | n/e | n/e | 0.3025 | 0.8693 | 0.78 | 0.79 | 6.667 | 0.5814 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-19d0-E` | 19d0-T28S | G10S,L11S,G15S,V92S,Y94S | 2.87 | 0 | 0.43 | 0.8744 | 0.82 | 0.82 | 5.974 | 0.7082 | T | 10 | 0.9091 | 0.69 | 13 | 0.35 | 40.91 |
| `b1-46a-A` | m46a-015 | G10S,L11S,G15S | n/e | n/e | 0.0105 | 0.6235 | 0.15 | 0.55 | 16.45 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b1-46a-B` | m46a-015 | G10S,L11S,P14S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b1-46a-C` | m46a-015 | L11S,G15S,G65S,L117S | n/e | n/e | 0.012 | 0.6319 | 0.22 | 0.57 | 15.81 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-081-E` | m081 | T94V,S104I | n/e | n/e | 0.0094 | 0.5639 | 0.15 | 0.55 | 17.19 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-081-F` | m081 | T94I | n/e | n/e | 0.0096 | 0.5907 | 0.16 | 0.56 | 16.66 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-081-G` | m081 | E45V | n/e | n/e | 0.0103 | 0.5737 | 0.3 | 0.57 | 16.6 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-19d0-N` | 19d0-T28S | G10S,L11S,G15S,G65S,L117S | n/e | n/e | 0.3095 | 0.8672 | 0.78 | 0.79 | 6.653 | 0.6051 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-46a-D` | m46a-015 | G10S,L11S,G15S,G65S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b2-46a-E` | m46a-015 | G10S,L11S,P14S,G44S,L117S | n/e | n/e | 0.0104 | 0.6298 | 0.17 | 0.56 | 15.7 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b2-46a-F` | m46a-015 | L11S,G15S,G42S,P87S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b2-N102K-A` | 19d0-N102K | G10S,L11S,G15S | 2.86 | 0 | 0.4469 | 0.8732 | 0.82 | 0.82 | 6.18 | 0.6702 | T | 11 | 0.9091 | 0.69 | 10 | 0.41 | 54.55 |
| `b2-N102K-B` | 19d0-N102K | G10S,L11S,G15S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b2-N102K-C` | 19d0-N102K | L11S,G15S,G42S,G65S,L117S | n/e | n/e | 0.0109 | 0.7781 | 0.11 | 0.52 | 15.65 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b3-46a-a` | m46a-015 | G42S,G44S,G65S,L117S | n/e | n/e | 0.0098 | 0.6199 | 0.12 | 0.52 | 17.5 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b3-N102K-d` | 19d0-N102K | G10S,L11S,G15S,G42S,G65S,L117S | n/e | n/e | 0.0117 | 0.7878 | 0.15 | 0.53 | 14.99 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b3-T28S-a` | 19d0-T28S | G10S,L11S,G15S,G42S,G44S,G65S | n/e | n/e | 0.3467 | 0.8682 | 0.77 | 0.8 | 6.644 | 0.5676 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b3-T28S-c` | 19d0-T28S | G10S,L11S,G15S,G44S,G65S,P87S | n/e | n/e | 0.011 | 0.7013 | 0.16 | 0.55 | 15.43 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b3-T28S-e` | 19d0-T28S | G10S,L11S,G42S,G65S | n/e | n/e | 0.2814 | 0.8616 | 0.77 | 0.79 | 6.981 | 0.5858 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b4-N102K-b` | 19d0-N102K | G10S,L11S,G15S,A23S,G42S,G65S | n/e | n/e | 0.0101 | 0.7835 | 0.1 | 0.52 | 15.66 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b4-N102K-c` | 19d0-N102K | G10S,L11S,G42S,G44S,G65S,P87S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b4-N102K-e` | 19d0-N102K | G10S,L11S,G15S,G42S,P87S | n/e | n/e | 0.285 | 0.8577 | 0.75 | 0.77 | 7.337 | 0.5216 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b4-T28S-a` | 19d0-T28S | G10S,L11S,G15S,P41S,G42S,G65S | n/e | n/e | 0.0127 | 0.7035 | 0.19 | 0.55 | 15.16 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b4-T28S-e` | 19d0-T28S | G10S,L11S,G15S,G44S,P87S,L117S | n/e | n/e | 0.309 | 0.8664 | 0.78 | 0.79 | 6.705 | 0.5959 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b5-N102K-b` | 19d0-N102K | G10S,L11S,G15S,G42S,G44S,P87S | n/e | n/e | 0.0097 | 0.6855 | 0.13 | 0.52 | 16.86 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b5-N102K-g` | 19d0-N102K | G10S,L11S,G15S,A40S,G65S,P87S | n/e | n/e | 0.2745 | 0.8613 | 0.78 | 0.78 | 7.002 | 0.5777 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b5-T28S-b` | 19d0-T28S | G10S,L11S,G15S,P41S,G42S,G65S,P87S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b5-T28S-c` | 19d0-T28S | L11S,G15S,A40S,G44S,G65S,P87S | n/e | n/e | 0.0108 | 0.663 | 0.15 | 0.55 | 15.91 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b6-N102K-b` | 19d0-N102K | G10S,L11S,P41S,G42S,G44S,G65S,P87S | n/e | n/e | 0.0101 | 0.7759 | 0.12 | 0.51 | 15.68 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b6-N102K-d` | 19d0-N102K | L11S,G15S,A40S,G44S,G65S,P87S,L117S | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| `b6-N102K-e` | 19d0-N102K | V5S,G10S,L11S,G15S,G42S,G44S,G65S | n/e | n/e | 0.0113 | 0.7635 | 0.19 | 0.55 | 14.87 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |
| `b6-T28S-e` | 19d0-T28S | G10S,L11S,G15S,G42S,L47S,G65S,P87S | n/e | n/e | 0.0116 | 0.6851 | 0.18 | 0.56 | 15.08 | 0 | n/e | n/e | n/e | n/e | n/e | n/e | n/e |

### failed_rules / status 汇总

| id | status | failed_rules | not_evaluated_rules |
|---|---|---|---|
| `b1-081-A` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b1-081-B` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b1-081-C` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b1-081-D` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b1-19d0-A` | fail | external_ptm, ipsae | 9 |
| `b1-19d0-B` | pass | - | 0 |
| `b1-19d0-C` | pass | - | 0 |
| `b1-19d0-D` | fail | external_ptm, ipsae | 9 |
| `b1-19d0-E` | fail | interface_hydrophobicity | 0 |
| `b1-19d0-M3a` | pass | - | 0 |
| `b1-46a-A` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b1-46a-B` | incomplete | - | 15 |
| `b1-46a-C` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-081-E` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-081-F` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-081-G` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-19d0-L` | pass | - | 0 |
| `b2-19d0-M` | pass | - | 0 |
| `b2-19d0-N` | fail | external_ptm | 9 |
| `b2-46a-D` | incomplete | - | 15 |
| `b2-46a-E` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-46a-F` | incomplete | - | 15 |
| `b2-N102K-A` | fail | surface_hydrophobicity | 0 |
| `b2-N102K-B` | incomplete | - | 15 |
| `b2-N102K-C` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b2-N102K-D` | pass | - | 0 |
| `b3-46a-a` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b3-N102K-a` | pass | - | 0 |
| `b3-N102K-b` | pass | - | 0 |
| `b3-N102K-c` | pass | - | 0 |
| `b3-N102K-d` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b3-T28S-a` | fail | ipsae | 9 |
| `b3-T28S-b` | pass | - | 0 |
| `b3-T28S-c` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b3-T28S-d` | pass | - | 0 |
| `b3-T28S-e` | fail | external_ptm, ipsae | 9 |
| `b4-N102K-a` | pass | - | 0 |
| `b4-N102K-b` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b4-N102K-c` | incomplete | - | 15 |
| `b4-N102K-d` | pass | - | 0 |
| `b4-N102K-e` | fail | external_ptm, ipsae | 9 |
| `b4-T28S-a` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b4-T28S-b` | pass | - | 0 |
| `b4-T28S-c` | pass | - | 0 |
| `b4-T28S-d` | pass | - | 0 |
| `b4-T28S-e` | fail | external_ptm, ipsae | 9 |
| `b5-N102K-a` | pass | - | 0 |
| `b5-N102K-b` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b5-N102K-c` | pass | - | 0 |
| `b5-N102K-d` | pass | - | 0 |
| `b5-N102K-e` | pass | - | 0 |
| `b5-N102K-f` | pass | - | 0 |
| `b5-N102K-g` | fail | external_ptm, ipsae | 9 |
| `b5-T28S-a` | pass | - | 0 |
| `b5-T28S-b` | incomplete | - | 15 |
| `b5-T28S-c` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b6-N102K-a` | pass | - | 0 |
| `b6-N102K-b` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b6-N102K-c` | pass | - | 0 |
| `b6-N102K-d` | incomplete | - | 15 |
| `b6-N102K-e` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |
| `b6-T28S-a` | pass | - | 0 |
| `b6-T28S-b` | pass | - | 0 |
| `b6-T28S-c` | pass | - | 0 |
| `b6-T28S-d` | pass | - | 0 |
| `b6-T28S-e` | fail | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae | 9 |

## 5. 异常：塌缩的 AF3 预测（结论：序列性质，不是基础设施/输入问题）

**现象**：本 lane 有 **21 条**候选返回**塌缩的 AF3 预测**——`ipsae = 0.0`、`external_iptm 0.10–0.30`、
`external_plddt 0.56–0.79`（即 AF3 认为 binder 不结合链 A）。按母本分：

| 母本 | 塌缩条数 | plddt 范围 | id |
|---|---|---|---|
| `m46a-015` | 4 | 0.620–0.632 | `b1-46a-A`, `b1-46a-C`, `b2-46a-E`, `b3-46a-a` |
| `m081` | 7 | 0.559–0.591 | `b1-081-A/B/C/D`, `b2-081-E/F/G` |
| `m19d0-N102K` | 6 | 0.686–0.788 | `b2-N102K-C`, `b3-N102K-d`, `b4-N102K-b`, `b5-N102K-b`, `b6-N102K-b`, `b6-N102K-e` |
| `m19d0-T28S` | 4 | 0.663–0.704 | `b3-T28S-c`, `b4-T28S-a`, `b5-T28S-c`, `b6-T28S-e` |

- **`m46a-015` / `m081` 上做的设计 100% 塌缩**（实测 4 + 7 = 11 条，跨 2 个 AF3 批）；
- 同样的塌缩也出现在**高产母本 19d0** 上（10 条），对应**特定突变集**（含 `P41S`/`A23S`、`V5S`/`L47S`、
  或缺 `G42S` 的组合）。

### 5.1 对照证据（`diag-*`，`tools.py predict`）

| 对照 | 序列 | plddt | iptm | ptm | pae | ranking |
|---|---|---|---|---|---|---|
| `diag-46a-mother` | m46a-015 未突变母本 | 0.879 | 0.77 | 0.83 | 5.50 | 0.79 |
| `diag-46a-A` | 46a 母本 + `G10S,L11S,G15S` | **0.624** | **0.15** | 0.55 | **16.45** | 0.23 |
| `diag-081-mother` | 081 未突变母本 | 0.860 | 0.78 | 0.84 | 5.71 | 0.79 |

### 5.2 结论（核实后）

1. **不是基础设施/输入问题。** `diag-46a-A` 的 AF3 输入 JSON 与 `reward-01` 中塌缩的 `b1-46a-A`
   **逐字节一致**（链 A MSA 同、`modelSeeds [20260929]` 同、CLI 同、序列同）→ 输出**确定性复现**
   （plddt 0.6235 / iptm 0.15 / pae 16.45 与 `reward-01` 的 `b1-46a-A` 完全相同）。
2. **母本本身正常。** 46a-015、081 未突变母本在同一套预测参数下 **plddt 0.86–0.88、iptm 0.77–0.78**，
   是正常复合物 → MSA/种子/预测管线没有问题。
3. **不是批次/GPU 问题。** 在**同一个 AF3 进程**里（`reward-01/af3/b1-19d0-A/`），
   `b1-19d0-B/C/D/E` 正常折叠而 `b1-46a-A` 塌缩 → 排除单批/单卡失效。
4. **是序列性质（scaffold + 突变集依赖）。** 只要突变集"不对"，AF3 就预测 binder 不结合 → `ipsae 0`。
   注意 46a 母本在这些突变后 FR1 与 19d0 **序列完全相同**（`EVQLVESGGSSVQPSGSLRLS`），
   故差异只能来自 scaffold 其余部分——真实的序列上下文效应。

### 5.3 汇报口径
这 21 条按漏斗如实记录为 **Stage I fail（6 项 `failed_rules`）+ Stage G 9 项 not_evaluated**；
**不得把它们算作阴性（不结合）结论**——它们只是 AF3 结构预测在特定序列上退化，不是结合实验证据。

### 5.4 reward-06 新增的位点耐受性（本会话）
用**未用过**的远端表面位点是"加量"的价值所在：`Y79S`（15 Å）**可耐受**（两条母本各得 1 条 15/15），
而 `L47S`（11.6 Å）、`V5S`（13.1 Å）导致塌缩。→ **距离链 A 远并不充分**；N 端 `V5`、以及 `L47` 附近的
局部折叠对极性化敏感，是后续选点的负例清单。

## 6. 环境 / 管线问题（如实保留）

- **`ValueError: Sequence numbering failed`（ANARCII 编号子进程超时，上限 120 s），共 7 条**：
  `b1-46a-B`(158 s), `b2-46a-D`(164 s), `b2-46a-F`(167 s), `b2-N102K-B`(167 s),
  `b4-N102K-c`(182 s), `b5-T28S-b`(158 s), `b6-N102K-d`。
  根因：**CPU 争用**（本 run 同时有 4 条 reward 流），子进程实际耗时 158–182 s > 120 s → `status: timeout`。
  证据：各 `reward-0*/candidates/<id>/numbering-process/process.json`。**reward 不重试已报错条目** →
  换新 `--output` 重投即可。这 7 条 status = `incomplete`，**没有指标，不计入通过率**。
- 全程 `cd $WS` 调工具（相对路径基于 `$WS`）；`pending_candidates` 非空时用同一 `--output` 续跑。

## 7. 复现性证据（同序列不同批 / 不同 run）

- **历史复现**：`b1-19d0-M3a`（本 run）与兄弟 run 的 15/15 `t28s-M3a` **同序列、15 项指标逐位相同**
  （plddt 0.8731623630300143、pae 6.218544519838034、ipsae 0.645514、pdockq2 0.3759、sc_rmsd 1.76 …）。
  证据：本 run `reward-01/metrics.json` vs
  `runs/20261015-rfk-vhh-sft-wave1-001/workers/route-a-pose-anchored/rw2-19d0-t28s-surf/metrics.json`。
- **本 run 内复测**：`b5-T28S-a` 与 `b3-T28S-d` **同序列**（`G10S,L11S,G15S,G42S,G44S,G65S,P87S`），
  在不同 `--output`、独立 AF3+几何流程下 **15 项指标完全相同**（surf 0.33、iface 54.55、ipsae 0.642031、sc 1.72）→ 管线确定性。

## 8. 与历史兄弟 run 的交叉标注

对兄弟 run `20261015-rfk-vhh-sft-wave1-001` 的序列语料（2195 条唯一序列）做匹配：

- **历史复用（1 条）**：`b1-19d0-M3a` = 历史 15/15 `t28s-M3a`（`G10S,L11S,G15S` on 19d0-T28S），作复现对照。
- **本 run 新建（26 条唯一 15/15）**：其余全部 15/15（`b1-19d0-B/C`、`b2-19d0-L/M`、`b2-N102K-D`、
  `b3-*`、`b4-*`、`b5-*`、`b6-*`）在历史语料中**不存在** → 本 run 新建的独立突变集。
- 母本来源：`m19d0-T28S` / `m19d0-N102K` 来自兄弟 run 的两条 14/15
  （`19d0-T28S` 唯一 fail `surface_hydrophobicity 0.44`；`19d0-N102K` 见 `rw2-19d0-01`）；
  `m46a-015`、`m081` 来自兄弟 run 的 `m46a-015`(surf 0.43) 与 `bg8z8v_design-8z8v_081`(iface 44.44)。

## 9. 下一步建议

1. **优先交付**：本 lane 已把 19d0 家族的 `surface_hydrophobicity` 墙**彻底打穿**（surf 0.32–0.40，
   同时 `interface_hydrophobicity 47–55`）。建议把 26 条新建 15/15 交付下游（合成/湿筛），
   并优先选 **Stage I 余量大**的（如 `b5-N102K-d` ipsae 0.738、`b6-T28S-b` 0.764、`b3-N102K-c` 0.722、
   `b4-N102K-a` 0.712、`b6-N102K-a` 0.733）。
2. **塌缩问题**：任何 scaffold/突变集在 AF3 下 `ipsae 0`（iptm<0.3）时，**不要**当作阴性；
   先跑 `predict` 母本对照再判读（`diag-*` 流程可复用）。
3. **46a/081 母本**：这两个 scaffold 对远端表面极性化**整体不耐受**（100% 塌缩）；若仍要用，
   建议改做 `interface_hydrophobicity`（081 母本唯一缺口 44.44）而非表面极性化，或换完全不同的极性化位点。
4. **选点负例**：`V5S`、`L47S`、`P41S`/`A23S` 组合会塌缩 → 后续避免作为"补丁位点"；
   正例为 `G10S,L11S,G15S` + (`G42S`/`G44S`/`G65S`/`P87S`/`L117S`/`A40S`/`Y79S`) 的组合。
5. **管线**：numbering 120 s 超时是 CPU 争用所致；建议给 `biology.numbering` 放宽超时或串行化，
   否则每条 error 都要人工换 `--output` 重投（本 lane 已损失 7 条）。
6. **覆盖面**：仅 19d0 一条 scaffold 产出 15/15；若要 scaffold 多样性，应从"母本本身 Stage I 余量足
   （ipsae ≥0.63、iptm ≥0.79、ptm ≥0.81）+ 非 19d0"的候选里起手。

## 10. 证据文件（相对 `$WS = /data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002`）

- `workers/route-b-conservative/scorecard.json`（机器可读：每条 `{id, mother, mutations, sequence, structure_file, metrics, failed_rules, not_evaluated_rules, checks, reward_output, stage_i_short_circuit}`）
- `workers/route-b-conservative/result-tables.md`（同 §3/§4 表格）
- `workers/route-b-conservative/reward-0{1..6}/{metrics.json,reward-report.json}`，以及 `.../candidates/<id>/{design.pdb,prediction.pdb,geometry/relaxed.pdb,ipsae/,numbering-process/}`
- `workers/route-b-conservative/design-*/design.pdb`（设计坐标，母本姿态）
- `workers/route-b-conservative/diag-{46a-mother,46a-A,081-mother}/`（塌缩对照：`af3/inputs/candidate.json`, `af3/output/`, `result.json`）
- `workers/route-b-conservative/scripts/{build_scorecard.py,emit_tables.py,make_batch.py,scan_surface.py,report_table.py}`
- `workers/route-b-conservative/{spec-0*,batch-0*,slice-0*,progress.md}`
