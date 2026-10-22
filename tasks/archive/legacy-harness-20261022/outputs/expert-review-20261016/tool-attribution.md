# 这些抗体分别出自哪个工具

数据来源 `tasks/tools/tool_attribution.py`（随本包一起重新生成）。判定顺序：
worker 自己写在候选文件里的 `generator` 字段 → 生成步的 provenance 记录 → 候选批次文件名 →
worker 目录名。**只有前两种算一手证据**，靠目录名判出来的在表里单独标出，请打折看。

## 全部 1997 条通过候选

| 工具 | 通过条数 | 有一手证据 |
|---|---:|---:|
| mpnn/rosetta（非生成式） | 1051 | 61 |
| boltzgen | 729 | 153 |
| 未标注 | 205 | 0 |
| rfantibody | 5 | 0 |
| bindcraft2 | 4 | 2 |
| germinal | 3 | 0 |

## 只看生成式工具到位之后（run 日期 ≥ 2026-10-09）：1834 条

| 工具 | 通过条数 |
|---|---:|
| mpnn/rosetta（非生成式） | 981 |
| boltzgen | 729 |
| 未标注 | 112 |
| rfantibody | 5 |
| bindcraft2 | 4 |
| germinal | 3 |

「未标注」的 205 条按 run 拆开：

| run | 条数 |
|---|---:|
| `20261008-frozen-candidates-replication-001` | 65 |
| `20261015-mzb1-vhh-sft-wave1-002` | 19 |
| `20261014-cfl1-vhh-night-r1b-001` | 17 |
| `20261015-phhy-vhh-sft-wave1-002` | 16 |
| `20261008-arc-nl-diagnosis-a-002` | 13 |

这些基本是生成式工具到位之前（2026-10-08 及更早）的复算批次，或 worker 名里不带路线信息的 run——按构造只可能用内置序列优化栈，但没有一手记录留痕，所以不替它们下结论。


## 但要小心：worker 目录名不等于产出工具

- `20261013-arc-nl-vhh-panel10-002` 里有个 worker 叫 `gen-iggm-rfab`，产出了 31 条通过——
  但逐条查它的候选文件，那批是**非生成式的兜底 lane**（MPNN + repack），IgGM 的名字底下没有 IgGM 的产物。
- `20261013-cep164-ntd-vhh-night-n006-001` 里 27 条通过候选（`m19n2`、`m09n2`、`ds_an*` 等）在候选文件里
  查不到出处，但它们自己的 `result.md` 写明是"以 BoltzGen 设计骨架为起点"做界面疏水化 + repack，
  所以算 BoltzGen 的产出——**是 BoltzGen 定了骨架和姿态，后面的工具只改序列**。

## 和之前两版的对比

| 给专家的版本 | 通过候选 | 生成式工具产出 |
|---|---|---|
| `workflow_review`（10-11） | 41 | **0**（全部 ProteinMPNN + PyRosetta） |
| `gentools-review-20261011`（10-11，专家建议后加工具的第一版） | 0 | 326 条生成式候选，**0 条全过**，12 条 14/15 |
| 本包（10-16） | 1997 | 生成式时代 1834 条，其中 BoltzGen 占大头 |

结论：**新工具确实被用上了，但真正把抗体送过 15 项门的基本只有 BoltzGen 一个**；
决定成败的不是"接了多少工具"，而是**姿态锚定**——把 seed/晶体姿态固定住、只重设计 CDR
的路线稳定过门，同一批里 de novo 全链姿态的候选基本全灭。这一点在 `candidates/` 每张卡片
的工具调用链里可以逐条核。

