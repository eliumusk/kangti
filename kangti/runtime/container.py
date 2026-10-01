"""Per-call Docker isolation when the host cannot run Codex's native sandbox."""
import os
from pathlib import Path
import subprocess
import uuid

from kangti.io import read_json


def docker_command(root, cfg, work, schema, argv, env, gpu=None, read_only=(), sessions=None, authenticate=True):
    root, work = Path(root).resolve(), Path(work).resolve()
    options = cfg.get("docker", {})
    auth_dir = Path(options.get("auth_dir", "~/.codex")).expanduser().resolve()
    toolchain = root / "toolchain"
    # Only executables inside this explicitly mounted toolchain are supported.
    if authenticate and not Path(argv[0]).resolve().is_relative_to(toolchain.resolve()):
        raise ValueError("Docker Codex executable must be inside project toolchain")
    name = "kangti-" + uuid.uuid4().hex
    cmd = ["docker", "run", "--rm", "--init", "--name", name, "-i",
           "--user", f"{os.getuid()}:{os.getgid()}", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--read-only",
           "--pids-limit", str(options.get("pids_limit", 256)), "--memory", options.get("memory", "2g"),
           "--cpus", str(options.get("cpus", 2)),
           "--network", options.get("network", "bridge"),
           "--tmpfs", "/tmp:rw,nosuid,nodev,size=256m",
           "--tmpfs", f"/home/codex:rw,nosuid,nodev,size=256m,uid={os.getuid()},gid={os.getgid()}",
           "--workdir", str(work), "--env", "HOME=/home/codex",
           "--env", "CODEX_HOME=/home/codex/.codex"]

    def mount(src, dst=None, writable=False):
        src = Path(src).resolve()
        if not src.exists() or "," in str(src) or "," in str(dst or src):
            raise ValueError(f"Invalid container mount: {src}")
        cmd.extend(["--mount", f"type=bind,src={src},dst={dst or src}" + ("" if writable else ",readonly")])

    mount(toolchain, toolchain)
    if toolchain.resolve() != toolchain:
        mount(toolchain)  # Agent backends resolve executable symlinks before launch.
    mount(work, writable=True)
    mount(schema, "/run/kangti-schema.json")
    if authenticate:
        mount(auth_dir / "auth.json", "/run/kangti-auth.json")
        mount(auth_dir / "config.toml", "/run/kangti-config.toml")
    if sessions is not None:
        sessions = Path(sessions).resolve()
        if not sessions.is_relative_to(work.parent) or sessions.is_relative_to(work):
            raise ValueError("Native sessions must belong to this attempt outside its workspace")
        sessions.mkdir(parents=True, exist_ok=True)
        cmd.extend(["--tmpfs", f"/home/codex/.codex:rw,nosuid,nodev,size=256m,uid={os.getuid()},gid={os.getgid()}"])
        mount(sessions, "/home/codex/.codex/sessions", writable=True)
    # No project root, unrelated runs, Docker socket or whole user home is exposed.
    for path in read_only:
        path = Path(path).resolve()
        runs = (root / "runs").resolve()
        experience = (root / "shared/experience").resolve()
        selected_record = path.parent == experience and path.suffix == ".json" and path.is_file()
        if not (path.is_relative_to(root) or path.is_relative_to(runs) or selected_record) or path in (root, runs):
            raise ValueError("Read-only task artifacts must be within this project")
        mount(path)
    if options.get("worker_python_site_packages") and (work / "task.json").exists():
        packages = (root / options["worker_python_site_packages"]).resolve()
        if not packages.is_relative_to((root / "shared/envs").resolve()):
            raise ValueError("Worker Python packages must belong to project environments")
        mount(root / "kangti", "/opt/kangti-code/kangti")
        mount(packages, "/opt/kangti-biology")
        cmd.extend(["--env", "PYTHONPATH=/opt/kangti-code:/opt/kangti-biology",
                    "--env", "PYTHONDONTWRITEBYTECODE=1", "--env", "OMP_NUM_THREADS=2",
                    "--env", "OPENBLAS_NUM_THREADS=2"])
    if cfg.get("toolbox") and (work / "task.json").exists():
        mount(work.parent / "control/tool-context.json", "/run/kangti-tools.json")
        cmd.extend(["--env", "KANGTI_TOOL_CONTEXT=/run/kangti-tools.json"])
        resources = list(cfg["toolbox"]["readonly_mounts"])
        # Measurement inputs belong to the selected protocol, not to a PD-L1
        # machine profile. Replay and agents receive the same immutable MSA.
        tool_context = read_json(work.parent / "control/tool-context.json")
        msa = tool_context.get("reward", {}).get("measurement_protocol", {}).get("target_msa")
        if msa:
            resources.append(msa["path"])
        for relative in dict.fromkeys(resources):
            source = (root / relative).resolve()
            shared = (root / "shared").resolve()
            if not (source.is_relative_to(root) or source.is_relative_to(shared)) or source in (root, shared):
                raise ValueError("Tool resource must be a specific project path")
            mount(source, root / relative)
            if source != root / relative:
                mount(source)  # Registered resource paths may resolve through the store link.
        for key, value in cfg["toolbox"].get("environment", {}).items():
            cmd.extend(["--env", f"{key}={value.format(root=root)}"])
    cache = root / "shared/cache"
    cache.mkdir(parents=True, exist_ok=True)
    mount(cache, cache, writable=cfg.get("allow_cache_writes", False))
    if cache.resolve() != cache:
        mount(cache, writable=cfg.get("allow_cache_writes", False))
    for key in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME"):
        cmd.extend(["--env", f"{key}={env[key]}"])
    if gpu is None:
        cmd.extend(["--env", "CUDA_VISIBLE_DEVICES="])
    else:
        cmd.extend(["--gpus", f"device={gpu}", "--env", "CUDA_VISIBLE_DEVICES=0"])
    setup = ('mkdir -p "$CODEX_HOME" && ln -s /run/kangti-auth.json "$CODEX_HOME/auth.json" '
             '&& ln -s /run/kangti-config.toml "$CODEX_HOME/config.toml" && exec "$@"') if authenticate else 'exec "$@"'
    cmd += ["--entrypoint", "sh", options.get("image", "python:3.12-slim"), "-c", setup,
            "kangti-codex", *argv]
    return cmd, name


def remove_container(name):
    """Killing the Docker client alone does not reliably terminate its container."""
    try:
        p = subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=15)
        return p.returncode == 0 or "No such container" in p.stderr
    except (OSError, subprocess.TimeoutExpired):
        return False
