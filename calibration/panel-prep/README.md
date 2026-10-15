# 校准面板转换 spike（2026-10-08）

纯 CPU 数据转换验证：把 FLAb2 AVIDa-hIL6 与 IgDesign Tezepelumab-TSLP 小样转成 reward 候选格式，验证与 `src/tools.py` 输入契约的兼容性。**未跑 GPU、未调用 reward/predict。**

## reward 输入契约（读码确认）

候选 JSON：`[{"id", "sequence", "structure_file"}]`，校验链为 `validate_reward_inputs`（src/biology/operations.py:49）→ `validate_design`（src/biology/measure.py:23）→ `pdb_sequences`（src/biology/structures.py:6）：

- `id`：`[A-Za-z0-9][A-Za-z0-9_.-]{0,79}`（src/utils.py:32）。
- `sequence`：非空、仅 20 种标准氨基酸；批次内序列、id 均不可重复。reward 内部还要求单条可 IMGT 编号的重链/VHH 域（src/biology/numbering.py:11）。
- `structure_file`：**强制必需**，workspace 相对路径、必须存在；PDB 必须单 model、恰好 A 后 B 两链、残基从 1 连续编号、全标准残基、每残基完整主链 N/CA/C/O，且链序列逐字等于 `{A: 抗原链序列, B: 候选序列}`。
- 目标侧输入由 `targets/<target>/target.json` 提供：抗原序列 `chain_sequences.A`、种子 binder、`hotspots`、协议 `measurement_protocol`（AF3 seeds、recycles、diffusion samples、ipSAE 截断、`msa_mode`）与冻结 target-only MSA（`target_msa.path`+`sha256`，no-MSA 协议不得静默忽略已注册 MSA）。

## 转换方案与运行

`convert.py`（stdlib + 项目 biology/numbering 环境；风格仿 src/）：

```bash
# AVIDa-hIL6：剥离表达构建体 flank，分层抽样
assets/envs/biology/bin/python calibration/panel-prep/convert.py avida \
    --count 2 --output calibration/panel-prep/output/avida-hil6-sample.json

# 只保留与 il6 种子（115 aa、Cys22/96 二硫键寄存）兼容、可用 design 等长嫁接的序列
assets/envs/biology/bin/python calibration/panel-prep/convert.py avida \
    --match-length 115 --cys-positions 22,96 --count 1 \
    --output calibration/panel-prep/output/avida-hil6-graftable.json

# IgDesign：HCDR1/2/3 按 IMGT 跨度拼回 Tezepelumab 框架（5J13 C 链 VH）
assets/envs/biology/bin/python calibration/panel-prep/convert.py igdesign \
    --count 2 --output calibration/panel-prep/output/igdesign-tslp-sample.json
```

### AVIDa-hIL6（序列完整，直接可转）

CSV `heavy` 列 = 信号肽 `MKYLLPTAAAGLLLLAAQPAMA` + VHH + `HHHHHH`。剥离后去重：573,892 行 → 38,707 条独立 VHH（bind 4,270 / no-bind 34,437）；5,811 行 flank 不完整剔除，0 条含非标准氨基酸。

### IgDesign（只给 HCDR，框架从参考 PDB 重建）

方案：取 5J13（Tezepelumab Fab–TSLP 实验复合物）C 链 VH 段（122 aa，FR4 尾 `VTVSS` 截断），用固定的 ANARCII 2.0.8 CPU 环境做 IMGT 编号，按跨度 FR1(1–26)/CDR1(27–38)/FR2(39–55)/CDR2(56–65)/FR3(66–104)/CDR3(105–117)/FR4(118–128) 切出框架；变体的 HCDR1/2/3 字符串直接替换对应跨度拼接成完整 VH（长度可变，ANARCII 重新编号处理插入/缺失）。内置自检：参考 VH 的三个跨度残基必须与 CSV Positive Control 行逐字相等（已验证相等），且拼接必须逐字还原参考 VH。本次 4 条样本（2 binder 带 KD、2 非 binder）全部重建成功，长度均 122 aa。这是骨架实现：覆盖本体系全部样本无需改动；推广到其余 6 个体系时每个体系需各自提供参考复合物 PDB 并重跑同一流程。

## 验证结果（全部 CPU）

1. **ANARCII 编号（官方 `number` 工具，宿主机 `--target il6 --workspace calibration/panel-prep`）**：8/8 条样本 `completed`，chain_type=H、IMGT 全覆盖、CDR3 非空。产物在 `number-*/`。
2. **reward 前置校验 `validate_reward_inputs`**（直接调用，非 reward）：2 条"长度+Cys 寄存兼容"的 AVIDa VHH 经 `design` 工具（CPU PyRosetta 等长突变）在 `targets/il6/seed-complex.pdb` 上构建 A/B 结构后，**完整通过** reward 的输入校验（产物 `design-avida-graft-*/`、`output/candidates-avida-graftable.json`）。
3. **反例验证**：序列与结构不匹配被拒（"Design coordinates do not match…"）；缺 `structure_file` 被拒（"needs a workspace-relative structure_file"）。见 `output/candidates-mismatch.json`、`output/candidates-nostruct.json`。

**结论：转换通。** 两组序列都满足 sequence 契约并能通过编号；满足嫁接条件的 AVIDa 样本可端到端产出合法 reward 输入。

## 发现的不兼容点

