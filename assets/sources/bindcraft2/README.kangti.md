# BindCraft2 固化环境使用说明（kangti 项目）

版本：commit `5bac63cd`（2026-09，PacesaLab）。安装记录见 `assets/manifests/bindcraft2.json`。

## 布局

- 源码：`assets/sources/bindcraft2/`（editable 安装，容器内只读挂载即可用）
- Python 环境：`assets/envs/bindcraft2/bin/bindcraft`（jax 0.11.2 + cuda12 + cuequivariance）
- AF2 参数：`assets/models/bindcraft2/alphafold/`（5.3GB，SHA256SUMS 已校验）
- ProteinMPNN 权重：随源码自带（`bindcraft/weights/proteinmpnn/`）

## 容器内调用

```bash
export BINDCRAFT_AF2_PARAMS=/data/fenyiliu/kangti/assets/models/bindcraft2/alphafold
export XLA_PYTHON_CLIENT_PREALLOCATE=false
# GPU 必须走 gpu_lease（src/runtime.py），设置 CUDA_VISIBLE_DEVICES 为租到的卡
/data/fenyiliu/kangti/assets/envs/bindcraft2/bin/bindcraft design settings.json
```

settings.json 复制 `assets/sources/bindcraft2/settings.vhh.template.json` 后只改 `<>` 占位即可（已在 `runs/archive/studies/smokes/bindcraft2-smoke/` 实测跑通）：

```json
{
  "targets": [{"name": "<抗原>", "target_path": "<抗原链 PDB>", "chains": "A", "hotspots": "<热点残基号>"}],
  "modality": "VHH",
  "forced_targeting": true,
  "number_of_final_designs": 20,
  "max_trajectories": 40,
  "project_folder": "results"
}
```

**不要往 settings.json 里加 BindCraft1 风格的键。** `modality: VHH` 已自带 scaffold、mutate_positions 和过滤器（`settings/modality/VHH.json`）；`targets[].chains` 填的是 PDB 里的链字母，而 `target_chain`/`binder_chain` 是 BindCraft2 内部链名前缀（默认 `target`/`binder`），不是 PDB 链字母。手写 `binder_chain: B` 报 `KeyError: B`；手写 `target_chain: A` 会把内部链改名，随后在 loss 计算报 `KeyError: 'target'`（2026-10-10 ARC-NL run 实测，`runs/20261010-arc-nl-vhh-gentools-env-001/workers/bindcraft/generation_failed_target.log`）。`binder_scaffold`、`binder_lengths` 同理已由 modality 提供，不需要手填。

参考：VHH modality + forced_targeting 配置语法已经容器内解析验证（`runs/20261010-ctla4-vhh-gentools-001/workers/bindcraft2/`）。

## 已知限制

- 安装必须用 PyPI 镜像（宿主直连 PyPI <0.3MB/s）。
- 轨迹输出目录必须在容器内可写挂载（run 的 workers/ 目录）。
- 编译缓存写在 project_folder/compile_cache，首次每张卡编译耗时数分钟属正常。
- 许可条款分区（学术/商用），正式产出前核对 `README_licensing_section.md`。
