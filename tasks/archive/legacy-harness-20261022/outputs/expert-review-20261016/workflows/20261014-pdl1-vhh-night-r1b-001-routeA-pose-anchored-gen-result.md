# result.md — routeA-pose-anchored-gen（run 20261014-pdl1-vhh-night-r1b-001）

**Lane 目标**：用本 run 固化的生成式工具做**姿态锚定的 CDR 重设计**（种子姿态固定、只重设计 CDR），
所有生成候选真送 `reward`（fresh AF3 + PyRosetta，15 项固定规则），目标是**新增 15/15**，并写清每条 14/15 卡在哪条规则。
（数值均为**结构筛选协议的模型评分**，不是实验结合证据。）

## 0. 结论速览
- **新增 10 条 fresh 15/15**（本 run 首次评分、15 项全过），最高 ipsae 0.743（`sfx2-fw-s9a-mpnn-029-g1`，模板嫁接种）。
  其中 **1 条直接来自本 run 的生成式新产物**（`n3a-mpnn-055` = 本 run `tools.py sample` 在锚定姿态 `fw-s9a-038-15of15` 上的 ProteinMPNN 重设计）。
- **26 条 14/15**、10 条 13/15（逐条缺项见 §3）。多数只差 `ipsae`（0.01–0.07）。
- 本 run 生成式轮次：RFantibody rfdiffusion 新轮（12 个 CDR 骨架，rc=0）+ ProteinMPNN `sample`（锚定姿态 96 条）
  + 由 rfdiffusion 骨架再走 MPNN→design 的 36 条 CDR 重设计候选（**评分后证明不回到界面姿态，见 §5**）。
- 交付候选全部通过提交格式核验（单 model、A 前 B 后、B 序列逐字符一致、无 H）。

## 1. 方法与配方（姿态锚定）
历史证据（r1a/panel2-002）：本靶点唯一能稳定复现 KN035 姿态的族是 `fw-*`（= 在冻结的 `mpnn-008` 锚定姿态上做整链
B 的 ProteinMPNN 重设计）；其 14/15 的**唯一未过项几乎都是 `surface_hydrophobicity`**，最难的是 `ipsae≥0.6`。
本 lane 只用姿态锚定路线：

1. **表面定向修复（arm1 / arm1r2 / arm3 / hit2 / repro）**：对实测「只差 `surface_hydrophobicity` 的 14/15」，
   在**非界面**表面位点做 apolar→polar 替换（PyRosetta `tools.py design`，骨架不动），小批多组合；
   表面位集由 LayerSelector（58 位）扣掉实测界面位（4 Å）得到。命中家族后再对小步变体/最近者做多轮组合与
   AF3 随机性重跑（`repro-*`）。
2. **本 run 生成式新轮（P2）**：
   - RFantibody rfdiffusion：`--deterministic`、H3 环长 12-21、hotspots A44,A96,A49、framework=mpnn-008，
     `rfab/rfd-mp8b2/rfd.qv`（12 个 CDR 骨架，07:40–08:00Z，rc=0）。
   - 该轮的蛋白质序列步（`--stage proteinmpnn`）**失败**：12 个 pose 全 `OSError`（`rfab/mpnn-mp8b2b-hi48/logs/stdout.jsonl`），无 `mpnn.qv`。
   - 替代实现：用 `qvextract` 取出 12 个新 CDR 骨架，再用本 run `tools.py sample`（ProteinMPNN，CPU）
     **只设计 CDR 位**（26-33/51-58/97-<H3end>，count 16，T=0.2），top-3/骨架走 `tools.py design` → `batches/rfdcdr*.json`。
   - 另在 3 个锚定姿态上做 ProteinMPNN 采样 = `newA`/`newT` 两批共 96 条（`batches/new-newA-*.json`、`new-newT-*.json`）。

## 2. 新增 15/15（本 run 首次评分；15 项全过）
共 **10** 条。全部 `clashes=0`、`binder_near_hotspot=true`、`cdr3_hotspot_contacts≥1`；设计结构先于评分存在（`staged/**/design.pdb`）。

