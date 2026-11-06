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
    # V5 is available only on an explicitly separate shadow target; historical V2/V4
    # target files and their production measurement path remain unchanged.
    ruleset = spec.get("reward_ruleset", "v2")
    if ruleset not in ("v2", "v4", "v5"):
        raise ValueError(f"Unknown reward_ruleset: {ruleset}")
    reward_file = {"v2": "reward.json", "v4": "reward_v4.json", "v5": "reward_v5.json"}[ruleset]
    reward = read_json(ROOT / "src/biology" / reward_file)
    reward.update(version=spec["reward_version"], measurement_protocol=spec["measurement_protocol"])
    if ruleset == "v4":
        _apply_anchor_card(reward, selected, spec)
    return config | {"root": str(ROOT), "workspace": str(Path(workspace).resolve()),
                     "target": selected, "reward": reward}


def _apply_anchor_card(reward, selected, spec):
    """V4.1: per-target anchored confidence thresholds (read-only projection).

    A card derived by scripts/derive_anchors.py (frozen formula: decoy
    null distributions + seed anchors only — campaign candidates never enter)
    overrides the threshold of every rule it marks `separating`. Cards are
    per MSA mode; the mode must match the spec's protocol. No card, no
    override: targets without usable anchors keep the global V4 thresholds.
    """
    import copy

    mode = spec["measurement_protocol"].get("msa_mode", "target")
    if mode not in ("target", "target_binder"):
        return
    # card files are named by derivation arm: 'v2' cards serve the 'target'
    # protocol, 'binder_msa' cards serve 'target_binder'
    arm = "binder_msa" if mode == "target_binder" else "v2"
    card_path = ROOT / "calibration" / "anchors" / f"{selected['antigen_id']}-{arm}.json"
    if not card_path.is_file():
        return
    card = read_json(card_path)
    if not str(card.get("version", "")).startswith("anchors-v4.1"):
        raise ValueError(f"Unsupported anchor card version: {card.get('version')}")
    by_name = {rule["name"]: rule for rule in reward["rules"]}
    for metric, derived in (card.get("metrics") or {}).items():
        if derived.get("class") != "separating" or metric not in by_name:
            continue
        rule = by_name[metric]
        rule["threshold"] = derived["threshold"]
        rule["anchored"] = {"source": str(card_path.relative_to(ROOT)),
                            "anchor": derived.get("anchor"),
                            "decoy_max": derived.get("decoy_max")}
