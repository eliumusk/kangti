#!/usr/bin/env python3
"""Affinity-panel reward runner: VHH-antigen complexes with measured Kd.

Panel: calibration/data/nanobody-affinity-panel.json (44 complexes,
Kd 3e-11..6.8e-6 M, heavy-chain-only binders = our exact protocol convention).

Two phases (both resumable, content-addressed):
  prepare  — for each complex: download/relabel chains to A(target)/B(binder),
             derive hotspots (contacts within hotspot_distance_angstrom),
             number CDRs via the pinned numbering env, fetch target MSA via
             the ColabFold host path, synthesize context.json + candidates.json.
  run      — invoke the real reward CLI (src/tools.py) per workspace on the
             given GPU ids; parse reward-report.json into affinity-metrics.csv.

Anti-self-deception: panel complexes and their Kd come from SAbDab curation
(sabdab_summary_all.tsv); nothing from our campaigns enters this pipeline.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

_MSA_LOCK = threading.Lock()  # serialize ColabFold ticket submissions (429 guard)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biology.structures import pdb_sequences  # noqa: E402
from settings import load_config  # noqa: E402
from utils import write_json  # noqa: E402

DATA = ROOT / "calibration" / "data"
PANEL = DATA / "nanobody-affinity-panel.json"
PDBDIR = DATA / "pdb"
OUTDIR = ROOT / "calibration" / "affinity-panel"
NUMBERING_PYTHON = ROOT / "assets/envs/numbering/bin/python"

PROTOCOL_TEMPLATE = "targets/gsn/target.json"  # frozen measurement protocol to copy


def load_panel():
    return json.load(open(PANEL))


def relabel(pdb_path, antigen_chains, binder_chains, out_path):
    """Canonical A/B seed complex via Bio.PDB: antigen(s)->A first, binder->B,
    consecutive renumbering, MSE->MET, canonical residues only."""
    from Bio.PDB import PDBParser, PDBIO
    from Bio.PDB.Polypeptide import protein_letters_3to1
    from Bio import SeqUtils

    structure = PDBParser(QUIET=True).get_structure("x", str(pdb_path))
    model = structure[0]
    picked = {"A": [], "B": []}
    for chain in model:
        if chain.id in antigen_chains:
            picked["A"].append(chain)
        elif chain.id in binder_chains:
            picked["B"].append(chain)
    if not picked["A"] or not picked["B"]:
        raise ValueError("chain pairing failed")
    io = PDBIO()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        serial = 1
        for new_id, chains in (("A", picked["A"]), ("B", picked["B"])):
            resi = 0
            for chain in chains:
                for res in chain:
                    resname = res.get_resname()
                    if resname == "MSE":
                        res.resname = "MET"
                        for atom in res:
                            if atom.get_name() == "SE":
                                atom.name = "SD"
                                atom.element = "S"
                        resname = "MET"
                    if resname not in protein_letters_3to1:
                        continue
                    if not all(a in res for a in ("N", "CA", "C", "O")):
                        continue
                    res.id = (" ", resi + 1, " ")
                    resi += 1
                    for atom in res:
                        atom.serial_number = serial
                        serial += 1
                        f.write(atom.format_atomline() if False else _atom_line(atom, new_id))
            f.write("TER\n")
        f.write("END\n")
    return out_path


def _atom_line(atom, chain_id):
    """PDB ATOM record with chain relabeled (Bio's format lacks chain override)."""
    name = atom.get_name()
    alt = atom.get_altloc() or " "
    resname = atom.get_parent().get_resname()
    resseq = atom.get_parent().id[1]
    icode = atom.get_parent().id[2] or " "
    x, y, z = atom.get_coord()
    occ, bf = atom.get_occupancy(), atom.get_bfactor()
    elem = atom.element or "  "
    atom.serial_number = atom.serial_number  # keep
    serial = atom.serial_number
    if len(name) < 4 and not name.startswith(" ") and len(name.strip()) < 4:
        name = f" {name.strip():<3}"
    else:
        name = f"{name:<4}"
    return (f"ATOM  {serial:>5} {name}{alt}{resname:>3} {chain_id}"
            f"{resseq:>4}{icode}   {x:>8.3f}{y:>8.3f}{z:>8.3f}"
            f"{occ:>6.2f}{bf:>6.2f}          {elem:>2}  \n")


def hotspots_from_complex(pdb_path, cutoff=5.3):
    """Target residues with any atom within cutoff Å of the binder (chain B)."""
    from biology import structures  # reuse pinned geometry helpers if present
    coords_b = []
    coords_a = []
    for line in open(pdb_path):
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            (coords_b if line[21] == "B" else coords_a).append((xyz, int(line[22:26])))
    out = []
    for xyz_a, resi in coords_a:
        for xyz_b, _ in coords_b:
            d2 = sum((a - b) ** 2 for a, b in zip(xyz_a, xyz_b))
            if d2 <= cutoff * cutoff:
                out.append(resi)
                break
    return sorted(set(out))


def number_cdrs(sequence, ws):
    """IMGT CDR positions via the pinned `number` CLI (same as targets/ prep)."""
    out = ws / "numbering"
    if (out / "numbering.json").exists():
        return json.load(open(out / "numbering.json"))
    # minimal context: the number tool only needs workspace/root wiring
    config = load_config()
    context = config | {"root": str(ROOT), "workspace": str(ws.resolve()),
                        "target": {"structure_path": str(ws / "seed.pdb")},
                        "reward": {}}
    write_json(ws / "context.json", context)
    result = subprocess.run(
        [sys.executable, str(ROOT / "src/tools.py"),
         "--context", str(ws / "context.json"), "--workspace", str(ws),
         "number", "--output", "numbering", "--sequence", sequence],
        capture_output=True, text=True, timeout=300, cwd=str(ROOT))
    if result.returncode != 0:
        raise RuntimeError(f"numbering failed: {result.stderr[-300:]}")
    return json.load(open(out / "numbering.json"))


def fetch_msa(sequence, out_a3m, label, retries=5):
    """Target MSA via the ColabFold host path (same as fetch_msa_manifest).

    429-aware: the shared endpoint rate-limits concurrent tickets; back off.
    """
    sys.path.insert(0, str(ROOT / "tasks/tools"))
    from fetch_binder_msa import request  # host-side urllib wrapper (urlencode inside)
    data = {"q": f">target_{label}\n{sequence}", "mode": "uniref"}
    for attempt in range(retries):
        try:
            with _MSA_LOCK:
                raw = request("https://api.colabfold.com/ticket/msa", data)
            break
        except Exception as exc:
            if "429" not in str(exc) or attempt == retries - 1:
                raise
            time.sleep(60 * (attempt + 1))
    ticket = json.loads(raw)["id"]
    for _ in range(120):
        time.sleep(5)
        status = json.loads(request(f"https://api.colabfold.com/ticket/{ticket}"))
        if status["status"] == "COMPLETE":
            break
        if status["status"] == "ERROR":
            raise RuntimeError(f"MSA ticket error for {label}")
    else:
        raise TimeoutError(f"MSA ticket {ticket} for {label}")
    import urllib.request, tarfile, io
    sys.path.insert(0, str(ROOT / "tasks/tools"))
    from fetch_binder_msa import split_records
    archive_bytes = request(f"https://api.colabfold.com/result/download/{ticket}")
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as tar:
        member = next(item for item in tar.getmembers() if item.name.endswith("uniref.a3m"))
        records = split_records(tar.extractfile(member).read().decode())
    record = records.get(">target_" + label)
    if record is None:
        raise ValueError(f"{label}: missing target record in ColabFold result")
    Path(out_a3m).write_text(record)
    return len(record)


def _skip(ws, reason):
    write_json(ws / "skip.json", {"reason": reason})
    return reason


def prepare_entry(entry, force=False):
    ws = OUTDIR / entry["pdb"]
    marker = ws / "prepared.json"
    if marker.exists() and not force:
        return "reused"
    if (ws / "skip.json").exists() and not force:
        return json.load(open(ws / "skip.json"))["reason"]
    ws.mkdir(parents=True, exist_ok=True)
    pdb = PDBDIR / f"{entry['pdb']}.pdb"
    if not pdb.exists():
        return _skip(ws, "missing-pdb")
    try:
        seed = relabel(pdb, {entry["antigen_chain"]}, {entry["binder_chain"]}, ws / "seed.pdb")
        seqs = pdb_sequences(seed)
        target_seq, binder_seq = seqs["A"], seqs["B"]
        hotspots = hotspots_from_complex(seed)
        if not hotspots:
            return _skip(ws, "no-hotspots")
        cdr = number_cdrs(binder_seq, ws)
    except Exception as exc:  # per-entry robustness; yield reported at status
        return _skip(ws, f"prep-error: {str(exc)[:120]}")
    a3m = ws / "target.a3m"
    try:
        if not a3m.exists():
            fetch_msa(target_seq, a3m, entry["pdb"])
    except Exception as exc:
        return _skip(ws, f"msa-error: {str(exc)[:120]}")
    import hashlib
    msa_sha = hashlib.sha256(a3m.read_bytes()).hexdigest()
    proto = json.load(open(ROOT / PROTOCOL_TEMPLATE))["measurement_protocol"]
    proto["msa_mode"] = "target"
    proto["target_msa"] = {"path": str(a3m.relative_to(ROOT)), "sha256": msa_sha}
    spec = {
        "reward_version": "germinal-af3-affinity-panel-20261025",
        "targets": [{
            "id": f"{entry['pdb']}-affinity-panel", "antigen_id": entry["pdb"],
            "name": f"{entry['pdb']} {entry['ag']}",
            "chain_sequences": {"A": target_seq}, "binder_chain": "B",
            "hotspot_chain": "A", "hotspots": hotspots,
            "cdr_positions": cdr.get("cdr_positions"),
            "cdr3_positions": cdr.get("cdr3_positions"),
            "structure_path": str(seed.relative_to(ROOT)),
        }],
        "measurement_protocol": proto,
    }
    write_json(ws / "target.json", spec)
    write_json(ws / "candidates.json",
               [{"id": f"seed-{entry['pdb']}", "sequence": binder_seq,
                 "structure_file": "seed.pdb"}])
    write_json(ws / "panel-entry.json", entry)
    marker.write_text("ok")
    return "prepared"


def run_reward(entry, gpu, force=False):
    ws = OUTDIR / entry["pdb"]
    report = ws / "reward-run" / "reward-report.json"
    if report.exists() and not force:
        return json.load(open(report))
    if not (ws / "prepared.json").exists():
        return None
    spec = json.load(open(ws / "target.json"))
    config = load_config()
    reward = json.load(open(ROOT / "src/biology/reward.json"))
    reward.update(version=spec.get("reward_version"),
                  measurement_protocol=spec["measurement_protocol"])
    context = config | {"root": str(ROOT), "workspace": str(ws.resolve()),
                        "target": spec["targets"][0],  # spec holds repo-relative paths
                        "reward": reward, "gpu_ids": [gpu]}
    write_json(ws / "context.json", context)
    cmd = [sys.executable, str(ROOT / "src/tools.py"),
           "--context", str(ws / "context.json"), "--workspace", str(ws),
           "reward", "--candidates", "candidates.json", "--output", "reward-run"]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, timeout=2400)
    if report.exists():
        return json.load(open(report))
    (ws / "reward-run-stderr.log").write_text(proc.stderr[-4000:])
    return None


