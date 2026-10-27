# 交接：当前状态（2026-10-27 05:42 收工）

> 用户 05:40 叫停；scheduler 与 klrk1 agents 已停止，无后台进程。
>
> **舰队最终**：cfl1 / cep164 / gsn / isg15 完成；dcx（3/6）与 klrk1 为部分；
> hla-e / cxcl13 / her2-d4 / bcma 未跑。累计 122 pass / 102 fresh /
> 26.47 GPU-h / **153 条轨迹（目标 2000）**。
>
> **恢复**：`PYTHONPATH=src python3 tasks/tools/launch_fleet10.py --wave 20261026
> --start-at hla-e --timeout-seconds 7200`；dcx / klrk1 需要补跑时单独指定。
>
> **Reward**：Phase 1 10 靶全 ambiguous；停止 universal binding gate；
> V4 verdict 继续做唯一门，`lab verify` 只做 advisory。
>
> **论文**：AWS/MSKCC agent-guided nanobody 已存
> `docs/literature/agent-guided-nanobody-2026/`（README + lessons）。

项目入口与运行方式见 `README.md`；架构见 `src/README.md`；agent 提示词见
`docs/prompts/lab.md`。这份只记当前状态与下一步。

## 正在干什么（最高优先）

**mosaic 工具接入（agent 工具面的第 5 个生成器）**——目前卡在环境依赖的最后一步。

- 源码：`assets/sources/mosaic/`（escalante-bio/mosaic, commit `1eb4af646558`,
  多目标梯度 binder 设计框架，JAX）
- venv：`assets/sources/mosaic/.venv/`（jax[cuda12] + mosaic + equinox + boltz fork
  + torch 2.14.1+cpu + rdkit 已装）
- Boltz-2 权重：`assets/models/mosaic/boltz/`（boltz2_conf.ckpt 2.2GB + aff 2.0GB
  + ccd.pkl 待补，从 boltz.live 不可达需从 HF 下载）
- **卡点**：`numba` 版本不兼容（报 `numba._version` 不存在）。用户手动装依赖已到
  极限，建议让用户跑 `cd assets/sources/mosaic && ~/.local/bin/uv pip install -p
  .venv/bin/python numba --link-mode=copy`，然后依次看报错补装直到 `load_boltz2`
  输出 OK。也可能 rdkit 重装后 numba 需要升级。
- **环境变量**：`MOSAIC_CACHE_DIR` 需指向我们的权重目录；代理 `http://127.0.0.1:7890`
  （Clash VPN，用户手动启停，公用服务器只在需要时用）
- **装好后写适配器**：`src/lab/tools/mosaic.py`，VHH CDR 优化模式（框架固定 +
  CDR X 标记 + Boltz-2 composite loss + simplex_APGM），参考
  `assets/sources/mosaic/examples/esmfold_vhh.py`（mosaic 官方 VHH 示例）和
  `src/lab/tools/bindcraft2.py`（最新的生成器适配器模式）。VHH 模板 =
  种子 binder 序列，CDR 位点从 target spec 的 cdr_positions 获取。

## 前面重点做了什么（近 48 小时，按时间线）

### 1. 50-靶点批量筛查（V2 规则下）

- 963 评估 / 14 pass / **2 个靶点通过**（cfl1、cep164-ntd）
- 冷启动通过率 ~0%（48 个无历史靶点全零）
- 种子证据分级是"好做"的最强单变量预测器：全部 6 个 T1/T2 都有真实复合物种子
- 报告：`tasks/reports/lab-batch50-report-20261025.md` + 数据附录
  `tasks/reports/batch-screen-50-20261025.md`
- 靶点分级：T1×2 / T2×3 / T3×1 / T4×18 / T5×24 →
  `tasks/reports/target-selection-and-reward-20261025.md`

### 2. Reward V4 从第一性原理校准（6 轮报告 + 实现 + 实战验证）

**发现**（数据驱动，非观点）：
- iphob≥45 无文献依据 + isg15 真实 binder 26.09 被杀 + gsn 刚性界面数学上限 28.57
- 33 个 SAbDab VHH 复合物跑协议：31/33 被 Stage-I 拒绝（ipTM 中位 0.15）
- binder MSA 模式召回 2/33→16/33，decoy 12/12 全拒（两模式）
- Adaptyv 湿标签子面板：iphob-only 失败 2/3 是真 binder（2:1 召回/精度比）

**V4 实现**（164→175 测试全过）：
- `src/biology/reward_v4.json`：iphob 从硬门降为 advisory（测了报了不挡门）
- `src/biology/predict.py`：`target_binder` MSA 模式（seed 评估用，de novo 保持
  target 模式保 Adaptyv 特异度）
- `src/settings.py`：spec `reward_ruleset: "v4"` 选择 + 锚定卡接线
- `calibration/anchors/`：10 靶点 per-target 锚定卡（isg15 全 3 指标 separating，
  阈值 0.23/0.05/0.044）
- 10 靶点 spec 已激活 v4：`targets/{cfl1,cep164-ntd,dcx,gsn,isg15,klrk1,hla-e,
  cxcl13,her2-d4-fragment,bcma}/target.json` 各加了 `reward_ruleset: "v4"`

