# 2026-10-15 批次基线（sft-wave1 / sft-wave1b）

这份文件固定一个数：**后续任何 arm（harness 改造、连接层、提示词改动）都要和它对表**。
口径是 `fleet.summarize` 的计数规则（未完成的 reward panel 跳过不短算，候选按
`sequence` 去重、无 `sequence` 时按 `id`），所以 episode 的 `submitted/evaluated/passed`
和这里的数字可以直接比。

## 计数对象

- 标签 `sft-wave1` 与 `sft-wave1b`，`run.json.status == completed`。
- **55 个 run / 55 个 site**（`sft-wave1` 23 个 + `sft-wave1b` 32 个），逐站点见表末。
- 合计：**submitted 14063 / evaluated 13002 / passed 905（6.44%）**，口径见下节「计数规则修正」。

## 批次配置（对表时必须一致）

| 项 | 值 |
|---|---|
| 派发 | wave1 57 unit、6 主机 × 2 lane；wave1b 复跑未完成站点 |
| 每个 run | `--workers 2 --hours 3.0`，`--gpus 0..7`（同机两 lane 共享 8 卡） |
| backend / 模型 | `codex` / `deepseek-v4.1-flash`（codex 0.158.0） |
| `history_mode` | **`all`**（容器内可见 `runs/`，agent 可读历史候选） |

## 状态账

| 标签 | run 总数 | completed | failed | incomplete | timeout |
|---|---:|---:|---:|---:|---:|
| `sft-wave1` | 104 | 23 | 77 | 2 | 2 |
| `sft-wave1b` | 35 | 32 | 3 | 0 | 0 |

## 三条必须一起读的口径警告

### 计数规则修正（2026-10-16，`fleet.tally`）

原 `fleet.summarize` 按 `rglob` 的目录遍历顺序去重：一个 run 里**同一个候选 id 被多个 panel
测过、且判定不同**时，留下的是文件系统先列出的那一个。实测 `20261015-rfk-vhh-sft-wave1-002`
有 **13/228** 个 id 属于这种情况，同一个 run 因此可以报出 82 / 85 / 86 三种通过数。
现改为**取最有信息量的判定**（`pass` > `fail` > `incomplete`，`incomplete` 只表示"没判定"），
计数与遍历顺序无关，`fleet.summarize` 与 `src/env/episode.py` 共用同一个 `fleet.tally`。
修正后本表合计由 891 变为 **905**，移动的 5 个站点：`rfk` 82→86、`il20-il20ra` 24→28、
`cep164-ntd` 87→90、`hsa-d2` 31→32、`phhy` 20→21；`evaluated` 由 12831 变为 13002
（原本"先看到 incomplete"的 id 现在按另一 panel 的 `fail` 计入已评）。
**本表与 arm 的 `python -m env results` 现在同口径。**

1. **端点故障（当时最大的混淆项）**：10-15 有 **59 个 run** 在
   `deepseek-v4.1-flash` 上撞到 `invalid_request: The reasoning_text in the thinking mode
   must be passed back to the API`，其中 41 个直接判 failed。`stderr.log` 同时出现
   `failed to record rollout items: thread … not found`。这解释了 wave1 里 77 个 failed
   的绝大部分——是网关/协议问题，不是科学或工具失败。跨批次比 `failed` 数之前先看这个。
2. **`history_mode=all`，基线的一部分分是"复测历史候选"挣来的**：按 worker 产物里
   带 `reuse*` 命名的文件/目录数做存在性信号，55 个 run 里 38 个有该痕迹；`arc-nl` 最极端
   （2896），其 summary 自述 **189 条 15/15 中 132 条是历史候选复测**、本 run 新建 93 条。
   因此 `passed` 不等于"三轮 3 小时能从头设计出多少"：真要和冷启动 arm（`--history none`）
   比，必须把复用部分拆出来（`rfk`、`cfl1`、`bcma`、`cep164-ntd` 等 reuse 信号为 0 的站点
   才是干净对照）。
3. **基线跑在 10-15 的代码上**：`d4015cd` 的两段式 funnel（Stage I 短路）之后，"Stage I 未过"
   且"PyRosetta 指标缺失"的候选由 `incomplete` 变成 `fail`，`evaluated` 可能略微上升；
   **`passed` 语义没变**（15 条硬 AND，短路只跳过不可能翻盘的阶段）。`run.json` 里
   `source_sha256` 记录了基线当时的 src 指纹，需要严格复现时可对照。

## 另一条值得记住的观测：completed ≠ 有产出

55 个 completed run 里有 9 个 `submitted` 接近 0（`il22`、`il4-il4ra` 完全为 0；`hnmt` 1、
`mphosph8-cd` 1、`il3-germinal` 15、`her2-d4-fragment` 14、`il6` 41、`pdl1` 55、
`lag3-d34` 49）。抽查 `il22`：3 个 session 全部 `turn_state=completed`、无 truncation，
但 `workers/` 下**一个 reward-report 都没有**——agent 探索满 3 小时却没把候选送进评分。
这类 run 的 GPU 时间没有换成任何可评证据，是"过程是否 make sense"要盯的一类。

