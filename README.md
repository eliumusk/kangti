# Kangti：抗体探索工程

让智能体提出并执行抗体设计方法，通过统一工具获得反馈，再由独立重跑和评分记录结果。当前目标是稳定地产生可追溯的探索轨迹；Reward、工具、策略与数据会通过后续实验持续改进，不要求第一版达到科学上的完美。

## 从这里开始

- [架构与模块职责](docs/architecture.md)：代码怎么分、修改应该落在哪里。
- [开发与扩展](docs/development.md)：添加工具、调整 Reward、接入模型及测试。
- [运行与发布](docs/operations.md)：启动、状态、恢复、版本切换。
- [当前交接](docs/handoff.md)：当前协议、历史运行、迁移边界。

```text
kangti/
  campaign/    探索编排：规划、任务、方法重跑、经验检索
  agents/      模型调用与原始会话捕获
  tools/       工具注册、调用预算、科学工具适配器
  scoring/     独立测量、Reward 规则、协议校验
  records/     输入快照、事件、轨迹、状态和验收报告
  runtime/     进程、容器、GPU 锁、时间预算和版本发布
configs/       campaign、环境、目标、Reward、版本锁与批次规格
prompts/       当前规划/执行提示词
resources/     第三方源码及环境来源记录
scripts/       安装和发布维护入口
research/      诊断实验、历史配置、历史文档与验证记录
tests/        单元/集成测试及合成 fixtures
```

服务器将运行产物与代码版本分开：`releases/<commit>/` 保存版本，`current` 指向当前版本；`runs/`、`shared/`、`toolchain/` 是持久化目录。正式运行固定实际 release 路径，不随 `current` 切换。首次迁移的旧目录保存在 `archive/pre-modular-*`。

## 常用入口

在服务器 `/data/fenyiliu/kangti` 下：

```bash
./bin/kangti doctor
./bin/kangti launch configs/campaigns/pdl1.json --deployment-manifest current/deployment-manifest.json
./bin/kangti status runs/<campaign>
./bin/kangti report runs/<campaign>
```

当前 PD-L1 Reward 维持 v2 的 15 项规则与 target-only MSA。计算过筛、轨迹可用性和实验有效性分别记录；未过筛轨迹仍可用于工程分析和下一轮探索，当前协议不自动准入训练。
