# 生成式工具批次复核包（2026-10-11 终版，gentools-env）

给生物专家的只读资料。本批次目的：按专家建议引入生成式工具（BindCraft2、BoltzGen），验证"生成式路线的候选能否通过我们自己的 15 项 reward 结构筛选"。

2026-10-11 更新：上一版中 4 批"已生成未评分"的候选已全部离线补评完毕，ARC-NL/FXN 两个失败 run 已用修复后的固化配置重跑完成。本版数据是完整的，没有待补项。

## 一句话结论

**两个生成式工具在 6 个抗原上共产出并全部完成 fresh reward 评分 326 条 VHH 设计（BindCraft2 115 条、BoltzGen 211 条），0 条通过全部 15 项规则；生成式候选中 12 条达到 14/15（仅差单项）、4 条 13/15，另有 1 条 PyRosetta 对照 14/15。**

## 总表（仅生成式候选；对照与内置路线另列）

| 抗原 | BindCraft2 | BoltzGen | 备注 |
|---|---:|---:|---|
| CTLA4 | 0（2 条轨迹被工具自筛淘汰） | 4，0/4 | 另有内置路线 17 条评分 |
| FXN | 0（两次轨迹均在 annealing 早退/被拒） | 32，0/32 | 另有 PyRosetta 对照 24 条 |
| TIGIT | 18，0/18 | 42，0/42 | 上批丢失评分已全部补回 |
| ARC-NL | 10，0/10 | 52，0/52 | 含 10-11 两次 run |
| CEP164-NTD | 51，0/51 | 40，0/40 | **8 条 14/15** |
| CFL1 | 36，0/36 | 41，0/41 | **4 条 14/15**、2 条 13/15 |
| **合计** | **115，0/115** | **211，0/211** | **326 条，0 全过** |

逐候选明细：[detail-20261011.tsv](detail-20261011.tsv)（368 行，含对照/内置路线）；复算脚本：[aggregate-20261011.py](aggregate-20261011.py)。

## 近通过候选（最值得专家看的）

全部 12 条生成式 14/15 均来自 BindCraft2 路线，且每个抗原的未过项高度集中：

| 抗原 | 候选数 | 唯一未过项 | 路径 |
|---|---:|---|---|
| CEP164-NTD | 8（两条轨迹的 refold 家族） | `interface_hydrophobicity` | `runs/20261010-cep164-ntd-vhh-gentools-env-001/workers/rescore-20261011/` |
| CFL1 | 4 | `sc_rmsd`（×2）、`ipsae`、`interface_shape_comp` | `runs/20261010-cfl1-vhh-gentools-env-001/workers/bindcraft/scores.tsv` |

13/15 共 5 条（4 条生成式 + 1 条对照）：ARC-NL 的 BoltzGen `arc_20`（差 sc_rmsd + 表面疏水性，20261011 补跑）、CFL1 的 2 条 BindCraft2 + 1 条 BoltzGen、FXN 的 PyRosetta 对照 `fxn_bc2_05`。另有 FXN 对照 1 条 14/15（`percent_interface_cdr`），非生成式产出，仅作参考。

## 失败模式（跨抗原、跨工具一致）

326 条中未过项频次：`external_ptm`/`ipsae`/`external_iptm`/`pdockq2`/`external_pae`（AF3 界面置信度族，各约 9 成候选未过）> `sc_rmsd`（姿态可复现性）> `interface_hydrophobicity`。热点接触、氢键、表面疏水性经常能过。**瓶颈仍是"姿态可复现性 + 界面置信度"，不是序列合法性。** 新信号：CEP164-NTD 的 8 条 14/15 全部只差界面疏水性一项，说明在该靶点上 BindCraft2 已能解决姿态和置信度，卡在单一性质上。

## 工具真实表现与已修复问题

- **BindCraft2**：上一批 ARC-NL 的 `KeyError: 'target'` 已定位并固化修复——根因是 settings 手写了 BindCraft1 风格的 `target_chain: "A"`，而该键是内部链名前缀（默认 `target`），PDB 链字母应走 `targets[].chains`。现在有标准模板 `assets/sources/bindcraft2/settings.vhh.template.json`（只需填 4 个占位），重跑的 ARC-NL 一次通过配置、真实产出 10 条候选。CTLA4/FXN 上轨迹被工具自身置信度筛选淘汰或早退（两个不同批次均如此），属靶点难度而非环境问题。
- **BoltzGen**：固化环境稳定；FXN 上一批"忘传 `--cache` 去连 HuggingFace"的失败已通过容器层 `HF_HUB_OFFLINE=1` 强制消除，重跑 32 条全部顺利评分。
- **评分完整性**：上批因"攒大批次评分撞 3600s 工具超时 + 容器回收"丢了 ~130 条评分，本批已全部离线补回（`tasks/rescore-gentools-20261011.py`，实测 ~127s/候选）；任务文档已改为硬性要求"边生成边评分、每批 ≤16 条"。

## 同靶点路线对照（回答上一批遗留问题 3）

CEP164-NTD 数据现已完整：内置种子重设计路线历史通过 8 条（见 `passing-index.md`），本批生成式路线 0/91。**两条路线的难度来源不同**：内置路线从已验证复合物 pose 出发改序列，sc_rmsd/界面置信度天然容易过；生成式是 de novo 新 pose。这不是生成式工具失效的证据，但说明当前 reward 阈值下两条路线的通过率不可直接比较。

## 需要专家判断的问题

1. 14/15 的近通过候选（特别是 CEP164-NTD 只差界面疏水性的 8 条、CFL1 只差 sc_rmsd/ipsae 的 4 条）在结构生物学上是否仍有湿实验价值？还是这些本来就是硬门槛？
2. 我们的 reward 瓶颈指标（sc_rmsd、ipTM、ipSAE、pdockq2）对生成式候选是否过严？对照：BindCraft/BoltzGen 论文中实验验证成功的 binder，其 in-silico 指标分布与我们阈值的关系如何？（注：阈值本身 pin 自 Germinal 论文的 VHH final filter，见 `src/biology/reward.json` 各规则的 source。）
3. 若阈值确认合理：de novo 路线要提高命中，需要把生成规模从目前的几十条提高到论文量级的数百条轨迹/抗原，用工具自带过滤器富集后再送 reward——是否值得按这个规模投算力？

## 证据路径

- 各 run 总结：`runs/2026101[01]-*-vhh-gentools-env-*/summary.md`
- 补评产物：各 run 的 `workers/rescore-20261011/`（含逐候选 reward-report.json）；补评脚本 `tasks/rescore-gentools-20261011.py`，ARC-NL 候选归一化方法 `tasks/normalize-arcnl-bindcraft-20261011.py`（刚性叠合到实验抗原、A 链不改动、保留原始结构 SHA256）
- 工具固化文档：`assets/sources/bindcraft2/README.kangti.md`、`assets/envs/boltzgen/README.kangti.md`
- 任务指令：`tasks/generative-tools-env-20261010.md`（2026-10-11 已修订：模板化 settings、HF 离线强制、小批量边生成边评分）
