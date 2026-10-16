"""Driver-facing CLI for the connection layer: `python -m env plan|run|results`.

`plan` renders a recipe, `run` executes its episodes in order -- each one a real
kangti run under `runs/` -- and `results` reports what those episodes produced. The
run root holds only the driver's own state (`config.json`, `state.json`, `logs/`);
`runs/` stays append-only audit evidence, and nothing here touches a live run.

    PYTHONPATH=src python3 -m env plan    --sites pdl1-vhh-exploration --hours 0.5 --workers 1 --gpus 7 --run-root tasks/outputs/rsi/demo
    PYTHONPATH=src python3 -m env run     --run-root tasks/outputs/rsi/demo --resume
    PYTHONPATH=src python3 -m env results --run-root tasks/outputs/rsi/demo
"""
import argparse
import json
from pathlib import Path

from settings import ROOT
from utils import now, read_json, write_json

from env.adapter import episodes, plan, reconcile, results
from env.episode import run_episode


RECIPE_KEYS = ("run_root", "label", "python", "workers", "gpus", "hours", "history", "task",
               "main_prompt")
FINISHED = ("completed", "incomplete")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("plan", "run", "results"))
    p.add_argument("--config", type=Path, help="JSON recipe; flags below override its keys")
    p.add_argument("--run-root", type=Path, help="Driver state directory (Recipe: run_root)")
    p.add_argument("--sites", help="Comma-separated site IDs, resolved against the targets now")
    p.add_argument("--label", help="Run-name label, as in run.py --label")
    p.add_argument("--python", help="Interpreter that runs src/run.py")
    p.add_argument("--workers", type=int)
    p.add_argument("--gpus", help="Comma-separated physical GPU IDs; empty string runs CPU-only")
    p.add_argument("--hours", type=float)
    p.add_argument("--history", choices=("all", "none"))
    p.add_argument("--task", type=Path, help="Additional task Markdown for every episode")
    p.add_argument("--main-prompt", type=Path, help="Parent prompt override for every episode")
    p.add_argument("--resume", action="store_true", help="Skip episodes that already finished")
    return p


def recipe(args):
    config = read_json(args.config) if args.config else {}
    for key in RECIPE_KEYS:
        value = getattr(args, key.replace("-", "_"))
        if value is not None:
            config[key] = str(value) if isinstance(value, Path) else value
    if args.sites:
        config["sites"] = [site.strip() for site in args.sites.split(",") if site.strip()]
    return config


def run_root(config, p):
    if not config.get("run_root"):
        p.error("--run-root (or a run_root in --config) is required")
    return Path(config["run_root"])


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    config = recipe(args)
    if args.command == "plan":
        rendered = plan(config)
        print(json.dumps({"stages": [item.as_dict() for item in rendered.stages]},
                         ensure_ascii=False, indent=2))
        return 0
    root = run_root(config, p)
    if args.command == "results":
        print(json.dumps(results(root), ensure_ascii=False, indent=2))
        return 0
    return execute(config, root, args)


def execute(config, root, args):
    """Run every episode in order, recording each one as soon as it finishes.

    The state file is rewritten after every episode, so a driver or a machine that
    dies mid-batch still shows exactly which episodes ran and what they produced.
    A resumed run root continues the episode list it recorded rather than resolving
    the recipe again -- re-resolving would name the next episodes -002, -003 and
    silently launch a second copy of work that is already finished.
    """
    state_path = root / "state.json"
    root.mkdir(parents=True, exist_ok=True)
    if args.resume and state_path.is_file():
        state = read_json(state_path)
    else:
        state = {"label": config.get("label", "rsi"), "started_at": now(), "episodes": []}
        state["episodes"] = [dict(entry, status="pending") for entry in episodes(config)]
    write_json(root / "config.json", config)
    # Disk is the truth: an episode that ran while this driver was gone is already done.
    reconcile(state, ROOT)
    by_name = {entry["name"]: entry for entry in state["episodes"]}
    resolved = [entry for entry in state["episodes"] if entry["status"] not in FINISHED] \
        if args.resume else state["episodes"]
    write_json(state_path, state)
    python = config.get("python") or "python3"
    for entry in resolved:
        observation, result = run_episode(ROOT, python, root / "logs", entry)
        # `status` is the run's own verdict (what a later reconcile would read back);
        # the launcher's process status is kept beside it so a launch failure stays visible.
        by_name[entry["name"]].update(status=observation.status, observation=observation.as_dict(),
                                      launcher_status=result["status"], finished_at=now())
        write_json(state_path, state)
        print(json.dumps({"episode": observation.episode, "status": observation.status,
                          "passed": observation.passed, "evaluated": observation.evaluated,
                          "seconds": observation.seconds}, ensure_ascii=False), flush=True)
    print(json.dumps(results(root)["totals"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
