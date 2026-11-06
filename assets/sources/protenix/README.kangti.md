# Protenix 固化说明（kangti）

- 上游：https://github.com/bytedance/Protenix；参考源码 commit `85767b811c40ed46e73a9b39519cf6bfca8701ba`。
- 运行环境来自官方 PyPI 包 `protenix==2.0.0`，不是把包版本号当成模型权重版本。
- 本轮模型：`protenix_base_default_v1.0.0`，公开 v1 权重；没有使用未公开授权的 Protenix-v2 权重。
- 独立环境：`assets/envs/protenix/`，系统 Python `/usr/bin/python3.12`，`torch==2.7.1+cu126`，`ninja==1.13.2`。
- 运行入口：`assets/envs/protenix/bin/protenix pred`。扩展编译需要本环境的 `bin/` 在 `PATH` 中。
- 根目录：`PROTENIX_ROOT_DIR=assets/models/protenix`（运行时须为绝对路径），不回落到用户 home 目录。
- 权重：`checkpoint/protenix_base_default_v1.0.0.pt`，官方地址 `https://protenix.tos-cn-beijing.volces.com/checkpoint/protenix_base_default_v1.0.0.pt`。
- 本协议必需的推理数据：`common/`，已校验核心文件。模板/在线 MSA 搜索在本任务中不使用，因此不把未完成的 `search_database` 下载算作已配置资源。本目录保留官方下载脚本与 `setup.py` 的原始副本；完整运行代码在固定 pip 包内。
- 缓存：项目统一的 `TORCH_EXTENSIONS_DIR`、HF 缓存和 GPU 锁。

V5 使用 `PYTHONPATH=src assets/envs/protenix/bin/python -m biology.v5_predict --request <shard.json> --output <new-dir>`。
靶点 A 使用冻结的 target-only MSA，binder B 使用显式单序列 A3M，禁止隐式在线 MSA 搜索；无模板。
每个 seed 两个 diffusion samples，取原生 `ranking_score` 的 `sample_0`。真实输出位于 `<job>/seed_<seed>/predictions/`。

原生 full_data 的 `atom_plddt` 为 0..1 且 JSON 保留两位小数，CIF 也保留两位小数。转换时允许且只允许相应舍入误差；token/atom/链映射必须验证。
