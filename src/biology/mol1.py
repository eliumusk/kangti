"""Pinned Mol-1 inference, usable directly or with a resident runner."""
import os
from pathlib import Path
from kernel.process import run_process
from kernel.utils import file_hash, read_json, safe_id, verified_file, write_json

def _msa(root, job):
    entry = job["protocol"].get("target_msa")
    if not isinstance(entry, dict):
        raise ValueError("Mol-1 requires a registered target MSA")
    return verified_file(root, entry)


def _save_representative(output, job, model, seed, paths, ranking):
    row = {"id": job["id"], "model": model, "seed": seed, "paths": {key: str(value) for key, value in paths.items()},
           "path_sha256": {key: file_hash(value) for key, value in paths.items()}, "ranking": ranking}
    return row

def _json_jobs(root, jobs, msa_directory):
    result = []
    for job in jobs:
        name = safe_id(job["id"])
        binder_msa = Path(msa_directory) / f"{name}-binder.a3m"
        binder_msa.parent.mkdir(parents=True, exist_ok=True)
        binder_msa.write_text(f">binder\n{job['sequence']}\n")
        result.append({"name": name, "sequences": [
            {"proteinChain": {"sequence": job["target"]["chain_sequences"]["A"], "count": 1, "id": ["A"],
                              "unpairedMsaPath": str(_msa(root, job))}},
            {"proteinChain": {"sequence": job["sequence"], "count": 1, "id": ["B"],
                              "unpairedMsaPath": str(binder_msa)}},
        ]})
    return result


def run_mol1(root, jobs, output, seed, runner=None):
    if runner is None:
        inputs = output / "input.json"
        write_json(inputs, _json_jobs(root, jobs, output / "msa"))
        env = os.environ.copy()
        env["MOL_ROOT_DIR"] = str(root / "assets/models/mol1")
        argv = [str(root / "assets/envs/mol1/bin/mol"), "pred",
                "-i", str(inputs), "-o", str(output / "native"), "-s", str(seed),
                "-c", "10", "-p", "200", "-e", "2", "--device", "cuda",
                "--load_checkpoint_path", str(root / "assets/models/mol1/mol-1-base.pt"),
                "--use_msa", "true", "--use_template", "false", "--need_atom_confidence", "true"]
        result = run_process(argv, root / "assets/sources/mol1", output / "process", 7200, env=env)
        if result["status"] != "completed":
            raise RuntimeError(f"Mol-1 {result['status']}; inspect {output / 'process'}")
    else:
        from mol.runner.batch_inference import preprocess_input
        from mol.runner.dumper import DataDumper
        from mol.runner.inference import infer_predict
        runner.configs.seeds = [seed]
        for job in jobs:
            name = safe_id(job["id"])
            inputs = output / f"{name}.json"
            write_json(inputs, _json_jobs(root, [job], output / "msa"))
            runner.configs.dump_dir = str(output / "native")
            runner.dump_dir = runner.configs.dump_dir
            runner.error_dir = str(output / "native" / "ERR")
            runner.dumper = DataDumper(base_dir=runner.dump_dir, need_atom_confidence=True,
                                       sorted_by_ranking_score=True)
            runner.configs.input_json_path = preprocess_input(
                str(inputs), out_dir=runner.dump_dir, use_msa=True,
                use_template=False, use_rna_msa=False)
            infer_predict(runner, runner.configs)
    rows = []
    for job in jobs:
        name = safe_id(job["id"])
        base = output / "native" / name / f"seed_{seed}" / "predictions"
        paths = {"structure": base / f"{name}_sample_0.cif",
                 "full_data": base / f"{name}_full_data_sample_0.json",
                 "summary": base / f"{name}_summary_confidence_sample_0.json"}
        if not all(path.is_file() for path in paths.values()):
            raise ValueError(f"Mol-1 native representative is incomplete for {name}")
        from biology.model_metrics import normalize_mol
        normalized = normalize_mol(paths["structure"], paths["full_data"], paths["summary"], output / name / "normalized")
        rows.append(_save_representative(output, job, "mol1", seed, normalized, read_json(paths["summary"])))
    return rows, {"diffusion_samples_per_seed": 2, "recycles": 10, "msa": "target", "templates": "none",
                  "ranking": "sample_0_native_ranking_score", "affinity": False}

