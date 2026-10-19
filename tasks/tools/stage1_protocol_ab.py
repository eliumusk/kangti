"""Stage I-only A/B of calibration protocol changes (AF3 + ipSAE, no PyRosetta).

Arms isolate three hypotheses for why known experimental complexes fail the
frozen V2 screen:

* ``binder_msa``: give the binder chain a real UniRef alignment as well.
* ``target_template``: provide the known target structure as a template.
* ``binder_template``: provide the known binder structure (oracle-assisted).
* ``binder_msa_template`` / ``both_templates``: ceilings for diagnosis.

This tool is calibration-only. It never changes ``reward.json`` or writes into
``targets/``. Results are Stage I metrics; no geometry reward is claimed.
"""
import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import step

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biology import rules  # noqa: E402
from biology.af3 import confidence_metrics  # noqa: E402
from biology.ipsae import calculate as ipsae_calculate  # noqa: E402
from biology.predict import af3_environment, selected_artifacts  # noqa: E402
from settings import load_context  # noqa: E402
from utils import file_hash, inside, read_json, verified_file, write_json  # noqa: E402

STAGE_I = ("pdockq2", "external_plddt", "external_iptm", "external_ptm", "external_pae", "ipsae")
ARMS = {
    "binder_msa": {"binder_msa": True},
    "target_template": {"target_template": True},
    "binder_template": {"binder_template": True},
    "both_templates": {"target_template": True, "binder_template": True},
    "binder_msa_template": {"binder_msa": True, "target_template": True, "binder_template": True},
    "multi_seed": {"af3_seeds": [20260929, 20260930, 20260931, 20260932, 20260933],
                   "num_diffusion_samples": 2},
    "multi_seed_binder_msa": {"af3_seeds": [20260929, 20260930, 20260931, 20260932, 20260933],
                              "num_diffusion_samples": 2, "binder_msa": True},
}


def read_a3m(path, sequence, label):
    rows = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            rows.append("")
        elif rows:
            rows[-1] += line
        else:
            raise ValueError(f"{label}: A3M without a header")
    if not rows or rows[0].replace("-", "") != sequence:
        raise ValueError(f"{label}: first A3M row does not match the chain sequence")
    return "\n".join(Path(path).read_text().splitlines()) + "\n"


def template_mmcif(source, chain_id, output):
    from Bio.PDB import MMCIFIO, PDBParser

    structure = PDBParser(QUIET=True).get_structure("template", str(source))
    model = list(structure)[0]
    for chain in list(model):
        if chain.id != chain_id:
            model.detach_child(chain.id)
    output.parent.mkdir(parents=True, exist_ok=True)
    writer = MMCIFIO()
    writer.set_structure(structure)
    writer.save(str(output))
    return output


def input_payload(target, sequence, binder_msa, target_msa, templates):
    return {
        "name": "seed",
        "dialect": "alphafold3",
        "version": 3,
        "modelSeeds": target["modelSeeds"],
        "sequences": [
            {"protein": {"id": "A", "sequence": target["target_sequence"],
                         "unpairedMsa": target_msa, "pairedMsa": "", "templates": templates.get("A", [])}},
            {"protein": {"id": "B", "sequence": sequence,
                         "unpairedMsa": binder_msa, "pairedMsa": "", "templates": templates.get("B", [])}},
        ],
    }


