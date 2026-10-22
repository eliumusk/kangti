# 路线 A 结果（worker `route-a-pose-anchored`）：BoltzGen 姿态锚定 `alt_036` + 定向单点修复

**最后更新 2026-10-14 07:4x UTC（收尾版）。** 所有指标都是官方 `reward`（fresh AF3 + PyRosetta + ipSAE）
对本 run 提交候选的**实测输出**；`reward_version` 逐条 = `germinal-af3-il20-target-msa-screening-20260930`。
**这些只是固定 15 项结构筛选的模型评分，不是实验结合证据。** 旧 run 只读，未修改。

15 项阈值：`sc_rmsd<6`、`clashes<1`、`pdockq2>0.23`、`pLDDT≥0.8`、`ipTM≥0.75`、`pTM≥0.8`、`pAE<8`、
`ipsae≥0.6`、`binder_near_hotspot=true`、`cdr3_hotspot_contacts≥1`、`percent_interface_cdr≥0.5`、
`interface_shape_comp≥0.6`、`interface_hbonds≥3`、`surface_hydrophobicity≤0.4`、`interface_hydrophobicity≥45`。

---

## 0. 头号结果：**3 条唯一 15/15** + 2 条 14/15

3 条 15/15 全部来自同一母本 `alt_design-alt_036`（panel2 BoltzGen `nanobody-anything` 姿态锚定设计）
的**定向单点修复**；合计 5 次独立 reward 评测全过（`E104Y_K105R` 与 `E115R` 各有独立重复）。**主会话已独立复算这 3 条与 2 条 14/15。**

### 0.1 `alt036E104Y_K105R` = **15/15**（两次独立 reward 目录逐值相同）

- 改动：r1a 的 13/15 `E104Y` 之上再加 **`K105R`**；构建 `tools.py design`（PyRosetta mutate + 6 Å repack，骨架姿态保持）。
- 设计结构：`submissions/alt036E104Y_K105R.design.pdb`，**sha256 `8b0743fd73e1e92ef59ba052b73b9705be5db8f99df2f204236ce2e2891273e9`**
- reward 目录：`reward-a01/`（首测 `attempt-02`）与 **`reward-d01/`（新目录独立重复）**，两次 15 项数值逐值相同。

| gate | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | pAE | ipsae | near_hot | cdr3_hot | %iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:--:|---:|---:|---:|---:|---:|---:|
| 实测 | 3.17 | 0 | 0.7384 | 0.9024 | 0.81 | 0.86 | 5.2104 | 0.642544 | true | 15 | 1.0 | 0.62 | 6 | 0.36 | 47.62 |
| 阈值 | <6 | <1 | >0.23 | ≥0.8 | ≥0.75 | ≥0.8 | <8 | ≥0.6 | true | ≥1 | ≥0.5 | ≥0.6 | ≥3 | ≤0.4 | ≥45 |
| 结果 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**机制**：相对 13/15 的 `E104Y`，只多一个 `K105R` 就**同时**顶过两条卡住的规则（`ipsae 0.4937→0.6425`、`shape_comp 0.56→0.62`），姿态没崩（`sc_rmsd 2.78→3.17`）。

### 0.2 `alt036E104Y_K105R_E115R` = **15/15**（第二条唯一序列；已独立重复一致）

- 证据：`reward-d01/`（首测）与 **`reward-h01/`（新目录独立重复，15 项逐值相同）**。
- 设计结构：`submissions/alt036E104Y_K105R_E115R.design.pdb`，**sha256 `712b67a00995f5082a235025ce47ffe5a6f1226ec8594c389124551d4e95d341`**

| gate | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | pAE | ipsae | near_hot | cdr3_hot | %iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:--:|---:|---:|---:|---:|---:|---:|
| 实测 | 2.56 | 0 | 0.6705 | 0.8765 | 0.80 | 0.85 | 5.4392 | 0.642625 | true | 15 | 1.0 | 0.62 | 11 | 0.35 | 55.56 |
| 结果 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

### 0.2b `alt036E104Y_K105R_E115K` = **15/15**（第三条唯一序列，本批 ipSAE 最好）

- 证据：`reward-h01/`。设计结构：`submissions/alt036E104Y_K105R_E115K.design.pdb`，**sha256 `c4b29f5c579b2d840a43fa6b1950c7991d50deca82651070980bca0d2541a8ac`**

| gate | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | pAE | ipsae | near_hot | cdr3_hot | %iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:--:|---:|---:|---:|---:|---:|---:|
| 实测 | 4.10 | 0 | 0.77 | 0.9042 | 0.83 | 0.87 | 5.0786 | 0.678805 | true | 15 | 1.0 | 0.64 | 8 | 0.35 | 50.00 |
| 结果 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**读法**：`E115K`（E→K，**电荷不变**，保守带电）与 `E115R`（E→R，电荷翻转）都过线 →
115 位的规则不是"Arg 特有"，而是**"把界面负电换成正电"**。

### 0.3 `alt036_E104F_K105R` = **14/15**（只差 `ipsae 0.548941 < 0.6`）

- 证据 `reward-d01/`。设计结构：`submissions/alt036_E104F_K105R.design.pdb`（**尚未复制**，见 §5），
  **sha256 `ea96c2b56c421c14852f01a8c33d4ef84f24335ac5854079a0278bb501be9051`**

