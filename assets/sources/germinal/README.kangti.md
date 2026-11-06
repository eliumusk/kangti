# Germinal 固化说明（kangti）

Germinal：VHH/纳米抗体 de novo 设计（AF2 梯度幻觉 + AbLang 引导 + AbMPNN 重设计 +
Chai-1/AF3 过滤）。我们的 reward 15 项规则阈值即 pin 自其
`configs/filter/final/vhh_pdl1.yaml`（见 `src/biology/reward.json` 的 source 字段）。

## 环境

- venv：`assets/envs/germinal/`（python 3.12；venv 的 bin/python 是 `/usr/bin/python3`
  软链——只能在**本机**或 **kangti-tools 容器**里用，远程宿主机直接跑会是 3.10）。
- 当前运行时：jax/jaxlib 0.5.3、torch 2.6.0+cu124、numpy 1.26.4、
  dm-haiku 0.0.13、chai-lab 0.6.1、ablang2 0.2.1（--no-deps）、
  rotary_embedding_torch 0.8.9（--no-deps）、pyrosetta 2026.29。
- 完整依赖：`assets/manifests/germinal-runtime.txt`；用 `scripts/build_germinal_environment.py --destination <新目录>` 重建，先验证再切换，禁止在运行环境中无约束升级。
- Chai 后端不需要 ColabFold。其可选 MSA 导入已移至对应函数，避免未使用的后端强制引入冲突依赖。运行入口 `src/lab/tools/germinal_runtime.py` 检查固定包版本和实际 JAX/cuDNN、Torch GPU 运算。

## 权重（全部本地，容器离线可用）

| 用途 | 位置 |
|---|---|
| AF2 参数 | 复用 `assets/models/bindcraft2/alphafold`（启动时 `af_params_dir=` 传入） |
| AbMPNN | 随 colabdesign fork 内置 `colabdesign/mpnn/weights_abmpnn/abmpnn.pkl` |
| AbLang2 | `assets/models/germinal/ablang/model-weights-ablang2-paired/` |
| Chai-1 | `assets/models/germinal/chai/downloads/`（设 `CHAI_DOWNLOADS_DIR` 指向它） |
| dssp / DAlphaBall | 仓库内 `params/` |

## 运行

冒烟测试样例：`runs/archive/studies/smokes/germinal-smoke/run_smoke.py`（gpu_lease 拿一张卡后跑
`run_germinal.py`，hydra 配置在 `runs/archive/studies/smokes/germinal-smoke/configs/`，生产配置用
仓库的 `configs/run/vhh_pdl1.yaml`，不要用冒烟的缩短版）。

环境变量：`CUDA_VISIBLE_DEVICES`（GPU UUID）、`JAX_PLATFORMS=cuda`、
`XLA_PYTHON_CLIENT_PREALLOCATE=false`、`CHAI_DOWNLOADS_DIR`、`HF_HOME`、`TORCH_HOME`、
`MPLBACKEND=Agg`、`HYDRA_FULL_ERROR=1`。

远程节点跑法（venv 依赖容器 python 3.12）：

```bash
ssh fenyi@<host> 'cd /data/fenyiliu/kangti && docker run --rm --gpus "\"device=N\"" \
  -e KANGTI_HOST=$(hostname) -v /data/fenyiliu/kangti:/data/fenyiliu/kangti \
  -w /data/fenyiliu/kangti/runs/archive/studies/<workdir> kangti-tools:ubuntu24-v1 \
  /data/fenyiliu/kangti/assets/envs/germinal/bin/python -u /data/fenyiliu/kangti/assets/sources/germinal/run_germinal.py ...'
```

## 本地 patch（均已在 manifest.json 登记或属运行器容错）

1. `germinal/filters/pyrosetta_utils.py`（manifest 钉住，含 patch 记录）：Rosetta 2026
   `set_interface` 字符串 → `DockingPartners.docking_partners_from_string("A_B")`，
   与 `src/biology/germinal.py` 同款。
2. `run_germinal.py`（未被 manifest 钉住）：单条轨迹容错——`germinal_design` 与两处
   `run_filters` 包 `_filters_safe`/try-except，崩溃只弃该轨迹不杀整批
   （2026-10-12 il3 批次被 BUNS/surf_vol UtilityExit 在轨迹 1 杀穿的教训）。

## 验证记录

- 2026-10-12 冒烟（ctla4，4 轨迹，缩短调度）：全链路通过，产出
  `runs/archive/studies/smokes/germinal-smoke/results/germinal_smoke/`（trajectories/designs.csv 等齐全，
  无报错；0 accepted 属科学结果——冒烟阈值虽放宽但调度太短，iPTM 0.11~0.28）。
