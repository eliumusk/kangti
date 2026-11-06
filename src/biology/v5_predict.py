"""Run one model/seed shard for the V5 pilot, preserving native artifacts."""
import argparse
import csv
import importlib.metadata
import json
import os
from pathlib import Path

from runtime import run_process
from utils import digest, file_hash, read_json, safe_id, verified_file, write_json

MODEL_PYTHON = {
    "alphafold3": "assets/envs/af3/bin/python",
    "protenix": "assets/envs/protenix/bin/python",
    "boltz2": "assets/envs/boltz/bin/python",
    "chai1": "assets/envs/chai/bin/python",
    "mol1": "assets/envs/mol1/bin/python",
}
MODEL_PACKAGES = {"alphafold3": "alphafold3", "protenix": "protenix", "boltz2": "boltz",
                  "chai1": "chai-lab", "mol1": "molence"}


def _version(model):
    try:
        return importlib.metadata.version(MODEL_PACKAGES[model])
    except importlib.metadata.PackageNotFoundError:
        return "source-pinned"


def _msa(root, job):
    entry = job["protocol"].get("target_msa")
    if not isinstance(entry, dict):
        raise ValueError("V5 pilot needs its frozen target-only MSA")
    return verified_file(root, entry)


def _save_representative(output, job, model, seed, paths, ranking):
    row = {"id": job["id"], "model": model, "seed": seed, "paths": {key: str(value) for key, value in paths.items()},
           "path_sha256": {key: file_hash(value) for key, value in paths.items()}, "ranking": ranking}
    return row


def run_af3(root, jobs, output, seed):
    from biology.predict import predict_batch
    from settings import load_config
    groups = {}
    for job in jobs:
        groups.setdefault(digest({"target": job["target"], "protocol": job["protocol"]}), []).append(job)
    rows = []
    for index, group in enumerate(groups.items()):
        _, items = group
        first = items[0]
        protocol = first["protocol"] | {"af3_seeds": [seed], "num_diffusion_samples": 2}
        result, process = predict_batch(root, load_config()["calculator"], protocol, first["target"],
            [(safe_id(job["id"]), job) for job in items], output / f"native-{index}")
        for job in items:
            entry = result[safe_id(job["id"])]
            rows.append(_save_representative(output, job, "alphafold3", seed, entry["paths"], entry["ranking"]))
    return rows, {"diffusion_samples_per_seed": 2, "recycles": 10, "msa": "target", "templates": "none"}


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
        from biology.v5_metrics import normalize_mol
        normalized = normalize_mol(paths["structure"], paths["full_data"], paths["summary"], output / name / "normalized")
        rows.append(_save_representative(output, job, "mol1", seed, normalized, read_json(paths["summary"])))
    return rows, {"diffusion_samples_per_seed": 2, "recycles": 10, "msa": "target", "templates": "none",
                  "ranking": "sample_0_native_ranking_score", "affinity": False}


def run_boltz2(root, jobs, output, seed):
    import yaml
    inputs = output / "inputs"
    inputs.mkdir(parents=True)
    for job in jobs:
        payload = {"version": 1, "sequences": [
            {"protein": {"id": "A", "sequence": job["target"]["chain_sequences"]["A"], "msa": str(_msa(root, job))}},
            {"protein": {"id": "B", "sequence": job["sequence"], "msa": "empty"}},
        ]}
        (inputs / f"{safe_id(job['id'])}.yaml").write_text(yaml.safe_dump(payload, sort_keys=False))
    env = os.environ.copy() | {"BOLTZ_CACHE": str(root / "assets/models/boltz")}
    argv = [str(root / MODEL_PYTHON["boltz2"]), "-m", "boltz.main", "predict", str(inputs),
            "--out_dir", str(output / "native"), "--cache", str(root / "assets/models/boltz"),
            "--model", "boltz2", "--seed", str(seed), "--recycling_steps", "10",
            "--sampling_steps", "200", "--diffusion_samples", "2", "--write_full_pae",
            "--output_format", "mmcif", "--devices", "1", "--preprocessing-threads", "2"]
    result = run_process(argv, root, output / "process", 7200, env=env)
    if result["status"] != "completed":
        raise RuntimeError(f"Boltz-2 {result['status']}; inspect {output / 'process'}")
    rows = []
    for job in jobs:
        name = safe_id(job["id"])
        base = output / "native" / "boltz_results_inputs" / "predictions" / name
        cif = base / f"{name}_model_0.cif"
        paths = {"structure": cif, "full_data": base / f"pae_{name}_model_0.npz",
                 "summary": base / f"confidence_{name}_model_0.json"}
        from biology.v5_metrics import normalize_boltz
        normalized = normalize_boltz(cif, paths["full_data"], base / f"plddt_{name}_model_0.npz",
                                    paths["summary"], output / name / "normalized")
        rows.append(_save_representative(output, job, "boltz2", seed, normalized, read_json(paths["summary"])))
    return rows, {"diffusion_samples_per_seed": 2, "recycles": 10, "msa": "target; binder empty",
                  "templates": "none", "ranking": "model_0_native_confidence_score", "affinity": False}