def collect():
    rows = []
    for entry in load_panel():
        ws = OUTDIR / entry["pdb"]
        report = ws / "reward-run" / "reward-report.json"
        if not report.exists():
            continue
        rep = json.load(open(report))
        cand = (rep.get("candidates") or [{}])[0]
        checks = cand.get("checks") or {}
        row = {"pdb": entry["pdb"], "kd": entry["kd"], "log10_kd": math.log10(entry["kd"]),
               "ag": entry["ag"], "verdict": cand.get("status")}
        for rule, v in checks.items():
            if isinstance(v, dict):
                row[rule] = v.get("value")
        rows.append(row)
    import csv as csvmod
    if rows:
        keys = ["pdb", "kd", "log10_kd", "ag", "verdict"] + \
               sorted({k for r in rows for k in r} - {"pdb", "kd", "log10_kd", "ag", "verdict"})
        with open(OUTDIR / "affinity-metrics.csv", "w", newline="") as f:
            w = csvmod.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
    print(f"collected {len(rows)} entries -> {OUTDIR / 'affinity-metrics.csv'}")
    return rows


ARM_SPECS = {
    # v2 = production protocol (target MSA only, 2 diffusion samples)
    "binder_msa": {"binder_msa": True, "num_diffusion_samples": None},
    "samples8": {"binder_msa": False, "num_diffusion_samples": 8},
}


