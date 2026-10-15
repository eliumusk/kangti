# calibration/ 评估校准

回答一个问题：**15 条结构规则当作"结合"的代理时，什么条件下会错。**

纪律：**只测量，不调阈值。** 阈值动不动由生物专家定，证据在
`../tasks/reports/threshold-evidence-*.md`（复核脚本 `../tasks/tools/control_check.py`）。

## 内容

| 路径 | 内容 |
|---|---|
| `panel-plan.md` | 面板组成方案（2026-10-08）：分层抽样，每层回答什么问题 |
| `plan-20261002.md` | 校准研究计划初版（2026-10-02，历史快照，从 `targets/` 移入） |
| `dataset-survey.md` | 公开数据集调研：许可、标签质量、VHH/Fab 格式、可用性判断 |
| `data/` | 已落地的外部数据集（AVIDa-hIL6、IgDesign-tezepelumab-TSLP），各带许可与 provenance |
| `panel-prep/` | 面板输入制备：`tools.py` 的 `number`/`design` 步骤记录（`call.json`/`invocation.json`/`process/`/`result.json`）与 `convert.py` |

## 状态（2026-10-14）

- 面板方案与数据集调研已完成；制备已产出 16 组 step 记录。
- **尚未跑 reward，也没有改过任何阈值。**
- 卡在专家对 `interface_hydrophobicity ≥45` 的判断上。判断的前置是给每个靶点补"未改动
  seed / 实验复合物"的界面指标对照——`targets/*/seed-complex.pdb` 已就位，只花 PyRosetta，
  不需要 AF3。