def _chai_pair_matrix(ranked):
    import numpy as np
    values = np.asarray(ranked.ptm_scores.per_chain_pair_iptm)
    if values.ndim == 3 and values.shape[0] == 1:
        values = values[0]
    if values.ndim != 2 or values.shape[0] != values.shape[1] or values.shape[0] < 2:
        raise ValueError("Chai native chain-pair ipTM has an unexpected shape")
    return values.tolist()


def run_chai1(root, jobs, output, seed):
    import numpy as np
    from chai_lab.chai1 import run_inference
    rows = []
    for job in jobs:
        name = safe_id(job["id"])
        directory = output / name / "native"
        fasta = output / name / "candidate.fasta"
        fasta.parent.mkdir(parents=True)
        fasta.write_text(f">protein|name=target\n{job['target']['chain_sequences']['A']}\n"
                         f">protein|name=binder\n{job['sequence']}\n")
        candidates = run_inference(fasta_file=fasta, output_dir=directory,
            num_trunk_recycles=10, num_diffn_timesteps=200, num_diffn_samples=2,
            device="cuda:0", use_esm_embeddings=True, use_msa_server=False, use_templates_server=False, seed=seed)
        scores = [float(row.aggregate_score.item()) for row in candidates.ranking_data]
        best = int(np.argmax(scores))
        ranked = candidates.ranking_data[best]
        summary = {"aggregate_score": scores[best], "ptm": float(ranked.ptm_scores.complex_ptm.item()),
                   "iptm": float(ranked.ptm_scores.interface_ptm.item()), "sample_index": best,
                   "chain_pair_iptm": _chai_pair_matrix(ranked)}
        paths = {"structure": candidates.cif_paths[best], "full_data": directory / "pae.json",
                 "summary": directory / "summary.json"}
        write_json(paths["full_data"], {"pae": candidates.pae[best].cpu().numpy().tolist()})
        write_json(paths["summary"], summary)
        from biology.v5_metrics import normalize
        normalized = normalize(paths["structure"], read_json(paths["full_data"])["pae"],
                               paths["summary"], output / name / "normalized", "chai1")
        rows.append(_save_representative(output, job, "chai1", seed, normalized, summary))
    return rows, {"diffusion_samples_per_seed": 2, "recycles": 10, "msa": "none (Chai local pipeline)",
                  "templates": "none", "ranking": "native_aggregate_score"}


def run_protenix(root, jobs, output, seed):
    inputs = output / "input.json"
    write_json(inputs, _json_jobs(root, jobs, output / "msa"))
    env = os.environ.copy() | {"PROTENIX_ROOT_DIR": str(root / "assets/models/protenix")}
    argv = [str(root / "assets/envs/protenix/bin/protenix"), "pred",
            "-i", str(inputs), "-o", str(output / "native"), "-s", str(seed),
            "-c", "10", "-p", "200", "-e", "2", "-n", "protenix_base_default_v1.0.0",
            "--use_msa", "true", "--use_template", "false", "--need_atom_confidence", "true"]
    result = run_process(argv, root, output / "process", 7200, env=env)
    if result["status"] != "completed":
        raise RuntimeError(f"Protenix {result['status']}; inspect {output / 'process'}")
    rows = []
    for job in jobs:
        name = safe_id(job["id"])
        base = output / "native" / name / f"seed_{seed}" / "predictions"
        paths = {"structure": base / f"{name}_sample_0.cif",
                 "full_data": base / f"{name}_full_data_sample_0.json",
                 "summary": base / f"{name}_summary_confidence_sample_0.json"}
        from biology.v5_metrics import normalize_mol
        normalized = normalize_mol(paths["structure"], paths["full_data"], paths["summary"], output / name / "normalized", "protenix")
        rows.append(_save_representative(output, job, "protenix", seed, normalized, read_json(paths["summary"])))
    return rows, {"model_name": "protenix_base_default_v1.0.0", "diffusion_samples_per_seed": 2,
                  "recycles": 10, "msa": "target", "templates": "none", "affinity": False}


RUNNERS = {"alphafold3": run_af3, "protenix": run_protenix, "boltz2": run_boltz2,
           "chai1": run_chai1, "mol1": run_mol1}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    request = read_json(args.request)
    model, seed = request["model"], request["seed"]
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "request.json", request)
    env = os.environ.copy()
    if model == "chai1":
        env["CHAI_DOWNLOADS_DIR"] = str(Path(request["root"]) / "assets/models/germinal/chai/downloads")
    os.environ.update(env)
    rows, parameters = RUNNERS[model](Path(request["root"]), request["jobs"], args.output, seed)
    result = {"status": "completed", "model": model, "seed": seed, "model_version": _version(model),
              "parameters": parameters, "representatives": rows}
    write_json(args.output / "result.json", result)
    return result


if __name__ == "__main__":
    main()
