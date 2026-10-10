"""Convert public labeled antibody datasets into reward candidate inputs.

Two sources (see calibration/data/<name>/provenance.md):
- AVIDa-hIL6 (FLAb2 subset): complete VHH sequences with expression
  construct flanks; bind/no-bind labels.
- IgDesign Tezepelumab-TSLP: HCDR1/2/3 only; framework is rebuilt from the
  reference complex PDB 5J13 heavy chain by IMGT-span splicing.

CPU only. Does not call reward/predict or any GPU tool.
"""
import argparse
import csv
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "calibration" / "data"
CANONICAL = set("ACDEFGHIKLMNPQRSTVWY")
SEED = 20261008

# AVIDa-hIL6 expression construct flanks (Tsuruta et al. 2023):
# signal peptide + VHH + C-terminal 6xHis tag.
AVIDA_SIGNAL = "MKYLLPTAAAGLLLLAAQPAMA"
AVIDA_HISTAG = "HHHHHH"

# IMGT spans used to splice IgDesign HCDRs into the reference VH framework.
# Matches src/biology/numbering.py CDR ranges (27-38, 56-65, 105-117).
CDR_SPANS = [(27, 38), (56, 65), (105, 117)]
FR_SPANS = [(1, 26), (39, 55), (66, 104), (118, 128)]

NUMBERING_PYTHON = ROOT / "assets/envs/numbering/bin/python"


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def strip_avida_construct(heavy):
    """Return the bare VHH domain, or None if flanks are absent."""
    if heavy.startswith(AVIDA_SIGNAL) and heavy.endswith(AVIDA_HISTAG):
        return heavy[len(AVIDA_SIGNAL):-len(AVIDA_HISTAG)]
    return None


def sample_avida(csv_path, count, seed=SEED, match_length=None, cys_positions=()):
    """Stratified sample of bind/no-bind AVIDa-hIL6 VHH sequences.

    cys_positions: 1-based positions that must hold Cys, e.g. the seed's
    disulfide register — `design` cannot mutate disulfide Cys, so only such
    sequences are graftable by same-length repack.
    """
    pools = {1: {}, 0: {}}  # fitness -> sequence -> row index (deduped)
    skipped = {"flanks": 0, "alphabet": 0, "length": 0, "cys_register": 0}
    with open(csv_path) as handle:
        for index, row in enumerate(csv.DictReader(handle), 1):
            vhh = strip_avida_construct(row["heavy"])
            if vhh is None:
                skipped["flanks"] += 1
                continue
            if set(vhh) - CANONICAL:
                skipped["alphabet"] += 1
                continue
            if match_length is not None and len(vhh) != match_length:
                skipped["length"] += 1
                continue
            if any(p > len(vhh) or vhh[p - 1] != "C" for p in cys_positions):
                skipped["cys_register"] += 1
                continue
            pools[int(row["fitness"])].setdefault(vhh, index)
    rng = random.Random(seed)
    picked = []
    for fitness, label in ((1, "bind"), (0, "no-bind")):
        sequences = sorted(pools[fitness])
        for i, sequence in enumerate(rng.sample(sequences, count), 1):
            picked.append({
                "id": f"avida-hil6-{label}-{i:02d}",
                "sequence": sequence,
                "structure_file": None,
                "label": label,
                "fitness": fitness,
                "source_row": pools[fitness][sequence],
                "source": "FLAb2 tsuruta2024avida-hIL6_binary.csv",
            })
    return {"samples": picked,
            "pool_sizes": {label: len(pools[f]) for f, label in ((1, "bind"), (0, "no-bind"))},
            "skipped": skipped}


def imgt_number(sequence):
    """Number a sequence with the pinned ANARCII CPU environment."""
    script = (
        "import json, sys\n"
        "from anarcii import Anarcii\n"
        "model = Anarcii(cpu=True, ncpu=2, verbose=False)\n"
        "result = model.number({'seq': sys.argv[1]})['seq']\n"
        "if result.get('error'):\n"
        "    raise SystemExit('ANARCII: ' + result['error'])\n"
        "print(json.dumps({'chain_type': result['chain_type'],\n"
        "                  'numbering': [[[p, i], a] for (p, i), a in result['numbering']]}))\n"
    )
    completed = subprocess.run([str(NUMBERING_PYTHON), "-c", script, sequence],
                               capture_output=True, text=True, timeout=300, cwd=ROOT)
    if completed.returncode != 0:
        raise RuntimeError(f"Numbering failed: {completed.stderr.strip()[-500:]}")
    result = json.loads(completed.stdout.strip().splitlines()[-1])
    if result["chain_type"] != "H":
        raise ValueError(f"Expected heavy chain, got {result['chain_type']}")
    return [(position, aa) for (position, _insertion), aa in result["numbering"] if aa != "-"]


def span_sequence(numbering, span):
    return "".join(aa for position, aa in numbering if span[0] <= position <= span[1])


