# Kangti reward 通过结果与 workflow 复核包

这是给生物专家复核的只读资料包。

## 口径

- 本包收录 41 条完整 15 项 reward 通过评价行。
- 按 site–序列去重后为 34 个组合：33 个非登记参考候选和 1 个输入参考。
- 通过记录集中在 ARC-NL（32 行）、CEP164-NTD（8 行）和 HSA-D2（1 行）。
- `reward` 是结构筛选协议，不是实验结合/亲和力分类器。HSA-D2 通过候选还存在额外 seed 不稳定性。

## 阅读顺序

1. [passing-index.md](passing-index.md)：41 条记录总索引。
2. [workflows/](workflows/)：通过路线和失败案例路线的靶点专属说明。
3. [candidates/](candidates/)：每条通过评价一份 Markdown 卡片，含序列、15 项指标、设计路径和原始产物链接。
4. [failure-index.md](failure-index.md) 与 [failures/](failures/)：6 个失败/近通过案例。
5. `passing-index.tsv`：简要索引；`passing-results.tsv`：含序列和全部 15 项指标，便于后续表格、统计或导入分析。

## 重要解释

每次正式 `reward` 内部都会执行 ANARCII 编号、fresh AF3、ipSAE、PyRosetta/几何指标和 15 项门槛；不能默认所有候选都有独立的外部 `predict` 调用。文档中明确区分了实际记录和根据记录归纳的 workflow。

原始 run、结构、序列、AF3 结果和 reward 报告均保留在上级 `runs/` 目录中，卡片中的链接指向这些文件。
