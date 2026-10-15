#!/usr/bin/env python3
"""IgGM 冒烟：租一张 GPU 后跑 8q94 纳米抗体例子（README Example 1 nanobody）。

用法：python3 run_smoke.py
IgGM 运行时期望 CWD 下有 checkpoints/（os.getcwd()/checkpoints），
本目录的 checkpoints 是指向 assets/models/iggm/checkpoints 的软链。
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))

from runtime import gpu_lease  # noqa: E402

SMOKE = ROOT / "tasks/iggm-smoke"
SRC = ROOT / "assets/sources/iggm"


def main():
    with gpu_lease(ROOT, list(range(8)), timeout=None, minimum_free_mb=12000) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10).strip()
        print(f"[smoke] leased GPU {gpu} ({uuid})", flush=True)
        env = os.environ.copy()
        env.update({
            "CUDA_VISIBLE_DEVICES": uuid,
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "HF_HOME": str(ROOT / "assets/cache/huggingface"),
            "TORCH_HOME": str(ROOT / "assets/cache/torch"),
            "OMP_NUM_THREADS": "4",
            "OPENBLAS_NUM_THREADS": "4",
        })
        argv = [str(ROOT / "assets/envs/iggm/bin/python"), str(SRC / "design.py"),
                "--fasta", str(SRC / "examples/fasta.files.native/8q94_C_NA_A.fasta"),
                "--antigen", str(SRC / "examples/pdb.files.native/8q94_C_NA_A.pdb"),
                "--epitope", "109", "110", "111", "112", "113", "114", "115", "116", "117",
                "120", "121", "140", "141", "148", "149", "150", "151", "152", "153",
                "154", "155", "156", "157", "158", "159", "160", "161", "162", "163",
                "165", "166", "167",
                "--output", str(SMOKE / "output")]
        return subprocess.run(argv, cwd=SMOKE, env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