1. **AVIDa flank**：`heavy` 列不是 VHH 本体，必须剥离信号肽+His 标签；5,811/573,892 行 flank 不完整。
2. **structure_file 强制必需且逐字匹配**：外部数据集都不带"设计结构"，每条候选都必须先造一个 A/B 复合物 PDB（sc_rmsd 规则的参照物）。这是面板制备最大的工作量缺口。
3. **`design` 工具的隐性限制**（实测，src/biology/repack.py:12 之外的第二约束）：只支持等长突变；且 **PyRosetta `mutate_residue` 对二硫键中的 Cys（`CYS:disulfide`）沉默不生效**——候选序列相对种子若保守 Cys 移位（不同 CDR3 长度必然如此），输出结构 B 链序列≠候选序列，reward 前置校验会拒。实测 AVIDa 38,707 条独立 VHH 中仅 **165 条**（bind 7 / no-bind 158，约 0.4%）与 il6 种子（115 aa、Cys22/96）等长同寄存、可用 `design` 直接嫁接。证据：`design-avida-len115-bind/`（C96N 未生效）vs `design-avida-graft-bind/`（通过）。
4. **IgDesign 无完整序列**：框架重建方案已验证（见上）；但 SPR 标签测自完整 IgG/Fab，reward B 链是单域抗体，用 VH 单域评分是近似，B 层结论不能外推 Fab。
5. **抗原构建体差异**：`targets/il6` 链 A 是 1IL6 NMR 构建体 166 aa（= UniProt P05231 后缀，缺成熟 N 端 18 aa `VPPGEDSKDVAAPHRQP`）；AVIDa 标签对应的 hIL6 构建体 CSV 未注明，正式上板前需从原论文核实是否等同。
6. **热点语义**：il6 的 hotspots 来自受体界面映射；AVIDa binder 若结合其他表位会被 `binder_near_hotspot`/`cdr3_hotspot_contacts` 判负——该校准测的是"受体位点结合判别力"，不是"任意表位结合"。
7. **数据怪癖**：IgDesign 有 1 行（SAbDab 来源，HCDR3=`AREPPLFYSSWSLDN`）Binder=False 但带 KD=0.203 nM，正式抽样需人工核对。
8. **网络**：raw.githubusercontent.com 在本机持续超时/断流（curl exit 92/18）；改用 `api.github.com` contents API（`Accept: application/vnd.github.raw`，HTTP/1.1 + `-C -` 断点续传）成功。存量 `tsuruta2024avida-hIL6_binary.csv` 与新下载 zip 解压内容 MD5 一致（`830196c8…`），zip sha256 `781294d4…`。

## 全量面板（560 样本）还缺什么

1. **变长骨架构建工具**：99.6% 的 AVIDa VHH 不能靠 `design` 等长嫁接。需要一条 CDR 嫁接/重塑流水线（如按 IMGT 对齐后 PyRosetta loop remodeling，或固定框架+重造 CDR3 主链），产出满足 `pdb_sequences` 严格契约的 A/B PDB。IgDesign 样本同理（Tezepelumab 体系变体恰为等长，可从 5J13 VH 嫁接，但需先建 TSLP 种子复合物）。
2. **每个外部抗原一个 `targets/<target>/` 输入**（以 il6/pdl1 为模板）：`antigen.fasta`、`target.pdb`、`seed-complex.pdb`（单 model、A 抗原 + B 种子 binder、1 起连续编号、完整主链）、`target.json`（`chain_sequences.A`、`seed_binder_sequence`、`cdr_positions`/`cdr3_positions`、`hotspots`+`hotspot_chain`、`constraints`、`numbering_source_sha256`）、`reward_version`、`measurement_protocol`（AF3 seeds/recycles/samples/ipSAE 参数）、`provenance.json`、`numbering/`。TSLP 的抗原与热点可直接来自已备好的 5J13（抗体界面）与 `data/igdesign-tezepelumab-tslp/sources/5J11.cif`（TSLP–TSLPR–IL7Rα 受体复合物，热点映射来源）；其余 6 个 IgDesign 体系需各自找参考复合物 PDB。
3. **MSA 策略**：现有 50 个 target 全部冻结 target-only UniRef MSA（`target.a3m`+sha256，且协议不允许静默降级 no-MSA）。hIL6 可复用 `targets/il6/target.a3m`；TSLP 等新抗原要按 `targets/_prep/prepare_panel.py` 同款流程跑 ColabFold 批次并留存 provenance。
4. **抗原构建体核实**（AVIDa hIL6 vs targets/il6 的 166 aa NMR 构建体），以及每个外部抗原的构建体/突变/缺失残基逐项记录。
5. **面板清单字段**：序列、抗原来源、标签、标签实验方法、许可分组（AVIDa 是 CC BY-NC，IgDesign 是 MIT）、所在层、开发/留出划分、抽样种子（本 spike 用 20261008）。
6. **sc_rmsd 语义决定**：校准样本的"设计结构"是嫁接产物而非原创设计，sc_rmsd 测的是嫁接骨架的稳定性；若改用 AF3 预测结构充数会改变该规则含义，需要先做方法学决定并写进校准报告。

## 文件清单

- `convert.py`：转换脚本（avida / igdesign 两个子命令）。
- `output/avida-hil6-sample.json`、`output/igdesign-tslp-sample.json`：各 4 条分层样本（含标签、KD、源行号）。
- `output/avida-hil6-length115.json`、`output/avida-hil6-graftable.json`：长度/Cys 寄存筛选样本。
- `output/candidates-avida-graftable.json`：通过 `validate_reward_inputs` 的完整候选 JSON（含真实 structure_file）。
- `output/candidates-mismatch.json`、`output/candidates-nostruct.json`：反例（均被正确拒绝）。
- `number-*/`（9 组）、`design-*/`（4 组）：官方工具调用完整产物。
- 原始数据与 provenance：`calibration/data/avida-hil6/`、`calibration/data/igdesign-tezepelumab-tslp/`。