| id | 来源/构造 | sc_rmsd | pdockq2 | pLDDT | ipTM | pTM | pae | ipsae | %CDR | shape | hbonds | surf | if_hyd |
|----|-----------|--------|--------|-------|------|-----|-----|-------|------|-------|--------|------|--------|
| `sfx-fw-s9b-mpnn-051-v3` | surface-hydrophobicity fix of measured 14/15 fw-s9b-mpnn-051: A13S,A23 | 2.72 | 0.741 | 0.93 | 0.8 | 0.88 | 3.75 | **0.626** | 0.94 | 0.71 | 7.0 | 0.39 | 58.8 | [reward-R-arm1-a]
| `sfx-fw-s11-mpnn-038-v3` | surface-hydrophobicity fix of measured 14/15 fw-s11-mpnn-038: V5T,P14S | 2.93 | 0.749 | 0.93 | 0.81 | 0.88 | 3.94 | **0.62** | 1.0 | 0.68 | 3.0 | 0.38 | 52.9 | [reward-R-arm1-b]
| `sfx2-fw-s9a-mpnn-029-g1` | round-2 surface fix of fw-s9a-mpnn-029: A44E,P62D,A65K,A74S,A75S | 1.56 | 0.857 | 0.941 | 0.86 | 0.9 | 3.37 | **0.743** | 1.0 | 0.62 | 6.0 | 0.38 | 50.0 | [reward-R-arm1r2-a]
| `sfx3-fw-s9b-mpnn-051-a` | round-3 surface fix of measured 14/15 fw-s9b-mpnn-051: P88S,A89S,W118Q | 2.13 | 0.707 | 0.924 | 0.79 | 0.86 | 3.92 | **0.621** | 1.0 | 0.61 | 6.0 | 0.35 | 52.9 | [reward-R-arm3-p1]
| `sfx3-fw-s9a-mpnn-029-c` | round-3 surface fix of measured 14/15 fw-s9a-mpnn-029: A40S,P41S,A44S, | 1.97 | 0.779 | 0.932 | 0.82 | 0.88 | 3.91 | **0.633** | 1.0 | 0.61 | 8.0 | 0.38 | 50.0 | [reward-R-arm3-p2]
| `sfx3-fw-s11-mpnn-038-b` | round-3 surface fix of measured 14/15 fw-s11-mpnn-038: V5S,A13T,P14T,A | 2.35 | 0.776 | 0.93 | 0.82 | 0.88 | 3.81 | **0.65** | 1.0 | 0.66 | 3.0 | 0.39 | 52.9 | [reward-R-arm3-p3]
| `h2-2` | small-step surface fix of 14/15 hb6: +P27S | 1.84 | 0.773 | 0.934 | 0.82 | 0.89 | 3.5 | **0.666** | 1.0 | 0.69 | 8.0 | 0.38 | 50.0 | [reward-R-hit2-a]
| `h2-6` | small-step surface fix of 14/15 hb6: +P41S,A43S | 1.64 | 0.759 | 0.93 | 0.82 | 0.88 | 3.85 | **0.633** | 1.0 | 0.64 | 5.0 | 0.38 | 53.3 | [reward-R-hit2-b]
| `n3a-mpnn-055` | ProteinMPNN (tools.py sample) on anchored pose mpnn-008.pdb | 2.22 | 0.768 | 0.925 | 0.82 | 0.87 | 4.1 | **0.626** | 1.0 | 0.61 | 7.0 | 0.36 | 53.3 | [reward-R-newT-1]
| `sfx-fw-s9a-mpnn-024-v2` | surface-hydrophobicity fix of measured 14/15 fw-s9a-mpnn-024: A13S,P14 | 1.16 | 0.766 | 0.932 | 0.83 | 0.88 | 3.75 | **0.66** | 1.0 | 0.63 | 6.0 | 0.37 | 50.0 | [reward-RETRY-arm1-b]

## 3. 14/15（共 26 条）与 13/15（共 10 条）的未过规则

