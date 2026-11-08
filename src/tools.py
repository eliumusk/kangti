"""The pinned science commands called by the lab's science adapter.

Two layers, on purpose. The outer process is `dispatch`: it resolves the campaign
context, creates the output directory, records `call.json`, dispatches execution
and enforces the timeout by killing the process group. AF3 leases only its actual
prediction subprocess through `runtime.gpu_process`; CPU measurement does not
hold a GPU. The inner process is
`invoke`: it runs under the biology interpreter, where PyRosetta, numpy and
Biopython live, imports `biology.operations` and writes `result.json` or
`error.json`. A single process would not give us the killable group (a hung
generator CLI once ate ten minutes) or the environment isolation.

`reward` is the one command that may reuse its output directory. Measuring a
panel takes hours of fresh AF3, so a call does what fits in its budget and stops;
calling again with the same `--output` continues where it left off. Each call
keeps its own `attempt-NN/{invocation.json,call.json,logs}`, and the accumulating
`metrics.json` plus per-candidate artifacts stay in the output root, so no call
ever overwrites another one's record.
"""
import argparse
import contextlib
import json
import os
from pathlib import Path
import sys
import time

import kernel.step as step
from kernel.process import cache_environment, install_cancellation, restore_handlers, single_writer
from kernel.config import ROOT, load_context
from kernel.utils import inside, read_json, write_json

# AF3 leases only its actual prediction subprocess; CPU measurement does not hold a GPU.
GPU_TOOLS = {"doctor"}
GPU_REQUIRED_TOOLS = {"predict", "reward", "doctor"}
# A reward call stops starting candidates this long before its hard timeout, so the
# last one still gets to finish, write its record and release the GPU. Without it a
# long batch is killed mid-flight and nothing it computed is recoverable.
REWARD_TEARDOWN_SECONDS = 120


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--context", default=os.environ.get("KANGTI_CONTEXT"), help="Run context (automatically set inside run)")
    p.add_argument("--target", default="pdl1", help="For standalone calls without --context")
    p.add_argument("--site")
    p.add_argument("--workspace", type=Path, default=Path.cwd(), help="All artifact paths are relative to this workspace")
    commands = p.add_subparsers(dest="tool", required=True)
    for name in ("inspect", "number", "design", "sample", "predict", "reward", "doctor",
                 "perturb"):
        tool = commands.add_parser(name)
        tool.add_argument("--output", required=True, help="New output directory, relative to run/workspace")
        if name == "number":
            tool.add_argument("--sequence", required=True)
        if name == "predict":
            tool.add_argument("--sequence", action="append", required=True,
                              help="VHH sequence; repeat for native AF3 batch prediction")
        if name == "design":
            tool.add_argument("--sequence", help="Single VHH sequence; exactly one of --sequence/--input")
            tool.add_argument("--input", help="JSON array file of {sequence, seed?, source?} for batch design")
        if name in ("design", "sample"):
            tool.add_argument("--source", help="A/B PDB relative to workspace; defaults to target seed")
            tool.add_argument("--seed", type=int, default=20260929)
        if name == "sample":
            tool.add_argument("--positions", required=True, help="Chain B: 1-based positions/ranges, or all")
            tool.add_argument("--count", type=int, default=16)
            tool.add_argument("--temperature", type=float, default=0.2)
        if name == "inspect":
            tool.add_argument("--structure", required=True)
        if name == "perturb":
            tool.add_argument("--source", required=True,
                              help="A/B complex PDB relative to workspace")
            tool.add_argument("--count", type=int, default=16)
            tool.add_argument("--mode", choices=("twist", "tilt"), default="twist")
            tool.add_argument("--angle-max", type=float, default=30.0,
                              help="rotation magnitude in degrees")
        if name == "reward":
            tool.add_argument("--candidates", required=True, help="JSON array: id, sequence, structure_file")
    return p


