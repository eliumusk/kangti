# result — worker A（姿态锚定生成式路线）`route-a-anchored-gen`

> 目标靶点：人 RFK（1NB0 链 A，147 aa）× VHH（链 B，122 aa），热点 A67/A78/A107。
> 判定口径：`src/biology/reward.json` 的 15 条硬 AND，两段漏斗（Stage I 6 项 → Stage G 9 项）。
> **本文所有数值均为 `tools.py reward` 的真实输出**；本 lane 自算的量一律标注 `est`。
> 模型评分只是结构筛选依据，不是实验结合证据，本文不把它当作结合证据表述。
> 生成时间：2026-10-15 17:29 UTC。

## 1. 结论（收尾）

- 本 lane 实测 **162 条**候选：**58 条 15/15**、**3 条 14/15**、
  **101 条 Stage I 短路**（Stage G 记 `not_evaluated`，非 fail）、**0 条未解决的环境错误**
  （此前的 `Sequence numbering failed` 编号超时条目已全部换新 `--output` 重投，重投后 4 条成 15/15、其余为真阴性）。
- 其中 **22 条 15/15 来自本 lane 自己生成的骨架**（`rfa-g05`：RFdiffusion partial-T=5 种子锚定 + ProteinMPNN，经保持姿态的远端表面极性精修）：
  `g05d0-f1, g05d0-f2, g05d0-f3, g05d0-f4, g05d0-f5, g05d0-r1, g05d0-r2, g05d0-r3, g05d0-r4, g05d0-r5, g05d0-r7, g05d0-v2, g05d0-v3, g05d0-v4, g05d0-v5, g05d0-v7, g05d0-v8, g05d0-w1, g05d0-w3, g05d0-w4, g05d0-w8, g05d0-w9`。
- 三条 14/15（唯一 fail 如括号）：`ctl-raw-d0`（`surface_hydrophobicity` 0.44）、`nk-M3`（`surface_hydrophobicity` 0.41）、
  `g05d1-s`（`interface_hydrophobicity` 42.86）。
- 关键机理（与兄弟 run 001 的 M3a 一致并推广）：**在母本自身姿态上把"远端表面层（LayerSelector surface、距链 A >5–8 Å）疏水残基"换成极性/带电残基，
  可以同时压低 `surface_hydrophobicity` 并常常改善 Stage I**；但**单点后果不可加和**，同一位置换不同氨基酸、或换集合的成员不同，
  后果可以从 15/15 直接翻到 Stage I 0/6 —— 只能靠小步定向重采样 + 真值测量。
- 最优值：`ipsae` 最高 0.7237（`g05d0-f4`）、`external_iptm` 最高 0.84（`g05d0-f4`）、
  `external_pae` 最低 5.286（`g05d0-r5`）、`sc_rmsd` 最低 1.43 Å（`g05d0-f1`）、
  `surface_hydrophobicity` 最低 0.32（`g05d0-r1`）、`interface_hydrophobicity` 最高 70（`g05d0-f1`）。

## 2. 做法

### 2.1 本 lane 自己的生成式跑批（姿态锚定）
```
python3 $ROOT/src/generate.py --tool rfantibody --stage rfdiffusion --workspace $WS \
  --output workers/route-a-anchored-gen/rfa-g05 -- \
  -t .../seed-anchor/target-T.pdb -f .../seed-anchor/seed-binder-H.pdb \
  -q .../rfa-g05/1_rfdiffusion.qv -n 32 -l "H1:7,H2:6,H3:8-16" -h T67,T78,T107 \
  -e inference.input_pdb=.../seed-anchor/seed-complex-HLT.pdb \
  -e hydra.run.dir=.../rfa-g05/hydra/rfdiffusion \
  -e diffuser.partial_T=5 --no-trajectory
```
- `rfa-g05`：RFdiffusion 抗体微调版 partial diffusion（177 s，GPU）→ 32 条**固定种子姿态**的骨架；
- `mpnn-g05b`：ProteinMPNN（4 seq/骨架，139 s）→ 128 条序列；`extract-g05b` → `gen-ab/`（A=抗原、B=binder，A 链与 `context.json` 目标 A 链逐残基一致，B 全 122 aa）。
- 锚定验证（自算，est）：生成骨架 B 链 CA 相对 seed binder 的 RMSD **0.65–1.04 Å**（`screen-artifacts/refine-g05-all.json`）。

### 2.2 保持母本姿态的序列/侧链精修
- 全部精修都用 `$ROOT/src/tools.py design`（PyRosetta mutate_residue + 6 Å repack，母本 backbone 不动，~20 s/条）。
- **绝未**用 AF3 预测结构回填设计坐标。

### 2.3 设计侧预筛（est，只用于排序，不替代真值）
`scripts/screen.py` / `scripts/refine_surface.py` 在设计坐标上复刻 reward 的几何定义：
`LayerSelector(pick_surface=True)` 表面层 + `is_apolar/PHE/TRP/TYR`；界面 = B 链 4.0 Å 内接触残基。
标定：`nk-M3` 本地 est `0.408 (29/71)` → reward 真值 `0.41`；6 条母本扫描均落在 ±0.01。
→ 门槛 ≤0.40 需要设计坐标 `n_hyd ≤ 28`，本 lane 一律把 est 压到 ≤0.38 才送测。

## 3. 环境/配置问题（非阴性，如实记录）

1. **RFdiffusion 参数**：`rfantibody --stage rfdiffusion` 必须同时给 `-t/-f`（部分扩散还要 `inference.input_pdb`）；
   只给 `-e inference.input_pdb` 会 `Error: Missing option '--target'`。本 lane 第一次跑因此失败一次后修正。
