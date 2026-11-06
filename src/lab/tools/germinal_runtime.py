"""Validate the pinned Germinal runtime before starting its scientific pipeline.

Run with the Germinal interpreter, including on remote compute workers. Package
checks need no GPU; the execution check runs real JAX/cuDNN and Torch kernels on
the leased GPU. Upstream source, model settings and filters remain untouched.
"""
from __future__ import annotations

import importlib.metadata
import json
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
FAILURE_PREFIX = "[kangti] environment check failed: "


def check_packages():
    manifest = json.loads((ROOT / "assets/manifests/germinal.json").read_text())
    contract = dict(manifest["runtime_packages"])
    for line in (ROOT / manifest["runtime_lock"]).read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            name, version = line.split('==', 1)
            if name in contract and contract[name] != version:
                raise RuntimeError(f"Conflicting runtime pins for {name}")
            contract[name] = version
    installed = {}
    for name, expected in contract.items():
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = None
        if actual != expected:
            raise RuntimeError(f"{name}: expected {expected}, installed {actual}; repair the pinned environment before retrying")
        installed[name] = actual
    # cu12 and cu13 wheels can own the same nvidia/cudnn files. Checking only
    # the surviving cu12 METADATA would miss that overwritten library.
    if any("cu13" in (d.metadata.get("Name") or "") for d in importlib.metadata.distributions()):
        raise RuntimeError("CUDA 13 packages are present in the pinned CUDA 12 environment; rebuild it before retrying")
    return installed


def check_gpu():
    import jax
    import jax.numpy as jnp
    import torch

    if not jax.devices("gpu") or not torch.cuda.is_available():
        raise RuntimeError("JAX and Torch must both have a usable CUDA device")
    # Enumeration alone succeeds even when creating a cuDNN handle fails.
    x = jnp.ones((1, 8, 8, 4), dtype=jnp.float32)
    kernel = jnp.ones((3, 3, 4, 4), dtype=jnp.float32)
    conv = jax.jit(lambda a, b: jax.lax.conv_general_dilated(
        a, b, (1, 1), "VALID", dimension_numbers=("NHWC", "HWIO", "NHWC")))
    value = conv(x, kernel).block_until_ready()
    if float(value[0, 0, 0, 0]) != 36.0:
        raise RuntimeError("JAX CUDA convolution returned an unexpected result")
    with torch.no_grad():
        tensor = torch.ones((16, 16), device="cuda")
        if float((tensor @ tensor)[0, 0]) != 16.0:
            raise RuntimeError("Torch CUDA matrix multiplication returned an unexpected result")
    torch.cuda.synchronize()
    return {"jax": str(jax.devices("gpu")), "torch": torch.cuda.get_device_name(0),
            "torch_cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version()}


def check_native():
    params = ROOT / 'assets/sources/germinal/params'
    # DAlphaBall is dynamically linked; the pinned DSSP is a static executable.
    for name, command in [('DAlphaBall.gcc', ['ldd', str(params / 'DAlphaBall.gcc')]),
                          ('dssp', [str(params / 'dssp'), '--version'])]:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        missing = [line.strip() for line in result.stdout.splitlines() if 'not found' in line]
        if result.returncode or missing:
            raise RuntimeError(f"Native dependencies for {name} are unavailable: "
                               + '; '.join(missing or [result.stderr.strip()]))


def main():
    try:
        packages = check_packages()
        if sys.argv[1:] == ["--check-packages"]:
            print(json.dumps({"packages": packages}), flush=True)
            return 0
        check_native()
        gpu = check_gpu()
    except Exception as exc:
        print(FAILURE_PREFIX + f"{type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return 78
    print("[kangti] environment ready: " + json.dumps({"packages": packages, "gpu": gpu}), flush=True)
    if sys.argv[1:] == ["--check-only"]:
        return 0
    source = ROOT / "assets/sources/germinal"
    sys.path.insert(0, str(source))
    sys.argv[0] = str(source / "run_germinal.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
