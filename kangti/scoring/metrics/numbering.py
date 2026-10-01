"""Sequence-derived IMGT positions; no agent-supplied CDR annotations."""
import argparse
import json
import os
from pathlib import Path
from kangti.io import read_json
from kangti.runtime.process import run_process


def mapping(sequence, result):
    if result.get("error") or result.get("chain_type") != "H" or result.get("scheme") != "imgt":
        raise ValueError("Reward currently supports a single IMGT-numberable heavy/VHH domain")
    recovered, cdrs, cdr3 = "", [], []
    for (position, insertion), aa in result["numbering"]:
        if aa == "-":
            continue
        recovered += aa
        if 27 <= position <= 38 or 56 <= position <= 65 or 105 <= position <= 117:
            cdrs.append(len(recovered))
        if 105 <= position <= 117:
            cdr3.append(len(recovered))
    if recovered != sequence or not cdr3:
        raise ValueError("Numbering must cover the complete submitted VHH sequence")
    return {"cdr_positions": cdrs, "cdr3_positions": cdr3,
            "tool": "ANARCII 2.0.8", "scheme": "IMGT", "raw": result}


def number_sequence(root, toolbox, sequence, directory):
    python = Path(root) / toolbox["numbering_python"]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[3])
    result = run_process([str(python), "-m", "kangti.scoring.metrics.numbering", "--sequence", sequence,
                          "--anarcii-version", toolbox["numbering_versions"]["anarcii"],
                          "--torch-version", toolbox["numbering_versions"]["torch"],
                          "--output", str(directory / "numbering.json")], root,
                         directory / "numbering-process", 120, env=env)
    if result["status"] != "completed":
        raise ValueError(f"Sequence numbering failed; inspect {directory / 'numbering-process'}")
    return read_json(directory / "numbering.json")



def main():
    import importlib.metadata
    from anarcii import Anarcii
    from kangti.io import write_json
    parser = argparse.ArgumentParser()
    parser.add_argument("--sequence", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--anarcii-version", required=True)
    parser.add_argument("--torch-version", required=True)
    args = parser.parse_args()
    versions = {name: importlib.metadata.version(name) for name in ("anarcii", "torch")}
    if versions != {"anarcii": args.anarcii_version, "torch": args.torch_version}:
        raise ValueError(f"Numbering environment differs from the fixed configuration: {versions}")
    model = Anarcii(cpu=True, ncpu=2, verbose=False)
    result = model.number({"binder": args.sequence})["binder"]
    value = mapping(args.sequence, result)
    value["runtime_versions"] = versions
    write_json(args.output, value)
    print(json.dumps({k: v for k, v in value.items() if k != "raw"}))


if __name__ == "__main__":
    main()