2. **ProteinMPNN 在只读源码目录上必炸**：`proteinmpnn_interface_design.py` 会把 `temp.pdb` 写到 `PathConfig.PROJECT_ROOT`
   （源码目录，本容器只读）→ 每个 pose 秒级 `OSError: [Errno 30] Read-only file system: 'temp.pdb'`，
   而外层 CLI 吞掉异常、返回 rc=0（假成功）。绕过：软链 `scripts/` 到本 lane 可写目录并 `export RFANTIBODY_ROOT=<lane>/rfa-root`
   （`$L/rfa-root/scripts -> assets/sources/rfantibody/scripts`），env 里同时保留 `RFANTIBODY_WEIGHTS`。此后 32/32 骨架成功。
3. **ANARCII 编号 120 s 超时**：CPU 争用下 `biology/numbering` 子进程实测 164–169 s > 120 s 上限 →
   `ValueError: Sequence numbering failed`。受影响（多轮）：`ts-3b/ts-3d/nk-M4h/g05d0-v8/g05d1x2/nk-M7b/nk-M7h/nk-M8b/nk-M4s/g05d7x2/g05d14x3`。
   reward 对已报错条目**不重试**，需换 `--output` 重投（本 lane 用 `slice-panelJ/Q/S.json`）。
   **重投后既可能是 15/15（`nk-M4h`、`g05d0-v8`、`nk-M7b`、`nk-M7h`）也可能是真阴性（`ts-3b` 5/6、`ts-3d` 5/6、`g05d1x2` 0/6、`g05d14x3` 0/6）—— 必须实测，不能当成阴性丢弃。**
4. 无 `--no-trajectory` 时 hydra 会写 cwd（只读挂载）——入口已自动补 `hydra.run.dir`，未再出现。

## 4. 机理发现（都有真实数值支撑）

1. **外围表面极性化是"一石二鸟"**：`nk-M3`（19d0-N102K + G10S/L11S/G15S）Stage I 反而变好（ipsae 0.670、iptm 0.82），
   只剩 surface 0.41；再加 1 个远端表面换点即成 15/15（A23S→0.39 / G42S→0.38 / T28S→0.40 / V5T→0.39 / P41S→0.38 / G44S→0.39）。
2. **不可加和、高度混沌**：同样单点，`nk-M3-A74S` Stage I 0/6（iptm 0.11 / pae 15.1）、`nk-M5a`/`nk-M5e`/`nk-M5f`/`nk-M6a` 也 0/6；
   而 `nk-M5d`（+V5T+G44S）ipsae 0.719（最高）。`ts-3c` 0/6，`ts-3a/3e/4a/5b` 15/15。
3. **本靶点 AF3 只吃序列**（binder MSA = none）：`sc_rmsd`/`ipsae` 是**序列**性质而非骨架性质。同一 backbone-0 骨架上换表面集合：
   `{10,11,15,87,40}`→ipsae 0.678；`{10,11,15,87,117}`→0.675；`{10,11,15,87,41,42}`→0.677；`{10,11,15,87,41,14}`→0.594（仅 5/6）；
   `{10,11,15,87,42}`→0/6。换到别的 MPNN 骨架（design_11/13/18/20/23/28、g05d1x*、g05d16x0、g05d7x2、g05d14x3）一律 Stage I 0/6。
4. **母本的 `external_ptm` 余量决定这个家族还能不能继续加表面换点**：`ts-3a` ptm = 0.800（零余量），其 12 条单/双点衍生里 11 条只差 ptm；
   `nk-M3`（ptm 0.82）与 backbone-0（ptm 0.83）余量大，衍生命中率高（~60–75%）。
5. **两道墙的顺序**：`surface_hydrophobicity` 与 `interface_hydrophobicity` 都能本地算（est 精度 ±0.01），
   真正不可预知的是 Stage I（尤其 `ipsae`，与阈值 0.60 的差距经常只有 0.005–0.03）。

## 5. 候选明细（15 项真实指标 + failed_rules）

> `not_eval` = 该规则因 Stage I 未全过而 `short_circuited`（`not_evaluated`，不是 fail）。
> 完整机器可读版本见 `scorecard.json`；同一表格另存 `report-table.md`。

