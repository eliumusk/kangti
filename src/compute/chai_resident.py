"""Chai-1 tool prediction with optional cached exported modules."""
import json
import os
from pathlib import Path

from kernel.config import ROOT
from kernel.process import cache_environment

CHAI_DOWNLOADS = ROOT / "assets/models/germinal/chai/downloads"


def environment(uuid_value):
    env = {key: value for key, value in os.environ.items()
           if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CUDA_VISIBLE_DEVICES")}
    env.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "PYTHONPATH": str(ROOT / "src"),
        "CHAI_DOWNLOADS_DIR": str(CHAI_DOWNLOADS),
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "MPLBACKEND": "Agg",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(env, ROOT)
    return env


def predict(request, result_path, cache=None):
    import numpy as np
    from Bio import PDB
    from Bio.Data.PDBData import protein_letters_3to1
    import chai_lab.chai1 as chai1

    if cache is not None:
        original_load = chai1.load_exported
        def load_cached(comp_key, device):
            if comp_key not in cache:
                cache[comp_key] = original_load(comp_key, device)
            return cache[comp_key]
        chai1.load_exported = load_cached

    result_path = Path(result_path)
    structure = PDB.PDBParser(QUIET=True).get_structure("c", request["structure"])
    model = structure[0]
    chains = {chain.id: chain for chain in model}
    if "A" not in chains or "B" not in chains:
        raise ValueError("candidate must contain target chain A and binder chain B")

    def chain_sequence(chain):
        return "".join(protein_letters_3to1[r.resname] for r in chain
                       if r.resname in protein_letters_3to1)

    target = chain_sequence(chains["A"])
    binder = chain_sequence(chains["B"])
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        fasta = Path(tmp) / "candidate.fasta"
        fasta.write_text(f">protein|name=target\n{target}\n>protein|name=binder\n{binder}\n",
                         encoding="utf-8")
        output_dir = Path(tmp) / "outputs"
        output_dir.mkdir()
        candidates = chai1.run_inference(
            fasta_file=fasta,
            output_dir=output_dir,
            num_trunk_recycles=3,
            num_diffn_timesteps=200,
            device="cuda:0",
            use_esm_embeddings=True,
            seed=request.get("seed", 0),
        )
        agg_scores = [rd.aggregate_score.item() for rd in candidates.ranking_data]
        best = int(np.argmax(agg_scores))
        plddt = candidates.plddt[best]
        pae = candidates.pae[best]
        target_len = len(target)
        summary = {
            "aggregate_score": round(float(agg_scores[best]), 4),
            "mean_plddt": round(float(plddt.mean()), 4),
            "binder_plddt": round(float(plddt[target_len:].mean()), 4),
            "target_plddt": round(float(plddt[:target_len].mean()), 4),
            "mean_pae": round(float(pae.mean()), 4),
            "inter_chain_pae": round(float(pae[target_len:, :target_len].mean()), 4),
            "intra_binder_pae": round(float(pae[target_len:, target_len:].mean()), 4),
        }
        cif_path = candidates.cif_paths[best]
        parsed = PDB.MMCIFParser(QUIET=True).get_structure("p", str(cif_path))
        coords = {}
        for chain in parsed[0]:
            coords[chain.id] = np.array([a.get_coord() for a in chain.get_atoms()])
        ids = sorted(coords)
        if len(ids) >= 2:
            distance = np.linalg.norm(coords[ids[0]][:, None, :] - coords[ids[1]][None, :, :],
                                      axis=-1)
            summary["min_inter_chain_distance"] = round(float(distance.min()), 2)
            summary["inter_chain_contacts_4a"] = int((distance < 4.0).sum())
        out_pdb = result_path.parent / "prediction.pdb"
        writer = PDB.PDBIO()
        writer.set_structure(parsed)
        writer.save(str(out_pdb))
        result_path.write_text(json.dumps({
            "summary": summary,
            "prediction": str(out_pdb.name),
            "sequences": {"target_len": target_len, "binder_len": len(binder)},
        }, ensure_ascii=False, indent=1), encoding="utf-8")