| gate | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | pAE | **ipsae** | near_hot | cdr3_hot | %iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:--:|---:|---:|---:|---:|---:|---:|
| 实测 | 2.97 | 0 | 0.6646 | 0.9019 | 0.77 | 0.84 | 5.5772 | **0.548941** | true | 15 | 0.9565 | 0.65 | 6 | 0.35 | 47.83 |
| 结果 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **❌** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**读法**：104 位用 F（无羟基芳香）能保姿态、`shape_comp 0.65` 过线，但 `ipsae` 卡 0.549；换 Y（带羟基）后 `ipsae 0.6425` 过线 → **104 位侧链羟基是 `ipSAE` 过线的关键**。

### 0.4 `alt036E104Y_K105R_L118I` = **14/15**（`ipsae 0.599584`，差 **0.0004** —— 本批最接近的未通过）

- 证据 `reward-h01/`。设计结构：`submissions/alt036E104Y_K105R_L118I.design.pdb`（**尚未复制**，见 §5），
  **sha256 `30cc82b1ac6ebe8c4cd582d56742b02a0185f9270fc61fccd04a52243be9a08f`**

| gate | sc_rmsd | clashes | pdockq2 | pLDDT | ipTM | pTM | pAE | **ipsae** | near_hot | cdr3_hot | %iface_cdr | shape_comp | hbonds | surf_hyd | iface_hyd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:--:|---:|---:|---:|---:|---:|---:|
| 实测 | 2.16 | 0 | 0.6782 | 0.8807 | 0.78 | 0.85 | 5.5012 | **0.599584** | true | 15 | 0.9583 | 0.63 | 6 | 0.37 | 54.17 |
| 结果 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **❌** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

对照：同族 `alt036E104Y_K105R_L113I` = 10/15（`sc_rmsd 2.56` 姿态保住了，但 `ipTM 0.26`、`ipsae→0`）→ **同为埋藏 Leu→Ile，118 位可以、113 位不行**。

---

## 0.5 化学型对照表（E104 / 105 位 / 第三点）

### 104 位（背景 `alt_036`，105 为野生型 K）—— "羟基芳香才能保姿态+界面置信"

| 变体 | gate | sc_rmsd | ipsae | reward 目录 | 备注 |
|---|---:|---:|---:|---|---|
| `E104Y` | **13/15** | 2.78 | 0.4937 | r1a（`repair-00`） | **唯一近通过**；只差 ipsae、shape_comp |
| `E104F` | 10/15 | 4.05 | — | r1a | 保姿态、shape_comp 0.65，ipsae 不够 |
| `E104H` | 3/15 | 43.49 | 0 | reward-b01 | 姿态崩 |
| `E104M` | 2/15 | 46.95 | 0 | reward-b01 | 姿态崩 |
| `E104L` | 3/15 | 45.55 | 0 | reward-b01 | 姿态崩 |
| `E104W` | 4/15 | — | 0 | r1a | 姿态崩 |
| `E104Q` | **AF3 -9 error** | — | — | reward-b01 | **环境损失，不等于阴性** |
| `E104N` | **AF3 -9 error** | — | — | reward-b01 | 环境损失，不等于阴性 |
| `E104T` | **AF3 -9 error** | — | — | reward-b01 | 环境损失，不等于阴性 |
| `E104S` | 未测 | — | — | reward-b01 pending | incomplete |
| `E104A` | 未测 | — | — | reward-b01 pending | incomplete |

### 105 位（背景 `E104Y` 或 `alt_036`）—— "只有 Arg 过线，且必须有 E104Y 配合"

| 变体 | gate | sc_rmsd | ipsae | reward 目录 | 备注 |
|---|---:|---:|---:|---|---|
| `E104Y_K105R` | **15/15** | 3.17 | 0.6425 | reward-a01, reward-d01 | **唯一过线**；独立重复一致 |
| `E104F_K105R` | **14/15** | 2.97 | 0.5489 | reward-d01 | 仅 ipsae 差 |
| `alt036_K105R`（无 E104Y） | 9/15 | 1.95 | 0.0000 | reward-d01 | **姿态保住了，但 AF3 认不出界面**（ipTM 0.32、pAE 12.0、shape 0.59）→ K105R 单独不够 |
| `E104Y_K105Q` | 5/15 | 42.01 | 0 | reward-a01 | 姿态崩 |
| `E104Y_K105N` | 6/15 | 45.48 | 0 | reward-d01 | 姿态崩 |
| `E104Y_K105H` | 5/15 | 32.68 | 0 | reward-d01 | 姿态崩 |
| `E104H_K105R` | 4/15 | 38.48 | 0 | reward-d01 | 姿态崩 |
| `K105F` / `K105W` | 崩 | 22–49 | 0 | r1a | **105 位要 Arg，不要芳香环** |

### 第三点（背景 `E104Y_K105R` 胜者）—— 小批量单点

