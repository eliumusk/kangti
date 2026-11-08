"""ESMFold2 prediction with an optionally reused model instance."""
import os
from pathlib import Path

from kernel.config import ROOT
from kernel.process import cache_environment

ESM_WEIGHTS = ROOT / "assets/models/esmfold2/ESMFold2-base300M"
ESM_CCD = ROOT / "assets/models/esmfold2/ccd/ccd.pkl"


def environment(uuid_value):
    env = {key: value for key, value in os.environ.items()
           if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CUDA_VISIBLE_DEVICES")}
    env.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "PYTHONPATH": str(ROOT / "src"),
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "MPLBACKEND": "Agg",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cuda13 = str(ROOT / "assets/envs/esmfold2/lib/python3.12/site-packages/nvidia/cu13/lib")
    env["LD_LIBRARY_PATH"] = (cuda13 + (os.pathsep + env["LD_LIBRARY_PATH"]
                                        if env.get("LD_LIBRARY_PATH") else ""))
    cache_environment(env, ROOT)
    return env


def load_model(weights):
    import torch
    from esm.models.esmfold2 import EsmFold2Model
    return EsmFold2Model.from_pretrained(weights, device="cuda", dtype=torch.float32)


def predict(request, result_path, model=None):
    result_path = Path(result_path)
    os.environ.setdefault("ESMCFOLD_CCD_PATH", "")
    os.environ["ESMCFOLD_CCD_PATH"] = request["ccd"]
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    if model is None:
        model = load_model(request["weights"])

    import torch
    from esm.utils.structure.input_builder import ProteinInput
    from esm.models.esmfold2 import StructurePredictionInput, ESMFold2InputBuilder
    from Bio import PDB
    from Bio.Data.PDBData import protein_letters_3to1

    structure = PDB.PDBParser(QUIET=True).get_structure("c", request["structure"])
    model_ = structure[0]
    chains = {chain.id: chain for chain in model_}
    if "A" not in chains or "B" not in chains:
        raise ValueError("candidate must contain target chain A and binder chain B")

    def chain_sequence(chain):
        return "".join(protein_letters_3to1[r.resname] for r in chain
                       if r.resname in protein_letters_3to1)

    target = chain_sequence(chains["A"])
    binder = chain_sequence(chains["B"])
    pred = StructurePredictionInput(sequences=[
        ProteinInput(id="A", sequence=target), ProteinInput(id="B", sequence=binder)])
    features, _chains = ESMFold2InputBuilder().prepare_input(pred, device="cuda")
    with torch.no_grad():
        output = model(**features)

    logits = output["distogram_logits"][0].float()
    n_bins = logits.shape[-1]
    bin_width = (52.0 - 2.0) / n_bins
    bin_centers = torch.arange(2.0 + 0.5 * bin_width, 52.0, bin_width, device=logits.device)
    probs = torch.softmax(logits, dim=-1)
    expected_dist = (probs * bin_centers).sum(dim=-1)
    prob_contact = probs[..., bin_centers < 5.0].sum(dim=-1)
    expected_tokens = len(target) + len(binder)
    if tuple(expected_dist.shape) != (expected_tokens, expected_tokens):
        raise ValueError("ESMFold2 token map does not match the registered A/B sequences")
    mask_a = torch.zeros(expected_tokens, dtype=torch.bool, device=expected_dist.device)
    mask_a[:len(target)] = True
    mask_b = ~mask_a
    cross = prob_contact[mask_a][:, mask_b]
    interface_a = (cross > 0.5).any(dim=1)
    interface_b = (cross > 0.5).any(dim=0)
    n_contacts = int((cross > 0.5).sum())
    cross_d = expected_dist[mask_a][:, mask_b]
    inter_min = float(cross_d.min())
    inter_mean = float(cross_d.mean())

    def tm_score(dist_matrix):
        n = dist_matrix.shape[0]
        d0 = 1.24 * (max(n, 19) - 15) ** (1 / 3) - 1.8
        return float((1.0 / (1.0 + (dist_matrix / d0) ** 2)).mean())

    def chain_intra(mask):
        d = expected_dist[mask][:, mask]
        return tm_score(d) if d.shape[0] else None

    summary = {
        "interface_contacts_p50": n_contacts,
        "interface_residues_target": int(interface_a.sum()),
        "interface_residues_binder": int(interface_b.sum()),
        "inter_chain_min_dist": round(inter_min, 2),
        "inter_chain_mean_dist": round(inter_mean, 2),
        "contact_tm_inter": round(tm_score(cross_d), 4) if cross_d.numel() else None,
        "intra_tm_target": round(v, 4) if (v := chain_intra(mask_a)) is not None else None,
        "intra_tm_binder": round(v, 4) if (v := chain_intra(mask_b)) is not None else None,
    }
    import json
    result_path.write_text(json.dumps({
        "summary": summary,
        "sequences": {"target_len": len(target), "binder_len": len(binder)},
        "model": "ESMFold2-base300M (distogram-derived)",
    }, ensure_ascii=False, indent=1), encoding="utf-8")
