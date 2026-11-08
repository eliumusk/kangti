"""Initialize a V4 campaign and run an isolated agent against its Lab service."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import time
import tempfile

from kernel.config import ROOT, load_config
from kernel.utils import file_hash, now, read_json, write_json
from .harness import dsh_model_patch
from .lab import Lab


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--site", required=True)
    p.add_argument("--kind", choices=("experiment", "test"), default="experiment")
    p.add_argument("--task", type=Path)
    p.add_argument("--model")
    p.add_argument("--harness", choices=("dsh", "codex"), default="dsh")
    p.add_argument("--timeout-seconds", type=int, default=7200)
    p.add_argument("--init-only", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--compute-endpoint")
    p.add_argument("--compute-token-file", type=Path)
    p.add_argument("--resident-models", default="")
    p.add_argument("--history-mode", choices=("shared", "isolated"), default="shared",
                   help="shared target experience by default; isolated for explicitly controlled cold experiments")
    p.add_argument("--history-root", action="append", type=Path,
                   help="owner-selected campaign search root; defaults to repository runs or the campaign parent")
    p.add_argument('--history-scope-file', type=Path, help='owner-selected frozen journal boundaries; overrides history discovery')
    p.add_argument('--feedback', choices=('standard', 'discovery'), default='discovery',
                   help='scientific observation format; standard supports controlled comparisons')
    return p


def prepare_campaign(args):
    root = args.root.resolve()
    if (root / "lab.json").exists():
        lab = Lab.open(root)
        if (lab.campaign.target, lab.campaign.site, lab.campaign.kind) != (args.target, args.site, args.kind):
            raise ValueError("Existing campaign identity differs from launch")
    else:
        lab = Lab.initialize(root, args.target, args.site, kind=args.kind)
    from .history import configure, install_scope
    if args.history_scope_file:
        if args.history_root:
            raise ValueError('Use either a frozen history scope or discovery roots')
        install_scope(lab, args.history_scope_file)
    else:
        configure(lab, args.history_mode, args.history_root)
    write_json(root / 'inputs/feedback.json', {'version': 1, 'mode': args.feedback})
    directory = root / ".bin"
    directory.mkdir(exist_ok=True)
    script = directory / "lab"
    output_format = 'brief' if args.feedback == 'discovery' else 'compact'
    script.write_text("#!/bin/sh\nexec env PYTHONPATH=" + shlex.quote(str(ROOT / "src")) +
                      " python3 -m lab --format " + output_format + " --root " + shlex.quote(str(root)) + ' "$@"\n')
    script.chmod(0o755)
    return lab


def build_prompt(lab, task, timeout_seconds):
    template = (ROOT / "docs/prompts/prompt.md").read_text()
    from .discovery import enabled
    if enabled(lab):
        template += '\n\n' + (ROOT / 'docs/prompts/discovery-feedback.md').read_text()
    from .history import History
    experience = History(lab).brief()
    return (template + "\n\n本轮研究条件：\n```json\n" + json.dumps({
        "campaign": asdict(lab.campaign), "seed": "inputs/seed-complex.pdb",
        "timeout_seconds": timeout_seconds, "lab": str(lab.workspace.root / ".bin/lab"),
        "target_experience": experience,
    }, ensure_ascii=False, indent=2) + "\n```\n\n" + task)


def container_command(lab, session, client_endpoint, token_path, argv, *, extra_mounts=(), extra_env=None):
    config = load_config()
    root = lab.workspace.root
    name = "kangti-agent-" + session.name + "-" + secrets.token_hex(4)
    command = ["docker", "run", "--rm", "--init", "--name", name, "-i", "--read-only",
               "--user", f"{os.getuid()}:{os.getgid()}", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges", "--network", "bridge",
               "--add-host", "host.docker.internal:host-gateway", "--pids-limit", "512",
               "--memory", "8g", "--cpus", "4", "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=1g",
               "--workdir", str(root / "scratch")]
    mounts = [(ROOT / "src", ROOT / "src", False), (root, root, False),
              (root / "scratch", root / "scratch", True), *extra_mounts]
    if client_endpoint.startswith("unix:"):
        socket_parent = Path(client_endpoint[5:]).parent
        if not socket_parent.is_relative_to(root):
            mounts.append((socket_parent, socket_parent, False))
    for source, destination, writable in mounts:
        source = Path(source).resolve()
        if not source.exists() or "," in str(source) or "," in str(destination):
            raise ValueError("Invalid container mount")
        command += ["--mount", f"type=bind,src={source},dst={destination}" + ("" if writable else ",readonly")]
    env = {"PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1", "KANGTI_LAB_FORMAT": "compact",
           "KANGTI_LAB_ROOT": str(root), "KANGTI_LAB_ENDPOINT": client_endpoint,
           "KANGTI_LAB_SESSION_ID": session.name,
           "KANGTI_LAB_TOKEN_FILE": str(token_path), "HOME": "/tmp", "USER": "kangti", "LOGNAME": "kangti",
           "PATH": f"{root / '.bin'}:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}
    env.update(extra_env or {})
    for key, value in env.items():
        command += ["--env", f"{key}={value}"]
    command += ["--entrypoint", argv[0], config["docker"]["image"], *argv[1:]]
    return command, name


def harness_command(lab, session, args):
    config = load_config()["runtime"]
    mounts, env = [], {}
    if args.harness == "dsh":
        executable = Path(shutil.which("dsh") or "")
        if not executable.is_file():
            raise ValueError("DSH executable is missing")
        node_prefix = executable.parent.parent
        mounts.append((node_prefix, node_prefix, False))
        agent_home = session / "dsh-home"
        skills = agent_home / 'skills'
        shutil.copytree(ROOT / 'docs/prompts/skills', skills)
        skill_files = {str(p.relative_to(skills)): file_hash(p) for p in sorted(skills.rglob('*')) if p.is_file()}
        write_json(session / 'skills.json', {'files': skill_files})
        profile = agent_home / "profiles/kangti-dsh"
        profile.mkdir(parents=True)
        source_profile = Path.home() / ".dsh/profiles/kangti-dsh"
        for filename in ("package.json", "cordis.yml", "cordis.patch.yml"):
            shutil.copyfile(source_profile / filename, profile / filename)
        # Only runtime/search credentials are copied. No worker or host credentials.
        import yaml
        credential_source = Path.home() / ".dsh/.credentials.yaml"
        stored = yaml.safe_load(credential_source.read_text()) if credential_source.exists() else {}
        refs = (stored or {}).get("refs", {})
        selected = {}
        for key in (config["dsh"]["api_key_env"], "DEEPSEEK_API_KEY"):
            value = refs.get(key) or os.environ.get(key)
            if value:
                selected[key] = value
        credentials = agent_home / ".credentials.yaml"
        credentials.write_text(yaml.safe_dump({"version": 1, "refs": selected}))
        credentials.chmod(0o600)
        mounts.append((agent_home, agent_home, True))
        mounts.append((skills, skills, False))
        env.update(DSH_HOME=str(agent_home), PATH=f"{lab.workspace.root / '.bin'}:{node_prefix / 'bin'}:/usr/bin:/bin")
        model = args.model or config["dsh"]["default_model"]
        patch = session / "dsh-model.json"
        write_json(patch, dsh_model_patch(config, model) + [{
            'id': 'skill-filesystem', 'name': '@deepseek-ai/dsh-skill-filesystem',
            'config': {'includeDefaultRoots': False, 'customSkillDirs': [str(skills)]},
        }])
        return [str(executable), "--profile", "kangti-dsh", "--patch", str(patch), "-"], mounts, env
    executable = ROOT / config["codex"]
    mounts.append((executable.parent, executable.parent, False))
    agent_home = session / "codex-home"
    agent_home.mkdir()
    for filename in ("config.toml", "auth.json"):
        source = Path.home() / ".codex" / filename
        if source.is_file():
            shutil.copyfile(source, agent_home / filename)
    mounts.append((agent_home, agent_home, True))
    env["CODEX_HOME"] = str(agent_home)
    return [str(executable), "-a", "never", "exec", "--sandbox", "danger-full-access", "--skip-git-repo-check",
            "--model", args.model or config["model"], "-"], mounts, env


def run(args):
    lab = prepare_campaign(args)
    if args.init_only:
        print(json.dumps(lab.summary(), ensure_ascii=False))
        return 0
    if args.task is None:
        raise ValueError("--task is required unless --init-only")
    session = lab.workspace.root / "launches" / ("launch-" + secrets.token_hex(6))
    session.mkdir(parents=True)
    shutil.copyfile(lab.workspace.root / 'inputs/history.json', session / 'history.json')
    shutil.copyfile(lab.workspace.root / 'inputs/feedback.json', session / 'feedback.json')
    prompt = build_prompt(lab, args.task.read_text(), args.timeout_seconds)
    (session / "prompt.md").write_text(prompt)
    shutil.copyfile(args.task, session / "task.md")
    argv, mounts, env = harness_command(lab, session, args)
    token_file = session / "lab-token"
    token_file.write_text(secrets.token_hex(32))
    token_file.chmod(0o600)
    address = session / "service-address.json"
    socket_directory = Path(tempfile.mkdtemp(prefix="kangti-lab-"))
    socket_path = socket_directory / "lab.sock"
    service_env = os.environ | {"PYTHONPATH": str(ROOT / "src")}
    if bool(args.compute_endpoint) != bool(args.compute_token_file):
        raise ValueError("Compute endpoint and token file must be supplied together")
    if args.compute_endpoint:
        service_env.update(KANGTI_COMPUTE_ENDPOINT=args.compute_endpoint,
                           KANGTI_COMPUTE_TOKEN_FILE=str(args.compute_token_file.resolve()),
                           KANGTI_POOL_FILE=str(args.compute_token_file.resolve()),
                           KANGTI_RESIDENT_MODELS=args.resident_models)
    if args.dry_run:
        command, name = container_command(lab, session, f"unix:{socket_path}", token_file,
                                          argv, extra_mounts=mounts, extra_env=env)
        write_json(session / "launch.json", {"status": "dry_run", "argv": command})
        print(session)
        shutil.rmtree(socket_directory)
        for relative in ("dsh-home/.credentials.yaml", "codex-home/auth.json"):
            (session / relative).unlink(missing_ok=True)
        return 0
    with (session / "service.log").open("w") as log:
        service = subprocess.Popen([sys.executable, "-m", "lab.server", "--root", str(lab.workspace.root),
                                    "--token-file", str(token_file), "--socket", str(socket_path),
                                    "--address-file", str(address)], env=service_env, cwd=ROOT,
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
    deadline = time.monotonic() + 15
    while not address.exists() and service.poll() is None and time.monotonic() < deadline:
        time.sleep(.1)
    if not address.exists():
        service.terminate()
        try:
            service.wait(timeout=5)
        except subprocess.TimeoutExpired:
            service.kill()
            service.wait()
        write_json(session / "launch.json", {"status":"launch_error", "finished_at":now(),
                   "harness":args.harness, "model":args.model, "service_pid":service.pid,
                   "error":"Lab service failed to start before the startup deadline"})
        for relative in ("dsh-home/.credentials.yaml", "codex-home/auth.json", "lab-token"):
            (session / relative).unlink(missing_ok=True)
        shutil.rmtree(socket_directory)
        raise RuntimeError(f"Lab service did not start; inspect {session / 'service.log'}")
    endpoint = read_json(address)["endpoint"]
    # DSH deliberately removes TOKEN-named variables from tool shells. A read-only
    # client descriptor carries paths (not credentials) through that boundary.
    write_json(lab.workspace.root / "inputs/client.json", {"endpoint": endpoint, "token_file": str(token_file)})
    command, name = container_command(lab, session, endpoint, token_file, argv, extra_mounts=mounts, extra_env=env)
    record = {"started_at": now(), "harness": args.harness, "model": args.model,
              "container": name, "service_pid": service.pid, "argv": command, "status": "running"}
    record.update(timeout_seconds=args.timeout_seconds,
                  code_revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  prompt_sha256=file_hash(session / "prompt.md"), task_sha256=file_hash(session / "task.md"),
                  contract_sha256=lab.campaign.contract_sha256,
                  history_sha256=file_hash(session / 'history.json'),
                  skills=read_json(session / 'skills.json') if args.harness == 'dsh' else None,
                  feedback=args.feedback,
                  compute={"endpoint": args.compute_endpoint, "resident_models": args.resident_models.split(",") if args.resident_models else []})
    write_json(session / "launch.json", record)
    status = "failed"
    try:
        with (session / "console.log").open("w") as output, (session / "stderr.log").open("w") as errors:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=output, stderr=errors, text=True)
            process.communicate(prompt, timeout=args.timeout_seconds)
            status = "completed" if process.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "stop", "--time", "10", name], capture_output=True, timeout=20)
        process.wait(timeout=10)
        status = "timeout"
    finally:
        # Jobs remain independent of the agent session. The API stays alive for
        # subsequent clients; owner can stop it using recorded PID when idle.
        record.update(status=status, finished_at=now())
        write_json(session / "launch.json", record)
        for relative in ("dsh-home/.credentials.yaml", "codex-home/auth.json"):
            (session / relative).unlink(missing_ok=True)
    print(json.dumps(record, ensure_ascii=False))
    return 0 if status == "completed" else 1


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        return run(args)
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
