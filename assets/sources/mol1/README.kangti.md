# Mol-1 固化说明（kangti）

- 上游：https://github.com/molence/Mol-1
- commit：`e6e64866ee89640a91cef7ee777a85f1d8be03bb`；发布版本 `1.0.0`。
- 独立环境：`assets/envs/mol1/`，Python 3.12；安装本目录的 `[cuda12]`，不得使用 CUDA 13 PyTorch。
- 权重：`assets/models/mol1/mol-1-base.pt`，官方地址 `https://mol-1-release.oss-cn-shanghai.aliyuncs.com/checkpoint/mol-1-base.pt`。
- 推理参考数据：同目录 `common/`、`search_database/`；来自上游 `scripts/database/download_mol_data.sh` 的 inference-only 数据。
- 环境变量：`MOL_ROOT_DIR=assets/models/mol1`（运行时须为绝对路径）；使用项目统一的 `CUDA_VISIBLE_DEVICES`、缓存和 GPU 锁。

V5 适配使用 `PYTHONPATH=src assets/envs/mol1/bin/python -m biology.v5_predict --request <shard.json> --output <new-dir>`。
输入为 A/B 两条蛋白链；使用冻结的靶点 MSA，binder 显式单序列 MSA，不使用模板或 affinity。
每个 seed 生成两个 diffusion samples，只取原生 `ranking_score` 最高的 `sample_0`，保留 CIF、summary confidence 和 full_data。

Agent 可选第二意见通过 campaign 内 `.bin/lab mol1 --structure <完整A/B PDB> --seed <非负整数>` 调用。
复用同一权重、靶点 MSA 和输出适配，额外返回预测 PDB 与 ipSAE/pDockQ2；不写 evaluation，不改变 Reward verdict。

原生 `atom_plddt` 是 0..1，CIF B-factor 是 0..100；PAE 按 token 索引。full_data JSON 会把 atom pLDDT 保留两位小数，而 CIF 精度更高；转换时使用 CIF 分数，并按此精度验证，不能把两种格式直接逐位比较。适配器必须校验结构、原子、token 映射，禁止静默转换。