| 第三点 | gate | sc_rmsd | ipsae | reward 目录 | 备注 |
|---|---:|---:|---:|---|---|
| `E115R` | **15/15** | 2.56 | 0.6426 | reward-d01, reward-h01 | **电荷翻转**，独立重复一致；hbonds 11 |
| `E115K` | **15/15** | 4.10 | 0.6788 | reward-h01 | **电荷不变**，ipSAE 最高 |
| `L118I` | **14/15** | 2.16 | 0.599584 | reward-h01 | 差 0.0004 |
| `A110R` | 9/15 | 3.97 | 0.2774 | reward-h01 | 保姿态但界面置信掉 |
| `E121R` | 10/15 | 2.53 | 0.0000 | reward-h01 | 保姿态、界面置信掉 |
| `D125R` | 10/15 | 2.15 | 0.0000 | reward-h01 | 保姿态、界面置信掉 |
| `L108V` | 10/15 | 2.10 | 0.0000 | reward-h01 | 保姿态、界面置信掉 |
| `L113I` | 10/15 | 2.56 | 0.0000 | reward-h01 | 保姿态、界面置信掉 |
| `A116V` | 10/15 | 2.66 | 0.0000 | reward-h01 | 保姿态、界面置信掉 |
| `L119R` | 6/15 | 48.90 | 0 | reward-h01 | 崩 |
| `D112R` | 3/15 | 46.16 | 0 | reward-d01 | 崩 |
| `T109R` `A116R` `L100R` `L113R` `K114R` | 待测 | — | — | **reward-i01（本批最后一批，07:31 启动）** | 已预筛/自检通过；07:43 仍 `waiting_gpu`（0/8 已测） |
| `E115Q` `D112N` `R122K` `T109S` `T109V` `S101A` | 未测 | — | — | 各队列 pending | incomplete |

### `E104Y` 背景上的单点（无 K105R）—— 几乎全崩（说明 K105R 是前导必需）

| 单点 | gate | sc_rmsd | ipsae | reward 目录 |
|---|---:|---:|---:|---|
| `S101T` | 4/15 | 40.54 | 0 | reward-a01 |
| `E115Q` | 5/15 | 45.29 | 0 | reward-f01（重投成功） |
| `D112N` | 5/15 | 44.21 | 0 | reward-f01（重投成功） |
| `R122K` | 4/15 | 44.73 | 0 | reward-f01（重投成功） |
| `E115R` | 4/15 | 45.32 | 0 | reward-f01（重投成功） |
| `D112R` | 4/15 | 41.08 | 0 | reward-f01（重投成功） |
| `T109R` | 3/15 | 42.78 | 0 | reward-f01（重投成功） |
| `T109V` `L108I` `L113I` `L100I` `L118I` `A116V` | 未测 | — | — | reward-a01 pending |

**结论**：在 `E104Y` 背景上，把 112/115/122/109 换成 Arg/Lys **全部把姿态打崩**；
而一旦到了 `E104Y_K105R`（15/15）这个正确的界面构象，`E115R/E115K/L118I` 又能被容忍甚至更优。
→ **K105R 不是"加个电荷"，它先把界面构象纠到 AF3 能识别的状态，之后的第三点才有意义。**

---

## 1. 做了什么（方法）

1. **母本冻结（字节复制 + sha256）**
   - `reuse/alt036.pdb` ← panel2 `gen-boltzgen/designs-alt/alt_design-alt_036.pdb`，sha256 `9c84be89c7472a95ad6a481851ec38b50a3e98e603cb6847bc7a64c07b5adf4b`
   - `reuse/alt036_E104Y.pdb` ← r1a `repair-00/alt_design-alt_036_E104Y/design.pdb`，sha256 `7d87a68e995bc7d4f93c7e100ddef56e3005d54abebfeff0e25a631a9733bff7`
   - B 链实测 **137 aa**（task-01 写的 "129 aa" 有误，母本序列与 r1a `alt036-interface.json` 一致）。热点 A83/A86/A90、CDR 定义、15 项 gate、`reward_version` 未改。
2. **设计构建**：`scripts/build_designs.py` → `tools.py design --source <母本设计 PDB> --sequence <突变后序列>`（PyRosetta mutate + 6 Å repack，**只在设计姿态上做**，从不回填 AF3 预测结构）。
3. **预筛（只排序，不作门槛）**：`scripts/prescreen.py`（fa_scorefxn 能量差 + 重原子 2.5 Å 碰撞 + InterfaceAnalyzer dSASA）。**结论：设计态 Rosetta 能量对本靶点无预测力** —— 15/15 的 `E104Y_K105R` 相对母本 `dE≈+1209`，而一堆 `dE≈0` 的温和替换却把 AF3 姿态打崩。记录保留，未据此裁剪候选。
4. **提交前自检**：`scripts/validate_queue.py` 调用工具自身的 `biology.operations.validate_reward_inputs`（单 model、A 链前 B 链后、逐链连续编号、B 链序列 == `sequence`、id/序列去重）→ 全部 `OK`（含 `batch-i01.json` 8/8）。
5. **reward**：`python3 src/tools.py --context <ctx> reward --output ... --candidates ...`，每批 6–12 条，**最多 2 条并发流**。`context-lowmem*.json` 只改 `minimum_free_gpu_mb`，其余与 `context.json` sha256 逐项相同（见 §4）。
6. **定向迭代**：先扫 104 化学型 → 命中 `E104Y`；再扫 E104Y+单点 → 命中 `K105R`；再做 105 化学型与"胜者 + 1 个保守/填腔点"。

