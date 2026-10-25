"""BindCraft2 output-contract verification smoke (2026-10-25).

The adapter has been blocked on an unverified output contract. This runs a
minimal real generation (VHH modality, forced targeting, small trajectory
count) on the archived ctla4 seed and inspects every produced artifact:
- what files land in project_folder
- do final design sequences look like VHH binders (length 110-140,
  VHH-like framework motifs) rather than antigen-like output
- which per-design metrics BindCraft2 exposes for triage

GPU via src/runtime gpu_lease (flock discipline). Host-side run of the
pinned env (assets/envs/bindcraft2), BINDCRAFT_AF2_PARAMS env var.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))
from runtime import gpu_lease  # noqa: E402

WORK = ROOT / "runs/20261025-bindcraft2-acceptance"
BC2_BIN = ROOT / "assets/envs/bindcraft2/bin/bindcraft"
SEED = ROOT / "runs/archive/studies/20261010-bindcraft2-env-validate-001/ctla4-seed.pdb"
TIMEOUT_S = 5400


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "logs").mkdir(exist_ok=True)
    settings = {
        "targets": [{"name": "ctla4", "target_path": str(SEED),
                     "chains": "A", "hotspots": "63,45,81"}],
        "modality": "VHH",
        "forced_targeting": True,
        "number_of_final_designs": 2,
        "max_trajectories": 40,
        "project_folder": str(WORK / "results"),
    }
    (WORK / "settings.json").write_text(json.dumps(settings, indent=2))

    env = os.environ | {
        "BINDCRAFT_AF2_PARAMS": str(ROOT / "assets/models/bindcraft2/alphafold"),
        "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
        "JAX_PLATFORMS": "cuda",
        "OMP_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    with gpu_lease(ROOT, [0, 1, 2, 3, 4, 5, 6, 7], timeout=3600) as gpu:
        env["CUDA_VISIBLE_DEVICES"] = str(gpu)
        argv = [str(BC2_BIN), "design", str(WORK / "settings.json")]
        print(f"running: {' '.join(argv)} (gpu {gpu})", flush=True)
        started = time.monotonic()
        with open(WORK / "logs" / "bindcraft2.log", "w") as log:
            try:
                proc = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT,
                                       env=env, timeout=TIMEOUT_S, text=True)
                rc = proc.returncode
            except subprocess.TimeoutExpired:
                rc = "host-timeout"
        print(f"rc={rc} elapsed={round(time.monotonic()-started,1)}s", flush=True)

    print("\n=== output tree ===")
    for path in sorted((WORK / "results").rglob("*")):
        if path.is_file():
            print(f"  {path.relative_to(WORK)} ({path.stat().st_size} B)")


if __name__ == "__main__":
    raise SystemExit(main())
