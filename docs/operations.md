# 运行与发布

## 正式启动

```bash
cd /data/fenyiliu/kangti
./bin/kangti launch configs/campaigns/pdl1.json --deployment-manifest current/deployment-manifest.json
./bin/kangti launch --series configs/series/trajectories-pdl1-v2.json --deployment-manifest current/deployment-manifest.json
```

两条命令分别启动单 campaign 和有上限的串行 series，按需选择一条。进程脱离终端，路径打印到 stdout，PID 在 `launcher.json`。每个 campaign 2 轮，每轮最多 2 个任务，GPU 0/1，8 小时总预算，每任务最多 8 次内部昂贵调用。series 默认 3 个 campaign，最多 96 次内部调用；独立重跑/最终评分额外消耗资源。失败或 Planner 主动停止时 series 不继续。

多抗原过夜配置：`configs/campaigns/il3-overnight.json` 使用 GPU 2/3、1 个区域、每轮 2 个不同方向；`configs/campaigns/il20-overnight.json` 使用 GPU 4/5/6/7、2 个受体接触区域、每区域每轮 2 个方向。两者各 2 轮、8 小时总预算，每任务最多 8 次内部昂贵调用；新增最多 12 个 worker、96 次内部昂贵调用，独立重跑和最终评分另计。沿用当前模型与 15 条门槛，MSA 和输入范围分别冻结；详见 `data/targets/README.md`。`configs/campaigns/exploration-base.json` 是共享策略，不能单独启动。

每个新抗原启动前在安装版本执行 `python -m research.scripts.verify_toolbox --campaign configs/campaigns/il3-overnight.json --gpu 2 --output runs/<new-verification-dir>`；多区域可用 `--target` 选择。通过要求是工具、编号、新 AF3 推理和全部 15 项计算成功，不要求未验证的初始骨架通过生物学门槛。

启动命令与 PD-L1 相同，仅替换 campaign 配置路径。将启动返回的绝对路径记录到 `runs/<night>/cohort.json`：`{"campaigns": ["/data/.../runs/<il3>", "/data/.../runs/<il20>"], "series": ["/data/.../runs/<pdl1-series>"]}`。

`./bin/kangti report --cohort runs/<night>` 按靶点/区域与冻结协议汇总，输出 `comparison.json`、`comparison.md`；可用 `--watch-seconds 36000` 有界刷新 10 小时，全部结束时提前退出。报告区分内部通过记录、独立重跑后通过、去重通过序列、任务障碍和已结束原生会话，不能把重复测量计成多个不同抗体；不同表位也不能直接相加去重计数。它不把原生文件计数声称为 SFT 就绪。

```bash
./bin/kangti status runs/<campaign>
./bin/kangti report runs/<campaign>
./bin/kangti report --series runs/<series>
```

series 的 `state.json` 列出子 campaign，`console.log` 记录调度。campaign 的 report 为方法、会话、重跑证据验收；计算不通过不自动代表工程失败。

2026-10-01 反馈探索使用 `configs/campaigns/{pdl1,il3,il20,il4}-feedback-20261001.json`：依次分配 GPU 0/1、2/3、4/5、6/7。每个 campaign 最多两轮、每轮两任务、5 小时墙钟预算；worker 最长 90 分钟、建议 75 分钟、预留 10 分钟提交，每任务最多 6 次内部昂贵调用。整批最多 16 个 worker、96 次内部昂贵调用，独立重跑/最终评分另计。IL-20 每轮覆盖两个区域各一次；其他抗原每轮两个方向。IL-4 须先通过本页所述真实工具链验证，再启动；三个旧抗原沿用原 target ID 和冻结 Reward，供历史经验检索。实际启动清单以 `runs/feedback-multi-antigen-20261001/cohort.json` 为准。

## 停止与恢复

向 `launcher.json` 的 PID 发送 SIGTERM，等待任务清理。不要用 SIGKILL 作为普通停止手段。恢复使用原 `execution.json` 的源码版本：

```bash
/data/fenyiliu/kangti/releases/<commit>/bin/kangti resume /data/fenyiliu/kangti/runs/<campaign>
```

恢复会保留已完成步骤并重试失败 attempt，墙钟预算不重置。series 也记录固定源码路径。series 的 `--resume-series` 只继续 prepared/running 状态；明确失败/取消的 series 不会自动扩量。不要通过修改历史 config/state 来续预算。

## 发布和目录

开发目录提交且工作区干净后：

```bash
python3 -m scripts.release package --output /tmp/kangti-<commit>.tar.gz
python3 -m scripts.release install --project /data/fenyiliu/kangti --archive /tmp/kangti-<commit>.tar.gz
python3 -m scripts.release activate --project /data/fenyiliu/kangti --release /data/fenyiliu/kangti/releases/<commit>
```

安装命令需在包含该版本 scripts 的 staging/checkout 中执行，或调用已经安装版本的脚本。安装校验路径与哈希；先在安装目录验证，再切换 current。release 不包含运行数据和大型依赖，只链接已有 runs/shared/toolchain。首次迁移要求 runner/series 和项目容器停止。后续切换会检查活跃运行的 execution.json：只有固定到完整、实际 release 路径且哈希一致的任务可继续运行；容器也不得依赖 current 或其他可变源码入口。旧任务使用原版本，新启动使用新版本。没有固定版本记录的活跃任务会阻止切换。切换期间不要并发手工启动未固定版本的开发命令。

首次激活把原平铺源码归档到 `archive/pre-modular-*`，以哈希清单验证；`runs/`、`shared/` 和 `toolchain/` 原地保留。根目录兼容入口链接到 current。后续回退可 activate 已验证的旧 release；首次迁移前的平铺版本保存在 archive，需按其原部署方式恢复，不能当作新 release 直接 activate。

发布 manifest 和 runs 中 code-manifest 管工程版本，configs/releases 管评分实现。发布验证结果存 `runs/engineering-*`，避免再次把运行产物写进生产源码。
