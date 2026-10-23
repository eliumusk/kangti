# il12b 补完者：把 a1 的 14/15 转成 15/15（定向收尾）

flock-10 的 a1（框架修复轴）拿到两条 14/15 候选，全部指标过线、**唯一失败是
`interface_hydrophobicity 43.75 < 45`**，差距 1.25 个百分点。a1 的结构分析显示该值是
"固定 CDR3 paratope 的结构常数"（两条不同 framework 的候选界面残基集合完全相同，
疏水残基恒 7 个：F29/W31/P58/Y59/L101/F102/P103），且 K65/F47/Y60 的局部修补全部证伪。

## 本站任务（a1 的精确交接）

在 a1 的最佳候选 `cand-e202a164606dc7cd` 和 `cand-0c1a6bf7b0a58bed` 基础上，
**只动 CDR 化学**：让一个疏水 CDR 残基进入 4 Å 界面，把 interface_hydrophobicity
推过 45，同时保住已过线的全部其他指标（ipTM 0.85+/ipSAE 0.61+/pDockQ2 0.71+）。

候选策略（按 a1 的界面图谱选择）：
1. CDR 内疏水插入/替换（L101/F102/P103 邻位的 A→V/L/I/F 类增量，或 CDR1/CDR2 内
   界面邻近位点引入疏水残基）——参照 tnf 冷启动的获胜配方（G32A 脂肪族增量 +
   V3T 表面补偿把 surface_hydrophobicity 拉回线内）；
2. 每次只动 1–2 个位点，批量 `sample --positions <CDR范围> --source <a1候选>` 或直接
   手写序列 + `design --input`；
3. 注意 surface_hydrophobicity ≤ 0.4 的另一条门——疏水加进去后要检查表面是否越线，
   必要时用远端补偿突变（tnf 的 V3T 配方）。

## 起点

- 结构：`/data/fenyiliu/kangti/runs/20261024-il12b-flock-a1/artifacts/structures/` 下
  `cand-e202a164606dc7cd` / `cand-0c1a6bf7b0a58bed` 的内容寻址文件（在 a1 的
  journal 的 candidate_registered 事件里能找到精确路径）。
- a1 的界面图谱与全部证据：`/data/fenyiliu/kangti/runs/20261024-il12b-flock-a1/`
  的 `artifacts/agent/final_analysis.json` 与 summary。

## 纪律

- 候选统一注册、统一 `evaluation run`；不动阈值；失败照实记录。
- pass 数不是目标：过门后立即把 audit 三指标写进 conclusion 并停止。
- 1.5h 看门狗。

## 必须完成

1. 至少三轮定向 CDR 化学尝试（允许全部证伪）。
2. conclusion：过门与否 + 三指标 + 若未过门，剩余差距的精确画像。
