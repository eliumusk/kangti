"""Direct scientific tools. Each call saves inputs, outputs and failure details."""
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time

from runtime import gpu_lease, run_process
from settings import ROOT, load_context
from utils import inside, now, read_json, write_json

GPU_TOOLS = {"predict", "reward", "doctor"}


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--context", default=os.environ.get("KANGTI_CONTEXT"), help="Run context (automatically set inside run)")
    p.add_argument("--target", default="pdl1", help="For standalone calls without --context")
    p.add_argument("--site")
    p.add_argument("--workspace", type=Path, default=Path.cwd(), help="All artifact paths are relative to this workspace")
    commands = p.add_subparsers(dest="tool", required=True)
    for name in ("inspect", "number", "design", "sample", "predict", "reward", "doctor"):
        tool = commands.add_parser(name)
        tool.add_argument("--output", required=True, help="New output directory, relative to run/workspace")
        if name in ("number", "design", "predict"):
            tool.add_argument("--sequence", required=True)
        if name in ("design", "sample"):
            tool.add_argument("--source", help="A/B PDB relative to workspace; defaults to target seed")
            tool.add_argument("--seed", type=int, default=20260929)
        if name == "sample":
            tool.add_argument("--positions", required=True, help="Chain B: 1-based positions/ranges, or all")
            tool.add_argument("--count", type=int, default=16)
            tool.add_argument("--temperature", type=float, default=0.2)
        if name == "inspect":
            tool.add_argument("--structure", required=True)
        if name == "reward":
            tool.add_argument("--candidates", required=True, help="JSON array: id, sequence, structure_file")
    return p


def dispatch(args):
    context = read_json(args.context) if args.context else load_context(args.target, args.workspace, args.site)
    workspace = Path(context["workspace"])
    directory = inside(workspace, args.output)
    directory.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    record = {"tool": args.tool, "started_at": now(), "status": "running"}
    write_json(directory / "call.json", record)
    cancel = threading.Event()
    handlers = {s: signal.signal(s, lambda *_: cancel.set()) for s in (signal.SIGINT, signal.SIGTERM)}
    try:
        run_deadline = context.get("deadline_unix")
        invocation = directory / "invocation.json"
        arguments = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
        write_json(invocation, {"context": context, "arguments": arguments})
        if args.tool in GPU_TOOLS and not context["gpu_ids"]:
            raise ValueError("This run has no GPUs; use --gpus when starting it")
        wait_timeout = max(0, run_deadline-time.time()) if run_deadline is not None else None
        lease = (gpu_lease(ROOT, context["gpu_ids"], wait_timeout,
                           context["minimum_free_gpu_mb"], cancel) if args.tool in GPU_TOOLS else nullcontext(None))
        with lease as gpu:
            env = os.environ.copy()
            env.update({k: v.format(root=ROOT) for k, v in (context["environment"] | context["toolbox"].get("environment", {})).items()})
            env["PYTHONPATH"] = str(ROOT / "src")
            env["CUDA_VISIBLE_DEVICES"] = ""
            for key, folder in (("HF_HOME", "huggingface"), ("TORCH_HOME", "torch"), ("XDG_CACHE_HOME", "xdg")):
                env[key] = str(ROOT / "assets/cache" / folder)
            if gpu is not None:
                env["CUDA_VISIBLE_DEVICES"] = subprocess.check_output(["nvidia-smi", f"--id={gpu}",
                    "--query-gpu=uuid", "--format=csv,noheader"], text=True, timeout=10).strip()
                record["gpu"] = gpu
            timeout = context["toolbox"]["timeout_seconds"]
            if run_deadline is not None:
                timeout = min(timeout, run_deadline-time.time())
            if timeout <= 0 or cancel.is_set():
                raise TimeoutError("Tool deadline reached or cancelled")
            process = run_process([str(ROOT / context["toolbox"]["biology_python"]), str(ROOT / "src/tools.py"),
                                   "--invoke", str(invocation)], workspace, directory / "process", timeout,
                                  env=env, cancel=cancel)
            record["status"] = process["status"]
            if process["status"] != "completed":
                error = directory / "error.json"
                raise RuntimeError(read_json(error)["error"] if error.exists() else f"Tool {process['status']}; inspect {directory / 'process'}")
            record["result_file"] = str(directory / "result.json")
        print(json.dumps(record | {"result": read_json(directory / "result.json")}, ensure_ascii=False))
        return 0
    except Exception as exc:
        if record["status"] == "running":
            record["status"] = "cancelled" if cancel.is_set() else "failed"
        record["error"] = str(exc)
        print(json.dumps(record, ensure_ascii=False))
        return 1
    finally:
        record.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
        write_json(directory / "call.json", record)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)


def invoke(path):
    from biology import operations
    path = Path(path)
    request = read_json(path)
    context, arguments = request["context"], request["arguments"]
    try:
        if arguments["tool"] == "reward":
            operations.validate_reward_inputs(context, arguments)
        result = getattr(operations, arguments["tool"])(context, arguments, path.parent)
        write_json(path.parent / "result.json", result)
    except Exception as exc:
        write_json(path.parent / "error.json", {"error": str(exc), "type": type(exc).__name__})
        raise


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--invoke":
        invoke(sys.argv[2])
    else:
        raise SystemExit(dispatch(parser().parse_args()))
