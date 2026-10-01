"""Launch a versioned campaign or a bounded series of adaptive campaigns."""
import argparse
import contextlib
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading

from kangti.records.inputs import file_hash
from kangti.io import inside, lock, now, print_status, read_json, safe_id, write_json
from kangti.campaign.engine import Campaign
from kangti.runtime.releases import verify_deployment




def snapshot_code(root, directory, manifest):
    for relative in manifest["files"]:
        destination = directory / "code-snapshot" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(inside(root, relative), destination)
    write_json(directory / "code-manifest.json", manifest)


def prepare_campaign(root, config, manifest, cancel=None):
    verify_deployment(root, manifest)
    campaign = Campaign(root, config, cancel=cancel)
    snapshot_code(root, campaign.run_dir, manifest)
    write_json(campaign.run_dir / "execution.json", {"source_root": str(root.resolve()), "commit": manifest["commit"]})
    return campaign


def prepare_series(root, config, manifest):
    verify_deployment(root, manifest)
    spec = read_json(inside(root, config))
    safe_id(spec["name"])
    if type(spec.get("repetitions")) is not int or spec["repetitions"] < 1:
        raise ValueError("Series repetitions must be a positive integer")
    inside(root, spec["campaign_config"])
    stamp = now().replace(":", "").replace("+", "-")
    directory = (root / "runs").resolve() / (spec["name"] + "-" + stamp)
    directory.mkdir(parents=True)
    write_json(directory / "series.json", spec)
    snapshot_code(root, directory, manifest)
    write_json(directory / "execution.json", {"source_root": str(root.resolve()), "commit": manifest["commit"]})
    write_json(directory / "state.json", {"status": "prepared", "created_at": now(), "campaigns": [],
        "repetitions": spec["repetitions"], "code_commit": manifest["commit"]})
    return directory


def run_series(root, directory, cancel=None):
    """Serial execution lets each campaign retrieve its predecessors' evidence."""
    cancel = cancel or threading.Event()
    spec = read_json(directory / "series.json")
    manifest = read_json(directory / "code-manifest.json")
    execution = directory / "execution.json"
    if execution.exists() and Path(read_json(execution)["source_root"]) != root.resolve():
        raise ValueError("Resume this series using the release recorded in execution.json")
    state_path = directory / "state.json"
    with lock(directory / ".series.lock"):
        state = read_json(state_path)
        if state["status"] not in ("prepared", "running"):
            return state
        state.update(status="running", last_started_at=now())
        write_json(state_path, state)
        try:
            for index in range(spec["repetitions"]):
                if cancel.is_set():
                    state["status"] = "cancelled"
                    break
                verify_deployment(root, manifest)
                if index < len(state["campaigns"]):
                    entry = state["campaigns"][index]
                    if entry["status"] == "completed":
                        continue
                    campaign = Campaign(root, run_dir=entry["run"], cancel=cancel)
                else:
                    campaign = prepare_campaign(root, spec["campaign_config"], manifest, cancel)
                    entry = {"index": index + 1, "run": str(campaign.run_dir), "status": "running"}
                    state["campaigns"].append(entry)
                    write_json(state_path, state)
                print_status(f"CAMPAIGN {index + 1}/{spec['repetitions']}: {campaign.run_dir}")
                with (campaign.run_dir / "console.log").open("a") as console:
                    with contextlib.redirect_stdout(console), contextlib.redirect_stderr(console):
                        campaign.execute()
                result = read_json(campaign.run_dir / "state.json")
                entry.update(status=result["status"], elapsed_seconds=result["elapsed_seconds"],
                             stop_reason=result.get("stop_reason"), error=result.get("error"))
                if result["status"] != "completed":
                    state.update(status="stopped_after_failure", stop_reason=result.get("error") or result["status"])
                    break
                if result.get("stop_reason") and spec.get("stop_when_planner_stops", True):
                    state.update(status="stopped_by_planner", stop_reason=result["stop_reason"])
                    break
                write_json(state_path, state)
            else:
                state["status"] = "completed"
        except Exception as exc:
            state.update(status="failed", error=str(exc))
        finally:
            state["finished_at"] = now()
            write_json(state_path, state)
        return state


def detach(root, directory, argv, commit):
    with (directory / "console.log").open("a") as console:
        process = subprocess.Popen(argv, cwd=root, stdout=console, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL, start_new_session=True)
    write_json(directory / "launcher.json", {"pid": process.pid, "code_commit": commit})
    print_status(directory)


def add_arguments(parser):
    parser.add_argument("config", nargs="?")
    parser.add_argument("--series", help="Separate JSON specification for a bounded series")
    parser.add_argument("--resume-series", type=Path)
    parser.add_argument("--deployment-manifest")


def launch(args, root):
    root = Path(root).resolve()
    if sum(bool(v) for v in (args.config, args.series, args.resume_series)) != 1:
        raise ValueError("Choose a campaign config, --series, or --resume-series")
    if args.resume_series:
        directory = args.resume_series.resolve()
        if not directory.is_relative_to((root / "runs").resolve()):
            raise ValueError("Series must belong to this project's runs directory")
        cancel = threading.Event()
        for signum in (signal.SIGINT, signal.SIGTERM):
            signal.signal(signum, lambda *_: cancel.set())
        result = run_series(root, directory, cancel)
        print_status(result)
        return 0 if result["status"] in ("completed", "stopped_by_planner") else 1
    if not args.deployment_manifest:
        raise ValueError("--deployment-manifest is required for a new launch")
    manifest = read_json(args.deployment_manifest)
    if args.series:
        directory = prepare_series(root, args.series, manifest)
        argv = [sys.executable, "-m", "kangti.campaign.launch", "--resume-series", str(directory)]
    else:
        directory = prepare_campaign(root, args.config, manifest).run_dir
        argv = [sys.executable, "-m", "kangti", "resume", str(directory)]
    detach(root, directory, argv, manifest["commit"])
    return 0


def main():
    parser = argparse.ArgumentParser()
    add_arguments(parser)
    return launch(parser.parse_args(), Path(__file__).resolve().parents[2])


if __name__ == "__main__":
    raise SystemExit(main())
