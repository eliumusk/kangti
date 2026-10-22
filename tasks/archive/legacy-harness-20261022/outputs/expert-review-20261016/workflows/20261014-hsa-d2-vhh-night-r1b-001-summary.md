**两条路线都跑完并正常收尾**（无 running 子会话、无遗留 GPU 进程，`nvidia-smi` 全部回到 1 MiB；最后一批评分于 07:24 UTC 结束，未超过 07:00 UTC 起新批次的规则）。

**本批做了什么**
- 2 个原生子智能体并行，各写自包含 `task-01.md`，用 `src/generate.py` / `src/tools.py`，未跑嵌套 Codex，未用 AF3 预测回填设计结构；reward 走 3 个全局 flock 槽（`workers/_shared/slot_reward.sh`），全程用 `failed_rules` 驱动再设计。
- 共用起点证据摘要：`workers/_shared/EVIDENCE-r1a.md`（R1A = `runs/20261014-hsa-d2-vhh-night-r1a-001`，只读）。跨 run 关键机制：`src/biology/predict.py::prediction_input` 只把序列喂给 AF3（`templates=="none"`），**ipTM/ipSAE/pDockQ2 是序列驱动**，姿态只能影响 `sc_rmsd`。
- 本 run 实评 **29 条候选**（A 14 / B 15），另有 2 条流程失败，汇总表 `workers/orchestration/scored-candidates.csv`（31 行，按 `reward.json` 冻结阈值重算，不采信自报分数）。

**结果：5 条 15/15，其中 4 条是本 run 新设计**
| 候选 | 来源 | sc_rmsd | ipTM | ipSAE | shape | hyd |
|---|---|---|---|---|---|---|
| `g4_p004_S104A_K108D` | A 新设计 | 2.16 | 0.89 | 0.809 | 0.68 | 47.83 |
| `v2_p004_S104A_K108L` | A 新设计 | 2.87 | 0.89 | 0.802 | 0.66 | 50.00 |
| `gB_ctrl012_S100A-G55A` | B 新设计 | 2.11 | 0.88 | 0.779 | 0.60 | 50.00 |
| `pF_m2004_G55A-S100C` | B 新设计 | 1.74 | 0.89 | 0.794 | 0.61 | 52.94 |
| `reuse_graft2_K108D` | **历史复用**（R1A 已建结构，本 run 首次评分） | 2.12 | 0.90 | 0.814 | 0.71 | 50.00 |

- 证据：`workers/track-a-generative/reward-v2b/`、`reward-reuse/`；`workers/track-b-conservative/reward-pB/`、`reward-pF/`（各含 `metrics.json` 与逐候选结构）。逐条复核见两份 `result.md` 与各自 `scored-candidates.csv`。
- 两条关键发现：**`K108` 是第二个可用嫁接位点**（`S104A` + `K108{D,L}` 把 R1A 的 14/15 顶到 15/15）；**「先补一个容错 A/C 替换把 `interface_shape_comp` 抬过 0.6」可复现**（0.57→0.60、0.58→0.61，解掉 R1A 遗留的两条 shape 边界）。
- 路线 A 的生成式证据：真跑了 BoltzGen 姿态锚定 inverse-folding 三轮（宽 17 位 / 各 2 位掩码，每次 32 条）。**掩码越窄共识越收敛**：2 位掩码下 32/32 一致给出 `108→D`、`104→{G,S,A}`，从未提议 `104→V/L/I/M`，与 reward 实测完全吻合。原始整链生成输出未送评（属已确认负家族，理由与日志在 `result.md`）。

**未通过的指标（如实保留）**
- `g4_p004_S104A_K108D_G55A` = 14/15，只卡 `interface_hydrophobicity` 40.91（叠 `G55A` 反而把 hyd 拉低）。
- `pG_m2004_G55A-S100T` = 14/15，只卡 `interface_shape_comp` 0.57（差 0.03；同基座补 `S100C` 才到 0.61）。
- `pF_ctrl012_G55A-Y109F` = 13/15，卡 `surface_hydrophobicity` 0.42（>0.4）与 `interface_hydrophobicity` 44.44。
- **已确认负家族（本批实测约 11 条，全部 `ipSAE→0`）**：`G55/G56/S100` 上的 `V/L/I/M` 替换、以及 `G55A+*`/`S100A+*` 双点——同父本的 A 版本却过门。统一崩签名 `ipSAE 0.000` + `ipTM 0.1–0.2` + `sc_rmsd 17–63 Å` = 该序列不被 AF3 认作这个界面；**hyd/shape 在识别崩塌时无判别力**（有候选 shape 0.69 / hyd 65.6 仍然崩）。单/双点可用，再叠第三个点多为 5–9/15。
- ProteinMPNN 窄位点低温挖掘 96 条对 `interface_hydrophobicity` **零收益**；`interface_shape_comp` 与设计结构无关（算在 AF3 预测复合物 relax 后），改它只能改序列。
- 两条 15/15 余量很小：`gB_ctrl012_S100A-G55A` shape 恰 0.60、`pF_m2004_G55A-S100C` `surface_hydrophobicity` 恰 0.40。

**未评分 / 环境问题**
- GPU lease 饥饿：8 把 lease 有 7 把被 util 0% 的批次长期占着，唯一空闲卡的 free < 20000 MB 阈值。A 的 `reward-g6`（12 条 `S104A+K108{E,T,N,Q}` 等）等 60 分钟未拿到卡后终止；B 有 **42 条已建好未评分**候选（`reward-pD/pA/pB/pR2a/pR2b/pE`）。结构都已先于评分存在，可用同一份 candidates 文件 + 同一 `--output` 续跑。

**下一步建议**
- 补跑 `S104A+K108{E,T,N,Q}` 与单点 `K108{E,N}`，并把 `K108{X}` 铺到另两条血统（`hotspot_y32_s30v`、`m2_m004__m004b__mpnn-004`）；`S104A+K108{X}` 谱系可全枚举，但**不要再叠第三个点**。
- 零余量 15/15 需找 shape 0.63–0.65 的替代解；`ctrl012+G55A` 基座不要用 `S100C`/`S100T`（实测都崩）。
- hyd 边界改走「未测过的极性界面位点单点 A/S/T/C」或「把界面极性残基换 A/G 缩小分母」，并优先补回 `pR2_m2004_wt` / `pR2_mp024_G55A` 父本复评对照。
- 若还要打生成式，先修 lease 池（可释放/独立池），否则候选排队排不上。

所有数字都是**结构筛选证据**（fresh AF3 + PyRosetta，15 条冻结规则），**不是实验结合证据**。