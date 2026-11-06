"""Normalize native model outputs and measure one fixed representative structure."""
import math
from pathlib import Path

from biology.af3 import confidence_metrics, inspect_structure
from biology.ipsae import calculate as ipsae
from biology.structures import cif_to_pdb, pdb_sequences
from utils import file_hash, read_json, write_json


def cif_atom_confidence(cif):
    from Bio.PDB.MMCIF2Dict import MMCIF2Dict
    data = MMCIF2Dict(str(cif))
    chains = data["_atom_site.label_asym_id"]
    residues = data["_atom_site.label_seq_id"]
    if any(value in (".", "?") for value in residues):
        raise ValueError("V5 pilot accepts exactly two canonical protein chains")
    plddt = data.get("_atom_site.B_iso_or_equiv")
    if plddt is None or len(plddt) != len(chains):
        raise ValueError("Native structure lacks per-atom pLDDT")
    return chains, [float(value) for value in plddt], residues


def normalize(cif, pae, summary, output, model, token_chains=None, token_residues=None):
    """Use the official ipSAE JSON input, retaining the real model identity."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    atom_chains, atom_plddts, atom_residues = cif_atom_confidence(cif)
    if token_chains is None:
        token_chains, token_residues, seen = [], [], set()
        for chain, residue in zip(atom_chains, atom_residues):
            if (chain, residue) not in seen:
                token_chains.append(chain)
                token_residues.append(int(residue))
                seen.add((chain, residue))
    if token_residues is None or len(token_chains) != len(token_residues) or len(token_chains) != len(pae):
        raise ValueError("Native token map and PAE dimensions disagree")
    full = {"atom_chain_ids": atom_chains, "atom_plddts": atom_plddts,
            "token_chain_ids": list(token_chains), "token_res_ids": list(token_residues),
            "pae": [[float(value) for value in row] for row in pae]}
    info = inspect_structure(cif, full)
    if set(info["protein_sequences"]) != {"A", "B"}:
        raise ValueError(f"{model} did not return exactly chains A and B")
    paths = {"structure": Path(cif), "full_data": output / "confidences.json", "summary": Path(summary)}
    write_json(paths["full_data"], full)
    return paths


def normalize_boltz(cif, pae_path, plddt_path, summary, output):
    import numpy as np
    atom_chains, _, residues = cif_atom_confidence(cif)
    plddt = np.load(plddt_path)["plddt"] * 100
    pae = np.load(pae_path)["pae"]
    residues_in_order = list(dict.fromkeys(zip(atom_chains, residues)))
    if len(plddt) != len(residues_in_order) or pae.shape != (len(residues_in_order), len(residues_in_order)):
        raise ValueError("Boltz residue confidence dimensions disagree with its structure")
    indices = {residue: index for index, residue in enumerate(residues_in_order)}
    atom_scores = cif_atom_confidence(cif)[1]
    grouped = {residue: [] for residue in residues_in_order}
    for chain, residue, score in zip(atom_chains, residues, atom_scores):
        grouped[(chain, residue)].append(score)
    means = {residue: math.fsum(scores) / len(scores) for residue, scores in grouped.items()}
    if any(not math.isclose(score, float(plddt[indices[residue]]), abs_tol=0.0011)
           for residue, score in means.items()):
        raise ValueError("Boltz native residue pLDDT disagrees with its structure")
    if list(dict.fromkeys(atom_chains)) != ["A", "B"]:
        raise ValueError("Boltz native chain order must be A then B")
    native_summary = read_json(summary)
    native_pairs = native_summary["pair_chains_iptm"]
    pair_matrix = [[native_pairs[str(i)][str(j)] for j in range(2)] for i in range(2)]
    normalized_summary = Path(output) / "summary.json"
    normalized_summary.parent.mkdir(parents=True, exist_ok=True)
    write_json(normalized_summary, native_summary | {"chain_pair_iptm": pair_matrix,
               "native_summary_file": str(Path(summary).resolve())})
    return normalize(cif, pae.tolist(), normalized_summary, output, "boltz2")


def normalize_mol(cif, full, summary, output, model="mol1"):
    native = read_json(full)
    cif_chains, atom_plddts, _ = cif_atom_confidence(cif)
    atom_tokens = native["atom_to_token_idx"]
    token_ids = native["token_asym_id"]
    if len(atom_tokens) != len(cif_chains) or len(native["atom_plddt"]) != len(atom_tokens):
        raise ValueError("Mol native confidence dimensions disagree with its structure")
    chain_order = list(dict.fromkeys(cif_chains))
    chains = [chain_order[token_ids[token]] for token in atom_tokens]
    if chains != cif_chains:
        raise ValueError("Mol atom/token chain mapping disagrees with its structure")
    if any(not 0 <= value <= 1 for value in native["atom_plddt"]):
        raise ValueError("Mol atom_plddt must use its documented 0..1 scale")
    # Native confidence JSON rounds atom pLDDT to 2 decimals; Protenix also rounds its CIF to 2.
    tolerance = 0.5051 if model == "protenix" else 0.5001
    if any(not math.isclose(a, value * 100, abs_tol=tolerance)
           for a, value in zip(atom_plddts, native["atom_plddt"])):
        raise ValueError("Native structure and pLDDT disagree beyond documented export rounding")
    token_chains = [chain_order[value] for value in token_ids]
    token_residues = []
    for chain in chain_order:
        count = token_chains.count(chain)
        token_residues.extend(range(1, count + 1))
    if token_chains != sorted(token_chains, key=chain_order.index):
        raise ValueError("Mol tokens are not grouped in structure chain order")
    return normalize(cif, native["token_pair_pae"], summary, output, model,
                     token_chains, token_residues)


def local_metrics(relaxed, native_cif, full, target, protocol):
    from biology.geometry import upstream
    source = upstream(Path(__file__).resolve().parents[2])
    contacts = source.get_residue_contacts(str(relaxed), "A", "B", protocol["residue_contact_distance_angstrom"])
    contact_pairs = [(int(a), int(b)) for a, b in contacts]
    interface = {("A", a) for a, b in contact_pairs} | {("B", b) for a, b in contact_pairs}
    hotspot_pairs = [(a, b) for a, b in contact_pairs
                     if a in target["hotspots"] and b in target["cdr_positions"]]
    index = {(chain, residue): i for i, (chain, residue) in
             enumerate(zip(full["token_chain_ids"], full["token_res_ids"]))}
    pae = full["pae"]
    def mean_pae(pairs):
        values = [pae[index[("A", a)]][index[("B", b)]] for a, b in pairs]
        return math.fsum(values) / len(values) if values else None
    atom_plddt = {}
    for chain, score, residue in zip(*cif_atom_confidence(native_cif)):
        atom_plddt.setdefault((chain, int(residue)), []).append(score)
    atom_plddt = {key: math.fsum(values) / len(values) for key, values in atom_plddt.items()}
    cdr3 = [atom_plddt[("B", i)] for i in target["cdr3_positions"]]
    local = [atom_plddt[key] for key in interface]
    return {"interface_pae": mean_pae(contact_pairs), "hotspot_pae": mean_pae(hotspot_pairs),
            "interface_plddt": math.fsum(local) / len(local) / 100 if local else None,
            "cdr3_plddt": math.fsum(cdr3) / len(cdr3) / 100}, {"interface_contact_pairs": contact_pairs,
            "hotspot_contact_pairs": hotspot_pairs}


def localized_clashes(relaxed, protocol, contact_pairs):
    import pyrosetta as pr
    from Bio.PDB import PDBParser
    from scipy.spatial import cKDTree
    from biology.v5_reward import clash_counts
    structure = PDBParser(QUIET=True).get_structure("prediction", str(relaxed))[0]
    atoms = []
    for chain in structure:
        for residue in chain:
            atom = residue["CA"]
            if atom.element != "H":
                atoms.append(((chain.id, residue.id[1]), atom.coord))
    pairs = []
    for i, j in cKDTree([atom[1] for atom in atoms]).query_pairs(protocol["clash_ca_distance_angstrom"]):
        (chain_a, a), (chain_b, b) = atoms[i][0], atoms[j][0]
        if chain_a == chain_b and (a == b or abs(a - b) == 1):
            continue
        pairs.append(((chain_a, a), (chain_b, b)))
    interface = {("A", a) for a, b in contact_pairs} | {("B", b) for a, b in contact_pairs}
    pose = pr.pose_from_pdb(str(relaxed))
    selector = pr.rosetta.core.select.residue_selector.LayerSelector()
    selector.set_layers(pick_core=True, pick_boundary=False, pick_surface=False)
    core = set()
    for index, chain in enumerate(pose.split_by_chain(), 1):
        selected = selector.apply(chain)
        chain_id = pose.pdb_info().chain(pose.conformation().chain_begin(index))
        core.update((chain_id, i) for i, chosen in enumerate(selected, 1) if chosen)
    return clash_counts(pairs, interface, core)


def measure(root, representative, candidate, target, protocol, calculator, directory, rosetta_seed=None):
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    paths = {key: Path(value) for key, value in representative["paths"].items()}
    full = read_json(paths["full_data"])
    values, missing = confidence_metrics(full, read_json(paths["summary"]))
    if missing:
        raise ValueError(f"Missing native confidence values: {missing}")
    pair, pair_details = ipsae(root, calculator["ipsae"], paths, directory / "ipsae", "A", "B")
    values.update(pair)
    prediction = directory / "prediction.pdb"
    if cif_to_pdb(paths["structure"], prediction) != {
            "A": target["chain_sequences"]["A"], "B": candidate["sequence"]}:
        raise ValueError("Representative output sequence does not match its candidate")
    import pyrosetta as pr
    if not pr.rosetta.basic.was_init_called():
        pr.init(f"-mute all -constant_seed -jran {rosetta_seed or protocol['rosetta_seed']}")
    from biology.geometry import calculate as geometry
    structural, details = geometry(root, candidate["design"], prediction, target, protocol, directory / "geometry")
    values.update(structural)
    relaxed = Path(details["relaxed_pdb"])
    local, local_details = local_metrics(relaxed, paths["structure"], full, target, protocol)
    clashes, locations = localized_clashes(relaxed, protocol, local_details["interface_contact_pairs"])
    if sum(clashes.values()) != structural["clashes"]:
        raise ValueError("Localized clashes do not sum to the pinned legacy clash count")
    values.update({f"clashes_{key}": value for key, value in clashes.items()})
    values.update(local)
    write_json(directory / "metrics.json", {"id": candidate["id"], "model": representative["model"],
        "seed": representative["seed"], "status": "completed", "metrics": values,
        "metric_rounding_decimals": protocol.get("metric_rounding_decimals"),
        "paths": {key: str(path) for key, path in paths.items()},
        "path_sha256": {key: file_hash(path) for key, path in paths.items()},
        "clash_locations": locations, "diagnostics": local_details,
        "ipSAE": pair_details, "geometry": details})
    return directory / "metrics.json"