**V4 首战（10 靶点）**：
- 通过靶点 2/10 → **5/10**；厚 pass 2 → **9**（gsn 复活的 cand-20e90b pDockQ2
  0.86 全库最厚）
- 有效独立数 2.2 → 5.9（cep164 锚定过松 35 pass 但 eff_ind 1.83，三指标如实报出）
- 未通过的 5 个靶点 V4 下全零——没有放水
- 报告：`tasks/reports/v4-field-comparison-20261026.md`

### 3. Agent 工具面扩张（+3 工具）

| 工具 | 状态 | 要点 |
|---|---|---|
| **esmfold2** | ✅ 上线 | base300M fp32（6B 版 4090 装不下），~2 分钟/候选，
  distogram 派生界面指标，独立 venv `assets/envs/esmfold2/` |
| **bindcraft2** | ✅ 上线 | 契约验证通过（gsn 冒烟 20 轨迹→1 接受，真 VHH 序列，
  i_pTM 0.79）。适配器 `src/lab/tools/bindcraft2.py`。注意：trajectory PDB 是
  抗原骨架+聚赖氨酸标签（设计中间态），不要当候选读；真 binder 在 3_Ranked/ |
| **mosaic** | 🔶 环境最后一步 | 源码+权重+大部分依赖就位，numba 卡住 |

提示词已更新：生成器 5 个 + 正交预测器 2 个（chai 全预测 / esmfold2 快速分诊）。

### 4. 系统工程修复

- DSH key 轮换问题：profile `apiKeyEnv` 改为 `DAWNFM_API_KEY`（旧
  DEEPSEEEK_API_KEY 已死）
- Clash VPN 按需启停（公用服务器，环境变量代理 `http://127.0.0.1:7890`）
- ColabFold MSA fetch 加了 429 退避 + 串行锁

## 怎么审计

1. **代码审计**：`git log --oneline -30` 看最近提交；关键提交：
   - `019964c` V4 核心（双 MSA + advisory + ruleset 选择）
   - `c70b5d1` V4.1 锚定层（derive_anchors + settings 接线）
   - `8a441a4` 10 靶点 V4 激活
   - `853c379` esmfold2 工具
   - `cc6fb44` bindcraft2 工具
   - `648b563` bindcraft2 物化修复（gemmi CIF 规范化）
2. **数据审计**：
   - V2 vs V4 重判：`tasks/reports/reward-v4-research-round5-20261025.md`
     （29 翻转，gsn/isg15 翻转与证伪数学精确吻合）
   - Adaptyv 精度：`tasks/reports/adaptyv-v4-precision-20261026.md`
   - 面板数据：`calibration/affinity-panel/affinity-metrics.csv`（33 复合物）
   - 锚定卡：`calibration/anchors/*.json`（10 靶点 × 2 MSA 模式）
   - 实战 V4 campaign：`runs/20261025-v4-{target}-001/`（10 个 campaign）
3. **测试**：`PYTHONPATH=src assets/envs/biology/bin/python -m unittest
   discover -s src/tests`（175 项）
4. **宪法合规**：V2 reward 原文件未动（reward.json 不变）；journal 追加式；
   V4 是 spec 字段选择（`reward_ruleset: "v4"`），缺省=v2（历史逐位不变）

## 下一步（按优先级）

1. **mosaic 环境收尾 + 适配器**（正在进行）——装好后参考 esmfold_vhh.py 示例写
   `src/lab/tools/mosaic.py`，注册进 lab_registry + CLI + 提示词 + 测试
2. **bindcraft2 首个实战 campaign**——用 V4 规则在 gsn 或 isg15 上跑（锚定阈值
   + binder MSA + bindcraft2 梯度设计的三合一验证）
3. **教授报告 V4 章节**——数据全在 round 1-6 报告 + 实战对比 + Adaptyv 精度
4. **V4.2**：decoy 库扩到 30-50 骨架/靶点（当前仅 2 个 7D12/VHH2），重新推导
   锚定卡收紧 cep164（当前 ipSAE 0.32 偏松）
5. **bcma 的 binder MSA 模式 campaign**（AF3 盲种子靶点，锚定层无效，需要
   target_binder MSA 模式的任务书）
6. **Mosaic-3D**（多状态蛋白设计）：与 mosaic 不同项目，是否接入等 mosaic
   本身验证后决定

## 关键约束提醒（AGENTS.md 精神）

- Reward 固定 = V2 原文件不动；V4 通过 spec 字段选择（版本化、可回退）
- Journal 是唯一事实源（agent 的 summary prose 不是——gsn 总结归因错误是教训）
- 反自欺红线：锚定阈值只从 decoy 零分布 + 种子锚点推导，campaign 候选永不进公式
- HF 离线：容器内不联网；宿主经 hf-mirror.com
- GPU 锁：flock 5+1 是 8 卡正确尺寸
- 工具面纪律：生成器随便加（"生成是假设不是通过"），预测器以正交第二意见形式加
