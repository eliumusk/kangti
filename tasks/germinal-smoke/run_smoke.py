#!/usr/bin/env python3
"""Germinal smoke test runner (kangti).

Leases one GPU through the project gpu_lease mechanism (src/runtime.py),
then runs run_germinal.py against the CTLA4 target with smoke-sized settings.
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))

from runtime import gpu_lease  # noqa: E402

SMOKE = ROOT / "tasks/germinal-smoke"


def main():
    with gpu_lease(ROOT, [0, 1, 2, 3, 4, 5, 6, 7], timeout=None, minimum_free_mb=12000) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10,
        ).strip()
        print(f"[smoke] leased GPU {gpu} ({uuid})", flush=True)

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
            str(ROOT / "assets/envs/germinal/bin/python"),
            "-u",
            str(ROOT / "assets/sources/germinal/run_germinal.py"),
            "--config-path", str(SMOKE / "configs"),
            "--config-name", "config",
            "run=vhh_ctla4_smoke",
            "target=ctla4",
            "filter/initial=vhh_pdl1",
            "filter/final=vhh_pdl1",
            f"af_params_dir={ROOT}/assets/models/bindcraft2/alphafold",
            "experiment_name=germinal_smoke",
            "max_trajectories=4",
            "max_hallucinated_trajectories=4",
            "max_passing_designs=2",
        ]
        proc = subprocess.run(argv, cwd=SMOKE, env=env)
        return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