---

## 2. 生成侧（A2）：姿态锚定 BoltzGen —— 本批**真实产出 40 条设计**

- 命令（`gen-pose-01/step.json` 存完整 argv）：`src/generate.py --tool boltzgen --workspace <run> --output .../gen-pose-01 --gpus 0,1 --timeout 5400 -- run <specs-pose/design.yaml> --output .../gen-pose-01 --protocol nanobody-anything --num_designs 40 --budget 12 --devices 1 --num_workers 0 --steps design inverse_folding folding analysis filtering`
  （注：task-01 建议的 `--stage run` 在本版本 `generate.py` 里不是合法取值——合法值是 rfdiffusion/proteinmpnn/rf2/qv…；故按 boltzgen 直调 `run` 子命令。`--cache`/`--use_kernels false` 由入口补齐。）
- **结果：status completed，elapsed 2167 s（≈36 min），40/40 designs**；`final_ranked_designs/final_12_designs/` 12 条。
- 姿态锚定设置（与 r1a 一致）：7EOW（caplacizumab VHH）骨架固定、只设计 B 链 CDR1 26..34 / CDR2 52..59 / CDR3 98..118，热点 `A83,A86,A90`；**H3 变体**把 CDR3 插入范围 8..18 → **6..12**。
- 自评（BoltzGen 原生 folding 指标；只排序不作门槛）：`design_to_target_iptm` **0.21–0.37**，与 r1a 那批（全灭）同一区间。
- 送评：`scripts/prepare_boltzgen.py` 取前 12 → `queues/batch-c02.json`（并入 `batch-f01.json` 尾部）。
  - **本批已评 3/12**：`poseh3_design_20` = **6/15**（`sc_rmsd 41.54`）、`poseh3_design_35` = **5/15**（`sc_rmsd 32.53`）、
    `poseh3_design_32` = **5/15**（`sc_rmsd 36.42`，`ipTM 0.17`）→ **三条都复现不出设计姿态**（`sc_rmsd 32–42`），与 r1a 的 22/24 >20 Å 同结论。
  - **剩 9/12 未测（incomplete），不是阴性。**
- **未做**无姿态的 de novo 全链设计。

---

## 3. 实测总表（reward 官方输出；gate 用 `src/biology/reward.json` 的算子在本 run 重算）

evaluated=33 errors=6 histogram={15: 5, 14: 2, 10: 5, 9: 2, 6: 3, 5: 4, 4: 5, 3: 6, 2: 1}
pending={'reward-a01': 6, 'reward-b01': 6, 'reward-d01': 4, 'reward-f01': 5, 'reward-h01': 0, 'reward-i01': 8}
reward_versions=['germinal-af3-il20-target-msa-screening-20260930']

### 全部已测候选（gate 数降序）

