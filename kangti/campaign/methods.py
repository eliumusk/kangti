"""Version submitted design workflows and replay them before independent scoring."""
from pathlib import Path
import shutil

from kangti.runtime.container import docker_command, remove_container
from kangti.records.inputs import file_hash
from kangti.io import digest, inside, read_json, safe_id, write_json
from kangti.runtime.process import run_process


def prepare_submission(root, cfg, directory, final, context, timeout, env, cancel, gpu, status):
    """Record workflow artifacts and return the fresh workspace to score.

    Record the bundle before replay so a failed method remains available for
    diagnosis and future attempts, just like a successful method.
    """
    work = Path(directory) / "work"
    exploring = bool(cfg.get("exploration"))
    policy = cfg.get("exploration")
    if not policy:
        return work, final["candidates_file"]
    parent = context.get("parent") or {}
    pipeline = snapshot_pipeline(work, final["pipeline_file"], Path(directory) / "pipeline-bundle",
                                 parent.get("pipeline"), allow_unchanged=exploring)
    status["pipeline"] = pipeline
    args = (root, cfg, Path(directory) / "pipeline-execution", pipeline, context,
            min(policy.get("replay_timeout_seconds", 1200), timeout), env, cancel)
    replay = replay_exploration(*args, gpu)
    declared = read_json(inside(work, final["candidates_file"]))
    regenerated = read_json(Path(replay["workspace"]) / "candidates.json")
    def identities(candidates):
        return sorted((row["id"], row.get("sequence")) for row in candidates)
    if identities(declared) != identities(regenerated):
        raise ValueError("Replayed candidate identities/sequences differ from the submitted candidates")
    replay["submitted_identity_verified"] = True
    replay["submitted_candidates_sha256"] = digest(declared)
    write_json(Path(directory) / "pipeline-execution/replay.json", replay)
    status["pipeline_replay"] = replay
    return Path(replay["workspace"]), "candidates.json"




def snapshot_pipeline(work, manifest_path, destination, parent=None, allow_unchanged=False):
    work, destination = Path(work), Path(destination)
    spec = read_json(inside(work, manifest_path))
    if spec.get("schema_version") != 1:
        raise ValueError("Unsupported pipeline manifest version")
    safe_id(spec["name"])
    for key in ("version", "method", "change_summary"):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f"Pipeline needs {key}")
    files = spec.get("files")
    if not isinstance(files, list) or not files or len(files) != len(set(files)):
        raise ValueError("Pipeline must list unique source/config files")
    if spec.get("entrypoint") not in files or not spec["entrypoint"].endswith(".py"):
        raise ValueError('Pipeline entrypoint must be a listed Python source, e.g. "workflow.py", not a shell command')
    if spec.get("parameters") not in files or not spec["parameters"].endswith(".json"):
        raise ValueError("Pipeline parameters must be a separate listed JSON file")
    read_json(inside(work, spec["parameters"]))
    hashes = {}
    for name in files:
        if name in ("pipeline.json", "manifest.json"):
            raise ValueError("Pipeline source files may not overwrite bundle metadata")
        path = inside(work, name)
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 2_000_000:
            raise ValueError(f"Pipeline requires small regular files: {name}")
        # Resolve to canonical paths to reject duplicate aliases and collisions.
        if str(path.relative_to(work.resolve())) != name:
            raise ValueError("Pipeline file paths must be canonical relative paths")
        hashes[name] = file_hash(path)
    content_hash = digest({"files": hashes, "entrypoint": spec["entrypoint"], "parameters": spec["parameters"]})
    expected_parent = parent["content_sha256"] if parent else ""
    if spec.get("parent_sha256", "") != expected_parent:
        raise ValueError("Pipeline parent hash does not match the assigned parent")
    if parent and content_hash == expected_parent and not allow_unchanged:
        raise ValueError("Next round must change workflow code or parameters, not only its description")
    destination.mkdir()
    for name in files:
        target = inside(destination, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(inside(work, name), target)
    write_json(destination / "pipeline.json", spec)
    report = {"name": spec["name"], "version": spec["version"], "method": spec["method"],
              "change_summary": spec["change_summary"], "parent_sha256": expected_parent,
              "content_sha256": content_hash, "files": hashes, "bundle_path": str(destination.resolve()),
              "entrypoint": spec["entrypoint"], "parameters": spec["parameters"]}
    write_json(destination / "manifest.json", report)
    return report


def replay_exploration(root, cfg, directory, pipeline, context, timeout, env, cancel, gpu):
    """Re-run agent-authored methods with tool access, no LLM/auth/network."""
    directory = Path(directory)
    work = directory / "work"
    work.mkdir(parents=True)
    for name, sha in pipeline["files"].items():
        source = inside(pipeline["bundle_path"], name)
        if file_hash(source) != sha:
            raise ValueError("Workflow bundle changed before replay")
        destination = inside(work, name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    write_json(work / "task.json", context)
    control = directory / "control"
    write_json(control / "schema.json", {})
    write_json(control / "tool-context.json", {"root": str(root), "workspace": str(work),
        "target": context["target"], "reward": context["reward"], "calculator": cfg["calculator"],
        "toolbox": cfg["toolbox"], "max_gpu_calls": context["gpu_tool_budget"]})
    replay_cfg = cfg | {"docker": cfg["docker"] | {"network": "none"}}
    inputs = [context["target"][key] for key in ("structure_path", "sequence_path") if context["target"].get(key)]
    argv, name = docker_command(root, replay_cfg, work, control / "schema.json",
        ["python3", str(work / pipeline["entrypoint"]), "--task", "task.json", "--parameters", pipeline["parameters"],
         "--output", "candidates.json", "--seed", str(cfg["exploration"].get("replay_seed", 20260929))],
        env, gpu, read_only=inputs, authenticate=False)
    try:
        process = run_process(argv, work, control, timeout, env=env, cancel=cancel)
    finally:
        cleanup_ok = remove_container(name)
    if process["status"] != "completed" or not cleanup_ok:
        raise RuntimeError(f"Workflow replay failed; inspect {control}")
    candidates = read_json(work / "candidates.json")
    if not isinstance(candidates, list) or len(candidates) != cfg["candidate_count"]:
        raise ValueError("Replayed workflow produced the wrong final candidate count")
    report = {"status": "replayed", "workspace": str(work), "candidate_sha256": digest(candidates),
              "source_sha256": pipeline["content_sha256"], "elapsed_seconds": process["elapsed_seconds"],
              "network": "none", "credentials_mounted": False, "container_cleanup_ok": cleanup_ok}
    write_json(directory / "replay.json", report)
    return report
