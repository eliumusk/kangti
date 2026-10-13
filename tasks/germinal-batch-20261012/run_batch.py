#!/usr/bin/env python3
"""Germinal batch runner (one target per process).

用法：python3 run_batch.py --target pdl1 --gpus 0,1,2,3,4,5,6,7
在本机直接跑（venv 需要 python 3.12），或在 kangti-tools 容器内跑（远程节点；
容器须 --gpus all 以便 lease 前探测各卡显存，并经 -e KANGTI_HOST=<宿主机名> 传入锁命名空间）。
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))

from runtime import gpu_lease  # noqa: E402

BATCH = ROOT / "tasks/germinal-batch-20261012"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, choices=("pdl1", "il3", "il20"))
    ap.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    ap.add_argument("--max-trajectories", type=int, default=100)
    args = ap.parse_args()
    ids = [int(x) for x in args.gpus.split(",") if x.strip()]
    with gpu_lease(ROOT, ids, timeout=None, minimum_free_mb=12000) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10,
        ).strip()
        print(f"[batch] {args.target} leased GPU {gpu} ({uuid})", flush=True)
        env = os.environ.copy()
        env.update({
            "CUDA_VISIBLE_DEVICES": uuid,
            "JAX_PLATFORMS": "cuda",
            "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
            "MPLBACKEND": "Agg",
            "HYDRA_FULL_ERROR": "1",
            "CHAI_DOWNLOADS_DIR": str(ROOT / "assets/models/germinal/chai/downloads"),
            "HF_HOME": str(ROOT / "assets/cache/huggingface"),
            "TORCH_HOME": str(ROOT / "assets/cache/torch"),
            "OMP_NUM_THREADS": "4",
            "OPENBLAS_NUM_THREADS": "4",
        })
        argv = [
            str(ROOT / "assets/envs/germinal/bin/python"), "-u",
            str(ROOT / "assets/sources/germinal/run_germinal.py"),
            "--config-path", str(BATCH / "configs"),
            "--config-name", "config",
            "run=vhh_prod",
            f"target={args.target}",
            "filter/initial=vhh_pdl1",
            "filter/final=vhh_pdl1",
            f"af_params_dir={ROOT}/assets/models/bindcraft2/alphafold",
            f"experiment_name=germinal_{args.target}",
            f"max_trajectories={args.max_trajectories}",
            f"max_hallucinated_trajectories={args.max_trajectories}",
            "max_passing_designs=64",
        ]
        proc = subprocess.run(argv, cwd=BATCH, env=env)
        return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
