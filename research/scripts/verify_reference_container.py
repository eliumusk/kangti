"""Use the server's existing pinned bio image; no install, network, model or agent call."""
import argparse
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kangti.io import inside, now, read_json, write_json
from kangti.runtime.process import run_process


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--runtime", default="research/configs/runtimes/metric-reference.json")
    parser.add_argument("--config", default="research/configs/verification/ipsae-reference.json")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    cfg = read_json(inside(root, args.runtime))
    inside(root, args.config)
    image = cfg["docker_image"]
    if not image.startswith("sha256:") or cfg["network"] != "none" or cfg["gpu_required"] or not cfg["read_only_root"]:
        raise ValueError("Reference verification requires a pinned, offline, CPU-only image")
    stamp = now().replace(":", "").replace("+", "-")
    directory = root / "runs" / ("metric-reference-" + stamp)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "runtime-config.json", cfg)
    name = "kangti-ref-" + str(os.getpid()) + "-" + stamp[:8]
    argv = ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", str(cfg["pids_limit"]),
            "--memory", cfg["memory"], "--cpus", cfg["cpus"], "--user", f"{os.getuid()}:{os.getgid()}",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m", "-e", "PYTHONDONTWRITEBYTECODE=1",
            "--mount", f"type=bind,source={root},target=/project,readonly",
            "--mount", f"type=bind,source={directory},target=/output", "--workdir", "/project",
            "--entrypoint", "python3", image, "-m", "research.reference", "--root", "/project",
            "--config", args.config, "--run-dir", "/output/result"]
    try:
        result = run_process(argv, root, directory / "container-process", cfg["timeout_seconds"])
    finally:
        # A timed-out Docker client can leave its container alive.
        import subprocess
        subprocess.run(["docker", "rm", "--force", name], capture_output=True, timeout=20)
    print(directory)
    return 0 if result["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
