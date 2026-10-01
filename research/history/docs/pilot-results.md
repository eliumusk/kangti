# 真实 PD-L1 两轮管线运行结果

运行目录：`/data/fenyiliu/kangti/runs/pdl1-real-two-round-2026-09-29T082342.688837-0000`

验收：2 轮、每轮 2 个真实子任务、共 4 个不同候选，60 个指标值全部计算完成。累计执行耗时 42.4 分钟。

任务范围：5JDS 中真实 PD-L1 构建体与 KN035 纳米抗体的局部 CDR 改造。每个子任务实际构建至少两个变体，提交一个进行独立评测。

主 / 子 Agent：Codex Astra；Reward：`germinal-af3-live-pdl1-v1-20260929`；执行代码提交：`ab07bb6c4309930aa777f770fc2e526efee9ff7e`。

| 轮次 | 任务 | 提交突变 | 通过率 | 子 Agent 耗时/秒 | AF3 进程耗时/秒 |
|---|---|---|---|---|---|
| 1 | r0-pdl1-cdr1-polar | S29T | 0% | 800.6 | 34.7 |
| 1 | r0-pdl1-cdr3-packing | L108V | 0% | 427.8 | 34.9 |
| 2 | r1-pdl1-cdr1-contact | K27R | 0% | 963.2 | 34.5 |
| 2 | r1-pdl1-cdr3-volume | A114V | 0% | 1254.1 | 34.3 |

运行恢复记录：首次执行在最后一项结果输出时遇到 Broken pipe。四项生物评测已完整落盘；随后 resume 复用了全部成功任务、完成第二轮汇总，没有重新调用 Agent 或重算候选。原始失败事件与恢复日志保留。执行源码已归档到 code-snapshot；终端断连的回归修复在运行完成后单独提交。


## 全部 15 项实算指标

列顺序与上表相同。通过要求来自本次冻结的 Reward；数值仅在展示时做四位小数舍入。

| 指标 | 通过要求 | 候选1 | 候选2 | 候选3 | 候选4 |
|---|---|---|---|---|---|
| sc_rmsd | < 6.0 | 24.35 | 19.5 | 24.54 | 17.25 |
| clashes | < 1 | 0 | 0 | 0 | 0 |
| pdockq2 | > 0.23 | 0.0095 | 0.01 | 0.0093 | 0.0093 |
| external_plddt | ≥ 0.8 | 0.4566 | 0.4497 | 0.4097 | 0.4443 |
| external_iptm | ≥ 0.75 | 0.11 | 0.15 | 0.12 | 0.12 |
| external_ptm | ≥ 0.8 | 0.42 | 0.43 | 0.35 | 0.38 |
| external_pae | < 8 | 19.3347 | 18.6266 | 19.387 | 19.0117 |
| ipsae | ≥ 0.6 | 0 | 0 | 0 | 0 |
| binder_near_hotspot | = True | false | true | true | true |
| cdr3_hotspot_contacts | ≥ 1 | 2 | 5 | 7 | 3 |
| percent_interface_cdr | ≥ 0.5 | 0.6 | 0.375 | 0.5172 | 0.4706 |
| interface_shape_comp | ≥ 0.6 | 0.68 | 0.56 | 0.65 | 0.55 |
| interface_hbonds | ≥ 3 | 7 | 5 | 10 | 5 |
| surface_hydrophobicity | ≤ 0.4 | 0.3 | 0.36 | 0.36 | 0.38 |
| interface_hydrophobicity | ≥ 45 | 30 | 43.75 | 48.28 | 41.18 |

## 第二轮如何使用反馈

这是有上一轮反馈的第二轮，两个任务分别关联同靶标父任务。两父候选均未通过，且15项指标全部可用。S29T的sc_rmsd为24.35 Å，L108V为19.5 Å，两者ipsae均为0，预测置信度及PAE也均失败，因此不能将预测界面差异直接归因于某个替换，更不能把无MSA置信度或局部Rosetta能量解释为结合活性。下一轮继续以5JDS实验结合姿态为结构依据：CDR1方向由增加极性转向保留极性网络并改善热点覆盖与接触埋藏，因为父候选binder_near_hotspot=false、interface_hydrophobicity=30.0%；CDR3方向停止优先缩小侧链，转向保持接触体积和CDR主导的界面，因为父候选percent_interface_cdr=0.375、interface_shape_comp=0.56、interface_hydrophobicity=43.75%。两任务限定不同CDR，优先单点、必要时小组合，均须读取父序列和设计记录、真实构建比较至少两个新变体，再各提交一个不同于父候选的候选。冻结AF3协议及全部15项Reward保持不变，本轮验证完整反馈闭环，不保证获得通过者。

## 复查与复跑

在服务器 `/data/fenyiliu/kangti` 下运行：

```sh
python3 -m kangti run configs/pdl1-live.json
```

每次运行新建目录。配置与输入快照在 run 根目录；主 Agent 计划在 round-*/plan.json；子 Agent 公开轨迹在各任务 attempt-*/control/；结构与设计对比在 work/；AF3 原始输出、FastRelax 结构、ipSAE 表和全部判定在 evaluation/。

## 科学边界

本次完成的是完整计算闭环。AF3 使用全新推理、无 MSA、无结构模板、固定 1 个 seed 和 2 个扩散样本、10 recycles，按原生排序选择最佳样本。Rosetta 使用固定 2026.29 版本默认 ref2015 能量函数、单次 FastRelax 调用（默认 5 repeats，max_iter=200）。这不是完整论文方案复现。

通过率为 0 表示候选没有通过本次固定计算筛选，不表示实验已经证明不结合。论文阈值尚未在本项目构建体/变体上校准；已知结合体的几何对照也可能不满足单项阈值。训练准入关闭，后续应使用已知阳性/阴性和实验数据校准新 Reward 版本。

### 同协议的未改造 KN035 对照

已知结合体也完成全部 15 项实算，通过率 0%；pLDDT=0.4326，ipTM=0.1，ipSAE=0.0，RMSD=16.85 Å。

因此低分不能直接归因于候选替换，当前协议尚不能可靠判别本构建体的真实结合。下一步应先验证加入真实 MSA 后的已知阳性对照，再用独立阳性/阴性集合校准；不能为了让本轮通过而临时降低阈值。

对照原始报告：`/data/fenyiliu/kangti/runs/known-binder-control-20260929/reward-report.json`。对照不计入 4 个 Agent 候选。
