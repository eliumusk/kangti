"""Load the one configuration and the selected antigen/site."""
from pathlib import Path

from utils import inside, read_json

ROOT = Path(__file__).resolve().parents[1]


def load_config():
    try:
        import tomllib
    except ModuleNotFoundError:  # python < 3.11（远程 GPU 节点只有 3.10）
        from vendor import tomli as tomllib
    return tomllib.loads((ROOT / "config.toml").read_text())


def load_context(target, workspace, site=None):
    config = load_config()
    spec = read_json(inside(ROOT / "targets", f"{target}/target.json"))
    choices = spec["targets"]
    selected = next((t for t in choices if t["id"] == site), None) if site else choices[0]
    if selected is None:
        raise ValueError(f"Unknown site; choose from {[t['id'] for t in choices]}")
    selected = selected | {"structure_path": str(inside(ROOT, selected["structure_file"]))}
    # V4 ruleset selection (2026-10-25 calibration): spec["reward_ruleset"]="v4"
    # selects reward_v4.json (interface_hydrophobicity demoted to advisory).
    # Absent field keeps the frozen V2 — every historical spec stays bit-identical.
    ruleset = spec.get("reward_ruleset", "v2")
    if ruleset not in ("v2", "v4"):
        raise ValueError(f"Unknown reward_ruleset: {ruleset}")
    reward = read_json(ROOT / ("src/biology/reward_v4.json" if ruleset == "v4" else "src/biology/reward.json"))
    reward.update(version=spec["reward_version"], measurement_protocol=spec["measurement_protocol"])
    return config | {"root": str(ROOT), "workspace": str(Path(workspace).resolve()),
                     "target": selected, "reward": reward}
