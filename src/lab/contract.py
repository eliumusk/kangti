"""Owner-selected V4 contract, frozen once before an agent starts."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import shutil

from kernel.config import ROOT, _apply_anchor_card, load_config
from kernel.utils import digest, file_hash, inside, read_json, write_json


def build(target: str, site: str, workspace: Path) -> dict:
    spec_path = inside(ROOT / "targets", f"{target}/target.json")
    spec = read_json(spec_path)
    if spec.get("reward_ruleset") == "v5":
        raise ValueError("This retired V5 shadow target is not an active V4 task; use the original antigen target")
    selected = next((deepcopy(item) for item in spec["targets"] if item["id"] == site), None)
    if selected is None:
        raise ValueError(f"Unknown site {site!r} for {target!r}")
    # This is the only active rule file. No target ruleset or agent flag can select V5.
    rule_path = ROOT / "src/biology/reward_v4.json"
    reward = read_json(rule_path)
    reward.update(version=spec["reward_version"], measurement_protocol=deepcopy(spec["measurement_protocol"]))
    _apply_anchor_card(reward, selected, spec)
    seed = workspace / "inputs/seed-complex.pdb"
    seed.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(inside(ROOT, selected["structure_file"]), seed)
    from biology.structures import pdb_sequences
    chains = pdb_sequences(seed)
    if chains["A"] != selected["chain_sequences"]["A"]:
        raise ValueError("Target seed does not match target sequence")
    from Bio.PDB import PDBIO, PDBParser, Select
    class Antigen(Select):
        def accept_chain(self, chain):
            return chain.id == "A"
    antigen = workspace / "inputs/target.pdb"
    writer = PDBIO()
    writer.set_structure(PDBParser(QUIET=True).get_structure("seed", str(seed)))
    writer.save(str(antigen), Antigen())
    selected.update(structure_path=str(seed), antigen_structure_path=str(antigen))
    context = load_config() | {
        "root": str(ROOT), "workspace": str(workspace), "target": selected, "reward": reward,
        "contract": {"ruleset": "v4", "target": target, "site": site,
                     "target_spec_sha256": file_hash(spec_path),
                     "rule_file_sha256": file_hash(rule_path), "reward_sha256": digest(reward),
                     "seed_sha256": file_hash(seed), "antigen_sha256": file_hash(antigen)},
    }
    return context


def read(workspace: Path, expected: str | None = None) -> dict:
    envelope = read_json(Path(workspace) / "inputs/contract.json")
    context = envelope["context"]
    if envelope["sha256"] != digest(context) or (expected and envelope["sha256"] != expected):
        raise ValueError("Frozen campaign contract has changed")
    if context["contract"]["ruleset"] != "v4":
        raise ValueError("Only V4 is available for new evaluations")
    for key, checksum in (("structure_path", "seed_sha256"),
                          ("antigen_structure_path", "antigen_sha256")):
        if file_hash(context["target"][key]) != context["contract"][checksum]:
            raise ValueError("Frozen target input has changed")
    return context
