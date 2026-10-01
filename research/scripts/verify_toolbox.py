"""Exercise real scientific tools in the worker image without network or LLM auth."""
import argparse
import os
from pathlib import Path
import shutil

from kangti.runtime.container import docker_command, remove_container
from kangti.campaign.config import load_campaign_config
from kangti.io import read_json, write_json
from kangti.scoring.protocol import verify_reward_lock
from kangti.runtime.process import gpu_lease, run_process


parser = argparse.ArgumentParser()
parser.add_argument("--gpu", type=int, default=2)
parser.add_argument("--output", required=True)
parser.add_argument("--generator", action="store_true", help="Sample, repeat, build and score a real generated sequence")
parser.add_argument("--campaign", default="configs/campaigns/pdl1.json")
parser.add_argument("--target", help="Target ID for a campaign containing multiple epitopes")
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
directory = (root / args.output).resolve()
directory.mkdir(parents=True, exist_ok=False)
work, control = directory / "work", directory / "control"
work.mkdir(); control.mkdir()
cfg, _ = load_campaign_config(root, args.campaign)
cfg["docker"]["network"] = "none"
reward = read_json(root / cfg["reward_config"])
verify_reward_lock(root, cfg, reward)
write_json(directory / "config.json", cfg)
env = os.environ.copy()
env.update({key: str(root / "shared/cache" / sub) for key, sub in
            (("HF_HOME", "huggingface"), ("TORCH_HOME", "torch"), ("XDG_CACHE_HOME", "xdg"))})
target = next(t for t in cfg["targets"] if t["id"] == args.target) if args.target else cfg["targets"][0]
target = target | {"structure_path": str(root / target["structure_file"])}
shutil.copyfile(target["structure_path"], work / "control.pdb")
write_json(work / "task.json", {"target": target})
write_json(work / "control-candidates.json", [{"id": "input-scaffold-control", "sequence": target["seed_binder_sequence"], "structure_file": "control.pdb"}])
write_json(control / "tool-context.json", {"root": str(root), "workspace": str(work), "target": target,
    "calculator": cfg["calculator"], "reward": reward, "toolbox": cfg["toolbox"], "max_gpu_calls": 1})
write_json(control / "schema.json", {})
(work / "probe.py").write_text('''import json, subprocess
from pathlib import Path
assert not Path("/run/kangti-auth.json").exists()
def call(*command):
    subprocess.run(["python3", "-m", "kangti", "tools", *command], check=True)
def read(path):
    return json.loads(Path(path).read_text())
call("doctor", "--output", "tool-runs/doctor")
call("inspect", "--structure", "control.pdb", "--output", "tool-runs/inspect")
generator = GENERATOR_MODE
if generator:
    target = read("task.json")["target"]
    positions = [p for p in target["cdr_positions"] if target["seed_binder_sequence"][p-1] != "C"]
    for suffix in ("a", "b"):
        call("sample", "--positions", ",".join(map(str, positions)), "--count", "16",
             "--temperature", "0.2", "--seed", "42", "--output", "tool-runs/sample-" + suffix)
    first, second = (read("tool-runs/sample-" + suffix + "/sequences.json") for suffix in ("a", "b"))
    assert first["samples"] == second["samples"], "Fixed-seed generation did not reproduce"
    for sample in first["samples"]:
        assert all(sample["sequence"][i-1] == aa for i, aa in enumerate(target["seed_binder_sequence"], 1) if i not in positions)
    generated = next(s for s in first["samples"] if s["sequence"] != target["seed_binder_sequence"])
    call("number", "--sequence", generated["sequence"], "--output", "tool-runs/number")
    call("design", "--sequence", generated["sequence"], "--seed", "42", "--output", "tool-runs/build")
    call("inspect", "--structure", "tool-runs/build/design.pdb", "--output", "tool-runs/inspect-generated")
    chains = read("tool-runs/inspect-generated/result.json")["chain_sequences"]
    assert chains == {"A": target["chain_sequences"]["A"], "B": generated["sequence"]}
    Path("generated-candidates.json").write_text(json.dumps([{"id": generated["id"], "sequence": generated["sequence"], "structure_file": "tool-runs/build/design.pdb"}]))
    call("reward", "--candidates", "generated-candidates.json", "--output", "tool-runs/generated-reward")
    Path("generation-verification.json").write_text(json.dumps({"same_seed_reproduced": True,
        "protected_binder_positions_unchanged": True, "antigen_unchanged": True,
        "generated_count": len(first["samples"]), "unique_sequences": first["unique_sequences"],
        "selected": generated, "source_sha256": first["source_sha256"],
        "model": first["model"], "upstream_commit": first["upstream_commit"]}, indent=2))
else:
    call("reward", "--candidates", "control-candidates.json", "--output", "tool-runs/known-control")
report = read("tool-runs/" + ("generated-reward" if generator else "known-control") + "/reward-report.json")
assert report["complete_batch"] and len(report["candidates"][0]["checks"]) == 15
print(json.dumps({"engineering_status":"passed", "pass_rate":report["pass_rate"]}))
'''.replace("GENERATOR_MODE", repr(args.generator)))
with gpu_lease(root, [args.gpu], 7200, minimum_free_mb=20000):
    argv, name = docker_command(root, cfg, work, control / "schema.json",
        [str(root / cfg["codex_executable"])], env, args.gpu,
        read_only=[target["structure_path"]], authenticate=False)
    argv[-1:] = ["python3", str(work / "probe.py")]
    try:
        process = run_process(argv, root, control / "probe", 3600)
    finally:
        remove_container(name)
if process["status"] != "completed":
    raise RuntimeError(f"Probe {process['status']}: {control / 'probe'}")
report = read_json(work / "tool-runs" / ("generated-reward" if args.generator else "known-control") / "reward-report.json")
write_json(directory / "verification.json", {"engineering_status": "passed", "process": process,
    "reward_sha256": report["reward_sha256"], "complete_batch": report["complete_batch"],
    "generator": args.generator, "network": "none", "llm_credentials_mounted": False,
    "pass_rate": report["pass_rate"], "failed_rules": report["candidates"][0]["failed_rules"],
    "generation": read_json(work / "generation-verification.json") if args.generator else None})
print(directory)
