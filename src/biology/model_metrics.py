"""Normalize native model confidence with explicit chain and scale validation."""
import math
from pathlib import Path

from biology.af3 import confidence_metrics, inspect_structure
from kernel.utils import file_hash, read_json, write_json


def cif_atom_confidence(cif):
    from Bio.PDB.MMCIF2Dict import MMCIF2Dict
    data = MMCIF2Dict(str(cif))
    chains = data["_atom_site.label_asym_id"]
    residues = data["_atom_site.label_seq_id"]
    if any(value in (".", "?") for value in residues):
        raise ValueError("Model output must contain canonical protein residues")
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

