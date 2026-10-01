"""Strict two-chain, canonical-protein structure validation for the pilot."""
from Bio.PDB import MMCIFParser, PDBIO, PDBParser
from Bio.Data.PDBData import protein_letters_3to1


def pdb_sequences(path):
    structure = PDBParser(QUIET=True).get_structure("candidate", str(path))
    models = list(structure)
    if len(models) != 1 or [c.id for c in models[0]] != ["A", "B"]:
        raise ValueError("Pilot structures must contain one model with target A followed by binder B")
    sequences = {}
    for chain in models[0]:
        residues = list(chain)
        if any(r.id != (" ", i, " ") or r.resname not in protein_letters_3to1 for i, r in enumerate(residues, 1)):
            raise ValueError("Pilot PDB must have consecutive local numbering and canonical residues")
        if any(not all(atom in r for atom in ("N", "CA", "C", "O")) for r in residues):
            raise ValueError("Incomplete backbone in design structure")
        sequences[chain.id] = "".join(protein_letters_3to1[r.resname] for r in residues)
    return sequences


def cif_to_pdb(cif, pdb):
    structure = MMCIFParser(QUIET=True, auth_chains=False, auth_residues=False).get_structure("af3", str(cif))
    writer = PDBIO()
    writer.set_structure(structure)
    writer.save(str(pdb))
    return pdb_sequences(pdb)
