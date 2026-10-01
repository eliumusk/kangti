"""Lock a scoring implementation without embedding its rules in orchestration."""
from kangti.io import digest, resource_path
from kangti.records.inputs import file_hash


def measurement_environment(config):
    """Only dependencies used by scoring, independent of exploratory tool additions."""
    toolbox = config["toolbox"]
    return {key: toolbox[key] for key in ("numbering_python", "numbering_versions")}


def verify_reward_lock(root, config, reward):
    frozen = config.get("reward_lock")
    if not frozen:
        return
    if digest(reward) != frozen["reward_sha256"] or digest(config["calculator"]) != frozen["calculator_sha256"]:
        raise ValueError("Reward or calculator configuration differs from the frozen release")
    if (frozen.get("measurement_environment_sha256") and
        digest(measurement_environment(config)) != frozen["measurement_environment_sha256"]):
        raise ValueError("Measurement environment differs from the frozen release")
    for name, sha in frozen["files"].items():
        if file_hash(resource_path(root, name)) != sha:
            raise ValueError(f"Frozen Reward implementation changed: {name}")


def verified_file(root, entry):
    path = resource_path(root, entry["path"])
    if not path.is_file() or file_hash(path) != entry["sha256"]:
        raise ValueError(f"Registered artifact checksum mismatch: {entry['path']}")
    return path
