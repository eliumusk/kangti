"""Small file/JSON CLI interface to shared scientific tools.

Tool calls are exploratory. Final submissions are always re-evaluated by the
host from the frozen configuration after the agent exits.
"""
import json
import os
from pathlib import Path
import sys
import time

from kangti.io import digest, inside, lock, now, read_json, write_json
from kangti.runtime.process import run_process


from kangti.tools.registry import TOOLS, catalog, execute, validate_inputs


def dispatch(args):
    if args.tool == "list":
        value = {"tools": catalog()}
        if args.context:
            context = read_json(args.context)
            value["reward_version"] = context["reward"]["version"]
            value["measurement_protocol"] = context["reward"].get("measurement_protocol")
        print(json.dumps(value, indent=2))
        return 0
    if not args.context:
        raise ValueError("Pass --context or set KANGTI_TOOL_CONTEXT")
    context = read_json(args.context)
    workspace = Path(context["workspace"]).resolve()
    if args.tool == "budget":
        print(json.dumps(budget_status(context)))
        return 0
    directory = inside(workspace, args.output)
    # One heavyweight operation per leased GPU. This also protects counters when
    # a worker starts multiple CLI processes. The container/time budget remains
    # the enforced resource boundary; workspace counters are cooperative.
    with lock(workspace / ".toolbox.lock", blocking=True):
        directory.mkdir(parents=True, exist_ok=False)
        started = time.monotonic()
        record = {"tool": args.tool, "started_at": now(), "output": str(directory),
                  "reward_sha256": digest(context["reward"]), "context_sha256": digest(context), "status": "running"}
        write_json(directory / "call.json", record)
        try:
            budget = budget_status(context)
            remaining = budget["remaining_seconds"]
            timeout = context["toolbox"]["timeout_seconds"]
            if remaining is not None:
                timeout = min(timeout, remaining)
            if TOOLS[args.tool].expensive:
                if remaining is not None:
                    timeout -= budget["submission_reserve_seconds"]
                    if timeout <= 0:
                        raise ValueError("Submission reserve reached; preserve the method and finish this task")
                counter = workspace / ".toolbox-budget.json"
                used = read_json(counter)["gpu_calls"] if counter.exists() else 0
                if used >= context["max_gpu_calls"]:
                    raise ValueError("GPU tool-call budget exhausted; submit the available candidate and method as completed")
            # Tool-owned input checks run before charging or starting work.
            # Failures use the same call.json/tool-events.jsonl as any tool error.
            validate_inputs(context, vars(args))
            if TOOLS[args.tool].expensive:
                write_json(counter, {"gpu_calls": used + 1})
            request = directory / "invocation.json"
            write_json(request, {"context": context, "arguments": vars(args)})
            env = os.environ.copy()
            env["JAX_PLATFORMS"] = "cuda"
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2]) + os.pathsep + env.get("PYTHONPATH", "")
            python = Path(context["root"]) / context["toolbox"]["biology_python"]
            process = run_process([str(python), "-m", "kangti.tools.cli", str(request)], workspace,
                directory / "process", max(0, timeout), env=env)
            if process["status"] != "completed":
                detail = directory / "error.json"
                raise RuntimeError(read_json(detail)["error"] if detail.exists() else f"Tool {process['status']}; inspect {directory / 'process/stderr.log'}")
            result = read_json(directory / "result.json")
            record.update(status="completed", result_file=str(directory / "result.json"))
            print(json.dumps({"status": "completed", "output": str(directory), "result": result}, ensure_ascii=False))
            return 0
        except Exception as exc:
            record.update(status="failed", error=str(exc))
            print(json.dumps(record, ensure_ascii=False))
            return 1
        finally:
            record.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
            write_json(directory / "call.json", record)
            with (workspace / "tool-events.jsonl").open("a") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")


def budget_status(context):
    budget = context.get("budget", {})
    counter = Path(context["workspace"]) / ".toolbox-budget.json"
    used = read_json(counter)["gpu_calls"] if counter.exists() else 0
    deadline = budget.get("deadline_unix")
    return {"remaining_seconds": max(0, round(deadline - time.time(), 1)) if deadline else None,
            "submission_reserve_seconds": budget.get("submission_reserve_seconds", 0),
            "gpu_calls_used": used, "gpu_calls_remaining": max(0, context["max_gpu_calls"] - used)}


if __name__ == "__main__":
    invocation = Path(sys.argv[1]).resolve()
    request = read_json(invocation)
    try:
        result = execute(request["context"], request["arguments"], invocation.parent)
        write_json(invocation.parent / "result.json", result)
    except Exception as exc:
        write_json(invocation.parent / "error.json", {"error": str(exc), "type": type(exc).__name__})
        raise
