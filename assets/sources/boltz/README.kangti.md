# Boltz-2 固化说明（kangti）

- 上游：https://github.com/jwohlwend/boltz
- commit：`b1ebfc46ecf57f5414e0d1a6f9027bbb122c53bc`；版本 `2.2.1`。
- 独立环境：`assets/envs/boltz/`，Python 3.12；`boltz[cuda]==2.2.1` + `torch==2.10.0`（CUDA 12）。不直接解析到 CUDA 13 的更新 PyTorch。
- 缓存与权重统一在 `assets/models/boltz/`；`BOLTZ_CACHE` 必须为该目录的绝对路径。
- 结构权重 `boltz2_conf.ckpt`；`mols/`、`ccd.pkl` 是推理参考数据。`boltz2_aff.ckpt` 仅因官方下载流程保留，不参与 VHH V5 评分。
- 使用项目统一的 GPU 锁、HF 缓存和 `CUDA_VISIBLE_DEVICES`。不启用 MSA server、模板或 inference-time potentials。

V5 适配使用 `PYTHONPATH=src assets/envs/boltz/bin/python -m biology.v5_predict --request <shard.json> --output <new-dir>`。
输入 A 为靶点、B 为 VHH；A 使用冻结的 target-only A3M，B 为 `msa: empty`。每个 seed 两个 diffusion samples，原生 confidence 排名第一为 `model_0`。

V5 只读取结构、PAE、pLDDT、PTM/ipTM；不读取 affinity 输出。原生 NPZ 与 CIF 一并保留，经映射校验后调用同一 pinned ipSAE。NPZ 的 pLDDT 是残基级数组；与 CIF 比对时先求每个残基的原子均值。原生 `pair_chains_iptm` 原值映射为 ipSAE 的 `chain_pair_iptm`，不重算分数。
