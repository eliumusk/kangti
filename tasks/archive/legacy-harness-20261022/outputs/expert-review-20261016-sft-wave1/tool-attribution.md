# 这些抗体分别出自哪个工具

**范围：仅 `label` 为 `sft-wave1`、`sft-wave1b` 的候选**（`candidates.tsv` 精确匹配）；全库口径见 `tasks/outputs/reward-audit/`。

数据来源 `tasks/tools/tool_attribution.py`（随本包一起重新生成）。判定顺序：
worker 自己写在候选文件里的 `generator` 字段 → 生成步的 provenance 记录 → 候选批次文件名 →
worker 目录名。**只有前两种算一手证据**，靠目录名判出来的在表里单独标出，请打折看。

## 全部 1364 条通过候选

| 工具 | 通过条数 | 有一手证据 |
|---|---:|---:|
| mpnn/rosetta（非生成式） | 767 | 27 |
| boltzgen | 516 | 24 |
| 未标注 | 81 | 0 |

## 只看生成式工具到位之后（run 日期 ≥ 2026-10-09）：1364 条

| 工具 | 通过条数 |
|---|---:|
| mpnn/rosetta（非生成式） | 767 |
| boltzgen | 516 |
| 未标注 | 81 |

「未标注」的 81 条按 run 拆开：

| run | 条数 |
|---|---:|
| `20261015-mzb1-vhh-sft-wave1-002` | 19 |
| `20261015-phhy-vhh-sft-wave1-002` | 16 |
| `20261015-hsa-d2-vhh-sft-wave1b-001` | 12 |
| `20261015-epo-vhh-sft-wave1b-001` | 6 |
| `20261015-cep164-ntd-vhh-sft-wave1-002` | 5 |

这些 run 都在生成式工具到位之后，但候选文件的 `generator` 字段、生成步 provenance、
候选批次文件名和 worker 目录名里都没有留下一手工具记录，所以不替它们下结论；
逐条的归据证据等级见 `tool-chains.tsv`。


## 但要小心：worker 目录名不等于产出工具

（以下两条是 2026-10-13 全库排查时的历史示例，用来说明目录名≠产出工具；不一定属于本包范围。）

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
| 本包（10-16） | 1364 | 生成式时代 1364 条；在可归因到生成式工具的 516 条候选里，BoltzGen 占大头（516 条） |

结论：本范围内通过最多的是 **mpnn/rosetta（非生成式）**（767/1364 条）；在可归因到生成式工具的 516 条候选里，BoltzGen 占大头（516 条）。
逐条证据见 `tool-chains.tsv` 与 `candidates/` 每张卡片的工具调用链。

