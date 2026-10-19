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

## 状态（2026-10-18）

- 面板方案与数据集调研已完成；制备已产出 16 组 step 记录。
- **尚未改过任何阈值**；`src/biology/reward.json` 仍是 V2。
- 已补上"未改动 seed"的两类对照：
  - `tasks/tools/seed_geometry_control.py`：只跑 PyRosetta 几何，不跑 AF3；
  - `tasks/tools/stage1_control.py`：对 pristine seed 跑完整 reward，并重复 3 次。
- 已跑 8 个代表靶点的 Stage I 正对照和 4 个无关支架负对照。重复性 24/24 一致；
  正对照里只有 `isg15` 的 seed 通过 Stage I，其余真实 cognate seed 在 Stage I 失败；
  4 个无关支架 seed 全部在 Stage I 被拒。当前协议表现为**高特异性、低灵敏度**。
- V3 草案（仅离线重判，未启用）：把 `interface_hydrophobicity` 从硬门槛降级为设计偏好。
  全库通过数 1997 → 2672；新增 675 条中，51 条落在 seed 已通过 Stage I 的靶点，
  134 条落在 seed 未通过 Stage I 的靶点，490 条尚缺对照。见
  `tasks/tools/reward_v3_rescore.py` 与 `tasks/outputs/reward-v3-rescore-20261018/`。
- 预注册验收标准见 `v3-acceptance-20261018.md`。**通过率上升不是验收项**；验收项是
  正/负对照灵敏度与误报率、重复性、迁移性和新批次 top-N 富集。
- 下一步：补全全 panel seed 几何分布；对 Stage I 失败的 seed 做 template/binder-MSA
  协议 A/B；按 `eligible`/`provisional`/`uncalibrated` 分层后再跑 V2/V3 配对批次。

### Adaptyv 湿实验校准结果（2026-10-18）

**结论：V3 作为 binding gate 被拒绝。** 详见
`../tasks/reports/calibration-adaptyv-20261018.md`、
`v3-verdict-20261018.md` 与 `v3-ranking-policy-20261018.json`。

- 数据：14 靶点 / 195 nano 设计 / 37 正 / 150 负；已准备 8 靶点 110 设计
  （20 正 / 86 负），留出 3 靶点 40 设计（17 正 / 23 负）。
- V2 协议（no binder MSA）：灵敏度 5.0%、特异度 97.7%；留出集 52.9% / 69.6%。
- 单靶点 90/90 不可达：PDL1 最好 0.500/0.667，PMVK 0.000/0.167，
  IL-7RA 0.429/0.625，Insulin 0.250/0.091，PDGFR 0.333/0.000。
- 靶点特异阈值 5 折交叉验证：训练折强制 90% 灵敏度，测试折特异度 0.04/0.00。
- binder MSA：8 靶点集灵敏度升到 33.3%、特异度降到 67.8%、pooled AUC 反而下降；
  留出 3 靶点 ipSAE AUC 从 0.588 升到 0.670，但特异度 69.6%→60.9%、top-10
  precision 仍是 60%，仍无靶点达到 90/90。不是万能修复。
- 几何规则（8 正 8 负）：正/负各 2 条通过，AUC 0.47–0.59。
- 重复性：12/12 判定一致，连续指标 CV=0%；不是 AF3 随机噪声。
- 留出集 V3 排序 top-25% precision 45.5%（仅验证口径），低于 V2 硬门 56.3%：
  **放宽 reward 会提高通过率，但降低命中率。**

下一步不是继续调阈值，而是：保留完整性硬门，reward 继续逐设计独立计算；新增
binding/affinity-aware 模型；每个目标靶点至少 10 正/10 负后再谈阈值。

### 独立信号追加筛查（2026-10-18）

在 AF3 之外测了 Chai-1 与 Rosetta 界面 dG，结论仍是**没有信号达到准出线**：

- Chai-1 单独 pooled AUC 0.519；与 AF3 ipSAE 集成 0.639；top-25% 54.5%。
- Rosetta dG 留出集 0.634；IL-7RA 上 0.357，PDL1/PMVK 上的 0.703 不迁移。
- 最佳组合 AUC 0.616，top-25% 54.5%，低于 V2 硬门 56.3%。

因此不把 Chai-1/dG 接进 reward 硬门，只保留为诊断字段。详见
`../tasks/reports/calibration-signals-20261018.md`。

排序（target-internal z-score / top-N）只是离线验证口径，不进入生产 reward：
它会让单条候选的分数依赖同批其他候选。生产 reward 必须满足
`reward(single design) == reward(design in batch)`。

V4 的两条轨道（现在可做的逐设计绝对分数；需要新证据的结合判定）见
`v4-reward-proposal-20261018.md`。核心边界：序列先验只在靶点有 ≥100 条独立
湿实验标签时才进入分数；否则只做诊断。
