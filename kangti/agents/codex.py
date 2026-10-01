"""Codex CLI adapter. Runtime and model selection are configuration driven."""
import json
from pathlib import Path

from kangti.runtime.container import docker_command, remove_container
from kangti.io import inside, read_json, write_json
from kangti.runtime.process import run_process
from kangti.records.trajectories import collect_native, process_cost


def collect_usage(path):
    usage, thread_id, last_error = {}, None, None
    for line in Path(path).read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "thread.started":
            thread_id = event.get("thread_id")
        if event.get("type") == "turn.completed":
            for k, v in event.get("usage", {}).items():
                if type(v) is int:
                    usage[k] = usage.get(k, 0) + v
        if event.get("type") == "error":
            last_error = event.get("message")
        elif event.get("type") == "turn.failed":
            last_error = event.get("error", {}).get("message", last_error)
    return {"thread_id": thread_id, "usage": usage, "last_error": last_error}


class CodexBackend:
    def __init__(self, root, cfg, cancel, environment):
        self.root, self.cfg, self.cancel, self.environment = root, cfg, cancel, environment
        self.codex = cfg.get("codex_executable", "toolchain/bin/codex")
        if "/" in self.codex and not Path(self.codex).is_absolute():
            self.codex = str((root / self.codex).resolve())

    def call(self, directory, prompt, schema, timeout, gpu=None):
        directory = Path(directory)
        work = directory / "work"
        control = directory / "control"
        work.mkdir(parents=True, exist_ok=True)
        control.mkdir(parents=True, exist_ok=True)
        schema_path = control / "output-schema.json"
        final_path = control / "final.json"
        write_json(schema_path, schema)
        containerized = self.cfg.get("execution_backend") == "docker"
        capture_native = self.cfg.get("capture_native_sessions", False)
        if capture_native and not containerized:
            raise ValueError("Native rollout capture currently requires the isolated Docker backend")
        # Docker provides the filesystem boundary; the host still uses native sandboxing.
        sandbox = "danger-full-access" if containerized else "workspace-write"
        cli_final = work / ".kangti-final.json" if containerized else final_path
        argv = [self.codex, "-a", "never", "exec", "--sandbox", sandbox,
                "--json", "--skip-git-repo-check", "--color", "never",
                "--cd", str(work), "--output-schema", "/run/kangti-schema.json" if containerized else str(schema_path),
                "--output-last-message", str(cli_final)]
        role = "planner" if "tasks" in schema["properties"] else "worker"
        model = self.cfg.get(role + "_model", self.cfg.get("model"))
        if model:
            argv.extend(["--model", model])
        for feature in self.cfg.get("codex_disabled_features", []):
            argv.extend(["--disable", feature])
        if not containerized and self.cfg.get("network_access", False):
            argv.extend(["-c", "sandbox_workspace_write.network_access=true"])
        if not containerized and self.cfg.get("allow_cache_writes", False):
            argv.extend(["--add-dir", str(self.root / "shared" / "cache")])
        argv.append("-")
        env = self.environment()
        env["CUDA_VISIBLE_DEVICES"] = "" if gpu is None else str(gpu)
        container_name = None
        if containerized:
            readonly = []
            if (work / "task.json").exists():
                context = read_json(work / "task.json")
                readonly.extend(context.get("read_only_paths", []))
                for field in ("sequence_path", "structure_path"):
                    if context.get("target", {}).get(field):
                        readonly.append(context["target"][field])
                if context.get("parent") and context["parent"].get("workspace"):
                    readonly.append(context["parent"]["workspace"])
                if context.get("parent") and context["parent"].get("pipeline"):
                    readonly.append(context["parent"]["pipeline"]["bundle_path"])
                if context.get("parent") and context["parent"].get("pipeline_replay"):
                    readonly.append(context["parent"]["pipeline_replay"]["workspace"])
                for experience in context.get("experiences", []) + context.get("previous_round", []):
                    if experience.get("pipeline"):
                        readonly.append(experience["pipeline"]["bundle_path"])
            input_index = directory / "input-index.json"
            if input_index.is_file():
                readonly.extend(read_json(input_index).get("read_only_paths", []))
            readonly = list(dict.fromkeys(readonly))
            agent_gpu = gpu if self.cfg.get("agent_uses_gpu", True) else None
            argv, container_name = docker_command(self.root, self.cfg, work, schema_path,
                                                   argv, env, agent_gpu, readonly,
                                                   sessions=control / "codex-sessions" if capture_native else None)
        try:
            result = run_process(argv, work, control, max(0, timeout), stdin=prompt,
                                 env=env, cancel=self.cancel)
        finally:
            cleanup_ok = remove_container(container_name) if container_name else True
        result.update(execution_backend="docker" if containerized else "native",
                      container_cleanup_ok=cleanup_ok)
        result.update(collect_usage(control / "stdout.jsonl"), role=role,
                      requested_model=model or "inherited_from_codex_config")
        if capture_native:
            result["trajectory"] = collect_native(control, result["thread_id"])
        write_json(control / "process.json", result)
        cost = process_cost(control / "process.json")
        result.update({k: cost[k] for k in ("usage", "usage_complete", "usage_source")})
        write_json(control / "process.json", result)
        if result["status"] != "completed":
            raise RuntimeError(f'Codex {result["status"]}: {result.get("last_error") or "inspect control logs"}')
        if capture_native and result["trajectory"]["status"] != "captured":
            raise RuntimeError("Native Codex rollout missing or incomplete; inspect trajectory-manifest.json")
        final = read_json(inside(work, cli_final.name) if containerized else final_path)
        if containerized:
            write_json(final_path, final)
        return final, result
