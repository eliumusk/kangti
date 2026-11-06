"""Build a separate, pinned Germinal environment; never modify the live runtime.

Validate real GPU execution and a full trajectory before promoting the result.
The CUDA 12.4 Torch wheel index is explicit; model weights remain in assets/models.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--python', default='/usr/bin/python3.12')
    parser.add_argument('--index', default='https://mirrors.aliyun.com/pypi/simple')
    args = parser.parse_args()
    destination = args.destination.resolve()
    if destination.exists() or destination == ROOT / 'assets/envs/germinal':
        parser.error('Use a new destination; the live runtime is never an install target')
    subprocess.run(['uv', 'venv', '--python', args.python, str(destination)], check=True)
    python = destination / 'bin/python'
    subprocess.run(['uv', 'pip', 'install', '--python', str(python), '--link-mode', 'copy',
                    '--index', 'https://download.pytorch.org/whl/cu124', '--default-index', args.index,
                    '--index-strategy', 'unsafe-best-match', '-r',
                    str(ROOT / 'assets/manifests/germinal-runtime.txt')], check=True)
    # Reuse the licensed, pinned distribution already installed by this project.
    # Copy the package tree, including Rosetta's database, and its metadata.
    origin = ROOT / 'assets/envs/biology/lib/python3.12/site-packages'
    site = destination / 'lib/python3.12/site-packages'
    for path in [origin / 'pyrosetta', *origin.glob('pyrosetta-*.dist-info')]:
        shutil.copytree(path, site / path.name, symlinks=True)
    for relative in ('assets/sources/germinal/colabdesign', 'assets/sources/germinal'):
        subprocess.run(['uv', 'pip', 'install', '--python', str(python), '--no-deps',
                        '--no-build-isolation', '-e', str(ROOT / relative)], check=True)
    for model in ('model-weights-ablang1-heavy', 'model-weights-ablang2-paired'):
        shutil.copytree(ROOT / 'assets/models/germinal/ablang' / model,
                        site / 'ablang2' / model, symlinks=True)
    subprocess.run(['uv', 'pip', 'check', '--python', str(python)], check=True)
    subprocess.run([str(python), str(ROOT / 'src/lab/tools/germinal_runtime.py'),
                    '--check-packages'], check=True)
    print(json.dumps({'environment': str(destination), 'status': 'packages_verified',
                      'next': 'Run CUDA kernels and a full production-container trajectory before promotion'}))


if __name__ == '__main__':
    main()
