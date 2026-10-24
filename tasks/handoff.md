# 交接：当前状态（2026-10-24 UTC）

项目入口与运行方式见 `README.md`；架构见 `docs/agent-lab.md` 和
`docs/agent-pipeline.drawio`。这份只记当前状态与下一步。

## 当前版本

生产路径只有 **agent-native lab**：Codex 是唯一搜索算法，`src/lab/` 提供 campaign、
append-only journal、memory projection、可插拔 science tools、固定 evaluator 和 launcher。
不启动子智能体，不设 bandit/三臂/搜索时间预算，不让程序替 agent 选择父代或停止时机。

工具面（16 个平面命令）：inspect/number/design[批量]/sample/predict/reward/doctor/
perturb 八个原子 + boltzgen/rfantibody/iggm/germinal 四个生成器 + audit/peers/
priors 三个只读投影 + chai 正交预测器。**每个新 campaign 的 prompt 自动注入靶点
先验卡**（历史经验蒸馏：主失败轴、路线 ✓/✗、实验台账）。

## 最新实测（2026-10-24）

- **rfk 5+1 flock**：447 评估 / 5 pass（单 agent 基线 +67%）、零 GPU 争用中止、
  三站独立产出（a3 姿态 / a5 CDR3 双突变上位 I101P+P103A / fin 收割 T99A+T110V）。
  报告：`tasks/reports/lab-rfk-flock-20261024.md`。
- **il12b 15/15**（前一晚）：solo 诊断 ipSAE 墙 → a1 框架修复轴推翻墙 → finisher
  单点 T104V 收割。三段接力全由 peers 只读地图驱动。Chai-1 独立确认该界面
  （aggregate 0.657、109 接触对）。报告：`tasks/reports/lab-flock10-20261023.md`。
- **flock 规模结论**：8 卡上 5+1 是正确尺寸（10 站产生 44 个争用中止）；
  宽度换深度、finisher 定向收割是标准形态。

## 工程状态

- 主分支干净；150 项测试全过。今天新增：germinal adapter（迭代式设计，Chai-1 结构
  模型，管道验证通过）、chai 正交预测器、`lab priors`（先验卡 CLI + launch prompt
  自动注入）、audit pass 溯源（pass_attribution）。
- bindcraft2 未接入：归档冒烟本身是失败运行（产物为抗原样序列），输出契约未验证，
  接入前需独立冒烟——记录于 flock10 报告。

## 下一步

1. **先验卡闭环**：下一轮 campaign 观察先验卡是否实际改变路线选择（对照旧报告
   的盲区率）；跨靶点失败原型（ipSAE 是全部 8 个靶点的第一失败轴）值得单独分析。
2. **germinal 预算验证**：单站 16 轨迹（~1.6h）看迭代式设计的产出形态——它是唯一
   与一次性生成范式不同的工具，命中率特征未知。
3. **chai 影子评分**：对历史全部 pass 批量跑 chai，得到"AF3∩Chai 双确认"子集——
   湿实验锚点批次的优先级排序依据。
4. cep164-ntd 的 hydrophobicity trade-off（五靶点报告的遗留假设）或新靶点扩展。

（2026-10-23 的历史实测与当时的下一步已由上方 2026-10-24 版本取代；完整记录见
`tasks/reports/lab-overnight-flat-cli-20261023.md` 与
`tasks/reports/lab-combo-flock-20261023.md`。其中已完成的项：bz7-50 经 chai 正交
验证可用（chai adapter 已上线）；生成器规模纪律已写入任务书模板；先验卡已自动注入
launch prompt。）
