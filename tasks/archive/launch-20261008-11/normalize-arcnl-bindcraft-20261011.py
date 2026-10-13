#!/usr/bin/env python3
"""补评 ARC-NL 20261011 run 的 BindCraft2 候选：把 refold CIF / 轨迹 PDB 归一化为
reward 要求的 A=实验抗原、B=VHH 单模型 PDB（沿用 cep164-ntd run 的 prepare_refolds.py 方法：
刚性叠合生成目标 CA 到实验抗原 A，binder 随动，A 链用未改动的实验抗原）。
用法：PYTHONPATH=src assets/envs/biology/bin/python tasks/normalize-arcnl-bindcraft-20261011.py
"""
import copy
import hashlib
import json
from pathlib import Path

from Bio.PDB import MMCIFParser, PDBParser, PDBIO, Superimposer, Structure, Model
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from Bio.PDB.mmcifio import MMCIFIO
from Bio.SeqUtils import seq1

RUN = Path("runs/20261011-arc-nl-vhh-gentools-env-001")
WORK = RUN / "workers/bindcraft"
OUT = WORK / "canonical-designs"
ANTIGEN = Path("targets/arc-nl/seed-complex.pdb")

context = json.load(open(RUN / "context.json"))
target_seq = context["target"]["chain_sequences"]["A"]
ref = PDBParser(QUIET=True).get_structure("ref", str(ANTIGEN))[0]["A"]
assert "".join(seq1(r.resname) for r in ref) == target_seq, "antigen reference mismatch"


def read_any(path):
    path = Path(path)
    if path.suffix == ".cif":
        d = MMCIF2Dict(str(path))
        d.setdefault("_atom_site.occupancy", ["1.0"] * len(d["_atom_site.id"]))
        norm = OUT / (path.stem + "-parser-normalized.cif")
        writer = MMCIFIO()
        writer.set_dict(d)
        writer.save(str(norm))
        return MMCIFParser(QUIET=True).get_structure("bc", str(norm))
    return PDBParser(QUIET=True).get_structure("bc", str(path))


def convert(source, name):
    chains = list(read_any(source)[0])
    by_seq = {"".join(seq1(r.resname) for r in c): c for c in chains}
    if target_seq not in by_seq or len(chains) != 2:
        raise ValueError(f"{name}: cannot identify target/binder chains: "
                         f"{[(c.id, len(list(c))) for c in chains]}")
    t, b = by_seq[target_seq], next(c for c in chains if "".join(seq1(r.resname) for r in c) != target_seq)
    sup = Superimposer()
    sup.set_atoms([r["CA"] for r in ref], [r["CA"] for r in t])
    binder = copy.deepcopy(b)
    sup.apply(list(binder.get_atoms()))
    binder.id = "B"
    for n, r in enumerate(list(binder), 1):
        r.id = (" ", n, " ")
    st = Structure.Structure("design")
    mod = Model.Model(0)
    st.add(mod)
    mod.add(copy.deepcopy(ref))
    mod.add(binder)
    dst = OUT / f"{name}.pdb"
    io = PDBIO()
    io.set_structure(st)
    io.save(str(dst))
    return dst, "".join(seq1(r.resname) for r in binder), float(sup.rms)


def main():
    OUT.mkdir(exist_ok=True)
    rows, audit = [], []
    # 10 条 refold 候选：序列以 agent 准备的 candidates_t1.json 为准并校验一致
    prepared = {c["id"]: c for c in json.load(open(WORK / "candidates_t1.json"))}
    for cid, cand in sorted(prepared.items()):
        src = RUN / cand["structure_file"]
        dst, seq, rms = convert(src, cid)
        if seq != cand["sequence"]:
            raise ValueError(f"{cid}: converted sequence != agent-prepared sequence")
        rows.append({"id": cid, "sequence": seq,
                     "structure_file": str(dst.relative_to(RUN))})
        audit.append({"id": cid, "original_structure": str(src), "original_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
                      "canonical_structure": str(dst), "target_alignment_ca_rmsd": rms})
    # 轨迹级模型（1_Trajectories/*.pdb）经实测只含抗原单链，不含 binder，无法构成
    # A/B 复合物候选；其 MPNN/refold 后代即上面 10 条，故不单独计为候选。
    (WORK / "candidates-rescore.json").write_text(json.dumps(rows, indent=1))
    (WORK / "canonicalization-rescore.json").write_text(json.dumps(audit, indent=1))
    print("prepared", len(rows), "candidates")
    for a in audit:
        print(f"  {a['id']}: ca_rmsd={a['target_alignment_ca_rmsd']:.2f}")


if __name__ == "__main__":
    main()
