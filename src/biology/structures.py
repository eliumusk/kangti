"""Strict two-chain, canonical-protein structure validation for the pilot."""
from Bio.PDB import MMCIFParser, PDBIO, PDBParser
from Bio.Data.PDBData import protein_letters_3to1


def _zero_coordinate_atoms(structure):
    bad = []
    for atom in structure.get_atoms():
        coord = atom.get_vector()
        if coord[0] == 0 and coord[1] == 0 and coord[2] == 0:
            bad.append(f"{atom.get_parent().get_parent().id}:{atom.get_parent().resname}{atom.get_parent().id[1]}:{atom.name}")
    return bad


def pdb_sequences(path):
    structure = PDBParser(QUIET=True).get_structure("candidate", str(path))
    zero = _zero_coordinate_atoms(structure)
    if zero:
        raise ValueError(f"Structure has {len(zero)} atoms at 0,0,0 (conversion artifact), e.g. {zero[:3]}")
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


def cif_to_pdb(cif, pdb, drop_zero=False):
    structure = MMCIFParser(QUIET=True, auth_chains=False, auth_residues=False).get_structure("af3", str(cif))
    if drop_zero:
        # BoltzGen 把未建出的侧链原子写成 0,0,0；Rosetta 会对缺失侧链做理想化补建，
        # 但 0,0,0 会让 Stub::from_four_points 直接崩溃——转换设计结构时剔除。
        # 默认关闭：AF3 预测是评分证据，宁可按候选判 incomplete 也不静默改动。
        dropped = []
        for residue in list(structure.get_residues()):
            for atom in list(residue.get_atoms()):
                x, y, z = atom.get_vector()
                if x == 0 and y == 0 and z == 0:
                    dropped.append(f"{residue.get_parent().id}:{residue.resname}{residue.id[1]}:{atom.name}")
                    residue.detach_child(atom.name)
        if dropped:
            print(f"cif_to_pdb: dropped {len(dropped)} zero-coordinate atoms from {cif}: {dropped[:5]}")
    writer = PDBIO()
    writer.set_structure(structure)
    writer.save(str(pdb))
    return pdb_sequences(pdb)
