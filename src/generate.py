"""Run an installed generator with shared GPU leases and durable step records."""
import argparse
import json
from pathlib import Path
import socket
import subprocess

from runtime import gpu_lease, install_cancellation, restore_handlers, run_process
from settings import ROOT
from tool_registry import TOOLS, RF_STAGES, command, environment
from utils import inside, now, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--tool", choices=sorted(TOOLS))
    parser.add_argument("--stage", choices=RF_STAGES)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--output", help="New step directory relative to workspace")
    parser.add_argument("--gpus", default="0,1")
    parser.add_argument("--timeout", type=float, default=3600)
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.list:
        print(json.dumps(TOOLS, ensure_ascii=False, indent=2))
        return 0
    if not args.tool or not args.workspace or not args.output:
        parser.error("--tool, --workspace and --output are required")
    ids = list(dict.fromkeys(int(x) for x in args.gpus.split(",") if x.strip()))
    if not ids or min(ids) < 0 or args.timeout <= 0:
        parser.error("Use nonnegative GPU IDs and a positive timeout")
    work = args.workspace.resolve()
    arguments = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
    argv = command(ROOT, args.tool, arguments, args.stage)
    directory = inside(work, args.output)
    directory.mkdir(parents=True, exist_ok=False)
    cancel, handlers = install_cancellation()
    record = {"tool": args.tool, "stage": args.stage, "argv": argv,
              "host": socket.gethostname(), "started_at": now(), "status": "waiting_gpu"}
    write_json(directory / "step.json", record)
    try:
        if args.tool == "iggm":
            weights = work / "checkpoints"
            expected = ROOT / "assets/models/iggm/checkpoints"
            if not weights.exists():
                weights.symlink_to(expected, target_is_directory=True)
            if weights.resolve() != expected.resolve():
                raise ValueError("Workspace checkpoints must reference the installed IgGM weights")
        with gpu_lease(ROOT, ids, None, minimum_free_mb=12000, cancel=cancel,
                       host=socket.gethostname()) as gpu:
            uuid = subprocess.check_output(
                ["nvidia-smi", f"--id={gpu}", "--query-gpu=uuid", "--format=csv,noheader"],
                text=True, timeout=10,
            ).strip()
            record.update(status="running", gpu_index=gpu, gpu_uuid=uuid,
                          leased_at=now())
            write_json(directory / "step.json", record)
            process = run_process(argv, directory, directory / "logs", args.timeout,
                                  env=environment(ROOT, args.tool, uuid), cancel=cancel)
            record.update(process=process, status=process["status"])
            write_json(directory / "step.json", record)
            if process["status"] != "completed":
                raise RuntimeError(f"{args.tool} {process['status']}; inspect {directory / 'logs'}")
        record.update(finished_at=now())
        write_json(directory / "step.json", record)
        print(json.dumps(record, ensure_ascii=False))
        return 0
    except Exception as exc:
        record.update(status="cancelled" if cancel.is_set() else "failed",
                      error=f"{type(exc).__name__}: {exc}", finished_at=now())
        write_json(directory / "step.json", record)
        print(json.dumps(record, ensure_ascii=False))
        return 1
    finally:
        restore_handlers(handlers)


if __name__ == "__main__":
    raise SystemExit(main())
