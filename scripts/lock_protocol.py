"""Publish an interface lock; does not change scientific rules or old locks."""
import argparse
from pathlib import Path

from kangti.campaign.config import load_config
from kangti.io import digest, read_json, write_json
from kangti.records.inputs import file_hash
from kangti.scoring.protocol import measurement_environment


def build_lock(root, campaign_path, output):
    root, output = Path(root).resolve(), Path(output)
    if output.exists():
        raise ValueError("Publish a new interface lock instead of overwriting a previous release")
    cfg, _ = load_config(root, campaign_path)
    reward = read_json(root / cfg["reward_config"])
    calculator = cfg.get("calculator") or read_json(root / cfg["calculator_config"])
    toolbox = cfg.get("toolbox") or read_json(root / cfg["toolbox_config"])
    files = [p for folder in ("kangti/scoring", "resources/sources") for p in (root / folder).rglob("*")
             if p.is_file() and "__pycache__" not in p.parts]
    files += [root / cfg["reward_config"]]
    hashes = {str(p.relative_to(root)): file_hash(p) for p in sorted(files)}
    msa = reward.get("measurement_protocol", {}).get("target_msa")
    if msa:
        # The registered hash is checked against the real shared store at launch.
        hashes[msa["path"]] = msa["sha256"]
    value = {"release": output.stem, "reward_version": reward["version"],
             "reward_sha256": digest(reward), "calculator_sha256": digest(calculator), "files": hashes,
             "measurement_environment_sha256": digest(measurement_environment({"toolbox": toolbox})),
             "interface_revision": "cohesive-workflow-20260930",
             "change_note": "Unified production measurement and environment profile; unchanged scientific Reward and calculator semantics. Tool discovery, runtime policy and research diagnostics are deployment-versioned."}
    write_json(output, value)
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", default="configs/campaigns/pdl1.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build_lock(Path(__file__).resolve().parents[1], args.campaign, args.output)
