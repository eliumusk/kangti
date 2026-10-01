"""Pinned ProteinMPNN sequence sampling; model likelihood is not binding evidence."""
import json
import math
import os
from pathlib import Path
import re
import shutil

from kangti.records.inputs import file_hash
from kangti.io import inside, read_json, write_json, resource_path
from kangti.scoring.metrics.structures import pdb_sequences
from kangti.runtime.process import run_process


def design_positions(text, length):
    if text == "all":
        return list(range(1, length + 1))
    positions = set()
    for item in text.split(","):
        values = item.strip().split("-")
        if len(values) == 1:
            positions.add(int(values[0]))
        elif len(values) == 2:
            first, last = map(int, values)
            if first > last:
                raise ValueError("Design position range is reversed")
            positions.update(range(first, last + 1))
        else:
            raise ValueError("Positions must be all or comma-separated 1-based positions/ranges")
    if not positions or min(positions) < 1 or max(positions) > length:
        raise ValueError("Design positions must belong to chain B")
    return sorted(positions)


def verify_installation(root, cfg):
    manifest = read_json(root / cfg["manifest"])
    if manifest["commit"] != cfg["commit"] or manifest["model"] != cfg["model"]:
        raise ValueError("ProteinMPNN version differs from configured installation")
    for entry in manifest["files"]:
        if file_hash(resource_path(root, entry["path"])) != entry["sha256"]:
            raise ValueError(f"ProteinMPNN resource changed: {entry['path']}")
    return manifest


def sample(context, args, directory):
    root, work = Path(context["root"]), Path(context["workspace"])
    cfg = context["toolbox"]["proteinmpnn"]
    manifest = verify_installation(root, cfg)
    if not 1 <= args["count"] <= cfg["max_sequences"]:
        raise ValueError("Sequence count exceeds the configured sampling limit")
    if not math.isfinite(args["temperature"]) or not 0 < args["temperature"] <= 1 or args["seed"] < 1:
        raise ValueError("Use temperature in (0, 1] and a positive reproducible seed")
    source = inside(work, args["source"]) if args.get("source") else Path(context["target"]["structure_path"])
    chains = pdb_sequences(source)
    if chains["A"] != context["target"]["chain_sequences"]["A"]:
        raise ValueError("ProteinMPNN source changed the fixed antigen sequence")
    sequence = chains["B"]
    positions = design_positions(args["positions"], len(sequence))
    backbone = directory / "backbone.pdb"
    shutil.copyfile(source, backbone)
    fixed = [i for i in range(1, len(sequence) + 1) if i not in positions]
    # The upstream reader parses each line independently, so this must be JSONL.
    (directory / "fixed-positions.jsonl").write_text(json.dumps({"backbone": {"A": [], "B": fixed}}) + "\n")
    output = directory / "native"
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.update(CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS=str(cfg["threads"]),
               MKL_NUM_THREADS=str(cfg["threads"]), OPENBLAS_NUM_THREADS=str(cfg["threads"]))
    argv = [str(root / cfg["python"]), str(root / cfg["script"]),
            "--path_to_model_weights", str(root / cfg["weights"]), "--model_name", cfg["model"],
            "--pdb_path", str(backbone), "--pdb_path_chains", "B",
            "--fixed_positions_jsonl", str(directory / "fixed-positions.jsonl"),
            "--out_folder", str(output), "--num_seq_per_target", str(args["count"]),
            "--sampling_temp", str(args["temperature"]), "--seed", str(args["seed"]),
            "--batch_size", "1", "--save_score", "1"]
    process = run_process(argv, work, directory / "sampling", cfg["timeout_seconds"], env=env)
    if process["status"] != "completed":
        raise RuntimeError("ProteinMPNN sampling failed; inspect sampling/stderr.log")
    entries = []
    for line in (output / "seqs/backbone.fa").read_text().splitlines():
        if line.startswith(">"):
            entries.append([line[1:], ""])
        elif line.strip():
            entries[-1][1] += line.strip()
    if not entries or entries[0][1] != sequence:
        raise ValueError("ProteinMPNN native chain mapping differs from the input")
    samples = []
    for index, (header, sampled) in enumerate(entries[1:], 1):
        if len(sampled) != len(sequence) or set(sampled) - set("ACDEFGHIKLMNPQRSTVWY"):
            raise ValueError("ProteinMPNN returned an invalid binder sequence")
        if any(sampled[i - 1] != sequence[i - 1] for i in fixed):
            raise ValueError("ProteinMPNN changed a protected residue")
        score = re.search(r"(?:^|, )score=([^,]+)", header)
        samples.append({"id": f"mpnn-{index:03d}", "sequence": sampled,
                        "mpnn_negative_log_likelihood": float(score[1]) if score else None,
                        "mutations": [f"{a}{i}{b}" for i, (a, b) in enumerate(zip(sequence, sampled), 1) if a != b]})
    if len(samples) != args["count"]:
        raise ValueError("ProteinMPNN did not produce the requested sample count")
    result = {"tool": "ProteinMPNN", "upstream_commit": manifest["commit"], "model": cfg["model"],
              "device": "cpu", "seed": args["seed"], "temperature": args["temperature"],
              "source_sha256": file_hash(source), "designed_chain": "B", "fixed_chain": "A",
              "design_positions": positions, "samples": samples,
              "unique_sequences": len({s["sequence"] for s in samples}),
              "elapsed_seconds": process["elapsed_seconds"],
              "interpretation": "Sequence proposals on the supplied backbone. Not antibody-specific, not affinity predictions; build structures and run fixed Reward separately."}
    write_json(directory / "sequences.json", result)
    return result