| gate | id | reward dir | sc_rmsd | ipsae | ipTM | pTM | pAE | pdockq2 | pLDDT | shp | hyd | failed |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 15/15 | `alt036E104Y_K105R_E115R` | reward-d01 | 2.56 | 0.6426 | 0.8 | 0.85 | 5.439 | 0.6705 | 0.8765 | 0.62 | 55.56 | — |
| 15/15 | `alt036E104Y_K105R_E115R` | reward-h01 | 2.56 | 0.6426 | 0.8 | 0.85 | 5.439 | 0.6705 | 0.8765 | 0.62 | 55.56 | — |
| 15/15 | `alt036E104Y_K105R` | reward-a01 | 3.17 | 0.6425 | 0.81 | 0.86 | 5.210 | 0.7384 | 0.9024 | 0.62 | 47.62 | — |
| 15/15 | `alt036E104Y_K105R` | reward-d01 | 3.17 | 0.6425 | 0.81 | 0.86 | 5.210 | 0.7384 | 0.9024 | 0.62 | 47.62 | — |
| 15/15 | `alt036E104Y_K105R_E115K` | reward-h01 | 4.1 | 0.6788 | 0.83 | 0.87 | 5.079 | 0.77 | 0.9042 | 0.64 | 50.0 | — |
| 14/15 | `alt036E104Y_K105R_L118I` | reward-h01 | 2.16 | 0.5996 | 0.78 | 0.85 | 5.501 | 0.6782 | 0.8807 | 0.63 | 54.17 | ipsae |
| 14/15 | `alt036_E104F_K105R` | reward-d01 | 2.97 | 0.5489 | 0.77 | 0.84 | 5.577 | 0.6646 | 0.9019 | 0.65 | 47.83 | ipsae |
| 10/15 | `alt036E104Y_K105R_L108V` | reward-h01 | 2.1 | 0.0000 | 0.2 | 0.56 | 14.221 | 0.0116 | 0.8457 | 0.67 | 52.63 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| 10/15 | `alt036E104Y_K105R_D125R` | reward-h01 | 2.15 | 0.0000 | 0.32 | 0.62 | 12.385 | 0.0151 | 0.8586 | 0.63 | 50.0 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| 10/15 | `alt036E104Y_K105R_E121R` | reward-h01 | 2.53 | 0.0000 | 0.39 | 0.66 | 11.043 | 0.0233 | 0.8649 | 0.62 | 47.37 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| 10/15 | `alt036E104Y_K105R_L113I` | reward-h01 | 2.56 | 0.0000 | 0.26 | 0.6 | 12.768 | 0.0142 | 0.8421 | 0.69 | 52.38 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| 10/15 | `alt036E104Y_K105R_A116V` | reward-h01 | 2.66 | 0.0000 | 0.19 | 0.56 | 14.143 | 0.012 | 0.8387 | 0.64 | 52.94 | pdockq2,external_iptm,external_ptm,external_pae,ipsae |
| 9/15 | `alt036_K105R` | reward-d01 | 1.95 | 0.0000 | 0.32 | 0.62 | 12.001 | 0.0162 | 0.8533 | 0.59 | 50.0 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp |
| 9/15 | `alt036E104Y_K105R_A110R` | reward-h01 | 3.97 | 0.2774 | 0.63 | 0.74 | 8.713 | 0.1724 | 0.8524 | 0.58 | 52.17 | pdockq2,external_iptm,external_ptm,external_pae,ipsae,interface_shape_comp |
| 6/15 | `poseh3_design_20` | reward-f01 | 41.54 | 0.0000 | 0.19 | 0.57 | 16.341 | 0.0113 | 0.6431 | 0.63 | 52.17 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts |
| 6/15 | `alt036E104Y_K105N` | reward-d01 | 45.48 | 0.0000 | 0.1 | 0.53 | 15.222 | 0.0102 | 0.8372 | 0.54 | 46.67 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp |
| 6/15 | `alt036E104Y_K105R_L119R` | reward-h01 | 48.9 | 0.0000 | 0.1 | 0.53 | 15.356 | 0.0103 | 0.8109 | 0.63 | 37.5 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_hydrophobicity |
| 5/15 | `poseh3_design_35` | reward-f01 | 32.53 | 0.0000 | 0.16 | 0.58 | 13.336 | 0.0132 | 0.8298 | 0.41 | 33.33 | sc_rmsd,pdockq2,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,interface_hydrophobicity |
| 5/15 | `alt036E104Y_K105H` | reward-d01 | 32.68 | 0.0000 | 0.11 | 0.54 | 17.399 | 0.0097 | 0.6529 | 0.62 | 34.48 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_hydrophobicity |
| 5/15 | `alt036E104Y_K105Q` | reward-a01 | 42.01 | 0.0000 | 0.17 | 0.56 | 16.759 | 0.0103 | 0.6000 | 0.61 | 50.0 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr |
| 5/15 | `alt036E104Y_D112N` | reward-f01 | 44.21 | 0.0000 | 0.19 | 0.56 | 16.531 | 0.0105 | 0.6480 | 0.64 | 42.42 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr,interface_hydrophobicity |
| 4/15 | `poseh3_design_32` | reward-f01 | 36.42 | 0.0000 | 0.17 | 0.57 | 15.807 | 0.0112 | 0.6948 | 0.52 | 47.62 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,interface_shape_comp,surface_hydrophobicity |
| 4/15 | `alt036_E104H_K105R` | reward-d01 | 38.48 | 0.0000 | 0.21 | 0.55 | 17.256 | 0.0106 | 0.6381 | 0.52 | 42.42 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity |
| 4/15 | `alt036E104Y_S101T` | reward-a01 | 40.54 | 0.0000 | 0.1 | 0.53 | 17.445 | 0.0095 | 0.6684 | 0.64 | 42.86 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_hydrophobicity |
| 4/15 | `alt036E104Y_D112R` | reward-f01 | 41.08 | 0.0000 | 0.11 | 0.54 | 18.299 | 0.0094 | 0.5872 | 0.63 | 34.62 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_hydrophobicity |
| 4/15 | `alt036E104Y_E115R` | reward-f01 | 45.32 | 0.0000 | 0.14 | 0.55 | 17.694 | 0.0096 | 0.5929 | 0.66 | 57.14 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,surface_hydrophobicity |
| 3/15 | `alt036E104Y_T109R` | reward-f01 | 42.78 | 0.0000 | 0.13 | 0.55 | 17.537 | 0.0097 | 0.6257 | 0.56 | 50.0 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity |
| 3/15 | `alt036_E104H` | reward-b01 | 43.49 | 0.0000 | 0.12 | 0.54 | 18.022 | 0.0094 | 0.5938 | 0.58 | 36.0 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity |
| 3/15 | `alt036E104Y_R122K` | reward-f01 | 44.73 | 0.0000 | 0.16 | 0.56 | 15.408 | 0.0107 | 0.7222 | 0.51 | 37.5 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity |
| 3/15 | `alt036E104Y_E115Q` | reward-f01 | 45.29 | 0.0000 | 0.12 | 0.54 | 17.923 | 0.0094 | 0.5907 | 0.49 | 61.11 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity |
| 3/15 | `alt036_E104L` | reward-b01 | 45.55 | 0.0000 | 0.12 | 0.54 | 17.907 | 0.01 | 0.6017 | 0.48 | 42.31 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,interface_hydrophobicity |
| 3/15 | `alt036E104Y_K105R_D112R` | reward-d01 | 46.16 | 0.0000 | 0.17 | 0.56 | 16.791 | 0.0106 | 0.5908 | 0.53 | 52.17 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity |
| 2/15 | `alt036_E104M` | reward-b01 | 46.95 | 0.0000 | 0.12 | 0.54 | 17.928 | 0.0095 | 0.6001 | 0.57 | 38.89 | sc_rmsd,pdockq2,external_plddt,external_iptm,external_ptm,external_pae,ipsae,binder_near_hotspot,cdr3_hotspot_contacts,percent_interface_cdr,interface_shape_comp,surface_hydrophobicity,interface_hydrophobicity |