def run_arm(entry, arm, gpu, force=False):
    """Protocol A/B arm on one panel complex: direct pinned-AF3 invocation.

    Mirrors adaptyv_stage1's calibration path: builds the AF3 input with an
    optional binder MSA and/or more diffusion samples, runs the pinned script,
    extracts confidence metrics + ipSAE. AF3-side only (no Rosetta) — the arms
    vary only inputs that AF3 sees.
    """
    import step  # noqa: WPS433 (tasks/tools module)
    from biology import rules as rules_mod  # noqa: WPS433
    from biology.af3 import confidence_metrics  # noqa: WPS433
    from biology.ipsae import calculate as ipsae_calculate  # noqa: WPS433
    from biology.predict import af3_environment, selected_artifacts  # noqa: WPS433
    from stage1_protocol_ab import input_payload, read_a3m  # noqa: WPS433
    from utils import read_json, verified_file, inside  # noqa: WPS433

    ws = OUTDIR / entry["pdb"]
    result_path = ws / f"arm-{arm}" / "result.json"
    if result_path.exists() and not force:
        return read_json(result_path)
    if not (ws / "prepared.json").exists():
        return None
    spec = json.load(open(ws / "target.json"))
    target_spec = spec["targets"][0]
    protocol = spec["measurement_protocol"]
    config = load_config()
    cfg = config["calculator"]
    target_seq = target_spec["chain_sequences"]["A"]
    binder_seq = json.load(open(ws / "candidates.json"))[0]["sequence"]

    target_msa = read_a3m(ws / "target.a3m", target_seq, f"{entry['pdb']} target")
    arm_spec = ARM_SPECS[arm]
    binder_msa = ""
    if arm_spec["binder_msa"]:
        binder_path = ws / "binder.a3m"
        if not binder_path.exists():
            fetch_msa(binder_seq, binder_path, entry["pdb"] + "-binder")
        binder_msa = read_a3m(binder_path, binder_seq, f"{entry['pdb']} binder")

    directory = ws / f"arm-{arm}"
    directory.mkdir(parents=True, exist_ok=True)
    inputs = directory / "inputs"
    if inputs.exists():
        shutil.rmtree(inputs)
    inputs.mkdir(parents=True)
    payload = input_payload(
        {"modelSeeds": protocol["af3_seeds"], "target_sequence": target_seq},
        binder_seq, binder_msa, target_msa, {})
    payload["name"] = "seed"
    write_json(inputs / "seed.json", payload)

    n_samples = arm_spec["num_diffusion_samples"] or protocol["num_diffusion_samples"]
    script = verified_file(ROOT, cfg["af3_script"])
    weights = verified_file(ROOT, cfg["af3_weights"])
    interpreter = Path(cfg["af3_python"])
    python = inside(ROOT, interpreter.parent) / interpreter.name
    argv = [str(python), str(script), "--input_dir", str(inputs),
            "--model_dir", str(weights.parent), "--output_dir", str(directory / "af3-output"),
            "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]),
            "--num_diffusion_samples", str(n_samples),
            "--buckets", ",".join(str(v) for v in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false",
            "--jax_compilation_cache_dir", str(inside(ROOT, cfg["jax_cache"]))]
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
    base = (directory / "af3-output" / "seed").resolve()
    protocol_eff = dict(protocol, num_diffusion_samples=n_samples)
    paths, ranking = selected_artifacts(base, protocol_eff, "seed")
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError(f"AF3 output lacks {sorted(missing)}")
    if (directory / "ipsae").exists():
        shutil.rmtree(directory / "ipsae")
    ipsae, _ = ipsae_calculate(ROOT, cfg["ipsae"], paths, (directory / "ipsae").resolve(), "A", "B")
    values.update(ipsae)
    result = {"pdb": entry["pdb"], "kd": entry["kd"], "arm": arm, "metrics": values}
    write_json(result_path, result)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["prepare", "run", "ab", "collect", "status"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--gpus", default="0,1")
    ap.add_argument("--arms", default="binder_msa,samples8")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    panel = load_panel()
    if args.limit:
        panel = panel[:args.limit]

    if args.phase == "prepare":
        for entry in panel:
            status = prepare_entry(entry, force=args.force)
            print(f"{entry['pdb']}: {status}")
    elif args.phase == "run":
        gpus = [int(g) for g in args.gpus.split(",")]
        from concurrent.futures import ThreadPoolExecutor
        def work(item):
            i, entry = item
            rep = run_reward(entry, gpus[i % len(gpus)], force=args.force)
            ok = rep is not None
            return f"{entry['pdb']}: {'ok' if ok else 'FAILED'}"
        with ThreadPoolExecutor(max_workers=len(gpus)) as ex:
            for line in ex.map(work, list(enumerate(panel))):
                print(line)
        collect()
    elif args.phase == "ab":
        gpus = [int(g) for g in args.gpus.split(",")]
        arms = args.arms.split(",")
        from concurrent.futures import ThreadPoolExecutor

        def work(item):
            i, (arm, entry) = item
            rep = run_arm(entry, arm, gpus[i % len(gpus)], force=args.force)
            return f"{entry['pdb']}[{arm}]: {'ok' if rep else 'SKIPPED'}"

        jobs = [(arm, entry) for arm in arms for entry in panel]
        with ThreadPoolExecutor(max_workers=len(gpus)) as ex:
            for line in ex.map(work, list(enumerate(jobs))):
                print(line)
    elif args.phase == "collect":
        collect()
    elif args.phase == "status":
        n_prep = sum(1 for e in panel if (OUTDIR / e["pdb"] / "prepared.json").exists())
        n_run = sum(1 for e in panel if (OUTDIR / e["pdb"] / "reward-run" / "reward-report.json").exists())
        n_pdb = sum(1 for e in panel if (PDBDIR / f"{e['pdb']}.pdb").exists())
        print(f"panel={len(panel)} pdb={n_pdb} prepared={n_prep} rewarded={n_run}")


if __name__ == "__main__":
    raise SystemExit(main())
