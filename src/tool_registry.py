"""Installed generators: one source for entry points, environments and evidence."""
import os
from pathlib import Path

from runtime import cache_environment


TOOLS = {
    "boltzgen": {
        "entry": ["assets/envs/boltzgen/bin/boltzgen"],
        "evidence": "assets/envs/boltzgen/README.kangti.md",
        "capability": "VHH generation; five-stage smoke verified",
        "environment": {},
    },
    "bindcraft2": {
        "entry": ["assets/envs/bindcraft2/bin/bindcraft"],
        "evidence": "assets/sources/bindcraft2/README.kangti.md",
        "capability": "VHH generation; production candidates verified",
        "environment": {"BINDCRAFT_AF2_PARAMS": "{root}/assets/models/bindcraft2/alphafold"},
    },
    "rfantibody": {
        "entry": ["assets/envs/rfantibody/bin/rfdiffusion"],
        "evidence": "assets/sources/rfantibody/README.kangti.md",
        "capability": "RFdiffusion / ProteinMPNN / RF2; full smoke verified",
        "environment": {"RFANTIBODY_WEIGHTS": "{root}/assets/models/rfantibody"},
    },
    "germinal": {
        "entry": ["assets/envs/germinal/bin/python", "assets/sources/germinal/run_germinal.py"],
        "evidence": "assets/sources/germinal/README.kangti.md",
        "capability": "VHH generation; smoke verified; accepted yield target-dependent",
        "environment": {"CHAI_DOWNLOADS_DIR": "{root}/assets/models/germinal/chai/downloads",
                        "MPLBACKEND": "Agg", "HYDRA_FULL_ERROR": "1"},
    },
    "iggm": {
        "entry": ["assets/envs/iggm/bin/python", "assets/sources/iggm/design.py"],
        "evidence": "assets/sources/iggm/README.kangti.md",
        "capability": "Structure prediction smoke verified; design modes require validation",
        "environment": {},
    },
}

RF_STAGES = ("rfdiffusion", "proteinmpnn", "rf2", "qvextract", "qvscorefile")


def command(root, tool, arguments, stage=None):
    spec = TOOLS[tool]
    if stage and (tool != "rfantibody" or stage not in RF_STAGES):
        raise ValueError("Stage is only supported for RFantibody")
    entry = [f"assets/envs/rfantibody/bin/{stage}"] if stage else spec["entry"]
    argv = [str(Path(root) / part) for part in entry]
    if any(not Path(part).is_file() for part in argv):
        raise FileNotFoundError(f"Installed entry missing: {argv}")
    return argv + list(arguments)


def environment(root, tool, gpu_uuid):
    env = os.environ.copy()
    # Scientific environments have incompatible numpy/JAX stacks.
    for key in ("PYTHONPATH", "PYTHONHOME", "LD_LIBRARY_PATH", "VIRTUAL_ENV"):
        env.pop(key, None)
    env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               CUDA_VISIBLE_DEVICES=gpu_uuid, PYTHONDONTWRITEBYTECODE="1",
               XLA_PYTHON_CLIENT_PREALLOCATE="false", JAX_PLATFORMS="cuda",
               OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4")
    cache_environment(env, root)
    env.update({k: v.format(root=root) for k, v in TOOLS[tool]["environment"].items()})
    bindir = Path(root) / "assets/envs" / tool / "bin"
    env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    return env
