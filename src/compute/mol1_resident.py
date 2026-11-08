"""Mol-1 tool contract with an optional preloaded upstream InferenceRunner."""
import json
import os
from pathlib import Path

from kernel.config import ROOT
from kernel.process import cache_environment


def environment(uuid_value):
    env = {key: value for key, value in os.environ.items()
           if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CUDA_VISIBLE_DEVICES")}
    env.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "", "MOL_ROOT_DIR": str(ROOT / "assets/models/mol1"),
        "PYTHONPATH": str(ROOT / "src"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
        "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(env, ROOT)
    env["TORCH_EXTENSIONS_DIR"] = str(ROOT / "assets/cache/torch/extensions")
    return env


def predict(payload, runner=None):
    from biology.af3 import confidence_metrics
    from biology.ipsae import calculate as calculate_ipsae
    from biology.structures import cif_to_pdb, pdb_sequences
    from biology.mol1 import run_mol1
    from kernel.utils import file_hash, read_json, verified_file, write_json

    request = read_json(payload["request"])
    result_path = Path(payload["result"])
    root = Path(request["root"])
    sequences = pdb_sequences(request["structure"])
    job = request["job"] | {"sequence": sequences["B"]}
    manifest = read_json(root / "assets/manifests/mol1.json")
    weights = verified_file(root, manifest["models"][0])
    rows, parameters = run_mol1(root, [job], result_path.parent / "native-run",
                                request["seed"], runner=runner)
    row = rows[0]
    paths = {name: Path(value) for name, value in row["paths"].items()}
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError(f"Mol-1 native confidence is incomplete: {missing}")
    pair, pair_details = calculate_ipsae(root, request["ipsae"], paths,
                                         result_path.parent / "ipsae", "A", "B")
    values.update(pair)
    prediction = result_path.parent / "prediction.pdb"
    if cif_to_pdb(paths["structure"], prediction) != sequences:
        raise ValueError("Mol-1 prediction does not preserve the input A/B sequences")
    result = {
        "model": "mol-1-base", "model_version": manifest["release"], "seed": request["seed"],
        "summary": row["ranking"], "metrics": values, "prediction": prediction.name,
        "native": {name: str(path.relative_to(result_path.parent)) for name, path in paths.items()},
        "path_sha256": row["path_sha256"], "prediction_sha256": file_hash(prediction),
        "source_structure_sha256": file_hash(request["structure"]),
        "weights_sha256": manifest["models"][0]["sha256"], "parameters": parameters,
        "ipSAE": pair_details,
    }
    write_json(result_path, result)