def pdb_chain_sequence(pdb_path, chain_id, end="VTVSS"):
    """Extract a chain sequence from a PDB, cutting the VH after the FR4 tail."""
    from Bio.PDB import PDBParser
    from Bio.Data.PDBData import protein_letters_3to1
    structure = PDBParser(QUIET=True).get_structure("ref", str(pdb_path))
    residues = [r for r in structure[0][chain_id] if r.id[0] == " "]
    sequence = "".join(protein_letters_3to1.get(r.resname, "X") for r in residues)
    cut = sequence.find(end)
    if cut < 0:
        raise ValueError(f"FR4 tail {end} not found in chain {chain_id}")
    return sequence[:cut + len(end)]


def rebuild_vh(framework, hcdrs):
    """Splice variant HCDRs into the reference framework by IMGT span."""
    pieces = []
    for (fr_span, cdr_span, hcdr) in zip(FR_SPANS, CDR_SPANS + [None], hcdrs + [None]):
        pieces.append(framework[fr_span])
        if hcdr is not None:
            if set(hcdr) - CANONICAL:
                raise ValueError(f"Non-canonical HCDR: {hcdr}")
            pieces.append(hcdr)
    return "".join(pieces)


def sample_igdesign(csv_path, pdb_path, chain_id, count, seed=SEED):
    """Reconstruct full VH sequences for a stratified IgDesign sample."""
    reference_vh = pdb_chain_sequence(pdb_path, chain_id)
    numbering = imgt_number(reference_vh)
    framework = {span: span_sequence(numbering, span) for span in FR_SPANS}
    reference_cdrs = [span_sequence(numbering, span) for span in CDR_SPANS]
    rows = list(csv.DictReader(open(csv_path)))
    positive = next(r for r in rows if r["Method"] == "Positive Control")
    control_cdrs = [positive["HCDR1"], positive["HCDR2"], positive["HCDR3"]]
    if control_cdrs != reference_cdrs:
        raise ValueError(f"CSV CDR definition differs from IMGT spans: {control_cdrs} != {reference_cdrs}")
    if rebuild_vh(framework, control_cdrs) != reference_vh:
        raise ValueError("Framework splice does not round-trip the reference VH")
    pools = {"True": [], "False": []}
    for index, row in enumerate(rows, 1):
        pools[row["Binder"]].append((index, row))
    rng = random.Random(seed)
    picked = []
    for binder, label in (("True", "binder"), ("False", "non-binder")):
        for i, (index, row) in enumerate(rng.sample(pools[binder], count), 1):
            sequence = rebuild_vh(framework, [row["HCDR1"], row["HCDR2"], row["HCDR3"]])
            picked.append({
                "id": f"igdesign-tslp-{label}-{i:02d}",
                "sequence": sequence,
                "structure_file": None,
                "label": label,
                "kd_nm": float(row["KD (nM)"]) if row["KD (nM)"] else None,
                "method": row["Method"],
                "hcdrs_designed": row["HCDRs Designed"],
                "source_row": index,
                "source": "AbSciBio/igdesign data/Tezepelumab-TSLP.csv",
            })
    return {"samples": picked,
            "reference_vh": reference_vh,
            "reference_cdrs": reference_cdrs,
            "pool_sizes": {label: len(pools[b]) for b, label in (("True", "binder"), ("False", "non-binder"))}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    avida = commands.add_parser("avida", help="Sample AVIDa-hIL6 VHH sequences")
    avida.add_argument("--count", type=int, default=2, help="Per class (bind / no-bind)")
    avida.add_argument("--match-length", type=int,
                       help="Keep only VHHs of this length (e.g. seed length for `design` grafting)")
    avida.add_argument("--cys-positions", default="",
                       help="Comma-separated 1-based positions that must be Cys (seed disulfide register)")
    avida.add_argument("--output", type=Path, required=True)
    igdesign = commands.add_parser("igdesign", help="Rebuild IgDesign Tezepelumab VH sequences")
    igdesign.add_argument("--count", type=int, default=2, help="Per class (binder / non-binder)")
    igdesign.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "avida":
        cys = tuple(int(p) for p in args.cys_positions.split(",") if p)
        result = sample_avida(DATA / "avida-hil6/tsuruta2024avida-hIL6_binary.csv", args.count,
                              match_length=args.match_length, cys_positions=cys)
    else:
        result = sample_igdesign(DATA / "igdesign-tezepelumab-tslp/Tezepelumab-TSLP.csv",
                                 DATA / "igdesign-tezepelumab-tslp/5J13.pdb", "C", args.count)
    write_json(args.output, result)
    print(json.dumps({k: v for k, v in result.items() if k != "samples"}, ensure_ascii=False))
    for sample in result["samples"]:
        print(sample["id"], len(sample["sequence"]), sample["label"], sample["sequence"])


if __name__ == "__main__":
    sys.exit(main())