def run_entry(entry, arm, output, gpu, force):
    target_name, seed = entry["target"], ROOT / entry["structure"]
    directory = output / arm / target_name
    result_path = directory / "result.json"
    if result_path.exists() and not force:
        return read_json(result_path)
    directory.mkdir(parents=True, exist_ok=True)
    context = load_context(target_name, directory)
    target = context["target"]
    protocol = context["reward"]["measurement_protocol"]
    cfg = context["calculator"]
    sequence = entry.get("binder_sequence") or _seed_binder(seed)
    spec = ARMS[arm]
    target_msa = read_a3m(ROOT / "targets" / target_name / "target.a3m", target["chain_sequences"]["A"], f"{target_name} target")
    binder_msa = ""
    if spec.get("binder_msa"):
        binder_msa = read_a3m(ROOT / "calibration/data/binder-msa-20261018" / f"{target_name}.a3m", sequence, f"{target_name} binder")
    templates = {}
    if spec.get("target_template"):
        path = template_mmcif(ROOT / "targets" / target_name / "target.pdb", "A", directory / "inputs/template-target.cif")
        length = len(target["chain_sequences"]["A"])
        templates["A"] = [{"mmcifPath": str(path), "queryIndices": list(range(length)), "templateIndices": list(range(length))}]
    if spec.get("binder_template"):
        path = template_mmcif(seed, "B", directory / "inputs/template-binder.cif")
        templates["B"] = [{"mmcifPath": str(path), "queryIndices": list(range(len(sequence))), "templateIndices": list(range(len(sequence)))}]
    inputs = directory / "inputs"
    inputs.mkdir(exist_ok=True)
    seeds = spec.get("af3_seeds", protocol["af3_seeds"])
    write_json(inputs / "seed.json", input_payload(
        {"modelSeeds": seeds, "target_sequence": target["chain_sequences"]["A"]},
        sequence, binder_msa, "" if spec.get("no_target_msa") else target_msa, templates))
    script = verified_file(ROOT, cfg["af3_script"])
    weights = verified_file(ROOT, cfg["af3_weights"])
    interpreter = Path(cfg["af3_python"])
    python = inside(ROOT, interpreter.parent) / interpreter.name
    argv = [str(python), str(script), "--input_dir", str(inputs),
            "--model_dir", str(weights.parent), "--output_dir", str(directory / "af3-output"),
            "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]),
            "--num_diffusion_samples", str(spec.get("num_diffusion_samples", protocol["num_diffusion_samples"])),
            "--buckets", ",".join(str(value) for value in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false", "--jax_compilation_cache_dir", str(inside(ROOT, cfg["jax_cache"]))]
    env = af3_environment(ROOT, cfg)
    af3_record = directory / "af3" / "af3.json"
    if not af3_record.exists() or read_json(af3_record).get("status") != "completed":
        for stale in (directory / "af3", directory / "af3-output"):
            if stale.exists():
                shutil.rmtree(stale)
        step.run(ROOT, directory / "af3", argv,
                 environment=lambda uuid: env | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                 timeout=cfg["prediction_timeout_seconds"], gpus=[gpu], minimum_free_mb=12000,
                 lease_timeout=3600, record_name="af3.json")
    effective = protocol | {"af3_seeds": seeds,
                            "num_diffusion_samples": spec.get("num_diffusion_samples", protocol["num_diffusion_samples"])}
    base = (directory / "af3-output" / "seed").resolve()
    paths, ranking = selected_artifacts(base, effective, "seed")
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError(f"AF3 output lacks {sorted(missing)}")
    for stale in (directory / "ipsae", directory / "samples"):
        if stale.exists():
            shutil.rmtree(stale)
    ipsae, ipsae_details = ipsae_calculate(ROOT, cfg["ipsae"], paths, (directory / "ipsae").resolve(), "A", "B")
    values.update(ipsae)
    checks = {rule["name"]: rule for rule in context["reward"]["rules"]}
    precision = protocol["metric_rounding_decimals"]
    failed = [name for name in STAGE_I if not rules.passes(checks[name], values.get(name), precision)]
    samples = []
    for sample in sorted(base.glob("seed-*_sample-*")):
        summary_path = next(sample.glob("*_summary_confidences.json"), None)
        confidence_path = next((path for path in sample.glob("*_confidences.json")
                                if not path.name.endswith("_summary_confidences.json")), None)
        structure_path = next(sample.glob("*_model.cif"), None)
        if not all((summary_path, confidence_path, structure_path)):
            continue
        sample_values, sample_missing = confidence_metrics(read_json(confidence_path), read_json(summary_path))
        if sample_missing:
            continue
        sample_paths = {"structure": structure_path, "full_data": confidence_path, "summary": summary_path}
        sample_ipsae, _ = ipsae_calculate(ROOT, cfg["ipsae"], sample_paths,
                                          (directory / "samples" / sample.name / "ipsae").resolve(), "A", "B")
        sample_values.update(sample_ipsae)
        sample_failed = [name for name in STAGE_I if not rules.passes(checks[name], sample_values.get(name), precision)]
        samples.append({"sample": sample.name, "metrics": sample_values, "failed_rules": sample_failed,
                        "status": "pass" if not sample_failed else "fail"})
    best_interface = max(samples, key=lambda item: (item["metrics"]["ipsae"], item["metrics"]["external_iptm"])) if samples else None
    result = {
        "id": entry["id"],
        "target": target_name,
        "arm": arm,
        "status": "pass" if not failed else "fail",
        "failed_rules": failed,
        "metrics": values,
        "seed": entry["structure"],
        "seed_sha256": file_hash(seed),
        "protocol": {key: protocol[key] for key in ("af3_seeds", "num_recycles", "num_diffusion_samples", "buckets")},
        "arm_spec": spec,
        "has_target_msa": bool(target_msa),
        "has_binder_msa": bool(binder_msa),
        "templates": sorted(templates),
        "ipsae_table": ipsae_details["table"],
        "selected_rank": ranking,
        "samples": samples,
        "best_interface": best_interface,
        "best_interface_passes": bool(best_interface and best_interface["status"] == "pass"),
        "any_sample_passes": any(item["status"] == "pass" for item in samples),
    }
    write_json(result_path, result)
    return result


def _seed_binder(seed):
    from biology.structures import pdb_sequences
    return pdb_sequences(seed)["B"]


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--targets", nargs="+")
    p.add_argument("--arms", nargs="+", default=["binder_msa"], choices=sorted(ARMS))
    p.add_argument("--output", type=Path, default=Path("tasks/outputs/stage1-protocol-ab-20261018"))
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    p.add_argument("--force", action="store_true")
    return p


def main():
    args = parser().parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    true_kinds = {"experimental_cognate_complex", "experimental_cognate_single_domain_complex",
                  "predicted_complex_measured_binder", "cognate_vhh_pose_transferred",
                  "cognate_vhh_on_cropped_domain"}
    entries = []
    for provenance in sorted((ROOT / "targets").glob("*/provenance.json")):
        if json.loads(provenance.read_text()).get("seed_kind") in true_kinds:
            name = provenance.parent.name
            entries.append({"id": name, "target": name, "structure": f"targets/{name}/seed-complex.pdb"})
    if args.targets:
        entries = [entry for entry in entries if entry["target"] in args.targets]
    gpus = [int(value) for value in args.gpus.split(",") if value.strip()]
    jobs = [(entry, arm) for arm in args.arms for entry in entries]
    results = []
    with ThreadPoolExecutor(max_workers=len(gpus)) as pool:
        futures = {
            pool.submit(run_entry, entry, arm, output, gpus[index % len(gpus)], args.force): (entry, arm)
            for index, (entry, arm) in enumerate(jobs)
        }
        for future in as_completed(futures):
            entry, arm = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                write_json(output / arm / entry["target"] / "error.json", {"error": str(exc)})
                print(f"{arm}/{entry['target']}: ERROR {exc}", flush=True)
                continue
            results.append(result)
            print(f"{arm}/{entry['target']}: {result['status']} {[round(result['metrics'][key], 3) for key in ('ipsae', 'external_iptm')]}", flush=True)
    write_json(output / "summary.json", {"results": results})
    lines = ["# Stage I protocol A/B", "", "| arm | target | verdict | failed rules | ipSAE | ipTM | pTM | pAE | binder MSA | templates |", "|---|---|---|---|---:|---:|---:|---:|---|---|"]
    for result in sorted(results, key=lambda item: (item["arm"], item["target"])):
        metrics = result["metrics"]
        lines.append(f"| {result['arm']} | `{result['target']}` | {result['status']} | {', '.join(result['failed_rules']) or '—'} | "
                     f"{metrics['ipsae']:.3f} | {metrics['external_iptm']:.3f} | {metrics['external_ptm']:.3f} | {metrics['external_pae']:.3f} | "
                     f"{'yes' if result['has_binder_msa'] else 'no'} | {','.join(result['templates']) or '—'} |")
    (output / "summary.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote {output / 'summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
