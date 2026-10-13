#!/usr/bin/env python3
"""Verify the germinal venv on a leased GPU: jax cuda, torch cuda, colabdesign
AF2 params load, AbLang1-heavy load from venv, PyRosetta init."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/data/fenyiliu/kangti")
sys.path.insert(0, str(ROOT / "src"))
from runtime import gpu_lease  # noqa: E402

CHECK = r"""
import os, time
t0=time.time()
import jax
print("jax", jax.__version__, jax.devices(), flush=True)
import torch
print("torch", torch.__version__, "cuda:", torch.cuda.is_available(), torch.cuda.get_device_name(0), flush=True)

import numpy as np
from colabdesign import mk_afdesign_model, mk_mpnn_model
af = mk_afdesign_model(protocol="binder", data_dir="/data/fenyiliu/kangti/assets/models/bindcraft2/alphafold",
                       use_multimer=True, num_recycles=0)
print("afdesign model OK, params loaded:", len(af._model_params), flush=True)

mpnn = mk_mpnn_model(model_name="abmpnn", weights="abmpnn")
print("abmpnn model OK", flush=True)

import ablang2
ab = ablang2.pretrained(model_to_use="ablang1-heavy", random_init=False, device="cuda")
print("ablang1-heavy OK", flush=True)

# exercise the exact path germinal uses (colabdesign CustomAbLang PLL gradient)
from colabdesign.ablang.model import CustomAbLang
cab = CustomAbLang(is_scfv=False, ablm_temp=0.6, ablm_method="pll", device=torch.device("cuda"))
fake_logits = torch.randn(20, 20, device="cuda")
grad, ll = cab.get_ablm_grad(fake_logits.cpu().numpy(), method="pll")
print("CustomAbLang pll grad OK:", grad.shape, "ll:", round(float(ll), 3), flush=True)

import pyrosetta
pyrosetta.init("-mute all")
print("pyrosetta OK", flush=True)
print(f"ALL CHECKS PASSED in {time.time()-t0:.1f}s", flush=True)
"""


def main():
    with gpu_lease(ROOT, [0, 1, 2, 3, 4, 5, 6, 7], timeout=None, minimum_free_mb=12000) as gpu:
        uuid = subprocess.check_output(
            ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
            text=True, timeout=10).strip()
        print(f"[verify] leased GPU {gpu} ({uuid})", flush=True)
        env = os.environ.copy()
        env.update({
            "CUDA_VISIBLE_DEVICES": uuid,
            "JAX_PLATFORMS": "cuda",
            "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
            "MPLBACKEND": "Agg",
        })
        proc = subprocess.run([str(ROOT / "assets/envs/germinal/bin/python"), "-u", "-c", CHECK],
                              env=env)
        return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