## 对表用的站点

首个 arm（`tasks/outputs/rsi/wave1-repro-a|b/`，label `repro-wave1`）选了 4 个站点，
覆盖"重度复用 / 干净高信号 / 干净中信号 / 零通过对照"四档：

| 站点 | 基线 passed | 基线提交 | reuse 信号 | 为什么选它 |
|---|---:|---:|---:|---|
| `arc-nl-vhh-exploration` | 189 | 318 | 2896 | 全批最高通过率，且复用路径最重（189 里 124 条本 run 新建、65 条历史复测） |
| `cfl1-vhh-exploration` | 122 | 444 | 0 | 干净，444 条全部本 run 新建，无复用 |
| `rfk-vhh-exploration` | 86 | 228 | 0 | 干净，仅 2 条复用 |
| `lyz-vhh-exploration` | 0 | 148 | 4 | 零通过对照：若突然大量通过说明评分链出问题 |

复用拆分用 `tasks/tools/reuse_split.py`（逐候选读 panel 的 `request.json` 序列，
按站点内时间序判定"此前是否已出现过"），四个站点基线的实测：

| 站点 | submitted | passed | 复用提交 | 复用通过 | 本 run 新建通过 |
|---|---:|---:|---:|---:|---:|
| `arc-nl` | 318 | 189 | 99 | 65 | **124** |
| `cfl1` | 444 | 122 | 0 | 0 | **122** |
| `rfk` | 228 | 86 | 2 | 1 | **85** |
| `lyz` | 148 | 0 | 1 | 0 | **0** |

这张表才是对表的真正基线：`cfl1`/`rfk` 干净，`arc-nl` 有三分之一强是复测。

## 对表可信度：arm 和基线到底差哪些代码

比 `run.json.source_sha256` 逐文件指纹（arm 用 2026-10-16 的工作树，即 commit `584a272` + 未提交的文档改动）：

| 站点 | 基线 commit | prompt 模板 | `src/` 差异 | 其它差异 |
|---|---|---|---|---|
| `arc-nl` | `d4015cd` | `fd5590eb`（同 arm） | 仅 `src/README.md`、`src/recording.py`、`src/tests/test_recording.py` | 无 |
| `cfl1` | `d4015cd` | `fd5590eb`（同 arm） | 同上 | 无 |
| `rfk` | `d4015cd` | `fd5590eb`（同 arm） | 同上 | 无 |
| `lyz` | `e30cd6b` | `9c791f00`（**旧模板**） | 同上 | `prompts/main.md` 也不同 |

读法：**四个基线里三个（arc-nl / cfl1 / rfk）与 arm 的 reward 链、工具注册表、提示词模板完全一致**，
唯一差异是 `src/recording.py`（会话截断判定，跑在 episode 结束之后，改不了候选数）与两份文档/单测。
所以这三个站点的对表是同口径的；`lyz` 是旧模板，只能当趋势参考。

另有一处环境差异要记住：arm 看到的是 **207 个 site 的面板**（基线当时 57 个），
`targets/` 下多出 4263 个文件。它抬高的是"主智能体读到无关靶点材料"的概率，不是评分口径。

提示词模板在 10-15 当天改过一次：135 个 wave1/wave1b run 里 **103 个用旧模板 `9c791f00`、
36 个用新模板 `fd5590eb`**（wave1b 全部 + wave1 里少数）。跨两个 wave 汇总数字时，
这不是同一个提示词条件下的两组样本。

## 逐站点基线（按 passed 排序）

