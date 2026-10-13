# BoltzGen 固化环境使用说明（kangti 项目）

版本：0.3.2（PyPI）。安装记录见 `assets/manifests/boltzgen.json`。

## 布局

- Python 环境：`assets/envs/boltzgen/bin/boltzgen`（torch 2.7.1+cu126 + triton 3.3.0）
- 权重：`assets/models/boltzgen/`（HF 缓存布局，7.9GB，`boltzgen download` 直接可用）

## 容器内调用（VHH / 纳米抗体）

```bash
# GPU 必须走 gpu_lease（src/runtime.py），--gpus '"device=N"' + CUDA_VISIBLE_DEVICES=0
/data/fenyiliu/kangti/assets/envs/boltzgen/bin/boltzgen run design.yaml \
  --protocol nanobody-anything \
  --output results --num_designs 8 --budget 4 \
  --devices 1 --use_kernels false \
  --cache /data/fenyiliu/kangti/assets/models/boltzgen
```

**必须带 `--use_kernels false`**：cuequivariance_ops_torch 0.11.0 与 torch 2.7 内部 API 不兼容，
开内核会在 design 步骤炸掉（报错会误导你装 triton）。关内核只是慢一点，功能完整。

design.yaml 最小示例（抗原 + 7eow 骨架，已在 `tasks/boltzgen-smoke/` 实测跑通）：

```yaml
entities:
  - file:
      path: <抗原链 PDB>          # 如 ../../targets/<抗原>/target.pdb
      include:
        - chain: {id: A}
  - file:
      path:
        - scaffold-7eow.yaml       # 骨架设计规范，见 tasks/boltzgen-smoke/scaffold-7eow.yaml
```

骨架规范（scaffold-7eow.yaml）定义了 CDR1/2/3 的设计区间与插入长度范围，
直接复用 `tasks/boltzgen-smoke/scaffold-7eow.yaml` 即可；骨架结构文件
`tasks/boltzgen-smoke/7eow.cif`（caplacizumab，RCSB 下载）。

## 产出

- `results/final_ranked_designs/final_N_designs/rank*_*.cif` — 通过过滤的候选（抗原+设计链复合物）
- `results/final_ranked_designs/final_designs_metrics_N.csv` — 每条候选的指标
  （`designed_chain_sequence` 即 VHH 序列，`design_to_target_iptm` 等）
- 全流程五步：design → inverse_folding → folding → analysis → filtering，
  单卡 4 条设计约 5 分钟。

## 已知限制

- 安装必须用 PyPI 镜像（宿主直连 PyPI <0.3MB/s）；权重走 hf-mirror.com。
- 容器以 root 运行，产出文件宿主侧删不掉时需用容器 `rm -rf` 清理。
- triton 必须是 3.3.0（cuequivariance 硬要求），不要升级。
- 输出目录必须在容器内可写挂载（run 的 workers/ 目录）。