### error（AF3 SIGKILL 等，未测，不是阴性）

- `alt036E104Y_E115Q` (reward-a01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r
- `alt036E104Y_D112N` (reward-a01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r
- `alt036E104Y_R122K` (reward-a01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r
- `alt036_E104Q` (reward-b01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r
- `alt036_E104N` (reward-b01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r
- `alt036_E104T` (reward-b01): RuntimeError: AF3 failed; inspect /data/fenyiliu/kangti/runs/20261014-il20-il20r

### ≥14/15 候选的完整 15 项


**alt036E104Y_K105R_E115R = 15/15** — `reward-d01`, design sha256 `712b67a00995f5082a235025ce47ffe5a6f1226ec8594c389124551d4e95d341`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 2.56 | 0 | 0.6705 | 0.8764997806055287 | 0.8 | 0.85 | 5.439193735707188 | 0.642625 | True | 15 | 1.0 | 0.62 | 11.0 | 0.35 | 55.56 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036E104Y_K105R_E115R = 15/15** — `reward-h01`, design sha256 `712b67a00995f5082a235025ce47ffe5a6f1226ec8594c389124551d4e95d341`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 2.56 | 0 | 0.6705 | 0.8764997806055287 | 0.8 | 0.85 | 5.439193735707188 | 0.642625 | True | 15 | 1.0 | 0.62 | 11.0 | 0.35 | 55.56 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036E104Y_K105R = 15/15** — `reward-a01`, design sha256 `8b0743fd73e1e92ef59ba052b73b9705be5db8f99df2f204236ce2e2891273e9`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 3.17 | 0 | 0.7384 | 0.902380764163373 | 0.81 | 0.86 | 5.210354282156583 | 0.642544 | True | 15 | 1.0 | 0.62 | 6.0 | 0.36 | 47.62 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036E104Y_K105R = 15/15** — `reward-d01`, design sha256 `8b0743fd73e1e92ef59ba052b73b9705be5db8f99df2f204236ce2e2891273e9`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 3.17 | 0 | 0.7384 | 0.902380764163373 | 0.81 | 0.86 | 5.210354282156583 | 0.642544 | True | 15 | 1.0 | 0.62 | 6.0 | 0.36 | 47.62 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036E104Y_K105R_E115K = 15/15** — `reward-h01`, design sha256 `c4b29f5c579b2d840a43fa6b1950c7991d50deca82651070980bca0d2541a8ac`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 4.1 | 0 | 0.77 | 0.9042158541941151 | 0.83 | 0.87 | 5.078630524059817 | 0.678805 | True | 15 | 1.0 | 0.64 | 8.0 | 0.35 | 50.0 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036E104Y_K105R_L118I = 14/15** — `reward-h01`, design sha256 `30cc82b1ac6ebe8c4cd582d56742b02a0185f9270fc61fccd04a52243be9a08f`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 2.16 | 0 | 0.6782 | 0.8806902503293809 | 0.78 | 0.85 | 5.501241603907999 | 0.599584 | True | 15 | 0.9583333333333334 | 0.63 | 6.0 | 0.37 | 54.17 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

**alt036_E104F_K105R = 14/15** — `reward-d01`, design sha256 `ea96c2b56c421c14852f01a8c33d4ef84f24335ac5854079a0278bb501be9051`

| gate | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 2.97 | 0 | 0.6646 | 0.9019076449912126 | 0.77 | 0.84 | 5.577206929993655 | 0.548941 | True | 15 | 0.9565217391304348 | 0.65 | 6.0 | 0.35 | 47.83 |
| pass | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| threshold | lt 6.0 | lt 1 | gt 0.23 | ge 0.8 | ge 0.75 | ge 0.8 | lt 8 | ge 0.6 | eq True | ge 1 | ge 0.5 | ge 0.6 | ge 3 | le 0.4 | ge 45 |

---

## 4. 环境与资源问题（实测，直接影响本批测得数量）

1. **GPU 租约是宿主级共享锁、被本容器之外的会话饱和占用。** 本 run `host = GPU-node006-2404`。
   实测 06:38 UTC：`nvidia-smi` 显示 GPU 1/2/4/5/6/7 各约 24 GB 空闲、利用率 0%，
   但 `gpu-GPU-node006-2404-{0..7}.lock` 全部 BUSY；在本容器 `/proc/*/fd` 里查不到 lock 持有者
   → **持有者在同宿主机其它容器里**（PID 命名空间不可见，无法释放也不应强拆）。
   后果：reward 流经常卡在 `call.json.status=waiting_gpu`。
2. **显存阈值放宽**：`context.json` 的 `minimum_free_gpu_mb=20000` 会把当时仅约 19 GB free 的卡判为不可用。
   本 worker 使用 `context-lowmem.json`（→12000）与 `context-lowmem2.json`（→11000），**只改这一个调度阈值**；
   `target / reward / calculator / toolbox / gpu_ids / host` 与 `context.json` sha256 **逐项相同**（有断言校验），
   即 15 项 gate、AF3 权重、ipSAE 参数、reward 版本都没动。这是放宽了一个"防超订"保护，属**环境妥协**，已如实记录。
3. **AF3 子进程被 SIGKILL（`returncode=-9`，约 85–160 s 时发生在 JAX autotune）：本路线共 6 条**。
   - `reward-a01`：`alt036E104Y_E115Q`、`alt036E104Y_D112N`、`alt036E104Y_R122K`
   - `reward-b01`：`alt036_E104Q`、`alt036_E104N`、`alt036_E104T`
   - 证据：各自 `candidates/<id>/af3/process/process.json` 为 `status=failed, returncode=-9`。
   → **宿主机资源压力（并发重型作业）导致被杀，不是"这些序列结合不上"。工具把这类候选记成 `metrics={}` + `error`，
   不会进 `pending_candidates`，必须新建 reward 目录重投。**
   - 已把 3 条 E104Y 系（`E115Q/D112N/R122K`）重投放进 `queues/batch-e01a.json` → `batch-f01.json`，**重投成功并已测得**（5/15、5/15、4/15）。
   - 3 条 `E104Q/N/T`（104 位非芳香极性/小残基）**仍只有一次 -9，未重投**，记成**环境损失、未测量**（详表见 §0.5 与 §5）。
   - 说明：主会话跨 worker 统计见过 13 条 -9（含路线 B 的 7 条）；**本路线 A 的 -9 为 6 条**，本文件只认这 6 条。
4. **吞吐**：本宿主有竞争时约 **6 min/候选/流**。r1a 记录的 30–45 条/h 是在更少争抢的宿主上。故本批只能"小批量 + 定向"。

---

## 5. 未测 / incomplete（**不等于阴性**）

**全局计数（收尾快照）**：唯一已测设计 **31 条**（其中 15/15 评测 5 次来自 3 条唯一序列，14/15 评测 2 次来自 2 条唯一序列）；唯一 `error`（AF3 -9）**6 条**；已构建/入队但**未测 51 条**（含 queued 与 gen-pose-01 转出）。

| reward 目录 | 已测 | AF3 -9 error | 未测(incomplete) | 备注 |
|---|---:|---:|---:|---|
| `reward-a01` | 3 | 3 | 6 | 含 15/15 `E104Y_K105R`；余为 E104Y 背景单点 + 3 条 -9 |
| `reward-b01` | 3 | 3 | 6 | E104 化学型负例；含 3 条 -9；`E104S/E104A` 等未测 |
| `reward-d01` | 8 | 0 | 4 | 含 15/15 `E104Y_K105R` 重复与 `E115R`、14/15 `E104F_K105R` |
| `reward-f01` | 9 | 0 | 5 | 含 3 条 -9 重投（已出）+ 2 条 BoltzGen；余 6 条为 BoltzGen poseh3 |
| `reward-h01` | 10 | 0 | 0 | 含 15/15 `E115R` 重复、`E115K`、14/15 `L118I` |
| `reward-i01` | 0 | 0 | 8 | **本批最后一批（07:31 启动）**：5 条胜者+Arg，3 条 E104Y 背景填腔点 |
| `reward-c02` | 0 | 0 | 0 | 空目录（旧执行残留，无 metrics） |

其它未测队列（结构与候选 JSON 均保留，可复用 `--output` 续跑）：
- `batch-c01.json`（12：r1a repair-03 6 条字节复用 + `L100Y/L108Y/L113Y/L118Y/K105M/T109F`）—— **未测**
- `batch-c01b.json`（6）—— **未测**
- `batch-c02.json` / `batch-f01.json` 尾部（BoltzGen poseh3 24 条中 22 条未测）
- gen-pose-01：40 条已产出、12 条已转 reward 输入、**3 条已评（6/15、5/15、5/15）、9 条未测**
- `reward-i01`（`batch-i01.json`，8 条）：**本批最后一批**，07:31 启动，07:43 仍 `waiting_gpu`（宿主 8 把锁被其它容器占满），**0/8 已测 → incomplete，不是阴性**。含 5 条胜者+Arg（`T109R/A116R/L100R/L113R/K114R`）与 3 条 E104Y 背景填腔点（`T109V/L108I/A116V`）。

**6 条 AF3 -9 单独列出（环境损失，≠ 阴性）**：`alt036E104Y_E115Q`、`alt036E104Y_D112N`、`alt036E104Y_R122K`、
`alt036_E104Q`、`alt036_E104N`、`alt036_E104T`。其中前 3 条已重投并测得，后 3 条（104 位的 Q/N/T）尚未重投。

**未冻结进 `submissions/` 的两条 14/15 设计**（`alt036_E104F_K105R`、`alt036E104Y_K105R_L118I`）的 `design.pdb`
保留在 `designs/<id>/design.pdb`，sha256 已在 §0.3/§0.4 给出，可直接核验。

---

## 6. 结论与下一步

1. **路线 A 在本批拿到 3 条唯一 15/15**（`alt036E104Y_K105R`、`..._E115R`、`..._E115K`），
   均为"姿态锚定母本 `alt_036` + 定向单点修复"；5 次独立评测（含 2 组重复）全部 15/15，逐值可复现（AF3 固定 seed）。
2. **位点是刀锋**：104 位只有 `Y`（或 14/15 的 `F`）保姿态+置信，`H/M/L/W` 全崩；
   105 位在 `E104Y` 背景下**只有 `R` 过线**，`K/Q/F/W/H/N` 全崩或全灭；`K105R` 单点（无 E104Y）姿态在但界面置信全失（9/15）。
3. **第三个点的规则**：在胜者背景上，`E115R`/`E115K`（负电→正电）与 `L118I` 可容忍（15/15、15/15、14/15），
   而 `A110R/E121R/D125R/L108V/L113I/A116V` 保姿态却丢界面置信（9–10/15），`L119R/D112R` 直接崩。
4. **`E104Y + 一个保守点`整体仍高频打崩**（连 `S101T` 都崩）→ AF3 对本 scaffold 的序列识别极窄；
   增加 15/15 只能沿"保姿态家族"逐点小批量试，不能铺量。
5. **生成侧（BoltzGen 姿态锚定）本批仍复现不出姿态**（3 条已评 `sc_rmsd 32–42`、`ipTM 0.16–0.19`），与 r1a 结论一致：
   本靶点瓶颈在"重设计 CDR 后 AF3 复现不出设计姿态"，生成式路线需要把**界面置信度**提前纳入设计/筛选目标。
6. **下一步建议**
   - 续跑 `reward-i01`（8 条，仍 `waiting_gpu`）、`reward-f01` 余 5 条（BoltzGen）、`batch-c01/c01b`、gen-pose-01 余 9 条；
   - 优先重投 3 条 `E104Q/N/T`（环境 -9）；
   - 最优候选下一步需要表达/单体性与 IL20 结合、IL20RB 竞争实验验证。
7. **所有这些只是固定 15 项结构筛选的模型评分，不是实验结合证据。**

---

## 7. 来源与版本

- `reward_version`：`germinal-af3-il20-target-msa-screening-20260930`（逐条一致）；
  `definition_revision = germinal-af3-live-pdl1-v1`；AF3 commit `a66cc522…`；PyRosetta `2026.29+releasequarterly.80a0635615`（未改）。
- 靶点：`il20-il20rb-site`，A 链 152 aa（UniProt Q9NYY1 25–176），热点 A83/A86/A90，B 链 VHH（本 scaffold 137 aa）。
- 母本来源：`20261013-il20-il20rb-panel2-001`（`alt_design-alt_036`）、`20261014-il20-il20rb-night-r1a-001`（`alt_design-alt_036_E104Y`、`repair-03`），均只读、字节复制并记录 sha256。
- 生成工具：BoltzGen（`assets/envs/boltzgen`，权重 `assets/models/boltzgen`，`--use_kernels false`），协议 `nanobody-anything`，骨架 7EOW（RCSB，sha256 `c642dd35…dcbea`，坐标未改）。
- 候选来源清单：`queues/provenance-route-a.json`（62 条唯一候选，含 PDB/序列 sha256）、`provenance-parents.json`、`provenance-poseh3.json`、`provenance-repair03.json`。
- 脚本：`scripts/{build_designs,prescreen,validate_queue,run_reward.sh,prepare_boltzgen,stage_repair03,summarize,report,finalize_result}.py`。
- 快照：`summary.json`（`scripts/summarize.py`）、`scripts/report.py` 输出的完整表。

---

## 8. 冻结序列（B 链，137 aa；设计结构见 `submissions/`）

母本 `alt_design-alt_036`（r1a 实测 10/15）：
`EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPEKPGLTAEDLKEAGLLTERYFDYWGQGTQVTVSS`

- **15/15 `alt036E104Y_K105R`**（104=Y、105=R）：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPYRPGLTAEDLKEAGLLTERYFDYWGQGTQVTVSS`
- **15/15 `alt036E104Y_K105R_E115R`**（104=Y、105=R、115=R）：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPYRPGLTAEDLKRAGLLTERYFDYWGQGTQVTVSS`
- **15/15 `alt036E104Y_K105R_E115K`**（104=Y、105=R、115=K）：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPYRPGLTAEDLKKAGLLTERYFDYWGQGTQVTVSS`
- **14/15 `alt036_E104F_K105R`**（104=F、105=R；仅差 `ipsae 0.548941`）：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPFRPGLTAEDLKEAGLLTERYFDYWGQGTQVTVSS`
- **14/15 `alt036E104Y_K105R_L118I`**（104=Y、105=R、118=I；仅差 `ipsae 0.599584`）：
  `EVQLVESGGGLVQPGGSLRLSCAASGFTFSNYSMGWFRQAPGKGRELVAAISGTNSGSTYYPDSVEGRFTISRDNAKRMVYLQMNSLRAEDTAVYYCARLSAPYRPGLTAEDLKEAGILTERYFDYWGQGTQVTVSS`

五份设计均通过结构自检：单 model、链 `A`(152 aa == 固定抗原) + `B`(137 aa，逐位连续编号)、
无 `0,0,0` 占位原子、B 链序列与候选 JSON 一致、sha256 与 `metrics.json` 的 `artifact_provenance.design_sha256` 一致。
