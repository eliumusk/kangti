"""Read native AF3 confidence artifacts, preserving missing values as unavailable."""
import math


def numeric(value, name, minimum=0, maximum=None):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"{name} outside the native AF3 scale")
    return value


def validate_full_data(data):
    atom_chains, plddts = data.get("atom_chain_ids"), data.get("atom_plddts")
    token_chains, residues, pae = (data.get(k) for k in ("token_chain_ids", "token_res_ids", "pae"))
    if not all(isinstance(x, list) and x for x in (atom_chains, plddts, token_chains, residues, pae)):
        raise ValueError("Native AF3 atom/token confidence arrays are required")
    if len(atom_chains) != len(plddts) or len(token_chains) != len(residues) or len(pae) != len(token_chains):
        raise ValueError("AF3 atom/token confidence dimensions disagree")
    for chain in atom_chains + token_chains:
        if not isinstance(chain, str) or not chain:
            raise ValueError("Invalid AF3 chain identifier")
    if any(type(r) is not int or r < 1 for r in residues):
        raise ValueError("AF3 token residue IDs must be positive integers")
    for value in plddts:
        numeric(value, "atom_plddts", maximum=100)
    for row in pae:
        if not isinstance(row, list) or len(row) != len(token_chains):
            raise ValueError("AF3 PAE must be square and token-aligned")
        for value in row:
            numeric(value, "pae")


def confidence_metrics(full_data, summary=None):
    validate_full_data(full_data)
    metrics = {
        "external_plddt": math.fsum(full_data["atom_plddts"]) / len(full_data["atom_plddts"]) / 100,
        "external_pae": math.fsum(math.fsum(row) for row in full_data["pae"]) / len(full_data["pae"]) ** 2,
    }
    missing = {}
    for source, output in (("iptm", "external_iptm"), ("ptm", "external_ptm")):
        if summary is None or source not in summary:
            missing[output] = "native_af3_summary_confidences_missing"
        else:
            metrics[output] = numeric(summary[source], source, maximum=1)
    return metrics, missing


def inspect_structure(path, full_data, modified_residue_parents=None):
    """Bind full_data to native mmCIF chains/residues, including ligand atom ordering."""
    from Bio.Data.PDBData import protein_letters_3to1
    from Bio.PDB.MMCIF2Dict import MMCIF2Dict

    cif = MMCIF2Dict(str(path))
    atom_chains = cif["_atom_site.label_asym_id"]
    if any(len(cif[k]) != len(atom_chains) for k in ("_atom_site.label_seq_id", "_atom_site.label_comp_id")):
        raise ValueError("Inconsistent mmCIF atom columns")
    if atom_chains != full_data["atom_chain_ids"]:
        raise ValueError("AF3 full_data atom order/chains do not match the registered mmCIF")
    models = set(cif.get("_atom_site.pdbx_PDB_model_num", ["1"]))
    if len(models) != 1:
        raise ValueError("Exactly one structure model is supported")
    parents = modified_residue_parents or {}
    if any(k in protein_letters_3to1 or v not in set(protein_letters_3to1.values()) for k, v in parents.items()):
        raise ValueError("Modified residue parents must explicitly map nonstandard to canonical residues")
    residues, atom_counts, modifications = {}, {}, {}
    for chain, seq_id, name in zip(atom_chains, cif["_atom_site.label_seq_id"], cif["_atom_site.label_comp_id"]):
        if seq_id in (".", "?"):
            continue  # Ligand atoms remain in the full-complex confidence averages.
        if name not in protein_letters_3to1 and name not in parents:
            raise ValueError("Nonstandard protein residues require explicit parent mapping")
        key = (chain, int(seq_id))
        aa = protein_letters_3to1.get(name, parents.get(name))
        atom_counts[key] = atom_counts.get(key, 0) + 1
        if name in parents:
            modifications[key] = name
        if key in residues and residues[key] != aa:
            raise ValueError("Ambiguous structure residue")
        residues[key] = aa
    chains = list(dict.fromkeys(c for c, _ in residues))
    sequences = {}
    for chain in chains:
        positions = [i for c, i in residues if c == chain]
        if positions != list(range(1, len(positions) + 1)):
            raise ValueError("Replay requires complete, one-based AF3 label residue numbering")
        tokens = [r for c, r in zip(full_data["token_chain_ids"], full_data["token_res_ids"]) if c == chain]
        expected_tokens = [i for i in positions for _ in range(atom_counts[(chain, i)] if (chain, i) in modifications else 1)]
        if tokens != expected_tokens:
            raise ValueError("AF3 PAE token residues do not match mmCIF protein residues")
        sequences[chain] = "".join(residues[(chain, i)] for i in positions)
    return {"protein_sequences": sequences, "atom_count": len(atom_chains),
            "token_count": len(full_data["token_chain_ids"]),
            "modifications": [{"chain": c, "position": i, "ccd": name} for (c, i), name in modifications.items()],
            "nonprotein_chains": sorted(set(atom_chains) - set(chains))}