| site | wave | submitted | evaluated | passed | pass rate | open panels | reuse artifacts |
|---|---:|---:|---:|---:|---:|---:|---:|
| `arc-nl-vhh-exploration` | a1b | 318 | 315 | **189** | 59.4% | 0 | 2896 |
| `cfl1-vhh-exploration` | a1b | 444 | 383 | **122** | 27.5% | 1 | 0 |
| `cep164-ntd-vhh-exploration` | a1b | 291 | 257 | **90** | 30.9% | 2 | 0 |
| `rfk-vhh-exploration` | a1 | 228 | 221 | **86** | 37.7% | 0 | 0 |
| `egfr-vhh-exploration` | a1b | 334 | 311 | **69** | 20.7% | 0 | 88 |
| `bcma-vhh-exploration` | a1b | 390 | 390 | **68** | 17.4% | 1 | 0 |
| `idi2-vhh-exploration` | a1b | 127 | 119 | **48** | 37.8% | 0 | 4 |
| `ctla4-vhh-exploration` | a1b | 412 | 369 | **36** | 8.7% | 0 | 0 |
| `hsa-d2-vhh-exploration` | a1b | 104 | 104 | **32** | 30.8% | 0 | 113 |
| `il20-il20ra-site` | a1 | 146 | 124 | **28** | 19.2% | 1 | 0 |
| `phhy-vhh-exploration` | a1 | 170 | 165 | **21** | 12.4% | 0 | 73 |
| `cd28-vhh-exploration` | a1b | 330 | 313 | **18** | 5.5% | 0 | 2 |
| `epo-vhh-exploration` | a1b | 138 | 133 | **17** | 12.3% | 0 | 1 |
| `il4ra-vhh-exploration` | a1 | 399 | 389 | **17** | 4.3% | 0 | 0 |
| `isg15-vhh-exploration` | a1 | 157 | 139 | **16** | 10.2% | 0 | 55 |
| `il20-il20rb-site` | a1 | 255 | 251 | **10** | 3.9% | 1 | 1 |
| `gsn-vhh-exploration` | a1b | 145 | 143 | **8** | 5.5% | 1 | 364 |
| `ox40-vhh-exploration` | a1 | 466 | 403 | **7** | 1.5% | 1 | 509 |
| `pmvk-vhh-exploration` | a1 | 125 | 125 | **6** | 4.8% | 0 | 0 |
| `cd86-vhh-exploration` | a1 | 77 | 76 | **4** | 5.2% | 0 | 0 |
| `cd9-ec2-vhh-exploration` | a1b | 234 | 234 | **4** | 1.7% | 0 | 0 |
| `il2-vhh-exploration` | a1b | 628 | 536 | **4** | 0.6% | 0 | 419 |
| `cfh-vhh-exploration` | a1b | 433 | 323 | **3** | 0.7% | 1 | 4 |
| `il15-vhh-exploration` | a1b | 462 | 433 | **2** | 0.4% | 7 | 0 |
| `4-1bb-vhh-exploration` | a1 | 458 | 442 | **0** | 0.0% | 1 | 0 |
| `bace1-vhh-exploration` | a1b | 62 | 61 | **0** | 0.0% | 0 | 304 |
| `caix-catalytic-vhh-exploration` | a1b | 125 | 125 | **0** | 0.0% | 0 | 463 |
| `cd16a-vhh-exploration` | a1 | 592 | 592 | **0** | 0.0% | 4 | 0 |
| `cd38-vhh-exploration` | a1 | 224 | 224 | **0** | 0.0% | 0 | 67 |
| `cd40-vhh-exploration` | a1 | 95 | 95 | **0** | 0.0% | 0 | 154 |
| `cd47-vhh-exploration` | a1b | 533 | 520 | **0** | 0.0% | 0 | 0 |
| `cdkn2a-vhh-exploration` | a1b | 547 | 525 | **0** | 0.0% | 0 | 115 |
| `fgf2-vhh-exploration` | a1b | 215 | 214 | **0** | 0.0% | 0 | 8 |
| `fxn-vhh-exploration` | a1b | 221 | 209 | **0** | 0.0% | 0 | 4 |
| `gmcsf-vhh-exploration` | a1b | 184 | 183 | **0** | 0.0% | 1 | 2 |
| `her2-d4-fragment-vhh-exploration` | a1 | 14 | 0 | **0** | 0.0% | 0 | 9 |
| `hnmt-vhh-exploration` | a1 | 1 | 0 | **0** | 0.0% | 0 | 0 |
| `il13-vhh-exploration` | a1b | 252 | 234 | **0** | 0.0% | 0 | 0 |
| `il18-vhh-exploration` | a1b | 199 | 190 | **0** | 0.0% | 0 | 1 |
| `il1b-vhh-exploration` | a1 | 308 | 298 | **0** | 0.0% | 0 | 3 |
| `il21-vhh-exploration` | a1 | 102 | 102 | **0** | 0.0% | 0 | 1 |
| `il22-vhh-exploration` | a1b | 0 | 0 | **0** | - | 0 | 9 |
| `il3-germinal-site` | a1b | 15 | 0 | **0** | 0.0% | 0 | 6 |
| `il33-vhh-exploration` | a1 | 419 | 376 | **0** | 0.0% | 0 | 3 |
| `il4-il4ra-site` | a1b | 0 | 0 | **0** | - | 0 | 0 |
| `il6-vhh-exploration` | a1b | 41 | 0 | **0** | 0.0% | 0 | 1 |
| `lag3-d34-vhh-exploration` | a1 | 49 | 0 | **0** | 0.0% | 0 | 0 |
| `lif-vhh-exploration` | a1 | 0 | 0 | **0** | - | 7 | 0 |
| `lyz-vhh-exploration` | a1 | 148 | 148 | **0** | 0.0% | 0 | 4 |
| `mphosph8-cd-vhh-exploration` | a1b | 1 | 0 | **0** | 0.0% | 0 | 5 |
| `pd1-vhh-exploration` | a1 | 521 | 483 | **0** | 0.0% | 2 | 0 |
| `pdl1-vhh-exploration` | a1b | 55 | 0 | **0** | 0.0% | 0 | 0 |
| `tigit-vhh-exploration` | a1b | 269 | 252 | **0** | 0.0% | 1 | 127 |
| `tim3-vhh-exploration` | a1 | 659 | 532 | **0** | 0.0% | 1 | 0 |
| `vwf-a1-vhh-exploration` | a1b | 941 | 941 | **0** | 0.0% | 5 | 7 |
| **total (55 sites)** | | **14063** | **13002** | **905** | **6.44%** | **38** | |
