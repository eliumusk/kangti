"""Install the pinned AF3 environment from previously downloaded, hashed assets."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
from urllib.parse import urlparse


root = Path(__file__).resolve().parents[2]
downloads = root / "shared/downloads"
python = root / "shared/envs/af3/bin/python"
logdir = root / "runs/environment-setup-20260929"
logdir.mkdir(parents=True, exist_ok=True)


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run(args, name, env=None):
    print(name, flush=True)
    path = logdir / (name + ".log")
    attempt = 1
    while path.exists():
        attempt += 1
        path = logdir / f"{name}-{attempt}.log"
    with path.open("w") as f:
        result = subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, env=env)
    if result.returncode:
        print(path.read_text()[-6000:], flush=True)
        raise SystemExit(result.returncode)


manifest = json.loads((root / "resources/environment/af3-linux-wheels.json").read_text())
wheels = []
for row in manifest:
    path = downloads / "af3-wheels" / Path(urlparse(row["url"]).path).name
    if sha256(path) != row["hash"].split(":")[1]:
        raise ValueError(f"Wheel digest mismatch: {path.name}")
    wheels.append(str(path))
run([str(python), "-m", "pip", "install", "--no-index", "--no-deps", *wheels], "af3-offline-dependencies")
run([str(python), "-m", "pip", "install", "--no-index", "--find-links", str(downloads / "setup-wheels"),
     "--find-links", str(downloads / "biology-wheels"), "scikit-build-core", "pybind11", "cmake", "ninja", "setuptools-scm"], "af3-build-tooling")
sources = downloads / "af3-build-sources"
records = json.loads((sources / "manifest.json").read_text()) + json.loads((sources / "extra-manifest.json").read_text())
flags = ["-DCIFPP_DOWNLOAD_CCD=OFF", "-DCIFPP_INSTALL_UPDATE_SCRIPT=OFF", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5", "-DBUILD_TESTING=OFF"]
for record in records:
    archive = sources / (record["name"] + ".tar.gz")
    if sha256(archive) != record["sha256"]:
        raise ValueError("CMake source digest mismatch")
    destination = sources / "extracted" / record["name"]
    destination.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as t:
        t.extractall(destination, filter="data")
    subdirs = [p for p in destination.iterdir() if p.is_dir()]
    if len(subdirs) != 1:
        raise ValueError("Unexpected source archive layout")
    flags.append(f'-DFETCHCONTENT_SOURCE_DIR_{record["name"].upper()}={subdirs[0]}')
env = os.environ.copy()
env.update(CMAKE_ARGS=" ".join(flags), CMAKE_BUILD_PARALLEL_LEVEL="8",
           PATH=str(python.parent) + os.pathsep + env["PATH"])
run([str(python), "-m", "pip", "install", "--no-index", "--no-deps", "--no-build-isolation",
     str(root / "shared/tools/alphafold3")], "af3-native-build", env)
print("AF3 package installed; run build_data after preparing components.cif", flush=True)
