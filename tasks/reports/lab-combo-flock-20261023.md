# 组合实验与 Flock 试点：同日四站 arc-nl 实测（2026-10-23 晚）

四站并发（16:45–18:45）：组合实验 ×1（2h 看门狗）+ flock 三站（1.5h）。同靶点
`arc-nl`，同工具面，同基线（effective_independent 2.42）。工具修复一处
（prompt `--positions` 示例错误，flock agent-1 发现）。

## 一、组合实验（runs/20261023-arcnl-combo-001）

**假设**：结构枚举 × 生成器组合能否把 effective_independent(pass_cdr3) 从 2.42 推过 4.0。

**结果：3.98 —— 差 0.02 未过线（+64%），且看门狗截断时还有 3 个评估在跑。**

| 指标 | 值 |
|---|---:|
| candidates / evaluated | 431 / 398 |
| pass（全 fresh、全唯一序列） | 30 |
| **effective_independent(pass_cdr3)** | **3.98**（基线 2.42） |
| 姿态簇（8 Å） | 7 |
| polish one_shot | 0.50 |
| 工具用量 | reward×134, sample×18, design×13(批量), perturb×4, boltzgen×4, iggm×2, rfantibody×1 |

**路线归因（来自实验结论）**：
- **主力路线 A**（历史 pass pose → twist perturb → MPNN 全 CDR 重采样）：15/30 pass、
  6 个姿态簇——多样性的主要来源是"结构枚举 × 序列重采样"。
- **B3 修复路线**：49 evaluated / 11 pass / 7 unique CDR3 / 5 个 B3 姿态簇；
  单点疏水/表面修复有效，多点修复只产生重复 CDR3（再次验证近邻修补的边际）。
- **生成器直出基本全灭**：BoltzGen 0/16（1 强 near-miss）、RFantibody 0/32（RF 姿态
  不被 AF3 支持）、IgGM cdr-all 0/16、cdr3-only 0/16（后者证伪了"H1/H2 共设计导致
  姿态失败"的解释——干净的对照实验）。额外 scaffold 7xl0/8coh 0/32。
- 看门狗 7200s 截断：16 实验启动 / 9 关闭，3 pending 评估 + 3 running tool run 悬置
  （journal 完整，符合"watchdog 只是运行安全"的语义，但收尾表按已评估口径计）。

**结论**：组合假设**部分成立**——有效独立数 +64%，但增量的主体来自
perturb×重采样（工具组合），不是生成器 backbone（直出几乎全灭；生成器的贡献
在 flock agent-3 以 128 设计的规模兑现，见下）。

## 二、Flock 试点（agent-1/2/3，预分配序列/姿态/骨架三轴）

**核心度量：轨迹独立性 —— 3 站 3 条互不重叠的发现路径（0 共享谱系）。**

```text
cluster 1: 主盆地柔性边缘（agent-1 + agent-2 的 pass 重叠区）
cluster 4: CDR3 逃逸区（agent-1，8 Hamming 之外，含 15/15 严格逃逸者）
cluster 8: 全新 backbone 家族（agent-3 的 bz7-50，BoltzGen 128→64 规模唯一 15/15）
```

| 站 | 认领 | 结果 | 亮点 |
|---|---|---|---|
| agent-1 | 序列轴 | 3 pass，eff 2.03 | 主 motif 外 8 Hamming 逃逸者（pDockQ2 0.76、ipSAE 0.77，厚边际）；1/72 命中率的诚实成本核算 |
| agent-2 | 姿态轴 | 0 新发现 | 教科书负结果：12 twist + 6 tilt 全灭；"几何偏移 >2 Å ≠ 新接触方向"方法论；对照 pass 主动标注 control=true |
| agent-3 | 骨架轴 | 1 pass，one-shot | **bz7-50：seed H11 家族外第一个过门 backbone**（Cα RMSD 10.7 Å、三热点全接触、pDockQ2 0.74、无糖基化模体）；rfantibody 0/96 + near-miss 修复 0/32 的完整证伪链 |

**协调真实发生**：agent-3 总结明确记录"peers 中 agent-1 的 IgGM 直出与 CDR3 嫁接均
0/8，故本轮未用"——通过只读地图避开同伴已证死路线。三站互不模仿、互不共享谱系。

**agent-3 的 bz7-50 是今天最有价值的科学发现**：新 backbone 家族 + one-shot 命中 +
可开发性检查通过。与 combo 的对照说明生成器直出是低命中率高价值的路线
（flock 64/128 设计中 1 个 vs combo 16 设计中 0 个）——**规模是生成器路线的必要条件**。

## 三、合并视角（今日 arc-nl 全部 35 pass）

8 个姿态簇、35 个唯一序列、0 共享谱系。昨日基线：2.15 有效独立数、单盆地主导。
**一天内从"一个强势盆地"到 8 个姿态簇**——来源分别是 perturb×重采样（7 簇中
的主力）、高温 CDR3 逃逸、BoltzGen 新 backbone。

## 四、暴露的问题（下一步修）

1. **iggm adapter 接口缺口**（agent-3 发现）：设计 FASTA 只能从 campaign seed binder
   构造，无法用于生成骨架上的 CDR 重设计——应支持 `--source <generated.pdb>`。
2. **evaluator 拒绝同序列批量提交**（agent-2 摩擦）：24 个同序列姿态探针在预检被拒，
   姿态扫描被迫绕路。候选 content-address 语义应该允许"同序列不同结构"显式注册。
3. **看门狗悬置态**：7 个实验未关闭、3 评估悬置。watchdog 语义正确，但 campaign
   中断后的收尾（audit 视角自动标注"截断"）值得做。
4. prompt 示例错误已修（`--positions` 接受数字范围或 all，不是 `cdr3` 关键字）。

## 五、复现

```bash
PYTHONPATH=src python3 -m lab --root runs/20261023-arcnl-combo-001 audit --history-root runs
PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/flock_trajectory_analysis.py \
  --root runs/20261023-arcnl-combo-001 \
  --root runs/20261023-arcnl-flock-agent1 \
  --root runs/20261023-arcnl-flock-agent2 \
  --root runs/20261023-arcnl-flock-agent3
```
