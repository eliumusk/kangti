"""Launch one agent session against a lab campaign workspace."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from settings import ROOT, load_config
from utils import file_hash, now, read_json, write_json

from .lab import Lab
from .workspace import WorkspaceError


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lab-launch", description=__doc__)
    p.add_argument("--root", type=Path, required=True, help="Campaign workspace")
    p.add_argument("--target", required=True)
    p.add_argument("--site", required=True)
    p.add_argument("--task", type=Path, required=True, help="Task text for this session")
    p.add_argument("--history", action="append", default=[],
                   help="Path to a prior run/report that the agent may read; repeatable")
    p.add_argument("--cold-start", action="store_true",
                   help="Disable prior runs, reports and the automatic target prior card")
    p.add_argument("--kind", choices=("experiment", "test"), default="experiment",
                   help="Experiments enter history; tests stay isolated")
    p.add_argument("--model", help="Model ID for Codex or the configured DSH catalog")
    p.add_argument("--codex", type=Path, help="Override the pinned Codex executable")
    p.add_argument("--harness", choices=("codex", "dsh"), default=None,
                   help="Agent harness (default: config runtime, currently codex)")
    p.add_argument("--timeout-seconds", type=int,
                   help="External process watchdog only; not a search budget")
    p.add_argument("--compute-endpoint",
                   help="Optional shared compute controller URL; requires --compute-token-file")
    p.add_argument("--compute-token-file", type=Path,
                   help="Token file for the shared compute controller")
    p.add_argument("--resident-models",
                   help="Comma-separated resident predictors: mol1,esmfold2,chai")
    p.add_argument("--dry-run", action="store_true", help="Write prompt and exit")
    return p


def target_summary(target: str, site: str) -> dict:
    spec = read_json(ROOT / "targets" / target / "target.json")
    selected = next((item for item in spec["targets"] if item["id"] == site), None)
    if selected is None:
        raise ValueError(f"unknown site {site!r} for target {target!r}")
    fields = ("id", "name", "pdb_id", "seed_binder_sequence", "binder_chain",
              "hotspot_chain", "hotspots", "cdr_positions", "cdr3_positions",
              "constraints")
    return {
        "target": target,
        "site": site,
        "target_json": str(ROOT / "targets" / target / "target.json"),
        "seed_complex_source": str(ROOT / selected["structure_file"]),
        "reward_version": spec.get("reward_version"),
        "reward_ruleset": spec.get("reward_ruleset", "v2"),
        "target_json_sha256": file_hash(ROOT / "targets" / target / "target.json"),
        "measurement_protocol": spec.get("measurement_protocol"),
        **{key: selected[key] for key in fields if key in selected},
    }


def prepare_campaign(args) -> Lab:
    if args.cold_start and args.history:
        raise ValueError("--cold-start cannot be combined with --history")
    root = args.root.resolve()
    summary = target_summary(args.target, args.site)
    if (root / "lab.json").is_file():
        lab = Lab.open(root)
        if lab.campaign.target != args.target or lab.campaign.site != args.site:
            raise ValueError("campaign target/site does not match this launch")
        if lab.campaign.kind != args.kind:
            raise ValueError("campaign kind does not match this launch")
        return lab
    if root.exists() and any(root.iterdir()):
        raise WorkspaceError(f"workspace is not empty and has no lab.json: {root}")
    context = {
        "project_root": str(ROOT),
        "target": summary,
        "history": [str(Path(item).resolve()) for item in args.history],
        "cold_start": args.cold_start,
    }
    return Lab.initialize(root, args.target, args.site, context=context, kind=args.kind)


def codex_argv(root: Path, model: str, codex: Path,
               last_message: Path | None = None, web_search: str = "live") -> list[str]:
    last_message = last_message or root / "summary.md"
    return [str(codex), "-a", "never", "-c", f'web_search="{web_search}"', "exec",
            "--sandbox", "danger-full-access", "--json", "--skip-git-repo-check",
            "--color", "never", "--cd", str(root), "--model", model,
            "--output-last-message", str(last_message), "-"]


def dsh_model_patch(runtime: dict, model: str) -> list[dict]:
    config = runtime["dsh"]
    entries = {entry["id"]: entry for entry in config["models"]}
    if model not in entries:
        raise ValueError(f"unknown DSH model {model!r}; choose from {sorted(entries)}")
    models = [{
        "id": entry["id"],
        "name": entry["id"],
        "contextWindow": entry["context_window"],
        "maxTokens": entry["max_tokens"],
        "input": config["input"],
        "reasoningEfforts": {level: None if level == "off" else level
                             for level in config["reasoning_efforts"]},
    } for entry in entries.values()]
    provider = config["provider"]
    return [
        {
            "id": "llm-pi-ai",
            "name": "@deepseek-ai/dsh-llm-pi-ai",
            "config": {"providers": {provider: {
                "apiKeyEnv": config["api_key_env"],
                "api": config["api"],
                "baseURL": config["base_url"],
                "models": models,
            }}},
        },
        {
            "id": "agent-default-model",
            "name": "@deepseek-ai/dsh-agent-default-model",
            "config": {"provider": provider, "model": model},
        },
    ]


def build_prompt(lab: Lab, task: str, timeout_seconds=None) -> str:
    context = lab.workspace.context()
    template = (ROOT / "docs" / "prompts" / "lab.md").read_text(encoding="utf-8")
    workspace = lab.workspace.root
    launcher = workspace / ".bin" / "lab"
    target = dict(context.get("target") or {})
    target["seed_complex"] = "inputs/seed-complex.pdb"
    cold_start = bool(context.get("cold_start"))
    if cold_start:
        template = template.replace(
            "- 先读靶点先验卡和历史，再提假设。按当前问题读取必要证据，不把全部历史塞进上下文。",
            "- 先读当前 campaign 的状态与已有证据，再提假设；后续只使用本次实验积累的经验。")
        template = template.replace(
            "lab audit --history-root /data/fenyiliu/kangti/runs", "lab audit")
    if target.get("reward_ruleset") == "v5":
        template = template.replace(
            "V4 的 evaluation verdict 才是门", "当前 campaign 的 V5 evaluation verdict 才是门")
    budget = {"timeout_seconds": timeout_seconds, "full_evaluation_unique_candidates": "not_configured"}
    template = template.replace("{{BUDGET_JSON}}", json.dumps(budget, ensure_ascii=False, indent=2))
    payload = {
        "campaign_root": str(workspace),
        "journal": str(workspace / "journal.jsonl"),
        "artifacts": str(workspace / "artifacts"),
        "lab_command": str(launcher),
        "target": target,
        "history": context.get("history", []),
        "cold_start": cold_start,
    }
    # Default launches include experience distilled from historical campaigns;
    # cold-start launches deliberately omit this read-only projection.
    prior_section = ""
    if not cold_start:
        from lab.priors import prior_card, render_card
        card = prior_card(lab.campaign.target, current_roots=[workspace])
        if card["campaigns"]:
            prior_section = ("## 靶点先验卡（历史经验蒸馏，只读投影；"
                             "据此选择路线，不必重复已证伪的死路）\n\n"
                             + render_card(card) + "\n\n")
    return (template.rstrip() + "\n\n## 当前 campaign\n\n```json\n" +
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n```\n\n"
            "`lab` 命令已经绑定到本 campaign，可直接运行；工作目录也是本 campaign。\n"
            "实验开始、候选注册、评分和观察都必须经过它记录。\n\n"
            + prior_section +
            "## 本次任务\n\n" + task.strip() + "\n")


def install_lab_command(root: Path) -> Path:
    directory = root / ".bin"
    directory.mkdir(exist_ok=True)
    command = directory / "lab"
    python = ROOT / load_config()["toolbox"]["biology_python"]
    command.write_text(
        "#!/bin/sh\n"
        f"exec env PYTHONPATH={str(ROOT / 'src')!r} {str(python)!r} -m lab --root {str(root)!r} \"$@\"\n",
        encoding="utf-8")
    command.chmod(0o755)
    return command


def install_seed(lab: Lab) -> Path:
    """Freeze the target seed inside the campaign so science tools can address it."""
    target = (lab.workspace.context().get("target") or {})
    source = Path(target.get("seed_complex_source") or target["seed_complex"])
    destination = lab.workspace.path("inputs/seed-complex.pdb")
    destination.parent.mkdir(exist_ok=True)
    if not destination.exists() or file_hash(destination) != file_hash(source):
        shutil.copyfile(source, destination)
    return destination


def install_readme(root: Path) -> Path:
    path = root / "README.md"
    path.write_text(
        "# Lab campaign\n\n"
        "Agent 是搜索算法，`lab` 是实验室。事实源是 `journal.jsonl`，大型产物在 "
        "`artifacts/`，target seed 在 `inputs/seed-complex.pdb`，每次启动的提示词、"
        "console 和最终消息在 `launches/launch-NNN/`。`lab.json` 冻结 target/site/kind；"
        "只有 experiment 会进入历史，test 保持隔离。\n\n"
        "```bash\n"
        ".bin/lab status\n"
        ".bin/lab experiment list\n"
        ".bin/lab predict --help\n"
        ".bin/lab experiment show --id <exp>\n"
        "```\n\n"
        "所有工具都是 `lab <名字>` 的平面命令；参数用 `--help` 查看。\n"
        "工具参数中的路径都是本 campaign 内的相对路径；GPU 租约、环境和超时由工具处理。\n",
        encoding="utf-8")
    return path


def new_session_directory(root: Path) -> Path:
    launches = root / "launches"
    launches.mkdir(exist_ok=True)
    used = [int(path.name.split("-")[-1]) for path in launches.glob("launch-*")
            if path.is_dir() and path.name.split("-")[-1].isdigit()]
    directory = launches / f"launch-{max(used, default=0) + 1:03d}"
    directory.mkdir()
    return directory


def prepare_codex_home(root: Path) -> Path:
    home = root / ".codex"
    (home / "sessions").mkdir(parents=True, exist_ok=True)
    source = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
    for name in ("auth.json", "config.toml"):
        source_file, link = source / name, home / name
        if not source_file.is_file():
            raise ValueError(f"missing Codex credential/config file: {source_file}")
        if link.is_symlink() or link.exists():
            if link.resolve() != source_file.resolve():
                raise ValueError(f"refusing to replace unexpected CODEX_HOME file: {link}")
        else:
            link.symlink_to(source_file)
    return home


def run(args) -> int:
    lab = prepare_campaign(args)
    root = lab.workspace.root
    task = args.task.read_text(encoding="utf-8")
    session = new_session_directory(root)
    (session / "task.md").write_text(task, encoding="utf-8")
    prompt = build_prompt(lab, task, timeout_seconds=args.timeout_seconds)
    prompt_path = session / "prompt.md"
    prompt_path.write_text(prompt, encoding="utf-8")
    install_lab_command(root)
    install_seed(lab)
    install_readme(root)
    if args.dry_run:
        print(prompt_path)
        return 0

    runtime = load_config()["runtime"]
    harness = args.harness or runtime.get("harness", "codex")
    codex = (args.codex or ROOT / runtime["codex"]).resolve()
    console = session / "agent-console.jsonl"
    stderr = session / "agent-stderr.log"
    summary = session / "summary.md"
    model_patch = None
    if harness == "dsh":
        config = runtime["dsh"]
        model = args.model or config.get("default_model", runtime["model"])
        model_patch = session / "dsh-model.json"
        write_json(model_patch, dsh_model_patch(runtime, model))
        argv = ["dsh", "--profile", config["profile"],
                "--patch", str(model_patch), "-"]
    else:
        home = prepare_codex_home(root)
        model = args.model or runtime["model"]
        if not codex.is_file():
            raise ValueError(f"Codex executable not found: {codex}")
        argv = codex_argv(root, model, codex, summary, runtime.get("web_search", "live"))
    record = {
        "status": "running", "started_at": now(), "target": args.target,
        "site": args.site, "model": model, "harness": harness,
        "cold_start": bool(lab.workspace.context().get("cold_start")),
        "codex": str(codex), "argv": argv,
        "model_patch": model_patch.relative_to(root).as_posix() if model_patch else None,
        "model_patch_sha256": file_hash(model_patch) if model_patch else None,
        "prompt_sha256": file_hash(prompt_path),
        "task_sha256": hashlib.sha256(task.encode("utf-8")).hexdigest(),
        "timeout_seconds": args.timeout_seconds,
        "session": session.relative_to(root).as_posix(),
    }
    endpoint = args.compute_endpoint or os.environ.get("KANGTI_COMPUTE_ENDPOINT")
    token_file = args.compute_token_file or os.environ.get("KANGTI_COMPUTE_TOKEN_FILE")
    token_file = Path(token_file).resolve() if token_file else None
    resident = args.resident_models or os.environ.get("KANGTI_RESIDENT_MODELS", "")
    if bool(endpoint) != bool(token_file):
        raise ValueError("compute endpoint and token file must be configured together")
    if token_file and not Path(token_file).is_file():
        raise ValueError(f"compute token file is missing: {token_file}")
    if resident and not endpoint:
        raise ValueError("resident models require a compute endpoint")
    if set(resident.split(",")) - {"mol1", "esmfold2", "chai", ""}:
        raise ValueError("resident models must be selected from mol1, esmfold2, chai")
    record["compute"] = {"endpoint": endpoint, "token_file": str(token_file) if token_file else None,
                         "resident_models": resident.split(",") if resident else []}
    write_json(session / "launch.json", record)
    environment = os.environ.copy()
    environment.update(PYTHONPATH=str(ROOT / "src"), KANGTI_HOST=os.uname().nodename)
    if endpoint:
        environment.update(KANGTI_COMPUTE_ENDPOINT=endpoint,
                           KANGTI_COMPUTE_TOKEN_FILE=str(token_file),
                           KANGTI_POOL_FILE=str(token_file),
                           KANGTI_RESIDENT_MODELS=resident)
    if harness == "codex":
        environment["CODEX_HOME"] = str(home)
    started = time.time()
    with console.open("w", encoding="utf-8") as stdout, stderr.open(
            "w", encoding="utf-8") as errors:
        process = subprocess.Popen(argv, cwd=root, env=environment, stdin=subprocess.PIPE,
                                   stdout=stdout, stderr=errors, text=True,
                                   start_new_session=True)
        interrupted = False
        try:
            process.communicate(prompt, timeout=args.timeout_seconds)
            status = "completed" if process.returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            _terminate(process)
            status = "timeout"
        except BaseException:
            _terminate(process)
            status = "interrupted"
            interrupted = True
    record.update(status=status, returncode=process.returncode,
                  elapsed_seconds=round(time.time() - started, 3), finished_at=now(),
                  console=console.relative_to(root).as_posix(),
                  stderr=stderr.relative_to(root).as_posix(),
                  summary=summary.relative_to(root).as_posix())
    write_json(session / "launch.json", record)
    write_json(root / "launch-latest.json", record)
    if harness == "dsh" and status == "completed" and console.is_file():
        # DSH headless writes the final answer to stdout (the console file);
        # copy it to summary.md so downstream tooling sees the same shape.
        shutil.copyfile(console, summary)
    if summary.is_file():
        shutil.copyfile(summary, root / "summary.md")
    print(json.dumps({"campaign": str(root), **record}, ensure_ascii=False))
    if interrupted:
        raise KeyboardInterrupt
    return 0 if status == "completed" else 1


def _terminate(process) -> None:
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        return run(args)
    except Exception as exc:
        print(json.dumps({"status": "error", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