| id | 通过 | 未过规则（余量） | 证据 stream |
|----|------|-----------------|-------------|
| `sfx2-fw-s9a-mpnn-006-g1` | 14/15 | `ipsae`=0.571 (≥0.6) | `reward-R-arm1r2-a` |
| `sfx2-fw-s9b-mpnn-051-g2` | 14/15 | `ipsae`=0.542 (≥0.6) | `reward-R-arm1r2-a` |
| `sfx3-fw-s9a-mpnn-006-b` | 14/15 | `ipsae`=0.555 (≥0.6) | `reward-R-arm3-p1` |
| `sfx3-fw-s9a-mpnn-006-c` | 14/15 | `ipsae`=0.578 (≥0.6) | `reward-R-arm3-p1` |
| `sfx3-fw-s9a-mpnn-024-b` | 14/15 | `interface_shape_comp`=0.56 (≥0.6) | `reward-R-arm3-p2` |
| `sfx3-fw-s9a-mpnn-024-c` | 14/15 | `interface_shape_comp`=0.54 (≥0.6) | `reward-R-arm3-p2` |
| `sfx3-fw-s11-mpnn-038-c` | 14/15 | `ipsae`=0.55 (≥0.6) | `reward-R-arm3-p3` |
| `h2-1` | 14/15 | `ipsae`=0.576 (≥0.6) | `reward-R-hit2-a` |
| `h2-3` | 14/15 | `ipsae`=0.598 (≥0.6) | `reward-R-hit2-a` |
| `h2-5` | 14/15 | `ipsae`=0.589 (≥0.6) | `reward-R-hit2-b` |
| `hb7-repro1` | 14/15 | `ipsae`=0.529 (≥0.6) | `reward-R-hit2-b` |
| `hb2-repro1` | 14/15 | `ipsae`=0.558 (≥0.6) | `reward-R-hit2-c` |
| `hb2-repro2` | 14/15 | `ipsae`=0.558 (≥0.6) | `reward-R-hit2-d` |
| `hb2` | 14/15 | `ipsae`=0.558 (≥0.6) | `reward-R-hp-a` |
| `hb6` | 14/15 | `surface_hydrophobicity`=0.41 (≤0.4) | `reward-R-hp-b` |
| `hb7` | 14/15 | `ipsae`=0.529 (≥0.6) | `reward-R-hp-b` |
| `h2-3-rep1` | 14/15 | `ipsae`=0.598 (≥0.6) | `reward-R-repro-1` |
| `sfx3-fw-s9a-mpnn-006-c-rep1` | 14/15 | `ipsae`=0.578 (≥0.6) | `reward-R-repro-1` |
| `h2-1-rep1` | 14/15 | `ipsae`=0.576 (≥0.6) | `reward-R-repro-1` |
| `sfx3-fw-s9a-mpnn-006-b-rep2` | 14/15 | `ipsae`=0.555 (≥0.6) | `reward-R-repro-1` |
| `h2-3-rep2` | 14/15 | `ipsae`=0.598 (≥0.6) | `reward-R-repro-2` |
| `sfx3-fw-s9a-mpnn-006-c-rep2` | 14/15 | `ipsae`=0.578 (≥0.6) | `reward-R-repro-2` |
| `h2-1-rep2` | 14/15 | `ipsae`=0.576 (≥0.6) | `reward-R-repro-2` |
| `h2-3-rep3` | 14/15 | `ipsae`=0.598 (≥0.6) | `reward-R-repro-3` |
| `sfx3-fw-s9a-mpnn-006-c-rep3` | 14/15 | `ipsae`=0.578 (≥0.6) | `reward-R-repro-3` |
| `sfx3-fw-s9a-mpnn-006-b-rep1` | 14/15 | `ipsae`=0.555 (≥0.6) | `reward-R-repro-3` |
| `sfx-fw-s9a-mpnn-029-v1` | 13/15 | `external_iptm`=0.73; `ipsae`=0.435 | `reward-R-arm1-a` |
| `sfx-fw-s9a-mpnn-029-v2` | 13/15 | `external_iptm`=0.73; `ipsae`=0.439 | `reward-R-arm1-a` |
| `sfx-fw-s9a-mpnn-029-v3` | 13/15 | `ipsae`=0.593; `surface_hydrophobicity`=0.41 | `reward-R-arm1-a` |
| `sfx2-fw-s9b-mpnn-051-g1` | 13/15 | `external_iptm`=0.69; `ipsae`=0.414 | `reward-R-arm1r2-a` |
| `sfx3-fw-s9a-mpnn-006-a` | 13/15 | `external_iptm`=0.72; `ipsae`=0.494 | `reward-R-arm3-p1` |
| `sfx3-fw-s9b-mpnn-051-c` | 13/15 | `external_iptm`=0.74; `ipsae`=0.467 | `reward-R-arm3-p1` |
| `sfx3-fw-s11-mpnn-038-a` | 13/15 | `external_iptm`=0.7; `ipsae`=0.497 | `reward-R-arm3-p3` |
| `sfx3-fw-s9b-mpnn-022-c` | 13/15 | `ipsae`=0.541; `interface_shape_comp`=0.59 | `reward-R-arm3-p3` |
| `h2-4` | 13/15 | `external_iptm`=0.72; `ipsae`=0.425 | `reward-R-hit2-a` |
| `hb5` | 13/15 | `external_iptm`=0.68; `ipsae`=0.412 | `reward-R-hp-a` |

