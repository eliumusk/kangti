"""Normalize the downloaded 5JDS construct and freeze IMGT CDR mapping."""
import copy
import json
from pathlib import Path

from Bio.PDB import PDBIO, PDBParser
from Bio.PDB.Structure import Structure
from Bio.PDB.Model import Model
from Bio.PDB.Chain import Chain
from Bio.PDB.Residue import Residue
from Bio.Data.PDBData import protein_letters_3to1

from kangti.records.inputs import file_hash
from kangti.io import write_json


def prepare(root):
    base = root / "data/pilots/pdl1-kn035"
    construct = json.loads((base / "construct.json").read_text())
    original = PDBParser(QUIET=True).get_structure("original", base / "5JDS.original.pdb")[0]
    normalized = Structure("seed")
    model = Model(0)
    normalized.add(model)
    selections = []
    for chain_id in ("A", "B"):
        chain = Chain(chain_id)
        model.add(chain)
        residues = [r for r in original[chain_id] if r.id[0] == " " and r.resname in protein_letters_3to1]
        for index, residue in enumerate(residues, 1):
            clean = Residue((" ", index, " "), residue.resname, " ")
            chain.add(clean)
            for atom in residue:
                if atom.is_disordered():
                    choices = atom.disordered_get_list()
                    selected = sorted(choices, key=lambda a: (-(a.occupancy or 0), a.altloc))[0]
                    selections.append({"chain": chain_id, "position": index, "atom": atom.id,
                                       "selected_altloc": selected.altloc, "occupancy": selected.occupancy})
                else:
                    selected = atom
                value = copy.deepcopy(selected)
                value.detach_parent()
                value.set_altloc(" ")
                value.disordered_flag = 0
                clean.add(value)
        sequence = "".join(protein_letters_3to1[r.resname] for r in chain)
        assert sequence == construct["target_sequence" if chain_id == "A" else "seed_binder_sequence"]
    writer = PDBIO()
    writer.set_structure(normalized)
    writer.save(str(base / "seed-complex.pdb"))
    sources = json.loads((base / "sources.json").read_text())
    sources.update(transformation="Observed canonical protein residues only; chain A then B; local numbering from 1. Select highest occupancy per atom, tie by lexical alternate label; clear alternate labels. No missing coordinates invented.",
                   alternate_selections=selections, derived_structure_sha256=file_hash(base / "seed-complex.pdb"))
    write_json(base / "sources.json", sources)
    numbering = json.loads((base / "kn035-numbering.json").read_text())["KN035"]
    assert numbering["error"] is None and numbering["chain_type"] == "H" and numbering["scheme"] == "imgt"
    mapping, sequence, cdrs = [], "", {"cdr1": [], "cdr2": [], "cdr3": []}
    for (number, insertion), aa in numbering["numbering"]:
        if aa == "-":
            continue
        sequence += aa
        position = len(sequence)
        mapping.append({"position": position, "imgt": str(number) + insertion.strip(), "residue": aa})
        for label, (lo, hi) in {"cdr1": (27, 38), "cdr2": (56, 65), "cdr3": (105, 117)}.items():
            if lo <= number <= hi:
                cdrs[label].append(position)
    assert sequence == construct["seed_binder_sequence"]
    write_json(base / "cdr-mapping.json", {"tool": "ANARCII 2.0.8", "scheme": "IMGT", "mapping": mapping, **cdrs})
    target = {"id": "pdl1-kn035-local-redesign", "name": "PD-L1 / KN035, experimental complex 5JDS",
              "task_mode": "local_cdr_redesign_of_known_binder", "pdb_id": "5JDS",
              "sequence_file": str((base / "antigen.fasta").relative_to(root)),
              "structure_file": str((base / "seed-complex.pdb").relative_to(root)),
              "chain_sequences": {"A": construct["target_sequence"]}, "binder_chain": "B",
              "seed_binder_sequence": sequence, "max_mutations": 3,
              "cdr_positions": sorted(sum(cdrs.values(), [])), "cdr3_positions": cdrs["cdr3"],
              "hotspots": construct["hotspots"], "hotspot_chain": "A",
              "constraints": "Fixed length; 1-3 substitutions in IMGT CDRs; preserve all cysteines and introduce none.",
              "numbering_source_sha256": file_hash(base / "kn035-numbering.json")}
    write_json(root / "research/configs/targets/pdl1-kn035.json", {"targets": [target]})
    print({"alternate_atoms": len(selections), "cdrs": cdrs, "structure_sha256": sources["derived_structure_sha256"]})


if __name__ == "__main__":
    prepare(Path(__file__).resolve().parents[2])
