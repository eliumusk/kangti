# AVIDa-hIL6 数据来源

- 数据集：AVIDa-hIL6（FLAb2 结合类子集），573,892 条 alpaca 免疫来源 VHH × 固定抗原人 IL-6，bind/no-bind 二分类标签（高通量筛选，非 SPR）。
- 论文：Tsuruta et al., "AVIDa-hIL6: A Large-Scale VHH Dataset Produced from an Immunized Alpaca for Predicting Antigen-Antibody Interactions", arXiv:2306.03329, https://doi.org/10.48550/arXiv.2306.03329
- 分发仓库：Graylab/FLAb，文件 `data/binding/tsuruta2024avida-hIL6_binary.csv.zip`
  - https://github.com/Graylab/FLAb/blob/main/data/binding/tsuruta2024avida-hIL6_binary.csv.zip
- 许可：CC BY-NC 4.0（https://creativecommons.org/licenses/by-nc/4.0/，见 FLAb `data/README.md` 逐数据集许可表，本目录留存副本 `data-README.md`）。**仅学术研究可用，不能用于商业训练。**
- 本目录文件：
  - `tsuruta2024avida-hIL6_binary.csv`（88 MB，573,892 行数据 + 表头；列：`heavy,fitness`，fitness 1=bind / 0=no-bind）。该文件此前已存在于本机（文件时间戳 2025-05-30），本次任务直接复用。
  - `tsuruta2024avida-hIL6_binary.csv.zip`：2026-10-08 从 GitHub 重新下载用于完整性核对；raw.githubusercontent.com 在本机网络下持续超时/断流（curl exit 92/18），改用 `api.github.com` contents API（`Accept: application/vnd.github.raw`，HTTP/1.1 + 断点续传）。核对结果见 `calibration/panel-prep/README.md`。
  - `FLAb-LICENSE` / `data-README.md` / `binding-README.md`：仓库许可与数据集清单，2026-10-08 经 contents API 下载。

## 数据格式要点（转换依据）

- `heavy` 列是**表达构建体全长**：信号肽 `MKYLLPTAAAGLLLLAAQPAMA` + VHH 结构域 + C 端 6xHis 标签 `HHHHHH`。reward 只接受 VHH 结构域本体，转换时必须剥离两端 flank。
- 573,892 行中 5,811 行 flank 不完整被剔除；剥离后按序列去重得 4,270 条 bind / 34,437 条 no-bind 独立 VHH（抽样脚本 `calibration/panel-prep/convert.py` 实测）。
- 未发现非标准氨基酸字符（剥离 flank 后全部落在 20 种标准氨基酸内）。
- 抗原 hIL6 的构建体边界数据集未随 CSV 给出；与本项目 `targets/il6`（1IL6 NMR 构建体，166 aa，缺成熟 IL-6 N 端 18 aa）是否完全等同需要在正式面板制备时核实（见 panel-prep README 缺口清单）。