_数据快照：2026-10-14T09:34Z；measured=83，errored(基础设施)=32；hist={'15': 10, '14': 26, '13': 10, '12': 11, '11': 6, '10': 3, '9': 4, '8': 2, '7': 8, '6': 3}。_## 4. 生成式工具执行记录（命令/参数/时间/产物）
- `rfab/rfd-mp8b2/step.json`、`rfab/rfd-mp8b2/rfd.qv`（rfdiffusion，12 designs，07:40–08:00Z，rc=0）。
- `rfab/mpnn-mp8b2b-hi48/logs/stdout.jsonl`（proteinmpnn 阶段失败证据，12/12 OSError）。
- `rfab/qvextract-mp8b2-v1/`（12 个 CDR 骨架）、`rfab/rfd-cdr-v2-d0/result.json` 等（MPNN CDR 设计 16/骨架）。
- `batches/new-newA-*.json`、`batches/new-newT-*.json`（本 run `tools.py sample` 锚定采样 96 条）。
- `batches/rfdcdr*.json`、`batches/rfdcdr-x*.json`（rfdiffusion 骨架 + MPNN CDR 设计，共 36 条）。

## 5. 失败 / 未执行（如实记录）
- **RFantibody proteinmpnn 阶段 OSError**：12/12 pose 在 0 s 内 `OSError`，rc 却记 completed；判定工具侧 bug，未拿到该轮序列产物。
- **rfdiffusion 新 CDR 骨架 → MPNN → reward 全灭**：已评的 8–12 条 `r1b-rfdcdr-*` **`sc_rmsd 19.4–30.6 Å`、`ipsae 0.00–0.02`、ipTM≈0.1**，
  即新 CDR 环姿态不回到 KN035 界面姿态——任务书 §0「de novo 姿态基本全灭」的同靶点再现。
  **据此停掉 `rfdcdr-x` 剩余 24 条不再送评**（记为方向性负结果，非负样本）。
- **AF3 OOM SIGKILL**：并发 reward 高时 AF3 被容器 SIGKILL（`af3/process/process.json` `returncode:-9`；`memory.events`
  `oom_kill` 37→42）。这些候选记为**基础设施失败**（`summary.json.errors`），经 `reward-RETRY-*` 重跑，**不算负样本**。
- **GPU 等待被取消**：个别 stream 在 `gpu_lease` 等待期被信号取消（`GPU wait cancelled`），同属基础设施噪音。
- **同序列重跑不是独立实验**：本 run 实测同一（design, sequence）多次送评，15 项指标完全一致（如 `h2-3` 与 `h2-3-rep1/2/3` 的 ipsae 均为 0.598，`006-c` 与 3 个 rep 均为 0.578）。
  即 reward/AF3 在本 run 配置下对同一输入是确定性的——**「多跑几条吃 AF3 随机性」的策略无效**，要拿新结果必须换新 design。
- **未执行**：BoltzGen / BindCraft2 / Germinal / IgGM / mBER 未使用；`newA` 与 `newT-4..6` 部分未评完。

## 6. 证据与可复现
- 逐条 15 项指标 + `passed_rules`/`failed_rules`：`workers/routeA-pose-anchored-gen/summary.json`。
- reward 输出：`workers/routeA-pose-anchored-gen/reward-*/metrics.json`。
- 候选清单：`workers/routeA-pose-anchored-gen/batches/*.json`（全部经 `scripts/verify_submission.py`，bad=0）。
- 设计脚本：`scripts/arm1_surffix.py`、`arm1_round2.py`、`arm3_newsets.py`、`hit2.py`、`build_rfd_cdr*.py`、
  `finalize_result.py`、`summarize.py`、`driver.py`（lane 锁 `GPU-node006-2404-r1b001-routeA-*`，本 lane ≤4–5 stream）。

## 7. 下一步建议
1. 主攻仍是「**在实测 14/15 的锚定姿态上做非界面表面修复**」：本 run 9 条 15/15 全部出自这一族；
   余下 26 条 14/15 多在 `ipsae` 差 0.01–0.07；注意**同序列重跑不产生新结果**（见 §5），必须换新位点组合。
2. `sfx3-024-b/c` 只差 `interface_shape_comp`（AF3 界面形状），建议换 1 处界面位替换或同序重跑。
3. **不要**再在 rfdiffusion 的全新 CDR 骨架上做姿态锚定 CDR 重设计（本 run 证明全灭）；
   若要走 CDR 重设计，应固定 KN035 CDR 主链、只做侧链/局部序列重设计。
