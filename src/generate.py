"""Run an installed generator with shared GPU leases and durable step records."""
import argparse
import json
from pathlib import Path

import step
from runtime import install_cancellation, restore_handlers
from settings import ROOT
from tool_registry import TOOLS, RF_STAGES, command, cwd, environment, prepare, validate
from utils import inside


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--tool", choices=sorted(TOOLS))
    parser.add_argument("--stage", choices=RF_STAGES)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--output", help="New step directory relative to workspace")
    parser.add_argument("--gpus", default="0,1")
    parser.add_argument("--timeout", type=float, default=3600)
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the resolved command, environment notes and working directory")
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
    directory = inside(work, args.output)
    validate(ROOT, args.tool)
    working = cwd(args.tool, work, directory)
    argv = command(ROOT, args.tool, arguments, args.stage, directory)
    if args.dry_run:
        print(json.dumps({"tool": args.tool, "stage": args.stage, "argv": argv,
                          "cwd": str(working), "gpu_memory_mb": TOOLS[args.tool].get("gpu_memory_mb", 12000),
                          "notes": TOOLS[args.tool]["notes"]}, ensure_ascii=False, indent=2))
        return 0
    cancel, handlers = install_cancellation()
    try:
        prepare(ROOT, work, directory, args.tool, args.stage)
        record, directory = step.run(
            ROOT, directory, argv,
            environment=lambda uuid: environment(ROOT, args.tool, uuid),
            timeout=args.timeout, gpus=ids,
            minimum_free_mb=TOOLS[args.tool].get("gpu_memory_mb", 12000),
            cancel=cancel, cwd=working,
            record={"tool": args.tool, "stage": args.stage})
        if record["status"] != "completed":
            raise RuntimeError(f"{args.tool} {record['status']}; inspect {directory / 'logs'}")
        print(json.dumps(record, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({"tool": args.tool, "stage": args.stage, "status": "failed",
                          "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False))
        return 1
    finally:
        restore_handlers(handlers)


if __name__ == "__main__":
    raise SystemExit(main())
