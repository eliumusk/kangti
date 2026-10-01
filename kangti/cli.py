import argparse
import json
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time

from kangti.io import lock, print_status, read_json, safe_id, write_json
from kangti.scoring.rules import evaluate
from kangti.campaign.engine import Campaign


def doctor(root):
    root = Path(root).resolve()
    codex = root / "toolchain/bin/codex"
    result = {"root": str(root), "python": sys.version.split()[0],
              "codex_installed": codex.exists(), "free_disk_gb": round(shutil.disk_usage(root).free / 1e9, 1)}
    for label, cmd in [("codex_version", [str(codex), "--version"]),
                       ("codex_auth", [str(codex), "login", "status"]),
                       ("gpus", ["nvidia-smi", "--query-gpu=index,name,memory.free", "--format=csv,noheader"])]:
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            output = ("authenticated" if p.returncode == 0 else "not_authenticated") if label == "codex_auth" else (p.stdout + p.stderr).strip()
            result[label] = {"returncode": p.returncode, "output": output}
        except (OSError, subprocess.TimeoutExpired) as exc:
            result[label] = {"error": str(exc)}
    print_status(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(prog="kangti")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("doctor")
    from kangti.campaign.launch import add_arguments, launch
    add_arguments(subs.add_parser("launch", help="Launch a versioned campaign or bounded series"))
    reporting = subs.add_parser("report", help="Audit archived trajectories and method/evaluation results")
    reporting.add_argument("run_dir")
    reporting.add_argument("--output", type=Path)
    group = reporting.add_mutually_exclusive_group()
    group.add_argument("--series", action="store_true")
    group.add_argument("--cohort", action="store_true", help="Compare target/site results listed in cohort.json")
    reporting.add_argument("--watch-seconds", type=int, default=0, help="Refresh cohort report every 60 seconds for a bounded duration")
    from kangti.tools.registry import add_parser
    add_parser(subs)
    run = subs.add_parser("run")
    run.add_argument("config")
    run.add_argument("--prepare-only", action="store_true", help="Snapshot configuration without calling Codex")
    resume = subs.add_parser("resume")
    resume.add_argument("run_dir")
    status = subs.add_parser("status")
    status.add_argument("run_dir")
    score = subs.add_parser("evaluate")
    for name in ("candidates", "metrics", "reward", "output"):
        score.add_argument(f"--{name}", required=True)
    score.add_argument("--expected-count", type=int, required=True)
    score.add_argument("--target", help="Target JSON; required by Reward contract v2")
    cache = subs.add_parser("cache-exec", help="Serialize a shared download/install by key")
    cache.add_argument("key")
    cache.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "doctor":
        doctor(args.root)
    elif args.command == "launch":
        return launch(args, args.root)
    elif args.command == "report":
        from kangti.records.report import report, compare_series, compare_cohort
        if args.watch_seconds < 0 or (args.watch_seconds and not args.cohort):
            parser.error("--watch-seconds requires --cohort and a nonnegative duration")
        if args.cohort:
            deadline = time.monotonic() + args.watch_seconds
            while True:
                value = compare_cohort(Path(args.run_dir).resolve())
                if value["state"]["status"] != "running" or time.monotonic() >= deadline:
                    break
                time.sleep(min(60, max(0, deadline - time.monotonic())))
        else:
            value = compare_series(Path(args.run_dir).resolve()) if args.series else report(Path(args.run_dir).resolve(), args.output)
        print_status(json.dumps(value.get("checks", value.get("state", {})), ensure_ascii=False, indent=2))
    elif args.command == "tools":
        from kangti.tools.cli import dispatch
        return dispatch(args)
    elif args.command in ("run", "resume"):
        cancelled = threading.Event()
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *_: cancelled.set())
        campaign = Campaign(args.root, config=args.config if args.command == "run" else None,
                            run_dir=args.run_dir if args.command == "resume" else None, cancel=cancelled)
        if getattr(args, "prepare_only", False):
            print_status(campaign.run_dir)
        else:
            directory = campaign.execute()
            state = read_json(directory / "state.json")
            print_status(json.dumps({"run_dir": str(directory), **state}, ensure_ascii=False, indent=2))
            return 0 if state["status"] == "completed" else 1
    elif args.command == "status":
        from kangti.records.evidence import read_status
        print_status(json.dumps(read_status(args.run_dir), ensure_ascii=False, indent=2))
    elif args.command == "evaluate":
        report = evaluate(read_json(args.candidates), read_json(args.metrics), read_json(args.reward), args.expected_count,
                          target=read_json(args.target) if args.target else None)
        write_json(args.output, report)
        print_status(json.dumps({k: v for k, v in report.items() if k != "candidates"}, ensure_ascii=False, indent=2))
    elif args.command == "cache-exec":
        argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
        if not argv:
            parser.error("cache-exec requires a command")
        with lock(Path(args.root) / "shared" / "locks" / ("cache-" + safe_id(args.key) + ".lock"), blocking=True):
            return subprocess.call(argv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
