#!/usr/bin/env python3
"""mBER VHH 冒烟：租一张 GPU 后跑 tasks/mber-smoke/vhh_settings_smoke.yml。

用法：python3 run_smoke.py
CLI import 挂起（10min）的根因是 jax 默认预分配 75% 显存与在跑任务争抢，
必须 XLA_PYTHON_CLIENT_PREALLOCATE=false 并只暴露租到的卡。
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))

from runtime import gpu_lease  # noqa: E402

SMOKE = ROOT / "tasks/mber-smoke"


def main():
    with gpu_lease(ROOT, list(range(8)), timeout=None, minimum_free_mb=20000) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10).strip()
        print(f"[smoke] leased GPU {gpu} ({uuid})", flush=True)
        env = os.environ.copy()
        env.update({
            "CUDA_VISIBLE_DEVICES": uuid,
            "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
            "XLA_PYTHON_CLIENT_MEM_FRACTION": "0.35",
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "HF_HOME": str(ROOT / "assets/cache/huggingface"),
            "TORCH_HOME": str(ROOT / "assets/cache/torch"),
            "OMP_NUM_THREADS": "4",
            "OPENBLAS_NUM_THREADS": "4",
            "MPLBACKEND": "Agg",
            "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
        })
        argv = [str(ROOT / "assets/envs/mber/bin/mber-vhh"),
                "--settings", str(SMOKE / "vhh_settings_smoke.yml"),
                "--no-animations", "--no-pickle"]
        return subprocess.run(argv, cwd=SMOKE, env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
