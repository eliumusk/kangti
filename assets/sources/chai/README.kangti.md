# Chai-1 固化说明（kangti）

- 上游包：PyPI `chai-lab==0.6.1`，项目 https://github.com/chaidiscovery/chai-lab 。
- 独立环境：`assets/envs/chai/`，Python 3.12，`torch==2.6.0+cu124`。不复用当前已升级至 CUDA 13 的 Germinal 环境。
- 权重与 ESM：复用 `assets/models/germinal/chai/downloads/`；`CHAI_DOWNLOADS_DIR` 指向其绝对路径，不重复保存权重。
- 缓存：项目 `assets/cache/huggingface`、`torch`；GPU 通过统一锁分配，禁止自动下载模型。
- 权重许可和上游来源见 `assets/manifests/germinal.json`。

V5 适配：`PYTHONPATH=src assets/envs/chai/bin/python -m biology.v5_predict --request <shard.json> --output <new-dir>`。
输入与原生输出目录分离。无模板、无 MSA server；本地协议使用序列和 ESM embedding。每个 seed 两个 diffusion samples，取原生 `aggregate_score` 最高者；保存该样本的 CIF 与对应 PAE。

Chai 的预测协议不同于 target-MSA 模型，跨模型阈值没有据此自动校准；结果只进入 V5 shadow 分析。