def dispatch(args):
    context = read_json(args.context) if args.context else load_context(args.target, args.workspace, args.site)
    workspace = Path(context["workspace"])
    destination = inside(workspace, args.output)
    if args.tool in GPU_REQUIRED_TOOLS and not context["gpu_ids"]:
        raise ValueError("This campaign context has no GPUs")
    arguments = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
    if args.tool == "predict" and len(args.sequence) == 1:
        arguments["sequence"] = args.sequence[0]
    env = os.environ.copy()
    env.update({k: v.format(root=ROOT) for k, v in (context["environment"] | context["toolbox"].get("environment", {})).items()})
    env["PYTHONPATH"] = str(ROOT / "src")
    cache_environment(env, ROOT)
    deadline = context.get("deadline_unix")
    timeout = context["toolbox"]["timeout_seconds"]
    if deadline is not None:
        timeout = min(timeout, deadline - time.time())
    if timeout <= 0:
        raise TimeoutError("Tool deadline reached")
    if args.tool == "reward":
        arguments["budget_seconds"] = max(1.0, timeout - REWARD_TEARDOWN_SECONDS)
    cancel, handlers = install_cancellation()
    try:
        # Only reward may land on an existing output directory (that is how it resumes);
        # every other tool still needs a new one. So reward takes the directory's lock:
        # two resumable calls must never interleave into one metrics.json. Each attempt
        # records itself in its own subdirectory, and no call overwrites another's record.
        with (single_writer(destination) if args.tool == "reward" else contextlib.nullcontext()):
            step_directory = (destination / f"attempt-{len(list(destination.glob('attempt-*'))) + 1:02d}"
                              if args.tool == "reward" else destination)
            invocation = step_directory / "invocation.json"
            record, directory = step.run(
                ROOT, step_directory,
                [str(ROOT / context["toolbox"]["biology_python"]), str(ROOT / "src/tools.py"), "--invoke", str(invocation)],
                environment=lambda uuid: env | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                timeout=timeout, gpus=context["gpu_ids"] if args.tool in GPU_TOOLS else [],
                minimum_free_mb=context["minimum_free_gpu_mb"],
                lease_timeout=max(0, deadline - time.time()) if deadline is not None else None,
                cancel=cancel, host=context.get("host"), record_name="call.json", record={"tool": args.tool},
                prepare=lambda target: write_json(invocation, {"context": context, "arguments": arguments,
                                                               "state_directory": str(destination)}))
            if record["status"] != "completed":
                error = directory / "error.json"
                if error.exists():
                    detail = read_json(error)
                    error_class = ValueError if detail.get("type") == "ValueError" else RuntimeError
                    raise error_class(detail["error"])
                raise RuntimeError(f"Tool {record['status']}; inspect {directory / 'logs'}")
            print(json.dumps(record | {"result": read_json(directory / "result.json")}, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({"tool": args.tool, "status": "failed", "error": str(exc),
                          "error_type": type(exc).__name__}, ensure_ascii=False))
        return 1
    finally:
        restore_handlers(handlers)


def invoke(path):
    from biology import operations
    path = Path(path)
    request = read_json(path)
    context, arguments = request["context"], request["arguments"]
    context["execution"] = {"gpu_ids": context["gpu_ids"],
                            "minimum_free_mb": context["minimum_free_gpu_mb"],
                            "host": context.get("host")}
    try:
        if arguments["tool"] == "reward":
            operations.validate_reward_inputs(context, arguments)
        # The tool's artifacts go to the output root; this call's own record stays here.
        result = getattr(operations, arguments["tool"])(context, arguments, Path(request["state_directory"]))
        write_json(path.parent / "result.json", result)
    except Exception as exc:
        write_json(path.parent / "error.json", {"error": str(exc), "type": type(exc).__name__})
        raise


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--invoke":
        invoke(sys.argv[2])
    else:
        raise SystemExit(dispatch(parser().parse_args()))
