"""Kimi Code adapter with per-call Docker state and an explicit JSON result file."""
import json
import os
from pathlib import Path
import uuid

from kangti.runtime.container import remove_container
from kangti.io import inside, read_json, write_json
from kangti.runtime.process import run_process


def validate_result(value, schema):
    kind = schema["type"]
    if kind == "object":
        if not isinstance(value, dict) or set(value) != set(schema["required"]):
            raise ValueError("Kimi result object fields do not match the required schema")
        for key, spec in schema["properties"].items():
            validate_result(value[key], spec)
    elif kind == "array":
        if not isinstance(value, list):
            raise ValueError("Expected an array in Kimi result")
        for item in value:
            validate_result(item, schema["items"])
    elif kind == "string":
        if not isinstance(value, str) or ("enum" in schema and value not in schema["enum"]):
            raise ValueError("Invalid string in Kimi result")
    else:
        raise ValueError("Unsupported Kimi result schema type")


def container_command(root, cfg, work, readonly, prompt, model):
    options = cfg["kimi"]
    executable = inside(root, options["executable"])
    config = Path(options["auth_config"]).expanduser().resolve()
    if not executable.is_file() or not config.is_file():
        raise ValueError("Kimi executable or existing authentication configuration is missing")
    name = "kangti-kimi-" + uuid.uuid4().hex
    uid, gid = os.getuid(), os.getgid()
    cmd = ["docker", "run", "--rm", "--init", "--name", name, "--user", f"{uid}:{gid}",
           "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--read-only",
           "--pids-limit", "256", "--memory", options["memory"], "--cpus", str(options["cpus"]),
           "--network", "bridge", "--workdir", str(work), "--tmpfs", "/tmp:rw,nosuid,nodev,size=512m",
           "--tmpfs", f"/run/kimi-state:rw,nosuid,nodev,size=256m,uid={uid},gid={gid}",
           "--env", "KIMI_CODE_HOME=/run/kimi-state", "--env", "CUDA_VISIBLE_DEVICES=",
           "--env", "PYTHONDONTWRITEBYTECODE=1", "--env", "OMP_NUM_THREADS=2", "--env", "OPENBLAS_NUM_THREADS=2",
           "--env", "PYTHONPATH=/opt/kangti-code:/opt/kangti-biology"]

    def mount(source, destination=None, writable=False):
        source = Path(source).resolve()
        destination = str(destination or source)
        if not source.exists() or "," in str(source) or "," in destination:
            raise ValueError("Invalid Kimi container mount")
        cmd.extend(["--mount", f"type=bind,source={source},target={destination}" + ("" if writable else ",readonly")])

    mount(executable, "/usr/local/bin/kimi")
    mount(config, "/run/kimi-config.toml")
    mount(work, writable=True)
    mount(root / "kangti", "/opt/kangti-code/kangti")
    mount(inside(root, options["biology_site_packages"]), "/opt/kangti-biology")
    for path in readonly:
        path = Path(path).resolve()
        if path == root or not path.is_relative_to(root):
            raise ValueError("Kimi may only read selected project input/parent artifacts")
        mount(path)
    cmd += ["--entrypoint", "sh", options["image"], "-c",
            'mkdir -p /tmp/no-kimi-skills && ln -s /run/kimi-config.toml /run/kimi-state/config.toml && exec "$@"', "kangti-kimi",
            "/usr/local/bin/kimi", "--skills-dir", "/tmp/no-kimi-skills", "-m", model,
            "-p", prompt, "--output-format", "stream-json"]
    return cmd, name


class KimiBackend:
    def __init__(self, root, cfg, cancel, environment):
        self.root, self.cfg, self.cancel, self.environment = root, cfg, cancel, environment

    def call(self, directory, prompt, schema, timeout, gpu=None):
        directory = Path(directory)
        work, control = directory / "work", directory / "control"
        work.mkdir(parents=True, exist_ok=True)
        control.mkdir(parents=True, exist_ok=True)
        role = "planner" if "tasks" in schema["properties"] else "worker"
        model = self.cfg[role + "_model"]
        write_json(control / "output-schema.json", schema)
        prompt += ("\n\n结束前必须在当前工作目录写入 .kangti-result.json，内容为符合以下 schema 的 JSON 对象。"
                   "这是程序读取的唯一最终交付入口，不能仅在回答里给出 JSON。"
                   "不要读取认证配置、环境中的凭证或容器外文件。\n" + json.dumps(schema, ensure_ascii=False))
        (control / "prompt.md").write_text(prompt)
        readonly = []
        if (work / "task.json").exists():
            context = read_json(work / "task.json")
            readonly.extend(context["target"][key] for key in ("structure_path", "sequence_path") if context["target"].get(key))
            if context.get("parent") and context["parent"].get("workspace"):
                readonly.append(context["parent"]["workspace"])
        argv, name = container_command(self.root, self.cfg, work, readonly, prompt, model)
        try:
            process = run_process(argv, work, control, timeout, env=self.environment(), cancel=self.cancel)
        finally:
            cleaned = remove_container(name)
        process.update(execution_backend="docker", container_cleanup_ok=cleaned, role=role,
                       requested_model=model, backend="kimi", usage={})
        # Raw public CLI events remain in stdout.jsonl; no fabricated token totals.
        write_json(control / "process.json", process)
        if process["status"] != "completed" or not cleaned:
            raise RuntimeError(f"Kimi {process['status']}; inspect {control}")
        final = read_json(inside(work, ".kangti-result.json"))
        validate_result(final, schema)
        write_json(control / "final.json", final)
        return final, process