| id | n/15 | sc_rmsd | clashes | pdockq2 | external_plddt | external_iptm | external_ptm | external_pae | ipsae | binder_near_hotspot | cdr3_hotspot_contacts | percent_interface_cdr | interface_shape_comp | interface_hbonds | surface_hydrophobicity | interface_hydrophobicity | failed_rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `g05d0-f1` | 15/15 | 1.43 | 0 | 0.4689 | 0.8769 | 0.78 | 0.82 | 6.075 | 0.615 | true | 10 | 1 | 0.66 | 7 | 0.35 | 70 | - |
| `g05d0-f2` | 15/15 | 3.74 | 0 | 0.4034 | 0.879 | 0.79 | 0.82 | 6.109 | 0.6365 | true | 10 | 0.8214 | 0.7 | 9 | 0.35 | 60.71 | - |
| `g05d0-f3` | 15/15 | 2.29 | 0 | 0.5431 | 0.8863 | 0.83 | 0.84 | 5.495 | 0.7171 | true | 11 | 0.88 | 0.7 | 8 | 0.35 | 60 | - |
| `g05d0-f4` | 15/15 | 3.43 | 0 | 0.5811 | 0.8763 | 0.84 | 0.85 | 5.903 | 0.7237 | true | 11 | 0.913 | 0.75 | 8 | 0.38 | 56.52 | - |
| `g05d0-f5` | 15/15 | 2.97 | 0 | 0.5114 | 0.883 | 0.8 | 0.83 | 5.64 | 0.6765 | true | 9 | 0.7742 | 0.61 | 12 | 0.35 | 58.06 | - |
| `g05d0-r1` | 15/15 | 2.64 | 0 | 0.4941 | 0.8793 | 0.8 | 0.83 | 5.939 | 0.6614 | true | 10 | 0.8846 | 0.72 | 12 | 0.32 | 61.54 | - |
| `g05d0-r2` | 15/15 | 2.46 | 0 | 0.5368 | 0.8842 | 0.82 | 0.84 | 5.71 | 0.6934 | true | 10 | 0.95 | 0.66 | 8 | 0.34 | 65 | - |
| `g05d0-r3` | 15/15 | 2.53 | 0 | 0.5136 | 0.8828 | 0.81 | 0.83 | 5.779 | 0.6829 | true | 10 | 0.8462 | 0.73 | 9 | 0.34 | 61.54 | - |
| `g05d0-r4` | 15/15 | 2.52 | 0 | 0.562 | 0.8879 | 0.83 | 0.85 | 5.467 | 0.7094 | true | 11 | 0.8846 | 0.7 | 8 | 0.35 | 57.69 | - |
| `g05d0-r5` | 15/15 | 2.36 | 0 | 0.5906 | 0.8913 | 0.83 | 0.85 | 5.286 | 0.7195 | true | 10 | 0.9545 | 0.69 | 9 | 0.33 | 63.64 | - |
| `g05d0-r7` | 15/15 | 3.31 | 0 | 0.5132 | 0.8847 | 0.81 | 0.84 | 5.702 | 0.6777 | true | 11 | 0.95 | 0.67 | 8 | 0.33 | 55 | - |
| `g05d0-v2` | 15/15 | 1.98 | 0 | 0.5168 | 0.8823 | 0.81 | 0.83 | 5.852 | 0.678 | true | 11 | 1 | 0.73 | 7 | 0.35 | 68.42 | - |
| `g05d0-v3` | 15/15 | 2.32 | 0 | 0.4576 | 0.8791 | 0.81 | 0.83 | 5.826 | 0.6752 | true | 10 | 0.8571 | 0.64 | 8 | 0.36 | 57.14 | - |
| `g05d0-v4` | 15/15 | 2.6 | 0 | 0.5404 | 0.8855 | 0.81 | 0.83 | 5.806 | 0.6767 | true | 11 | 0.88 | 0.72 | 9 | 0.36 | 60 | - |
| `g05d0-v5` | 15/15 | 3.01 | 0 | 0.4461 | 0.8884 | 0.81 | 0.83 | 5.76 | 0.6428 | true | 11 | 0.75 | 0.7 | 13 | 0.33 | 64.29 | - |
| `g05d0-v7` | 15/15 | 1.59 | 0 | 0.5052 | 0.8818 | 0.77 | 0.82 | 5.843 | 0.6051 | true | 10 | 0.9565 | 0.64 | 8 | 0.36 | 65.22 | - |
| `g05d0-v8` | 15/15 | 3.1 | 0 | 0.5146 | 0.8758 | 0.8 | 0.82 | 6.06 | 0.6766 | true | 10 | 0.8571 | 0.73 | 10 | 0.36 | 60.71 | - |
| `g05d0-w1` | 15/15 | 2.29 | 0 | 0.5014 | 0.8844 | 0.82 | 0.84 | 5.693 | 0.6917 | true | 11 | 0.88 | 0.73 | 8 | 0.33 | 60 | - |
| `g05d0-w3` | 15/15 | 3.1 | 0 | 0.4609 | 0.8775 | 0.79 | 0.82 | 5.9 | 0.6432 | true | 10 | 0.8 | 0.64 | 10 | 0.34 | 56.67 | - |
| `g05d0-w4` | 15/15 | 3.3 | 0 | 0.4894 | 0.8812 | 0.78 | 0.83 | 5.761 | 0.6266 | true | 10 | 0.7742 | 0.64 | 12 | 0.34 | 58.06 | - |
| `g05d0-w8` | 15/15 | 2.34 | 0 | 0.5135 | 0.8859 | 0.78 | 0.82 | 5.685 | 0.6303 | true | 10 | 0.8077 | 0.65 | 8 | 0.34 | 57.69 | - |
| `g05d0-w9` | 15/15 | 2.28 | 0 | 0.5106 | 0.8838 | 0.81 | 0.84 | 5.65 | 0.6758 | true | 10 | 0.8846 | 0.66 | 9 | 0.35 | 57.69 | - |
| `nk-M3-A23S` | 15/15 | 3.03 | 0 | 0.4356 | 0.8686 | 0.8 | 0.81 | 6.423 | 0.6416 | true | 10 | 0.9545 | 0.62 | 11 | 0.39 | 54.55 | - |
| `nk-M3-G42S` | 15/15 | 2.36 | 0 | 0.3685 | 0.8678 | 0.79 | 0.8 | 6.719 | 0.6154 | true | 11 | 0.9545 | 0.74 | 12 | 0.38 | 54.55 | - |
| `nk-M3-T28S` | 15/15 | 2.85 | 0 | 0.3983 | 0.8665 | 0.81 | 0.8 | 6.417 | 0.6607 | true | 11 | 0.9524 | 0.7 | 9 | 0.4 | 52.38 | - |
| `nk-M3-V5T` | 15/15 | 3.14 | 0 | 0.4622 | 0.871 | 0.82 | 0.82 | 6.145 | 0.6927 | true | 11 | 0.9524 | 0.72 | 10 | 0.39 | 47.62 | - |
| `nk-M4g` | 15/15 | 3.06 | 0 | 0.448 | 0.8717 | 0.81 | 0.81 | 6.32 | 0.6466 | true | 11 | 0.9524 | 0.7 | 10 | 0.38 | 52.38 | - |
| `nk-M4h` | 15/15 | 2.96 | 0 | 0.3791 | 0.8685 | 0.8 | 0.8 | 6.55 | 0.6215 | true | 11 | 0.9048 | 0.61 | 10 | 0.39 | 52.38 | - |
| `nk-M4j` | 15/15 | 3.1 | 0 | 0.422 | 0.8689 | 0.81 | 0.82 | 6.302 | 0.67 | true | 11 | 0.95 | 0.72 | 9 | 0.39 | 50 | - |
| `nk-M4k` | 15/15 | 3.04 | 0 | 0.445 | 0.8733 | 0.82 | 0.82 | 6.081 | 0.6896 | true | 11 | 0.9524 | 0.65 | 9 | 0.39 | 52.38 | - |
| `nk-M4l` | 15/15 | 3.13 | 0 | 0.4067 | 0.8699 | 0.79 | 0.8 | 6.552 | 0.6032 | true | 11 | 0.9583 | 0.69 | 12 | 0.39 | 50 | - |
| `nk-M4m` | 15/15 | 2.91 | 0 | 0.4844 | 0.8737 | 0.82 | 0.83 | 6.013 | 0.7064 | true | 11 | 0.95 | 0.69 | 11 | 0.39 | 55 | - |
| `nk-M4o` | 15/15 | 2.86 | 0 | 0.4541 | 0.8738 | 0.82 | 0.82 | 6.133 | 0.6774 | true | 11 | 0.9524 | 0.7 | 8 | 0.39 | 52.38 | - |
| `nk-M5c` | 15/15 | 2.69 | 0 | 0.4588 | 0.8703 | 0.82 | 0.83 | 6.145 | 0.6902 | true | 10 | 1 | 0.65 | 10 | 0.37 | 47.37 | - |
| `nk-M5d` | 15/15 | 2.58 | 0 | 0.4714 | 0.8759 | 0.83 | 0.83 | 5.87 | 0.7194 | true | 10 | 0.9545 | 0.7 | 9 | 0.36 | 54.55 | - |
| `nk-M6b` | 15/15 | 2.34 | 0 | 0.4859 | 0.8767 | 0.83 | 0.82 | 5.991 | 0.7143 | true | 11 | 0.95 | 0.67 | 12 | 0.35 | 50 | - |
| `nk-M7a` | 15/15 | 3.12 | 0 | 0.4347 | 0.8709 | 0.79 | 0.8 | 6.503 | 0.6076 | true | 11 | 0.9524 | 0.7 | 10 | 0.36 | 52.38 | - |
| `nk-M7b` | 15/15 | 2.58 | 0 | 0.4406 | 0.8713 | 0.82 | 0.82 | 6.089 | 0.6879 | true | 11 | 0.9474 | 0.64 | 10 | 0.36 | 52.63 | - |
| `nk-M7c` | 15/15 | 2.79 | 0 | 0.4714 | 0.8766 | 0.82 | 0.82 | 5.915 | 0.6969 | true | 11 | 0.9545 | 0.65 | 10 | 0.36 | 54.55 | - |
| `nk-M7d` | 15/15 | 2.87 | 0 | 0.4641 | 0.8736 | 0.83 | 0.83 | 5.97 | 0.7068 | true | 10 | 0.9545 | 0.72 | 12 | 0.36 | 54.55 | - |
| `nk-M7e` | 15/15 | 2.91 | 0 | 0.4361 | 0.8737 | 0.81 | 0.82 | 6.214 | 0.663 | true | 11 | 0.9545 | 0.69 | 11 | 0.37 | 50 | - |
| `nk-M7f` | 15/15 | 2.44 | 0 | 0.2917 | 0.863 | 0.79 | 0.8 | 6.629 | 0.6146 | true | 10 | 0.9545 | 0.67 | 12 | 0.37 | 54.55 | - |
| `nk-M7g` | 15/15 | 2.89 | 0 | 0.3961 | 0.8725 | 0.8 | 0.81 | 6.457 | 0.6318 | true | 11 | 1 | 0.68 | 9 | 0.36 | 52.63 | - |
| `nk-M7h` | 15/15 | 2.83 | 0 | 0.4496 | 0.871 | 0.81 | 0.82 | 6.286 | 0.6753 | true | 10 | 0.9167 | 0.65 | 10 | 0.36 | 54.17 | - |
| `nk-M7i` | 15/15 | 2.69 | 0 | 0.3953 | 0.8701 | 0.81 | 0.81 | 6.326 | 0.6563 | true | 11 | 0.9524 | 0.67 | 8 | 0.39 | 57.14 | - |
| `nk-M7k` | 15/15 | 2.63 | 0 | 0.4542 | 0.8722 | 0.82 | 0.83 | 6.001 | 0.7028 | true | 11 | 1 | 0.66 | 11 | 0.37 | 50 | - |
| `nk-M7l` | 15/15 | 2.79 | 0 | 0.4599 | 0.8708 | 0.82 | 0.82 | 6.116 | 0.7064 | true | 11 | 0.9524 | 0.67 | 9 | 0.37 | 52.38 | - |
| `nk-M8a` | 15/15 | 3.08 | 0 | 0.4991 | 0.8742 | 0.82 | 0.82 | 6.072 | 0.6901 | true | 10 | 0.9524 | 0.66 | 11 | 0.38 | 52.38 | - |
| `nk-M8e` | 15/15 | 2.98 | 0 | 0.4865 | 0.8766 | 0.82 | 0.82 | 6.212 | 0.6803 | true | 11 | 0.9545 | 0.69 | 12 | 0.37 | 54.55 | - |
| `nk-M8g` | 15/15 | 2.61 | 0 | 0.4462 | 0.8716 | 0.82 | 0.82 | 6.054 | 0.6902 | true | 10 | 0.9565 | 0.68 | 8 | 0.35 | 52.17 | - |
| `nk-M8i` | 15/15 | 2.83 | 0 | 0.4714 | 0.8744 | 0.83 | 0.82 | 6.017 | 0.7033 | true | 11 | 0.9545 | 0.65 | 9 | 0.37 | 50 | - |
| `nk-M8k` | 15/15 | 2.91 | 0 | 0.4361 | 0.8737 | 0.81 | 0.82 | 6.214 | 0.663 | true | 11 | 0.9545 | 0.69 | 11 | 0.37 | 50 | - |
| `nk-M8l` | 15/15 | 2.76 | 0 | 0.4855 | 0.8762 | 0.83 | 0.83 | 5.878 | 0.7167 | true | 11 | 0.95 | 0.68 | 10 | 0.37 | 55 | - |
| `nk-M9a` | 15/15 | 2.65 | 0 | 0.3979 | 0.8677 | 0.79 | 0.81 | 6.446 | 0.6204 | true | 11 | 0.9524 | 0.71 | 8 | 0.37 | 52.38 | - |
| `ts-3a` | 15/15 | 1.8 | 0 | 0.3681 | 0.8722 | 0.8 | 0.8 | 6.402 | 0.6269 | true | 10 | 0.9091 | 0.67 | 11 | 0.4 | 50 | - |
| `ts-3e` | 15/15 | 1.78 | 0 | 0.3618 | 0.8707 | 0.79 | 0.8 | 6.413 | 0.6219 | true | 10 | 0.8636 | 0.65 | 10 | 0.4 | 50 | - |
| `ts-4a` | 15/15 | 1.67 | 0 | 0.3318 | 0.8695 | 0.79 | 0.8 | 6.488 | 0.6195 | true | 10 | 0.913 | 0.67 | 10 | 0.39 | 47.83 | - |
| `ts-5b` | 15/15 | 2.33 | 0 | 0.3609 | 0.8667 | 0.79 | 0.8 | 6.628 | 0.6341 | true | 11 | 0.9545 | 0.7 | 12 | 0.38 | 54.55 | - |
| `ctl-raw-d0` | 14/15 | 1.88 | 0 | 0.5246 | 0.8822 | 0.79 | 0.82 | 5.977 | 0.6336 | true | 11 | 0.8696 | 0.7 | 8 | 0.44 | 65.22 | surface_hydrophobicity |
| `g05d1-s` | 14/15 | 4.48 | 0 | 0.3857 | 0.8522 | 0.79 | 0.8 | 6.459 | 0.6421 | true | 9 | 0.7857 | 0.64 | 10 | 0.39 | 42.86 | interface_hydrophobicity |
| `nk-M3` | 14/15 | 2.86 | 0 | 0.4469 | 0.8732 | 0.82 | 0.82 | 6.18 | 0.6702 | true | 11 | 0.9091 | 0.69 | 10 | 0.41 | 54.55 | surface_hydrophobicity |
| `ctl-raw-d1` | stage-I short-circuit | not_eval | not_eval | 0.0096 | 0.7345 | 0.12 | 0.52 | 16.32 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-f6` | stage-I short-circuit | not_eval | not_eval | 0.0181 | 0.7441 | 0.3 | 0.59 | 12.89 | 0.01279 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-m` | stage-I short-circuit | not_eval | not_eval | 0.2034 | 0.86 | 0.66 | 0.75 | 7.241 | 0.3955 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, ipsae |
| `g05d0-r10` | stage-I short-circuit | not_eval | not_eval | 0.0181 | 0.7441 | 0.3 | 0.59 | 12.89 | 0.01279 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-r6` | stage-I short-circuit | not_eval | not_eval | 0.4554 | 0.8596 | 0.76 | 0.8 | 6.645 | 0.5775 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d0-r8` | stage-I short-circuit | not_eval | not_eval | 0.4692 | 0.8757 | 0.77 | 0.81 | 6.351 | 0.5873 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d0-r9` | stage-I short-circuit | not_eval | not_eval | 0.0099 | 0.6248 | 0.14 | 0.53 | 16.82 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-s` | stage-I short-circuit | not_eval | not_eval | 0.4245 | 0.8752 | 0.76 | 0.82 | 6.068 | 0.5945 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d0-v1` | stage-I short-circuit | not_eval | not_eval | 0.0102 | 0.6951 | 0.15 | 0.54 | 15.93 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-v6` | stage-I short-circuit | not_eval | not_eval | 0.0107 | 0.6593 | 0.16 | 0.53 | 16.07 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-w2` | stage-I short-circuit | not_eval | not_eval | 0.0107 | 0.7871 | 0.14 | 0.53 | 15.02 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-w5` | stage-I short-circuit | not_eval | not_eval | 0.0176 | 0.7474 | 0.3 | 0.59 | 12.87 | 0.01219 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-w6` | stage-I short-circuit | not_eval | not_eval | 0.013 | 0.7428 | 0.21 | 0.56 | 14.11 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0-w7` | stage-I short-circuit | not_eval | not_eval | 0.0104 | 0.6944 | 0.14 | 0.53 | 16.28 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0x1` | stage-I short-circuit | not_eval | not_eval | 0.0098 | 0.633 | 0.17 | 0.55 | 17.12 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0x2` | stage-I short-circuit | not_eval | not_eval | 0.0149 | 0.7956 | 0.26 | 0.54 | 13.47 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d0x3` | stage-I short-circuit | not_eval | not_eval | 0.0962 | 0.8217 | 0.58 | 0.7 | 9.361 | 0.2081 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d10-s` | stage-I short-circuit | not_eval | not_eval | 0.0168 | 0.6224 | 0.53 | 0.62 | 15.14 | 0.0336 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d10x1` | stage-I short-circuit | not_eval | not_eval | 0.0123 | 0.7927 | 0.2 | 0.54 | 14.04 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d11-m` | stage-I short-circuit | not_eval | not_eval | 0.021 | 0.6695 | 0.41 | 0.62 | 14.36 | 0.0151 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d11-s` | stage-I short-circuit | not_eval | not_eval | 0.0162 | 0.7345 | 0.25 | 0.56 | 14.89 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d12-s` | stage-I short-circuit | not_eval | not_eval | 0.4086 | 0.8617 | 0.75 | 0.8 | 6.628 | 0.5158 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d12x1` | stage-I short-circuit | not_eval | not_eval | 0.0147 | 0.8127 | 0.29 | 0.58 | 13.08 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d13-m` | stage-I short-circuit | not_eval | not_eval | 0.0103 | 0.697 | 0.16 | 0.54 | 15.52 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d13-s` | stage-I short-circuit | not_eval | not_eval | 0.0102 | 0.6983 | 0.15 | 0.53 | 16.21 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d14-s` | stage-I short-circuit | not_eval | not_eval | 0.0862 | 0.6989 | 0.78 | 0.7 | 12.2 | 0.4914 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_ptm, external_pae, ipsae |
| `g05d14x3` | stage-I short-circuit | not_eval | not_eval | 0.0165 | 0.6318 | 0.5 | 0.6 | 16.09 | 0.01239 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d15-s` | stage-I short-circuit | not_eval | not_eval | 0.0129 | 0.7035 | 0.2 | 0.53 | 15.06 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d15x3` | stage-I short-circuit | not_eval | not_eval | 0.0618 | 0.8372 | 0.53 | 0.69 | 9.148 | 0.09733 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d16-s` | stage-I short-circuit | not_eval | not_eval | 0.4113 | 0.8663 | 0.76 | 0.8 | 6.655 | 0.581 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d16x0` | stage-I short-circuit | not_eval | not_eval | 0.4113 | 0.8663 | 0.76 | 0.8 | 6.655 | 0.581 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `g05d17-s` | stage-I short-circuit | not_eval | not_eval | 0.0221 | 0.7236 | 0.38 | 0.63 | 12.99 | 0.01308 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d17x1` | stage-I short-circuit | not_eval | not_eval | 0.3304 | 0.8708 | 0.72 | 0.79 | 6.485 | 0.4616 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_iptm, external_ptm, ipsae |
| `g05d18-m` | stage-I short-circuit | not_eval | not_eval | 0.0174 | 0.7017 | 0.36 | 0.62 | 13.04 | 0.01235 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d18-s` | stage-I short-circuit | not_eval | not_eval | 0.014 | 0.6477 | 0.27 | 0.6 | 14.57 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d19-s` | stage-I short-circuit | not_eval | not_eval | 0.013 | 0.7508 | 0.26 | 0.54 | 14.76 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d19x1` | stage-I short-circuit | not_eval | not_eval | 0.014 | 0.7284 | 0.28 | 0.55 | 13.95 | 0.0101 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d1x2` | stage-I short-circuit | not_eval | not_eval | 0.0135 | 0.7803 | 0.24 | 0.55 | 14.31 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d20-s` | stage-I short-circuit | not_eval | not_eval | 0.0089 | 0.5829 | 0.1 | 0.51 | 18.14 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d20x1` | stage-I short-circuit | not_eval | not_eval | 0.0102 | 0.7026 | 0.12 | 0.52 | 15.94 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d21-m` | stage-I short-circuit | not_eval | not_eval | 0.1278 | 0.8395 | 0.61 | 0.73 | 8.572 | 0.2613 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d21-s` | stage-I short-circuit | not_eval | not_eval | 0.0098 | 0.7112 | 0.12 | 0.51 | 16.05 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d22-m` | stage-I short-circuit | not_eval | not_eval | 0.0153 | 0.7942 | 0.31 | 0.57 | 13.05 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d22-s` | stage-I short-circuit | not_eval | not_eval | 0.0336 | 0.821 | 0.45 | 0.64 | 10.97 | 0.01304 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d23-s` | stage-I short-circuit | not_eval | not_eval | 0.0103 | 0.7135 | 0.16 | 0.51 | 16.79 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d23x1` | stage-I short-circuit | not_eval | not_eval | 0.0123 | 0.7715 | 0.21 | 0.53 | 14.67 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d24x3` | stage-I short-circuit | not_eval | not_eval | 0.0134 | 0.7501 | 0.25 | 0.57 | 14.12 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d25x0` | stage-I short-circuit | not_eval | not_eval | 0.0114 | 0.7295 | 0.19 | 0.53 | 15.74 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d26x3` | stage-I short-circuit | not_eval | not_eval | 0.0118 | 0.7417 | 0.2 | 0.57 | 14.42 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d27x1` | stage-I short-circuit | not_eval | not_eval | 0.0119 | 0.6398 | 0.21 | 0.57 | 14.87 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d28x2` | stage-I short-circuit | not_eval | not_eval | 0.0157 | 0.7666 | 0.25 | 0.56 | 13.64 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d29x0` | stage-I short-circuit | not_eval | not_eval | 0.0116 | 0.675 | 0.2 | 0.55 | 15.13 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d2x2` | stage-I short-circuit | not_eval | not_eval | 0.0096 | 0.6898 | 0.12 | 0.53 | 16.23 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d31x1` | stage-I short-circuit | not_eval | not_eval | 0.0112 | 0.6996 | 0.19 | 0.53 | 15.16 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d3x1` | stage-I short-circuit | not_eval | not_eval | 0.0125 | 0.7956 | 0.23 | 0.56 | 13.81 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d4x3` | stage-I short-circuit | not_eval | not_eval | 0.0095 | 0.5869 | 0.1 | 0.51 | 18.39 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d6x0` | stage-I short-circuit | not_eval | not_eval | 0.0122 | 0.7699 | 0.18 | 0.53 | 14.65 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d7x2` | stage-I short-circuit | not_eval | not_eval | 0.0544 | 0.8091 | 0.52 | 0.67 | 10.49 | 0.07399 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `g05d8x1` | stage-I short-circuit | not_eval | not_eval | 0.0101 | 0.7927 | 0.11 | 0.53 | 15.84 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `g05d9x3` | stage-I short-circuit | not_eval | not_eval | 0.0109 | 0.7926 | 0.13 | 0.52 | 14.98 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M3-A74S` | stage-I short-circuit | not_eval | not_eval | 0.0108 | 0.787 | 0.11 | 0.53 | 15.12 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4i` | stage-I short-circuit | not_eval | not_eval | 0.0108 | 0.7821 | 0.13 | 0.52 | 15.17 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4n` | stage-I short-circuit | not_eval | not_eval | 0.0106 | 0.7868 | 0.12 | 0.52 | 15.25 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4p` | stage-I short-circuit | not_eval | not_eval | 0.0112 | 0.7846 | 0.12 | 0.51 | 15.41 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4q` | stage-I short-circuit | not_eval | not_eval | 0.0092 | 0.5522 | 0.12 | 0.53 | 17.76 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4r` | stage-I short-circuit | not_eval | not_eval | 0.3363 | 0.8433 | 0.73 | 0.77 | 7.163 | 0.5224 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_iptm, external_ptm, ipsae |
| `nk-M4s` | stage-I short-circuit | not_eval | not_eval | 0.0109 | 0.7598 | 0.16 | 0.52 | 14.96 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4t` | stage-I short-circuit | not_eval | not_eval | 0.3956 | 0.8456 | 0.8 | 0.78 | 7.162 | 0.6335 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `nk-M4u` | stage-I short-circuit | not_eval | not_eval | 0.0111 | 0.784 | 0.12 | 0.51 | 15.31 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M4v` | stage-I short-circuit | not_eval | not_eval | 0.0119 | 0.6803 | 0.31 | 0.58 | 14.98 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M5a` | stage-I short-circuit | not_eval | not_eval | 0.0111 | 0.7825 | 0.12 | 0.52 | 15.19 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M5b` | stage-I short-circuit | not_eval | not_eval | 0.3974 | 0.8675 | 0.79 | 0.8 | 6.663 | 0.5942 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `nk-M5e` | stage-I short-circuit | not_eval | not_eval | 0.0109 | 0.7801 | 0.11 | 0.51 | 15.55 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M5f` | stage-I short-circuit | not_eval | not_eval | 0.011 | 0.7762 | 0.11 | 0.51 | 15.94 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M6a` | stage-I short-circuit | not_eval | not_eval | 0.0117 | 0.7624 | 0.28 | 0.56 | 14.18 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M7j` | stage-I short-circuit | not_eval | not_eval | 0.3451 | 0.8642 | 0.79 | 0.79 | 6.752 | 0.6149 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `nk-M8b` | stage-I short-circuit | not_eval | not_eval | 0.0118 | 0.7386 | 0.16 | 0.52 | 14.79 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M8c` | stage-I short-circuit | not_eval | not_eval | 0.0111 | 0.7864 | 0.11 | 0.52 | 15.24 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M8d` | stage-I short-circuit | not_eval | not_eval | 0.0114 | 0.7194 | 0.14 | 0.52 | 15.47 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M8f` | stage-I short-circuit | not_eval | not_eval | 0.0105 | 0.7807 | 0.11 | 0.51 | 15.41 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M8h` | stage-I short-circuit | not_eval | not_eval | 0.0112 | 0.7894 | 0.13 | 0.53 | 15.05 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M8j` | stage-I short-circuit | not_eval | not_eval | 0.0119 | 0.7664 | 0.22 | 0.57 | 13.05 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M9b` | stage-I short-circuit | not_eval | not_eval | 0.011 | 0.7798 | 0.12 | 0.51 | 15.15 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M9c` | stage-I short-circuit | not_eval | not_eval | 0.3356 | 0.8654 | 0.78 | 0.79 | 6.767 | 0.5756 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `nk-M9d` | stage-I short-circuit | not_eval | not_eval | 0.0109 | 0.7396 | 0.13 | 0.51 | 15.52 | 0 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_plddt, external_iptm, external_ptm, external_pae, ipsae |
| `nk-M9e` | stage-I short-circuit | not_eval | not_eval | 0.3855 | 0.8548 | 0.82 | 0.79 | 6.845 | 0.6809 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `nk-M9f` | stage-I short-circuit | not_eval | not_eval | 0.2506 | 0.8536 | 0.75 | 0.77 | 7.418 | 0.5215 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `ts-3b` | stage-I short-circuit | not_eval | not_eval | 0.2314 | 0.842 | 0.76 | 0.75 | 8.2 | 0.5187 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, external_pae, ipsae |
| `ts-3c` | stage-I short-circuit | not_eval | not_eval | 0.3019 | 0.8234 | 0.78 | 0.75 | 8.47 | 0.5621 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, external_pae, ipsae |
| `ts-3d` | stage-I short-circuit | not_eval | not_eval | 0.3942 | 0.8283 | 0.81 | 0.77 | 8.036 | 0.6594 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, external_pae |
| `ts-5a` | stage-I short-circuit | not_eval | not_eval | 0.3281 | 0.8662 | 0.78 | 0.8 | 6.548 | 0.5995 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | ipsae |
| `ts-5c` | stage-I short-circuit | not_eval | not_eval | 0.4133 | 0.8316 | 0.81 | 0.79 | 7.565 | 0.6715 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `ts-5d` | stage-I short-circuit | not_eval | not_eval | 0.3298 | 0.8651 | 0.78 | 0.79 | 6.683 | 0.6044 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `ts-5e` | stage-I short-circuit | not_eval | not_eval | 0.3364 | 0.8389 | 0.79 | 0.78 | 7.365 | 0.6363 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `ts-5f` | stage-I short-circuit | not_eval | not_eval | 0.3165 | 0.8643 | 0.78 | 0.79 | 6.701 | 0.5828 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `ts-5g` | stage-I short-circuit | not_eval | not_eval | 0.1697 | 0.8147 | 0.72 | 0.72 | 9.305 | 0.4247 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | pdockq2, external_iptm, external_ptm, external_pae, ipsae |
| `ts-5h` | stage-I short-circuit | not_eval | not_eval | 0.272 | 0.8634 | 0.78 | 0.79 | 6.821 | 0.6074 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm |
| `ts-5i` | stage-I short-circuit | not_eval | not_eval | 0.3236 | 0.8675 | 0.78 | 0.79 | 6.717 | 0.5891 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `ts-5j` | stage-I short-circuit | not_eval | not_eval | 0.2468 | 0.8618 | 0.75 | 0.77 | 7.099 | 0.5242 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `ts-5k` | stage-I short-circuit | not_eval | not_eval | 0.2819 | 0.8596 | 0.76 | 0.77 | 7.097 | 0.5477 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |
| `ts-6a` | stage-I short-circuit | not_eval | not_eval | 0.3256 | 0.864 | 0.78 | 0.79 | 6.872 | 0.5887 | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | not_eval | external_ptm, ipsae |

## 6. 证据文件（绝对路径）

- lane 根：`/data/fenyiliu/kangti/runs/20261015-rfk-vhh-sft-wave1-002/workers/route-a-anchored-gen/`
- 机器可读：`scorecard.json`（每条的 metrics/failed_rules/source/reward_output）、`design-provenance.json`、`report-table.md`
- 原始测量：`reward-p1..p18/{metrics.json,reward-report.json}`、`reward-p*/candidates/<id>/{design.pdb,prediction.pdb,geometry/relaxed.pdb,geometry/design_aligned_to_prediction.pdb,ipsae/complex_10_10.txt,numbering.json}`
- 生成产物：`rfa-g05/1_rfdiffusion.qv`、`mpnn-g05b/2_proteinmpnn.qv`、`extract-g05b/pdbs/`（128）、`gen-ab/`（A/B 转好的 128）
- 本地 est：`screen-artifacts/{refine-g05.json,refine-g05-mod.json,refine-g05-all.json,screen.json}`、`logs/scan-*.txt`
- 日志（原样保留，含失败）：`logs/`（`gen-rfa-g05.log`、`gen2-g05.log`、`reward-p*.log`、`design-*.log`）
- 送测切片：`slices/slice-panel*.json`（含 `slice-panelJ/Q/S.json` 的编号超时重投）

## 7. 下一步建议

1. **继续在获胜骨架 g05d0 上做表面集合定向重采样**（`{P87S,L11S,...}` 为核心；本 lane 收官批 `g05d0-r*` 即按此造）：
   实测命中率 ~57%（22/38），而同 lane 其它 MPNN 骨架合计 **0/44**、de novo 全链 0/49 过 `sc_rmsd`。
2. `nk-*` / `ts-*` 家族的单点衍生命中率最高（~60–75%），但先看母本 `external_ptm` 余量：ptm≈0.80 的母本（`ts-3a`）加不动。
3. 编号超时的条目（`ts-3b` 等）**已无一遗漏重投完**；后续 reward 若再遇 `Sequence numbering failed`，一律换新 `--output` 重投，不要当阴性。
4. 几何预筛可复用（`scripts/refine_surface.py --budget 0.375`）；但 `ipsae` 无法本地预测，测多少算多少。
5. 未做（时间不足）：BoltzGen `nanobody-anything` 种子骨架约束重设计（次线）。若要做得强制骨架/热点约束，并预留 ≥30 条实测配额。
6. 所有 15/15 的 `surface_hydrophobicity` 都在 0.33–0.40 临界带、`ipsae` 余量 0.005–0.12：**任何后续改动都必须重测**。
